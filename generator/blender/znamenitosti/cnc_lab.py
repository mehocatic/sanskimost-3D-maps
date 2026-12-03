# Faza znamenitosti (generator): CNC LAB, po fotografijama. Zgrade nema u OSM-u, pa su položaj i
# mjere procjena (konfiguracija cnc_lab): prema cesti (zapad) bijela hala s tamnim pojasom prozora i
# logom, na južnoj strani tamnosivi ulaz s crvenim dijelovima i zastavama, uokolo plato, auta i ograda.
import bpy, os, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, log
import kit

D = bpy.data; k = konfig(); K = k['cnc_lab']
BIJELO = (0.87, 0.88, 0.87); TAMNO = (0.07, 0.08, 0.10); SIVO = (0.10, 0.11, 0.13); CRVENO = (0.62, 0.035, 0.035)
STAKLO = (0.12, 0.18, 0.25); KROV = (0.62, 0.63, 0.64); PLATO = (0.50, 0.50, 0.49); OGRADA = (0.12, 0.13, 0.14)

xa, xb = K['x']; za, zb = K['z']; H = K['visina']
x0, x1 = xa, xb; y0, y1 = -zb, -za                 # Blender: Y = -z, pa je y0 južna strana
col = D.collections.new('CNC LAB'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
z0 = min(zt(x, y) for x in (x0, x1) for y in (y0, y1))
m = kit.Mreza('CNC LAB · zgrada')
def kutija(ax, ay, bx, by, z, h, rgb):
    m.kutija((ax + bx) / 2, (ay + by) / 2, z0 + z, bx - ax, by - ay, h, 0.0, rgb, dno=False)

kutija(x0, y0, x1, y1, -0.5, H + 0.5, BIJELO)
kutija(x0 + 0.4, y0 + 0.4, x1 - 0.4, y1 - 0.4, H, 0.12, KROV)
for i in range(4):                                    # uređaji na krovu
    kutija(x0 + 6, y0 + 8 + i * 12, x0 + 9, y0 + 11 + i * 12, H, 1.1, (0.75, 0.76, 0.77))
# zapad (prema cesti): tamni pojas s prozorima
kutija(x0 - 0.12, y0 + 0.1, x0, y1 - 0.1, 4.0, 2.4, SIVO)
y = y0 + 12
while y < y1 - 8:
    kutija(x0 - 0.2, y, x0 - 0.1, y + 5.0, 4.45, 1.5, STAKLO); y += 8.5
kutija(x0 - 0.9, y1 - 9, x0, y1 - 1, 2.6, 4.4, SIVO)  # istaknuti dio na sjevernom kraju
for i in range(3):
    kutija(x0 - 1.0, y1 - 8.2 + i * 2.4, x0 - 0.9, y1 - 6.6 + i * 2.4, 4.4, 1.5, STAKLO)
# jug (ulaz): tamnosivo s crvenim
kutija(x0 - 0.05, y0 - 0.15, x1 + 0.05, y0, -0.5, H + 0.6, TAMNO)
kutija(x0 + 3, y0 - 0.5, x0 + 10, y0 - 0.15, 0.0, H + 0.4, CRVENO)         # ulazni portal
kutija(x0 + 4.5, y0 - 0.6, x0 + 8.5, y0 - 0.5, 0.0, 3.2, STAKLO)
kutija(x0 + 12, y0 - 0.45, x0 + 22, y0 - 0.15, 3.6, 4.0, CRVENO)           # crveni okvir s prozorima
for i in range(2):
    kutija(x0 + 13 + i * 4.4, y0 - 0.55, x0 + 16.2 + i * 4.4, y0 - 0.45, 4.6, 2.2, STAKLO)
# plato, parking i ograda
def plato(ax, ay, bx, by):
    nx = max(1, int((bx - ax) / 3)); ny = max(1, int((by - ay) / 3))
    for i in range(nx):
        for j in range(ny):
            q = [(ax + (bx - ax) * (i + di) / nx, ay + (by - ay) * (j + dj) / ny) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
            m.poly([(x, y, zt(x, y) + 0.08) for x, y in q], PLATO)
OG = K['ograda_x']
plato(OG, y0 - 9, x1, y0); plato(OG, y0, x0, y1)
y = y0 - 9
while y < y1:
    m.kutija(OG, y, zt(OG, y), 0.15, 0.15, 1.7, 0.0, OGRADA); m.kutija(OG, y + 1.25, zt(OG, y) + 1.4, 0.08, 2.5, 0.12, 0.0, OGRADA)
    y += 2.5
rnd = random.Random(11)
for i in range(7):
    x = x0 + 13 + i * 2.8; y = y0 - 5.0; z = zt(x, y) - z0 + 0.1
    boja = rnd.choice([(0.05, 0.06, 0.08), (0.75, 0.76, 0.78), (0.52, 0.05, 0.05), (0.20, 0.22, 0.25)])
    kutija(x - 0.95, y - 2.2, x + 0.95, y + 2.2, z + 0.25, 0.8, boja)
    kutija(x - 0.85, y - 1.3, x + 0.85, y + 1.0, z + 1.05, 0.7, STAKLO)
# zastave pred ulazom: švicarska, austrijska, njemačka, BiH, firme
ZASTAVE = [[(0.75, 0.04, 0.05)] * 3, [(0.75, 0.04, 0.05), BIJELO, (0.75, 0.04, 0.05)], [TAMNO, (0.70, 0.04, 0.05), (0.85, 0.65, 0.05)],
           [(0.03, 0.08, 0.35), (0.03, 0.08, 0.35), (0.85, 0.68, 0.05)], [BIJELO] * 3]
for i, boje in enumerate(ZASTAVE):
    x = x0 + 1.5 + i * 2.3; y = y0 - 7.5; zs = zt(x, y)
    m.kutija(x, y, zs, 0.16, 0.16, 11.0, 0.0, (0.80, 0.81, 0.82))
    for j, b in enumerate(boje):
        m.kutija(x + 0.3 + j * 0.45, y, zs + 6.2, 0.45, 0.1, 4.6, 0.0, b)
# logo: crveni kvadrat i natpis, na zapadnoj fasadi (južni kraj) i na južnoj (istočni kraj)
kutija(x0 - 0.22, y0 + 9.0, x0 - 0.12, y0 + 12.2, 6.7, 3.2, CRVENO)
kutija(x1 - 11.6, y0 - 0.5, x1 - 9.0, y0 - 0.2, 6.2, 2.6, CRVENO)
m.objekat(col, kit.mat_atribut('CNC LAB · zgrada', 0.65))
def natpis(ime, mjesto, rot_z, boja):
    t = D.curves.new(ime, 'FONT'); t.body = 'CNC\nLAB'; t.size = 1.75; t.space_line = 0.9
    t.extrude = 0.05; t.offset = 0.03; t.align_x = 'LEFT'
    o = D.objects.new(ime, t); col.objects.link(o)
    o.location = mjesto; o.rotation_euler = (math.pi / 2, 0, rot_z)
    t.materials.append(kit.mat_boja(ime, boja, 0.5))
natpis('CNC LAB · slova zapad', (x0 - 0.28, y0 + 8.4, z0 + 8.4), -math.pi / 2, TAMNO)
natpis('CNC LAB · slova jug', (x1 - 8.4, y0 - 0.55, z0 + 7.7), 0.0, (0.95, 0.96, 0.97))
log('CNC LAB x %s z %s' % (K['x'], K['z']), '| tlo %.2f' % z0)
