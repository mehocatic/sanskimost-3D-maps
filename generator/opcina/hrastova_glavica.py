"""Detaljno ostrvo: spomen-obilježje na jami Hrastova glavica (selo Podvidača).

blender -b --python-exit-code 1 --python generator/opcina/hrastova_glavica.py
Izgled prema fotografijama (kulturasjecanja.org 2013, BIRN dron 2020): kružna osnova prečnika 9 m, bijeli rebrasti
zid visok oko 2 m u obliku suze (vrh na zapadu, otvoren prema čistini), tri tamne ploče i okrugli kameni bunar
s rešetkom nad jamom; čistina u gustoj šumi s prilaznim putem s istoka. Položaj: satelit i OSM (44.84446, 16.48521).
Procjene: širine zidova i ploča, obris čistine i zemljani usjek uz nju. Natpisi i imena se namjerno ne ispisuju.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni

o = Ostrvo('hrastova-glavica', 41)
R = o.R; X, Z = o.X, o.Z

C0 = (-14352.0, -8646.9)                                   # sredina kruga, bunar
E = (0.98, -0.20)                                          # prema otvoru i čistini
N = (-E[1], E[0])                                          # desno od E (prema jugu)
CISTINA = [(C0[0] + a, C0[1] + b) for a, b in ((-8, -4), (-3, -9), (6, -10), (17, -12), (38, -15.5), (55, -19), (53, -8), (47, 2),
                                              (38, -0.5), (17, 0), (8, 8), (-2, 9), (-8, 4))]


def L(p, q, h=None):
    x, z = C0[0] + E[0] * p + N[0] * q, C0[1] + E[1] * p + N[1] * q
    return (x, z) if h is None else o.P(x, z, h)


# --- reljef: zaravan pod spomenikom i zemljani usjek uz južni rub čistine ------------------------------
TLO = float(o.H[o.indeks(*C0)])
d0 = np.hypot(X - C0[0], Z - C0[1])
f = glatko((14.0 - d0) / 8.0)
o.H = o.H * (1 - f) + TLO * f
usjek = [(C0[0] + 12, C0[1] + 3.5), (C0[0] + 26, C0[1] + 3.0), (C0[0] + 40, C0[1] + 4.5)]
d_u = udaljenost(X, Z, usjek)
o.H = o.H + 2.2 * glatko((5.0 - d_u) / 4.0)

cist = np.zeros((o.ny, o.nx), bool)
for i, j in zip(*np.nonzero(d0 < 70)):
    cist[i, j] = u_poligonu(X[i, j], Z[i, j], CISTINA) or d0[i, j] < 11.5
col = o.osnovne_boje()
s1 = o.sum_polje(d0 < 90, 0.12); s2 = o.sum_polje(d0 < 90, 0.45, 3.0)
col[cist, :3] = (np.array((0.30, 0.40, 0.14)) + s2[..., None] * 0.08)[cist]
zemlja = cist & (d0 > 6) & ((X - C0[0]) * E[0] + (Z - C0[1]) * E[1] > 3) & (s1 + s2 * 0.5 > -0.12)
col[zemlja, :3] = (np.array((0.37, 0.33, 0.18)) + s2[..., None] * 0.12)[zemlja]
col[d_u < 3.5, :3] = (np.array((0.28, 0.19, 0.11)) + s2[..., None] * 0.15)[d_u < 3.5]
o.teren(col)

m = kit.Mreza('Spomen-obilježje')


def dvostrano(p, boja):
    m.poly(p, boja); m.poly(p[::-1], boja)


def prsten(r0, r1, h0, h1, boja, n=40):
    """kameni prsten oko sredine"""
    for i in range(n):
        a = math.tau * i / n; b = math.tau * (i + 1) / n
        for r in (r0, r1):
            dvostrano([L(r * math.cos(k), r * math.sin(k), h) for k, h in ((a, h0), (b, h0), (b, h1), (a, h1))], boja)
        dvostrano([L(r * math.cos(k), r * math.sin(k), h1) for r, k in ((r0, a), (r0, b), (r1, b), (r1, a))], boja)


H0 = TLO + 0.25
# kružna osnova od tamnog tucanog kamena, prečnik 9 m, i šiljak iza (vrh suze)
dvostrano([L(4.5 * math.cos(math.tau * i / 48), 4.5 * math.sin(math.tau * i / 48), H0) for i in range(48)], (0.13, 0.12, 0.11))
dvostrano([L(p, q, H0 + 0.005) for p, q in ((-5.4, 0.0), (-4.0, -1.1), (-4.0, 1.1))], (0.13, 0.12, 0.11))
kam = kit.mat_boja('Hrastova glavica · tucanik', (0.20, 0.19, 0.17), 0.95, 0, 0)
for _ in range(520):
    k = R.uniform(0, math.tau); r = math.sqrt(R.uniform(0.35, 1.0)) * 4.4
    o.grudva(L(r * math.cos(k), r * math.sin(k), H0), R.uniform(0.07, 0.15), kam, 0.45, 0.3)
# popločani pod unutar zidova
POD = [(-3.95, -0.9), (0.7, -2.95), (2.4, -1.5), (2.6, 0.0), (2.4, 1.5), (0.7, 2.95), (-3.95, 0.9)]
dvostrano([L(p, q, H0 + 0.12) for p, q in POD], (0.47, 0.45, 0.40))
for a in np.arange(-3.6, 2.3, 0.6):
    for b in np.arange(-2.7, 2.71, 0.6):
        if u_poligonu(a, b, POD) and u_poligonu(a + 0.5, b + 0.5, POD):
            dvostrano([L(p, q, H0 + 0.13) for p, q in ((a, b), (a + 0.54, b), (a + 0.54, b + 0.54), (a, b + 0.54))],
                      mijesaj((0.50, 0.48, 0.42), (0.68, 0.66, 0.60), R.random()))

# bijeli rebrasti zid: dva kraka i kratka stražnja stranica
BIJELA, REBRO = (0.80, 0.79, 0.75), (0.66, 0.65, 0.62)
ZIDOVI = [((0.8, -3.1), (-4.0, -0.95), 2.15, 2.0), ((-4.0, -0.95), (-4.0, 0.95), 2.0, 2.0), ((-4.0, 0.95), (0.8, 3.1), 2.0, 2.15)]
for (ap, aq), (bp, bq), va, vb in ZIDOVI:
    duz = math.hypot(bp - ap, bq - aq); t = ((bp - ap) / duz, (bq - aq) / duz); nn = (-t[1] * 0.09, t[0] * 0.09)
    donji = [(ap + nn[0], aq + nn[1]), (bp + nn[0], bq + nn[1]), (bp - nn[0], bq - nn[1]), (ap - nn[0], aq - nn[1])]
    for i, (h0_, h1_) in enumerate(((va, vb), (vb, vb), (vb, va), (va, va))):
        p0, p1 = donji[i], donji[(i + 1) % 4]
        dvostrano([L(*p0, H0), L(*p1, H0), L(*p1, H0 + h1_), L(*p0, H0 + h0_)], BIJELA)
    dvostrano([L(*donji[0], H0 + va), L(*donji[1], H0 + vb), L(*donji[2], H0 + vb), L(*donji[3], H0 + va)], (0.70, 0.69, 0.66))
    for k in range(1, int(duz / 0.28)):
        f_ = k * 0.28 / duz
        p, q = ap + (bp - ap) * f_, aq + (bq - aq) * f_
        for s in (-1, 1):
            x, z = L(p + nn[0] * s * 1.15, q + nn[1] * s * 1.15)
            kut = math.atan2(-(E[1] * t[0] + N[1] * t[1]), E[0] * t[0] + N[0] * t[1])
            m.kutija(x, -z, H0 - o.ZR, 0.10, 0.05, va + (vb - va) * f_, kut, REBRO)

# tri tamne ploče s unutrašnje strane; sitne svijetle crtice umjesto teksta
PLOCA, CRTA = (0.018, 0.016, 0.015), (0.45, 0.44, 0.42)


def ploca(a, b, s0, s1, h0, h1, stupaca):
    """ploča na zidu od tačke a do b, dio s0..s1 dužine; normala prema unutrašnjosti"""
    duz = math.hypot(b[0] - a[0], b[1] - a[1]); t = ((b[0] - a[0]) / duz, (b[1] - a[1]) / duz)
    n_ = (-t[1], t[0])
    sred = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if n_[0] * (-1.5 - sred[0]) + n_[1] * (0 - sred[1]) < 0: n_ = (t[1], -t[0])

    def tk(s, h, van): return L(a[0] + t[0] * s + n_[0] * van, a[1] + t[1] * s + n_[1] * van, H0 + h)
    dvostrano([tk(s0, h0, 0.15), tk(s1, h0, 0.15), tk(s1, h1, 0.15), tk(s0, h1, 0.15)], PLOCA)
    sir = (s1 - s0 - 0.1) / stupaca
    for k in range(stupaca):
        for h in np.arange(h0 + 0.12, h1 - 0.2, 0.085):
            c0_ = s0 + 0.08 + k * sir
            c1_ = c0_ + sir * R.uniform(0.5, 0.82)
            dvostrano([tk(c0_, h, 0.165), tk(c1_, h, 0.165), tk(c1_, h + 0.022, 0.165), tk(c0_, h + 0.022, 0.165)], CRTA)


ploca((-4.0, -0.95), (-4.0, 0.95), 0.25, 1.65, 0.65, 1.88, 1)
for kraj in ((0.8, -3.1), (0.8, 3.1)):
    ploca((-4.0, -0.95 if kraj[1] < 0 else 0.95), kraj, 0.25, 2.1, 0.5, 1.92, 3)

# okrugli kameni bunar s tamnim kamenim obodom i rešetkom nad jamom
for red in range(4):
    for i in range(14):
        a = math.tau * (i + 0.5 * (red % 2)) / 14; b = a + math.tau / 14 - 0.04
        boja = R.choice(((0.30, 0.28, 0.24), (0.38, 0.35, 0.29), (0.24, 0.23, 0.20)))
        dvostrano([L(0.86 * math.cos(k), 0.86 * math.sin(k), h) for k, h in
                   ((a, H0 + 0.13 + red * 0.18), (b, H0 + 0.13 + red * 0.18), (b, H0 + 0.29 + red * 0.18), (a, H0 + 0.29 + red * 0.18))], boja)
prsten(0.56, 1.0, H0 + 0.85, H0 + 0.99, (0.07, 0.06, 0.055))
dvostrano([L(0.57 * math.cos(math.tau * i / 28), 0.57 * math.sin(math.tau * i / 28), H0 + 0.88) for i in range(28)], (0.004, 0.004, 0.004))
for k in (-0.32, -0.1, 0.12, 0.34):
    s = math.sqrt(0.57 ** 2 - k * k)
    dvostrano([L(p, q, H0 + 0.95) for p, q in ((-s, k - 0.02), (s, k - 0.02), (s, k + 0.02), (-s, k + 0.02))], (0.20, 0.19, 0.18))
    dvostrano([L(p, q, H0 + 0.955) for p, q in ((k - 0.02, -s), (k + 0.02, -s), (k + 0.02, s), (k - 0.02, s))], (0.20, 0.19, 0.18))
m.objekat(o.kolekcija('Spomen'), kit.mat_atribut('Hrastova glavica · spomen', 0.75))

# --- prilazni put (šljunak), ostali putevi i šuma -------------------------------------------------------
p_ = kit.Mreza('Prilaz')
put = [(C0[0] + a, C0[1] + b) for a, b in ((15, -3), (30, -7), (45, -10), (60, -17), (78, -21), (91, -23), (109, -17), (123, -10), (138, -6))]
put = zgusni(put, 2.0)
kit.traka(p_, [(x, -z, o.h_at(x, z)) for x, z in put], 3.4, 0.2, (0.45, 0.39, 0.27), pratiteren=True)
p_.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Hrastova glavica · put', 0.95))
o.putevi(preskoci=('service',))
o.zauzmi(put, 4.0)
o.zauzeto |= cist


def uslov(x, z, i, j):
    d = math.hypot(x - C0[0], z - C0[1])
    if o.C[i, j] != 10 and d < 120: return 0.8
    return 0.45 if d < 20 else (0.7 if d < 32 else 1.0)


o.suma(3.9, uslov, cetinari=0.03)
for _ in range(900):                                         # grmlje po rubu čistine
    x = C0[0] + R.uniform(-18, 62); z = C0[1] + R.uniform(-28, 18)
    i, j = o.indeks(x, z)
    ruba = udaljenost(np.array(x), np.array(z), CISTINA + CISTINA[:1])
    if ruba < 3.5 and math.hypot(x - C0[0], z - C0[1]) > 9.5: o.sadi('grm', x, z, R.uniform(0.5, 1.3))
for i, j in zip(*np.nonzero(cist)):                           # busenje trave i niskog raslinja
    x, z = float(X[i, j]), float(Z[i, j])
    if not zemlja[i, j] and math.hypot(x - C0[0], z - C0[1]) > 5.5 and R.random() < 0.16:
        o.sadi('grm', x + R.uniform(-0.5, 0.5), z + R.uniform(-0.5, 0.5), R.uniform(0.12, 0.3))
o.zavrsi()
