"""Detaljno ostrvo: Stari Majdan — Rimski (Ćemerlija) most preko Gračanice, džamija, hram Uspenja Presvete
Bogorodice, Trg Amira Žilića s Cvijetom sjećanja, škola, igrališta i okolina.

blender -b --python-exit-code 1 --python generator/opcina/majdan.py
Izgled prema Google Street Viewu (maj 2025), fotografijama (Google Maps, kozarac.eu, RTV USK) i satelitu; položaji,
ceste i potoci iz OSM-a; ostale kuće iz Microsoftovih tlocrta. Visine objekata su procjena s fotografija.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni, citaj, log, OVDJE

o = Ostrvo('stari-majdan', 41)
R = o.R; X, Z = o.X, o.Z

HRAM = (-4914.5, -6836.8)
DZAMIJA = (-4809.0, -6871.5)
TRG = (-4815.0, -6839.0)                                   # paviljon Cvijeta sjećanja (OSM)
MOST = (-4896.4, -6800.0)
KRUZNI = (-4876.5, -6894.0)
PARK = [(-4871, -6857), (-4806, -6851), (-4803, -6840), (-4803, -6836), (-4842, -6828.5), (-4871, -6824.5)]
PORTA = [(-4948, -6866), (-4899.5, -6860), (-4900, -6823), (-4944, -6827)]      # dvorište hrama
DZ_DVOR = [(-4828, -6893), (-4797, -6893), (-4794, -6857), (-4826, -6864)]
SKOLA_DVOR = [(-4846, -6824), (-4801, -6829), (-4799, -6795), (-4844, -6790)]
BETON = [(-4791, -6759), (-4803, -6742), (-4772, -6720), (-4760, -6736)]
TERENF = [(-4646, -6681), (-4680, -6629), (-4767, -6686), (-4734, -6737)]
MEZARJA = [(-4887, -6676), (-4847, -7421)]


def ugao(dx, dz):
    return math.atan2(-dz, dx)


def maska(poli):
    m = np.zeros((o.ny, o.nx), bool)
    xs, zs = zip(*poli)
    for i, j in zip(*np.nonzero((X >= min(xs)) & (X <= max(xs)) & (Z >= min(zs)) & (Z <= max(zs)))):
        m[i, j] = u_poligonu(X[i, j], Z[i, j], poli)
    return m


def zaravni(cx, cz, r, rub, h=None):
    i, j = o.indeks(cx, cz); h = float(o.H[i, j]) if h is None else h
    f = glatko((r + rub - np.hypot(X - cx, Z - cz)) / rub)
    o.H = o.H * (1 - f) + h * f
    return h


def zagladi(a, n):
    """prosjek po kvadratu 2n+1"""
    for os_ in (0, 1):
        p = np.pad(a, [(n + 1, n) if k == os_ else (0, 0) for k in (0, 1)], mode='edge')
        c = np.cumsum(p, axis=os_)
        a = (np.take(c, range(2 * n + 1, c.shape[os_]), axis=os_) - np.take(c, range(0, c.shape[os_] - 2 * n - 1), axis=os_)) / (2 * n + 1)
    return a


# --- reljef: čaršija je ravna dolina --------------------------------------------------------------------
o.H = zagladi(o.H, 3)
zaravni(HRAM[0], HRAM[1], 24.0, 22.0)
zaravni(DZAMIJA[0], DZAMIJA[1], 22.0, 18.0)
zaravni(TRG[0], TRG[1], 18.0, 16.0)
zaravni(-4822.0, -6810.0, 22.0, 14.0)
zaravni(KRUZNI[0], KRUZNI[1], 18.0, 14.0)
H_MOST = zaravni(MOST[0], MOST[1], 9.0, 14.0)
zaravni(-4781.0, -6739.0, 24.0, 14.0)
zaravni(-4706.0, -6683.0, 58.0, 25.0)
H_PUT = o.H.copy()                                          # ceste i dvorišta: teren prije usijecanja korita

# --- potoci: Gračanica, Željeznica i Majdanuša -------------------------------------------------------------
vode = []
for v in o.pod['vode']:
    p = [tuple(t) for t in v['t'] if o.u_okviru(t[0], t[1], 0)]
    if len(p) < 2: continue
    if v['ime'] == 'Gračanica':                              # kroz lukove mosta potok teče okomito na ulicu
        p = [t for t in p if not (-4912 < t[0] < -4880)]
        k = next((i for i, t in enumerate(p) if t[0] >= -4880), len(p))
        p[k:k] = [(-4912.0, -6807.0), (-4903.0, -6800.4), (-4890.0, -6799.8), (-4881.0, -6794.0)]
    vode.append(zgusni(p, 2.0))
d_voda = np.full(X.shape, 1e9)
for v in vode: d_voda = np.minimum(d_voda, udaljenost(X, Z, v))
DUBINA = 2.0 + 1.2 * glatko((34.0 - np.hypot(X - MOST[0], Z - MOST[1])) / 20.0)
SIRE = 1.8 * glatko((20.0 - np.hypot(X - MOST[0], Z - MOST[1])) / 12.0)
o.H = o.H - DUBINA * glatko((6.0 + SIRE - d_voda) / 3.0)

# --- boje terena: livade, ravne parcele, šuma glatkog ruba, šljunak u koritu ------------------------------------
suma_f = zagladi((o.C == 10).astype(float), 7)
kuce_f = zagladi((o.C == 50).astype(float), 12)
col = np.ones((o.ny, o.nx, 4), np.float32); col[..., :3] = (0.34, 0.53, 0.19)
u_, v_ = X * 0.94 + Z * 0.34, X * -0.34 + Z * 0.94
red = np.floor(v_ / 95.0)
traka_ = np.floor((u_ + red * 41.0) / 23.0).astype(int)
paleta = np.array([(0.37, 0.52, 0.18), (0.43, 0.56, 0.21), (0.49, 0.48, 0.21), (0.31, 0.47, 0.16), (0.36, 0.55, 0.20), (0.45, 0.40, 0.20)])
parcele = (suma_f < 0.3) & (kuce_f < 0.08)
col[parcele, :3] = paleta[np.abs((traka_ * 7 + red.astype(int) * 13) % len(paleta))][parcele]
sumsko = glatko((suma_f - 0.35) / 0.3)[..., None]
col[..., :3] = col[..., :3] * (1 - sumsko) + np.array((0.17, 0.34, 0.11)) * sumsko
mrlje = o.sum_polje(np.ones(X.shape, bool), 0.045)
col[..., :3] *= (1 + 0.16 * mrlje)[..., None]
korito = d_voda < 4.6 + SIRE
col[korito, :3] = (np.array((0.30, 0.27, 0.17)) + o.sum_polje(korito, 0.6)[..., None] * 0.22)[korito]
obala = (d_voda >= 4.6 + SIRE) & (d_voda < 7.5 + SIRE)
col[obala, :3] = (0.25, 0.43, 0.14)
for poli, boja in ((PORTA, (0.36, 0.50, 0.19)), (PARK, (0.33, 0.55, 0.18))):
    col[maska(poli), :3] = boja

m = kit.Mreza('Majdan')


def kvad(x, z, h0, sx, sy, visina, ang, boja):
    m.kutija(x, -z, h0 - o.ZR, sx, sy, visina, ang, boja)


def tlo(x, z):
    return o.h_at(x, z) + o.ZR


def krug(c, r, h, n=24, faza=0.0):
    return [o.P(c[0] + r * math.cos(math.tau * i / n + faza), c[1] + r * math.sin(math.tau * i / n + faza), h) for i in range(n)]


def valjak(c, r0, r1, h0, h1, boja, n=16, poklopac=True, faza=0.0):
    a, b = krug(c, r0, h0, n, faza), krug(c, r1, h1, n, faza)
    for i in range(n): m.poly([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], boja)
    if poklopac: m.poly(b[::-1], boja)


def kupola(c, r, h0, visina, boje, n=16, slojeva=6):
    prsteni = [krug(c, r * math.cos(math.pi / 2 * i / slojeva), h0 + visina * math.sin(math.pi / 2 * i / slojeva), n) for i in range(slojeva)]
    vrh = o.P(c[0], c[1], h0 + visina)
    for k in range(n):
        j = (k + 1) % n
        for a, b in zip(prsteni[:-1], prsteni[1:]): m.poly([a[k], a[j], b[j], b[k]], boje[k % len(boje)])
        m.poly([prsteni[-1][k], prsteni[-1][j], vrh], boje[k % len(boje)])


o.teren(col)
voda = kit.Mreza('Voda')
for v in vode:
    kit.traka(voda, [(x, -z, o.h_at(x, z)) for x, z in v], 4.4, 0.4, (0.09, 0.19, 0.17))
    o.zauzmi(v, 4.0)
voda.objekat(o.kolekcija('Voda'), kit.mat_atribut('Majdan · voda', 0.12))
for v in vode:                                              # oblutci uz vodu
    for i, (x, z) in enumerate(v):
        blizu = math.hypot(x - MOST[0], z - MOST[1]) < 45
        for _ in range(3 if blizu else (1 if i % 3 == 0 else 0)):
            px, pz = x + R.uniform(-3.4, 3.4), z + R.uniform(-3.4, 3.4)
            if math.hypot(px - MOST[0], pz - MOST[1]) < 5.5: continue
            o.grudva(o.P(px, pz, tlo(px, pz) + 0.25), R.uniform(0.2, 0.65 if blizu else 0.45),
                     kit.mat_boja('Majdan · oblutak', (0.33, 0.31, 0.25), 0.95, 0, 0), 0.5, 0.4)

# --- kraj ----------------------------------------------------------------------------------------------
m.objekat(o.kolekcija('Majdan'), kit.mat_atribut('Majdan · zidovi', 0.85))
o.zavrsi()
