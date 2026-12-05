# Faza znamenitosti (generator). Preneseno iz scripts/blender-popravke/trg-ljiljana-park-parking.py;
# radi na sceni koju gradi generator/blender/scena.py (teren je objekat "Teren").
# Park Generala Mehmeda Alagića, fontana kod BH Pošte i parking uz Sanu (OSM w41416263).
# Prema Street Viewu (avgust 2024) i fotografijama 08-10:
# - park je u nivou Titove; prema kružnom toku ga dijele dugačke niske bijele betonske žardinjere
#   s cvijećem uz trotoar (na zapadnoj natpis "MEHMED ALAGIĆ"); bez okruglih gredica
# - portal od sivog kamena s natpisom na istočnom dijelu južne ivice (prema Pošti)
# - klupe i niske svjetiljke uz staze, velika stara stabla (postojeća)
# - fontana kod Pošte: okrugli bazen obložen kamenom
# - parking je ~2 m ispod ceste na izlazu s mosta: potporni zid s ogradom, asfalt, linije, auta
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data
random.seed(7)
COLN = 'Trg Ljiljana · park i parking'
col = D.collections.get(COLN)
if col:
    for o in list(col.objects): D.objects.remove(o, do_unlink=True)
else:
    col = D.collections.new(COLN); bpy.context.scene.collection.children.link(col)

def bvh(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
TB = bvh([D.objects['Teren']])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
def mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1); return m
M_BETON = mat('Park · bijeli beton', (0.86, 0.86, 0.83))
M_CVIJ = [mat('Park · cvijeće ' + n, c) for n, c in [('narandžasto', (0.90, 0.50, 0.08)), ('crveno', (0.75, 0.10, 0.10)), ('žuto', (0.92, 0.78, 0.15))]]
M_NATPIS = mat('Park · natpis', (0.20, 0.22, 0.25))
M_GRANIT = mat('Park · sivi granit', (0.45, 0.46, 0.48), 0.5)
M_TABLA = mat('Park · tabla portala', (0.90, 0.90, 0.88))
M_KAMEN = mat('Park · kamen fontane', (0.80, 0.78, 0.72))
M_VODA = mat('Park · voda', (0.30, 0.55, 0.65), 0.05)
M_KOCKA = mat('Fontana · kocka', (0.55, 0.53, 0.50))
M_DRVO = mat('Park · klupa drvo', (0.45, 0.28, 0.15))
M_METAL = mat('Park · klupa metal', (0.15, 0.15, 0.16), 0.4, 0.6)
M_ASF = mat('Parking · asfalt', (0.20, 0.20, 0.21))
M_LIN = mat('Parking · linije', (0.92, 0.92, 0.90))
M_ZID = mat('Parking · potporni zid', (0.66, 0.65, 0.62))
M_OGR = mat('Parking · ograda', (0.78, 0.79, 0.80), 0.4, 0.6)
M_STUB = mat('Rasvjeta · siva', (0.55, 0.56, 0.58), 0.4, 0.6)
M_TANJIR = mat('Rasvjeta · tanjir', (0.20, 0.21, 0.22), 0.5, 0.5)
M_SVJETLO = mat('Rasvjeta · svjetlo', (0.95, 0.92, 0.80), 0.2, 0.0, 2.0)
CAR = [mat('Auto · ' + n, c, 0.35, 0.3) for n, c in [('bijeli', (0.9, 0.9, 0.9)), ('crni', (0.05, 0.05, 0.06)),
       ('srebrni', (0.6, 0.62, 0.64)), ('plavi', (0.10, 0.20, 0.45)), ('crveni', (0.55, 0.06, 0.05)), ('sivi', (0.32, 0.33, 0.35))]]
M_ASTAKLO = mat('Auto · staklo', (0.06, 0.08, 0.10), 0.1)

def obj(name, bm, m):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for mm in (m if isinstance(m, list) else [m]): me.materials.append(mm)
    o = D.objects.new(name, me); col.objects.link(o); return o
def cube(bm, c, s, rot=0.0, mi=0):
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=g['verts'])
    bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(rot, 3, 'Z'))
    bmesh.ops.translate(bm, verts=g['verts'], vec=c)
    for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi
def cyl(bm, c, r, h, seg=24, mi=0, r2=None):
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, verts=g['verts'], vec=(c[0], c[1], c[2] + h / 2))
    for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi

# --- žardinjere uz južnu ivicu parka (duž trotoara) -----------------------------------------
EDGE = [(-10.5, -175.3), (13.0, -174.8), (34.0, -174.4), (39.5, -172.0), (44.0, -167.5)]   # OSM ivica parka, malo unutra
bm = bmesh.new()
L = 4.2; GAP = 0.6; k = 0
GATE_X = 33.0
for i in range(len(EDGE) - 1):
    a = Vector(EDGE[i]); b = Vector(EDGE[i + 1]); d = b - a; ln = d.length; d.normalize()
    ang = math.atan2(d.y, d.x); t = 0.3
    while t + L <= ln + 0.2:
        c = a + d * (t + L / 2)
        if abs(c.x - GATE_X) < 4.0 and i == 1: t += L + GAP; continue      # prostor za portal
        z = zt(c.x, c.y)
        cube(bm, (c.x, c.y, z + 0.32), (L, 1.0, 0.64), ang, 0)
        cube(bm, (c.x, c.y, z + 0.68), (L - 0.25, 0.75, 0.16), ang, 1 + (k % 3))
        if k == 0:   # natpis MEHMED ALAGIĆ na prvoj žardinjeri
            n = Vector((d.y, -d.x))
            p = c + n * 0.51
            cube(bm, (p.x, p.y, z + 0.32), (3.4, 0.02, 0.22), ang, 4)
        k += 1; t += L + GAP
obj('Park · bijele žardinjere s cvijećem', bm, [M_BETON] + M_CVIJ + [M_NATPIS]); n_zard = k

# --- portal parka (fotografija 10) ---------------------------------------------------------
a = Vector(EDGE[1]); b = Vector(EDGE[2]); d = (b - a).normalized(); ang = math.atan2(d.y, d.x)
GC = a + d * ((GATE_X - a.x) / max(1e-6, d.x)) + Vector((d.y, -d.x)) * 0.2
gz = zt(GC.x, GC.y)
bm = bmesh.new()
for s in (-1, 1):
    p = GC + d * (s * 2.0)
    cube(bm, (p.x, p.y, gz + 2.0), (0.75, 0.75, 4.0), ang)
cube(bm, (GC.x, GC.y, gz + 4.35), (4.9, 0.9, 0.7), ang)
n = Vector((d.y, -d.x))
for s in (1, -1):
    p = GC + n * (0.46 * s)
    cube(bm, (p.x, p.y, gz + 4.35), (4.2, 0.03, 0.45), ang, 1)
obj('Park · portal s natpisom', bm, [M_GRANIT, M_TABLA])

# --- klupe i niske svjetiljke uz staze -------------------------------------------------------
bm = bmesh.new()
for (x, y, rot) in [(15.2, -155, 90), (10.8, -150, 90), (15.2, -138, 90), (0, -162.2, 0), (-10, -162.0, 0), (25, -158.6, 10), (-17.5, -140, 90), (30, -125, 5)]:
    z = zt(x, y); r = math.radians(rot)
    cube(bm, (x, y, z + 0.45), (1.8, 0.45, 0.07), r, 0)
    off = Matrix.Rotation(r, 3, 'Z') @ Vector((0, 0.22, 0))
    cube(bm, (x + off.x, y + off.y, z + 0.75), (1.8, 0.06, 0.4), r, 0)
    for s in (-0.75, 0.75):
        l = Matrix.Rotation(r, 3, 'Z') @ Vector((s, 0, 0))
        cube(bm, (x + l.x, y + l.y, z + 0.22), (0.06, 0.45, 0.45), r, 1)
obj('Park · klupe', bm, [M_DRVO, M_METAL])
bm = bmesh.new()
for (x, y) in [(11.5, -168), (14.5, -156), (11.5, -140), (14.5, -126), (-5, -164.5), (30, -162.5), (-17.5, -150), (-17.5, -128)]:
    z = zt(x, y); h = 3.6
    cyl(bm, (x, y, z), 0.06, h, 8, 0)
    cyl(bm, (x, y, z + h - 0.3), 0.1, 0.3, 8, 2)
    cyl(bm, (x, y, z + h), 0.42, 0.08, 16, 1, r2=0.32)
obj('Park · svjetiljke', bm, [M_STUB, M_TANJIR, M_SVJETLO])

# --- fontana kod BH Pošte (OSM krug staza oko (65, 196)) -----------------------------------
PX, PY = 65.0, -196.0
pz = zt(PX, PY)
bm = bmesh.new()
cyl(bm, (PX, PY, pz - 0.05), 5.5, 0.12, 32, 2)
cyl(bm, (PX, PY, pz), 3.6, 0.75, 32, 0)
cyl(bm, (PX, PY, pz + 0.6), 3.25, 0.2, 32, 1)
for k in range(8):
    a_ = k * math.pi / 4
    cyl(bm, (PX + math.cos(a_) * 1.9, PY + math.sin(a_) * 1.9, pz + 0.6), 0.08, 1.1, 6, 1, r2=0.02)
cyl(bm, (PX, PY, pz + 0.6), 0.12, 1.8, 8, 1, r2=0.03)
obj('Fontana kod Pošte', bm, [M_KAMEN, M_VODA, M_KOCKA])
bm = bmesh.new()                                    # bijeli kameni stubići oko bazena
for k in range(8):
    a_ = k * math.pi / 4 + math.pi / 8
    x, y = PX + math.cos(a_) * 5.0, PY + math.sin(a_) * 5.0
    cube(bm, (x, y, zt(x, y) + 1.05), (0.45, 0.45, 2.1), a_)
obj('Fontana kod Pošte · stubići', bm, M_BETON)

# --- parking uz rijeku ----------------------------------------------------------------------
PK = [(x, -z) for x, z in [(-47.1,188.1),(-35.0,186.9),(-25.4,191.6),(-13.4,203.0),(-12.5,205.0),(-47.1,218.7)]]
def inpoly(x, y, P_):
    h = False
    for i in range(len(P_)):
        (ax, ay), (bx, by) = P_[i-1], P_[i]
        if (ay > y) != (by > y) and x < ax + (bx-ax)*(y-ay)/(by-ay): h = not h
    return h
def dseg(x, y, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L_ = dx*dx+dy*dy
    t = 0 if L_ == 0 else max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/L_))
    return math.hypot(x-ax-t*dx, y-ay-t*dy)
def dedge(x, y): return min(dseg(x, y, PK[i-1], PK[i]) for i in range(len(PK)))
S = 0.5
bm = bmesh.new(); vid = {}
def vv(i, j):
    if (i, j) not in vid:
        x = -48 + i * S; y = -220 + j * S; vid[(i, j)] = bm.verts.new((x, y, zt(x, y) + 0.04))
    return vid[(i, j)]
for i in range(int(37 / S)):
    for j in range(int(34 / S)):
        x = -48 + (i + .5) * S; y = -220 + (j + .5) * S
        if inpoly(x, y, PK) and dedge(x, y) > 0.6: bm.faces.new((vv(i, j), vv(i + 1, j), vv(i + 1, j + 1), vv(i, j + 1)))
obj('Parking uz Sanu · asfalt', bm, M_ASF)
# potporni zid i ograda prema cesti (sjeverna i sjeveroistočna ivica)
WALL = PK[0:5]
bm = bmesh.new(); bmo = bmesh.new()
for i in range(len(WALL) - 1):
    a = Vector(WALL[i]); b = Vector(WALL[i + 1]); d = b - a; ln = d.length; d.normalize()
    nrm = Vector((d.y, -d.x))
    if inpoly(*(((a + b) / 2) + nrm * 2.0), PK): nrm = -nrm            # normala prema cesti
    ang = math.atan2(d.y, d.x); n = max(1, int(ln / 1.5))
    for k in range(n):
        c = a + d * ((k + 0.5) * ln / n)
        top = zt(*(c + nrm * 1.2)); bot = zt(*(c - nrm * 1.2))
        if top - bot < 0.3: continue
        p = c + nrm * 0.2
        cube(bm, (p.x, p.y, (top + bot) / 2 - 0.2), (ln / n + 0.02, 0.4, top - bot + 0.4), ang)
        cube(bmo, (p.x, p.y, top + 1.0), (ln / n + 0.02, 0.05, 0.06), ang)
        cube(bmo, (p.x, p.y, top + 0.5), (ln / n + 0.02, 0.04, 0.04), ang)
        cube(bmo, (p.x, p.y, top + 0.5), (0.05, 0.05, 1.0), ang)
obj('Parking uz Sanu · potporni zid', bm, M_ZID)
obj('Parking uz Sanu · ograda', bmo, M_OGR)
# mjesta i auta: 2 dvostruka reda, prolaz ~6 m
bm_l = bmesh.new(); cars = []
for row_y, face in [(-195.0, -1), (-200.2, 1), (-208.0, -1), (-213.2, 1)]:
    x = -45.0
    while x < -14:
        ok = all(inpoly(x, row_y + face * s, PK) for s in (-2.5, 0, 2.5)) and dedge(x, row_y) > 1.2
        if ok:
            z = zt(x, row_y)
            cube(bm_l, (x - 1.25, row_y, z + 0.07), (0.1, 5.0, 0.02))
            if random.random() < 0.75: cars.append((x, row_y, z))
        x += 2.5
obj('Parking uz Sanu · linije', bm_l, M_LIN)
bm = bmesh.new()
for (x, y, z) in cars:
    mi = random.randrange(len(CAR))
    cube(bm, (x, y, z + 0.55), (1.75, 4.2, 0.75), 0, mi)
    cube(bm, (x, y + random.choice((-0.25, 0.25)), z + 1.18), (1.55, 2.2, 0.55), 0, len(CAR))
obj('Parking uz Sanu · auta', bm, CAR + [M_ASTAKLO])
# --- velika stara stabla u parku (satelit: gusta krošnja; Street View: lipe, borovi) -----------
PARKP = [(x, -z) for x, z in [(46.6,127.4),(40.3,123.9),(25.6,122.1),(15.0,121.4),(-18.8,119.2),(-18.9,123.3),(-19.4,163.1),(-19.5,173.7),(13.1,173.0),(34.0,172.6),(40.9,169.6),(45.4,164.7),(49.8,131.6)]]
STAZE = [[(x, -z) for x, z in w] for w in [
    [(-19,35),(-20,59),(-20,94),(-21,119),(-22,141),(-23,174),(-19,174),(13,173),(34,173),(41,170),(45,165),(50,132),(47,127),(40,124),(26,122),(15,121),(-19,119)],
    [(15,132),(11,131),(2,128),(-7,125),(-19,123)], [(15,121),(16,125),(15,132),(14,139),(13,151),(13,160),(13,166),(13,173)],
    [(27,161),(29,158),(33,156),(35,153),(33,147),(35,142),(36,139),(41,135),(45,133),(50,132)],
    [(41,170),(40,169),(36,165),(31,162),(27,161),(22,160),(17,159),(13,160)], [(13,166),(4,166),(-5,165),(-19,163)]]]
def dline(x, y, pts): return min(dseg(x, y, pts[i], pts[i + 1]) for i in range(len(pts) - 1))
veg = D.objects.get('Vegetacija'); old = []
if veg:
    for o in veg.children:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        old.append((sum(p.x for p in pts) / 8, sum(p.y for p in pts) / 8))
M_KRO = [mat('Park · krošnja ' + n, c) for n, c in [('tamna', (0.16, 0.36, 0.12)), ('svijetla', (0.28, 0.48, 0.16)), ('lipa', (0.22, 0.42, 0.13))]]
M_BOR = mat('Park · bor', (0.10, 0.25, 0.12))
M_DEB = mat('Park · deblo', (0.32, 0.22, 0.14))
bm = bmesh.new(); placed = []
cand = [(x + random.uniform(-2.5, 2.5), y + random.uniform(-2.5, 2.5)) for x in range(-16, 50, 7) for y in range(-171, -120, 7)]
for x, y in cand:
    if not inpoly(x, y, PARKP): continue
    if min(dline(x, y, w) for w in STAZE) < 2.8: continue
    if any(math.hypot(x - a, y - b) < 5.5 for a, b in old + placed): continue
    z = zt(x, y); placed.append((x, y))
    if random.random() < 0.2:      # bor
        cyl(bm, (x, y, z), 0.25, 4.0, 6, 0)
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=2.6, radius2=0.2, depth=9.0)
        bmesh.ops.translate(bm, verts=g['verts'], vec=(x, y, z + 3.0 + 4.5))
        for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = 4
    else:                           # lipa / javor
        h = random.uniform(5.0, 6.5); r = random.uniform(3.6, 4.8)
        cyl(bm, (x, y, z), 0.35, h + 1.0, 7, 0)
        for j in range(3):
            g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * random.uniform(0.7, 0.95))
            bmesh.ops.scale(bm, vec=(1, 1, 0.9), verts=g['verts'])
            bmesh.ops.translate(bm, verts=g['verts'], vec=(x + random.uniform(-1.3, 1.3), y + random.uniform(-1.3, 1.3), z + h + r * 0.6 + random.uniform(-0.6, 0.8)))
            mi = 1 + random.randrange(3)
            for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mi
obj('Park · velika stabla', bm, [M_DEB] + M_KRO + [M_BOR])
print('stabla u parku', len(placed))
print('auta', len(cars), 'žardinjera', n_zard)
print('SAVED')
