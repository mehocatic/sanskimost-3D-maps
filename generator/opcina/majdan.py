"""Detaljno ostrvo: Stari Majdan — Rimski (Ćemerlija) most preko Gračanice, džamija, hram Uspenja Presvete
Bogorodice, Trg Amira Žilića s Cvijetom sjećanja, škola, igrališta i okolina.

blender -b --python-exit-code 1 --python generator/opcina/majdan.py
Izgled prema Google Street Viewu (maj 2025), fotografijama (Google Maps, kozarac.eu, RTV USK) i satelitu; položaji,
ceste i potoci iz OSM-a; ostale kuće iz Microsoftovih tlocrta. Visine objekata su procjena s fotografija.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni, citaj, log, OVDJE
from zajedno import u_lokalno

o = Ostrvo('stari-majdan', 41)
R = o.R; X, Z = o.X, o.Z

HRAM = (-4914.5, -6836.8)
DZAMIJA = (-4809.0, -6871.5)
TRG = (-4815.0, -6839.0)                                   # paviljon Cvijeta sjećanja (OSM)
MOST = (-4896.4, -6800.0)
KRUZNI = (-4876.5, -6894.0)
PARK = [(-4871, -6857), (-4806, -6851), (-4803, -6840), (-4803, -6836), (-4842, -6828.5), (-4871, -6824.5)]
PORTA = [(-4940, -6869.5), (-4899, -6864.5), (-4899, -6822), (-4934, -6824)]      # porta hrama
DZ_DVOR = [(-4828, -6893), (-4797, -6893), (-4794, -6857), (-4826, -6864)]
SKOLA_DVOR = [(-4846, -6824), (-4801, -6829), (-4799, -6795), (-4844, -6790)]
BETON = [(-4791, -6759), (-4803, -6742), (-4772, -6720), (-4760, -6736)]
TERENF = [(-4646, -6681), (-4680, -6629), (-4767, -6686), (-4734, -6737)]
MEZARJA = [(-4887, -6676), (-4850.5, -7416.5)]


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
paleta = np.array([(0.37, 0.52, 0.18), (0.40, 0.55, 0.20), (0.43, 0.50, 0.20), (0.32, 0.49, 0.17), (0.36, 0.55, 0.20), (0.42, 0.47, 0.20)])
njive = np.zeros((o.ny, o.nx, 3))
for dx in (-0.5, 0.0, 0.5):                                  # više uzoraka po tački: ravne međe bez stepenica
    for dz in (-0.5, 0.0, 0.5):
        u_, v_ = (X + dx * o.S) * 0.94 + (Z + dz * o.S) * 0.34, (X + dx * o.S) * -0.34 + (Z + dz * o.S) * 0.94
        red = np.floor(v_ / 95.0)
        traka_ = np.floor((u_ + red * 41.0) / 23.0).astype(int)
        njive += paleta[np.abs((traka_ * 7 + red.astype(int) * 13) % len(paleta))]
parcele = (glatko((0.34 - suma_f) / 0.2) * glatko((0.11 - kuce_f) / 0.08))[..., None]
col[..., :3] = col[..., :3] * (1 - parcele) + njive / 9 * parcele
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


STAKLO, BIJELA = (0.045, 0.075, 0.10), (0.84, 0.82, 0.76)


def prozor(c, t, n, h0, sirina, visina, boja=STAKLO, lucni=True, okvir_=None):
    """prozor ili vrata na zidu: c tačka na zidu, t smjer zida, n prema van"""
    def p(u, h, d): return o.P(c[0] + t[0] * u + n[0] * d, c[1] + t[1] * u + n[1] * d, h)

    def oblik(w, v, dno, d):
        r = w / 2
        if not lucni: return [p(-r, dno, d), p(r, dno, d), p(r, dno + v, d), p(-r, dno + v, d)]
        return [p(-r, dno, d), p(r, dno, d)] + [p(r * math.cos(math.pi * i / 8), dno + v - r + r * math.sin(math.pi * i / 8), d) for i in range(9)]
    if okvir_: m.poly(oblik(sirina + 0.34, visina + 0.34, h0 - 0.17, 0.05), okvir_)
    m.poly(oblik(sirina, visina, h0, 0.09), boja)


def zgrada(c, u, duzina, sirina, h0, visina, zid=BIJELA, krov=(0.40, 0.10, 0.05), sljeme=2.6, cetverovodni=False,
           spratova=2, sokl=(0.20, 0.20, 0.21), prozor_boja=STAKLO, strehe=0.55):
    """kuća s prozorima na sve četiri strane; u je jedinični vektor dužine"""
    v = (-u[1], u[0]); a, b = duzina / 2, sirina / 2
    def xz(s, w): return c[0] + u[0] * s + v[0] * w, c[1] + u[1] * s + v[1] * w
    def p(s, w, h): return o.P(*xz(s, w), h)
    ugl = [(-a, -b), (a, -b), (a, b), (-a, b)]
    for i in range(4):
        (s0, w0), (s1, w1) = ugl[i], ugl[(i + 1) % 4]
        m.poly([p(s0, w0, h0 - 0.5), p(s1, w1, h0 - 0.5), p(s1, w1, h0 + visina), p(s0, w0, h0 + visina)], zid)
        m.poly([p(s0 * 1.006, w0 * 1.006, h0 - 0.5), p(s1 * 1.006, w1 * 1.006, h0 - 0.5), p(s1 * 1.006, w1 * 1.006, h0 + 0.6), p(s0 * 1.006, w0 * 1.006, h0 + 0.6)], sokl)
        L = math.hypot(s1 - s0, w1 - w0); k = max(1, int(L // 3.0))
        n_lok = ((w1 - w0) / L, -(s1 - s0) / L)
        n = (u[0] * n_lok[0] + v[0] * n_lok[1], u[1] * n_lok[0] + v[1] * n_lok[1])
        t = (u[0] * (s1 - s0) / L + v[0] * (w1 - w0) / L, u[1] * (s1 - s0) / L + v[1] * (w1 - w0) / L)
        for j in range(k):
            f = (j + 0.5) / k
            tacka = xz(s0 + (s1 - s0) * f, w0 + (w1 - w0) * f)
            for e in range(spratova):
                prozor(tacka, t, n, h0 + 1.05 + e * (visina / spratova), 1.15, 1.35, prozor_boja, False, mijesaj(zid, (0.25, 0.2, 0.15), 0.35))
    e, f = a + strehe, b + strehe
    vrh = h0 + visina
    s_ = max(0.0, a - b) if cetverovodni else e
    m.poly([p(-e, -f, vrh), p(e, -f, vrh), p(s_, 0, vrh + sljeme), p(-s_, 0, vrh + sljeme)], krov)
    m.poly([p(e, f, vrh), p(-e, f, vrh), p(-s_, 0, vrh + sljeme), p(s_, 0, vrh + sljeme)], mijesaj(krov, (0, 0, 0), 0.08))
    for z_, znak in ((e, 1), (-e, -1)):
        if cetverovodni: m.poly([p(z_, -f * znak, vrh), p(z_, f * znak, vrh), p(s_ * znak, 0, vrh + sljeme)], mijesaj(krov, (0, 0, 0), 0.14))
        else: m.poly([p(a * znak, -b, vrh), p(a * znak, b, vrh), p(a * znak, 0, vrh + sljeme * b / f)], zid)
    kvad(*xz(a * 0.35, b * 0.3), vrh + sljeme * 0.45, 0.6, 0.6, sljeme * 0.85, ugao(*u), (0.30, 0.09, 0.05))


def ograda(linija, razmak=2.4, visina=1.35, stub=(0.07, 0.07, 0.08), zidic=(0.42, 0.41, 0.37), gustina=0.34, h_fn=None):
    """niski betonski zidić s metalnom ogradom"""
    h_fn = h_fn or h_put
    g = zgusni(linija, razmak)
    for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
        L = math.hypot(bx - ax, bz - az); a = ugao(bx - ax, bz - az); cx, cz = (ax + bx) / 2, (az + bz) / 2; h = h_fn(cx, cz)
        if zidic: kvad(cx, cz, h - 0.3, L, 0.28, 0.75, a, zidic)
        kvad(ax, az, h, 0.11, 0.11, visina + 0.12, a, stub)
        for visina_ in (0.62, visina - 0.08): kvad(cx, cz, h + visina_, L, 0.06, 0.07, a, stub)
        for k in range(1, int(L / gustina)):
            f = k * gustina / L; kvad(ax + (bx - ax) * f, az + (bz - az) * f, h + 0.45, 0.045, 0.045, visina - 0.5, a, stub)


def ravna(poli, boja, eps=0.14, mreza=None, h_fn=None):
    """popločana površina ravnih ivica koja prati teren"""
    mm = mreza or m; h_fn = h_fn or (lambda x, z: o.h_at(x, z) + o.ZR)

    def trokut(a, b, c, dubina=0):
        stranice = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]
        if max(stranice) > 2.0 and dubina < 14:
            i = stranice.index(max(stranice))
            p, q, r = (a, b, c) if i == 0 else ((b, c, a) if i == 1 else (c, a, b))
            s = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            trokut(p, s, r, dubina + 1); trokut(s, q, r, dubina + 1); return
        mm.poly([o.P(x, z, h_fn(x, z) + eps) for x, z in (a, b, c)], boja)
    for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in poli]]):
        trokut(*[poli[i] for i in tri])


o.teren(col)
import voda_ostrva                                                         # 16.12.2026.: potok kao u oštrom sloju (svijetlo plav, pruge toka)
voda_ostrva.traka(o.kolekcija('Voda'), 'Voda', vode, 4.4, 0.4)
for v in vode: o.zauzmi(v, 4.0)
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

# --- hram Uspenja Presvete Bogorodice: brod, apsida na istoku, zvonik na zapadu --------------------------------
ZH, KH, SH = (0.85, 0.83, 0.77), (0.085, 0.09, 0.105), (0.17, 0.17, 0.18)
HZ = h_put(*HRAM) + 0.1
ZAP, IST, SJ, JUG = -4924.4, -4908.4, -6842.0, -6831.8
CZ = (SJ + JUG) / 2


def hp(x, z, h):
    return o.P(x, z, HZ + h)


def zid_(a, b, h0, h1, boja):
    m.poly([hp(*a, h0), hp(*b, h0), hp(*b, h1), hp(*a, h1)], boja)


for a, b in (((ZAP, SJ), (IST, SJ)), ((IST, SJ), (IST, JUG)), ((IST, JUG), (ZAP, JUG)), ((ZAP, JUG), (ZAP, SJ))):
    zid_(a, b, -0.4, 6.2, ZH)
kvad((ZAP + IST) / 2, CZ, HZ - 0.4, IST - ZAP + 0.14, JUG - SJ + 0.14, 1.35, 0.0, SH)
kvad((ZAP + IST) / 2, CZ, HZ + 6.1, IST - ZAP + 0.5, JUG - SJ + 0.5, 0.22, 0.0, ZH)
for x_ in (ZAP, IST):                                        # zabati
    m.poly([hp(x_, SJ, 6.2), hp(x_, JUG, 6.2), hp(x_, CZ, 9.3)], ZH)
for z_, s_ in ((SJ - 0.45, 1), (JUG + 0.45, -1)):             # dvovodni krov od sivog crijepa
    m.poly([hp(ZAP - 0.35, z_, 6.2), hp(IST + 0.35, z_, 6.2), hp(IST + 0.35, CZ, 9.45), hp(ZAP - 0.35, CZ, 9.45)], KH if s_ > 0 else mijesaj(KH, (0.2, 0.2, 0.22), 0.3))
for k in range(12):                                          # polukružna apsida s polustožastim krovom
    u0, u1 = -math.pi / 2 + math.pi * k / 12, -math.pi / 2 + math.pi * (k + 1) / 12
    a, b = [(IST + 3.5 * math.cos(u), CZ + 3.5 * math.sin(u)) for u in (u0, u1)]
    zid_(a, b, -0.4, 5.3, ZH)
    a2, b2 = [(IST + 3.56 * math.cos(u), CZ + 3.56 * math.sin(u)) for u in (u0, u1)]
    zid_(a2, b2, -0.4, 0.95, SH)
    a3, b3 = [(IST + 3.95 * math.cos(u), CZ + 3.95 * math.sin(u)) for u in (u0, u1)]
    m.poly([hp(*a3, 5.25), hp(*b3, 5.25), hp(IST, CZ, 7.3)], KH)
    if k in (1, 5, 6, 10):
        uu = (u0 + u1) / 2
        if k != 6: prozor((IST + 3.5 * math.cos(uu if k != 5 else 0), CZ + 3.5 * math.sin(uu if k != 5 else 0)),
                          (-math.sin(uu if k != 5 else 0), math.cos(uu if k != 5 else 0)), (math.cos(uu if k != 5 else 0), math.sin(uu if k != 5 else 0)),
                          HZ + 2.0, 0.7, 2.0, okvir_=(0.62, 0.60, 0.54))
for z_, n in ((SJ, (0, -1)), (JUG, (0, 1))):                  # lučni prozori i vrata na sredini bočnih strana
    for x_ in (-4911.0, -4913.7, -4919.2, -4922.0):
        prozor((x_, z_), (1, 0), n, HZ + 1.9, 0.8, 2.3, okvir_=(0.62, 0.60, 0.54))
    prozor((-4916.4, z_), (1, 0), n, HZ + 0.05, 1.7, 3.9, (0.07, 0.035, 0.02), okvir_=(0.55, 0.53, 0.47))
    kvad(-4916.4, z_ + n[1] * 0.5, HZ - 0.3, 2.6, 0.9, 0.45, 0.0, (0.45, 0.43, 0.38))
prozor((ZAP, CZ), (0, 1), (-1, 0), HZ + 0.05, 1.9, 3.8, (0.07, 0.035, 0.02), okvir_=(0.55, 0.53, 0.47))
prozor((ZAP, CZ), (0, 1), (-1, 0), HZ + 4.6, 0.9, 1.4, okvir_=(0.62, 0.60, 0.54))
ZV = (ZAP + 3.4, CZ)                                          # zvonik: četvrtasta baza, osmougao, kapa i krst
kvad(*ZV, HZ + 6.0, 4.6, 4.6, 4.7, 0.0, ZH)
kvad(*ZV, HZ + 10.7, 5.1, 5.1, 0.35, 0.0, (0.62, 0.60, 0.54))
valjak(ZV, 2.2, 2.2, HZ + 11.0, HZ + 16.2, ZH, 8, True, math.pi / 8)
valjak(ZV, 2.5, 2.5, HZ + 16.2, HZ + 16.6, (0.62, 0.60, 0.54), 8, True, math.pi / 8)
for k in range(8):
    u = math.tau * k / 8; n = (math.cos(u), math.sin(u)); t_ = (-n[1], n[0]); r = 2.2 * math.cos(math.pi / 8)
    c = (ZV[0] + n[0] * r, ZV[1] + n[1] * r)
    if k % 2 == 0: prozor(c, t_, n, HZ + 12.2, 0.75, 3.0, (0.03, 0.04, 0.05), okvir_=(0.62, 0.60, 0.54))
    else:
        for h_ in (12.3, 13.5, 14.7): prozor(c, t_, n, HZ + h_, 0.55, 0.55, (0.04, 0.05, 0.06), okvir_=(0.62, 0.60, 0.54))
kupola(ZV, 2.25, HZ + 16.6, 1.9, (KH, (0.12, 0.125, 0.14)), 16, 5)
valjak(ZV, 0.35, 0.3, HZ + 18.4, HZ + 19.1, KH, 8)
kvad(*ZV, HZ + 19.1, 0.14, 0.14, 1.5, 0.0, (0.40, 0.30, 0.07))
kvad(*ZV, HZ + 20.0, 0.12, 0.8, 0.14, 0.0, (0.40, 0.30, 0.07))

# parohijska kuća: bijela, crveni crijep, sivi sokl
zgrada((-4923.9, -6857.6), (0.923, 0.385), 12.2, 7.6, h_put(-4923.9, -6857.6), 3.9, krov=(0.36, 0.09, 0.04), sljeme=2.9, spratova=1)
for s_ in (-1, 1):                                           # potkrovni prozori na zabatima
    c = (-4923.9 + 0.923 * 6.1 * s_, -6857.6 + 0.385 * 6.1 * s_)
    prozor(c, (-0.385, 0.923), (0.923 * s_, 0.385 * s_), h_put(-4923.9, -6857.6) + 4.2, 0.9, 1.1, STAKLO, False, (0.62, 0.60, 0.54))

# porta: šljunak od kapije do vrata, žičana ograda na zidiću i dva stuba kapije
ravna([(-4899.2, -6851.5), (-4907, -6850.5), (-4912, -6847), (-4923, -6846), (-4923, -6842.1), (-4906, -6842.1), (-4899.2, -6845.5)], (0.42, 0.39, 0.32))
ograda([(-4938, -6870.0), (-4907, -6866.0), (-4899.2, -6864.6), (-4899.0, -6852.0)])
ograda([(-4899.0, -6845.0), (-4899.0, -6822.5), (-4916, -6821.0), (-4933, -6826.0)])
ograda([(-4933, -6826.0), (-4936, -6848), (-4938, -6870.0)])
for z_ in (-6852.0, -6845.0):
    kvad(-4899.0, z_, h_put(-4899.0, z_) - 0.3, 0.7, 0.7, 2.4, 0.0, BIJELA)
    kvad(-4899.0, z_, h_put(-4899.0, z_) + 2.1, 0.9, 0.9, 0.18, 0.0, SH)
o.zauzmi([(x, z) for x in range(-4938, -4898, 3) for z in range(-6868, -6822, 3) if u_poligonu(x, z, PORTA)], 2.5)

# --- džamija: bijela silikatna cigla, zelene prozorske trake, kupola, trijem s tri male kupole, munara s dvije šerefe --
U, V = (0.51, 0.86), (-0.86, 0.51)                           # prema kibli (JJI) i okomito (ZJZ)
CIGLA, FUGA, ZELENA, KUPOLA, RUB = (0.76, 0.74, 0.67), (0.55, 0.54, 0.49), (0.30, 0.48, 0.27), (0.27, 0.30, 0.32), (0.05, 0.07, 0.07)
D0 = h_put(*DZAMIJA) + 0.15
ANG_D = ugao(*U)


def ml(a, b):
    return DZAMIJA[0] + U[0] * a + V[0] * b, DZAMIJA[1] + U[1] * a + V[1] * b


def blok(a0, a1, b0, b1, h0, h1, boja):
    kvad(*ml((a0 + a1) / 2, (b0 + b1) / 2), D0 + h0, a1 - a0, b1 - b0, h1 - h0, ANG_D, boja)


blok(-7, 7, -7, 7, -0.4, 8.6, CIGLA)
for h_ in np.arange(0.9, 8.4, 0.55): blok(-7.015, 7.015, -7.015, 7.015, h_, h_ + 0.05, FUGA)
blok(-7.08, 7.08, -7.08, 7.08, -0.4, 0.7, (0.34, 0.42, 0.30))
blok(-7.35, 7.35, -7.35, 7.35, 8.55, 9.0, BIJELA)
blok(-7.0, 7.0, -7.0, 7.0, 9.0, 9.15, (0.33, 0.34, 0.34))
for a in (-7, 7):
    for b in (-7, 7): blok(a - 0.35, a + 0.35, b - 0.35, b + 0.35, -0.4, 8.7, BIJELA)
for b in (-3.8, 0.0, 3.8):                                    # kibla uz cestu: tri visoke zelene trake
    prozor(ml(7.02, b), V, U, D0 + 1.3, 1.5, 6.4, ZELENA, False)
    prozor(ml(7.07, b), V, U, D0 + 1.7, 0.75, 5.6, STAKLO, True)
for s_ in (-1, 1):                                            # bočne strane: srednja traka s dva prozora
    n = (V[0] * s_, V[1] * s_)
    prozor(ml(0, 7.02 * s_), U, n, D0 + 0.9, 2.3, 7.2, ZELENA, False)
    prozor(ml(0, 7.07 * s_), U, n, D0 + 1.4, 1.2, 2.6, STAKLO, False, BIJELA)
    prozor(ml(0, 7.07 * s_), U, n, D0 + 4.8, 1.2, 2.9, STAKLO, True, BIJELA)
    for a in (-4.6, 4.6): prozor(ml(a, 7.03 * s_), U, n, D0 + 5.4, 0.8, 1.7, STAKLO, True, BIJELA)
valjak(DZAMIJA, 5.9, 5.9, D0 + 9.0, D0 + 10.9, BIJELA, 12, True, ANG_D)
for k in range(12):
    u = math.tau * (k + 0.5) / 12 - ANG_D; n = (math.cos(u), math.sin(u)); r = 5.9 * math.cos(math.pi / 12)
    prozor((DZAMIJA[0] + n[0] * r, DZAMIJA[1] + n[1] * r), (-n[1], n[0]), n, D0 + 9.35, 0.8, 1.25)
valjak(DZAMIJA, 6.15, 6.05, D0 + 10.9, D0 + 11.25, RUB, 24)
kupola(DZAMIJA, 5.75, D0 + 11.25, 3.9, (KUPOLA, (0.30, 0.33, 0.35)), 24, 7)
kvad(*DZAMIJA, D0 + 15.0, 0.18, 0.18, 1.6, 0.0, (0.45, 0.35, 0.07))
valjak(DZAMIJA, 0.3, 0.3, D0 + 15.5, D0 + 15.9, (0.45, 0.35, 0.07), 8)
# ulazni trijem sa sjeverozapada
blok(-11.8, -7.0, -6.6, 6.6, -0.4, 4.9, CIGLA)
blok(-12.1, -6.9, -6.9, 6.9, 4.9, 5.25, BIJELA)
for b in (-4.4, 0.0, 4.4):
    kupola(ml(-9.4, b), 1.85, D0 + 5.25, 1.5, (KUPOLA, (0.30, 0.33, 0.35)), 14, 4)
    prozor(ml(-11.82, b), V, (-U[0], -U[1]), D0 + 0.1, 2.2 if b == 0 else 1.9, 3.9, (0.10, 0.07, 0.04) if b == 0 else STAKLO, True, ZELENA)
for s_ in (-1, 1): prozor(ml(-9.4, 6.62 * s_), U, (V[0] * s_, V[1] * s_), D0 + 0.9, 1.6, 3.0, STAKLO, True, ZELENA)
zgrada(ml(-15.8, 0.8), V, 13.0, 7.4, D0, 5.2, krov=(0.075, 0.08, 0.09), sljeme=2.4)      # dozidani dio iza trijema
# munara
MUN = ml(5.0, 8.8)
valjak(MUN, 1.6, 1.55, D0 - 0.4, D0 + 6.4, BIJELA, 8, True, ANG_D)
for k in range(8):
    u = math.tau * (k + 0.5) / 8 - ANG_D; n = (math.cos(u), math.sin(u)); r = 1.57 * math.cos(math.pi / 8)
    prozor((MUN[0] + n[0] * r, MUN[1] + n[1] * r), (-n[1], n[0]), n, D0 + 1.0, 0.72, 4.4, ZELENA if k % 2 else (0.12, 0.16, 0.14))
valjak(MUN, 1.85, 1.85, D0 + 6.4, D0 + 6.8, BIJELA, 8, True, ANG_D)
valjak(MUN, 1.3, 1.3, D0 + 6.8, D0 + 9.2, BIJELA, 8, True, ANG_D)
valjak(MUN, 1.08, 0.9, D0 + 9.2, D0 + 33.6, (0.86, 0.85, 0.80), 14)
for h_ in (22.0, 28.0):                                       # dvije šerefe
    valjak(MUN, 0.98, 1.85, D0 + h_ - 1.3, D0 + h_, BIJELA, 16, False)
    valjak(MUN, 1.85, 1.85, D0 + h_, D0 + h_ + 0.25, (0.70, 0.69, 0.63), 16)
    for k in range(16):
        u = math.tau * k / 16
        kvad(MUN[0] + 1.72 * math.cos(u), MUN[1] + 1.72 * math.sin(u), D0 + h_ + 0.25, 0.14, 0.14, 0.85, -u, BIJELA)
    valjak(MUN, 1.82, 1.82, D0 + h_ + 1.1, D0 + h_ + 1.25, BIJELA, 16, False)
    prozor((MUN[0] + U[0] * 0.97, MUN[1] + U[1] * 0.97), V, U, D0 + h_ + 0.3, 0.55, 1.6, (0.05, 0.06, 0.05))
valjak(MUN, 1.15, 1.15, D0 + 33.4, D0 + 33.8, (0.45, 0.55, 0.40), 14)
valjak(MUN, 1.05, 0.05, D0 + 33.8, D0 + 40.0, (0.02, 0.025, 0.03), 14, False)
kvad(*MUN, D0 + 39.6, 0.1, 0.1, 1.2, 0.0, (0.45, 0.35, 0.07))
# dvorište, pločnik, bijela ukrasna ograda uz cestu i šadrvan
ravna([(-4829, -6866.5), (-4806, -6860.0), (-4796.5, -6857.0), (-4798, -6874), (-4806, -6884), (-4820, -6883), (-4826, -6877)], (0.46, 0.45, 0.41), 0.12)
ravna([(-4833, -6866.6), (-4805.8, -6858.8), (-4786, -6853), (-4786.5, -6851.6), (-4806, -6857.2), (-4833.5, -6865.2)], (0.55, 0.54, 0.50), 0.36)
BOG = [(-4831, -6867.3), (-4806, -6860.0), (-4797, -6857.3)]
ograda(BOG, 1.6, 1.25, (0.86, 0.85, 0.80), (0.72, 0.71, 0.66), 0.27)
for ax, az in zgusni(BOG, 1.6):
    prozor((ax + 0.8 * 0.96, az + 0.8 * 0.28), (0.96, 0.28), (-0.28, 0.96), h_put(ax, az) + 0.62, 0.55, 0.55, (0.88, 0.87, 0.83))
SAD = (-4821.5, -6869.5)
valjak(SAD, 1.4, 1.4, D0 - 0.2, D0 + 0.55, BIJELA, 12)
valjak(SAD, 1.2, 1.2, D0 + 0.55, D0 + 0.6, (0.10, 0.28, 0.32), 12)
valjak(SAD, 0.22, 0.18, D0 + 0.5, D0 + 2.0, BIJELA, 8)
valjak(SAD, 0.18, 0.75, D0 + 1.45, D0 + 1.7, BIJELA, 12)
valjak(SAD, 0.12, 0.4, D0 + 2.0, D0 + 2.18, BIJELA, 10)
o.zauzmi([ml(a, b) for a in range(-20, 11, 3) for b in range(-10, 12, 3)], 2.5)

# --- Trg Amira Žilića: Cvijet sjećanja (vijenac na osam stubova sa zvjezdastom rešetkom), jarboli, klupe -----------
T0 = h_put(*TRG) + 0.2
BIJ_S, SIVA_S = (0.80, 0.80, 0.78), (0.52, 0.53, 0.52)


def okolo(r, u, c=TRG):
    return c[0] + r * math.cos(u), c[1] + r * math.sin(u)


def greda(a, b, h, sirina, debljina, boja):
    kvad((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h, math.dist(a, b), sirina, debljina, ugao(b[0] - a[0], b[1] - a[1]), boja)


ravna([okolo(5.8, math.tau * i / 24) for i in range(24)], (0.56, 0.53, 0.46), 0.17)
ravna([(-4833, -6839.9), (-4820, -6839.9), (-4820, -6838.1), (-4833, -6838.1)], (0.56, 0.53, 0.46), 0.15)
ravna([(-4810, -6839.9), (-4802.5, -6839.9), (-4802.5, -6838.1), (-4810, -6838.1)], (0.56, 0.53, 0.46), 0.15)
for k in range(8):
    x, z = okolo(3.9, math.tau * (k + 0.5) / 8)
    valjak((x, z), 0.28, 0.28, T0 - 0.1, T0 + 0.3, SIVA_S, 8)
    valjak((x, z), 0.15, 0.14, T0 + 0.3, T0 + 4.5, BIJ_S, 8)
for k in range(32):                                           # vijenac
    u0, u1 = math.tau * k / 32, math.tau * (k + 1) / 32
    d_ = [okolo(4.45, u0), okolo(4.45, u1), okolo(3.45, u1), okolo(3.45, u0)]
    dolje, gore = [o.P(*p, T0 + 4.5) for p in d_], [o.P(*p, T0 + 4.95) for p in d_]
    m.poly(gore, BIJ_S); m.poly(dolje[::-1], SIVA_S)
    for i in (0, 2): m.poly([dolje[i], dolje[i + 1], gore[i + 1], gore[i]], BIJ_S)
for k in range(8):                                            # latice: zvjezdasta rešetka
    greda(okolo(3.6, math.tau * k / 8), okolo(3.6, math.tau * (k + 3) / 8), T0 + 4.62 + 0.015 * k, 0.22, 0.16, SIVA_S)
for k in range(16):
    greda(okolo(1.55, math.tau * k / 16), okolo(1.55, math.tau * (k + 1) / 16), T0 + 4.7, 0.16, 0.14, BIJ_S)
kvad(*TRG, T0, 3.6, 0.9, 1.25, 0.12, (0.52, 0.47, 0.37))      # spomen-zid s pločama
kvad(*TRG, T0 + 1.25, 3.8, 1.05, 0.16, 0.12, (0.66, 0.63, 0.55))
for s_ in (-0.47, 0.47):
    kvad(TRG[0] + 0.12 * s_, TRG[1] + s_, T0 + 0.3, 2.8, 0.06, 0.75, 0.12, (0.06, 0.06, 0.065))
for dx, boja in ((-1.2, (0.60, 0.05, 0.04)), (0.0, (0.75, 0.73, 0.66)), (1.2, (0.05, 0.30, 0.08))):      # cvijeće
    for s_ in (-1.0, 1.0): valjak((TRG[0] + dx, TRG[1] + s_), 0.3, 0.2, T0, T0 + 0.3, boja, 8)


def zastava(x, z, bih):
    h = h_put(x, z) + 0.2
    valjak((x, z), 0.11, 0.07, h, h + 8.6, (0.55, 0.56, 0.55), 8)
    def p(u, v): return o.P(x + 0.1 + u, z + 0.14 * math.sin(u * 2.6), h + v)
    podloga = (0.02, 0.05, 0.30) if bih else (0.82, 0.82, 0.78)
    for i in range(6):
        a, b = i * 0.35, (i + 1) * 0.35
        m.poly([p(a, 7.1), p(b, 7.1), p(b, 8.5), p(a, 8.5)], podloga)
    for d in (-0.03, 0.03):
        if bih: m.poly([(q[0], q[1] + d, q[2]) for q in (p(0.55, 8.48), p(1.7, 8.48), p(1.7, 7.12))], (0.85, 0.65, 0.03))
        else: m.poly([(q[0], q[1] + d, q[2]) for q in (p(0.65, 8.25), p(1.45, 8.25), p(1.45, 7.7), p(1.05, 7.35), p(0.65, 7.7))], (0.03, 0.12, 0.30))


zastava(-4809.8, -6842.8, True)
zastava(-4820.4, -6834.6, False)
for x, z in ((-4826.0, -6832.0), (-4827.0, -6848.0), (-4808.5, -6847.0), (-4807.0, -6834.5)):      # klupe okrenute spomeniku
    a = ugao(TRG[0] - x, TRG[1] - z) + math.pi / 2; h = h_put(x, z) + 0.2
    n = ((TRG[0] - x) / math.dist(TRG, (x, z)), (TRG[1] - z) / math.dist(TRG, (x, z)))
    kvad(x, z, h + 0.42, 2.0, 0.55, 0.12, a, (0.35, 0.17, 0.06))
    kvad(x - n[0] * 0.3, z - n[1] * 0.3, h + 0.6, 2.0, 0.1, 0.55, a, (0.35, 0.17, 0.06))
    for s_ in (-0.8, 0.8): kvad(x + math.cos(a) * s_, z - math.sin(a) * s_, h, 0.1, 0.5, 0.45, a, (0.05, 0.05, 0.05))
# Hajr česma: kameni zid s koritom
HC = (-4863.0, -6843.0); h = h_put(*HC) + 0.1
kvad(*HC, h, 0.6, 2.2, 1.9, 0.0, (0.55, 0.50, 0.40))
kvad(HC[0], HC[1], h + 1.9, 0.8, 2.4, 0.2, 0.0, (0.66, 0.62, 0.52))
kvad(HC[0] + 0.32, HC[1], h + 1.0, 0.08, 0.9, 0.55, 0.0, (0.80, 0.78, 0.70))
kvad(HC[0] + 0.75, HC[1], h, 0.85, 1.7, 0.45, 0.0, (0.50, 0.46, 0.37))
kvad(HC[0] + 0.75, HC[1], h + 0.45, 0.6, 1.45, 0.03, 0.0, (0.10, 0.28, 0.32))
ravna([(-4865, -6846), (-4859.5, -6846), (-4859.5, -6840), (-4865, -6840)], (0.50, 0.47, 0.40), 0.1)
# živica od tuja uz cestu
ZIVICA = [(-4866.0, -6857.9), (-4850.0, -6856.4), (-4834.0, -6857.8), (-4821.0, -6854.2), (-4807.5, -6850.2)]
for x, z in zgusni(ZIVICA, 1.05):
    if math.hypot(x + 4843, z + 6857) < 1.8: continue          # prolaz
    h = h_put(x, z); v = R.uniform(1.25, 1.8)
    valjak((x, z), 0.52, 0.34, h, h + v * 0.55, (0.055, 0.17, 0.04), 7, False)
    valjak((x, z), 0.34, 0.03, h + v * 0.55, h + v, (0.07, 0.21, 0.05), 7, False)
o.zauzmi([(x, z) for x in range(-4871, -4801, 3) for z in range(-6858, -6824, 3) if u_poligonu(x, z, PARK)], 2.0)
LIPE = [(-4857, -6850), (-4846, -6851), (-4837, -6851.5), (-4855, -6832), (-4843, -6833), (-4800.5, -6845), (-4868, -6831), (-4857, -6827.5), (-4836, -6844)]
for x, z in LIPE: o.sadi('listopadno', x, z, R.uniform(0.85, 1.15))

# --- bijela dvospratnica uz trg (škola i mjesna zajednica): balkon nad ulazom, zastava -------------------------------
SK_U, SK_V = (0.991, -0.129), (0.129, 0.991)
SK = (-4822.0, -6814.1)
S0 = h_put(*SK) + 0.1
zgrada(SK, SK_U, 36.4, 12.8, S0, 6.6, krov=(0.25, 0.075, 0.045), sljeme=2.8, cetverovodni=True)
zgrada((-4832.6, -6803.6), SK_V, 13.0, 12.4, S0, 6.55, krov=(0.25, 0.075, 0.045), sljeme=2.75, cetverovodni=True)
fx, fz = SK[0] - SK_V[0] * 6.4, SK[1] - SK_V[1] * 6.4         # sredina sjevernog pročelja
sj = (-SK_V[0], -SK_V[1])
kvad(fx + sj[0] * 0.7, fz + sj[1] * 0.7, S0 + 3.2, 8.4, 1.4, 0.22, ugao(*SK_U), (0.66, 0.65, 0.60))
ograda([(fx - SK_U[0] * 4.1 + sj[0] * 1.35, fz - SK_U[1] * 4.1 + sj[1] * 1.35), (fx + SK_U[0] * 4.1 + sj[0] * 1.35, fz + SK_U[1] * 4.1 + sj[1] * 1.35)],
       2.0, 0.95, (0.16, 0.16, 0.17), None, 0.3, lambda x, z: S0 + 3.0)
for s_ in (-3.9, 3.9): kvad(fx + SK_U[0] * s_ + sj[0] * 1.25, fz + SK_U[1] * s_ + sj[1] * 1.25, S0, 0.24, 0.24, 3.2, ugao(*SK_U), (0.72, 0.71, 0.66))
prozor((fx + sj[0] * 0.04, fz + sj[1] * 0.04), SK_U, sj, S0 + 0.05, 2.4, 2.7, (0.06, 0.05, 0.04), False, (0.45, 0.44, 0.40))
zastava(fx - SK_U[0] * 6.5 + sj[0] * 3.0, fz - SK_U[1] * 6.5 + sj[1] * 3.0, True)
ravna([(-4842, -6819.5), (-4804, -6824.4), (-4803.2, -6831.0), (-4842, -6823.8)], (0.44, 0.43, 0.39), 0.12)
# klupske kućice kod igrališta
zgrada((-4789.5, -6801.5), (0.94, 0.34), 21.0, 10.5, h_put(-4789.5, -6801.5), 3.6, zid=(0.78, 0.74, 0.62), krov=(0.42, 0.10, 0.05), sljeme=2.4, spratova=1)
zgrada((-4810.0, -6782.0), (0.995, -0.1), 19.0, 13.0, h_put(-4810.0, -6782.0), 3.8, krov=(0.45, 0.11, 0.05), sljeme=2.6, spratova=1, cetverovodni=True)

# --- ugao kod hrama: bijeli dio s četverovodnim krovom i nedovršeni dio od opeke s natpisom ---------------------------
zgrada((-4882.4, -6851.0), (1.0, 0.0), 12.4, 11.4, h_put(-4882.4, -6851.0), 6.6, krov=(0.15, 0.12, 0.10), sljeme=2.5, cetverovodni=True)
zgrada((-4883.6, -6838.0), (0.0, 1.0), 14.4, 10.2, h_put(-4883.6, -6838.0), 6.0, zid=(0.50, 0.17, 0.08), krov=(0.24, 0.08, 0.05), sljeme=2.6,
       sokl=(0.40, 0.36, 0.30), prozor_boja=(0.04, 0.03, 0.025))
kvad(-4878.4, -6838.0, h_put(-4878.4, -6838.0) + 3.0, 0.14, 9.0, 0.75, 0.0, (0.80, 0.76, 0.66))
for k in range(7): kvad(-4878.3, -6841.4 + k * 1.15, h_put(-4878.4, -6838.0) + 3.15, 0.1, 0.7, 0.45, 0.0, (0.55, 0.05, 0.03))
# poslovne zgrade uz kružni tok, sjeverno od R404
zgrada((-4857.3, -6888.5), (0.372, -0.928), 24.0, 9.6, h_put(-4857.3, -6888.5), 6.0, zid=(0.80, 0.76, 0.64), krov=(0.30, 0.08, 0.04), sljeme=2.5)
zgrada((-4844.5, -6879.4), (0.364, -0.931), 15.0, 11.6, h_put(-4844.5, -6879.4), 6.2, zid=(0.82, 0.81, 0.76), krov=(0.14, 0.13, 0.13), sljeme=2.4, cetverovodni=True)
POSEBNE = [(-4923.9, -6857.6), (-4882.4, -6851.0), (-4883.6, -6838.0), (-4857.3, -6888.5), (-4844.5, -6879.4), (-4822.0, -6814.1),
           (-4832.6, -6803.6), (-4789.5, -6801.5), (-4810.0, -6782.0), (-4916.4, -6837.0), (-4809.0, -6871.5)]
for c in POSEBNE:
    o.zauzmi([(c[0] + a, c[1] + b) for a in range(-9, 10, 3) for b in range(-9, 10, 3)], 2.0)

# --- kružni tok, razdjelna ostrva i pješački prelazi ------------------------------------------------------------
OSTRVA = [[(-4873, -6906), (-4880, -6905), (-4884, -6893), (-4882, -6886), (-4876, -6886), (-4873, -6888), (-4869, -6899), (-4871, -6905)],
          [(-4877, -6875), (-4885, -6876), (-4888, -6872), (-4883, -6871), (-4878, -6870), (-4876, -6872)],
          [(-4864, -6869), (-4868, -6869), (-4865, -6868), (-4849.5, -6864), (-4849, -6865)]]
for poli in OSTRVA:
    ravna(poli, (0.27, 0.44, 0.13), 0.5, h_fn=h_put)
    for a, b in zip(poli, poli[1:] + poli[:1]):
        greda(a, b, h_put((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 0.32, 0.55, (0.62, 0.61, 0.56))
for x, z, boja in ((-4877, -6896, (0.55, 0.05, 0.04)), (-4874, -6900, (0.80, 0.60, 0.04)), (-4879, -6891, (0.80, 0.78, 0.72))):
    valjak((x, z), 1.1, 0.7, h_put(x, z) + 0.45, h_put(x, z) + 0.8, boja, 10)


def znak(x, z, boja, r=0.45):
    h = h_put(x, z) + 0.3
    kvad(x, z, h, 0.09, 0.09, 2.2, 0.0, (0.40, 0.41, 0.42))
    for u in (0.0, math.pi / 2):
        prozor((x, z), (math.cos(u), math.sin(u)), (-math.sin(u), math.cos(u)), h + 2.0, r * 2, r * 2, boja, True)


for x, z in ((-4894.5, -6862.5), (-4861.0, -6911.0), (-4858.0, -6866.5)): znak(x, z, (0.02, 0.09, 0.45))
znak(-4898.8, -6873.5, (0.55, 0.02, 0.02))


def zebra(lat, lon):
    cx, cz = u_lokalno(o.k, lat, lon)
    najb = None
    for c in o.pod['ceste']:
        if c['v'] not in STILOVI: continue
        for a, b in zip(c['t'][:-1], c['t'][1:]):
            ex, ez = b[0] - a[0], b[1] - a[1]; L2 = ex * ex + ez * ez or 1
            f = max(0, min(1, ((cx - a[0]) * ex + (cz - a[1]) * ez) / L2))
            d = math.hypot(cx - a[0] - f * ex, cz - a[1] - f * ez)
            if najb is None or d < najb[0]: najb = (d, ex / math.sqrt(L2), ez / math.sqrt(L2), STILOVI[c['v']][0])
    _, ux, uz, sirina = najb
    for s_ in np.arange(-sirina / 2 + 0.45, sirina / 2 - 0.2, 0.9):
        kvad(cx - uz * s_, cz + ux * s_, h_put(cx, cz) + 0.37, 2.6, 0.45, 0.02, ugao(ux, uz), (0.78, 0.77, 0.72))


for lat, lon in ((44.8287956, 16.6054945), (44.8283975, 16.6050127), (44.8284229, 16.6053383), (44.8285127, 16.605377), (44.8284228, 16.6057656)):
    zebra(lat, lon)

# --- stadion NK Bratstvo i betonsko igralište ------------------------------------------------------------------
A_, B_, C_, D_ = TERENF
DU = ((D_[0] - A_[0]) / math.dist(A_, D_), (D_[1] - A_[1]) / math.dist(A_, D_))
KU = ((B_[0] - A_[0]) / math.dist(A_, B_), (B_[1] - A_[1]) / math.dist(A_, B_))
DUZ, SIRI = math.dist(A_, D_), math.dist(A_, B_)


def tp(a, b):
    return A_[0] + DU[0] * a + KU[0] * b, A_[1] + DU[1] * a + KU[1] * b


ig = kit.Mreza('Igralista')
for k in range(12):
    a0, a1 = DUZ * k / 12, DUZ * (k + 1) / 12
    ravna([tp(a0, 0), tp(a1, 0), tp(a1, SIRI), tp(a0, SIRI)], (0.19, 0.38, 0.10) if k % 2 else (0.23, 0.44, 0.12), 0.12, ig)


def linija(tacke, eps=0.17, sirina=0.22, boja=(0.82, 0.82, 0.78)):
    g = zgusni(tacke, 2.0)
    kit.traka(ig, [(x, -z, o.h_at(x, z)) for x, z in g], sirina, eps, boja)


r0, r1, s0_, s1_ = 3.0, DUZ - 3.0, 3.0, SIRI - 3.0
linija([tp(r0, s0_), tp(r1, s0_), tp(r1, s1_), tp(r0, s1_), tp(r0, s0_)])
linija([tp(DUZ / 2, s0_), tp(DUZ / 2, s1_)])
linija([tp(DUZ / 2 + 9.15 * math.cos(math.tau * i / 32), SIRI / 2 + 9.15 * math.sin(math.tau * i / 32)) for i in range(33)])
for kraj, s_ in ((r0, 1), (r1, -1)):
    for dubina, pola in ((16.5, 20.0), (5.5, 9.0)):
        linija([tp(kraj, SIRI / 2 - pola), tp(kraj + s_ * dubina, SIRI / 2 - pola), tp(kraj + s_ * dubina, SIRI / 2 + pola), tp(kraj, SIRI / 2 + pola)])
    for b in (SIRI / 2 - 3.66, SIRI / 2 + 3.66):
        x, z = tp(kraj, b); kvad(x, z, tlo(x, z), 0.18, 0.18, 2.5, 0.0, BIJELA)
    greda(tp(kraj, SIRI / 2 - 3.66), tp(kraj, SIRI / 2 + 3.66), tlo(*tp(kraj, SIRI / 2)) + 2.44, 0.16, 0.16, BIJELA)
    for b in np.arange(SIRI / 2 - 3.6, SIRI / 2 + 3.7, 0.9):
        greda(tp(kraj, b), tp(kraj - s_ * 1.8, b), tlo(*tp(kraj, b)) + 2.4, 0.04, 0.04, (0.60, 0.60, 0.58))
        x, z = tp(kraj - s_ * 1.8, b); kvad(x, z, tlo(x, z), 0.05, 0.05, 2.4, 0.0, (0.60, 0.60, 0.58))
ograda([tp(-1.5, -1.5), tp(DUZ + 1.5, -1.5), tp(DUZ + 1.5, SIRI + 1.5), tp(-1.5, SIRI + 1.5), tp(-1.5, -1.5)], 3.0, 1.1, (0.62, 0.63, 0.62), None, 1.6,
       lambda x, z: tlo(x, z))
o.zauzmi([tp(a, b) for a in np.arange(-3, DUZ + 4, 4) for b in np.arange(-3, SIRI + 4, 4)], 3.0)
ravna(BETON, (0.40, 0.40, 0.39), 0.16, ig)
bc = (sum(p[0] for p in BETON) / 4, sum(p[1] for p in BETON) / 4)
bu = ((BETON[2][0] - BETON[1][0]) / math.dist(BETON[1], BETON[2]), (BETON[2][1] - BETON[1][1]) / math.dist(BETON[1], BETON[2]))
bv = (-bu[1], bu[0])


def bp(a, b):
    return bc[0] + bu[0] * a + bv[0] * b, bc[1] + bu[1] * a + bv[1] * b


linija([bp(-17.5, -9), bp(17.5, -9), bp(17.5, 9), bp(-17.5, 9), bp(-17.5, -9)], 0.2, 0.16)
linija([bp(0, -9), bp(0, 9)], 0.2, 0.16)
linija([bp(3 * math.cos(math.tau * i / 20), 3 * math.sin(math.tau * i / 20)) for i in range(21)], 0.2, 0.16)
for s_ in (-1, 1):
    for b in (-1.5, 1.5):
        x, z = bp(17.4 * s_, b); kvad(x, z, tlo(x, z), 0.14, 0.14, 2.1, 0.0, (0.55, 0.05, 0.04))
    greda(bp(17.4 * s_, -1.5), bp(17.4 * s_, 1.5), tlo(*bp(17.4 * s_, 0)) + 2.05, 0.14, 0.14, (0.55, 0.05, 0.04))
o.zauzmi([bp(a, b) for a in range(-20, 21, 3) for b in range(-12, 13, 3)], 2.0)
ig.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Majdan · igralište', 0.9))

# --- džamija Gornji Utriš (izgled je procjena: seoska džamija s četverovodnim krovom i munarom) -------------------
GU = (-4786.0, -7357.5)
h = tlo(*GU)
zgrada(GU, (0.71, -0.70), 11.0, 9.2, h, 5.0, krov=(0.36, 0.09, 0.04), sljeme=2.8, spratova=1, cetverovodni=True)
gm = (GU[0] - 6.8, GU[1] + 3.0)
valjak(gm, 0.9, 0.8, h - 0.3, h + 17.0, BIJELA, 12)
valjak(gm, 0.8, 1.5, h + 13.0, h + 14.0, BIJELA, 12, False)
valjak(gm, 1.5, 1.5, h + 14.0, h + 14.8, (0.62, 0.61, 0.55), 12)
valjak(gm, 0.95, 0.04, h + 17.0, h + 21.0, (0.05, 0.14, 0.08), 12, False)
o.zauzmi([(GU[0] + a, GU[1] + b) for a in range(-10, 9, 3) for b in range(-8, 9, 3)], 3.0)
gu_u, gu_v = (0.71, -0.70), (0.70, 0.71)
ravna([(GU[0] + gu_u[0] * a + gu_v[0] * b, GU[1] + gu_u[1] * a + gu_v[1] * b) for a, b in ((-9.0, -7.0), (8.0, -7.0), (8.0, 7.0), (-9.0, 7.0))], (0.52, 0.50, 0.44))
ulica = min((p for c in o.pod['ceste'] for p in zgusni([tuple(t) for t in c['t']], 2.0)), key=lambda p: math.hypot(p[0] - GU[0], p[1] - GU[1]))
duz = math.hypot(ulica[0] - GU[0], ulica[1] - GU[1]); sm = ((ulica[0] - GU[0]) / duz, (ulica[1] - GU[1]) / duz); popr = (-sm[1] * 1.5, sm[0] * 1.5)
if duz > 9.0:                                                # popločan prilaz od ulice
    pocetak = (GU[0] + sm[0] * 6.0, GU[1] + sm[1] * 6.0)
    ravna([(pocetak[0] + popr[0], pocetak[1] + popr[1]), (ulica[0] + popr[0], ulica[1] + popr[1]),
           (ulica[0] - popr[0], ulica[1] - popr[1]), (pocetak[0] - popr[0], pocetak[1] - popr[1])], (0.52, 0.50, 0.44), 0.16)
    o.zauzmi(zgusni([pocetak, ulica], 2.0), 2.0)

# --- mezarja: bijeli nišani (raspored je procjena) ---------------------------------------------------------------
for cx, cz in MEZARJA:
    for i in range(-5, 6):
        for j in range(-4, 5):
            x = cx + i * 2.7 + j * 1.2 + R.uniform(-0.8, 0.8); z = cz + j * 3.2 - i * 0.8 + R.uniform(-0.8, 0.8)
            a_, b_ = o.indeks(x, z)
            if R.random() < 0.4 or o.zauzeto[a_, b_] or not o.u_okviru(x, z) or (i / 5.5) ** 2 + (j / 4.5) ** 2 > 1: continue
            h = tlo(x, z); v = R.uniform(0.9, 1.6)
            boja = (0.80, 0.78, 0.70) if R.random() < 0.8 else (0.32, 0.32, 0.29)
            kvad(x, z, h - 0.1, 0.34, 0.26, v, ugao(0.7, 0.7), boja)
            kvad(x, z, h + v - 0.1, 0.45, 0.4, 0.26, ugao(0.7, 0.7) + 0.8, boja)
    o.zauzmi([(cx + a, cz + b) for a in range(-14, 15, 3) for b in range(-13, 14, 3)], 2.0)
    uglovi = [(cx + i * 2.7 + j * 1.2, cz + j * 3.2 - i * 0.8) for i, j in ((-5.4, -4.4), (5.4, -4.4), (5.4, 4.4), (-5.4, 4.4))]
    ograda(uglovi + uglovi[:1], 3.0, 1.05, stub=(0.10, 0.16, 0.12), zidic=(0.55, 0.53, 0.47), gustina=0.55)     # ograda mezarja
    o.zauzmi(zgusni(uglovi + uglovi[:1], 2.0), 1.5)

# --- ostale kuće: Microsoftovi tlocrti i OSM, s prilazom od ceste, vrtom ili voćkama ------------------------------
ZIDOVI = [(0.82, 0.78, 0.68), (0.84, 0.83, 0.79), (0.84, 0.83, 0.79), (0.80, 0.62, 0.38), (0.66, 0.30, 0.17), (0.74, 0.74, 0.62), (0.80, 0.55, 0.45)]
KROVOVI = [(0.50, 0.11, 0.05), (0.38, 0.085, 0.045), (0.58, 0.18, 0.07), (0.24, 0.12, 0.08), (0.16, 0.15, 0.15)]
ms = citaj(os.path.join(OVDJE, '..', '..', 'data', 'opcina', 'ms-stari-majdan.json'))
kuce = [(b['points'], b['height']) for b in ms]
kuce += [([tuple(p) for p in p_], 5.5) for p_ in o.pod['zgrade'] if all(o.u_okviru(x, z) for x, z in p_)]
ceste_t = [zgusni([tuple(t) for t in c['t']], 3.0) for c in o.pod['ceste']
           if c['v'] in STILOVI and any(o.u_okviru(x, z, 0) for x, z in c['t'])]
ceste_n = np.array([p for g in ceste_t for p in g])
sjedista = []


def odmakni(cx, cz, u, v, sx, sy):
    """najbliže mjesto na kojem kuća nije u koritu, ne zaklanja most i ne stoji na cesti"""
    def dobro(x, z, pomak):
        for a in (-0.5, 0.0, 0.5):
            for b in (-0.5, 0.0, 0.5):
                px, pz = x + u[0] * a * sx + v[0] * b * sy, z + u[1] * a * sx + v[1] * b * sy
                i, j = o.indeks(px, pz)
                if d_voda[i, j] < 4.2 or math.hypot(px - MOST[0], pz - MOST[1]) < 17: return False
                if pomak and np.hypot(ceste_n[:, 0] - px, ceste_n[:, 1] - pz).min() < 3.5: return False
        return not pomak or all(math.hypot(x - s_[0], z - s_[1]) > (min(sx, sy) + min(s_[3], s_[4])) / 2 + 1.0 for s_ in sjedista)

    for r in range(0, 15):
        for k in range(16 if r else 1):
            x, z = cx + r * math.cos(k * math.pi / 8), cz + r * math.sin(k * math.pi / 8)
            if dobro(x, z, r > 0): return (x, z)
    return None


for pts, vis in kuce:
    if tuple(pts[0]) == tuple(pts[-1]): pts = pts[:-1]
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    ivice = sorted(((math.hypot(b[0] - a[0], b[1] - a[1]), b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1])), reverse=True)
    _, dx, dz = ivice[0]; L = math.hypot(dx, dz); u = (dx / L, dz / L); v = (-u[1], u[0])
    a_ = [(p[0] - cx) * u[0] + (p[1] - cz) * u[1] for p in pts]; b_ = [(p[0] - cx) * v[0] + (p[1] - cz) * v[1] for p in pts]
    sx, sy = max(a_) - min(a_), max(b_) - min(b_)
    i, j = o.indeks(cx, cz)
    if any(math.hypot(cx - a, cz - b) < 13 for a, b in POSEBNE): continue
    if d_voda[i, j] < 14.0 or math.hypot(cx - MOST[0], cz - MOST[1]) < 26:      # potok je kod mosta izravnat: kuću odmaknuti od vode
        novo = odmakni(cx, cz, u, v, max(sx, 4.0), max(sy, 3.5))
        if novo is None: continue
        if novo != (cx, cz): log('kuća odmaknuta od potoka', round(cx), round(cz), '->', round(novo[0]), round(novo[1]))
        cx, cz = novo; i, j = o.indeks(cx, cz)
    if any(u_poligonu(cx, cz, p) for p in (PORTA, PARK, DZ_DVOR, SKOLA_DVOR, TERENF, BETON)): continue
    if any(math.hypot(cx - a, cz - b) < 13 for a, b in MEZARJA) or math.hypot(cx - GU[0], cz - GU[1]) < 12: continue
    spratova = 1 if vis < 5.0 or sx * sy < 55 else 2
    zgrada((cx, cz), u, max(sx, 4.0), max(sy, 3.5), min(tlo(cx + u[0] * a, cz + u[1] * a) for a in (-sx / 3, 0, sx / 3)),
           3.1 if spratova == 1 else 5.4, zid=R.choice(ZIDOVI), krov=R.choice(KROVOVI), sljeme=min(2.9, max(1.2, sy * 0.30)),
           spratova=spratova, cetverovodni=R.random() < 0.3 and sx > sy * 1.15, strehe=0.45)
    sjedista.append((cx, cz, u, max(sx, 4.0), max(sy, 3.5)))
    o.zauzmi([(cx + u[0] * a + v[0] * b, cz + u[1] * a + v[1] * b) for a in np.arange(-sx / 2, sx / 2 + 1, 3) for b in np.arange(-sy / 2, sy / 2 + 1, 3)], 2.5)
log('kuća', len(sjedista))


def slobodno(x, z, svoja):
    i, j = o.indeks(x, z)
    if d_voda[i, j] < 6.0: return False
    return not any(s_ is not svoja and math.hypot(x - s_[0], z - s_[1]) < max(s_[3], s_[4]) * 0.6 + 1.0 for s_ in sjedista)


dvor = kit.Mreza('Dvorista')
for kuca_ in sjedista:
    cx, cz, u, sx, sy = kuca_
    d = np.hypot(ceste_n[:, 0] - cx, ceste_n[:, 1] - cz); n = int(np.argmin(d))
    if 7.0 < d[n] < 30.0:                                     # šljunčani prilaz do ulaza
        cil = (float(ceste_n[n, 0]), float(ceste_n[n, 1]))
        sm = ((cil[0] - cx) / d[n], (cil[1] - cz) / d[n])
        pocetak = (cx + sm[0] * min(sx, sy) * 0.55, cz + sm[1] * min(sx, sy) * 0.55)
        g = zgusni([pocetak, cil], 2.0)
        if all(slobodno(x, z, kuca_) for x, z in g):
            kit.traka(dvor, [(x, -z, o.h_at(x, z)) for x, z in g], 2.4, 0.18, (0.50, 0.45, 0.34))
            o.zauzmi(g, 1.5)
    v = (-u[1], u[0]); s_ = 1 if R.random() < 0.5 else -1
    vc = (cx + v[0] * s_ * (sy / 2 + 5.5), cz + v[1] * s_ * (sy / 2 + 5.5))
    i, j = o.indeks(*vc)
    if o.u_okviru(*vc) and not o.zauzeto[i, j] and slobodno(*vc, kuca_) and R.random() < 0.4:      # povrtnjak u ravnim lijehama
        for k in range(5):
            b = -2.4 + k * 1.2
            g = [(vc[0] + u[0] * a + v[0] * b, vc[1] + u[1] * a + v[1] * b) for a in (-3.5, 0.0, 3.5)]
            kit.traka(dvor, [(x, -z, o.h_at(x, z)) for x, z in g], 0.7, 0.2, (0.20, 0.13, 0.07) if k % 2 else (0.20, 0.36, 0.09))
        o.zauzmi([(vc[0] + u[0] * a, vc[1] + u[1] * a) for a in (-3, 0, 3)], 3.0)
    elif o.u_okviru(*vc) and not o.zauzeto[i, j] and slobodno(*vc, kuca_) and R.random() < 0.6:
        o.sadi('listopadno', vc[0], vc[1], R.uniform(0.45, 0.65))
dvor.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Majdan · dvorišta', 0.95))

# --- stubovi uz R404 i parkirani automobili ----------------------------------------------------------------------
for c in o.pod['ceste']:
    if c['v'] != 'secondary': continue
    g = zgusni([tuple(t) for t in c['t']], 4.0)
    for n in range(3, len(g) - 1, 9):
        (ax, az), (bx, bz) = g[n], g[n + 1]
        L = math.hypot(bx - ax, bz - az) or 1
        x, z = ax - (bz - az) / L * 5.0, az + (bx - ax) / L * 5.0
        if not o.u_okviru(x, z) or math.hypot(x - KRUZNI[0], z - KRUZNI[1]) < 28 or u_poligonu(x, z, PARK) or math.hypot(x - DZAMIJA[0], z - DZAMIJA[1]) < 24: continue
        h = h_put(x, z)
        valjak((x, z), 0.17, 0.12, h - 0.2, h + 8.0, (0.42, 0.40, 0.35), 7)
        kvad(x, z, h + 7.6, 0.1, 1.2, 0.1, ugao(bx - ax, bz - az), (0.20, 0.18, 0.15))
for x, z, a, boja in ((-4800.5, -6865.0, 2.1, (0.55, 0.56, 0.58)), (-4797.2, -6869.8, 2.1, (0.03, 0.05, 0.10)),
                      (-4818.0, -6826.4, 0.13, (0.50, 0.04, 0.03))):
    o.auto(m, x, z, a, boja)

# --- raslinje: šuma po padinama, voćke po dvorištima, vrbe uz potok ---------------------------------------------
POGLEDI = [(MOST, 30.0), (HRAM, 34.0), (DZAMIJA, 34.0), (TRG, 22.0), ((-4822.0, -6814.0), 28.0), (KRUZNI, 24.0)] + [(c, 23.0) for c in MEZARJA] + [(GU, 20.0)]


def uslov(x, z, i, j):
    if any(math.hypot(x - c[0], z - c[1]) < r for c, r in POGLEDI): return 0
    if suma_f[i, j] > 0.45: return 0 if kuce_f[i, j] > 0.1 and R.random() < 0.6 else 1.0
    if kuce_f[i, j] > 0.06: return 0.6 if R.random() < 0.2 else 0
    return 0.75 if R.random() < 0.07 else 0


o.suma(4.9, uslov, cetinari=0.08)
for v_ in vode:
    for n in range(0, len(v_), 2):
        x, z = v_[n]
        for s_ in (-1, 1):
            if R.random() < 0.45: continue
            px, pz = x + R.uniform(-1.5, 1.5), z + s_ * R.uniform(5.5, 8.5)
            i, j = o.indeks(px, pz)
            if not o.u_okviru(px, pz) or d_voda[i, j] < 4.6 or o.zauzeto[i, j] or math.hypot(px - MOST[0], pz - MOST[1]) < 16: continue
            if any(math.hypot(px - c[0], pz - c[1]) < r for c, r in POGLEDI[1:]) or math.hypot(px - MOST[0], pz - MOST[1]) < 30 or R.random() < 0.5:
                o.sadi('grm', px, pz, R.uniform(0.8, 1.6))
            else:
                o.sadi('listopadno', px, pz, R.uniform(0.55, 0.85))

# --- kraj ----------------------------------------------------------------------------------------------
m.objekat(o.kolekcija('Majdan'), kit.mat_atribut('Majdan · zidovi', 0.85))
o.zavrsi()
