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
korito = d_voda < 3.3 + SIRE * 0.7
col[korito, :3] = (np.array((0.24, 0.21, 0.13)) + o.sum_polje(korito, 0.6)[..., None] * 0.16)[korito]
obala = (d_voda >= 3.3 + SIRE * 0.7) & (d_voda < 7.5 + SIRE)
col[obala, :3] = (np.array((0.22, 0.38, 0.11)) + o.sum_polje(obala, 0.3)[..., None] * 0.14)[obala]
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
                     kit.mat_boja('Majdan · oblutak', (0.20, 0.19, 0.15), 0.95, 0, 0), 0.5, 0.4)

# --- ceste: R404 i R406 s isprekidanom linijom, seoske ulice bez linija, makadam; preko potoka ploča i ograda -----
def h_put(x, z):
    fx = (x - o.x0) / o.S; fz = (z - o.z0) / o.S
    j = min(max(int(fx), 0), o.nx - 2); i = min(max(int(fz), 0), o.ny - 2)
    a, b = min(max(fx - j, 0), 1), min(max(fz - i, 0), 1)
    return float(H_PUT[i, j] * (1 - a) * (1 - b) + H_PUT[i, j + 1] * a * (1 - b) + H_PUT[i + 1, j] * (1 - a) * b + H_PUT[i + 1, j + 1] * a * b)


def na_mostu(x, z):
    return abs(x - MOST[0]) < 4.0 and abs(z - MOST[1]) < 6.6


def kod_vode(x, z):
    i, j = o.indeks(x, z)
    return d_voda[i, j] < 5.5


put = kit.Mreza('Putevi')
STILOVI = {'secondary': (6.4, (0.17, 0.17, 0.18), 0.32), 'secondary_link': (4.2, (0.17, 0.17, 0.18), 0.31),
           'residential': (4.2, (0.24, 0.24, 0.23), 0.27), 'service': (3.0, (0.46, 0.41, 0.30), 0.22),
           'track': (2.8, (0.55, 0.47, 0.32), 0.22), 'path': (1.6, (0.55, 0.47, 0.32), 0.2)}
for c in o.pod['ceste']:
    if c['v'] not in STILOVI: continue
    sirina, boja, eps = STILOVI[c['v']]
    dio = []
    g = zgusni([tuple(t) for t in c['t']], 2.0)
    for x, z in g + [(None, None)]:
        if x is not None and o.u_okviru(x, z, 0) and not na_mostu(x, z):
            dio.append((x, z)); continue
        if len(dio) > 1:
            o.zauzmi(dio, sirina / 2 + 1.2)
            kit.traka(put, [(a, -b, h_put(a, b) - o.ZR) for a, b in dio], sirina, eps, boja)
            if c['v'] == 'secondary':
                for n in range(0, len(dio) - 2, 5):
                    if math.hypot(dio[n][0] - KRUZNI[0], dio[n][1] - KRUZNI[1]) < 22: continue
                    kit.traka(put, [(a, -b, h_put(a, b) - o.ZR) for a, b in dio[n:n + 3]], 0.18, eps + 0.04, (0.72, 0.71, 0.66))
            for (ax, az), (bx, bz) in zip(dio[:-1], dio[1:]):
                if not kod_vode((ax + bx) / 2, (az + bz) / 2): continue
                L = math.hypot(bx - ax, bz - az); a = ugao(bx - ax, bz - az); h = h_put((ax + bx) / 2, (az + bz) / 2)
                kvad((ax + bx) / 2, (az + bz) / 2, h - 0.3, L + 0.2, sirina + 0.5, 0.5, a, (0.44, 0.43, 0.39))
                nx, nz = -(bz - az) / L, (bx - ax) / L
                for s_ in (-1, 1):
                    ox, oz = (ax + bx) / 2 + nx * s_ * (sirina / 2 + 0.15), (az + bz) / 2 + nz * s_ * (sirina / 2 + 0.15)
                    kvad(ox, oz, h + 1.15, L + 0.1, 0.1, 0.1, a, (0.30, 0.32, 0.34))
                    kvad(ax + nx * s_ * (sirina / 2 + 0.15), az + nz * s_ * (sirina / 2 + 0.15), h, 0.12, 0.12, 1.2, a, (0.30, 0.32, 0.34))
        dio = []

# --- Rimski (Ćemerlija) most: dva polukružna luka od lomljenog kamena (malo uvećan da se vidi na karti) -----------
KOR = tlo(*MOST)                                            # dno korita
L_M, SIR, RLUK, ODMAK = 13.4, 2.3, 1.6, 2.2
OSLONAC = KOR + 0.9
KAMENJE = [(0.33, 0.29, 0.21), (0.41, 0.36, 0.26), (0.26, 0.24, 0.18), (0.47, 0.42, 0.31), (0.36, 0.33, 0.25)]


def mp(t, w, h):
    """t duž mosta (jug +), w poprijeko (istok +)"""
    return o.P(MOST[0] + w, MOST[1] + t, h)


def vrh_mosta(t):
    return H_MOST + 0.3 + 0.55 * max(0.0, 1 - (2 * t / L_M) ** 2)


def luk(t):
    """visina svoda iznad tačke t ili None ako je tu zid"""
    for c in (-ODMAK, ODMAK):
        if abs(t - c) < RLUK: return OSLONAC + math.sqrt(RLUK ** 2 - (t - c) ** 2)
    return None


def kamen_boja(a, b):
    n = int(abs(math.sin(a * 12.9898 + b * 78.233) * 43758.5)) % len(KAMENJE)
    return KAMENJE[n] if b > 0 else mijesaj(KAMENJE[n], (0.12, 0.20, 0.07), 0.45)


t = -L_M / 2
while t < L_M / 2 - 1e-6:
    t1 = min(t + 0.2, L_M / 2); tm = (t + t1) / 2
    dno = luk(tm) or KOR - 0.8
    sloj = 0
    while KOR - 0.8 + sloj * 0.36 < vrh_mosta(tm):
        a, b = KOR - 0.8 + sloj * 0.36, KOR - 0.8 + (sloj + 1) * 0.36
        if b > dno:
            boja = kamen_boja(math.floor(tm / 0.55 + sloj * 0.5), sloj - 2)
            for w in (-SIR, SIR):
                m.poly([mp(t, w, max(a, dno)), mp(t1, w, max(a, dno)), mp(t1, w, min(b, vrh_mosta(t1))), mp(t, w, min(b, vrh_mosta(t)))], boja)
        sloj += 1
    m.poly([mp(t, -SIR, vrh_mosta(t)), mp(t1, -SIR, vrh_mosta(t1)), mp(t1, SIR, vrh_mosta(t1)), mp(t, SIR, vrh_mosta(t))], (0.27, 0.25, 0.20))
    for w in (-SIR + 0.22, SIR - 0.22):                      # nizak kameni rub
        boja = kamen_boja(math.floor(tm / 0.7), w)
        d_, g_ = [mp(t, w - 0.22, vrh_mosta(t)), mp(t1, w - 0.22, vrh_mosta(t1)), mp(t1, w + 0.22, vrh_mosta(t1)), mp(t, w + 0.22, vrh_mosta(t))], \
                 [mp(t, w - 0.22, vrh_mosta(t) + 0.34), mp(t1, w - 0.22, vrh_mosta(t1) + 0.34), mp(t1, w + 0.22, vrh_mosta(t1) + 0.34), mp(t, w + 0.22, vrh_mosta(t) + 0.34)]
        m.poly(g_, boja)
        m.poly([d_[0], d_[1], g_[1], g_[0]], boja); m.poly([d_[3], d_[2], g_[2], g_[3]], boja)
    t = t1
for c in (-ODMAK, ODMAK):                                    # svod, dovratnici i lučni kameni
    tacke = [(c - RLUK, KOR - 0.8)] + [(c - RLUK * math.cos(math.pi * i / 12), OSLONAC + RLUK * math.sin(math.pi * i / 12)) for i in range(13)] + [(c + RLUK, KOR - 0.8)]
    for (a, ha), (b, hb) in zip(tacke[:-1], tacke[1:]):
        m.poly([mp(a, -SIR, ha), mp(b, -SIR, hb), mp(b, SIR, hb), mp(a, SIR, ha)], (0.16, 0.14, 0.10))
    for i in range(11):
        a0, a1 = math.pi * i / 11 + 0.02, math.pi * (i + 1) / 11 - 0.02
        boja = (0.52, 0.47, 0.35) if i % 2 else (0.43, 0.38, 0.28)
        for w, s_ in ((-SIR - 0.09, 1), (SIR + 0.09, -1)):
            p = [mp(c - r * math.cos(u), w, OSLONAC + r * math.sin(u)) for r, u in ((RLUK, a0), (RLUK, a1), (RLUK + 0.45, a1), (RLUK + 0.45, a0))]
            q = [mp(c - r * math.cos(u), w + s_ * 0.12, OSLONAC + r * math.sin(u)) for r, u in ((RLUK, a0), (RLUK, a1), (RLUK + 0.45, a1), (RLUK + 0.45, a0))]
            m.poly(p, boja); m.poly([p[3], p[2], q[2], q[3]], boja); m.poly([p[0], p[1], q[1], q[0]], boja)
for s_ in (-1, 1):                                           # kratki kameni zidovi uz obale
    for k in range(7):
        w = SIR + 0.4 + k * 0.7
        for strana in (-1, 1):
            kvad(MOST[0] + strana * w, MOST[1] + s_ * (4.9 + 0.2 * k), KOR - 0.6, 0.75, 0.7, max(0.8, 2.9 - 0.32 * k) + R.uniform(-0.2, 0.2), R.uniform(-0.15, 0.15), kamen_boja(k, s_ + 3))
for a, b in (((MOST[0], MOST[1] - 6.5), (-4896.6, -6809.0)), ((MOST[0], MOST[1] + 6.5), (-4895.9, -6791.0))):
    kit.traka(put, [(x, -z, h_put(x, z) - o.ZR) for x, z in zgusni([a, b], 0.8)], 4.4, 0.3, (0.24, 0.24, 0.23))
o.zauzmi([(MOST[0] + a, MOST[1] + b) for a in range(-8, 9, 2) for b in range(-8, 9, 2)], 1.5)
put.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Majdan · asfalt', 0.85))

# --- kraj ----------------------------------------------------------------------------------------------
m.objekat(o.kolekcija('Majdan'), kit.mat_atribut('Majdan · zidovi', 0.85))
o.zavrsi()
