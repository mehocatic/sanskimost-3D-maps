"""Detaljno ostrvo: Šehidsko mezarje u Vrhpolju, na raskršću magistrale M15 i puta R410.

blender -b --python-exit-code 1 --python generator/opcina/vrhpolje_mezarje.py
Raspored je precrtan sa satelitskog snimka (centar 44.6855, 16.7336; 0,272 m po tački), a izgled je prema
Street Viewu: visoki bijeli nišani u redovima na padini, bijeli otvoreni paviljon s lukovima i tamnim krovom
na vrhu, spomen-česma s lukom u parku uz raskršće, jarboli, živica, niski zid sa željeznom ogradom i
kamenim stubovima uz magistralu, smreke na zapadnom rubu.
PROCJENA: mjere paviljona i česme, broj nišana (redovi su popunjeni po poljima sa snimka), vrsta cvijeća.
Natpisi, imena i grbovi se ne crtaju.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, udaljenost, zgusni, u_poligonu
from zajedno import u_lokalno
import pecina as pe
import selo
import skola_vrhpolje

o = Ostrvo('vrhpolje-mezarje', 63)
R = o.R
CX, CZ = u_lokalno(o.k, 44.6855, 16.7336)


def T(*p):
    return [(CX + (a - 400) * 0.272, CZ + (b - 300) * 0.272) for a, b in p]


def t(a, b):
    return T((a, b))[0]


MEZARJE = T((430, 207), (502, 232), (566, 238), (533, 332), (493, 440), (458, 506), (380, 572), (262, 650), (212, 606),
            (200, 520), (234, 466), (290, 406), (337, 348), (386, 262))
POLJA = [T((430, 214), (488, 230), (350, 447), (297, 400), (352, 304)),                  # zapadno od glavne staze
         T((294, 417), (396, 523), (370, 541), (290, 600), (270, 590), (266, 556), (236, 548), (218, 520), (234, 478)),  # južno
         T((398, 440), (466, 492), (448, 510), (386, 458))]                              # mali dio uz cestu
PARK = T((420, 140), (505, 148), (574, 176), (570, 232), (502, 230), (432, 206))
ASFALT_P = T((424, 142), (500, 152), (502, 196), (478, 208), (434, 196))
VRT = T((503, 172), (566, 184), (562, 226), (506, 224))
STAZA = T((525, 172), (478, 242), (345, 458))                                            # staze kao u OSM-u
POPRECNA = T((293, 412), (345, 458), (402, 523))
KA_PAVILJONU = T((402, 523), (372, 547), (276, 615), (254, 599))
ZAPADNA = T((293, 412), (230, 474), (212, 520), (230, 559))
PRSTEN = T((254, 599), (261, 579), (255, 564), (242, 557), (230, 559), (220, 571), (222, 591), (238, 601), (254, 599))
PAV = t(241, 579)
CESMA = t(520, 222)

o.jezera_ostrog()                                           # bara sjeveroistočno od škole: voda i bez šume na njoj (ranije je šuma ostrva prekrivala vodu oštrog sloja)

# blaga zaravan pod parkom i česmom
hp = selo.ravnaj(o, *t(505, 190), 18.0, 34.0)
selo.ravnaj(o, *PAV, 5.0, 11.0)
skola_vrhpolje.zaravni(o)                                   # OŠ „Vrhpolje“, istočno od raskršća

col = o.osnovne_boje()
maska = pe.meko(o.X, o.Z, MEZARJE + [], 2.5)
pe.oboji(col, maska, (0.17, 0.36, 0.07))                    # njegovana kratka trava
pe.oboji(col, pe.meko(o.X, o.Z, PARK, 1.5), (0.19, 0.38, 0.08))
pe.oboji(col, pe.meko(o.X, o.Z, ASFALT_P, 0.8), (0.30, 0.30, 0.29))
o.teren(col)

m = kit.Mreza('Mezarje')
BIJ = (0.80, 0.80, 0.76); BIJ2 = (0.70, 0.71, 0.68); PLOCE = (0.50, 0.48, 0.42); KAMEN = (0.52, 0.48, 0.38)
KAMEN_T = (0.36, 0.33, 0.27); GVOZDE = (0.30, 0.32, 0.33); KROV = (0.09, 0.10, 0.11); TAMNO = (0.03, 0.03, 0.035)


def pas(linija, sirina, boja, iznad):
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in zgusni(linija, 1.5)], sirina, iznad, boja, pratiteren=True)


pas(STAZA, 2.4, PLOCE, 0.22); pas(POPRECNA, 2.0, PLOCE, 0.21); pas(KA_PAVILJONU, 1.6, PLOCE, 0.2)
pas(ZAPADNA, 1.6, PLOCE, 0.2); pas(PRSTEN, 1.3, PLOCE, 0.19)


def segment_d(x, z, linija):
    return float(udaljenost(np.array(x), np.array(z), linija))


# ---------------------------------------------------------------- nišani ------------------------------------------
# redovi idu od sjeverozapada ka jugoistoku (smjer 135°), a duža osa mezara od jugozapada ka sjeveroistoku
RED = (math.cos(math.radians(45)), math.sin(math.radians(45)))        # x istok, z jug
OSA = (math.sin(math.radians(45)), -math.cos(math.radians(45)))       # od uzglavlja (JZ) ka nogama (SI)
ANG = math.radians(45)


def nisan(x, z, visina, sirina, boja):
    """uzan bijeli kameni stub sa šiljatim vrhom"""
    h = o.h_at(x, z)
    m.kutija(x, -z, h - 0.15, sirina, sirina * 0.8, visina + 0.15, ANG, boja, False)
    c, s = math.cos(ANG), math.sin(ANG)
    q = [(x + (a * c - b * s) * sirina / 2, -z + (a * s + b * c) * sirina * 0.4, h + visina) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vrh = (x, -z, h + visina + 0.2)
    for i in range(4):
        m.poly([q[i], q[(i + 1) % 4], vrh], boja)


broj = 0
x0, z0 = t(360, 400)
for i in range(-45, 46):
    for j in range(-60, 61):
        x = x0 + RED[0] * j * 1.55 + OSA[0] * i * 3.3
        z = z0 + RED[1] * j * 1.55 + OSA[1] * i * 3.3
        if not any(u_poligonu(x, z, p) for p in POLJA): continue
        if segment_d(x, z, STAZA) < 2.4 or segment_d(x, z, POPRECNA) < 2.0 or segment_d(x, z, KA_PAVILJONU) < 1.8: continue
        if math.hypot(x - PAV[0], z - PAV[1]) < 6.5: continue
        b = BIJ if R.random() < 0.85 else BIJ2
        nisan(x - OSA[0] * 0.95, z - OSA[1] * 0.95, R.uniform(1.45, 1.65), 0.27, b)      # uzglavni
        nisan(x + OSA[0] * 0.95, z + OSA[1] * 0.95, 0.55, 0.2, b)                        # nožni
        m.kutija(x, -z, o.h_at(x, z) - 0.1, 0.6, 1.7, 0.2, -ANG, (0.12, 0.26, 0.05), False)
        broj += 1

# ---------------------------------------------------------------- ograda uz mezarje --------------------------------
def ograda(linija, stubovi=7.5):
    """niski betonski zid, željezne šipke i kameni stubovi"""
    g = zgusni(linija, 1.5)
    s = 0.0; zadnji = -99.0
    for a, b in zip(g[:-1], g[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ang = math.atan2(-(b[1] - a[1]), b[0] - a[0])
        cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        h = o.h_at(cx, cz)
        m.kutija(cx, -cz, h - 0.35, L + 0.03, 0.28, 0.75, ang, PLOCE)
        for k in range(int(L / 0.28) + 1):
            f = k * 0.28 / L
            x, z = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            m.kutija(x, -z, h + 0.4, 0.05, 0.05, 0.75, ang, GVOZDE, False)
        pe.greda(m, (a[0], -a[1], o.h_at(*a) + 1.12), (b[0], -b[1], o.h_at(*b) + 1.12), 0.08, 0.06, GVOZDE)
        if s - zadnji >= stubovi:
            m.kutija(a[0], -a[1], o.h_at(*a) - 0.3, 0.55, 0.55, 1.75, ang, KAMEN)
            m.kutija(a[0], -a[1], o.h_at(*a) + 1.45, 0.68, 0.68, 0.12, ang, KAMEN_T)
            zadnji = s
        s += L


ograda(T((576, 176), (570, 236), (533, 334), (493, 442), (458, 508), (380, 574), (262, 652)))   # uz magistralu i jug
ograda(T((262, 652), (212, 608), (200, 520), (234, 466), (290, 406), (337, 348), (386, 262), (430, 207)))   # zapad
ograda(T((430, 207), (480, 224)), 4.0)

# ---------------------------------------------------------------- paviljon -----------------------------------------
px, pz = PAV
hpv = o.h_at(px, pz)


def osmo(r, h, pomak=0.0):
    return [(px + r * math.cos(math.tau * (i + pomak) / 8), -pz + r * math.sin(math.tau * (i + pomak) / 8), h) for i in range(8)]


def prsten(r0, h0_, r1, h1, boja):
    a, b = osmo(r0, h0_, 0.5), osmo(r1, h1, 0.5)
    for i in range(8):
        j = (i + 1) % 8
        m.poly([a[i], a[j], b[j], b[i]], boja)


def poklopac(r, h, boja, dolje=False):
    p = osmo(r, h, 0.5)
    m.poly(p[::-1] if dolje else p, boja)


prsten(3.6, hpv - 0.6, 3.6, hpv + 0.35, PLOCE); poklopac(3.6, hpv + 0.35, PLOCE)
stubovi_p = osmo(2.9, hpv + 0.35, 0.5)
for i in range(8):
    a, b = stubovi_p[i], stubovi_p[(i + 1) % 8]
    m.kutija(a[0], a[1], hpv + 0.35, 0.34, 0.34, 2.45, math.atan2(a[1] + pz, a[0] - px), BIJ)
    n = 10
    for k in range(n):                                       # luk između stubova: puni dio iznad krivulje
        f0, f1 = k / n, (k + 1) / n
        q0 = (a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0)
        q1 = (a[0] + (b[0] - a[0]) * f1, a[1] + (b[1] - a[1]) * f1)
        d0 = hpv + 2.45 + 0.7 * math.sqrt(max(0.0, 1 - (2 * f0 - 1) ** 2))
        d1 = hpv + 2.45 + 0.7 * math.sqrt(max(0.0, 1 - (2 * f1 - 1) ** 2))
        p = [(*q0, d0), (*q1, d1), (*q1, hpv + 3.35), (*q0, hpv + 3.35)]
        m.poly(p, BIJ); m.poly(p[::-1], BIJ)
prsten(3.15, hpv + 3.35, 3.15, hpv + 3.6, BIJ); poklopac(3.15, hpv + 3.35, BIJ2, True)
prsten(3.7, hpv + 3.6, 3.7, hpv + 3.72, KROV); poklopac(3.7, hpv + 3.6, KROV, True)
prsten(3.7, hpv + 3.72, 2.5, hpv + 4.5, KROV)
prsten(2.5, hpv + 4.5, 1.2, hpv + 5.05, KROV)
prsten(1.2, hpv + 5.05, 0.1, hpv + 5.35, KROV)
m.kutija(px, -pz, hpv + 5.25, 0.08, 0.08, 0.7, 0.0, (0.55, 0.45, 0.10))

# ---------------------------------------------------------------- spomen-česma ---------------------------------------
sx, sz = CESMA
hc = o.h_at(sx, sz)
AC = math.radians(-18)                                       # lice gleda na jug-jugoistok


def cv(u, v):
    c, s = math.cos(-AC), math.sin(-AC)
    return sx + u * c - v * s, sz + u * s + v * c            # u udesno, v prema posmatraču (jug)


def blok(u, v, h, su, sv, visina, boja):
    x, z = cv(u, v); m.kutija(x, -z, hc + h, su, sv, visina, AC, boja)


blok(0, 0.2, -0.3, 5.2, 2.4, 0.45, PLOCE)
blok(0, 0, 0.15, 2.0, 0.9, 2.9, (0.66, 0.62, 0.50))
for strana in (-1, 1):
    blok(strana * 1.45, 0, 0.15, 0.9, 0.8, 2.0, (0.66, 0.62, 0.50))
    blok(strana * 1.45, 0, 2.15, 1.05, 0.95, 0.15, KAMEN)
    for lice in (0.41, -0.41):
        blok(strana * 1.45, lice, 0.8, 0.4, 0.04, 0.9, TAMNO)
blok(0, 0, 3.05, 2.25, 1.1, 0.18, KAMEN)
blok(0, 0, 3.23, 1.7, 0.7, 0.75, (0.66, 0.62, 0.50))
blok(0, 0, 3.98, 1.9, 0.85, 0.12, KAMEN)
for lice in (0.47, -0.47):                                   # lučna niša i tamna ploča gore
    blok(0, lice, 0.55, 0.9, 0.05, 1.35, (0.05, 0.11, 0.08))
    for k in range(5):
        blok(0, lice, 1.9 + k * 0.09, 0.9 * math.sqrt(max(0.05, 1 - (k / 5) ** 2)), 0.05, 0.095, (0.05, 0.11, 0.08))
    blok(0, lice * 0.8, 3.35, 1.4, 0.04, 0.5, TAMNO)
blok(0, 0.75, 0.15, 1.1, 0.5, 0.35, KAMEN)                   # korito

# ---------------------------------------------------------------- park: popločanje, cvjetnjaci, jarboli, živica -------
pas(T((494, 219), (512, 200), (540, 196)), 1.6, PLOCE, 0.24)
for a, b in ((516, 184), (540, 188), (556, 200), (536, 212), (554, 218)):
    x, z = t(a, b)
    h = o.h_at(x, z)
    m.kutija(x, -z, h - 0.1, 3.0, 1.9, 0.35, AC, KAMEN)
    m.kutija(x, -z, h + 0.25, 2.7, 1.6, 0.08, AC, (0.14, 0.09, 0.05))
    for _ in range(26):
        u, v = R.uniform(-1.2, 1.2), R.uniform(-0.65, 0.65)
        m.kutija(x + u, -z + v, h + 0.3, 0.22, 0.22, R.uniform(0.18, 0.38), R.random(),
                 R.choice(((0.10, 0.28, 0.05), (0.10, 0.28, 0.05), (0.55, 0.05, 0.06), (0.75, 0.74, 0.70))))
for k, (a, b) in enumerate(((534, 170), (545, 173), (556, 177))):
    x, z = t(a, b)
    boje = ((0.03, 0.08, 0.35), (0.80, 0.62, 0.05)) if k != 1 else ((0.78, 0.78, 0.76), (0.05, 0.30, 0.10))
    selo.zastava(o, m, x, z, o.h_at(x, z) + o.ZR, 8.0, boje)
ZIVICA = T((578, 182), (573, 210), (567, 240))
for x, z in zgusni(ZIVICA, 0.9):
    m.kutija(x - 1.0, -z, o.h_at(x - 1.0, z) - 0.2, 1.1, 1.05, 1.35, math.radians(-12), (0.07, 0.19, 0.04))
m.objekat(o.kolekcija('Mezarje'), kit.mat_atribut('Vrhpolje · šehidsko mezarje', 0.8))

# ---------------------------------------------------------------- putevi, kuće, zelenilo --------------------------------
# OSM-ov školski prilaz ide malo južnije od stvarnog: crta se uz školu
ZONA_S = skola_vrhpolje.zona(o)
o.pod['ceste'] = [c for c in o.pod['ceste'] if not (c['v'] == 'service' and any(u_poligonu(x, z, ZONA_S) for x, z in c['t']))]
o.putevi(preskoci=('footway',))
o.zauzmi([(x, z) for x, z in zgusni(MEZARJE + [MEZARJE[0]], 2.0)], 2.0)
o.pod['zgrade'] = [p for p in o.pod['zgrade'] if not u_poligonu(sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p), ZONA_S)]
selo.kuce(o, preskoci=[(*CESMA, 9.0), (*PAV, 8.0)])
skola_vrhpolje.nacrtaj(o)
selo.zelenilo(o, slobodno=[tuple(MEZARJE), tuple(PARK), tuple(ZONA_S)], korak=4.6)
for a, b in ((410, 190), (398, 215), (386, 238), (372, 268), (352, 300), (338, 328), (322, 356), (305, 384), (288, 410),
             (270, 438), (252, 466), (232, 496), (214, 524), (212, 556)):       # red smreka na zapadu
    x, z = t(a - 12, b)
    o.sadi('cetinar', x + R.uniform(-1, 1), z + R.uniform(-1, 1), R.uniform(0.85, 1.15))
for a, b in ((188, 598), (206, 634), (176, 560), (240, 668)):                   # krošnje iza paviljona
    o.sadi('listopadno', *t(a, b), R.uniform(0.85, 1.1))
for a, b in ((428, 150), (446, 130), (590, 168), (505, 160)):
    o.sadi('listopadno', *t(a, b), R.uniform(0.6, 0.85))
for x, z in zgusni(T((486, 480), (462, 530), (420, 580), (352, 640), (300, 690)), 1.8):   # šiblje uz cestu na jugu
    o.sadi('grm', x + R.uniform(-1, 1), z + R.uniform(-0.8, 0.8), R.uniform(0.7, 1.1))
skola_vrhpolje.drvece(o)
o.zavrsi()
print('nišana (mezara):', broj)
