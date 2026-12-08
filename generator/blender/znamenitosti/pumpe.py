# Faza znamenitosti (generator): ostale benzinske pumpe (INA, EP, CAT, Čavkunović, Prodist), po
# satelitu i Street Viewu, istim postupkom kao HIFA (hifa.py): nadstrešnica s aparatima iz preuzetog
# modela (modeli/, nije u gitu) obojena u boje pumpe; rubovi, natpisi, totem s cijenama, prodavnica,
# plato i auta su dodani ovdje. Bez fajla modela nadstrešnica se slaže od kutija.
import bpy, bmesh, os, sys, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, putanja, log
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from dijelovi import ploha_po_terenu, smjer_ccw

D = bpy.data; k = konfig(); K = k['pumpe']
BIJELO = (0.86, 0.87, 0.86); BETON = (0.52, 0.51, 0.49); SIVO = (0.34, 0.35, 0.37); STAKLO = (0.10, 0.16, 0.22)
CRNO = (0.018, 0.018, 0.022); METAL = (0.62, 0.63, 0.65)
AUTA = [(0.05, 0.06, 0.08), (0.75, 0.76, 0.78), (0.52, 0.05, 0.05), (0.06, 0.14, 0.35)]

col = D.collections.new('Pumpe'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
def B(p): return Vector((p[0], -p[1]))                  # lokalno (x, z) -> Blender (x, y)

# --- preuzeti model: mreža se učita jednom, a dijeli i boji za svaku pumpu --------------------------
model = putanja(k['hifa']['model']); osnova = None
if os.path.exists(model):
    prije = set(D.objects)
    bpy.ops.import_scene.fbx(filepath=model)
    uvezeno = [o for o in D.objects if o not in prije]
    bpy.context.view_layer.update()
    ob = next(o for o in uvezeno if o.type == 'MESH')
    osnova = ob.data.copy(); osnova.transform(ob.matrix_world)
    imena = [(m.name.split('.')[0] if m else '') for m in osnova.materials]
    for o in uvezeno: D.objects.remove(o)
else:
    log('nema modela pumpe:', k['hifa']['model'])

def mat(rgb): return kit.mat_boja('Pumpa · %02d %02d %02d' % tuple(int(c * 99) for c in rgb), tuple(rgb), 0.55)

def nadstresnica(P, boja, stub_boja):
    BOJE = {'white metal dirty': stub_boja, 'border': BETON, 'glass': STAKLO, 'windows': STAKLO, 'goals': METAL,
            'plastic grey scratched': SIVO, 'light grey panels tiled': BIJELO, 'light grey panels': BIJELO,
            'red panels tiled': boja, 'red panels': boja, 'dark grey panels': SIVO, 'metal scratched': METAL,
            'metal polished dirty': METAL, 'screen': CRNO, 'plastic red': boja, 'plastik orange': boja,
            'plastik green': BIJELO, 'plastik white': boja, 'scratched paint': boja, 'paving': BETON, 'base wall dirt': SIVO}
    bm = bmesh.new(); bm.from_mesh(osnova)
    def ostaje(c): return c.y >= -18 and c.x <= 4 and not (c.y > 2.6 and c.z < 4.4)   # bez stuba, garaže i prodavnice
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not ostaje(f.calc_center_median())], context='FACES')
    me = D.meshes.new('Pumpa · ' + P['ime']); bm.to_mesh(me); bm.free()
    for ime in imena: me.materials.append(mat(BOJE.get(ime, SIVO)))
    vs = [v.co for v in me.vertices]
    lo = Vector([min(c[i] for c in vs) for i in range(3)]); hi = Vector([max(c[i] for c in vs) for i in range(3)])
    me.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    me.transform(Matrix.Diagonal(((P['sirina'] - 0.4) / (hi.x - lo.x), (P['duzina'] - 0.4) / (hi.y - lo.y), 5.4 / (hi.z - lo.z), 1)))
    return me

def natpis(ime, tekst, x, y, z, normala, visina, sirina, rgb):
    t = D.curves.new(ime, 'FONT'); t.body = tekst; t.size = visina; t.align_x = 'CENTER'; t.align_y = 'CENTER'
    t.extrude = 0.06; t.offset = visina * 0.025
    o = D.objects.new(ime, t); col.objects.link(o); o.location = (x, y, z)
    o.rotation_euler = (math.pi / 2, 0, math.atan2(normala.y, normala.x) + math.pi / 2)
    bpy.context.view_layer.update()
    if o.dimensions.x > sirina: s = sirina / o.dimensions.x; o.scale = (s, s, 1)
    t.materials.append(kit.mat_boja('Pumpa · slova %.2f %.2f %.2f' % tuple(rgb), tuple(rgb), 0.4, emit=0.25))

def pumpa(P):
    C = B(P['centar']); u = B(P['smjer']).normalized(); n = B(P['prema_cesti']).normalized()
    ang = math.atan2(u.y, u.x); z0 = zt(C.x, C.y) + 0.05
    DUZ, SIR = P['duzina'], P['sirina']
    rub, pruga, slova, stub = P['rub'], P['pruga'], P['slova'], P.get('stubovi', BIJELO)
    m = kit.Mreza('Pumpa · dijelovi ' + P['ime'])
    def kutija(p, z, uz, pop, h, rgb, a=ang): m.kutija(p.x, p.y, z0 + z, uz, pop, h, a, tuple(rgb))
    # asfaltirani prilaz i prolaz oko pumpe (ako je zadan), betonska ploča pod nadstrešnicom preko njega
    if P.get('asfalt'):
        ploha_po_terenu(m, smjer_ccw([B(p) for p in P['asfalt']]), lambda p: zt(p.x, p.y) + 0.08, kit.boja('asfalt'), 1.5)
    # plato (leži na terenu)
    pu, pv0, pv1 = P.get('plato', [DUZ + 14, -(SIR / 2 + 5), SIR / 2 + 5])[:3]
    nu, nv = max(2, int(pu / 3)), max(2, int((pv1 - pv0) / 3))
    for i in range(nu):
        for j in range(nv):
            q = []
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = C + u * (-pu / 2 + pu * (i + di) / nu) + n * (pv0 + (pv1 - pv0) * (j + dj) / nv)
                q.append((p.x, p.y, zt(p.x, p.y) + 0.09))
            if (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[0])).z < 0: q.reverse()
            m.poly(q, kit.boja('asfalt') if P.get('plato_asfalt') else BETON)
    if osnova:
        o = D.objects.new('Pumpa · ' + P['ime'], nadstresnica(P, tuple(P['aparati']), tuple(stub))); col.objects.link(o)
        o.location = (C.x, C.y, zt(C.x, C.y)); o.rotation_euler = (0, 0, ang - math.pi / 2)
    else:
        for s in (-1, 1): kutija(C + u * s * DUZ * 0.3, 0.0, 0.5, 0.5, 5.4, stub)
    # rubovi nadstrešnice i krov
    vrh = 4.1
    for s in (-1, 1):
        kutija(C + n * s * SIR / 2, vrh, DUZ + 0.3, 0.3, 1.5, rub); kutija(C + n * s * (SIR / 2 + 0.05), vrh, DUZ + 0.4, 0.3, 0.34, pruga)
        kutija(C + u * s * DUZ / 2, vrh, 0.3, SIR + 0.3, 1.5, rub); kutija(C + u * s * (DUZ / 2 + 0.05), vrh, 0.3, SIR + 0.4, 0.34, pruga)
    kutija(C, 5.4, DUZ, SIR, 0.18, P.get('krov', (0.55, 0.56, 0.57)))
    for s in (-1, 1):                                    # natpis na sve četiri strane
        for p, nor, L in ((C + u * s * (DUZ / 2 + 0.24), u * s, SIR), (C + n * s * (SIR / 2 + 0.24), n * s, DUZ)):
            natpis('Pumpa · %s natpis' % P['ime'], P['natpis'], p.x, p.y, z0 + vrh + 0.95, nor, 1.1, L * 0.6, slova)
    # totem s cijenama
    T = B(P['totem']); tz = zt(T.x, T.y)
    m.kutija(T.x, T.y, tz, 2.0, 0.55, 8.0, ang + math.pi / 2, tuple(P['totem_boja']))
    for i in range(3):
        m.kutija(T.x, T.y, tz + 1.8 + i * 1.15, 1.7, 0.62, 0.8, ang + math.pi / 2, CRNO)
        for s in (-1, 1):
            q = T + u * s * 0.33
            natpis('Pumpa · cijena', ('2.67', '2.71', '1.43')[i], q.x, q.y, tz + 2.2 + i * 1.15, u * s, 0.55, 1.5, BIJELO)
    for s in (-1, 1):
        q = T + u * s * 0.33
        natpis('Pumpa · totem', P['natpis'], q.x, q.y, tz + 6.6, u * s, 0.9, 1.8, slova)
    # prodavnica: [centar x, z, duzina, dubina, visina]
    S = P.get('prodavnica')
    if S:
        c = B(S[:2]); a, b, H = S[2], S[3], S[4]; zid = tuple(P.get('zid', BIJELO))
        zz = zt(c.x, c.y) - z0
        kutija(c, zz - 0.4, a, b, H + 0.4, zid); kutija(c, zz + H, a + 0.4, b + 0.4, 0.5, rub)
        kutija(c, zz + H + 0.5, a - 0.5, b - 0.5, 0.06, (0.40, 0.41, 0.43))
        for s in (-1, 1):
            kutija(c + n * s * (b / 2 + 0.03), zz + 0.4, a * 0.82, 0.08, 2.3, STAKLO)
            for i in range(int(a / 2.5) + 1):
                kutija(c + u * (-a * 0.41 + i * a * 0.82 / max(1, int(a / 2.5))) + n * s * (b / 2 + 0.08), zz + 0.4, 0.12, 0.06, 2.3, zid)
            if H > 5: kutija(c + n * s * (b / 2 + 0.03), zz + 3.8, a * 0.82, 0.08, 1.5, STAKLO)
        p = c + n * (b / 2 + 0.3)
        natpis('Pumpa · prodavnica', P['natpis'], p.x, p.y, zt(c.x, c.y) + H + 0.25, n, 0.5, a * 0.6, slova)
    # auta pod nadstrešnicom
    for i, (s, t) in enumerate(((-DUZ * 0.22, SIR * 0.3), (DUZ * 0.2, -SIR * 0.26))):
        p = C + u * s + n * t
        kutija(p, 0.3, 4.3, 1.9, 0.75, AUTA[(len(P['ime']) + i) % 4]); kutija(p - u * 0.3, 1.05, 2.2, 1.7, 0.65, STAKLO)
    m.objekat(col, kit.mat_atribut('Pumpa · dijelovi', 0.55))
    log(P['ime'], 'kod (%.0f, %.0f)' % tuple(P['centar']), '| tlo %.2f' % z0)

for P in K['popis']: pumpa(P)
