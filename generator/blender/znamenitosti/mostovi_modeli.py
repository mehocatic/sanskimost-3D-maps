# Faza znamenitosti (generator): visoki mostovi iz preuzetih modela (mapa modeli/, nije u gitu jer licenca
# ne dozvoljava dijeljenje fajlova). Model se razvuče od kraja do kraja OSM mosta, kolovoz modela
# legne tik ispod ceste, a cijeli se boji jednom bojom, kao ostatak karte. Bez fajla se preskače.
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, putanja, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k)
ceste = citaj(izlaz(o['ime'], 'ceste.json'))
for m in k.get('mostovi_modeli', []):
    fajl = putanja(m['fajl'])
    dionice = [c for c in ceste if c['id'] == m['osm']] if ceste and 'id' in ceste[0] else \
              [c for c in ceste if c['most'] and c['ime'] == m['ime']]
    if not os.path.exists(fajl) or not dionice:
        log('preskočen most', m['ime'], '(nema modela)' if not os.path.exists(fajl) else '(nema ceste)')
        continue
    t = dionice[0]['tacke']
    a = Vector((t[0][0], -t[0][1])); b = Vector((t[-1][0], -t[-1][1]))
    kota = sum(p[2] for p in t) / len(t) - k['z_ref']
    imena = m.get('objekti') or [m['objekat']]
    with D.libraries.load(fajl, link=False) as (izvor, cilj):
        cilj.objects = list(imena)
    objekti = [ob for ob in cilj.objects if ob]
    # rotacija i mjerilo iz modela vrijede tek kad Blender izračuna objekat u sceni
    for ob in objekti: bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dijelovi = []
    for ob in objekti:
        me = ob.data.copy(); me.transform(ob.matrix_world); dijelovi.append((ob.name, me))
    for ob in objekti: D.objects.remove(ob)
    # isjecak: uzmi samo dio po dužini (bez prilaznih rampi)
    if 'isjecak' in m:
        y0, y1 = m['isjecak']
        for _, me in dijelovi:
            bm = bmesh.new(); bm.from_mesh(me)
            for y, normala in ((y0, (0, -1, 0)), (y1, (0, 1, 0))):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0),
                                       plane_no=normala, clear_outer=True)
            bm.to_mesh(me); bm.free()
    # poravnaj: model ima luk; svaki presjek se podigne za koliko mu je gornja ploča niža od najviše,
    # pa kolovoz ostaje jednako ispod ivičnjaka i na krajevima, a dno stubova ostaje na nuli
    if 'poravnaj' in m:
        ploca = next(me for ime_, me in dijelovi if ime_.startswith(m['poravnaj']))
        # profil se čita samo s ploha kolovoza (ivičnjaci i donja strana imaju tačke na drugim mjestima)
        kolovoz = {i for p in ploca.polygons if (ploca.materials[p.material_index] and ploca.materials[p.material_index].name.startswith('Road')) for i in p.vertices}
        vrh = {}
        for i in kolovoz or range(len(ploca.vertices)):
            c = ploca.vertices[i].co; y = round(c.y); vrh[y] = max(vrh.get(y, -1e9), c.z)
        ys = sorted(vrh); zs = np.array([vrh[y] for y in ys]); najvise = float(zs.max())
        # luk samo raste prema sredini: bez udubljenja na spojevima segmenata
        sredina_ = int(zs.argmax())
        zs[:sredina_ + 1] = np.maximum.accumulate(zs[:sredina_ + 1])
        zs[sredina_:] = np.maximum.accumulate(zs[sredina_:][::-1])[::-1]
        for _, me in dijelovi:
            cesta_ = {i for p in me.polygons if (me.materials[p.material_index] and me.materials[p.material_index].name.startswith('Road')) for i in p.vertices}
            for i, v in enumerate(me.vertices):
                if i in cesta_: v.co.z = najvise; continue          # kolovoz je potpuno ravan
                gore = float(np.interp(v.co.y, ys, zs))
                v.co.z += (najvise - gore) * min(1.0, max(0.0, v.co.z / max(0.5, gore - 2.2)))
    # model: dužina po Y, širina po X; sredina u ishodište
    # ploča i kolovoz modela se ne koriste: ploču crtamo ispod iste trake asfalta koja ide cestom
    dijelovi = [(i_, me) for i_, me in dijelovi if i_ not in m.get('bez', [])]
    if 'ukloni_ispod' in m:                             # jedan objekat: obriši donju ploču, ostaje rešetka
        for _, me in dijelovi:
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) <= m['ukloni_ispod']], context='FACES')
            bm.to_mesh(me); bm.free()
    sve = [v.co for _, me in dijelovi for v in me.vertices]
    xs = [c.x for c in sve]; ys = [c.y for c in sve]; zmin = min(c.z for c in sve)
    pomak = Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0))
    sy = (b - a).length / (max(ys) - min(ys)); sx = m['sirina'] / (max(xs) - min(xs))
    # visina: zadano dno (ispod vode) ili isto mjerilo kao dužina
    vrh_ceste = kota - 0.05
    sz = (vrh_ceste - m['dno']) / (m['kolovoz_modela'] - zmin) if 'dno' in m else sy
    glavna = kit.mat_boja('Most · ' + m['ime'], tuple(m['boja']), 0.6)
    asfalt = kit.mat_boja('Most · kolovoz', (0.22, 0.22, 0.23), 0.9)
    granica = (m['kolovoz_modela'] + 0.6) * sz
    for _, me in dijelovi:
        me.transform(Matrix.Diagonal((sx, sy, sz, 1)) @ pomak)
        cesta = [bool(mat and mat.name.startswith('Road')) for mat in me.materials]
        # plohe ceste (po materijalu ili okrenute gore u visini kolovoza) su asfalt, ostalo konstrukcija
        novo = [1 if (p.material_index < len(cesta) and cesta[p.material_index])
                or (p.normal.z > 0.95 and p.center.z < granica and p.area > 0.5 and 'dno' not in m) else 0 for p in me.polygons]
        me.materials.clear(); me.materials.append(glavna); me.materials.append(asfalt)
        for p, i in zip(me.polygons, novo): p.material_index = i
    smjer = b - a
    sredina = (a + b) / 2
    kol = D.collections.new(m['ime']); bpy.context.scene.collection.children.link(kol)
    for ime_, me in dijelovi:
        novi = D.objects.new(m['ime'] + ' · ' + ime_, me)
        novi.location = (sredina.x, sredina.y, vrh_ceste - m['kolovoz_modela'] * sz)
        novi.rotation_euler = (0, 0, math.atan2(smjer.y, smjer.x) - math.pi / 2)
        kol.objects.link(novi)
    # vlastita ploča: betonski nosač, ograda s obje strane i po potrebi stubovi
    rm = k['rampe_mostova']['mostovi'][m['osm']]
    pts = [(p[0], -p[1], p[2] - k['z_ref']) for p in t]
    sirina = rm['sirina'] + 2 * rm['trotoar'] + 0.8
    ploca = kit.Mreza(m['ime'] + ' · ploča'); beton = (0.60, 0.59, 0.55); ograda = (0.78, 0.79, 0.80)
    kit.traka(ploca, pts, sirina, -0.05, beton, debljina=0.9)
    norm = kit._normale(pts)
    for st in (-1, 1):
        rub = [Vector(p) + Vector((nn.x, nn.y, 0)) * (st * (sirina / 2 - 0.15)) for p, nn in zip(pts, norm)]
        for p, q in zip(rub[:-1], rub[1:]):
            dd = q - p; ang = math.atan2(dd.y, dd.x); c = (p + q) / 2
            ploca.kutija(c.x, c.y, c.z + 1.05, dd.length, 0.14, 0.14, ang, ograda)
            ploca.kutija(c.x, c.y, c.z - 0.05, dd.length, 0.30, 0.35, ang, beton)
            ploca.kutija(p.x, p.y, p.z + 0.2, 0.16, 0.16, 0.9, ang, ograda)
    nosaci = m.get('stubovi', 0)
    if nosaci:                                          # rešetkasti most: upornjaci na krajevima i stubovi između
        dno = k['teren']['nivo_vode'] - k['z_ref'] - 2.5
        for i_ in range(nosaci):
            u_ = 0.04 + 0.92 * i_ / max(1, nosaci - 1)
            p = a.lerp(b, u_)
            ploca.kutija(p.x, p.y, dno, 2.2, sirina - 1.2, (kota - 0.9) - dno, math.atan2(smjer.y, smjer.x), beton)
    ploca.objekat(kol, kit.mat_atribut('Most · ploča', 0.8))
    log('most', m['ime'], 'dužina %.1f m' % smjer.length, '| kota %.2f' % kota)
