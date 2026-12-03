# Faza znamenitosti (generator): benzinska pumpa HIFA Petrol na Bulevaru 7. korpusa, po fotografijama.
# Nadstrešnica s aparatima, stub s cijenama i garaža dolaze iz preuzetog modela (modeli/, nije u
# gitu), obojeni u boje pumpe; rubovi nadstrešnice, natpis, znak "hp" i bijela kuća iza su dodani ovdje.
# Tlocrt prati OSM zgrade koje pumpa zamjenjuje. Bez fajla modela crtaju se samo dodani dijelovi.
import bpy, bmesh, os, sys, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, putanja, log
import kit

D = bpy.data; k = konfig(); K = k['hifa']
CRNO = (0.018, 0.018, 0.022); CRVENO = (0.72, 0.028, 0.02); BIJELO = (0.88, 0.88, 0.86); BETON = (0.52, 0.51, 0.49)
SIVO = (0.34, 0.35, 0.37); STAKLO = (0.10, 0.16, 0.22); KROV = (0.70, 0.71, 0.72)

col = D.collections.new('HIFA Petrol'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0

def B(p): return Vector((p[0], -p[1]))                  # lokalno (x, z) -> Blender (x, y)
C = B(K['nadstresnica']['centar'])
u = B(K['smjer']).normalized()                          # niz cestu (prema jugoistoku)
n = B(K['prema_cesti']).normalized()
ANG = math.atan2(u.y, u.x) - math.pi / 2                # model: duža os po Y
z0 = zt(C.x, C.y) + 0.05
DUZ, SIR = K['nadstresnica']['duzina'], K['nadstresnica']['sirina']
m = kit.Mreza('HIFA · dijelovi')
def kutija(p, z, uzduz, poprijeko, h, rgb):
    """kutija poravnata s cestom: 'uzduz' po smjeru u, 'poprijeko' po n"""
    m.kutija(p.x, p.y, z0 + z, uzduz, poprijeko, h, math.atan2(u.y, u.x), rgb)

# --- dijelovi preuzetog modela ----------------------------------------------------------------------
BOJE = {'white metal dirty': BIJELO, 'border': BETON, 'glass': STAKLO, 'windows': STAKLO, 'goals': (0.72, 0.73, 0.74),
        'plastic grey scratched': SIVO, 'light grey panels tiled': BIJELO, 'light grey panels': BIJELO,
        'red panels tiled': CRVENO, 'red panels': CRVENO, 'dark grey panels': CRNO, 'metal scratched': (0.62, 0.63, 0.65),
        'metal polished dirty': (0.62, 0.63, 0.65), 'screen': CRNO, 'plastic red': CRVENO, 'plastik orange': CRVENO,
        'plastik green': BIJELO, 'plastik white': CRVENO, 'scratched paint': CRVENO, 'paving': BETON, 'base wall dirt': SIVO}
model = putanja(K['model'])
H_NADSTR = 5.4
if os.path.exists(model):
    prije = set(D.objects)
    bpy.ops.import_scene.fbx(filepath=model)
    uvezeno = [o for o in D.objects if o not in prije]
    bpy.context.view_layer.update()
    ob = next(o for o in uvezeno if o.type == 'MESH')
    osnova = ob.data.copy(); osnova.transform(ob.matrix_world)
    for o in uvezeno: D.objects.remove(o)
    for i, mat in enumerate(osnova.materials):
        ime = mat.name.split('.')[0] if mat else ''
        b = BOJE.get(ime, SIVO)
        osnova.materials[i] = kit.mat_boja('HIFA · %02d %02d %02d' % tuple(int(c * 99) for c in b), b, 0.55)

    def skupina(c):
        if c.y < -18: return 'stub'
        if c.x > 4: return 'garaza'
        if c.y > 2.6 and c.z < 4.4: return 'prodavnica'   # zamjenjuje je kuća sa slike
        return 'nadstresnica'
    def dio(ime):
        bm = bmesh.new(); bm.from_mesh(osnova)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if skupina(f.calc_center_median()) != ime], context='FACES')
        me = D.meshes.new('HIFA · ' + ime); bm.to_mesh(me); bm.free()
        for mat in osnova.materials: me.materials.append(mat)
        return me
    def postavi(ime, mjesto, rot, duz=None, sir=None, vis=None):
        me = dio(ime)
        if not me.vertices: log('prazan dio', ime); return
        vs = [v.co for v in me.vertices]
        lo = Vector([min(c[i] for c in vs) for i in range(3)]); hi = Vector([max(c[i] for c in vs) for i in range(3)])
        me.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
        S = Matrix.Diagonal(((sir / (hi.x - lo.x)) if sir else 1, (duz / (hi.y - lo.y)) if duz else 1, (vis / (hi.z - lo.z)) if vis else 1, 1))
        me.transform(S)
        o = D.objects.new('HIFA · ' + ime, me); col.objects.link(o)
        o.location = (mjesto.x, mjesto.y, zt(mjesto.x, mjesto.y)); o.rotation_euler = (0, 0, rot)
    postavi('nadstresnica', C, ANG, duz=DUZ - 0.4, sir=SIR - 0.4, vis=H_NADSTR)
    postavi('stub', B(K['stub']), ANG, vis=7.5)
    g = K['garaza']
    postavi('garaza', B(g['centar']), math.atan2(u.y, u.x) + math.pi / 2, duz=g['dubina'], sir=g['sirina'], vis=4.6)
else:
    log('nema modela pumpe:', K['model'])
    for s in (-1, 1):
        kutija(C + u * s * DUZ * 0.3, 0.0, 0.5, 0.5, H_NADSTR, BIJELO)

# --- rubovi nadstrešnice: crni pojas i crvena pruga -------------------------------------------------
vrh = H_NADSTR - 1.3
for s in (-1, 1):
    kutija(C + n * s * SIR / 2, vrh, DUZ + 0.3, 0.3, 1.5, CRNO); kutija(C + n * s * (SIR / 2 + 0.05), vrh, DUZ + 0.4, 0.3, 0.34, CRVENO)
    kutija(C + u * s * DUZ / 2, vrh, 0.3, SIR + 0.3, 1.5, CRNO); kutija(C + u * s * (DUZ / 2 + 0.05), vrh, 0.3, SIR + 0.4, 0.34, CRVENO)
kutija(C, H_NADSTR, DUZ, SIR, 0.18, (0.26, 0.27, 0.29))

# --- bijela kuća iza: visoki zabat, prozori, vanjske stepenice --------------------------------------
KU = K['kuca']
c = B(KU['centar']); a, b_ = KU['duzina'] / 2, KU['sirina'] / 2; ZID, SLJ = 6.4, 9.6
def P(s, t, z): p = c + u * s + n * t; return (p.x, p.y, z0 + z)
def ploha(pts, rgb):
    m.poly(pts, rgb); m.poly(pts[::-1], rgb)
for t in (-b_, b_):
    ploha([P(-a, t, -0.5), P(a, t, -0.5), P(a, t, ZID), P(-a, t, ZID)], BIJELO)
for s in (-a, a):
    ploha([P(s, -b_, -0.5), P(s, b_, -0.5), P(s, b_, ZID), P(s, 0, SLJ), P(s, -b_, ZID)], BIJELO)
for t in (-b_ - 0.3, b_ + 0.3):
    ploha([P(-a - 0.2, t, ZID - 0.1), P(a + 0.2, t, ZID - 0.1), P(a + 0.2, 0, SLJ + 0.1), P(-a - 0.2, 0, SLJ + 0.1)], KROV)
for i in range(3):
    s = -a + 2.0 + i * (a * 2 - 4.0) / 2
    for z in (1.0, 4.0):
        kutija(c + u * s + n * (b_ + 0.03), z, 1.4, 0.08, 1.4, STAKLO)
    kutija(c + u * (a + 0.03) + n * (-b_ + 2.0 + i * (b_ * 2 - 4.0) / 2), 4.0, 0.08, 1.2, 1.3, STAKLO)
for i in range(10):                                     # stepenice uz jugoistočni zid
    kutija(c + u * (a + 0.7) + n * (-b_ + 0.5 + i * 0.55), 0.0, 1.2, 0.55, 3.2 - i * 0.30, BIJELO)

# --- plato, auta pod nadstrešnicom i boce plina ------------------------------------------------------
nu, nt = 13, 7
for i in range(nu):
    for j in range(nt):
        q = []
        for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
            s = -17 + 34 * (i + di) / nu; t = -9 + 15 * (j + dj) / nt
            p = C + u * s + n * t; q.append((p.x, p.y, zt(p.x, p.y) + 0.07))
        a_, b2, cc = Vector(q[0]), Vector(q[1]), Vector(q[2])
        if (b2 - a_).cross(cc - a_).z < 0: q.reverse()
        m.poly(q, BETON)
for s, t, boja in ((-3.5, 3.4, (0.03, 0.05, 0.30)), (3.0, -2.6, (0.75, 0.76, 0.78))):
    p = C + u * s + n * t
    kutija(p, 0.3, 4.3, 1.9, 0.75, boja); kutija(p - u * 0.3, 1.05, 2.2, 1.7, 0.65, STAKLO)
for i in range(6):
    p = B(K['garaza']['centar']) + u * 5.2 + n * (-3.0 + i * 0.9)
    kutija(p, 0.0, 0.7, 0.75, 1.3, CRVENO)
m.objekat(col, kit.mat_atribut('HIFA · dijelovi', 0.55))

# --- natpis i znak ----------------------------------------------------------------------------------
def natpis(ime, tekst, mjesto, normala, velicina, rgb, nagib=0.0):
    t = D.curves.new(ime, 'FONT'); t.body = tekst; t.size = velicina; t.align_x = 'CENTER'; t.align_y = 'CENTER'
    t.extrude = 0.06; t.offset = velicina * 0.025; t.shear = nagib
    o = D.objects.new(ime, t); col.objects.link(o)
    o.location = (mjesto.x, mjesto.y, z0 + vrh + 0.92)
    o.rotation_euler = (math.pi / 2, 0, math.atan2(normala.y, normala.x) + math.pi / 2)
    t.materials.append(kit.mat_boja('HIFA · slova', rgb, 0.4, emit=0.25))
for s in (-1, 1):
    natpis('HIFA · natpis %d' % s, 'HIFA PETROL', C + u * s * (DUZ / 2 + 0.24), u * s, 1.15, CRVENO)
    natpis('HIFA · znak %d' % s, 'hp', C + n * s * (SIR / 2 + 0.24), n * s, 2.0, CRVENO, nagib=0.45)
log('HIFA Petrol kod (%.0f, %.0f)' % tuple(K['nadstresnica']['centar']), '| tlo %.2f' % z0)
