"""Detaljno ostrvo: Dabarska pećina i Dabarsko vrelo.

blender -b --python-exit-code 1 --python generator/opcina/dabarska.py
Prema fotografijama (sanskimost.pages.dev i Wikimedia Commons), opisima i satelitskom snimku:
vrelo izbija iz visoke kose pukotine u stijeni, preko niske brane pada u plitko šljunkovito korito, desno je
mala betonska kućica iz čijeg otvora kulja voda i drvena ograda na zidu. Šezdesetak metara dalje je veliki
zasvođeni ulaz u pećinu (visok oko 18 m), ispred suho korito s mahovinastim kamenjem, mostić i drvena ograda.
Do mjesta vodi makadam do šljunčanog parkinga s manjim objektom, pa pješačka staza.
Položaji vrela, ulaza, staza i rijeke su iz OSM-a; dimenzije stijena, table i tačan položaj mostića su procjena.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni
import pecina as pe

o = Ostrvo('dabarska')
R = o.R; X, Z = o.X, o.Z

VRELO = (-2226.0, 6354.0)                       # OSM natural=spring
ULAZ = (-2256.0, 6300.0)                        # OSM natural=cave_entrance
V = pe.Okvir(VRELO[0] - 0.84 * 5, VRELO[1] + 0.54 * 5, 0.84, -0.54)      # stijena vrela gleda niz rijeku
P = pe.Okvir(ULAZ[0], ULAZ[1], 0.69, 0.72)                              # ulaz pećine gleda jugoistočno
POD_V, GORNJA, DONJA = 193.4, 196.0, 194.2      # dno vrela, voda iznad i ispod brane
POD_P = 197.0                                   # pod pećine

# --- rijeka Dabar i povremeni potok iz pećine -------------------------------------------------
tokovi = sorted((w['t'] for w in o.pod['vode'] if w['ime'] == 'Dabar' and any(o.u_okviru(x, z) for x, z in w['t'])), key=len)
rijeka = [tuple(p) for p in tokovi[0]]
for p in tokovi[-1]:
    if tuple(p) != rijeka[-1] and o.u_okviru(p[0], p[1], -3): rijeka.append(tuple(p))
rijeka = zgusni(rijeka, 3.0)
nivo, n_ = [], DONJA
for i, (x, z) in enumerate(rijeka):
    ii, jj = o.indeks(x, z)
    n_ = min(n_, float(o.H0[ii, jj]) - 1.0) if i > 8 else n_
    nivo.append(n_ - max(0, i - 4) * 0.02)


def pola_rijeke(i):
    s = i * 3.0
    return float(np.interp(s, (0, 6, 20, 45, 80, 400), (7.0, 11.0, 10.0, 6.5, 6.0, 6.5)))


korito = [(-2252.0, 6306.0), (-2243.0, 6316.0), (-2233.0, 6325.0), (-2221.0, 6334.0), (-2209.0, 6343.0)]
korito_g = zgusni(korito, 2.0)
korito_h = np.linspace(POD_P - 0.6, DONJA - 0.2, len(korito_g))

d_r = np.full(X.shape, 1e9); h_r = np.zeros(X.shape); w_r = np.zeros(X.shape)
for i in range(len(rijeka) - 1):
    (ax, az), (bx, bz) = rijeka[i], rijeka[i + 1]
    ex, ez = bx - ax, bz - az; L2 = ex * ex + ez * ez or 1.0
    f = np.clip(((X - ax) * ex + (Z - az) * ez) / L2, 0, 1)
    d = np.hypot(X - ax - f * ex, Z - az - f * ez)
    m = d < d_r
    d_r[m] = d[m]; h_r[m] = (nivo[i] + (nivo[i + 1] - nivo[i]) * f)[m]; w_r[m] = pola_rijeke(i)
d_k = np.full(X.shape, 1e9); h_k = np.zeros(X.shape)
for i in range(len(korito_g) - 1):
    (ax, az), (bx, bz) = korito_g[i], korito_g[i + 1]
    ex, ez = bx - ax, bz - az; L2 = ex * ex + ez * ez or 1.0
    f = np.clip(((X - ax) * ex + (Z - az) * ez) / L2, 0, 1)
    d = np.hypot(X - ax - f * ex, Z - az - f * ez)
    m = d < d_k
    d_k[m] = d[m]; h_k[m] = korito_h[i]

# --- reljef ------------------------------------------------------------------------------------
H = o.H0.copy()
H = np.minimum(H, h_r - 0.6 + np.clip(d_r - w_r, 0, None) * 0.75 + np.where(d_r < w_r, 0, 0.7))
H = np.minimum(H, h_k + np.clip(d_k - 3.5, 0, None) * 0.8)
uv, dv = V.ud(X, Z); up, dp = P.ud(X, Z)


def ravnica(u, d, pola, ispred, h, nagib):
    lat = np.hypot(np.clip(np.abs(u) - pola, 0, None), np.clip(-d - ispred, 0, None))
    return h + lat * nagib + np.clip(d, 0, None) * 2.5


H = np.minimum(H, np.where(dv < 6, ravnica(uv, dv, 15, 16, POD_V, 1.1), 1e9))
H = np.minimum(H, np.where(dp < 6, ravnica(up, dp, 11, 9, POD_P - 0.3, 0.85), 1e9))
# ispred ulaza ravan nanos, da pećina ima prag
prag = (np.abs(up) < 10) & (dp > -9) & (dp <= 0) & (d_k > 3.5)
H[prag] = POD_P - 0.25
# parking: izravnan šljunčani plato
PARKING = [(-2258, 6127), (-2238, 6117), (-2229, 6126), (-2241, 6144), (-2257, 6141)]
pm = (np.abs(X + 2244) < 40) & (np.abs(Z - 6132) < 40)
d_p = np.hypot(X + 2245, Z - 6132)
h_park = float(o.H0[o.indeks(-2245, 6132)])
H = np.where(d_p < 26, H + (h_park - H) * glatko((26 - d_p) / 10.0), H)
o.H = H.copy()


def prirodni(okv, u, d):
    i, j = o.indeks(*okv.xz(u, d)); return float(o.H0[i, j])


def vrh_fn(okv, pod, pola, najmanje, najvise):
    us = np.linspace(-pola, pola, 15)
    hs = [min(max(prirodni(okv, u, 9), pod + najmanje), pod + najvise) for u in us]

    def vrh(u):
        e = float(glatko((pola - abs(u)) / 10.0))
        x, z = okv.xz(u, 0)
        return pod + 5.0 + (float(np.interp(u, us, hs)) - pod - 5.0) * e + 2.2 * noise.noise(Vector((x * 0.13, z * 0.13, 1.0))) * e
    return vrh


vrh_v = vrh_fn(V, POD_V, 24.0, 24.0, 30.0)
vrh_p = vrh_fn(P, POD_P, 21.0, 23.0, 28.0)
# pod ljuskama stijena teren mora biti nizak
for uu, dd, pola, pod in ((uv, dv, 24.0, POD_V), (up, dp, 21.0, POD_P)):
    ispod = (np.abs(uu) < pola - 0.5) & (dd > 0) & (dd < 15.5)
    o.H[ispod] = np.minimum(o.H[ispod], pod - 0.6)

# --- boje tla ----------------------------------------------------------------------------------
col = o.osnovne_boje()
n0 = o.sum_polje(np.ones(X.shape, bool), 0.035, 7.0)
col[o.C != 10, :3] = (np.array((0.29, 0.47, 0.15)) + n0[..., None] * np.array((0.07, 0.05, 0.02)))[o.C != 10]   # bez ESA kvadrata
blizu = np.hypot(X + 2225, Z - 6330) < 130
n1 = o.sum_polje(blizu, 0.09) + 0.5 * o.sum_polje(blizu, 0.31, 3.0)
sljunak = np.array((0.34, 0.31, 0.22)) + n1[..., None] * 0.12
obala = np.maximum(glatko((w_r + 2.8 - d_r) / 2.4), glatko((5.0 - d_k) / 2.4))
pe.oboji(col, obala, sljunak)
col[d_r < w_r - 0.8, :3] = (0.12, 0.22, 0.14)
mah = (obala > 0.5) & (n1 > 0.18)
col[mah, :3] = (0.10, 0.20, 0.04)
col[prag, :3] = (np.array((0.22, 0.19, 0.11)) + n1[..., None] * 0.08)[prag]
col[prag & (n1 > 0.05), :3] = (0.17, 0.34, 0.07)


def maska(poli):
    return pe.meko(X, Z, poli, 0.1) > 0.5


NJIVA = [(-2345, 6040), (-2264, 6040), (-2247, 6114), (-2266, 6120), (-2306, 6104), (-2330, 6076)]
LIVADA = [(-2150, 6196), (-2096, 6184), (-1972, 6192), (-1950, 6244), (-2020, 6252), (-2075, 6246), (-2142, 6244)]
njiva = maska(NJIVA); livada = maska(LIVADA)
traka_ = X * 0.93 - Z * 0.37
oranje = glatko((float(np.percentile(traka_[njiva], 45)) - traka_) / 2.0 + 0.5)
boja_njive = np.array((0.34, 0.50, 0.16)) * (1 - oranje[..., None]) + np.array((0.42, 0.36, 0.20)) * oranje[..., None]
boja_njive = boja_njive * (1 - 0.05 * (1 + np.sin(traka_ * 1.25)))[..., None]
pe.oboji(col, pe.meko(X, Z, NJIVA), boja_njive)
sivo = o.sum_polje(pe.meko(X, Z, LIVADA, 8.0) > 0, 0.05, 5.0)
pe.oboji(col, pe.meko(X, Z, LIVADA, 8.0), np.array((0.34, 0.45, 0.19)) + sivo[..., None] * 0.12)
park_m = maska(PARKING)
pe.oboji(col, pe.meko(X, Z, PARKING, 2.0), (0.46, 0.41, 0.29))
# goli kamen na strmini visoko iznad vrela
SIPAR = [(-2322, 6352), (-2308, 6360), (-2306, 6392), (-2318, 6398), (-2326, 6376)]
sipar = maska(SIPAR)
pe.oboji(col, pe.meko(X, Z, SIPAR, 4.0) * np.clip(0.55 + o.sum_polje(sipar, 0.22) * 1.6, 0, 1), (0.30, 0.30, 0.22))
o.teren(col)

# --- stijene i pećine --------------------------------------------------------------------------
police_v = pe.litica(o, V, POD_V, -24.0, 24.0, vrh_v,
                     lambda u, h: 0.07 * (h - POD_V) + 0.006 * max(h - POD_V, 0) ** 2 - 4.5 * (u / 24.0) ** 2,
                     otvor=(lambda h: 6.0 * max(0.0, 1 - ((h - POD_V) / 21.0) ** 1.6) ** 0.8,
                            lambda h: -2.5 - 4.5 * (max(h - POD_V, 0) / 21.0), 21.0),
                     tunel=11.0, ime='Stijena vrela')
police_p = pe.litica(o, P, POD_P, -21.0, 21.0, vrh_p,
                     lambda u, h: 0.05 * (h - POD_P) + 0.006 * max(h - POD_P, 0) ** 2 - 3.5 * (u / 21.0) ** 2,
                     otvor=(lambda h: 8.0 * max(0.0, 1 - (max(h - POD_P, 0) / 18.5) ** 2.3) ** 0.55,
                            lambda h: 0.8 * math.sin(max(h - POD_P, 0) / 7.0), 18.5),
                     tunel=14.0, ime='Stijena pećine')

krosnje_lit = []
# bijele litice visoko iznad vrela (vide se na snimcima i fotografijama doline)
for n, (x, z, pola, vis) in enumerate(((-2315, 6376, 13.0, 19.0), (-2303, 6412, 9.0, 13.0), (-2330, 6340, 8.0, 11.0))):
    ok = pe.Okvir(x, z, 0.95, -0.30)
    pod_ = o.h_at(x, z) + o.ZR - 2.0
    for x_, z_, h_, v_ in pe.litica(o, ok, pod_, -pola, pola, lambda u, pod_=pod_, pola=pola, vis=vis: pod_ + 3 + vis * float(glatko((pola - abs(u)) / (pola * 0.7))),
              lambda u, h, pod_=pod_: 0.62 * (h - pod_), kapa=18.0, hrapavo=1.9,
              boja=lambda p, v: mijesaj(mijesaj(pe.boja_vapnenca(p, v * 0.6 + 0.1), (0.62, 0.60, 0.52), 0.45), (0.20, 0.20, 0.17),
                                        (math.sin(p[2] * 1.7 + 3.0 * noise.noise(Vector(p) * 0.09)) - 0.35) * 0.9 + noise.noise(Vector(p) * 0.45)), ime='Litica %d' % n):
        if v_ > 1.02: krosnje_lit.append((x_, z_, h_))
        elif noise.noise(Vector((x_ * 0.17, z_ * 0.17, h_ * 0.17 + 5.0))) > 0.08 and R.random() < 0.6:
            o.sadi('grm', x_, z_, R.uniform(0.7, 1.6), h_ - 0.5)            # grmlje po policama razbija golu plohu

# --- voda --------------------------------------------------------------------------------------
mat_voda = pe.mat_vode(o, 'voda', 0.07)


def mreza_vode(ime, redovi, boje):
    """redovi = liste Blender tačaka iste dužine"""
    M = len(redovi[0])
    verts = [p for r in redovi for p in r]; bj = [c for r in boje for c in r]
    faces = [(i * M + j, (i + 1) * M + j, (i + 1) * M + j + 1, i * M + j + 1) for i in range(len(redovi) - 1) for j in range(M - 1)]
    o.objekat_boje(ime, verts, faces, bj, mat_voda, 'Voda')


def ploha_vode(okv, ime, u0, u1, d0, d1, h, boja_fn, nu=24, nd=24):
    redovi, boje = [], []
    for i in range(nd + 1):
        d = d0 + (d1 - d0) * i / nd
        red = [okv.xz(u0 + (u1 - u0) * j / nu, d) for j in range(nu + 1)]
        redovi.append([o.P(x, z, h) for x, z in red])
        boje.append([boja_fn(x, z, d) for x, z in red])
    mreza_vode(ime, redovi, boje)


def sum2(x, z, f=0.2, k=0.0):
    return noise.noise(Vector((x * f, z * f, k)))


# duboko tirkizno vrelo u pukotini, iznad brane
ploha_vode(V, 'Vrelo', -12.0, 4.0, -5.0, 12.0, GORNJA,
           lambda x, z, d: mijesaj(mijesaj((0.02, 0.34, 0.33), (0.01, 0.16, 0.22), (d + 1) / 5 + sum2(x, z)), (0.0, 0.03, 0.05), (d - 2.5) / 6.0))


def boja_rijeke(x, z):
    """plitka bistra voda: boja zavisi samo od mjesta, pa se bazen i tok spajaju bez šava"""
    u, d = V.ud(x, z)
    c = mijesaj((0.045, 0.25, 0.21), (0.16, 0.28, 0.13), 0.35 + sum2(x, z, 0.13) * 1.7)
    c = mijesaj(c, (0.30, 0.30, 0.20), (sum2(x, z, 0.5, 4) - 0.2) * 2.2)
    pjena = (d + 10.8) / 2.0 + sum2(x, z, 0.6) if -13 < u < 3 else 0.0
    return mijesaj(c, (0.80, 0.90, 0.91), max(pjena, (sum2(x, z, 0.4, 9) - 0.36) * 3.0 if -d < 70 else 0.0))


# rijeka: plitka, bistra, vidi se šljunak
redovi, boje = [], []
for i, (x, z) in enumerate(rijeka):
    if i < 2: continue
    ax, az = rijeka[max(i - 1, 0)]; bx, bz = rijeka[min(i + 1, len(rijeka) - 1)]
    L = math.hypot(bx - ax, bz - az) or 1.0; nx_, nz_ = -(bz - az) / L, (bx - ax) / L
    w = pola_rijeke(i) + 0.8
    tacke = [(x + nx_ * w * (j / 6.0 - 1.0), z + nz_ * w * (j / 6.0 - 1.0)) for j in range(13)]
    redovi.append([o.P(px, pz, nivo[i] - 0.05) for px, pz in tacke])
    boje.append([boja_rijeke(px, pz) for px, pz in tacke])
mreza_vode('Dabar', redovi, boje)
# bazen odmah ispod brane
ploha_vode(V, 'Bazen', -15.0, 15.0, -19.0, -7.8, DONJA - 0.02, lambda x, z, d: boja_rijeke(x, z), 40, 18)

# brana: kosa preljevna ploča s bijelim mlazovima
redovi, boje = [], []
for i in range(13):
    t = i / 12.0
    d = -4.8 - 3.6 * t
    red, bj = [], []
    for j in range(53):
        u = -12.0 + 14.0 * j / 52
        x, z = V.xz(u, d - 0.5 * math.sin(u * 0.45))
        h = GORNJA - (GORNJA - DONJA) * t ** 1.4 + 0.20 * sum2(x, z, 0.9) * math.sin(math.pi * t)
        red.append(o.P(x, z, h))
        mlaz = noise.noise(Vector((u * 0.85, t * 0.9, 3.0)))
        c = mijesaj((0.05, 0.28, 0.26), (0.80, 0.90, 0.92), t * 2.2 - 0.35 + mlaz * 2.2)
        bj.append(c)
    redovi.append(red); boje.append(bj)
mreza_vode('Brana', redovi, boje)

mat_pjena = kit.mat_boja('Dabar · pjena', (0.88, 0.94, 0.95), 0.55, 0, 0.30)
for _ in range(150):
    u = R.uniform(-11.5, 1.5); d = -8.4 - abs(R.gauss(0, 1.1))
    x, z = V.xz(u, d)
    o.grudva((x, -z, DONJA - o.ZR - 0.05), R.uniform(0.15, 0.55), mat_pjena, 0.45, 0.3, 'Voda')

# --- brana, zid, kućica s kanalom ----------------------------------------------------------------
m = kit.Mreza('Dabar objekti')
BETON, BETON_T, KROV = (0.42, 0.41, 0.35), (0.24, 0.24, 0.20), (0.085, 0.085, 0.08)
ang_v = math.atan2(-V.r[1], V.r[0])


def blok(okv, u, d, h0, su, sd, vis, boja, mreza=None):
    x, z = okv.xz(u, d)
    (mreza or m).kutija(x, -z, h0 - o.ZR, su, sd, vis, math.atan2(-okv.r[1], okv.r[0]), boja)


blok(V, -5.0, -4.75, POD_V, 14.0, 0.5, GORNJA - POD_V - 0.12, BETON_T)       # prag brane
blok(V, 4.2, -4.8, POD_V, 4.6, 0.9, 3.5, BETON_T)                           # zid desno od brane
for u in np.arange(2.2, 6.4, 1.0):
    blok(V, u, -4.8, 196.9, 0.35, 0.95, 0.12, BETON)
pe.ograda(o, m, [(*V.xz(2.0, -4.9), 196.9), (*V.xz(6.3, -4.9), 196.9)], 1.15, 1.4)
blok(V, 3.4, -4.4, 196.9, 0.16, 0.16, 3.0, pe.GREDA)                         # visoki stup na zidu

U0, U1, D0, D1 = 6.4, 13.6, -8.2, -3.4                                       # kućica
for u_, su in ((U0 + 1.1, 2.2), (U1 - 1.5, 3.0)):                            # zidovi lijevo i desno od otvora
    blok(V, u_, (D0 + D1) / 2, POD_V, su, D1 - D0, 4.0, BETON)
blok(V, (U0 + U1) / 2, (D0 + D1) / 2, POD_V + 3.1, U1 - U0, D1 - D0, 0.9, BETON)
blok(V, 9.6, D1 - 0.3, POD_V, 2.2, 0.5, 3.2, (0.015, 0.015, 0.012))          # tamna unutrašnjost
blok(V, (U0 + U1) / 2, (D0 + D1) / 2, POD_V + 4.0, U1 - U0 + 0.7, D1 - D0 + 0.7, 0.22, KROV)
for u_, h_ in ((7.4, 196.0), (12.3, 196.3)):                                 # mali prozori
    blok(V, u_, D0 - 0.03, h_, 0.55, 0.08, 0.55, (0.04, 0.05, 0.05))
for _ in range(60):                                                          # mrlje i mahovina na betonu
    u_ = R.uniform(U0 + 0.2, U1 - 0.2)
    if 8.5 < u_ < 10.8: continue
    blok(V, u_, D0 - 0.02, R.uniform(POD_V + 0.8, POD_V + 3.0), R.uniform(0.1, 0.5), 0.05, R.uniform(0.1, 0.4),
         mijesaj(BETON, (0.10, 0.17, 0.05) if R.random() < 0.5 else (0.2, 0.2, 0.17), R.uniform(0.3, 0.8)))
# mlaz koji kulja iz otvora
redovi, boje = [], []
for i in range(14):
    t = i / 13.0
    d = D0 + 1.2 - 6.0 * t
    red, bj = [], []
    for j in range(7):
        u = 9.6 + (j / 6.0 - 0.5) * (2.0 + 2.4 * t)
        x, z = V.xz(u, d)
        red.append(o.P(x, z, DONJA + 0.75 * (1 - min(t * 1.5, 1.0)) + 0.18 * sum2(x, z, 1.3) + 0.03))
        bj.append(mijesaj((0.82, 0.92, 0.93), (0.07, 0.30, 0.27), t * 1.6 - 0.75 + sum2(x, z, 0.9, 2)))
    redovi.append(red); boje.append(bj)
mreza_vode('Mlaz iz kućice', redovi, boje)

# mahovinasto kamenje između brane i kućice, uz obale i po plićaku
pe.kamenje(o, [(*V.xz(R.uniform(1.8, 7.0), R.uniform(-10.5, -5.6)), DONJA + R.uniform(-0.2, 0.7)) for _ in range(80)], 0.35, 1.0,
           boje=((0.08, 0.17, 0.02), (0.14, 0.22, 0.04), (0.34, 0.33, 0.27), (0.22, 0.22, 0.18)))
plicak = []
for _ in range(520):
    i = R.randrange(2, len(rijeka) - 1) if R.random() < 0.4 else R.randrange(2, 28)
    x, z = rijeka[i]; w = pola_rijeke(i)
    x += R.uniform(-w, w); z += R.uniform(-w, w)
    a, b = V.ud(x, z)
    if -12 < a < 3 and b > -9.5: continue
    if 6 < a < 14 and b > -12: continue
    plicak.append((x, z, nivo[i] - 0.22))
pe.kamenje(o, plicak, 0.15, 0.6)
# gromade u podnožju stijena
pe.kamenje(o, [(*V.xz(R.uniform(-21, -11), R.uniform(-4, 0.5)), GORNJA - R.uniform(0, 1.2)) for _ in range(45)], 0.7, 2.2)
pe.kamenje(o, [(*V.xz(R.uniform(13, 22), R.uniform(-4, 0.5)), POD_V + R.uniform(0.2, 1.5)) for _ in range(30)], 0.6, 1.8)
# suho korito ispred pećine: mahovinaste gromade
suho = []
for _ in range(330):
    i = R.randrange(len(korito_g) - 3)
    x, z = korito_g[i][0] + R.gauss(0, 1.6), korito_g[i][1] + R.gauss(0, 1.6)
    suho.append((x, z, o.h_at(x, z) + o.ZR - 0.1))
pe.kamenje(o, suho, 0.25, 1.0, boje=((0.07, 0.15, 0.02), (0.13, 0.21, 0.03), (0.28, 0.27, 0.21), (0.17, 0.17, 0.13)))
pe.kamenje(o, [(*P.xz(R.choice((-1, 1)) * R.uniform(8.5, 15), R.uniform(-3, 0.5)), POD_P) for _ in range(40)], 0.5, 1.7)
# odvaljene gromade na padini između vrela i pećine
padina = [(-2249 + R.gauss(0, 3.5), 6327 + R.gauss(0, 5.0)) for _ in range(35)]
pe.kamenje(o, [(x, z, o.h_at(x, z) + o.ZR - 0.3) for x, z in padina], 0.8, 2.4)

# jezerce u ulazu pećine (lijevo kad se gleda iz pećine prema van)
ploha_vode(P, 'Jezerce u pećini', 1.5, 6.5, 2.0, 11.0, POD_P + 0.14,
           lambda x, z, d: mijesaj((0.03, 0.17, 0.15), (0.0, 0.03, 0.04), d / 8.0 + sum2(x, z, 0.5)), 10, 12)
# tabla na stijeni uz ulaz
blok(P, -10.2, -0.9, POD_P + 1.6, 0.9, 0.12, 0.7, (0.78, 0.76, 0.68))

# --- staze, mostić, ograde -----------------------------------------------------------------------
STAZA = (0.55, 0.46, 0.30)


def staza(tacke, sirina=1.8, boja=STAZA):
    g = zgusni(tacke, 1.2)
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in g], sirina, 0.22, boja, pratiteren=True)
    o.zauzmi(g, sirina + 1.0)


M0, M1 = (-2217.0, 6327.5), (-2226.5, 6340.0)
h_most = max(o.h_at(*M0), o.h_at(*M1)) + o.ZR + 0.45
pe.most(o, m, M0, M1, h_most, 2.0)
staza([(-2212, 6324), (-2214, 6326), M0])
staza([M1, (-2227.0, 6344.0), V.xz(13.0, -12.0), V.xz(15.0, -8.0)])
staza([(-2212, 6324), (-2220, 6320), (-2232, 6315), (-2242, 6312), P.xz(1.5, -4.0)], 1.7)
# drvena ograda ispred ulaza prema koritu
rub = [P.xz(u, d) for u, d in ((-2.0, -9.0), (3.0, -9.6), (8.0, -8.6))]
pe.ograda(o, m, [(x, z, o.h_at(x, z) + o.ZR) for x, z in rub], 1.1, 1.8)
# ograda uz vidikovac na obali vrela
vid = [V.xz(15.5, -9.0), V.xz(13.0, -13.5), V.xz(8.0, -15.5)]
pe.ograda(o, m, [(x, z, max(o.h_at(x, z) + o.ZR, DONJA + 0.2)) for x, z in vid], 1.0, 1.8)

for x, z, boja in ((-2224.0, 6345.0, (0.55, 0.04, 0.03)), (-2225.8, 6343.8, (0.03, 0.09, 0.35)), (-2243.0, 6309.5, (0.75, 0.75, 0.72))):
    o.covjek(m, x, z, o.h_at(x, z) + o.ZR + 0.2, boja)
o.covjek(m, *P.xz(-1.5, 2.5), POD_P + 0.1, (0.05, 0.05, 0.06))
o.covjek(m, (M0[0] + M1[0]) / 2, (M0[1] + M1[1]) / 2, h_most + 0.4, (0.20, 0.45, 0.06))

# --- parking s objektom, table -------------------------------------------------------------------
pe.plato(o, m, PARKING, (0.52, 0.46, 0.33), 0.18)
for k_, (x, z, ang) in enumerate(((-2249.0, 6127.0, 1.15), (-2244.5, 6124.8, 1.12), (-2240.0, 6122.6, 1.18))):
    o.auto(m, x, z, ang, [(0.55, 0.04, 0.03), (0.72, 0.72, 0.70), (0.03, 0.09, 0.28)][k_])
o.kuca(m, -2262.0, 6139.0, 8.5, 6.0, 1.15, 3.6, zid=(0.62, 0.58, 0.48), krov=(0.20, 0.20, 0.21), sljeme=1.8)
pe.tabla(o, m, -2233.0, 6131.0, (0.9, -0.2), ['DABARSKO VRELO', 'Dabarska pećina'], 4.2, krov=True)
pe.tabla(o, m, -2158.0, 6261.0, (0.3, -1.0), ['PEĆINA I VRELO', '150 m'], 3.0)
pe.tabla(o, m, -2208.0, 6320.0, (0.8, -0.6), ['DABARSKA PEĆINA', 'spomenik prirode'], 3.2, krov=True)
m.objekat(o.kolekcija('Detalji'), kit.mat_atribut('Dabar · detalji', 0.85))

# --- putevi i raslinje ----------------------------------------------------------------------------
o.putevi()
o.zauzmi([(-2244, 6132), (-2262, 6139)], 14.0)
o.zauzmi([(-2233, 6131), (-2158, 6261), (-2208, 6320)], 4.0)
uv, dv = V.ud(X, Z)
zauzeto_vodom = (d_r < w_r + 1.2) | (d_k < 3.0)
stijene_m = ((np.abs(uv) < 25) & (dv > -6) & (dv < 15)) | ((np.abs(up) < 22) & (dp > -9) & (dp < 15))
o.zauzeto |= zauzeto_vodom | stijene_m | njiva | park_m | sipar
kameni = []
for i_, j_ in np.argwhere(sipar):
    t_ = R.random()
    if t_ < 0.012: kameni.append((float(X[i_, j_]), float(Z[i_, j_]), o.h_at(X[i_, j_], Z[i_, j_]) + o.ZR - 0.3))
    elif t_ < 0.15: o.sadi('grm', float(X[i_, j_]), float(Z[i_, j_]), R.uniform(0.6, 1.5))
    elif t_ < 0.165: o.sadi('listopadno', float(X[i_, j_]), float(Z[i_, j_]), R.uniform(0.35, 0.6))
pe.kamenje(o, kameni, 0.5, 1.9)
METE_V = [(*V.xz(-3.0, -3.0), GORNJA + 2.0), (*V.xz(-4.0, 0.0), GORNJA + 9.0), (*V.xz(10.0, -8.0), DONJA + 1.0), (*V.xz(-6.0, -8.0), DONJA + 0.5)]
METE_P = [(*P.xz(0.0, -1.0), POD_P + 2.0), (*P.xz(0.0, 0.0), POD_P + 10.0), (*P.xz(5.0, -1.0), POD_P + 5.0), (*P.xz(-5.0, -1.0), POD_P + 5.0)]


def pokriva(x, z, vel):
    vrh_ = o.h_at(x, z) + o.ZR + 8.0 * vel
    return pe.zaklanja(o, x, z, vrh_, METE_V, (45, 135), pola=6.0) or pe.zaklanja(o, x, z, vrh_, METE_P, (135, 45), pola=6.0) \
        or pe.zaklanja(o, x, z, vrh_, [(M0[0], M0[1], h_most)], (135, 45), pola=4.0)


def uslov(x, z, i, j):
    if livada[i, j]: return 0
    if o.C[i, j] != 10 and d_p[i, j] > 55 and Z[i, j] < 6180: return 0.8 if R.random() < 0.4 else 0
    if d_k[i, j] < 5.5: return 0                                    # korito ostaje otvoreno
    if np.hypot(x + 2225, z - 6335) < 130 and pokriva(x, z, 1.1):
        if not pokriva(x, z, 0.3): o.sadi('grm', x, z, R.uniform(0.6, 1.1))
        return 0
    return 1.0


# gusta šuma po strminama oko doline (i tamo gdje ESA grubo vidi travu)
o.C = o.C.copy()
dolina = (np.hypot(X + 2230, Z - 6340) < 200) & ~livada & ~njiva & (Z > 6175)
o.C[dolina] = 10
o.suma(4.4, uslov, cetinari=0.04)
for _ in range(420):                                       # klekovi i grmlje po livadi
    x = R.uniform(-2150, -1955); z = R.uniform(6188, 6250)
    i, j = o.indeks(x, z)
    if not livada[i, j] or o.zauzeto[i, j]: continue
    if R.random() < 0.55: o.sadi('cetinar', x, z, R.uniform(0.28, 0.55))
    else: o.sadi('grm', x, z, R.uniform(0.4, 1.0))
for _ in range(2200):                                      # gust podrast u klisuri
    x = R.uniform(-2290, -2150); z = R.uniform(6270, 6400)
    i, j = o.indeks(x, z)
    if o.zauzeto[i, j] or pokriva(x, z, 0.3): continue
    o.sadi('grm', x, z, R.uniform(0.5, 1.2))

# raslinje po policama i na vrhovima stijena; otvori ostaju slobodni
for police, okv, pod, vis_o, pola_o, sred in ((police_v, V, POD_V, 24.5, 9.0, -3.5), (police_p, P, POD_P, 22.5, 11.0, 0.0)):
    for x, z, h, v in police:
        u, d = okv.ud(x, z)
        if abs(u - sred) < pola_o and h < pod + vis_o: continue
        if v > 1.0:                                        # kapa: pri rubu grmlje, pozadi stabla
            if v > 1.3 and R.random() < 0.75: o.sadi('listopadno', x, z, R.uniform(0.6, 1.05), h - 0.8)
            else: o.sadi('grm', x, z, R.uniform(0.7, 1.4), h - 0.3)
        elif noise.noise(Vector((x * 0.13, z * 0.13, h * 0.13))) > -0.02:
            o.sadi('grm', x, z, R.uniform(0.45, 1.15), h - 0.7)
for x, z, h in krosnje_lit:                                # šuma iznad bijelih litica
    o.sadi('listopadno', x, z, R.uniform(0.55, 0.95), h - 0.8)
pe.ocisti(o, P, -9.5, 9.5, -4.0, 8.0)
pe.ocisti(o, V, -11.0, 4.0, -5.0, 6.0)
o.zavrsi()
