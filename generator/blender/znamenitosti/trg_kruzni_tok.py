# Faza znamenitosti (generator). Preneseno iz scripts/blender-popravke/trg-ljiljana-kruzni-tok.py;
# radi na sceni koju gradi generator/blender/scena.py (teren je objekat "Teren").
# Trg Ljiljana: ostrvo kružnog toka prema dronskim snimcima i fotografijama
# (reference/trg-ljiljana/01-03, 04-07, 11):
# - gusta tamnozelena živica uz cijeli rub ostrva
# - zapadni kraj (prema mostu): mali travnjak, pa popločana traka preko cijele širine (~9 m)
#   sa stelom "OSLOBODIOCIMA SANSKOG MOSTA" (reljef okrenut prema mostu), lavandom oko stele,
#   dva citylight panoa i jarbolom s bijelom zastavom
# - iza: travnjak s ljiljanom od narandžastog cvijeća u obrubu od šimšira (~17 x 12 m),
#   središnja latica prema steli (zapad), dva kruga od šimšira uz platou
# - 4 svjetiljke s okruglim tanjirom uz rub travnjaka; iste svjetiljke oko kružnog toka
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data
COLN = 'Trg Ljiljana · kružni tok'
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
M_ZIV = mat('Trg · živica', (0.07, 0.20, 0.05))
M_SIMSIR = mat('Trg · šimšir', (0.10, 0.27, 0.07))
M_CVIJECE = mat('Trg · narandžasto cvijeće', (0.80, 0.45, 0.08))
M_TRAVA = mat('Trg · trava ostrva', (0.24, 0.45, 0.12))
M_KOCKA = mat('Trg · siva kocka', (0.52, 0.50, 0.47))
M_LAVANDA = mat('Trg · lavanda', (0.50, 0.44, 0.70))
M_MRAMOR = mat('Trg · bijeli mramor', (0.88, 0.87, 0.84), 0.45)
M_PLOCA = mat('Trg · ploča s natpisom', (0.75, 0.74, 0.70), 0.4)
M_METAL = mat('Trg · jarbol', (0.85, 0.86, 0.88), 0.35, 0.5)
M_BIJELA = mat('Trg · zastava bijela', (0.95, 0.95, 0.95))
M_PANO = mat('Trg · citylight', (0.82, 0.83, 0.84), 0.3, 0.3)
M_PANO_SV = mat('Trg · citylight svjetlo', (0.95, 0.95, 0.90), 0.3, 0.0, 0.6)
M_STUB = mat('Rasvjeta · siva', (0.55, 0.56, 0.58), 0.4, 0.6)
M_TANJIR = mat('Rasvjeta · tanjir', (0.20, 0.21, 0.22), 0.5, 0.5)
M_SVJETLO = mat('Rasvjeta · svjetlo', (0.95, 0.92, 0.80), 0.2, 0.0, 2.0)

ISL = [(x, -z) for x, z in [(0.1,184.8),(-2.6,185.5),(-4.7,186.9),(-5.8,188.7),(-6.2,192.2),(-5.8,194.2),(-4.4,196.1),(-2.3,197.5),(25.7,204.1),(29.9,204.5),(34.6,203.9),(37.7,202.2),(40.3,199.5),(41.3,197.8),(41.8,195.5),(41.8,193.2),(41.3,191.2),(38.8,187.2),(35.0,184.7),(30.8,183.5),(25.9,183.4)]]
def inpoly(x, y, P):
    h = False
    for i in range(len(P)):
        (ax, ay), (bx, by) = P[i-1], P[i]
        if (ay > y) != (by > y) and x < ax + (bx-ax)*(y-ay)/(by-ay): h = not h
    return h
def dseg(x, y, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/L))
    return math.hypot(x-ax-t*dx, y-ay-t*dy)
def dedge(x, y): return min(dseg(x, y, ISL[i-1], ISL[i]) for i in range(len(ISL)))
W = Vector((-6.2, -192.2)); E = Vector((41.8, -194.4))
AX = (E - W).normalized(); NV = Vector((-AX.y, AX.x))
C = (W + E) / 2
def xy(u, v):
    p = C + AX * u + NV * v; return p.x, p.y
ANG = math.atan2(AX.y, AX.x)

# --- ljiljan: lokalno s (od podnožja prema vrhu središnje latice), t (poprečno) ---------
def lily_unit(s, a):
    if -1.2 <= s <= 8.5:
        q = (s + 1.2) / 9.7
        w = 2.3 * math.sin(math.pi * max(q, 0.18)) ** 0.55 * (1 - q ** 4)
        if a <= max(0, w): return True
    if -2.4 <= s <= -1.0 and a <= 2.6: return True
    c1 = Vector((-0.6, 2.4)); c2 = Vector((-1.9, 3.6)); p = Vector((s, a))
    if a >= 1.2 and (p - c1).length <= 4.3 and (p - c2).length >= 3.4 and s >= -4.8: return True
    if -3.9 <= s <= -2.4 and a <= 0.5 + (-2.4 - s) * 0.75: return True
    return False
LU = 3.7                     # centar ljiljana (u)
# obris precrtan s dronskog snimka 02 (piksel -> metar: 0,074 m, centar (415, 195), istok desno)
_PX = 0.074
def _pl(pts): return [((px - 415) * _PX, -(py - 195) * _PX) for px, py in pts]
L_PETAL = _pl([(290,195),(310,184),(340,172),(372,166),(400,170),(425,182),(435,195),(425,208),(400,220),(372,224),(340,218),(310,206)])
L_TOP = _pl([(430,182),(408,165),(396,145),(400,128),(418,117),(445,114),(472,117),(492,124),(478,132),(460,140),(452,152),(452,168),(445,180)])
L_BOT = [(a, -b) for a, b in L_TOP]
L_BAND = _pl([(438,180),(462,180),(462,210),(438,210)])
L_STUB = _pl([(460,189),(500,189),(500,201),(460,201)])
L_BALL = ((505 - 415) * _PX, 0.0, 11 * _PX)
def lily(u, v):
    a = u - LU
    for P_ in (L_PETAL, L_TOP, L_BOT, L_BAND, L_STUB):
        if inpoly(a, v, P_): return True
    return math.hypot(a - L_BALL[0], v - L_BALL[1]) <= L_BALL[2]

def mask_mesh(name, fn, box, step, h, m, zoff=0.03):
    u0, u1, v0, v1 = box
    nu = int((u1 - u0) / step) + 1; nv = int((v1 - v0) / step) + 1
    act = []
    for i in range(nu):
        for j in range(nv):
            u = u0 + (i + .5) * step; v = v0 + (j + .5) * step
            x, y = xy(u, v)
            if fn(u, v, x, y): act.append((i, j))
    if not act: return None
    bm = bmesh.new(); vid = {}
    def vert(i, j):
        if (i, j) not in vid:
            x, y = xy(u0 + i * step, v0 + j * step); vid[(i, j)] = bm.verts.new((x, y, zt(x, y) + zoff))
        return vid[(i, j)]
    faces = [bm.faces.new((vert(i, j), vert(i+1, j), vert(i+1, j+1), vert(i, j+1))) for i, j in act]
    if h > 0:
        r = bmesh.ops.extrude_face_region(bm, geom=faces)
        bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, h))
        bmesh.ops.delete(bm, geom=faces, context='FACES_ONLY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o

BOX = (-26, 26, -12, 12)
ins = lambda x, y: inpoly(x, y, ISL)
PU0, PU1 = -17.3, -8.5        # popločana traka
BR = 1.25                     # širina obrubne živice
mask_mesh('Trg Ljiljana · trava ostrva', lambda u, v, x, y: ins(x, y) and dedge(x, y) > 0.15 and not (PU0 <= u <= PU1), BOX, 0.25, 0, M_TRAVA)
mask_mesh('Trg Ljiljana · živica uz rub', lambda u, v, x, y: ins(x, y) and 0.15 < dedge(x, y) < BR, BOX, 0.2, 0.75, M_ZIV)
mask_mesh('Trg Ljiljana · plato od kocke', lambda u, v, x, y: ins(x, y) and PU0 <= u <= PU1 and dedge(x, y) >= 0.15, (PU0 - .5, PU1 + .5, -12, 12), 0.2, 0.06, M_KOCKA)
# ljiljan: cvijeće + obrub od šimšira
LBOX = (-9.0, 16.5, -8.0, 8.0)
mask_mesh('Trg Ljiljana · ljiljan od cvijeća', lambda u, v, x, y: lily(u, v), LBOX, 0.1, 0.22, M_CVIJECE)
def rim(u, v, x, y):
    if lily(u, v): return False
    return any(lily(u + du, v + dv) for du, dv in ((.4,0),(-.4,0),(0,.4),(0,-.4),(.28,.28),(-.28,.28),(.28,-.28),(-.28,-.28)))
mask_mesh('Trg Ljiljana · obrub ljiljana od šimšira', rim, LBOX, 0.1, 0.38, M_SIMSIR)
# dva kruga od šimšira istočno od platoa (fotografije 04, 06)
def rings(u, v, x, y):
    return any(1.55 <= math.hypot(u - cu, v - cv) <= 1.9 for cu, cv in ((-5.6, 5.0), (-5.6, -5.0)))
mask_mesh('Trg Ljiljana · krugovi od šimšira', rings, (-8, -3, -7.5, 7.5), 0.1, 0.32, M_SIMSIR)

def box(name, u, v, w, d, h, z0, m, rot=0.0):
    x, y = xy(u, v)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o)
    o.matrix_world = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(ANG + rot, 4, 'Z'); return o

# --- stela (w = duž ose ostrva, d = poprečno) ------------------------------------------
SU, SV = -9.6, 0.0
zs = zt(*xy(SU, SV)) + 0.09
mask_mesh('Trg Ljiljana · lavanda oko stele', lambda u, v, x, y: 1.0 <= math.hypot((u - SU) * 1.3, v - SV) <= 2.6 and u <= PU1 + 0.9, (SU - 3, SU + 3, -3, 3), 0.15, 0.45, M_LAVANDA, 0.09)
box('Stela · postolje', SU, SV, 1.0, 1.45, 1.4, zs, M_MRAMOR)
box('Stela · ploča s natpisom', SU - 0.52, SV, 0.04, 1.05, 0.16, zs + 0.95, M_PLOCA)
box('Stela · prag', SU, SV, 1.05, 1.5, 0.08, zs + 1.4, M_MRAMOR)
for k, (w, d) in enumerate([(0.85, 1.25), (0.75, 1.12), (0.66, 1.02)]):
    box('Stela · stepenica %d' % k, SU, SV, w, d, 0.09, zs + 1.48 + k * 0.09, M_MRAMOR)
zb = zs + 1.75
box('Stela · ploča', SU, SV, 0.5, 0.95, 2.55, zb, M_MRAMOR)
# piramidalni vrh
x, y = xy(SU, SV); bm = bmesh.new()
g = bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=1.0, radius2=0.0, depth=0.4)
bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(45), 3, 'Z'))
bmesh.ops.scale(bm, vec=(0.5 / 1.414, 0.95 / 1.414, 1), verts=g['verts'])   # osnova 0,5 x 0,95 m
me = D.meshes.new('Stela · vrh'); bm.to_mesh(me); bm.free(); me.materials.append(M_MRAMOR)
vo = D.objects.new('Stela · vrh', me); col.objects.link(vo)
vo.matrix_world = Matrix.Translation((x, y, zb + 2.55 + 0.2)) @ Matrix.Rotation(ANG, 4, 'Z')
# reljef vojnika u niši na zapadnoj strani
FU = SU - 0.27
box('Stela · niša', FU + 0.02, SV, 0.03, 0.75, 2.05, zb + 0.2, mat('Trg · niša', (0.78, 0.77, 0.74)))
box('Stela · reljef noge', FU - 0.03, SV, 0.06, 0.34, 0.95, zb + 0.28, M_MRAMOR)
box('Stela · reljef tijelo', FU - 0.04, SV, 0.07, 0.48, 0.72, zb + 1.2, M_MRAMOR)
box('Stela · reljef glava', FU - 0.04, SV, 0.07, 0.2, 0.25, zb + 1.94, M_MRAMOR)
# citylight panoi
for k, v in enumerate((3.3, -3.3)):
    z = zt(*xy(SU - 1.0, v)) + 0.09
    box('Trg · citylight %d' % k, SU - 1.0, v, 0.28, 1.25, 1.95, z + 0.15, M_PANO)
    box('Trg · citylight %d svjetlo' % k, SU - 1.16, v, 0.03, 1.05, 1.6, z + 0.3, M_PANO_SV)
    box('Trg · citylight %d stopa' % k, SU - 1.0, v, 0.4, 0.5, 0.15, z, M_PANO)
# jarbol s bijelom zastavom (sjeverno od stele)
JU, JV = -8.9, 2.0
x, y = xy(JU, JV); zj = zt(x, y) + 0.09
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.08, radius2=0.045, depth=10.0)
bmesh.ops.translate(bm, vec=(0, 0, 5.0), verts=bm.verts)
me = D.meshes.new('Trg · jarbol'); bm.to_mesh(me); bm.free(); me.materials.append(M_METAL)
jo = D.objects.new('Trg · jarbol', me); col.objects.link(jo); jo.location = (x, y, zj)
box('Trg · zastava', JU, JV + 0.75, 0.03, 1.4, 2.6, zj + 6.7, M_BIJELA)   # visi niz jarbol

# --- svjetiljke s tanjirom ----------------------------------------------------------------
def disc_lamp(name, x, y, z, h=4.6):
    bm = bmesh.new()
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.08, radius2=0.06, depth=h)
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, y, z + h / 2))
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.12, radius2=0.12, depth=0.35)
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, y, z + h - 0.1))
    for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = 2
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.55, radius2=0.42, depth=0.1)
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, y, z + h + 0.12))
    for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = 1
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in (M_STUB, M_TANJIR, M_SVJETLO): me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o
for k, (u, v) in enumerate([(-3.0, 1), (-3.0, -1), (12.0, 1), (12.0, -1)]):
    # 1,9 m od ruba ostrva
    s = v; v = 0.0
    while inpoly(*xy(u, v + s * 0.2), ISL) and abs(v) < 15: v += s * 0.2
    v -= s * 1.9
    x, y = xy(u, v); disc_lamp('Trg · svjetiljka ostrvo %d' % k, x, y, zt(x, y))

# zamijeni generičku rasvjetu oko kružnog toka i na prilazu svjetiljkama s tanjirom
# (položaji se pamte u sceni, da ponovno pokretanje skripte ne izgubi svjetiljke)
ras = D.objects.get('Rasvjeta'); zam = 0
sc = bpy.context.scene
poles = [tuple(p) for p in sc.get('trg_ljiljana_svjetiljke', [])]
if ras:
    for o in list(ras.children):
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
        if not (-36 <= cx <= 70 and -232 <= cy <= -165): continue
        hgt = max(p.z for p in pts) - min(p.z for p in pts)
        if hgt > 2.5: poles.append((cx, cy))
        for c in list(o.children_recursive): D.objects.remove(c, do_unlink=True)
        D.objects.remove(o, do_unlink=True)
if not poles:   # položaji iz Centar.blend (stubovi koje je ranije pokretanje već uklonilo)
    poles = [(45.47, -204.44), (22.54, -174.02), (20.72, -211.4), (52.57, -201.7), (42.79, -217.55),
             (-15.5, -189.84), (-24.65, -192.91), (-22.97, -174.62)]
sc['trg_ljiljana_svjetiljke'] = [list(p) for p in poles]
for k, (x, y) in enumerate(poles):
    if inpoly(x, y, ISL): continue
    disc_lamp('Trg · svjetiljka %d' % k, x, y, zt(x, y)); zam += 1
print('svjetiljke zamijenjene', zam)

# --- ukloni generička stabla s ostrva --------------------------------------------------
veg = D.objects.get('Vegetacija'); rm = 0
if veg:
    for o in list(veg.children):
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
        if inpoly(cx, cy, ISL):
            for c in list(o.children_recursive): D.objects.remove(c, do_unlink=True)
            D.objects.remove(o, do_unlink=True); rm += 1
print('uklonjeno stabala', rm)

# --- trokutasta ostrvca na krakovima (OSM trava): niska kleka umjesto čunjastih stabala ------
SPL = [[(x, -z) for x, z in p] for p in [
    [(-25.1,182.4),(-15.9,190.9),(-14.5,185.0),(-13.7,183.0),(-13.1,181.3),(-23.4,181.8)],
    [(12.4,207.9),(-0.1,204.7),(-1.2,205.0),(-2.0,205.4),(-2.4,206.0),(-2.9,206.6),(-3.3,207.5),(-3.1,208.4),(3.8,219.8),(4.2,218.3),(4.6,216.9),(5.5,215.0),(6.7,213.2),(7.7,211.8),(9.0,210.6),(10.6,209.2)],
    [(45.1,173.7),(39.8,177.3),(45.3,182.2),(45.6,175.2)]]]
if veg:
    for o in list(veg.children):
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
        if any(inpoly(cx, cy, p) for p in SPL):
            for c in list(o.children_recursive): D.objects.remove(c, do_unlink=True)
            D.objects.remove(o, do_unlink=True)
M_KLEKA = mat('Trg · kleka', (0.16, 0.33, 0.10))
bm = bmesh.new()
for p in SPL:
    cx = sum(a for a, b in p) / len(p); cy = sum(b for a, b in p) / len(p)
    g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=(1.6, 1.3, 0.55), verts=g['verts'])
    bmesh.ops.translate(bm, vec=(cx, cy, zt(cx, cy) + 0.25), verts=g['verts'])
me = D.meshes.new('Trg · kleka na ostrvcima'); bm.to_mesh(me); bm.free(); me.materials.append(M_KLEKA)
ko = D.objects.new('Trg · kleka na ostrvcima', me); col.objects.link(ko)
print('SAVED')
