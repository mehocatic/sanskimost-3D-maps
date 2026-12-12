# Faza znamenitosti (generator): sport i izletište u naselju Zdena (zapadno od grada).
# 1) Stadion NK "Radnički" Zdena (Google Maps "Stadion NK Radnički Zdena", OSM pitch w209092113): travnato
#    igralište ograđeno zelenom mrežom uz Prvomajsku, izlizana trava pred golovima, sjeverno asfaltni teren
#    za mali fudbal. Bez tribina (na satelitu ih nema).
# 2) Ribnjak "Eko riba" uz izvor rijeke Zdene (Google Maps 44.76220, 16.62919): izletište s pastrmskim
#    ribnjakom, drvenim stazama s ogradom uz vodu, drvenim stolovima i klupama pod krem suncobranima na
#    travi i šljunku, vrbama uz vodu. Fotografije korisnika Google Maps (maj 2023, jul 2024).
# Položaji: satelit (Google, 19. nivo, 0,212 m po pikselu) poravnat po OSM cesti i OSM tlocrtima.
# TODO(verify): tačan oblik ograde i veličina terena; raspored stolova i staza na ribnjaku (sjena na satelitu).
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Zdena · stadion i ribnjak')
rnd = random.Random(1952)
m = kit.Mreza('Zdena sport')
tlo = kit.Mreza('Zdena sport · trava'); kit.TRAVNATI.add('Zdena sport · trava')

BIJELO = boja('#eeece5'); CRTA = boja('#e6e6da'); TAMNO = boja('#33353a'); LIM = boja('#9ca0a4')
MREZA = boja('#2c6a3a'); ASFALT = boja('#76787a'); ZEMLJA = boja('#a08a62'); SLJUNAK = boja('#c4b79a')
DRVO = boja('#8c5f34'); DRVO_T = boja('#6d4727'); DRVO_S = boja('#b08a58'); KREM = boja('#e9e2cf')
KAMEN = boja('#8d8a82'); TRAVA_A = boja('#5e8a3e'); TRAVA_B = boja('#67943f')


def lok_s(a, b):
    """piksel snimka stadiona (centar 44,7632 N 16,6358 E, 0,212 m/px) -> lokalno (x, z)"""
    return (-2463.12 + (a - 400) * 0.212, 389.18 + (b - 300) * 0.212)


def lok_e(a, b):
    """piksel snimka ribnjaka (centar 44,7622 N 16,6293 E, 0,212 m/px) -> lokalno (x, z)"""
    return (-2976.27 + (a - 400) * 0.212, 500.38 + (b - 300) * 0.212)


def trava_na(pts, rgb, dz, mreza=None):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(mreza or m, P, lambda t: zt(t.x, t.y) + dz, rgb, 2.5)


def gol(a, b, unazad, vis=2.44, dub=1.7, rgb=BIJELO, mreza=True):
    """gol: stative u lokalnim tačkama a i b, 'unazad' je lokalni smjer od terena"""
    A_, B_ = B(a), B(b); U = Vector((unazad[0], -unazad[1])).normalized()
    top = lambda p, h: (p.x, p.y, zt(p.x, p.y) + h)
    for p in (A_, B_):
        greda(m, top(p, 0), top(p, vis), 0.12, rgb)
        q = p + U * dub
        greda(m, top(p, vis), top(q, vis * 0.7), 0.06, rgb)
        greda(m, top(q, vis * 0.7), top(q, 0), 0.06, rgb)
    greda(m, top(A_, vis), top(B_, vis), 0.12, rgb)
    if mreza:
        n = max(3, int((A_ - B_).length / 0.55))
        for i in range(n + 1):
            p = A_.lerp(B_, i / n)
            greda(m, top(p, vis), top(p + U * dub, vis * 0.7), 0.02, LIM)
            greda(m, top(p + U * dub, vis * 0.7), top(p + U * dub, 0), 0.02, LIM)


def stub_rasvjete(p, vis=9.0):
    q = B(p); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 0.22, 0.22, vis, 0, LIM); m.kutija(q.x, q.y, z + vis, 1.2, 0.4, 0.3, 0.4, TAMNO)


# ================================================ 1. stadion NK Radnički ================================================
OGRADA = [lok_s(208, 142), lok_s(468, 172), lok_s(432, 530), lok_s(152, 547)]
TEREN_P = [lok_s(214, 148), lok_s(462, 177), lok_s(426, 524), lok_s(160, 541)]
ASFALT_P = [lok_s(245, 52), lok_s(458, 78), lok_s(462, 163), lok_s(236, 140)]
ocisti_zelenilo(lambda t: unutra(smjer_ccw([B(p) for p in OGRADA]), t))
ocisti_zelenilo(lambda t: unutra(smjer_ccw([B(p) for p in ASFALT_P]), t))

# travnato igralište: dvije nijanse u prugama, izlizana zemlja pred golovima i po sredini
trava_na(TEREN_P, TRAVA_A, 0.04, tlo)
sj_a, sj_b = Vector(TEREN_P[0]), Vector(TEREN_P[1]); ju_a, ju_b = Vector(TEREN_P[3]), Vector(TEREN_P[2])
for i in range(12):
    t0, t1 = i / 12, (i + 1) / 12
    q = [tuple(sj_a.lerp(ju_a, t0)), tuple(sj_b.lerp(ju_b, t0)), tuple(sj_b.lerp(ju_b, t1)), tuple(sj_a.lerp(ju_a, t1))]
    if i % 2: trava_na(q, TRAVA_B, 0.05, tlo)


def mrlja(c, rs, rt, rgb, dz, n=12):
    pts = [(c[0] + rs * math.cos(i * math.tau / n) * rnd.uniform(0.8, 1.15), c[1] + rt * math.sin(i * math.tau / n) * rnd.uniform(0.8, 1.15)) for i in range(n)]
    trava_na(pts, rgb, dz, tlo)


sredina = ((sj_a + sj_b + ju_a + ju_b) / 4)
sjever = (sj_a + sj_b) / 2; jug = (ju_a + ju_b) / 2
os_ = (jug - sjever).normalized()                                # uzdužna osa igrališta (sjever -> jug), lokalno
poprijeko = Vector((-os_.y, os_.x))
for krajnja, sm in ((sjever, 1), (jug, -1)):
    c = krajnja + os_ * (6.0 * sm)
    mrlja((c.x, c.y), 5.0, 3.5, ZEMLJA, 0.062)
mrlja((sredina.x, sredina.y), 4.0, 3.0, ZEMLJA, 0.063)
for k_ in range(10):
    c = sredina + os_ * rnd.uniform(-22, 22) + poprijeko * rnd.uniform(-8, 8)
    mrlja((c.x, c.y), rnd.uniform(1.0, 2.6), rnd.uniform(0.8, 1.8), boja('#7c8f48'), 0.052 + k_ * 0.0004)

# golovi i ograda (zelena mreža: visoka uz zapadnu stranu s kućama, niža uz ostale)
for krajnja, sm in ((sjever, 1), (jug, -1)):
    c = krajnja + os_ * (1.0 * sm)
    a_, b_ = c - poprijeko * 3.66, c + poprijeko * 3.66
    gol((a_.x, a_.y), (b_.x, b_.y), (-os_.x * sm, -os_.y * sm))
ograda(m, [OGRADA[0], OGRADA[3]], 3.0, MREZA, 2.8, (0.34, 0.67, 1.0), 0.06)                 # zapad
ograda(m, [OGRADA[3], OGRADA[2]], 1.4, MREZA, 2.8, (0.5, 1.0), 0.06)                        # jug
ograda(m, [OGRADA[2], OGRADA[1]], 1.4, MREZA, 2.8, (0.5, 1.0), 0.06)                        # istok
ograda(m, [OGRADA[1], OGRADA[0]], 1.4, MREZA, 2.8, (0.5, 1.0), 0.06)                        # sjever
# visoka mreža iza južnog gola (lopte lete prema kućama)
j0 = jug + poprijeko * -12; j1 = jug + poprijeko * 12
ograda(m, [(j0.x + os_.x * 1.6, j0.y + os_.y * 1.6), (j1.x + os_.x * 1.6, j1.y + os_.y * 1.6)], 5.0, MREZA, 4.0, (0.2, 0.4, 0.6, 0.8, 1.0), 0.03)
# klupe za rezerve uz istočnu stranu
for t in (-0.12, 0.12):
    c = sredina + os_ * (t * 70) + poprijeko * 29.5
    z = zt(*B((c.x, c.y)))
    q = B((c.x, c.y)); ang = math.atan2(-os_.y, os_.x)
    m.kutija(q.x, q.y, z + 0.45, 3.6, 0.45, 0.08, ang, DRVO); m.kutija(q.x, q.y, z, 0.12, 0.4, 0.45, ang, LIM)
    for e in (-1.6, 1.6): m.kutija(q.x + e * math.cos(ang), q.y + e * math.sin(ang), z, 0.12, 0.4, 0.45, ang, LIM)

# asfaltni teren za mali fudbal sjeverno od igrališta, s golovima na kratkim stranama
trava_na(ASFALT_P, ASFALT, 0.06)
sa, sb, sc_, sd = [Vector(p) for p in ASFALT_P]
w_os = (sb - sa).normalized(); w_n = Vector((-w_os.y, w_os.x))                              # uzduž i poprijeko
cc = (sa + sb + sc_ + sd) / 4
for kraj in (-1, 1):
    c = cc + w_os * (21.0 * kraj)
    a_, b_ = c - w_n * 1.5, c + w_n * 1.5
    gol((a_.x, a_.y), (b_.x, b_.y), (w_os.x * kraj, w_os.y * kraj), 2.0, 1.1, TAMNO, mreza=False)
ograda(m, [tuple(sa), tuple(sb), tuple(sc_), tuple(sd), tuple(sa)], 1.1, MREZA, 3.0, (0.5, 1.0), 0.05)
stub_rasvjete(tuple(cc + w_os * 0 + w_n * 12.0), 8.0)

# ================================================ 2. Ribnjak "Eko riba" ================================================
PRAZNO_R = [lok_e(300, 232), lok_e(420, 232), lok_e(420, 440), lok_e(300, 440)]
ocisti_zelenilo(lambda t: unutra(smjer_ccw([B(p) for p in PRAZNO_R]), t))
# šljunčani prostor i pokošena trava uz vodu
trava_na([lok_e(335, 246), lok_e(398, 240), lok_e(400, 305), lok_e(338, 306)], SLJUNAK, 0.05)
trava_na([lok_e(300, 300), lok_e(335, 306), lok_e(350, 345), lok_e(300, 340)], TRAVA_A, 0.04, tlo)

# drvena staza (mostić) uz ribnjak: sjever-jug, s ogradom i uzdužnim daskama
def staza(tacke, sirina=2.4, rukohvat=True, visina=0.35):
    for a, b in zip(tacke, tacke[1:]):
        a_, b_ = B(a), B(b); d = b_ - a_; L = d.length; u = d / L; n = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
        br = max(1, int(L / 0.5))
        for i in range(br):
            p = a_ + u * (L * (i + 0.5) / br); z = zt(p.x, p.y) + visina
            m.kutija(p.x, p.y, z - 0.1, L / br - 0.04, sirina, 0.1, ang, DRVO if i % 2 else DRVO_S)
        for s in (-1, 1):
            r0, r1 = a_ + n * s * sirina / 2, b_ + n * s * sirina / 2
            if rukohvat:
                ograda(m, [(r0.x, -r0.y), (r1.x, -r1.y)], 1.0, DRVO_T, 2.0, (0.5, 1.0), 0.06)
        for s in (-1, 1):
            q = a_ + n * s * (sirina / 2 - 0.2); z = zt(q.x, q.y)
            for i in range(0, br, 5):
                p = q + u * (L * i / br); zz = zt(p.x, p.y)
                m.kutija(p.x, p.y, zz - 0.15, 0.14, 0.14, visina + 0.15, 0, DRVO_T)


staza([lok_e(388, 252), lok_e(388, 432)], 2.4)
staza([lok_e(268, 372), lok_e(388, 372)], 1.6)                  # poprečna staza između ribnjaka (brana)
staza([lok_e(330, 240), lok_e(330, 300), lok_e(300, 330)], 1.4, rukohvat=False, visina=0.1)

# terasa ispred drvenih kućica (OSM zgrade na izvoru) i stolovi s klupama
TER = [lok_e(238, 262), lok_e(300, 266), lok_e(298, 300), lok_e(236, 296)]
trava_na(TER, DRVO_S, 0.25)
ograda(m, [TER[0], TER[1], TER[2]], 0.95, DRVO_T, 2.4, (0.5, 1.0), 0.05)


def sto(p, ang, parasol=True):
    q = B(p); z = zt(q.x, q.y); ca, sa_ = math.cos(ang), math.sin(ang)
    m.kutija(q.x, q.y, z + 0.72, 2.3, 0.85, 0.09, ang, DRVO); m.kutija(q.x, q.y, z, 2.0, 0.14, 0.72, ang, DRVO_T)
    for s in (-1, 1):
        r = (q.x - sa_ * s * 0.85, q.y + ca * s * 0.85)
        m.kutija(r[0], r[1], z + 0.42, 2.3, 0.34, 0.08, ang, DRVO); m.kutija(r[0], r[1], z, 1.9, 0.12, 0.42, ang, DRVO_T)
    if parasol:
        greda(m, (q.x, q.y, z), (q.x, q.y, z + 2.3), 0.07, LIM)
        K = [(q.x + 1.7 * math.cos(i * math.tau / 12), q.y + 1.7 * math.sin(i * math.tau / 12), z + 2.05) for i in range(12)]
        for i in range(12):
            a, b = K[i], K[(i + 1) % 12]
            obje_strane(m, [a, b, (q.x, q.y, z + 2.55)], KREM)


for p, ang in ((lok_e(352, 262), 0.2), (lok_e(364, 285), -0.1), (lok_e(318, 268), 0.0), (lok_e(345, 318), 0.3), (lok_e(266, 280), 0.1), (lok_e(312, 292), -0.2)):
    sto(p, ang, parasol=rnd.random() < 0.7)

# kameni obruč na izvoru Zdene
iz = B(lok_e(232, 350)); zz = zt(iz.x, iz.y)
for i in range(14):
    a = i * math.tau / 14
    m.kutija(iz.x + 1.1 * math.cos(a), iz.y + 1.1 * math.sin(a), zz - 0.1, 0.55, 0.45, 0.45, a, KAMEN)

# vrbe i ostalo drveće uz ribnjak
for p, v in ((lok_e(300, 345), 1.5), (lok_e(352, 340), 1.35), (lok_e(318, 395), 1.4), (lok_e(396, 330), 1.2), (lok_e(268, 320), 1.3), (lok_e(300, 420), 1.2),
             (lok_e(370, 440), 1.3), (lok_e(325, 232), 1.2)):
    drvo(col, p, v, rnd)

m.objekat(col, kit.mat_atribut('Zdena sport · boje', 0.85))
tlo.objekat(col, kit.mat_atribut('Zdena sport · trava', 0.9))
log('Zdena: stadion i ribnjak')
