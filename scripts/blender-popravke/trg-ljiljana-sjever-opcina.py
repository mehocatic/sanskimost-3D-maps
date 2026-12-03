# Proširenje scene prema sjeveru (OSM z 62..108 -> Blender y -108..-62, x -46..100):
# teren, Banjalučka, staza uz Hotel Sanus, parking, Općina Sanski Most (zelena, bez antene;
# antena je na Pošti) i obične zgrade iz OSM-a. Visina terena prati rub postojeće scene (y = -108.6).
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data
COLN = 'Sjever · Općina i proširenje'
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
TB = bvh([D.objects['Teren i ulice']])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))); return h[0].z if h[0] else None

def mat(name, rgb, rough=0.85, metal=0.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; m.diffuse_color = (*rgb, 1); return m
M_TRAVA = mat('Sjever · trava', (0.30, 0.45, 0.17))
M_ASF = mat('Sjever · asfalt', (0.17, 0.17, 0.18))
M_TROT = mat('Sjever · trotoar', (0.62, 0.61, 0.58))
M_PARK = mat('Sjever · parking', (0.30, 0.30, 0.31))
M_ZIDG = mat('Sjever · fasada', (0.86, 0.79, 0.64))
M_KROVG = mat('Sjever · crijep', (0.62, 0.30, 0.20))
M_OBIJ = mat('Općina · bijela fasada', (0.92, 0.92, 0.89))
M_OBEZ = mat('Općina · bež blok', (0.80, 0.70, 0.55))
M_OSMEDJ = mat('Općina · smeđa traka', (0.36, 0.22, 0.14))
M_OSTAK = mat('Općina · staklo', (0.12, 0.16, 0.19), 0.15, 0.3)
M_OKROV = mat('Općina · ravni krov', (0.52, 0.52, 0.50))
M_STUB = mat('Općina · čelični stub', (0.72, 0.72, 0.74), 0.4, 0.6)
M_ANT = mat('Općina · antene', (0.93, 0.93, 0.93), 0.5)

X0, X1, Y0, Y1 = -46.0, 100.0, -108.4, -62.0
edge = {}
def zedge(x):
    k = round(x)
    if k not in edge:
        z = None; y = -108.6          # rub scene je na y = -108; uzorak malo unutra (južnije)
        while z is None and y > -116: z = zt(k, y); y -= 0.5
        edge[k] = z if z is not None else 1.4
    return edge[k]
def zg(x, y):  # visina proširenja
    return zedge(min(max(x, X0), X1))

def P(pts): return [(x, -z) for x, z in pts]
def inpoly(x, y, Pp):
    h = False
    for i in range(len(Pp)):
        (ax, ay), (bx, by) = Pp[i-1], Pp[i]
        if (ay > y) != (by > y) and x < ax + (bx-ax)*(y-ay)/(by-ay): h = not h
    return h
def dseg(x, y, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((x-ax)*dx+(y-ay)*dy)/L))
    return math.hypot(x-ax-t*dx, y-ay-t*dy)
def dline(x, y, pts): return min(dseg(x, y, pts[i], pts[i+1]) for i in range(len(pts)-1))

# --- maska -> ravna ploča na visini terena -----------------------------------
def plate(name, fn, step, zoff, m, h=0.0):
    nx = int((X1 - X0) / step); ny = int((Y1 - Y0) / step)
    bm = bmesh.new(); vid = {}; faces = []
    def vert(i, j):
        if (i, j) not in vid:
            x = X0 + i * step; y = Y0 + j * step
            vid[(i, j)] = bm.verts.new((x, y, zg(x, y) + zoff))
        return vid[(i, j)]
    for i in range(nx):
        for j in range(ny):
            x = X0 + (i + .5) * step; y = Y0 + (j + .5) * step
            if fn(x, y): faces.append(bm.faces.new((vert(i, j), vert(i+1, j), vert(i+1, j+1), vert(i, j+1))))
    if not faces: bm.free(); return None
    if h:
        r = bmesh.ops.extrude_face_region(bm, geom=faces)
        bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, h))
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o

BANJ = P([(57,116),(61,83),(67,68),(71,54)])
STAZA = P([(-20,59),(-20,94),(-21,119)])
PARKING = P([(-3,93),(-19,92),(-17,36),(-1,37),(-2,57),(-3,81)])
OPC = P([(9,104),(55,109),(57,89),(47,88),(46,96),(35,95),(36,83),(25,82),(24,88),(10,87)])
plate('Sjever · teren', lambda x, y: True, 1.0, -0.02, M_TRAVA)
plate('Sjever · Banjalučka', lambda x, y: dline(x, y, BANJ) <= 2.9, 0.25, 0.04, M_ASF)
plate('Sjever · trotoari', lambda x, y: 2.9 < dline(x, y, BANJ) <= 4.6, 0.25, 0.10, M_TROT)
plate('Sjever · staza uz Sanus', lambda x, y: dline(x, y, STAZA) <= 1.0, 0.25, 0.03, M_TROT)
plate('Sjever · parking', lambda x, y: inpoly(x, y, PARKING), 0.5, 0.03, M_PARK)
plate('Sjever · plato ispred Općine', lambda x, y: (not inpoly(x, y, OPC)) and 8 <= x <= 58 and -112 <= y <= -103.5 and dline(x, y, BANJ) > 4.6, 0.5, 0.05, M_TROT)

# --- zgrade ---------------------------------------------------------------------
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

def hip_house(name, poly, h):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    z0 = min(zg(x, y) for x, y in poly) - 0.3
    prism(name + ' · zidovi', poly, z0, z0 + h, M_ZIDG)
    # krov: ploča s nadstrešnicom pa inset s podizanjem (četverovodni izgled)
    bm = bmesh.new()
    cx = sum(xs) / len(xs); cy = sum(ys) / len(ys)
    vb = [bm.verts.new((x + (x - cx) * 0.04, y + (y - cy) * 0.04, z0 + h)) for x, y in poly]
    f = bm.faces.new(vb)
    if f.normal.z < 0: f.normal_flip()
    span = min(max(xs) - min(xs), max(ys) - min(ys))
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    for v in top:   # skupi prema sredini i podigni -> četverovodni krov
        v.co.x = cx + (v.co.x - cx) * 0.25; v.co.y = cy + (v.co.y - cy) * 0.25; v.co.z += span * 0.3
    bmesh.ops.reverse_faces(bm, faces=[f])  # donja strana prema dolje
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name + ' · krov'); bm.to_mesh(me); bm.free(); me.materials.append(M_KROVG)
    o = D.objects.new(name + ' · krov', me); col.objects.link(o)

def clip(poly):  # samo dio u proširenju (y < -108) - zgrade su cijele unutar ili presijecaju rub
    return poly
GENERIC = {
    'w227924746': ([(3,75),(13,76),(13,71),(16,71),(17,59),(4,58),(4,61),(1,61),(1,71),(3,71)], 8.3),
    'w1080814803': ([(39,73),(20,70),(21,65),(40,67)], 7.3),
    'w1080814784': ([(86,104),(77,103),(77,100),(76,100),(77,89),(79,89),(79,78),(91,79),(91,83),(93,83),(92,93),(96,93),(95,101),(87,100)], 9.8),
    'w1080814785': ([(105,83),(95,81),(96,70),(107,72)], 5.8),
    'w1080814787': ([(98,69),(94,69),(94,71),(80,69),(81,66),(79,65),(80,57),(99,61)], 8.8),
}
for k, (pts, h) in GENERIC.items():
    poly = P(pts)
    if any(Y0 - 1 <= y <= Y1 + 8 and X0 <= x <= X1 + 8 for x, y in poly):
        hip_house('Zgrada ' + k, poly, h)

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
bpy.ops.wm.save_mainfile(); print('SAVED')
