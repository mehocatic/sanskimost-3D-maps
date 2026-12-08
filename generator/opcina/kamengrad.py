"""Detaljno ostrvo: Kamengrad — musalla sultana Mehmeda II Fatiha, mezarje, džamija, škola,
spomenik osmanskim šehidima, ostaci Starog grada i kamenolom.

blender -b --python-exit-code 1 --python generator/opcina/kamengrad.py
Musalla, mihrab, kameni zid i džamija prema Google Street View i fotografijama; položaji sa satelita; ceste i voda
iz OSM-a; kuće iz Microsoftovih tlocrta.
Stari grad: prema snimcima iz zraka i sa zemlje (YouTube 2017. i 2021., fotografija „Grad na devet rijeka“) i opisu na
Wikipediji: Gornji grad oko 100 x 25 m na stijeni, polukružna kula na zapadnom kraju, poligonalna kula s malim lučnim
otvorom na jugoistoku, ispod stijene Donji grad (Palanka) s tri veće i nekoliko manjih prostorija. Položaj stijene sa
satelita i OSM-a. Procjene: tlocrt zidova, visine, oblik stijene i cijeli raspored Palanke (nema snimaka).
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni, citaj, OVDJE
import pecina as pe

o = Ostrvo('kamengrad', 23)
R = o.R; X, Z = o.X, o.Z

MUS = (-7512.0, -2104.5)
Q = (0.695, 0.719)                                        # smjer kible (JI)
QN = (-Q[1], Q[0])                                        # okomito (JZ)
MEZARJE = [(-7577, -2096), (-7545, -2164), (-7489, -2158), (-7446, -2138), (-7432, -2125), (-7446, -2104),
           (-7472, -2100), (-7502, -2096), (-7536, -2092)]
DZAMIJA = (-7292.0, -2175.0)
DVORISTE = [(-7318, -2196), (-7270, -2200), (-7262, -2160), (-7310, -2152)]
SKOLSKO = [(-7294, -2244), (-7241, -2239), (-7246, -2211), (-7299, -2218)]
SPOMENIK = (-7709.0, -1833.0)
F = (0.73, 0.68)                                          # od obeliska prema ulazu
FN = (-0.68, 0.73)                                        # jugozapadno: tribine
PRILAZ = [(-7694, -1819), (-7680, -1822), (-7652, -1816), (-7628, -1802)]
TC = (-8213.0, -1397.0)                                    # sredina Gornjeg grada
TU = (0.78, -0.62)                                         # uz hrbat, prema sjeveroistoku
TV = (0.62, 0.78)                                          # niz liticu, prema jugoistoku


def tv(a, b):
    """a uz hrbat (SI), b prema litici (JI)"""
    return TC[0] + TU[0] * a + TV[0] * b, TC[1] + TU[1] * a + TV[1] * b
KAMENOLOM = [(-7937, -2308), (-7869, -2316), (-7808, -2278), (-7800, -2210), (-7846, -2149), (-7891, -2119), (-7952, -2134), (-7972, -2202)]


def ugao(dx, dz):
    return math.atan2(-dz, dx)


def maska(poli):
    m = np.zeros((o.ny, o.nx), bool)
    xs, zs = zip(*poli)
    for i, j in zip(*np.nonzero((X >= min(xs)) & (X <= max(xs)) & (Z >= min(zs)) & (Z <= max(zs)))):
        m[i, j] = u_poligonu(X[i, j], Z[i, j], poli)
    return m


def zaravni(cx, cz, r, rub):
    i, j = o.indeks(cx, cz); h = float(o.H[i, j])
    f = glatko((r + rub - np.hypot(X - cx, Z - cz)) / rub)
    o.H = o.H * (1 - f) + h * f
    return h


# --- reljef ---------------------------------------------------------------------------------------
TLO_M = zaravni(MUS[0], MUS[1], 11.0, 14.0)
TLO_D = zaravni(DZAMIJA[0], DZAMIJA[1], 22.0, 14.0)
TLO_S = zaravni(SPOMENIK[0] + F[0] * 9, SPOMENIK[1] + F[1] * 9, 16.0, 10.0)
kamenolom = maska(KAMENOLOM)
terase = np.round(o.H / 7.0) * 7.0
o.H = np.where(kamenolom, o.H * 0.25 + terase * 0.75, o.H)

vode = [[tuple(p) for p in v['t'] if o.u_okviru(p[0], p[1], 0)] for v in o.pod['vode']]
vode = [zgusni(v, 3.0) for v in vode if len(v) > 1]
d_voda = np.full(X.shape, 1e9)
for v in vode: d_voda = np.minimum(d_voda, udaljenost(X, Z, v[::1]))
o.H = o.H - 1.3 * glatko((6.0 - d_voda) / 3.5)

# --- stijena Starog grada: zaravan na hrptu, odsjek prema jugoistoku i terasa Donjeg grada ------------
def h0(a, b):
    return float(o.H0[o.indeks(*tv(a, b))])


A_ = np.arange(-70.0, 71.0, 5.0)
PLAT = np.convolve(np.pad([h0(a, -4) + 2.0 for a in A_], 3, mode='edge'), np.ones(7) / 7, mode='valid')
TERASA = np.convolve(np.pad([h0(a, 32) for a in A_], 3, mode='edge'), np.ones(7) / 7, mode='valid')
ta = (X - TC[0]) * TU[0] + (Z - TC[1]) * TU[1]
tb = (X - TC[0]) * TV[0] + (Z - TC[1]) * TV[1]
kraj = glatko((64.0 - np.abs(ta)) / 14.0)
plat, terasa = np.interp(ta, A_, PLAT), np.interp(ta, A_, TERASA)
f = kraj * glatko((tb + 24.0) / 10.0) * (tb < 10.5)
o.H = o.H * (1 - f) + plat * f
pad = np.interp(tb, [10.5, 14.0, 24.0], [0.0, 0.7, 1.0])
ispod = (plat - 20.0) * (1 - pad) + terasa * pad
f = kraj * (tb >= 10.5) * glatko((52.0 - tb) / 12.0)
o.H = o.H * (1 - f) + ispod * f

# --- boje terena: njive u trakama, mezarje, stijene -------------------------------------------------
col = o.osnovne_boje()
traka_ = np.floor((X * 0.90 + Z * 0.44) / 19.0 + np.floor((X * -0.44 + Z * 0.90) / 130.0) * 7).astype(int)
paleta = np.array([(0.36, 0.50, 0.17), (0.42, 0.54, 0.20), (0.50, 0.47, 0.20), (0.30, 0.46, 0.15), (0.46, 0.36, 0.19), (0.38, 0.56, 0.22)])
njive = (o.C == 30) | (o.C == 40)
col[njive, :3] = paleta[np.abs(traka_ * 2654435761 % 97) % len(paleta)][njive]
col[maska(MEZARJE), :3] = (0.33, 0.47, 0.17)
siva = o.sum_polje(kamenolom, 0.07)
col[kamenolom, :3] = (np.array((0.52, 0.45, 0.32)) + siva[..., None] * 0.30)[kamenolom]
zarasli = kamenolom & (o.sum_polje(kamenolom, 0.028, 5.0) > 0.18)
col[zarasli, :3] = (0.28, 0.40, 0.14)
padina = (np.abs(ta) < 90) & (tb > -40) & (tb < 90) & (o.C != 50)
col[padina, :3] = (np.array((0.22, 0.38, 0.13)) + o.sum_polje(padina, 0.06, 7.0)[..., None] * 0.08)[padina]
zaravan = (np.abs(ta) < 52) & (tb > -17) & (tb < 11)
col[zaravan, :3] = (np.array((0.32, 0.42, 0.16)) + o.sum_polje(zaravan, 0.13)[..., None] * 0.16)[zaravan]
sipar = (np.abs(ta + 8) < 46) & (tb >= 11) & (tb < 24)
kam_ = o.sum_polje(sipar, 0.09, 2.0)
col[sipar & (kam_ > 0.02), :3] = (np.array((0.42, 0.40, 0.31)) + kam_[..., None] * 0.2)[sipar & (kam_ > 0.02)]
col[d_voda < 4.0, :3] = (0.20, 0.22, 0.12)
o.teren(col)

m = kit.Mreza('Kamengrad')
BIJELI, KAMEN, TAMNI = (0.80, 0.78, 0.70), (0.42, 0.39, 0.32), (0.17, 0.16, 0.14)
LIM, LIM2, DRVO, ZELJEZO = (0.20, 0.22, 0.23), (0.27, 0.29, 0.30), (0.06, 0.04, 0.025), (0.025, 0.025, 0.028)


def kvad(x, z, h0, sx, sy, visina, ang, boja):
    m.kutija(x, -z, h0 - o.ZR, sx, sy, visina, ang, boja)


def krug(c, r, h, n=24, faza=0.0):
    return [o.P(c[0] + r * math.cos(math.tau * i / n + faza), c[1] + r * math.sin(math.tau * i / n + faza), h) for i in range(n)]


def valjak(c, r0, r1, h0, h1, boja, n=16, poklopac=True):
    a, b = krug(c, r0, h0, n), krug(c, r1, h1, n)
    for i in range(n): m.poly([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], boja)
    if poklopac: m.poly(b[::-1], boja)


def kupola(c, r, h0, visina, boje, n=16, slojeva=6):
    prsteni = [krug(c, r * math.cos(math.pi / 2 * i / slojeva), h0 + visina * math.sin(math.pi / 2 * i / slojeva), n) for i in range(slojeva)]
    vrh = o.P(c[0], c[1], h0 + visina)
    for k_ in range(n):
        j = (k_ + 1) % n
        for a, b in zip(prsteni[:-1], prsteni[1:]): m.poly([a[k_], a[j], b[j], b[k_]], boje[k_ % len(boje)])
        m.poly([prsteni[-1][k_], prsteni[-1][j], vrh], boje[k_ % len(boje)])


# --- musalla ----------------------------------------------------------------------------------------
def ml(a, b):
    """a prema kibli, b okomito"""
    return MUS[0] + Q[0] * a + QN[0] * b, MUS[1] + Q[1] * a + QN[1] * b


glavni, m = m, kit.Mreza('Musalla')
T0 = TLO_M + 0.2
valjak(MUS, 5.6, 5.6, T0 - 0.6, T0 + 0.25, (0.66, 0.62, 0.52), 28)
T0 += 0.25
ANG_Q = ugao(*Q)
# mihrab: bijeli kamen sa šiljatim vrhom, niša prema SZ, natpisi na poleđini
x, z = ml(0.6, 0.0); kvad(x, z, T0, 0.9, 1.9, 2.9, ANG_Q, BIJELI)
vrh = [o.P(*ml(0.15, -0.95), T0 + 2.9), o.P(*ml(0.15, 0.95), T0 + 2.9), o.P(*ml(0.15, 0.0), T0 + 3.75)]
iza = [o.P(*ml(1.05, -0.95), T0 + 2.9), o.P(*ml(1.05, 0.95), T0 + 2.9), o.P(*ml(1.05, 0.0), T0 + 3.75)]
m.poly(vrh, BIJELI); m.poly(iza[::-1], BIJELI)
m.poly([vrh[0], vrh[2], iza[2], iza[0]], BIJELI); m.poly([vrh[2], vrh[1], iza[1], iza[2]], BIJELI)
x, z = ml(0.12, 0.0); kvad(x, z, T0 + 0.2, 0.12, 0.95, 2.0, ANG_Q, (0.45, 0.43, 0.37))
x, z = ml(1.09, 0.0); kvad(x, z, T0 + 1.7, 0.1, 1.1, 0.8, ANG_Q, (0.28, 0.27, 0.23))
# dva polukružna kamena postolja (mimberi) sa stepenicama
for s_ in (-1, 1):
    c = ml(0.7, s_ * 1.75)
    valjak(c, 0.95, 0.95, T0, T0 + 1.35, (0.62, 0.58, 0.48), 14)
    for i in range(5):
        x, z = ml(0.1 - 0.05 * i, s_ * (2.55 + 0.34 * i)); kvad(x, z, T0, 1.1, 0.36, 1.2 - 0.23 * i, ANG_Q, (0.55, 0.51, 0.42))
# četiri hrastova stuba
for a, b in ((-2.5, -2.5), (-2.5, 2.5), (2.5, -2.5), (2.5, 2.5)):
    x, z = ml(a * 0.95, b * 0.95); kvad(x, z, T0, 0.5, 0.5, 0.5, ANG_Q, KAMEN); kvad(x, z, T0 + 0.5, 0.3, 0.3, 3.5, ANG_Q, DRVO)
# strehe, zastavice i rebrasta limena kupola s alemom
valjak(MUS, 4.2, 4.3, T0 + 4.0, T0 + 4.45, LIM, 16, False)
m.poly(krug(MUS, 4.2, T0 + 4.02, 16), DRVO)
m.poly(krug(MUS, 4.3, T0 + 4.45, 16)[::-1], TAMNI)
for i in range(30):
    u = math.tau * i / 30
    boja = (0.62, 0.02, 0.02) if i % 2 else (0.03, 0.04, 0.30)
    p = [o.P(MUS[0] + 3.95 * math.cos(u + d), MUS[1] + 3.95 * math.sin(u + d), h) for d, h in ((-0.08, T0 + 4.0), (0.08, T0 + 4.0), (0.0, T0 + 3.2))]
    m.poly(p, boja); m.poly(p[::-1], boja)
kupola(MUS, 3.5, T0 + 4.45, 2.5, (LIM, LIM2), 16)
kvad(MUS[0], MUS[1], T0 + 6.9, 0.14, 0.14, 1.5, 0.0, (0.12, 0.13, 0.13))
valjak(MUS, 0.28, 0.28, T0 + 7.4, T0 + 7.75, (0.12, 0.13, 0.13), 8)

UVECANJE = 1.35                                            # musalla malo uvećana da se vidi na karti
obj = m.objekat(o.kolekcija('Kamengrad'), kit.mat_atribut('Kamengrad · musalla', 0.8))
obj = obj or o.kolekcija('Kamengrad').objects['Musalla']
obj.scale = (UVECANJE,) * 3
obj.location = tuple(c * (1 - UVECANJE) for c in (MUS[0], -MUS[1], TLO_M + 0.2 - o.ZR))
m = glavni

# --- kameni zid sa stubovima i željeznom ogradom uz cestu --------------------------------------------------
ZID = [(-7577, -2094), (-7556, -2088), (-7536, -2093.5), (-7518, -2095.5), (-7506, -2096.0), (-7488, -2098.5), (-7472, -2101), (-7446, -2105)]


def ograda(linija, razmak=3.2):
    g = zgusni(linija, razmak)
    for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
        L = math.hypot(bx - ax, bz - az); a = ugao(bx - ax, bz - az); h = o.h_at((ax + bx) / 2, (az + bz) / 2) + o.ZR
        kvad((ax + bx) / 2, (az + bz) / 2, h - 0.3, L, 0.5, 0.9, a, KAMEN)
        kvad(ax, az, o.h_at(ax, az) + o.ZR - 0.3, 0.75, 0.75, 1.85, a, (0.50, 0.46, 0.38))
        for k_ in range(1, int(L / 0.45)):
            f = k_ * 0.45 / L; kvad(ax + (bx - ax) * f, az + (bz - az) * f, h + 0.6, 0.09, 0.09, 0.85, a, ZELJEZO)
        kvad((ax + bx) / 2, (az + bz) / 2, h + 1.25, L, 0.08, 0.1, a, ZELJEZO)


ograda(ZID)

# --- mezarje: bijeli nišani, stara stabla i klupe ----------------------------------------------------------
STABLA = [(-7544, -2126), (-7502, -2120), (-7502, -2109), (-7562, -2121), (-7558, -2092)]
for zz in np.arange(-2162, -2094, 3.6):
    for xx in np.arange(-7576, -7434, 2.9):
        x = xx + R.uniform(-0.9, 0.9); z = zz + R.uniform(-0.9, 0.9)
        if R.random() < 0.55 or not u_poligonu(x, z, MEZARJE) or math.hypot(x - MUS[0], z - MUS[1]) < 10: continue
        if any(math.hypot(x - a, z - b) < 4.5 for a, b in STABLA) or udaljenost(np.array(x), np.array(z), ZID) < 2.0: continue
        h = o.h_at(x, z) + o.ZR; v = R.uniform(0.9, 1.7)
        boja = BIJELI if R.random() < 0.75 else (0.30, 0.30, 0.27)
        kvad(x, z, h - 0.1, 0.34, 0.26, v, ANG_Q + R.uniform(-0.1, 0.1), boja)
        kvad(x, z, h + v - 0.1, 0.45, 0.4, 0.28, ANG_Q + 0.8, boja)
for dz_ in (-3.0, 0.5):
    kvad(-7498.0, -2104.0 + dz_, TLO_M + 0.3, 3.0, 0.6, 0.5, 0.1, (0.33, 0.05, 0.03))

# --- džamija sultana Mehmeda Fatiha ------------------------------------------------------------------
CREM, KROVT = (0.82, 0.78, 0.66), (0.07, 0.08, 0.10)
H0 = TLO_D + 0.1
x, z = DZAMIJA
kvad(x, z, H0 - 0.5, 15.0, 15.0, 8.2, ANG_Q, CREM)
kvad(x, z, H0 + 7.7, 15.6, 15.6, 0.35, ANG_Q, (0.55, 0.51, 0.40))
valjak(DZAMIJA, 5.6, 5.6, H0 + 8.0, H0 + 10.4, CREM, 12)
kupola(DZAMIJA, 5.4, H0 + 10.4, 4.0, (KROVT, (0.09, 0.10, 0.12)), 20)
kvad(x, z, H0 + 14.3, 0.2, 0.2, 1.6, 0.0, (0.45, 0.33, 0.05))
for k_ in (-4.6, -1.55, 1.55, 4.6):                          # prozori na sve četiri strane
    for du, dv, a in ((7.5, k_, ANG_Q), (-7.5, k_, ANG_Q), (k_, 7.5, ANG_Q + math.pi / 2), (k_, -7.5, ANG_Q + math.pi / 2)):
        px, pz = x + Q[0] * du + QN[0] * dv, z + Q[1] * du + QN[1] * dv
        for visina_, vh in ((1.0, 2.0), (4.4, 1.8)):
            kvad(px, pz, H0 + visina_, 0.24, 1.0, vh, ANG_Q if abs(du) == 7.5 else ANG_Q + math.pi / 2, (0.05, 0.09, 0.12))
ulaz_ = (x - Q[0] * 10.2, z - Q[1] * 10.2)                   # ulazni trijem sa SZ i male kupole
kvad(*ulaz_, H0 - 0.3, 5.4, 15.0, 5.0, ANG_Q, CREM)
for s_ in (-4.6, 0.0, 4.6):
    c = (ulaz_[0] + QN[0] * s_, ulaz_[1] + QN[1] * s_)
    kupola(c, 2.0, H0 + 4.7, 1.5, (KROVT,), 12, 4)
mun = (x - Q[0] * 6.4 + QN[0] * 9.2, z - Q[1] * 6.4 + QN[1] * 9.2)
valjak(mun, 1.35, 1.25, H0 - 0.3, H0 + 7.0, CREM, 12)
valjak(mun, 1.0, 0.82, H0 + 7.0, H0 + 30.0, (0.86, 0.84, 0.76), 12)
for hh in (20.0, 26.0):
    valjak(mun, 0.9, 1.75, H0 + hh - 1.0, H0 + hh, CREM, 14, False)
    valjak(mun, 1.75, 1.75, H0 + hh, H0 + hh + 0.9, (0.70, 0.66, 0.55), 14)
valjak(mun, 0.82, 0.8, H0 + 30.0, H0 + 33.0, (0.86, 0.84, 0.76), 12)
valjak(mun, 1.0, 0.04, H0 + 33.0, H0 + 39.0, KROVT, 12, False)
o.ploha(m, DVORISTE, (0.47, 0.45, 0.39), 0.12, 0.6)
ograda([DVORISTE[3], DVORISTE[2]])
o.ploha(m, SKOLSKO, (0.30, 0.30, 0.29), 0.15, 0.6)

# --- spomenik osmanskim šehidima: obelisk, plato, tribine i jarboli ----------------------------------------
def sl(a, b):
    """a od obeliska prema ulazu, b prema tribinama"""
    return SPOMENIK[0] + F[0] * a + FN[0] * b, SPOMENIK[1] + F[1] * a + FN[1] * b


SB, ANG_F = (0.70, 0.69, 0.64), ugao(*F)
S0 = TLO_S + 0.15
o.ploha(m, [sl(-4, -8), sl(24, -8), sl(24, 10), sl(-4, 10)], (0.55, 0.52, 0.44), 0.15, 0.8)
for i, (d_, v_) in enumerate(((8.4, 0.35), (7.4, 0.7), (6.4, 1.05))):
    x, z = sl(0.0, 0.0); kvad(x, z, S0 - 0.2, d_, d_, v_ + 0.2, ANG_F, mijesaj(SB, KAMEN, 0.4 - 0.15 * i))


def frustum(c, a0, a1, h0, h1, boja):
    def kv(a, h): return [o.P(c[0] + F[0] * u + FN[0] * v, c[1] + F[1] * u + FN[1] * v, h) for u, v in ((-a, -a), (a, -a), (a, a), (-a, a))]
    d_, g_ = kv(a0, h0), kv(a1, h1)
    for i in range(4):
        p = [d_[i], d_[(i + 1) % 4], g_[(i + 1) % 4], g_[i]]
        m.poly(p, boja); m.poly(p[::-1], boja)
    m.poly(g_, boja)


frustum(SPOMENIK, 2.4, 1.6, S0 + 1.0, S0 + 4.4, SB)
frustum(SPOMENIK, 1.25, 0.75, S0 + 4.4, S0 + 13.5, (0.78, 0.77, 0.72))
frustum(SPOMENIK, 0.75, 0.04, S0 + 13.5, S0 + 14.9, SB)
x, z = sl(0.9, 0.0); kvad(x, z, S0 + 12.2, 0.15, 0.7, 0.7, ANG_F, (0.45, 0.05, 0.04))
for i in range(4):                                           # tribine s jugozapadne strane
    x, z = sl(11.0, 6.0 + i * 1.1); kvad(x, z, S0 - 0.3, 17.0, 1.15, 0.8 + 0.55 * i, ANG_F, mijesaj(SB, KAMEN, 0.55 - 0.1 * i))
x, z = sl(11.0, 10.4); kvad(x, z, S0 - 0.3, 17.4, 0.5, 4.0, ANG_F, SB)
for (a, b), boja in zip(((0.0, -6.0), (4.0, -6.8), (-3.2, 3.0), (-3.2, -2.5)), ((0.62, 0.02, 0.02), (0.02, 0.05, 0.35), (0.02, 0.22, 0.05), (0.80, 0.80, 0.76))):
    x, z = sl(a, b); kvad(x, z, S0, 0.16, 0.16, 11.0, 0.0, (0.55, 0.55, 0.52)); xx, zz = sl(a + 1.0, b); kvad(xx, zz, S0 + 9.3, 1.9, 0.12, 1.4, ANG_F, boja)
prilaz = zgusni(PRILAZ, 2.0)
kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in prilaz], 4.0, 0.25, (0.38, 0.37, 0.33), pratiteren=True)
o.zauzmi(prilaz, 4.0)
o.zauzmi([sl(a, b) for a in range(-6, 27, 2) for b in range(-10, 13, 2)], 3.0)
o.zauzmi([sl(9 + r_ * math.cos(u_ / 10), r_ * math.sin(u_ / 10)) for r_ in range(0, 31, 3) for u_ in range(0, 63, 3)], 3.0)
for s_ in (-2.6, 2.6):
    kvad(PRILAZ[-1][0], PRILAZ[-1][1] + s_, o.h_at(PRILAZ[-1][0], PRILAZ[-1][1] + s_) + o.ZR - 0.2, 0.9, 0.9, 3.0, 0.4, SB)

# --- Stari grad Kamengrad: ostaci na stijeni -----------------------------------------------------------
ZIDINE = [(0.46, 0.44, 0.37), (0.55, 0.52, 0.43), (0.36, 0.35, 0.31), (0.50, 0.43, 0.30), (0.60, 0.58, 0.50)]
glavni, m = m, kit.Mreza('Stari grad')
RED = 0.55
tragovi = []


def zid(tacke, visina, deb=1.7, rupe=-1.0, sjeme=0.0):
    """zid po tačkama (a, b): redovi kamena do nepravilnog, urušenog vrha; rupe = prag ispod kojeg zida nema"""
    g = zgusni([tv(a, b) for a, b in tacke], 1.1)
    tragovi.extend(g)
    for n_, ((px, pz), (qx, qz)) in enumerate(zip(g[:-1], g[1:])):
        sm = noise.noise(Vector((n_ * 0.11, sjeme, 0.5)))
        if sm < rupe: continue
        v = visina * (1.0 + 0.7 * sm) + 1.1 * noise.noise(Vector((n_ * 0.5, sjeme, 4.0)))
        cx, cz = (px + qx) / 2, (pz + qz) / 2
        dno = o.h_at(cx, cz) + o.ZR - 1.2
        L = math.hypot(qx - px, qz - pz) + 0.12
        for r_ in range(int((max(v, 0.5) + 1.2) / RED)):
            kvad(cx, cz, dno + r_ * RED, L, deb + R.uniform(-0.25, 0.15), RED - 0.04, ugao(qx - px, qz - pz), R.choice(ZIDINE))
        if v > 2.5 and R.random() < 0.16: o.sadi('grm', cx, cz, R.uniform(0.35, 0.7), h=dno + int((v + 1.2) / RED) * RED)


def kula(a, b, r, k0, k1, visina, n=0, sjeme=0.0):
    """kula: luk od k0 do k1 (stepeni; 0 = prema SI, 90 = prema JI); n > 0 daje ravne stranice (poligon)"""
    kk = np.linspace(math.radians(k0), math.radians(k1), (n or 14) + 1)
    zid([(a + r * math.cos(k), b + r * math.sin(k)) for k in kk], visina, 1.5, sjeme=sjeme)


# dug zakrivljen zid uz rub litice
zid([(-34, 5.5), (-24, 8.0), (-14, 8.8), (-4, 8.6), (6, 7.6), (14, 5.5)], 4.6, 1.8, sjeme=1.0)
# polukružna kula na zapadnom kraju
kula(-43, -2, 6.5, 80, 280, 6.0, sjeme=2.0)
# poligonalna kula na jugoistoku s malim lučnim otvorom (50 x 80 cm)
kula(24, 4, 5.8, -30, 215, 8.5, n=6, sjeme=3.0)
okno = math.radians(92)
ox_, oz_ = tv(24 + 6.15 * math.cos(okno), 4 + 5.3 * math.sin(okno))
kvad(ox_, oz_, o.h_at(ox_, oz_) + o.ZR + 3.2, 0.6, 0.35, 0.8, ugao(*TU), (0.015, 0.012, 0.01))
kvad(ox_, oz_, o.h_at(ox_, oz_) + o.ZR + 4.0, 0.34, 0.35, 0.22, ugao(*TU), (0.015, 0.012, 0.01))
# visok uzak ostatak kule (vidi se i na satelitu kao dugačka sjenka)
sx_, sz_ = tv(-10, 3.5)
tragovi.append((sx_, sz_))
dno = o.h_at(sx_, sz_) + o.ZR - 1.0
for r_ in range(int(13.0 / RED)):
    t_ = r_ * RED / 13.0
    sir = 4.4 * (1 - t_) ** 0.55 + 0.7
    pom = 1.3 * t_ + 0.4 * noise.noise(Vector((r_ * 0.31, 7.0, 0.0)))
    for k_ in range(int(sir / 0.7) + 1):
        a_ = -10 - sir / 2 + k_ * 0.7 + pom
        x_, z_ = tv(a_, 3.5 + 0.25 * noise.noise(Vector((k_ * 0.9, r_ * 0.4, 1.0))))
        kvad(x_, z_, dno + r_ * RED, 0.72, 1.9 - 0.7 * t_, RED - 0.03, ugao(*TU), R.choice(ZIDINE))
# sjeverozapadni zid, urušen na više mjesta, poprečni i krajnji zid
zid([(-42, -8.5), (-22, -11.5), (2, -12.5), (24, -10.5), (40, -4.0)], 2.2, 1.5, rupe=-0.12, sjeme=4.0)
zid([(3, -12.0), (4.5, 7.0)], 1.7, 1.2, rupe=-0.2, sjeme=5.0)
zid([(40, -4.0), (37, 1.0), (30, 6.0)], 3.2, 1.6, rupe=-0.3, sjeme=6.0)
# Donji grad (Palanka): niski bedemi s tri veće i nekoliko manjih prostorija
zid([(-24, 27), (-22, 42), (28, 42), (31, 27)], 1.8, 1.3, rupe=-0.25, sjeme=7.0)
zid([(-24, 27), (31, 27)], 1.2, 1.1, rupe=-0.15, sjeme=8.0)
for n_, a_ in enumerate((-6, 12)): zid([(a_, 27), (a_, 42)], 1.2, 1.0, rupe=-0.2, sjeme=9.0 + n_)
for n_, a_ in enumerate((-15, 2, 21)): zid([(a_, 34), (a_, 42)], 0.8, 0.9, sjeme=12.0 + n_)
zid([(-24, 34), (-6, 34)], 0.8, 0.9, rupe=-0.2, sjeme=15.0)
m.objekat(o.kolekcija('Kamengrad'), kit.mat_atribut('Kamengrad · stari grad', 0.95))
m = glavni

# litica od bijelog krečnjaka prema dolini
okv = pe.Okvir(*tv(0, 14.0), *TV)
POD_L = float(np.interp(0.0, A_, PLAT)) - 24.0


def vrh_l(u):
    w = float(glatko((62.0 - abs(u)) / 20.0))
    p = float(np.interp(u, A_, PLAT))
    return POD_L + 4.0 + (p + 0.2 - POD_L - 4.0) * w + 1.1 * noise.noise(Vector((u * 0.13, 5.0, 0.0))) * w


def dubina_l(u, h):
    v = min(max((h - POD_L) / 24.0, 0.0), 1.0)
    return -3.0 + 5.4 * v + 2.6 * noise.noise(Vector((u * 0.055, h * 0.04, 3.0)))


def boja_l(p, v):
    return mijesaj(pe.boja_vapnenca(p, v), (0.62, 0.60, 0.53), 0.38 if noise.noise(Vector(p) * 0.11) > -0.15 else 0.1)


police = pe.litica(o, okv, POD_L, -60.0, 62.0, vrh_l, dubina_l, boja=boja_l, kapa=4.5, hrapavo=1.5, ime='Litica Starog grada')
for x_, z_, h_, v_ in police:
    if R.random() < 0.34: o.sadi('grm', x_, z_, R.uniform(0.35, 0.9), h=h_ - 0.3)
stijena_mat = kit.mat_boja('Kamengrad · krš', (0.56, 0.54, 0.46), 0.95, 0, 0)
for _ in range(230):                                         # odlomljene gromade pod liticom i po zaravni
    a_, b_ = R.uniform(-58, 60), R.uniform(13, 25) if R.random() < 0.8 else R.uniform(-15, 7)
    x_, z_ = tv(a_, b_)
    o.grudva(o.P(x_, z_, o.h_at(x_, z_) + o.ZR), R.uniform(0.4, 1.9 if b_ > 12 else 0.8), stijena_mat, 0.6, 0.45)
for _ in range(240):                                         # gromade u kamenolomu
    x = R.uniform(-7970, -7800); z = R.uniform(-2315, -2120)
    i, j = o.indeks(x, z)
    if kamenolom[i, j]: o.grudva(o.P(x, z, o.h_at(x, z) + o.ZR), R.uniform(0.6, 2.4), kit.mat_boja('Kamengrad · stijena', (0.55, 0.50, 0.40), 0.95, 0, 0), 0.6, 0.45)

# --- kuće: OSM (škola i ostale) i Microsoftovi tlocrti ----------------------------------------------------
ZIDOVI = [(0.82, 0.78, 0.68), (0.78, 0.62, 0.42), (0.85, 0.84, 0.80), (0.66, 0.30, 0.18), (0.74, 0.74, 0.62)]
KROVOVI = [(0.50, 0.11, 0.06), (0.36, 0.08, 0.05), (0.58, 0.18, 0.07), (0.20, 0.11, 0.08), (0.17, 0.17, 0.18)]
ms = citaj(os.path.join(OVDJE, '..', '..', 'data', 'opcina', 'ms-kamengrad.json'))
kuce = [(b['points'], b['height'], False) for b in ms]
kuce += [([tuple(p) for p in p_], 5.5, True) for p_ in o.pod['zgrade'] if all(o.u_okviru(x, z) for x, z in p_)]
for pts, vis, iz_osm in kuce:
    if pts[0] == pts[-1]: pts = pts[:-1]
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    if u_poligonu(cx, cz, DVORISTE) or u_poligonu(cx, cz, MEZARJE) or u_poligonu(cx, cz, SKOLSKO): continue
    ivice = sorted(((math.hypot(b[0] - a[0], b[1] - a[1]), b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1])), reverse=True)
    _, dx, dz = ivice[0]; L = math.hypot(dx, dz); u = (dx / L, dz / L); v = (-u[1], u[0])
    a_ = [(p[0] - cx) * u[0] + (p[1] - cz) * u[1] for p in pts]; b_ = [(p[0] - cx) * v[0] + (p[1] - cz) * v[1] for p in pts]
    sx, sy = max(a_) - min(a_), max(b_) - min(b_)
    if iz_osm and sx * sy > 350:                              # škola: tlocrt kakav je, ravan sivi krov
        dno = o.h_at(cx, cz) - 0.5
        niz = [(x, -z) for x, z in pts]
        for a, b in zip(niz, niz[1:] + niz[:1]):
            p = [(*a, dno), (*b, dno), (*b, dno + 7.5), (*a, dno + 7.5)]
            m.poly(p, (0.84, 0.82, 0.74)); m.poly(p[::-1], (0.84, 0.82, 0.74))
            Lz = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.atan2(b[1] - a[1], b[0] - a[0])
            for k_ in range(1, int(Lz // 3.0)):
                f = k_ * 3.0 / Lz
                for hh in (1.4, 4.6): m.kutija(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, dno + hh, 1.5, 0.2, 1.5, ang, (0.05, 0.09, 0.12))
        krov_ = [(*a, dno + 7.5) for a in niz]
        m.poly(krov_, (0.42, 0.43, 0.44)); m.poly(krov_[::-1], (0.42, 0.43, 0.44))
    else:
        o.kuca(m, cx, cz, max(sx, 4.0), max(sy, 3.5), ugao(*u), max(2.8, vis - 0.8), R.choice(ZIDOVI), R.choice(KROVOVI), min(2.8, max(1.1, sy * 0.28)))
    o.zauzmi([(cx + u[0] * a + v[0] * b, cz + u[1] * a + v[1] * b) for a in np.arange(-sx / 2, sx / 2 + 1, 3) for b in np.arange(-sy / 2, sy / 2 + 1, 3)], 3.0)
m.objekat(o.kolekcija('Kamengrad'), kit.mat_atribut('Kamengrad · zidovi', 0.9))

# --- voda, putevi i raslinje ------------------------------------------------------------------------------
w = kit.Mreza('Voda')
for v_ in vode:
    kit.traka(w, [(x, -z, o.h_at(x, z)) for x, z in v_], 4.2, 0.45, (0.05, 0.20, 0.22), pratiteren=True)
    o.zauzmi(v_, 4.0)
w.objekat(o.kolekcija('Voda'), kit.mat_atribut('Kamengrad · voda', 0.15))
o.putevi(preskoci=('secondary',))
glavna = kit.Mreza('Glavna cesta')                            # R405: širi asfalt sa srednjom linijom
for c in o.pod['ceste']:
    p = [(x, z) for x, z in c['t'] if o.u_okviru(x, z, 0)]
    if c['v'] != 'secondary' or len(p) < 2: continue
    g = zgusni(p, 2.0); o.zauzmi(g, 6.0)
    kit.traka(glavna, [(x, -z, o.h_at(x, z)) for x, z in g], 7.0, 0.3, (0.15, 0.15, 0.16), pratiteren=True)
    for n_ in range(0, len(g) - 2, 5):
        kit.traka(glavna, [(x, -z, o.h_at(x, z)) for x, z in g[n_:n_ + 3]], 0.25, 0.36, (0.75, 0.74, 0.68), pratiteren=True)
glavna.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Kamengrad · asfalt', 0.85))

mezarje = maska(MEZARJE)
o.zauzeto |= mezarje | kamenolom | maska(DVORISTE) | maska(SKOLSKO)
o.zauzeto |= (np.abs(ta) < 58) & (tb > 8) & (tb < 18)
o.zauzmi(tragovi, 1.9)
o.zauzmi([MUS], 12.0)


def uslov(x, z, i, j):
    a_, b_ = ta[i, j], tb[i, j]
    if abs(a_) < 52 and -15 < b_ < 8:                         # zaravan na stijeni: rijetko nisko drveće
        return 0.45 if R.random() < 0.25 else 0
    if abs(a_) < 34 and 22 < b_ < 48: return 0.55 if R.random() < 0.3 else 0      # Palanka zarasla, ali vidljiva
    if abs(a_) < 75 and -45 < b_ < 75: return 0.55
    if njive[i, j] and R.random() < 0.7: return 0             # otvorene njive u dolini
    if math.hypot(x - MUS[0], z - MUS[1]) < 55 and o.C[i, j] != 10: return 0
    return 1.0


o.suma(4.9, uslov, cetinari=0.1)
for _ in range(2100):                                         # šuma i šikara na strmini pod stijenom
    a_, b_ = R.uniform(-80, 80), R.uniform(18, 80)
    x_, z_ = tv(a_, b_)
    i_, j_ = o.indeks(x_, z_)
    if o.zauzeto[i_, j_]: continue
    palanka = -30 < a_ < 37 and 24 < b_ < 47
    if palanka or b_ < 24: o.sadi('grm', x_, z_, R.uniform(0.4, 1.1))
    else: o.sadi('listopadno', x_, z_, R.uniform(0.55, 0.95))
for a0_, a1_, n_ in ((34, 80, 340), (-80, -42, 200)):          # krajevi stijene urastaju u šumu
    for _ in range(n_):
        x_, z_ = tv(R.uniform(a0_, a1_), R.uniform(14, 30))
        o.sadi('listopadno' if R.random() < 0.55 else 'grm', x_, z_, R.uniform(0.55, 1.0))
for _ in range(380):                                          # grmlje po zaravni i oko zidina
    x_, z_ = tv(R.uniform(-56, 54), R.uniform(-24, 9))
    i_, j_ = o.indeks(x_, z_)
    if not o.zauzeto[i_, j_]: o.sadi('grm', x_, z_, R.uniform(0.35, 1.0))
for i, j in zip(*np.nonzero(zarasli)):
    if R.random() < 0.12: o.sadi('grm', float(X[i, j]), float(Z[i, j]), R.uniform(0.7, 1.8))
for x, z in STABLA: o.sadi('listopadno', x, z, 2.1)
for s_ in range(len(prilaz)):                                 # tuje uz prilaz spomeniku
    if s_ % 3: continue
    x, z = prilaz[s_]
    for dz_ in (-3.4, 3.4): o.sadi('cetinar', x, z + dz_, 0.55)
o.zavrsi()
