# Faza znamenitosti (generator): mostovi iz preuzetih modela (mapa modeli/, nije u gitu jer licenca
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
    # poravnaj: model ima luk; visine se rastegnu tako da gornja ploča bude ravna, a dno ostane na nuli
    if 'poravnaj' in m:
        ploca = next(me for ime_, me in dijelovi if ime_.startswith(m['poravnaj']))
        vrh = {}
        for v in ploca.vertices:
            i = round(v.co.y / 12); vrh[i] = max(vrh.get(i, -1e9), v.co.z)
        kljucevi = sorted(vrh); ys = [i * 12 for i in kljucevi]; zs = [vrh[i] for i in kljucevi]
        najvise = max(zs)
        for _, me in dijelovi:
            for v in me.vertices:
                v.co.z *= najvise / float(np.interp(v.co.y, ys, zs))
    # model: dužina po Y, širina po X; sredina u ishodište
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
    log('most', m['ime'], 'dužina %.1f m' % smjer.length, '| kota %.2f' % kota)
