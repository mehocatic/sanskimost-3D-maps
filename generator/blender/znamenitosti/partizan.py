# Faza znamenitosti (generator): sportsko igralište DTV Partizan između ulica 10. oktobar i Stanične.
# Po Google satelitu i Street Viewu (avgust 2024): ljubičasti košarkaški i sivi rukometni teren, plave
# tribine na sjeveru, zid od starih guma, betonski prilaz iz Stanične, sivi zid s crvenom metalnom
# ogradom na zapadu i crveni zid s grafitima uz ulicu.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Igralište Partizan')
rnd = random.Random(14)
m = kit.Mreza('Partizan')

BIJELO = boja('#eeece5'); TAMNO = boja('#34363a'); CRTA = boja('#e8e6df')
BETON = boja('#bdb9ae'); BETON_S = boja('#a9a69d'); ASFALT = boja('#8f9194'); LJUBICASTA = boja('#8272a6')
TRAVA = boja('#7e9e50'); PLAVA = boja('#2f5fa6'); CRVENA = boja('#b23a30'); CRVENI_ZID = boja('#a8443a')
SIVI_ZID = boja('#74798a'); NARANDZASTA = boja('#c7652f'); DRVO = boja('#8a6243')

def linija(a, b, rgb=CRTA, deb=0.16, dz=0.14):
    a, b = B(a), B(b); d = (b - a).normalized(); n = Vector((-d.y, d.x)) * deb / 2
    pts = [(q.x, q.y, zt(q.x, q.y) + dz) for q in (a - n, b - n, b + n, a + n)]
    obje_strane(m, pts, rgb)

def U(Q, s, t):
    """tačka u četverouglu Q (SZ, SI, JI, JZ): s od zapada, t od sjevera, oboje 0..1"""
    g = Vector(Q[0]).lerp(Vector(Q[1]), s); d = Vector(Q[3]).lerp(Vector(Q[2]), s)
    return tuple(g.lerp(d, t))

def pravougaonik(Q, s0, t0, s1, t1, rgb=CRTA, dz=0.14):
    r = [U(Q, s0, t0), U(Q, s1, t0), U(Q, s1, t1), U(Q, s0, t1)]
    for a, b in zip(r, r[1:] + r[:1]): linija(a, b, rgb, 0.16, dz)

# tlo: izlizani beton i zemlja između terena
podloga(m, [(204, 66), (234, 61), (264, 57), (267, 95), (265, 131), (250, 137), (236, 139), (232, 104), (207, 103)], BETON_S, 0.04)
# ----------------------------------------- košarkaški teren ----------------------------------------
K = [(216.0, 75.6), (228.6, 71.8), (234.0, 99.0), (221.5, 102.0)]
podloga(m, K, LJUBICASTA, 0.09, ocisti=False)
pravougaonik(K, 0.06, 0.04, 0.94, 0.96)
linija(U(K, 0.06, 0.5), U(K, 0.94, 0.5))
for t0, t1 in ((0.04, 0.24), (0.96, 0.76)):
    pravougaonik(K, 0.32, t0, 0.68, t1)
    for i in range(10):                                   # polukrug za tri poena
        a0, a1 = math.pi * i / 10, math.pi * (i + 1) / 10
        sm = 1 if t1 > t0 else -1
        linija(U(K, 0.5 - 0.40 * math.cos(a0), t0 + sm * 0.30 * math.sin(a0)),
               U(K, 0.5 - 0.40 * math.cos(a1), t0 + sm * 0.30 * math.sin(a1)))
for k_ in range(26):                                      # mural na sredini terena
    p = U(K, 0.5 + rnd.uniform(-0.22, 0.22), 0.62 + rnd.uniform(-0.1, 0.1))
    q = B(p)
    m.kutija(q.x, q.y, zt(q.x, q.y) + 0.1, rnd.uniform(0.8, 2.2), rnd.uniform(0.6, 1.4), 0.015,
             rnd.uniform(0, 3.1), rnd.choice((CRVENA, boja('#4a2f4e'), boja('#6d3550'))))
for t, sm in ((0.02, 1), (0.98, -1)):                     # koševi na plavim stubovima
    q = B(U(K, 0.5, t)); zz = zt(q.x, q.y)
    m.kutija(q.x, q.y, zz, 0.28, 0.28, 3.4, 0.2, PLAVA)
    m.kutija(q.x, q.y - 0.45 * sm, zz + 2.9, 1.8, 0.1, 1.05, 0.2, BIJELO)
    m.kutija(q.x, q.y - 0.75 * sm, zz + 3.05, 0.45, 0.5, 0.06, 0.2, NARANDZASTA)

# ----------------------------------------- rukometni teren -----------------------------------------
R = [(236.0, 73.4), (260.7, 68.8), (263.4, 93.0), (239.3, 96.0)]
podloga(m, R, ASFALT, 0.09, ocisti=False)
pravougaonik(R, 0.04, 0.05, 0.96, 0.95)
linija(U(R, 0.5, 0.05), U(R, 0.5, 0.95))
for s0, sm in ((0.04, 1), (0.96, -1)):
    luk = [U(R, s0 + sm * 0.24 * math.sin(math.pi * i / 12), 0.5 - 0.38 * math.cos(math.pi * i / 12)) for i in range(13)]
    for a, b in zip(luk, luk[1:]): linija(a, b)
    a, b = B(U(R, s0, 0.43)), B(U(R, s0, 0.57))           # gol s crveno-bijelim stativama
    for q in (a, b):
        z = zt(q.x, q.y)
        for k_ in range(4): greda(m, (q.x, q.y, z + k_ * 0.5), (q.x, q.y, z + (k_ + 1) * 0.5), 0.14, CRVENA if k_ % 2 == 0 else BIJELO)
    greda(m, (a.x, a.y, zt(a.x, a.y) + 2.0), (b.x, b.y, zt(b.x, b.y) + 2.0), 0.14, BIJELO)

# -------------------------------------------- tribine ----------------------------------------------
# plava čelična konstrukcija sa stepenastim klupama sjeverno od rukometnog terena
a0, b0 = Vector((236.5, 70.6)), Vector((261.0, 66.0))
d_ = (b0 - a0).normalized(); sj = Vector((d_.y, -d_.x))
if sj.y > 0: sj = -sj                                     # lokalno: sjever je manji z
for red in range(4):
    p, q = a0 + sj * (red * 1.15), b0 + sj * (red * 1.15)
    c = (B(tuple(p)) + B(tuple(q))) / 2; dd = B(tuple(q)) - B(tuple(p)); z = zt(c.x, c.y)
    m.kutija(c.x, c.y, z + 0.4 + red * 0.45, dd.length, 0.55, 0.14, math.atan2(dd.y, dd.x), BETON)
k_ = 0.0
while k_ <= (b0 - a0).length + 0.01:                      # nosači i zadnja ograda
    p = a0 + d_ * k_; q = p + sj * 4.2
    pa, qa = B(tuple(p)), B(tuple(q)); zp, zq = zt(pa.x, pa.y), zt(qa.x, qa.y)
    greda(m, (pa.x, pa.y, zp + 0.4), (qa.x, qa.y, zq + 1.9), 0.14, PLAVA)
    greda(m, (qa.x, qa.y, zq), (qa.x, qa.y, zq + 3.0), 0.16, PLAVA)
    k_ += 2.7
a_, b_ = a0 + sj * 4.2, b0 + sj * 4.2
for h in (2.4, 3.0):
    greda(m, (a_.x, -a_.y, zt(a_.x, -a_.y) + h), (b_.x, -b_.y, zt(b_.x, -b_.y) + h), 0.12, PLAVA)
# niske drvene klupe između dva terena
for x0, x1 in ((230.9, 235.3), (232.2, 236.6)):
    zid(m, [(x0, 74.0), (x1, 97.0)], 0.4, 0.45, DRVO)

# ------------------------------------- zid od guma i plava ograda ----------------------------------
a, b = Vector((239.4, 97.4)), Vector((263.6, 94.4))
br = int((b - a).length // 0.85)
for i in range(br):
    q = B(tuple(a.lerp(b, (i + 0.5) / br))); z = zt(q.x, q.y)
    for k_ in range(3 if i % 5 else 2):
        rgb = rnd.choice((TAMNO, TAMNO, BIJELO, CRVENA))
        m.kutija(q.x, q.y, z + k_ * 0.28, 0.76, 0.76, 0.22, rnd.uniform(0, 1.5), rgb)
ograda(m, [(239.5, 98.4), (263.7, 95.4)], 1.1, PLAVA, 2.0, (0.55, 1.0))

# ------------------------------------- prilaz, trava i stubovi -------------------------------------
podloga(m, [(231.5, 102.0), (242.5, 99.0), (249.0, 136.5), (237.5, 138.8)], BETON, 0.08, ocisti=False)
for k_ in range(40):                                      # zakrpe po starom betonu
    q = B((rnd.uniform(234, 246), rnd.uniform(104, 134)))
    m.kutija(q.x, q.y, zt(q.x, q.y) + 0.082, rnd.uniform(0.6, 2.0), rnd.uniform(0.4, 1.2), 0.012,
             rnd.uniform(0, 3.1), rnd.choice((BETON_S, boja('#cbc8bf'))))
podloga(m, [(243.0, 99.5), (263.0, 97.0), (264.5, 130.0), (250.5, 133.5)], TRAVA, 0.09)
for x, z in ((246.0, 137.0), (249.8, 136.4), (232.0, 100.0), (262.5, 66.5)):
    q = B((x, z)); zz = zt(q.x, q.y)
    visok = z < 120
    m.kutija(q.x, q.y, zz, 0.16, 0.16, 8.0 if visok else 2.4, 0, boja('#9a9ea2'))
    if visok:
        m.kutija(q.x, q.y, zz + 8.0, 1.3, 0.35, 0.35, 0.3, TAMNO)

# ---------------------------------------------- ograde ---------------------------------------------
# zapad: sivi betonski zid s grafitima i crvenom metalnom ogradom na njemu
ZAP = [(236.6, 139.0), (233.6, 121.0), (230.9, 102.5)]
zid(m, ZAP, 1.7, 0.35, SIVI_ZID, boja('#8b8f9c'))
for a, b in zip(ZAP, ZAP[1:]):
    a, b = B(a), B(b); br = max(1, round((b - a).length / 2.6))
    for i in range(br):
        p, q = a.lerp(b, i / br), a.lerp(b, (i + 1) / br)
        zp, zq = zt(p.x, p.y) + 1.8, zt(q.x, q.y) + 1.8
        greda(m, (p.x, p.y, zp), (p.x, p.y, zp + 2.0), 0.14, CRVENA)
        for h in (0.1, 1.0, 1.95): greda(m, (p.x, p.y, zp + h), (q.x, q.y, zq + h), 0.08, CRVENA)
        greda(m, (p.x, p.y, zp), (q.x, q.y, zq + 1.95), 0.07, CRVENA)
        for j in range(1, 5):
            r = p.lerp(q, j / 5); zr = zt(r.x, r.y) + 1.8
            greda(m, (r.x, r.y, zr + 0.1), (r.x, r.y, zr + 1.95), 0.04, NARANDZASTA)
# grafiti na sivom zidu (strana prema terenu)
a, b = B(ZAP[0]), B(ZAP[1]); u = (b - a).normalized(); n = Vector((-u.y, u.x))
if n.x < 0: n = -n
for s, red, rgb in ((4.0, 'THE MANIACS', boja('#202226')), (11.0, 'SANA', BIJELO), (15.0, '1948', boja('#d0a030'))):
    q = a + u * s + n * 0.2
    tekst(col, 'Grafit ' + red, red, (q.x, q.y, zt(q.x, q.y) + 0.95), n, 0.55, 3.6, tuple(rgb))
# istok od ulaza: crveni zid s grafitima uz Staničnu, sa stubovima na krajevima
CZ = [(250.4, 137.4), (257.0, 136.0), (263.6, 134.4)]
zid(m, CZ, 1.9, 0.3, CRVENI_ZID, boja('#b5584c'))
a, b = B(CZ[0]), B(CZ[2]); u = (b - a).normalized(); n = Vector((-u.y, u.x))
if n.y > 0: n = -n                                        # prema ulici (jug)
for k_ in range(22):
    q = a + u * rnd.uniform(0.6, (b - a).length - 0.6) + n * 0.17
    m.kutija(q.x, q.y, zt(q.x, q.y) + rnd.uniform(0.3, 1.2), rnd.uniform(0.5, 1.3), 0.02, rnd.uniform(0.2, 0.55),
             math.atan2(u.y, u.x), rnd.choice((boja('#4d4f55'), boja('#6e7079'), boja('#c9c6be'), boja('#3b3d42'))))
for p in (a, b):
    m.kutija(p.x, p.y, zt(p.x, p.y), 0.45, 0.45, 2.15, math.atan2(u.y, u.x), CRVENI_ZID)
ograda(m, [(264.0, 133.5), (266.5, 96.0), (264.5, 66.0)], 1.5, boja('#8e9295'), 3.0, (0.6, 1.0), 0.06)

m.objekat(col, kit.mat_atribut('Partizan · boje', 0.8))
log('Partizan: igralište')
