# Faza znamenitosti (generator): Westal Home & Garden Center iza benzinske Čavkunović (Bulevar VII
# korpusa 86). Po Street Viewu (avgust 2024), satelitu i dronskoj fotografiji: sivo-plava hala s
# lučnim krovom i crvenim natpisom prema Bulevaru, niža krila iza nje, zaobljena bijela zgrada uz
# pumpu, veliki parking, otvoreno skladište građevinskog materijala i natkrivena skladišta uz stražnju
# ulicu. Stražnje strane, visine i raspored paleta su procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Westal')
rnd = random.Random(86)
m = kit.Mreza('Westal')

LIM = boja('#9fb0bf'); LIM_T = boja('#8798a8'); KROV = boja('#c3c8cc'); BIJELO = boja('#ecebe6')
STAKLO = boja('#46586b'); OKVIR = boja('#d9dcdd'); CRVENA = boja('#c4252b'); PLAVA = boja('#2b4f8f')
BETON = boja('#b3aea3'); TAMNO = boja('#34363b')

def teren_z(P): return min(zt(p.x, p.y) for p in P)

# ------------------------------------------- dvorište i parking ------------------------------------
podloga(m, [(335, 521), (340, 512), (348, 508), (396, 482.5), (401, 500), (401, 529), (383, 531), (383, 549), (345, 551), (334, 545), (333, 530)],
        BETON, 0.06)                                         # plac sa skladištem materijala
# jedan asfalt, isti kao na cestama (materijal 'Asfalt ·' na kraju izjednači modul asfalt)
am = kit.Mreza('Westal asfalt')
podloga(am, [(396, 491), (397, 481.5), (404.6, 484.9), (426.2, 472.8), (462.5, 451.6), (478, 444), (488, 446), (493, 460),
             (500, 489), (512, 542), (491, 545), (473, 545), (441, 544), (401, 543), (398, 531)],
        kit.boja('asfalt'), 0.055)                       # Westal i Čavkunović
podloga(am, [(404.6, 484.9), (426.2, 472.8), (462.5, 451.6), (487, 444), (481, 437), (470, 422), (458, 416),
             (443, 417), (424, 401), (414, 398), (403, 398), (401, 407), (385, 420), (397.5, 433), (411, 455), (416, 472), (397, 481.8)],
        kit.boja('asfalt'), 0.057)                       # oko Binga je sve parking, bez trave

def vozilo(x, z, ugao):
    p = B((x, z)); auto(m, p, ugao, zt(p.x, p.y) + 0.1, rnd.choice(AUTA))

def red_auta(a, b, broj, popreko=True, popunjenost=0.75):
    a, b = Vector(a), Vector(b); d = b - a
    ugao = math.atan2(-d.y, d.x) + (math.pi / 2 if popreko else 0)
    n = Vector((-d.y, d.x)).normalized() * 2.4
    for i in range(broj + 1):                                # crte parking mjesta
        p = a + d * (i / broj - 0.5 / broj)
        q0, q1 = B(tuple(p - n)), B(tuple(p + n)); e = (q1 - q0).normalized(); s = Vector((-e.y, e.x)) * 0.06
        obje_strane(m, [(q.x, q.y, zt(q.x, q.y) + 0.12) for q in (q0 - s, q1 - s, q1 + s, q0 + s)], BIJELO)
    for i in range(broj):
        if rnd.random() < popunjenost:
            p = a + d * (i / broj); vozilo(p.x, p.y, ugao)

red_auta((403.0, 513.0), (428.0, 508.0), 9)
red_auta((430.0, 455.0), (448.0, 437.0), 9, popunjenost=0.7)    # parking pred Bingom
red_auta((417.0, 473.5), (455.0, 451.5), 15, popunjenost=0.55)
red_auta((412.0, 500.0), (427.0, 494.0), 6)

# ------------------------------------------- glavna hala -------------------------------------------
H = tlocrt([(461.0, 492.0), (477.0, 489.0), (491.0, 538.0), (473.0, 543.0)])
ocisti_zelenilo(lambda t: unutra(H, t))
zh = teren_z(H)
# duga strana prema Bulevaru: uz nju se mjeri s (od juga prema sjeveru)
JZ, JI, SZ, SI = B((473.0, 543.0)), B((491.0, 538.0)), B((461.0, 492.0)), B((477.0, 489.0))
def profil(t):
    """visina strehe duž hale, t=0 jug, t=1 sjever: kosi južni kraj i blagi luk"""
    if t < 0.12: return 8.2 + t / 0.12 * 2.2
    return 10.4 + 0.9 * math.sin(math.pi * (t - 0.12) / 0.88) - 2.0 * max(0.0, t - 0.55) / 0.45
N = 18
def rub(a, b, t): return a.lerp(b, t)
for i in range(N):
    t0, t1 = i / N, (i + 1) / N
    for a, b, obrni in ((JI, SI, False), (JZ, SZ, True)):    # dugi zidovi
        p, q = rub(a, b, t0), rub(a, b, t1)
        pts = [(p.x, p.y, zh - 0.5), (q.x, q.y, zh - 0.5), (q.x, q.y, zh + profil(t1)), (p.x, p.y, zh + profil(t0))]
        obje_strane(m, pts, LIM)
    w0, e0, w1, e1 = rub(JZ, SZ, t0), rub(JI, SI, t0), rub(JZ, SZ, t1), rub(JI, SI, t1)
    s0, s1 = (w0 + e0) / 2, (w1 + e1) / 2
    for r0, r1 in ((w0, w1), (e0, e1)):                       # krov: dvije blage vode do sljemena
        obje_strane(m, [(r0.x, r0.y, zh + profil(t0)), (r1.x, r1.y, zh + profil(t1)),
                        (s1.x, s1.y, zh + profil(t1) + 0.7), (s0.x, s0.y, zh + profil(t0) + 0.7)], KROV)
for a, b, t in ((JZ, JI, 0.0), (SZ, SI, 1.0)):               # zabati
    s = (a + b) / 2; v = profil(t)
    obje_strane(m, [(a.x, a.y, zh - 0.5), (b.x, b.y, zh - 0.5), (b.x, b.y, zh + v), (s.x, s.y, zh + v + 0.7),
                    (a.x, a.y, zh + v)], LIM)

# pročelje: spojevi lima, traka trouglastih prozora, ulaz i natpis
Duz = (SI - JI).length; u = (SI - JI) / Duz; n = Vector((u.y, -u.x))
if n.x < 0: n = -n
ang = math.atan2(u.y, u.x)
def tf(s, h, van=0.06):
    p = JI + u * s + n * van; return (p.x, p.y, zh + h)
def polje(s0, s1, h0, h1, rgb, van=0.06):
    obje_strane(m, [tf(s0, h0, van), tf(s1, h0, van), tf(s1, h1, van), tf(s0, h1, van)], rgb)
for k_ in range(1, int(Duz // 2.4)):
    polje(k_ * 2.4 - 0.03, k_ * 2.4 + 0.03, 0.0, profil(k_ * 2.4 / Duz) - 0.15, LIM_T, 0.03)
polje(3.0, 30.0, 3.7, 5.3, OKVIR, 0.07); polje(3.2, 29.8, 3.85, 5.15, STAKLO, 0.1)
s = 3.2
while s < 29.0:
    greda(m, tf(s, 3.85, 0.13), tf(s + 1.1, 5.15, 0.13), 0.1, OKVIR)
    greda(m, tf(s + 1.1, 5.15, 0.13), tf(s + 2.2, 3.85, 0.13), 0.1, OKVIR)
    s += 2.2
polje(31.0, Duz - 1.5, 0.05, 4.2, OKVIR, 0.08); polje(31.2, Duz - 1.7, 0.1, 4.05, STAKLO, 0.11)
for k_ in range(1, 10):
    x = 31.2 + k_ * (Duz - 32.9) / 10; polje(x - 0.04, x + 0.04, 0.1, 4.05, OKVIR, 0.14)
for h in (1.4, 2.8): polje(31.2, Duz - 1.7, h - 0.04, h + 0.04, OKVIR, 0.14)
q = JI + u * (31.0 + (Duz - 32.5) / 2) + n * 1.0
m.kutija(q.x, q.y, zh + 4.35, Duz - 32.0, 2.0, 0.22, ang, OKVIR)             # nadstrešnica nad ulazom
for s, h, rgb in ((12.3, 8.2, CRVENA), (13.4, 7.5, CRVENA), (13.4, 8.9, CRVENA), (14.5, 8.2, boja('#e0a521'))):
    obje_strane(m, [tf(s - 0.6, h, 0.1), tf(s, h - 0.6, 0.1), tf(s + 0.6, h, 0.1), tf(s, h + 0.6, 0.1)], rgb)
tekst(col, 'Westal natpis', 'WESTAL', tf(20.8, 8.4, 0.15), n, 2.0, 10.5, tuple(CRVENA), 0.7)
tekst(col, 'Westal podnatpis', 'Home & Garden Center', tf(20.8, 7.0, 0.15), n, 0.8, 10.0, tuple(TAMNO))

# parking pred halom, plava ograda uz trotoar i sivi kontejner na jugu
for k_ in range(9):
    if rnd.random() < 0.7:
        p = JI + u * (7.0 + k_ * 2.9) + n * 3.8
        auto(m, p, math.atan2(n.y, n.x), zt(p.x, p.y) + 0.1, rnd.choice(AUTA))
def lok_f(s, van):
    p = JI + u * s + n * van; return (p.x, -p.y)
ograda(m, [lok_f(-3.0, 8.6), lok_f(36.0, 8.6)], 1.5, PLAVA, 2.4, (0.25, 0.8, 1.35), 0.07)
q = JI + u * 1.0 + n * 5.0
m.kutija(q.x, q.y, zt(q.x, q.y), 7.0, 2.8, 2.9, ang, boja('#b9bbbc'))

# -------------------------------------------- niža krila iza ----------------------------------------
def krilo(pts, visina, zid, krov, vrata_prema=None):
    P = tlocrt(pts); z0 = teren_z(P)
    ocisti_zelenilo(lambda t: unutra(P, t))
    for i in range(len(P)):
        L, u_, n_, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.5, visina, zid)
        blok(L / 2, visina - 0.1, L + 0.1, 0.2, 0.4, OKVIR, -0.1)
        if L > 14:
            for j in range(int(L // 6)):
                s = 3.5 + j * 6.0
                ploha(s - 1.3, s + 1.3, 0.05, 2.9, TAMNO if j % 2 else STAKLO, 0.06)
    ploha_krova(m, P, z0 + visina + 0.1, krov)
    return P, z0

krilo([(434.0, 515.0), (450.0, 511.0), (458.0, 540.0), (441.0, 544.0)], 5.2, boja('#d7d8d6'), boja('#e3e4e2'))
krilo([(450.0, 511.0), (463.6, 508.0), (471.7, 538.0), (458.0, 540.0)], 6.4, LIM, boja('#d2d5d7'))

# zaobljena bijela zgrada uz pumpu: dva sprata, staklene trake i bačvasti krov
Z = tlocrt([(443, 484), (444, 481), (446, 479), (449, 479), (448, 476), (450, 471), (453, 470), (457, 469),
            (460, 470), (464, 475), (473, 473), (477, 489), (461, 492), (448, 489), (445, 487)])
zz = teren_z(Z)
ocisti_zelenilo(lambda t: unutra(Z, t))
for i in range(len(Z)):
    L, u_, n_, blok, ploha, tacka = lice(Z, m, i, zz)
    ploha(0, L, -0.5, 6.4, BIJELO)
    if L > 1.0:
        for h0, h1 in ((0.4, 2.7), (3.7, 5.4)):
            ploha(0.25, L - 0.25, h0, h1, STAKLO, 0.05)
            ploha(L / 2 - 0.04, L / 2 + 0.04, h0, h1, OKVIR, 0.07)
        blok(L / 2, 3.0, L, 0.35, 0.3, OKVIR, 0.0)
mansarda(m, Z, zz + 6.4, 0.9, 2.2, 0.3, OKVIR, vrh=BIJELO)
bacva = [(450.0, 474.0), (470.0, 478.0)]                    # bačvasti krov po sredini
a, b = B(bacva[0]), B(bacva[1]); os_ = (b - a).normalized(); nn = Vector((-os_.y, os_.x))
for i in range(8):
    f0, f1 = math.pi * i / 8, math.pi * (i + 1) / 8
    pts = []
    for kraj, f in ((a, f0), (b, f0), (b, f1), (a, f1)):
        p = kraj + nn * (math.cos(f) * 5.0 + 0.0) - nn * 2.0
        pts.append((p.x, p.y, zz + 7.2 + math.sin(f) * 2.0))
    obje_strane(m, pts, BIJELO)

# ---------------------------------- natkrivena skladišta uz stražnju ulicu -------------------------
krilo([(383.5, 531.0), (401.0, 530.0), (401.5, 548.5), (384.0, 549.0)], 5.6, boja('#c9ccce'), boja('#e6e7e5'))
for k_ in range(10):                                        # otvorena nadstrešnica s paletama
    x = 402.0 + k_ * 5.6
    for z_, h in ((543.0, 3.9), (548.6, 3.2)):
        p = B((x, z_)); m.kutija(p.x, p.y, zt(p.x, p.y), 0.2, 0.2, h, 0, TAMNO)
krajevi = [(401.5, 542.4), (456.5, 542.4), (456.5, 549.2), (401.5, 549.2)]
obje_strane(m, [(p.x, p.y, zt(p.x, p.y) + (4.1 if i < 2 else 3.3)) for i, p in enumerate(B(k_) for k_ in krajevi)],
            boja('#dcdedc'))
zid(m, [(401.5, 549.0), (456.5, 549.0)], 3.1, 0.2, boja('#c9ccce'), OKVIR)

# ------------------------------------------- palete s materijalom -----------------------------------
ROBA = [boja(h) for h in ('#b5603f', '#a9a8a2', '#d8d5cc', '#8f8d87', '#c9803f', '#3f6aa8', '#d4b23c')]
def paleta(x, z, ugao):
    p = B((x, z)); h = zt(p.x, p.y) + 0.07
    m.kutija(p.x, p.y, h, 1.3, 1.1, 0.14, ugao, boja('#9b7a52'))
    rgb = rnd.choice(ROBA)
    for k_ in range(rnd.randint(1, 3)):
        m.kutija(p.x, p.y, h + 0.14 + k_ * 0.62, 1.2, 1.0, 0.55, ugao, rgb)

def polje_paleta(a, b, redova, korak_reda, prazno=0.12):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; u_ = d / L; n_ = Vector((-u_.y, u_.x))
    ugao = math.atan2(-u_.y, u_.x)
    for r in range(redova):
        s = 0.0
        while s <= L:
            if rnd.random() > prazno:
                p = a + u_ * s + n_ * r * korak_reda; paleta(p.x, p.y, ugao)
            s += 1.55

polje_paleta((346.0, 516.5), (393.0, 493.5), 2, 1.35)        # uz zid stadiona
polje_paleta((343.0, 524.0), (366.0, 513.0), 2, 1.35)
polje_paleta((370.0, 515.0), (392.0, 505.0), 3, 1.35, 0.25)
polje_paleta((340.0, 538.0), (378.0, 535.0), 2, 1.35)
polje_paleta((344.0, 546.5), (380.0, 543.5), 2, 1.35, 0.2)
polje_paleta((404.0, 546.0), (453.0, 546.0), 1, 1.35, 0.3)   # pod nadstrešnicom
for x, z, duz in ((356.0, 527.0, 7.0), (360.0, 530.5, 6.0), (386.0, 521.0, 5.0)):   # snopovi armature i cijevi
    p = B((x, z))
    for k_ in range(5):
        m.kutija(p.x, p.y + k_ * 0.28, zt(p.x, p.y) + 0.1, duz, 0.18, 0.18, 0.4, boja('#6f5a48'))
vozilo(390.0, 512.0, 1.2); vozilo(377.0, 524.0, 0.4)
polje_paleta((406.0, 535.0), (430.0, 530.0), 3, 1.5, 0.3)   # skladište iza druge ograde
# dvije ograde odvajaju oba skladišta od parkinga (po korisniku)
METAL = boja('#4a4f55')
ograda(m, [(399.0, 531.5), (435.5, 516.0)], 2.0, METAL, 1.2, (0.12, 0.55, 0.97), 0.1)
ograda(m, [(398.0, 531.5), (396.3, 482.5)], 2.0, METAL, 1.2, (0.12, 0.55, 0.97), 0.1)
zid(m, [(333.0, 530.0), (334.0, 546.0), (345.0, 552.0), (383.0, 549.5)], 1.8, 0.2, boja('#b9b7ae'), OKVIR)

# ograda između Binga i dvorišta Čavkunovića (po korisniku)
ograda(m, [(397.0, 481.5), (404.6, 484.9), (426.2, 472.8), (462.5, 451.6), (474.0, 445.5)], 1.8, METAL, 1.2, (0.12, 0.55, 0.97), 0.1)

am.objekat(col, kit.mat_boja('Asfalt · Westal', kit.boja('asfalt'), 0.85))
m.objekat(col, kit.mat_atribut('Westal · boje', 0.75))
log('Westal: hala, parking i skladište')
