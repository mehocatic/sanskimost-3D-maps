"""Detaljno ostrvo: spomen-obilježje Jama Zvečarka uz regionalnu cestu Lušci Palanka - Bosanska Krupa.

blender -b --python-exit-code 1 --python generator/opcina/jama_zvecarka.py
Izgled prema fotografijama (RTV Sana 2024, Radio BK 2024, RTV USK 2026) i Google Street Viewu: okrugli paviljon sa
srebrnom rebrastom kupolom i alemom, kameni zid s lučnim izrezom (iznutra siv, s bijelim ljiljanom i tamnom pločom),
dva kamena stuba, plato sa sivom ogradom s ljiljanima; iza, niže, kamenim stepenicama do ozidanog otvora.
Položaj paviljona (44.77702, 16.34923) dobijen je presjekom dva pogleda sa ceste; cesta iz OSM-a.
Procjene: mjere, tačan raspored stuba i zida, položaj stepenica i otvora jame. Natpisi se namjerno ne ispisuju.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni

o = Ostrvo('jama-zvecarka', 31)
R = o.R; X, Z = o.X, o.Z

P0 = (-25086.8, -1147.6)                                   # sredina paviljona
W = (0.90, 0.44)                                           # strana na kojoj je zid (istok-jugoistok)
J = (-0.35, -0.94)                                         # od paviljona prema otvoru jame (nizbrdo)
OTVOR = (P0[0] + J[0] * 11.0, P0[1] + J[1] * 11.0)
KAMEN = [(0.40, 0.38, 0.33), (0.50, 0.47, 0.40), (0.31, 0.30, 0.27), (0.46, 0.40, 0.30)]
BETON, SIVA, SREBRO, SREBRO2 = (0.60, 0.59, 0.55), (0.36, 0.37, 0.38), (0.62, 0.68, 0.74), (0.42, 0.50, 0.58)


def od(c, r, kut):
    return c[0] + r * math.cos(kut), c[1] + r * math.sin(kut)


KW = math.atan2(W[1], W[0])
KJ = math.atan2(J[1], J[0])

# --- reljef: plato u visini ceste, iza paviljona ulegnuće do otvora ----------------------------------
i0, j0 = o.indeks(P0[0] + 0.625 * 8, P0[1] - 0.78 * 8)
cesta = [(x, z) for c in o.pod['ceste'] if c['v'] == 'secondary' for x, z in c['t'] if o.u_okviru(x, z, -40)]
cesta = zgusni(sorted(cesta), 3.0)
TLO = float(o.H[o.indeks(P0[0], P0[1])])
d_pl = np.hypot(X - P0[0], Z - P0[1])
f = glatko((14.0 - d_pl) / 7.0)
o.H = o.H * (1 - f) + TLO * f
d_ot = np.hypot(X - OTVOR[0], Z - OTVOR[1])
f = glatko((9.0 - d_ot) / 5.0)
o.H = o.H * (1 - f) + (TLO - 2.8) * f
d_c = udaljenost(X, Z, cesta)

# --- boje terena --------------------------------------------------------------------------------------
col = o.osnovne_boje()
sum_ = o.sum_polje(d_c < 400, 0.09)
col[o.C != 10, :3] = (np.array((0.35, 0.48, 0.18)) + sum_[..., None] * 0.10)[o.C != 10]
T = (0.78, 0.625)                                           # smjer ceste
ukl = (X - P0[0]) * T[0] + (Z - P0[1]) * T[1]               # uz cestu (+ jugoistok)
pop = (X - P0[0]) * 0.625 + (Z - P0[1]) * -0.78             # od ceste prema šumi
prosirenje = (ukl > -34) & (ukl < -5) & (pop < -3) & (pop > -12.5) & (d_c < 11)
col[prosirenje, :3] = (np.array((0.42, 0.39, 0.31)) + o.sum_polje(prosirenje, 0.5)[..., None] * 0.08)[prosirenje]
col[d_c < 4.4, :3] = (0.42, 0.40, 0.33)
o.teren(col)

m = kit.Mreza('Spomen-obilježje')


def kvad(x, z, h0, sx, sy, visina, ang, boja):
    m.kutija(x, -z, h0 - o.ZR, sx, sy, visina, ang, boja)


def dvostrano(p, boja):
    m.poly(p, boja); m.poly(p[::-1], boja)


def luk_zid(c, r, deb, h0, h1, k0, k1, boja, n=14):
    """puni komad kružnog zida između uglova k0 i k1"""
    for i in range(n):
        a = k0 + (k1 - k0) * i / n; b = k0 + (k1 - k0) * (i + 1) / n
        u = [o.P(*od(c, r + deb / 2, k), h) for k, h in ((a, h0), (b, h0), (b, h1), (a, h1))]
        v = [o.P(*od(c, r - deb / 2, k), h) for k, h in ((a, h0), (b, h0), (b, h1), (a, h1))]
        dvostrano(u, boja); dvostrano(v, boja)
        dvostrano([u[3], u[2], v[2], v[3]], boja)


def disk(c, r, h, boja, n=48):
    dvostrano([o.P(*od(c, r, math.tau * i / n), h) for i in range(n)], boja)


# plato
H0 = TLO + 0.35
luk_zid(P0, 4.25, 0.35, TLO - 1.2, H0, 0.0, math.tau, BETON, 48)
disk(P0, 4.35, H0, BETON)

# kameni zid paviljona: redovi kamena, izrez se prema vrhu sužava (zid pri vrhu prelazi u luk)
VIS = 2.9
RED = 0.22
for red in range(int(VIS / RED)):
    v = (red + 0.5) * RED / VIS
    pola = math.radians(62 + 38 * max(0.0, (v - 0.45) / 0.55) ** 2)
    k = KW - pola + (0.04 if red % 2 else 0.0)
    while k < KW + pola - 0.02:
        s = R.uniform(0.13, 0.24); k1 = min(k + s, KW + pola)
        luk_zid(P0, 2.22, 0.36, H0 + red * RED, H0 + (red + 1) * RED - 0.025, k, k1 - 0.012, R.choice(KAMEN), 2)
        k = k1
    for strana in (-1, 1):                                   # svijetla ivica izreza
        kr = KW + strana * pola
        luk_zid(P0, 2.22, 0.42, H0 + red * RED, H0 + (red + 1) * RED, kr - 0.035, kr + 0.035, (0.78, 0.77, 0.72), 1)
# unutrašnje lice: siva ploha, bijeli ljiljan i tamna ploča (bez teksta)
luk_zid(P0, 2.00, 0.06, H0, H0 + VIS, KW - math.radians(58), KW + math.radians(58), (0.30, 0.31, 0.32), 18)
IN = (-W[0], -W[1]); BO = (-W[1], W[0])


def na_zidu(u, h):
    return o.P(P0[0] + W[0] * 1.90 + BO[0] * u, P0[1] + W[1] * 1.90 + BO[1] * u, H0 + h)


LJILJAN = ([(0, 2.30), (0.17, 1.98), (0.09, 1.55), (-0.09, 1.55), (-0.17, 1.98)],
           [(0.08, 1.50), (0.30, 1.86), (0.52, 1.84), (0.56, 1.62), (0.40, 1.68), (0.22, 1.46)],
           [(-0.08, 1.50), (-0.30, 1.86), (-0.52, 1.84), (-0.56, 1.62), (-0.40, 1.68), (-0.22, 1.46)],
           [(-0.30, 1.50), (0.30, 1.50), (0.30, 1.36), (-0.30, 1.36)],
           [(0.07, 1.36), (0.26, 1.02), (0.0, 1.16), (-0.26, 1.02), (-0.07, 1.36)])
for lik in LJILJAN: dvostrano([na_zidu(u - 0.45, h) for u, h in lik], (0.86, 0.86, 0.83))
dvostrano([na_zidu(u, h) for u, h in ((0.35, 1.25), (1.30, 1.25), (1.30, 2.05), (0.35, 2.05))], (0.02, 0.02, 0.022))

# dva kamena stuba nasuprot zida
for strana in (-1, 1):
    c = od(P0, 2.05, KW + math.pi + strana * math.radians(34))
    for red in range(int(VIS / RED)):
        for i in range(7):
            k0 = math.tau * (i + 0.5 * (red % 2)) / 7
            luk_zid(c, 0.20, 0.20, H0 + red * RED, H0 + (red + 1) * RED - 0.025, k0, k0 + math.tau / 7 - 0.05, R.choice(KAMEN), 2)

# prsten, kupola od srebrnih polja i alem
disk(P0, 2.45, H0 + VIS, (0.75, 0.74, 0.70))
luk_zid(P0, 2.52, 0.14, H0 + VIS, H0 + VIS + 0.48, 0.0, math.tau, (0.40, 0.44, 0.47), 48)
disk(P0, 2.56, H0 + VIS + 0.50, (0.68, 0.70, 0.72))
N, SL = 24, 6
prsteni = [[o.P(*od(P0, 1.95 * math.cos(math.pi / 2 * s / SL), math.tau * i / N), H0 + VIS + 0.5 + 1.75 * math.sin(math.pi / 2 * s / SL)) for i in range(N)] for s in range(SL)]
vrh = o.P(P0[0], P0[1], H0 + VIS + 2.25)
for i in range(N):
    n_ = (i + 1) % N
    for s, (a, b) in enumerate(zip(prsteni[:-1], prsteni[1:])): m.poly([a[i], a[n_], b[n_], b[i]], SREBRO if (i + s) % 2 else SREBRO2)
    m.poly([prsteni[-1][i], prsteni[-1][n_], vrh], SREBRO)
kvad(*P0, H0 + VIS + 2.2, 0.07, 0.07, 0.55, 0.0, SIVA)
kvad(*P0, H0 + VIS + 2.45, 0.2, 0.2, 0.14, 0.0, SREBRO)
polu = [(math.cos(a) * 0.24, math.sin(a) * 0.24) for a in np.linspace(math.radians(110), math.radians(400), 14)]
unut = [(0.07 + math.cos(a) * 0.19, 0.03 + math.sin(a) * 0.19) for a in np.linspace(math.radians(400), math.radians(110), 14)]
dvostrano([o.P(P0[0] + BO[0] * u, P0[1] + BO[1] * u, H0 + VIS + 2.98 + h) for u, h in polu + unut], SREBRO)

# siva ograda s tamnim ljiljanima; ulaz je prema proširenju uz cestu (zapad-sjeverozapad)
ULAZ = KW + math.pi
n_ = 22
for i in range(n_):
    a = math.tau * i / n_; b = math.tau * (i + 1) / n_
    if abs(math.remainder((a + b) / 2 - ULAZ, math.tau)) < 0.45: continue
    if abs(math.remainder((a + b) / 2 - KJ, math.tau)) < 0.2: continue
    luk_zid(P0, 4.1, 0.05, H0 + 0.18, H0 + 1.0, a + 0.012, b - 0.012, SIVA, 2)
    for k in (a, b): kvad(*od(P0, 4.1, k), H0, 0.08, 0.08, 1.12, k, (0.55, 0.56, 0.58))
    luk_zid(P0, 4.1, 0.09, H0 + 1.02, H0 + 1.09, a, b, (0.55, 0.56, 0.58), 2)
    for dk, h, v in ((0.35, 0.58, 0.18), (0.5, 0.5, 0.34), (0.65, 0.58, 0.18)):
        k = a + (b - a) * dk
        for rr in (4.14, 4.06):
            c = od(P0, rr, k); t_ = (-math.sin(k), math.cos(k))
            dvostrano([o.P(c[0] + t_[0] * u, c[1] + t_[1] * u, H0 + h + w) for u, w in ((0, v / 2), (0.06, 0), (0, -v / 2), (-0.06, 0))], (0.03, 0.035, 0.04))

# kamene stepenice do ozidanog otvora, potporni zid uz njih
NJ = (-J[1], J[0])
n_st = 12
for i in range(n_st):
    d_ = 4.5 + i * 0.36
    h = H0 - (i + 1) * (H0 - (TLO - 2.6)) / n_st
    x, z = P0[0] + J[0] * d_, P0[1] + J[1] * d_
    kvad(x, z, TLO - 3.4, 0.42, 1.6, h - (TLO - 3.4), math.atan2(-J[1], J[0]), mijesaj(BETON, KAMEN[1], R.random()))
    for strana in (-1.15, 1.15):
        for red in range(int((h + 0.55 - (TLO - 3.0)) / RED)):
            kvad(x + NJ[0] * strana, z + NJ[1] * strana, TLO - 3.0 + red * RED, 0.34, 0.4, RED - 0.02, math.atan2(-J[1], J[0]), R.choice(KAMEN))
for k in np.linspace(KJ - 1.9, KJ + 1.9, 34):                # polukružni potporni zid ispod platoa
    for red in range(int((H0 - (TLO - 2.4)) / RED)):
        if abs(math.remainder(k - KJ, math.tau)) < 0.24: continue
        kvad(*od(P0, 4.55, k + 0.06 * (red % 2)), TLO - 2.4 + red * RED, 0.42, 0.52, RED - 0.02, -k, R.choice(KAMEN))
disk(OTVOR, 1.9, TLO - 2.62, BETON, 24)
for red in range(4):
    for i in range(16):
        k = math.tau * (i + 0.5 * (red % 2)) / 16
        luk_zid(OTVOR, 1.05, 0.34, TLO - 2.62 + red * RED, TLO - 2.62 + (red + 1) * RED - 0.02, k, k + math.tau / 16 - 0.03, R.choice(KAMEN), 2)
disk(OTVOR, 0.9, TLO - 2.55, (0.008, 0.008, 0.008), 24)

# rubnjaci uz cestu jugoistočno od spomenika i hrpa bijelog kamena
gusta = zgusni(cesta, 1.0)
for x, z in gusta:
    x, z = x + 0.625 * 3.6, z - 0.78 * 3.6
    if -1.0 < (x - P0[0]) * T[0] + (z - P0[1]) * T[1] < 38 and o.u_okviru(x, z):
        kvad(x, z, o.h_at(x, z) + o.ZR - 0.1, 0.9, 0.28, 0.4, math.atan2(-T[1], T[0]), (0.55, 0.54, 0.50))
kamen_mat = kit.mat_boja('Zvečarka · kamen', (0.66, 0.65, 0.60), 0.95, 0, 0)
for _ in range(45):
    x = P0[0] + T[0] * 5.2 + R.gauss(0, 0.7); z = P0[1] + T[1] * 5.2 + R.gauss(0, 0.7)
    o.grudva(o.P(x, z, o.h_at(x, z) + o.ZR + R.uniform(0, 0.25)), R.uniform(0.15, 0.4), kamen_mat, 0.6, 0.4)
m.objekat(o.kolekcija('Spomen'), kit.mat_atribut('Zvečarka · spomen', 0.7))

# --- cesta R405 s izblijedjelom srednjom linijom, ostali putevi, raslinje ------------------------------
c_ = kit.Mreza('Cesta')
g = [(x, z) for x, z in cesta if o.u_okviru(x, z, 0)]
kit.traka(c_, [(x, -z, o.h_at(x, z)) for x, z in g], 6.2, 0.22, (0.22, 0.22, 0.22), pratiteren=True)
for n_ in range(0, len(g) - 1):
    kit.traka(c_, [(x, -z, o.h_at(x, z)) for x, z in g[n_:n_ + 2]], 0.14, 0.28, (0.55, 0.55, 0.52), pratiteren=True)
c_.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Zvečarka · asfalt', 0.85))
o.putevi(preskoci=('secondary',))
o.zauzmi(cesta, 5.0)
o.zauzeto |= prosirenje | (d_pl < 11) | (d_ot < 4.5)


def uslov(x, z, i, j):
    d = math.hypot(x - P0[0], z - P0[1])
    p = (x - P0[0]) * 0.625 + (z - P0[1]) * -0.78
    if d < 18 and p < 3: return 0                           # otvoreno prema cesti
    return 0.45 if d < 22 else (0.7 if d < 40 else 0.85)


o.suma(4.2, uslov, cetinari=0.04)
for _ in range(2600):                                        # niska šikara i grmlje oko spomenika
    x = P0[0] + R.uniform(-90, 90); z = P0[1] + R.uniform(-90, 90)
    i, j = o.indeks(x, z)
    if not o.zauzeto[i, j] and math.hypot(x - P0[0], z - P0[1]) > 12 and noise.noise(Vector((x * 0.05, z * 0.05, 8.0))) > -0.05:
        o.sadi('grm', x, z, R.uniform(0.5, 1.4))
o.zavrsi()
