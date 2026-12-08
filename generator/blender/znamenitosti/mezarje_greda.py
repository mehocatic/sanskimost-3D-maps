# Faza znamenitosti (generator): Gradsko mezarje Greda.
# Obris, staze, kućica i stabla precrtani su sa satelitskog snimka (Google, centar 44.76429, 16.67937,
# 0,5417 m po tački) i OSM-a (w69021706, w41073079, w42037345). Kapija je prema fotografiji: kameni zid s
# malim lukom za pješake i velikim za vozila, željezna krila, ploča na stubu i tabla lijevo.
# PROCJENA: mjesto i mjere kapije, ograda oko mezarja, kućica pod krošnjama, vrste i veličine nadgrobnika.
# Natpisi se ne ispisuju.
import os, sys, math, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Mezarje Greda')
m = kit.Mreza('Mezarje Greda')
rnd = random.Random(1453)

KAMEN = [boja(h) for h in ('#b8b3a8', '#a9a49a', '#c4bfb3', '#9d988e')]
FUGA = boja('#8d887e'); GVOZDE = boja('#4a3d36'); PLOCA = boja('#a8705a'); KAPA = boja('#c9c5ba')
BIJELI = [boja(h) for h in ('#f4f3ee', '#e9e8e1', '#dcdad2')]
SIVI = [boja(h) for h in ('#b9b9b4', '#9fa09b', '#8b8d89')]
HUMKA = [boja(h) for h in ('#5d7a3c', '#6b8a45', '#7a6c4c', '#547035')]
ASFALT = boja('#8b8a86'); SLJUNAK = boja('#b7ae9a'); OGRADA = boja('#55585a')


def S(px, py):
    """tačka satelitskog snimka -> lokalno (x, z)"""
    return (977.9 + (px - 400) * 0.5417, 267.7 + (py - 300) * 0.5417)


OBRIS = [S(*p) for p in ((195, 131), (216, 128), (246, 136), (266, 118), (292, 97), (303, 89), (336, 100), (380, 131), (421, 170),
                         (470, 214), (521, 232), (560, 245), (624, 262), (641, 291), (660, 330), (668, 373), (600, 400),
                         (520, 431), (430, 468), (341, 501), (256, 528), (259, 480), (262, 434), (225, 421), (186, 409),
                         (196, 390), (209, 352), (198, 336), (194, 290), (190, 205))]
P = smjer_ccw([B(p) for p in OBRIS])

# putevi: asfaltirani kolski (ulaz od kapije pa uzbrdo) i travnate staze između polja
GLAVNI = [(844.6, 319.7), (853.5, 320.7), (871.6, 325.9), (904.7, 332.4), (927.0, 335.0), (933.5, 331.0), (935.3, 322.0),
          (936.1, 300.6), (936.8, 270.0), (937.2, 235.0), (936.0, 210.0), (929.6, 196.0), (926.0, 190.0)]
ULAZNI = [(834.8, 346.4), (835.0, 333.0), (838.9, 321.9), (844.6, 319.7)]
STAZE = [[(937.1, 257.2), (951.6, 252.7), (970.3, 244.9), (991.5, 236.4), (997.2, 250.2), (1003.6, 277.4)],
         [(936.6, 283.6), (966.9, 280.5), (1003.6, 277.4), (1054.4, 274.1), (1082.0, 266.7), (1102.0, 262.0)],
         [(936.1, 300.6), (983.4, 297.0), (1028.6, 292.7), (1088.8, 285.7), (1110.2, 288.5), (1111.0, 308.8), (1098.5, 315.8),
          (1021.1, 322.4), (946.5, 330.0), (935.3, 331.5)],
         [(937.1, 257.2), (951.6, 252.7), (970.3, 244.9), (991.5, 236.4)],
         [(1082.0, 266.7), (1081.4, 257.8), (1072.9, 248.9), (1051.9, 239.6), (1036.2, 230.7), (1009.9, 228.6), (992.3, 229.4),
          (991.5, 236.4)]]
# kućica pod krošnjama uz prilaz i proširenje pred njom
KUCA = S(193, 307)
PROSIRENJE = [(857.5, 262.0), (866.0, 258.0), (870.8, 285.0), (870.0, 300.0), (864.5, 317.5), (852.0, 314.0), (850.0, 300.0)]
# krošnje sa snimka: (tačka snimka, veličina)
KROSNJE = [(S(*p), v) for p, v in (((237, 103), 1.0), ((258, 95), 1.15), ((278, 106), 0.9), ((243, 128), 0.8), ((282, 150), 0.7),
                                   ((205, 270), 1.1), ((212, 303), 0.9), ((207, 340), 1.2), ((196, 360), 0.9),
                                   ((264, 270), 1.15), ((272, 300), 0.95), ((268, 245), 0.8), ((283, 372), 0.7), ((333, 362), 0.55))]
TUJE = [S(*p) for p in ((347, 368), (352, 366), (357, 369), (371, 361), (376, 364), (390, 355), (396, 357), (401, 354),
                        (344, 398), (350, 399), (366, 396), (371, 394), (384, 393), (390, 391), (398, 389), (520, 380), (524, 378))]


def udaljenost(q, linija):
    d = 1e9
    for a, b in zip(linija, linija[1:]):
        a, b = B(a), B(b); u = b - a
        t = max(0.0, min(1.0, (q - a).dot(u) / max(1e-6, u.length_squared)))
        d = min(d, (q - a - u * t).length)
    return d


def pas(linija, sirina, rgb, dz):
    """traka po terenu kroz lokalne tačke"""
    for a, b in zip(linija, linija[1:]):
        a, b = B(a), B(b); n = max(1, round((b - a).length / 3.0))
        u = (b - a).normalized(); s = Vector((-u.y, u.x)) * sirina / 2
        for i in range(n):
            p, q = a.lerp(b, i / n) - u * 0.15, a.lerp(b, (i + 1) / n) + u * 0.15
            c = [p - s, q - s, q + s, p + s]
            m.poly([(t.x, t.y, zt(t.x, t.y) + dz) for t in c], rgb)


ocisti_zelenilo(lambda t: unutra(P, t))
podloga(m, PROSIRENJE, SLJUNAK, 0.09)
pas(ULAZNI, 4.2, ASFALT, 0.16)
pas(GLAVNI, 3.6, ASFALT, 0.17)
for st in STAZE: pas(st, 1.9, SLJUNAK, 0.13)

# ---------------------------------------------------------------- mezari ----------------------------------------
# duža osa mezara je približno SI–JZ (smjer 62° od sjevera), uzglavlje na jugozapadu; redovi su okomiti na nju
KURS = math.radians(62.0)
DUZ = Vector((math.sin(KURS), math.cos(KURS)))            # Blender XY: x istok, y sjever
POPR = Vector((-DUZ.y, DUZ.x))
ANG = math.atan2(DUZ.y, DUZ.x)


def nisan(q, z, h, rgb, sa_turbanom):
    """uzani kameni nišan s kapom ili šiljatim vrhom"""
    m.kutija(q.x, q.y, z - 0.1, 0.2, 0.24, h, ANG, rgb, False)
    if sa_turbanom: m.kutija(q.x, q.y, z + h - 0.12, 0.3, 0.34, 0.2, ANG, rgb)
    else: m.kutija(q.x, q.y, z + h - 0.1, 0.14, 0.14, 0.14, ANG + 0.785, rgb)


def mezar(q):
    z = zt(q.x, q.y)
    vrsta = rnd.random()
    glava = q - DUZ * 0.95; noge = q + DUZ * 0.95
    if vrsta < 0.34:                                       # bijeli mramorni okvir s pločom ili zasadom
        kam = rnd.choice(BIJELI)
        for s in (-0.5, 0.5):
            c = q + POPR * s; m.kutija(c.x, c.y, z - 0.1, 2.1, 0.16, 0.42, ANG, kam, False)
        for c in (glava, noge): m.kutija(c.x, c.y, z - 0.1, 0.16, 1.16, 0.42, ANG, kam, False)
        m.kutija(q.x, q.y, z - 0.1, 1.9, 0.86, 0.3, ANG, kam if rnd.random() < 0.4 else rnd.choice(HUMKA), False)
        nisan(glava, z + 0.2, rnd.uniform(0.95, 1.35), rnd.choice(BIJELI), rnd.random() < 0.55)
        nisan(noge, z + 0.2, rnd.uniform(0.55, 0.8), rnd.choice(BIJELI), False)
    elif vrsta < 0.58:                                     # niski betonski okvir
        kam = rnd.choice(SIVI)
        for s in (-0.48, 0.48):
            c = q + POPR * s; m.kutija(c.x, c.y, z - 0.1, 2.0, 0.14, 0.3, ANG, kam, False)
        for c in (glava, noge): m.kutija(c.x, c.y, z - 0.1, 0.14, 1.1, 0.3, ANG, kam, False)
        m.kutija(q.x, q.y, z - 0.1, 1.85, 0.82, 0.22, ANG, rnd.choice(HUMKA), False)
        nisan(glava, z + 0.1, rnd.uniform(0.8, 1.15), rnd.choice(BIJELI + SIVI[:1]), rnd.random() < 0.4)
        nisan(noge, z + 0.1, rnd.uniform(0.45, 0.65), kam, False)
    else:                                                  # humka s nišanima
        m.kutija(q.x, q.y, z - 0.1, 1.8, 0.7, rnd.uniform(0.18, 0.3), ANG, rnd.choice(HUMKA), False)
        nisan(glava, z, rnd.uniform(0.75, 1.3), rnd.choice(BIJELI + SIVI), rnd.random() < 0.3)
        if rnd.random() < 0.75: nisan(noge, z, rnd.uniform(0.4, 0.7), rnd.choice(SIVI + BIJELI[:1]), False)


KORAK_D, KORAK_P = 2.95, 1.72
cen = sum(P, Vector((0, 0))) / len(P)
ivica = [(p.x, -p.y) for p in P] + [(P[0].x, -P[0].y)]
broj = 0
for i in range(-70, 71):
    for j in range(-110, 111):
        q = cen + DUZ * (i * KORAK_D) + POPR * (j * KORAK_P)
        q += DUZ * (math.sin(j * 0.23) * 0.35 + rnd.uniform(-0.12, 0.12)) + POPR * rnd.uniform(-0.1, 0.1)
        if not unutra(P, q) or udaljenost(q, ivica) < 1.7: continue
        if udaljenost(q, GLAVNI) < 3.3 or udaljenost(q, ULAZNI) < 3.5: continue
        if any(udaljenost(q, st) < 2.1 for st in STAZE): continue
        if (q - B(KUCA)).length < 7.5 or unutra([B(p) for p in PROSIRENJE], q): continue
        if rnd.random() < 0.07: continue                   # prazna mjesta
        mezar(q); broj += 1

# ---------------------------------------------------------------- ograda ----------------------------------------
# niska ograda po obrisu; prekid na prilazu kod kapije i na putu
rub = OBRIS + [OBRIS[0]]
for a, b in zip(rub, rub[1:]):
    a_, b_ = B(a), B(b); n = max(1, round((b_ - a_).length / 2.6))
    for i in range(n):
        p, q = a_.lerp(b_, i / n), a_.lerp(b_, (i + 1) / n); c = (p + q) / 2
        if udaljenost(c, GLAVNI) < 3.5 or udaljenost(c, ULAZNI) < 4.0 or unutra([B(t) for t in PROSIRENJE], c): continue
        zp, zq = zt(p.x, p.y), zt(q.x, q.y)
        greda(m, (p.x, p.y, zp - 0.1), (p.x, p.y, zp + 1.15), 0.12, OGRADA)
        for h in (0.55, 1.05): greda(m, (p.x, p.y, zp + h), (q.x, q.y, zq + h), 0.06, OGRADA)

# ---------------------------------------------------------------- kapija ----------------------------------------
# sredina velikog luka stoji na putu; zid je okomit na prilaz, lice gleda na zapad
G = B((854.5, 321.2))
ULAZ = (B((871.6, 325.9)) - B((844.6, 319.7))).normalized()   # smjer ulaska
LIJEVO = Vector((-ULAZ.y, ULAZ.x))
ang_g = math.atan2(LIJEVO.y, LIJEVO.x)
z0 = zt(G.x, G.y)


def gt(s, van=0.0):
    """tačka na kapiji: s ulijevo od sredine velikog luka, van prema prilazu"""
    return G + LIJEVO * s - ULAZ * van


def blok(s0, s1, za, zb, rgb, dub=0.65, van=0.0):
    c = gt((s0 + s1) / 2, van); m.kutija(c.x, c.y, z0 + za, s1 - s0, dub, zb - za, ang_g, rgb)


def zidano(s0, s1, za, zb):
    """kameni zid u redovima blokova nejednake nijanse"""
    red = 0; z = za
    while z < zb - 0.02:
        vis = min(0.26, zb - z); s = s0
        while s < s1 - 0.02:
            sir = min(s1 - s, rnd.uniform(0.32, 0.6) * (0.5 if s == s0 and red % 2 else 1.0))
            blok(s, s + sir - 0.025, z, z + vis - 0.025, rnd.choice(KAMEN), 0.66)
            s += sir
        blok(s0 + 0.01, s1 - 0.01, z, z + vis, FUGA, 0.6)
        z += vis; red += 1


VEL, MAL = 2.35, 0.7                                      # polovina širine velikog i malog otvora
SM = VEL + 0.8 + MAL                                      # sredina malog luka
VRH = 4.3
zidano(-VEL - 0.85, -VEL, -0.3, VRH - 0.35)               # desni stub
zidano(VEL, VEL + 0.8, -0.3, VRH - 0.35)                  # srednji stub
zidano(SM + MAL, SM + MAL + 0.7, -0.3, VRH - 0.35)        # lijevi stub
for sred, pola, peta, uzdig in ((0.0, VEL, 2.55, 0.95), (SM, MAL, 2.35, 0.7)):
    s = sred - pola
    while s < sred + pola - 0.01:                          # popuna iznad luka
        s1 = min(sred + pola, s + 0.18)
        t = ((s + s1) / 2 - sred) / pola
        zidano(s, s1, peta + uzdig * math.sqrt(max(0.0, 1 - t * t)), VRH - 0.35)
        s = s1
    for k in range(15):                                    # klinasti kamenovi luka
        a0, a1 = math.pi * k / 15, math.pi * (k + 1) / 15
        c0 = gt(sred + math.cos(a0) * (pola + 0.12), 0.36); c1 = gt(sred + math.cos(a1) * (pola + 0.12), 0.36)
        greda(m, (c0.x, c0.y, z0 + peta + math.sin(a0) * (uzdig + 0.12)), (c1.x, c1.y, z0 + peta + math.sin(a1) * (uzdig + 0.12)),
              0.22, KAMEN[k % 2 * 2])
    for dio in (-1, 1):                                    # željezna krila: šipke do luka
        s = sred + dio * 0.07
        while abs(s - sred) < pola - 0.05:
            t = (s - sred) / pola
            h = peta - 0.35 + uzdig * math.sqrt(max(0.0, 1 - t * t))
            c = gt(s); greda(m, (c.x, c.y, z0 + 0.08), (c.x, c.y, z0 + h), 0.045, GVOZDE)
            s += dio * 0.19
    for h in (0.25, 1.0, 2.1):
        a_, b_ = gt(sred - pola + 0.05), gt(sred + pola - 0.05)
        greda(m, (a_.x, a_.y, z0 + h), (b_.x, b_.y, z0 + h), 0.07, GVOZDE)
blok(-VEL - 0.95, SM + MAL + 0.8, VRH - 0.35, VRH - 0.1, KAPA, 0.78)
blok(-VEL - 0.85, SM + MAL + 0.7, VRH - 0.1, VRH + 0.05, KAMEN[1], 0.62)
blok(VEL + 0.1, VEL + 0.7, 2.75, 3.65, PLOCA, 0.08, 0.37)  # ploča na srednjem stubu (bez natpisa)
# kratki krilni zidovi do ograde
zidano(-VEL - 2.6, -VEL - 0.85, -0.3, 1.5); zidano(SM + MAL + 0.7, SM + MAL + 2.2, -0.3, 1.5)
# tabla s obavijestima lijevo od kapije, na zelenim stubićima
for s in (SM + MAL + 1.5, SM + MAL + 2.7):
    c = gt(s, 1.6); greda(m, (c.x, c.y, zt(c.x, c.y) - 0.1), (c.x, c.y, zt(c.x, c.y) + 2.5), 0.09, boja('#4c8a58'))
blok(SM + MAL + 1.35, SM + MAL + 2.85, 1.15, 2.45, boja('#eef0ee'), 0.07, 1.62)
blok(SM + MAL + 1.55, SM + MAL + 2.65, 1.95, 2.3, boja('#3d6fa8'), 0.03, 1.68)
ocisti_zelenilo(lambda t: (t - G).length < 10)

# ---------------------------------------------------------------- kućica i stabla --------------------------------
k = B(KUCA); zk = zt(k.x, k.y)
ocisti_zelenilo(lambda t: (t - k).length < 6)
m.kutija(k.x, k.y, zk - 0.4, 6.4, 4.8, 3.2, 0.25, boja('#e7e4da'))
ca, sa = math.cos(0.25), math.sin(0.25)
ugao = lambda a_, b_, h: (k.x + a_ * ca - b_ * sa, k.y + a_ * sa + b_ * ca, zk + h)
for sg in (-1, 1):
    obje_strane(m, [ugao(-3.6, sg * 2.8, 2.7), ugao(3.6, sg * 2.8, 2.7), ugao(3.6, 0, 4.1), ugao(-3.6, 0, 4.1)], boja('#6f747a'))
for kraj in (-3.2, 3.2):
    obje_strane(m, [ugao(kraj, -2.4, 2.8), ugao(kraj, 2.4, 2.8), ugao(kraj, 0, 3.95)], boja('#e7e4da'))
for a_ in (-1.9, 0.0, 1.9):
    obje_strane(m, [ugao(a_ - 0.45, -2.43, 0.9), ugao(a_ + 0.45, -2.43, 0.9), ugao(a_ + 0.45, -2.43, 2.1), ugao(a_ - 0.45, -2.43, 2.1)],
                boja('#46576a'))

for p, v in KROSNJE:
    drvo(col, p, v, rnd)
TUJA = [boja('#274a30'), boja('#31563a')]
for p in TUJE:                                              # uzane tamne tuje među mezarima
    q = B(p); z = zt(q.x, q.y); h = rnd.uniform(3.6, 5.6); r = rnd.uniform(0.5, 0.75); rgb = rnd.choice(TUJA)
    dno = [(q.x + math.cos(math.tau * i / 8) * r, q.y + math.sin(math.tau * i / 8) * r, z + 0.5) for i in range(8)]
    sred = [(q.x + math.cos(math.tau * i / 8) * r * 0.8, q.y + math.sin(math.tau * i / 8) * r * 0.8, z + h * 0.65) for i in range(8)]
    for i in range(8):
        j = (i + 1) % 8
        m.poly([dno[i], dno[j], sred[j], sred[i]], rgb)
        m.poly([sred[i], sred[j], (q.x, q.y, z + h)], rgb)
        m.poly([(q.x, q.y, z), dno[j], dno[i]], rgb)

m.objekat(col, kit.mat_atribut('Mezarje Greda', 0.85))
log('mezarje greda: mezara', broj)
