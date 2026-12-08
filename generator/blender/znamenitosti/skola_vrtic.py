# Faza znamenitosti (generator): dvorište OŠ "5. oktobar" i vrtića "Krajiška radost" (ulica 17. VKB),
# po satelitskom snimku i Street Viewu: betonsko igralište s koševima i golovima iza škole, natpis na
# zabatu, ograda i dječije igralište kod vrtića. Zgradu škole gradi generator zgrada (dodane_zgrade), a vrtić modul vrtic.py.
import bpy, os, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, log
import kit

D = bpy.data; k = konfig(); K = k['skola_vrtic']
BETON = (0.60, 0.59, 0.55); CRTA = (0.88, 0.88, 0.85); STUB = (0.35, 0.37, 0.40); NAR = (0.85, 0.28, 0.05)
OGRADA = (0.16, 0.28, 0.20); DRVO = (0.55, 0.34, 0.14)

col = D.collections.new('Škola i vrtić'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
m = kit.Mreza('Škola · dvorište')
def kutija(x, y, z, sx, sy, h, rgb): m.kutija(x, y, zt(x, y) + z, sx, sy, h, 0.0, rgb)
def pod(x0, y0, x1, y1, rgb, dz=0.08):
    nx = max(1, int((x1 - x0) / 3)); ny = max(1, int((y1 - y0) / 3))
    for i in range(nx):
        for j in range(ny):
            q = []
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                x = x0 + (x1 - x0) * (i + di) / nx; y = y0 + (y1 - y0) * (j + dj) / ny
                q.append((x, y, zt(x, y) + dz))
            m.poly(q, rgb)

# igralište (x, z u lokalnim koordinatama; Blender y = -z)
(xa, xb), (za, zb) = K['igraliste']['x'], K['igraliste']['z']
y0, y1 = -zb, -za; sx = (xa + xb) / 2; sy = (y0 + y1) / 2
pod(xa, y0, xb, y1, BETON)
for x, y, w, h in ((sx, y0 + 1.5, xb - xa - 3, 0.35), (sx, y1 - 1.5, xb - xa - 3, 0.35), (xa + 1.5, sy, 0.35, y1 - y0 - 3),
                   (xb - 1.5, sy, 0.35, y1 - y0 - 3), (sx, sy, 0.35, y1 - y0 - 3)):
    kutija(x, y, 0.09, w, h, 0.03, CRTA)
for i in range(24):                                     # krug na sredini
    a = 2 * math.pi * i / 24; kutija(sx + 3.6 * math.cos(a), sy + 3.6 * math.sin(a), 0.09, 0.8, 0.8, 0.03, CRTA)
for s in (-1, 1):                                       # koševi i golovi na krajevima
    x = sx + s * ((xb - xa) / 2 - 2.5)
    kutija(x, sy, 0.0, 0.3, 0.3, 4.2, STUB); kutija(x - s * 0.5, sy, 3.6, 0.18, 2.4, 1.5, CRTA)
    kutija(x - s * 1.0, sy, 3.7, 0.7, 0.7, 0.12, NAR)
    g = sx + s * ((xb - xa) / 2 - 1.6)
    for dy in (-3.0, 3.0): kutija(g, sy + dy, 0.0, 0.18, 0.18, 2.2, CRTA)
    kutija(g, sy, 2.2, 0.18, 6.2, 0.18, CRTA)

# ograda i sprave za igru kod vrtića
(xa, xb), (za, zb) = K['vrtic_ograda']['x'], K['vrtic_ograda']['z']
y0, y1 = -zb, -za
def ograda(a, b):
    L = (b - a).length; n = max(1, int(L / 2.5)); ang = math.atan2((b - a).y, (b - a).x)
    for i in range(n + 1):
        p = a + (b - a) * (i / n); m.kutija(p.x, p.y, zt(p.x, p.y), 0.14, 0.14, 1.3, ang, OGRADA)
    for i in range(n):
        p = a + (b - a) * ((i + 0.5) / n); m.kutija(p.x, p.y, zt(p.x, p.y) + 1.05, L / n, 0.08, 0.12, ang, OGRADA)
ugl = [Vector((xa, y0)), Vector((xb, y0)), Vector((xb, y1)), Vector((xa, y1))]
for i in range(4): ograda(ugl[i], ugl[(i + 1) % 4])
rnd = random.Random(9)
for x, z in K['sprave']:
    y = -z; boja = rnd.choice([NAR, (0.05, 0.25, 0.65), (0.85, 0.65, 0.05), (0.60, 0.05, 0.05)])
    for dx in (-0.9, 0.9):
        kutija(x + dx, y, 0.0, 0.16, 0.16, 2.0, boja)
    kutija(x, y, 1.9, 2.0, 0.16, 0.16, boja); kutija(x, y, 0.7, 0.9, 0.6, 0.12, DRVO)
    pod(x - 2.2, y - 2.0, x + 2.2, y + 2.0, (0.66, 0.55, 0.36), dz=0.06)
m.objekat(col, kit.mat_atribut('Škola · dvorište', 0.75))

# natpis na istočnom zidu južnog krila
t = D.curves.new('Škola · natpis', 'FONT'); t.body = 'JU OŠ\n„5. OKTOBAR”'; t.size = 1.6; t.align_x = 'CENTER'; t.offset = 0.03; t.extrude = 0.04
o = D.objects.new('Škola · natpis', t); col.objects.link(o)
(px, pz), smjer = K['natpis']['mjesto'], K['natpis']['normala']
o.location = (px, -pz, zt(px, -pz) + 5.6)
o.rotation_euler = (math.pi / 2, 0, math.atan2(-smjer[1], smjer[0]) + math.pi / 2)
t.materials.append(kit.mat_boja('Škola · slova', (0.10, 0.20, 0.20), 0.6))
log('igralište i ograde postavljeni')
