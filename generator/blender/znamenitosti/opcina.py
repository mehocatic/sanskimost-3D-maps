# Faza znamenitosti (generator). Prenesено iz scripts/blender-popravke/trg-ljiljana-sjever-opcina.py (samo Općina);
# radi na sceni koju gradi generator/blender/scena.py (teren je objekat "Teren").
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data
COLN = 'Općina Sanski Most'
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
    h = TB.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))); return h[0].z if h[0] else None
def zg(x, y):
    z = zt(x, y); return -1.4 if z is None else z
def mat(name, rgb, rough=0.85, metal=0.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; m.diffuse_color = (*rgb, 1); return m
def P(pts): return [(x, -z) for x, z in pts]
OPC = P([(9,104),(55,109),(57,89),(47,88),(46,96),(35,95),(36,83),(25,82),(24,88),(10,87)])
def prism(name, poly, z0, z1, m):
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, z0)) for x, y in poly]
    f = bm.faces.new(vb)
    if f.normal.z < 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o

def offset(poly, d):
    n = len(poly); out = []
    area = sum(poly[i-1][0]*poly[i][1] - poly[i][0]*poly[i-1][1] for i in range(n)) / 2
    s = 1 if area > 0 else -1
    for i in range(n):
        a = Vector(poly[i-1]); b = Vector(poly[i]); c = Vector(poly[(i+1) % n])
        n1 = Vector(((b - a).y, -(b - a).x)).normalized() * s
        n2 = Vector(((c - b).y, -(c - b).x)).normalized() * s
        m_ = (n1 + n2); m_ = m_.normalized() if m_.length > 1e-6 else n1
        out.append(tuple(b + m_ * d / max(0.3, m_.dot(n1))))
    return out

# --- Općina Sanski Most (fotografije 12, 13; Street View s Titove) --------------------------
# Starija zgrada svijetle mentol-zelene boje: prizemlje + 2 sprata, tamnije zeleni pilastri,
# bijeli prozori, tamni četverovodni krov s prepustom, ulaz sa stepenicama, rampom i zastavama.
# Na Općini nema antene (stub je na Pošti).
M_OZEL = mat('Općina · mentol zelena', (0.72, 0.86, 0.74))
M_OPIL = mat('Općina · tamniji pilastri', (0.45, 0.68, 0.50))
M_OSOK = mat('Općina · svijetla sokla', (0.84, 0.88, 0.82))
M_OPROZ = mat('Općina · prozori', (0.15, 0.18, 0.21), 0.2, 0.2)
M_OKVIR = mat('Općina · bijeli okviri', (0.96, 0.96, 0.95))
M_OKROVT = mat('Općina · tamni krov', (0.15, 0.13, 0.12))
M_OZAST = mat('Općina · zastava', (0.95, 0.95, 0.95))
oz = min(zg(x, y) for x, y in OPC) - 0.2
FH = 3.6
wall_top = oz + 0.9 + 3 * FH
prism('Općina · sokla', offset(OPC, 0.08), oz, oz + 0.9, M_OSOK)
prism('Općina · fasada', OPC, oz + 0.9, wall_top, M_OZEL)
prism('Općina · vijenac', offset(OPC, 0.15), wall_top - 0.3, wall_top, M_OKVIR)
# prozori i pilastri duž svakog zida
def along(a, b, nrm, step, fn):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length; d.normalize()
    n = int(L // step)
    for i in range(n):
        fn(a + d * ((L - n * step) / 2 + step * (i + 0.5)), d, nrm, i)
bmw = bmesh.new(); bmf = bmesh.new(); bmp = bmesh.new()
def cube(bm, c, d, sx, sy, z0, z1):
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, z1 - z0), verts=g['verts'])
    bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.atan2(d.y, d.x), 3, 'Z'))
    bmesh.ops.translate(bm, verts=g['verts'], vec=(c.x, c.y, (z0 + z1) / 2))
area = sum(OPC[i-1][0]*OPC[i][1] - OPC[i][0]*OPC[i-1][1] for i in range(len(OPC))) / 2
sg = 1 if area > 0 else -1
for i in range(len(OPC)):
    a = OPC[i - 1]; b = OPC[i]
    if (Vector(b) - Vector(a)).length < 4: continue
    d = (Vector(b) - Vector(a)).normalized(); nrm = Vector((d.y, -d.x)) * sg
    def win(c, d, nrm, k):
        for f in range(3):
            z = oz + 0.9 + f * FH + 0.9
            cube(bmf, c + nrm * 0.05, d, 1.55, 0.10, z - 0.15, z + 1.8)     # bijeli okvir
            cube(bmw, c + nrm * 0.11, d, 1.25, 0.04, z, z + 1.65)           # staklo ispred okvira
        if k % 3 == 0:
            cube(bmp, c + nrm * 0.1 + d * 1.6, d, 0.6, 0.2, oz + 0.9, wall_top - 0.3)
    along(a, b, nrm, 3.2, win)
for bm_, nm, m in ((bmf, 'okviri prozora', M_OKVIR), (bmw, 'prozori', M_OPROZ), (bmp, 'pilastri', M_OPIL)):
    me = D.meshes.new('Općina · ' + nm); bm_.to_mesh(me); bm_.free(); me.materials.append(m)
    o = D.objects.new('Općina · ' + nm, me); col.objects.link(o)
# tamni četverovodni krov s prepustom (krila zgrade: grubo, preko konveksnih dijelova tlocrta)
for nm, part in (('glavno krilo', P([(9,104),(55,109),(57,89),(10,87)])), ('sjeverno krilo', P([(24.6,82.4),(36.5,83.5),(35.4,95),(24.1,88.1)]))):
    bm = bmesh.new()
    cx = sum(p[0] for p in part) / 4; cy = sum(p[1] for p in part) / 4
    f = bm.faces.new([bm.verts.new((x + (x - cx) * 0.05, y + (y - cy) * 0.05, wall_top)) for x, y in part])
    if f.normal.z < 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    xs = [p[0] for p in part]; ys = [p[1] for p in part]
    span = min(max(xs) - min(xs), max(ys) - min(ys))
    for v in [e_ for e_ in r['geom'] if isinstance(e_, bmesh.types.BMVert)]:
        v.co.x = cx + (v.co.x - cx) * 0.35; v.co.y = cy + (v.co.y - cy) * 0.35; v.co.z += span * 0.22
    bmesh.ops.reverse_faces(bm, faces=[f]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new('Općina · krov ' + nm); bm.to_mesh(me); bm.free(); me.materials.append(M_OKROVT)
    o = D.objects.new('Općina · krov ' + nm, me); col.objects.link(o)
# ulaz na južnoj strani (prema parku): stepenice, rampa s ogradom, dvije zastave
ux, uy = 30.0, -106.6
for k in range(4):
    prism('Općina · stepenica %d' % k, [(ux - 2.2 + k * 0.1, uy - 0.35 * k), (ux + 2.2 - k * 0.1, uy - 0.35 * k), (ux + 2.2 - k * 0.1, uy - 0.35 * k - 0.36), (ux - 2.2 + k * 0.1, uy - 0.35 * k - 0.36)], oz, oz + 0.9 - k * 0.22, M_OSOK)
prism('Općina · rampa', [(ux + 2.5, uy), (ux + 8.5, uy), (ux + 8.5, uy - 1.4), (ux + 2.5, uy - 1.4)], oz, oz + 0.5, M_OSOK)
for s in (-1, 1):
    x = ux + s * 1.6
    bm = bmesh.new(); g = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.03, radius2=0.03, depth=1.8)
    bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-35), 3, 'X'))
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, uy + 0.4, oz + 4.6))
    g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.03, 0.6, 1.2), verts=g['verts'])
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, uy - 0.25, oz + 4.6))
    me = D.meshes.new('Općina · zastava'); bm.to_mesh(me); bm.free(); me.materials.append(M_OZAST)
    o = D.objects.new('Općina · zastava', me); col.objects.link(o)
print('opcina z', round(oz, 2), 'krov', round(wall_top, 2))
print('SAVED')
