# Faza znamenitosti (generator): plaža Kožara kod Mašinskog mosta, po fotografijama: drvene
# valovite ležaljke na tamnoplavim nosačima i betonskim pločama, okrenute prema Sani, deblo
# položeno ispod nasipa i gola zemlja između. Stabla su u konfiguraciji (dodana_stabla).
import bpy, os, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, log
import kit

D = bpy.data; k = konfig(); K = k['kozara']
ZEMLJA = (0.50, 0.40, 0.27); DRVO = (0.78, 0.53, 0.20); DRVO_2 = (0.70, 0.46, 0.17)
PLAVA = (0.025, 0.05, 0.16); BETON = (0.70, 0.69, 0.65); KORA = (0.24, 0.17, 0.11); GODOVI = (0.55, 0.30, 0.13)

col = D.collections.new('Plaža Kožara'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0

c = Vector((K['centar'][0], -K['centar'][1]))
d = Vector((K['smjer'][0], -K['smjer'][1])).normalized()          # niz obalu
n = Vector((d.y, -d.x))
if n.y > 0: n = -n                                                  # prema vodi (jug)

# gola zemlja: mreža položena po terenu, samo na suhom
tlo = kit.Mreza('Kožara · zemlja')
duz = K['razmak'] * K['klupe'] + 10
def tacka(s, t):
    p = c + d * s + n * t; return (p.x, p.y, zt(p.x, p.y) + 0.07)
korak = 1.5
for i in range(int(duz / korak)):
    s0 = -duz / 2 + i * korak
    for j in range(6):
        t0 = -5.5 + j * korak
        q = [tacka(s0, t0), tacka(s0 + korak, t0), tacka(s0 + korak, t0 + korak), tacka(s0, t0 + korak)]
        if min(p[2] for p in q) < -0.6: continue                    # kosina do vode ostaje kakva je
        a, b, cc = Vector(q[0]), Vector(q[1]), Vector(q[2])
        if (b - a).cross(cc - a).z < 0: q.reverse()
        tlo.poly(q, ZEMLJA)
tlo.objekat(col, kit.mat_atribut('Kožara · zemlja', 0.95))

# ležaljka: profil (x prema vodi, z), široka letvama po y
PROFIL = [(-1.10, 1.25), (-0.88, 1.00), (-0.66, 0.70), (-0.45, 0.50), (-0.20, 0.43), (0.10, 0.48),
          (0.40, 0.60), (0.65, 0.62), (0.90, 0.54), (1.15, 0.40)]
M = K.get('mjerilo', 1.0)
klupe = kit.Mreza('Kožara · ležaljke')
def lezaljka(p, ang, z0):
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v, z): return (p.x + (u * ca - v * sa) * M, p.y + (u * sa + v * ca) * M, z0 + z * M)
    klupe.kutija(p.x, p.y, z0 - 0.15, 1.7 * M, 1.5 * M, 0.27 * M, ang, BETON)
    for i in range(len(PROFIL) - 1):
        (u0, h0), (u1, h1) = PROFIL[i], PROFIL[i + 1]
        boja = DRVO if i % 2 == 0 else DRVO_2
        gore = [P(u0, -0.65, h0), P(u1, -0.65, h1), P(u1, 0.65, h1), P(u0, 0.65, h0)]
        klupe.poly(gore, boja)
        klupe.poly([(x, y, z - 0.09 * M) for x, y, z in gore[::-1]], boja)
        for v in (-0.65, 0.65):
            q = [P(u0, v, h0 - 0.09), P(u1, v, h1 - 0.09), P(u1, v, h1), P(u0, v, h0)]
            klupe.poly(q if v < 0 else q[::-1], boja)
    for v in (-0.5, 0.5):                                            # bočni nosači
        for i in range(1, len(PROFIL) - 1):
            (u0, h0), (u1, h1) = PROFIL[i], PROFIL[i + 1]
            dno0 = 0.12 if i < 3 or i > 6 else 0.28; dno1 = 0.12 if i + 1 < 3 or i + 1 > 6 else 0.28
            q = [P(u0, v, dno0), P(u1, v, dno1), P(u1, v, h1 - 0.09), P(u0, v, h0 - 0.09)]
            klupe.poly(q, PLAVA); klupe.poly(q[::-1], PLAVA)

rnd = random.Random(41)
for i in range(K['klupe']):
    p = c + d * ((i - (K['klupe'] - 1) / 2) * K['razmak']) + n * rnd.uniform(-0.4, 0.4)
    ang = math.atan2(n.y, n.x) + rnd.uniform(-0.12, 0.12)
    lezaljka(p, ang, zt(p.x, p.y) + 0.1)
klupe.objekat(col, kit.mat_atribut('Kožara · ležaljke', 0.7))

# deblo ispod nasipa
deblo = kit.Mreza('Kožara · deblo')
sred = c + d * K['razmak'] * 0.4 + n * -4.2
R = 0.55; L = 7.5; seg = 10
def kr(s, a):
    p = sred + d * s + n * (math.cos(a) * R)
    return (p.x, p.y, zt(sred.x, sred.y) + R * 0.85 + math.sin(a) * R)
for i in range(seg):
    a0 = 2 * math.pi * i / seg; a1 = 2 * math.pi * (i + 1) / seg
    q = [kr(-L / 2, a0), kr(L / 2, a0), kr(L / 2, a1), kr(-L / 2, a1)]
    deblo.poly(q, KORA); deblo.poly(q[::-1], KORA)
for s in (-L / 2, L / 2):
    q = [kr(s, 2 * math.pi * i / seg) for i in range(seg)]
    deblo.poly(q, GODOVI); deblo.poly(q[::-1], GODOVI)
deblo.objekat(col, kit.mat_atribut('Kožara · deblo', 0.9))
log('ležaljki', K['klupe'], '| tlo kod sredine %.2f' % zt(c.x, c.y))
