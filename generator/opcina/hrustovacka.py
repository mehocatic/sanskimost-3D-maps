"""Detaljno ostrvo: Hrustovačka pećina (i Kljevačko vrelo ispod nje).

blender -b --python-exit-code 1 --python generator/opcina/hrustovacka.py
Prema fotografijama (sanskimost.pages.dev, Wikimedia Commons, članci), opisima i satelitskom snimku:
siva vapnenačka stijena s velikom potkapinom i niskim širokim ulazom (u njemu metalna rešetka), desno zakrivljeni
slojevi stijene, ispred travnata zaravan; prilaz drvenim stepenicama, drvena tabla "200 m" na stazi, šljunčani
parking, kuća s crvenim krovom uz ulaz. Dalekovod i mezarje su iz OSM-a, kuće iz Microsoftovih tlocrta.
Dimenzije stijene, tačan položaj stepenica i table te izgled Kljevačkog vrela su procjena.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, OVDJE, citaj, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni
import pecina as pe

o = Ostrvo('hrustovacka')
R = o.R; X, Z = o.X, o.Z

K = pe.Okvir(2650.0, 10462.0, 0.17, -0.985)      # stijena gleda na sjever (niz suhu dolinu)
POD = 248.6                                      # travnata zaravan i pod pećine
uk, dk = K.ud(X, Z)

PARKING = [(2714, 10322), (2736, 10317), (2745, 10333), (2741, 10357), (2724, 10366), (2715, 10350)]
CESTA_JUG = [(2713, 10366), (2705, 10390), (2706, 10428), (2715, 10470), (2733, 10498), (2721, 10513), (2668, 10517), (2636, 10528)]
STAZA = [(2706, 10392), (2701, 10409), (2692, 10428), (2679, 10435), (2664, 10432), (2655.5, 10431.5)]
VRELO = (2596.0, 10214.0)                        # OSM natural=spring "Kljevačko Vrelo"
ODVOD = [VRELO, (2592, 10196), (2604, 10181), (2627, 10172), (2650, 10162), (2672, 10151), (2692, 10141)]   # dnom doline, kuda teren pada (procjena)

# --- reljef ------------------------------------------------------------------------------------
H = o.H0.copy()
# zaravan pred pećinom, na sjeveru blagi pad do podnožja stepenica
cilj = POD - np.clip(-dk - 19, 0, None) * 0.40
lat = np.hypot(np.clip(np.abs(uk + 1) - 22, 0, None), np.clip(-dk - 27, 0, None))
w = glatko(1 - lat / 12.0) * (dk < 7)
H = H + (cilj - H) * w
# parking i kuća izravnati
for (cx, cz, r) in ((2729.0, 10340.0, 30.0), (2686.0, 10455.0, 17.0)):
    d_ = np.hypot(X - cx, Z - cz)
    H = np.where(d_ < r, H + (float(o.H0[o.indeks(cx, cz)]) - H) * glatko((r - d_) / (r * 0.4)), H)
# Kljevačko vrelo i odvod: plitko usječeni
d_v = udaljenost(X, Z, ODVOD)
d_o = np.hypot(X - VRELO[0], Z - VRELO[1])
h_vrelo = float(o.H0[o.indeks(*VRELO)]) - 1.6
odvod_g = zgusni(ODVOD, 4.0)
nivo, n_ = [], h_vrelo
for x, z in odvod_g:
    n_ = min(n_, float(o.H0[o.indeks(x, z)]) - 0.9)
    nivo.append(n_)
for (x, z), h in zip(odvod_g, nivo):
    d_ = np.hypot(X - x, Z - z)
    m_ = d_ < 14
    H[m_] = np.minimum(H[m_], h - 0.5 + np.clip(d_[m_] - 2.0, 0, None) * 0.6)
H = np.where(d_o < 24, np.minimum(H, h_vrelo - 0.8 + np.clip(d_o - 8, 0, None) * 0.55), H)
o.H = H.copy()


def prirodni(u, d):
    return float(o.H0[o.indeks(*K.xz(u, d))])


U0, U1 = -25.0, 27.0
us = np.linspace(U0, U1, 17)
hs = [min(max(prirodni(u, 14) + 3.0, POD + 24.0), POD + 28.0) for u in us]


def vrh(u):
    e = float(glatko(min(u - U0, U1 - u) / 11.0))
    x, z = K.xz(u, 0)
    return POD + 5.0 + (float(np.interp(u, us, hs)) - POD - 5.0) * e + 2.4 * noise.noise(Vector((x * 0.12, z * 0.12, 1.0))) * e


def zvono(u, sredina, sirina):
    return float(glatko(1.25 - abs(u - sredina) / sirina))


def dubina(u, h):
    hh = max(h - POD, 0.0)
    potkapina = 4.2 * zvono(u, -5.0, 15.0) * float(glatko((14.5 + 1.8 * math.sin(u * 0.21) - hh) / 4.0))
    ispupcenje = 1.0 * zvono(u, -4.0, 17.0) * float(glatko(1 - abs(hh - 16.0) / 6.0))
    kraj = 3.5 * float(glatko((u - 17.0) / 10.0) + glatko((-u - 17.0) / 8.0))
    return potkapina - ispupcenje + 0.04 * hh + 0.0015 * hh * hh - kraj * max(0.0, 1 - hh / 16.0)


def boja_stijene(p, v):
    """sivi vapnenac; desno (zapadno) slojevi se savijaju u lukovima, kao na fotografijama"""
    u, d = K.ud(p[0], -p[1])
    hh = p[2] + o.ZR - POD
    if u > 5.0 and hh < 19:
        sloj = math.hypot(u - 3.0, hh * 1.05 + 2.0) / 1.5 + 0.5 * noise.noise(Vector((u * 0.1, hh * 0.1, 0)))
    else:
        sloj = hh / 2.9 + 1.3 * noise.noise(Vector((u * 0.06, hh * 0.04, 3)))
    c = pe.boja_vapnenca(p, v, sloj)
    return mijesaj(c, (0.36, 0.36, 0.33), 0.18)


ispod = (uk > U0 + 0.5) & (uk < U1 - 0.5) & (dk > 6.0) & (dk < 20.0)
o.H[ispod] = np.minimum(o.H[ispod], POD - 0.7)

# --- boje tla ----------------------------------------------------------------------------------
col = o.osnovne_boje()
n0 = o.sum_polje(np.ones(X.shape, bool), 0.035, 7.0)
col[o.C != 10, :3] = (np.array((0.29, 0.46, 0.15)) + n0[..., None] * np.array((0.08, 0.05, 0.02)))[o.C != 10]   # bez ESA kvadrata
NJIVE = [([(2662, 10527), (2734, 10514), (2788, 10596), (2676, 10606)], (0.33, 0.47, 0.17), 2.6),
         ([(2612, 10556), (2668, 10533), (2678, 10608), (2628, 10612)], (0.40, 0.41, 0.19), 2.2),
         ([(2764, 10438), (2858, 10446), (2872, 10532), (2792, 10540)], (0.36, 0.53, 0.19), 0.0),
         ([(2390, 10168), (2442, 10200), (2430, 10282), (2388, 10270)], (0.37, 0.42, 0.22), 0.0),
         ([(2790, 10560), (2885, 10552), (2910, 10650), (2800, 10660)], (0.43, 0.46, 0.18), 3.0)]
meke = []
for poli, boja, korak in NJIVE:
    f = pe.meko(X, Z, poli, 1.8)
    b = np.zeros(X.shape + (3,)) + np.array(boja)
    if korak: b *= (1 - 0.055 * (1 + np.sin((X * 0.95 + Z * 0.31) * math.tau / korak / 1.6)))[..., None]
    pe.oboji(col, f, b)
    meke.append(f > 0.4)
blizu = np.hypot(X - 2652, Z - 10455) < 75
n1 = o.sum_polje(blizu, 0.10) + 0.5 * o.sum_polje(blizu, 0.35, 3.0)
zaravan = glatko((w - 0.35) * 2.5)
pe.oboji(col, zaravan, np.array((0.25, 0.45, 0.11)) + n1[..., None] * np.array((0.10, 0.06, 0.02)))
pe.oboji(col, zaravan * glatko((n1 - 0.12) * 1.6) * 0.55, (0.34, 0.30, 0.13))      # suho lišće, blago
# pod potkapine: zemlja, šljunak i suho lišće
pod_potk = glatko((dk + 1.0) / 3.0) * (np.abs(uk + 5) < 17) * (dk < 10)
pe.oboji(col, pod_potk, np.array((0.26, 0.19, 0.11)) + n1[..., None] * 0.09)
pe.oboji(col, pe.meko(X, Z, PARKING, 2.0), (0.50, 0.43, 0.29))
pe.oboji(col, glatko((10.0 - d_o) / 3.0), np.array((0.30, 0.29, 0.21)))
pe.oboji(col, glatko((3.8 - d_v) / 2.0), np.array((0.30, 0.29, 0.20)))
MEZARJE = [(2833, 10369), (2840, 10387), (2886, 10375), (2934, 10365), (2928, 10349), (2872, 10360)]
pe.oboji(col, pe.meko(X, Z, MEZARJE, 1.5), (0.34, 0.51, 0.19))
o.teren(col)

# --- stijena i ulaz ----------------------------------------------------------------------------
police = pe.litica(o, K, POD, U0, U1, vrh, dubina,
                   otvor=(lambda h: 9.5 * max(0.0, 1 - (max(h - POD, 0) / 8.5) ** 2.4) ** 0.5,
                          lambda h: -7.0 + 1.4 * (max(h - POD, 0) / 8.5), 8.5),
                   tunel=13.0, boja=boja_stijene, kapa=23.0, ime='Hrustovačka stijena')
# manja stijena istočno od ulaza (lijevo na fotografijama), obrasla
K2 = pe.Okvir(2677.5, 10468.0, -0.15, -0.99)
pod2 = o.h_at(2677.5, 10468.0) + o.ZR - 1.5
for x, z, h, v in pe.litica(o, K2, pod2, -7.0, 7.0, lambda u: pod2 + 1.5 + 8.0 * float(glatko((7 - abs(u)) / 5.0)),
                            lambda u, h: 0.35 * (h - pod2), kapa=13.0, hrapavo=1.4, boja=boja_stijene, ime='Istočna stijena'):
    police.append((x, z, h, v))

m = kit.Mreza('Hrustovo detalji')

# metalna rešetka u ulazu
d_resetke = dubina(-7.5, POD) + 3.2
REZ = (0.20, 0.17, 0.14)
ang_k = math.atan2(-K.r[1], K.r[0])
for u in np.arange(-13.6, -0.4, 0.45):
    x, z = K.xz(u, d_resetke)
    m.kutija(x, -z, POD - o.ZR, 0.09, 0.09, 3.2, ang_k, REZ)
for h_ in (0.25, 1.7, 3.1):
    x, z = K.xz(-7.0, d_resetke)
    m.kutija(x, -z, POD - o.ZR + h_, 13.4, 0.12, 0.14, ang_k, REZ)
for u in (-13.7, -7.7, -6.3, -0.3):
    x, z = K.xz(u, d_resetke)
    m.kutija(x, -z, POD - o.ZR, 0.22, 0.22, 3.4, ang_k, REZ)

# gromade uz podnožje stijene
pe.kamenje(o, [(*K.xz(R.uniform(2.5, 22), dubina(R.uniform(3, 20), POD) + R.uniform(-2.8, 0.3)), POD) for _ in range(34)], 0.3, 1.2)
pe.kamenje(o, [(*K.xz(R.uniform(-22, -17), R.uniform(-4, 3)), POD) for _ in range(30)], 0.5, 1.9)
pe.kamenje(o, [(*K.xz(R.uniform(-20, 20), R.uniform(-18, -2)), POD - 0.1) for _ in range(28)], 0.15, 0.45)

# --- staza, stepenice, ograda, table, posjetioci -------------------------------------------------
STEP_DOLE = (2655.0, 10431.5)
STEP_GORE = K.xz(-3.0, -20.5)
pe.stepenice(o, m, STEP_DOLE, STEP_GORE, o.h_at(*STEP_DOLE) + o.ZR + 0.15, POD + 0.2, 2.2)


def put(tacke, sirina, boja, kuda=m):
    g = zgusni(tacke, 1.5)
    kit.traka(kuda, [(x, -z, o.h_at(x, z)) for x, z in g], sirina, 0.22, boja, pratiteren=True)
    o.zauzmi(g, sirina * 0.5 + 1.8)


put(STAZA, 1.8, (0.50, 0.40, 0.24))
put([STEP_GORE, K.xz(-5.0, -12.0), K.xz(-7.0, -4.0)], 1.5, (0.36, 0.30, 0.17))
# ograda duž sjevernog ruba zaravni, otvorena na vrhu stepenica
for a_, b_ in (((-18.0, -20.5), (-4.6, -20.8)), ((-1.4, -20.8), (16.0, -20.0))):
    tacke = [K.xz(a_[0] + (b_[0] - a_[0]) * i / 4, a_[1] + (b_[1] - a_[1]) * i / 4) for i in range(5)]
    pe.ograda(o, m, [(x, z, o.h_at(x, z) + o.ZR) for x, z in tacke], 1.05, 2.0)
pe.tabla(o, m, 2709.5, 10381.0, (0.35, -0.94), ['HRUSTOVAČKA', 'PEĆINA  200 m'], 3.4, ploca=(0.42, 0.30, 0.17), slova=(0.02, 0.07, 0.015))
m.kutija(2710.9, -10380.7, o.h_at(2709.5, 10381.0) + 1.45, 0.5, 0.1, 0.5, 0.35, (0.60, 0.03, 0.02))
pe.tabla(o, m, *K.xz(-15.0, -17.0), K.f, ['HRUSTOVAČKA PEĆINA', 'spomenik prirode'], 3.8, krov=True)
for u, d, boja in ((-6.0, -3.0, (0.60, 0.04, 0.03)), (-4.4, -2.4, (0.04, 0.10, 0.35)), (-3.0, -3.4, (0.72, 0.72, 0.70)),
                   (-1.6, -2.6, (0.55, 0.05, 0.04)), (1.0, -7.0, (0.03, 0.03, 0.04))):
    x, z = K.xz(u, d)
    o.covjek(m, x, z, o.h_at(x, z) + o.ZR + 0.1, boja)

# --- putevi (svi su makadam, bez linija), parking, kuće ------------------------------------------
MAKADAM = kit.boja('makadam')
for c in o.pod['ceste']:
    p = [(x, z) for x, z in c['t'] if o.u_okviru(x, z, 0)]
    if len(p) < 2: continue
    komad = []                                               # put staje na obali vrela, ne ide kroz vodu
    for x, z in zgusni(p, 1.5) + [VRELO]:
        if math.hypot(x - VRELO[0], z - VRELO[1]) > 10.0: komad.append((x, z))
        else:
            if len(komad) > 1: put(komad, 4.0 if c['v'] == 'residential' else 3.0, MAKADAM)
            komad = []
put(CESTA_JUG, 3.2, MAKADAM)
put([(2704, 10438), (2695, 10447), (2690, 10453)], 2.4, MAKADAM)
pe.plato(o, m, PARKING, MAKADAM, 0.16)
for n_, (x, z, ang) in enumerate(((2734.0, 10326.0, 0.25), (2735.5, 10331.0, 0.22), (2736.5, 10336.0, 0.2))):
    o.auto(m, x, z, ang, [(0.72, 0.72, 0.70), (0.55, 0.04, 0.03), (0.05, 0.05, 0.06)][n_])

kuce = citaj(os.path.join(OVDJE, '..', '..', 'data', 'opcina', 'ms-hrustovacka.json'))
tlocrti = [b['points'] for b in kuce] + [p_ for p_ in o.pod['zgrade'] if all(o.u_okviru(x, z) for x, z in p_)]
for n_, pts in enumerate(tlocrti):
    pts = np.array(pts[:-1] if list(pts[0]) == list(pts[-1]) else pts, float)
    cx, cz = pts.mean(0)
    e = np.roll(pts, -1, 0) - pts; ex, ez = e[np.argmax((e ** 2).sum(1))]
    ang = math.atan2(-ez, ex); ca, sa = math.cos(ang), math.sin(ang)
    lok = np.c_[pts[:, 0] - cx, -(pts[:, 1] - cz)] @ np.array([[ca, -sa], [sa, ca]])
    sx, sy = np.maximum(np.ptp(lok, axis=0), (6.0, 5.0))
    uz_ulaz = math.hypot(cx - 2687, cz - 10455) < 20
    o.kuca(m, float(cx), float(cz), float(sx), float(sy), ang, 4.4,
           zid=(0.82, 0.78, 0.68) if uz_ulaz else (0.78, 0.72, 0.60),
           krov=(0.55, 0.12, 0.06) if uz_ulaz or n_ % 2 == 0 else (0.30, 0.15, 0.11), sljeme=2.4)
    o.zauzmi([(cx, cz)], max(sx, sy) * 0.9 + 3.0)

# --- mezarje: niska ograda i bijeli nišani u redovima ----------------------------------------------
for xx in np.arange(2838.0, 2932.0, 2.6):
    for zz in np.arange(10352.0, 10386.0, 3.4):
        x = xx + R.uniform(-0.4, 0.4); z = zz - (xx - 2833) * 0.2 + 8.0 + R.uniform(-0.4, 0.4)
        if R.random() < 0.35 or not u_poligonu(x, z, MEZARJE): continue
        if udaljenost(np.array(x), np.array(z), MEZARJE + [MEZARJE[0]]) < 1.5: continue
        h = o.h_at(x, z); vis = R.uniform(0.8, 1.35)
        bijelo = (0.80, 0.80, 0.76) if R.random() < 0.8 else (0.45, 0.45, 0.40)
        m.kutija(x, -z, h, 0.28, 0.22, vis, 0.22, bijelo)
        m.kutija(x, -z, h + vis, 0.34, 0.30, 0.22, 0.22 + math.pi / 4, bijelo)
pe.ograda(o, m, [(x, z, o.h_at(x, z) + o.ZR) for x, z in zgusni(MEZARJE + [MEZARJE[0]], 6.0)], 0.9, 2.4, boja=(0.10, 0.22, 0.12))

# --- dalekovod 110 kV: rešetkasti stubovi i tri provodnika -----------------------------------------
STUBOVI = [(2526, 10050), (2658, 10361), (2747, 10555), (2846, 10796)]
CELIK = (0.34, 0.36, 0.38)


def krak(i):
    """smjer poprečnih konzola stuba i (okomito na trasu)"""
    (ax, az), (bx, bz) = STUBOVI[max(i - 1, 0)], STUBOVI[min(i + 1, len(STUBOVI) - 1)]
    L = math.hypot(bx - ax, bz - az)
    return -(bz - az) / L, (bx - ax) / L


for i, (x, z) in enumerate(STUBOVI):
    if not o.u_okviru(x, z): continue
    h = o.h_at(x, z); nx_, nz_ = krak(i); ang = math.atan2(-nz_, nx_)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pe.greda(m, (x + a * 2.6, -z + b * 2.6, h - 0.3), (x + a * 0.55, -z + b * 0.55, h + 28.0), 0.22, 0.22, CELIK)
    for kat in range(1, 8):
        s = 2.6 - 2.05 * kat / 8.0
        kut = [(x - s, -z - s), (x + s, -z - s), (x + s, -z + s), (x - s, -z + s)]
        for a_, b_ in zip(kut, kut[1:] + kut[:1]):
            pe.greda(m, (*a_, h + 28.0 * kat / 8.0), (*b_, h + 28.0 * kat / 8.0), 0.12, 0.12, CELIK)
    for visina, pola in ((22.0, 5.2), (25.0, 4.2), (28.0, 3.2)):
        m.kutija(x, -z, h + visina, 2 * pola, 0.3, 0.25, ang, CELIK)
    o.zauzmi([(x, z)], 7.0)
for i in range(len(STUBOVI) - 1):
    (ax, az), (bx, bz) = STUBOVI[i], STUBOVI[i + 1]
    ha = float(o.H0[o.indeks(ax, az)]) + 24.0; hb = float(o.H0[o.indeks(bx, bz)]) + 24.0
    for s in (-4.2, 0.0, 4.2):
        prethodna = None
        for k_ in range(25):
            f = k_ / 24.0
            x = ax + (bx - ax) * f + krak(i)[0] * s; z = az + (bz - az) * f + krak(i)[1] * s
            p = (x, -z, ha + (hb - ha) * f - 5.0 * 4 * f * (1 - f) - o.ZR)
            if prethodna and o.u_okviru(x, z): pe.greda(m, prethodna, p, 0.05, 0.05, (0.10, 0.10, 0.11))
            prethodna = p

# --- Kljevačko vrelo: kamenit bazen i potok niz dolinu ---------------------------------------------
mat_voda = pe.mat_vode(o, 'voda', 0.08)
NS = 48
verts = [o.P(VRELO[0], VRELO[1], h_vrelo - 0.2)]; boje = [(0.01, 0.20, 0.22)]
for ir in (0.5, 0.8, 1.0):
    for i in range(NS):
        u = math.tau * i / NS
        rr = ir * 7.0 * (1 + 0.16 * math.sin(3 * u + 1) + 0.09 * math.sin(5 * u))
        verts.append(o.P(VRELO[0] + rr * math.cos(u), VRELO[1] + rr * math.sin(u), h_vrelo - 0.2))
        boje.append(mijesaj((0.02, 0.27, 0.27), (0.14, 0.30, 0.16), (ir - 0.55) * 2.0))
faces = [(0, 1 + i, 1 + (i + 1) % NS) for i in range(NS)]
for k_ in range(2):
    a0, a1 = 1 + k_ * NS, 1 + (k_ + 1) * NS
    faces += [(a0 + i, a1 + i, a1 + (i + 1) % NS, a0 + (i + 1) % NS) for i in range(NS)]
o.objekat_boje('Kljevačko vrelo', verts, [f[::-1] if len(f) == 3 else f for f in faces], boje, mat_voda, 'Voda')
verts, boje = [], []
tok = [(p_, h) for p_, h in zip(odvod_g, nivo) if math.hypot(p_[0] - VRELO[0], p_[1] - VRELO[1]) > 5.0]   # potok izlazi iz ruba bazena
for i, ((x, z), h) in enumerate(tok):
    ax, az = tok[max(i - 1, 0)][0]; bx, bz = tok[min(i + 1, len(tok) - 1)][0]
    L = math.hypot(bx - ax, bz - az) or 1.0; nx_, nz_ = -(bz - az) / L, (bx - ax) / L
    for t in (-1.9, 0.0, 1.9):
        verts.append(o.P(x + nx_ * t, z + nz_ * t, h - 0.15))
        boje.append((0.03, 0.22, 0.20) if t == 0 else (0.13, 0.27, 0.15))
o.objekat_boje('Potok', verts, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(len(tok) - 1) for j in (0, 1)], boje, mat_voda, 'Voda')
obala = []
for _ in range(110):
    u = R.uniform(0, math.tau); rr = R.uniform(6.6, 9.0)
    x, z = VRELO[0] + rr * math.cos(u), VRELO[1] + rr * math.sin(u)
    obala.append((x, z, o.h_at(x, z) + o.ZR))
for _ in range(120):
    x, z = odvod_g[R.randrange(len(odvod_g))]
    x += R.choice((-1, 1)) * R.uniform(1.2, 2.8); z += R.uniform(-2, 2)
    obala.append((x, z, o.h_at(x, z) + o.ZR - 0.1))
pe.kamenje(o, obala, 0.25, 0.85)
m.objekat(o.kolekcija('Detalji'), kit.mat_atribut('Hrustovo · detalji', 0.85))

# --- raslinje --------------------------------------------------------------------------------------
stijene_m = ((uk > U0 - 1) & (uk < U1 + 1) & (dk > -2) & (dk < 20))
otvoreno = np.zeros(X.shape, bool)
for f in meke: otvoreno |= f
o.zauzeto |= (zaravan > 0.25) | stijene_m | otvoreno | (pe.meko(X, Z, PARKING, 3.0) > 0.05) | (pe.meko(X, Z, MEZARJE, 3.0) > 0.05) | (d_o < 11) | (d_v < 3.5)
o.zauzmi([(2709.5, 10381.0), K.xz(-15.0, -17.0), STEP_DOLE], 4.0)
METE = [(*K.xz(-8.0, 0.0), POD + 2.0), (*K.xz(2.0, -1.0), POD + 1.0), (*K.xz(-6.0, 0.0), POD + 12.0), (*K.xz(12.0, 0.0), POD + 5.0),
        (STEP_DOLE[0], STEP_DOLE[1], o.h_at(*STEP_DOLE) + o.ZR + 1.0)]


def pokriva(x, z, vel):
    return pe.zaklanja(o, x, z, o.h_at(x, z) + o.ZR + 8.0 * vel, METE, (315, 45), pola=8.0)


# mlado, rijetko raslinje zapadno od pećine (na snimku šikara)
SIKARA = [(2525, 10285), (2640, 10300), (2655, 10375), (2600, 10405), (2540, 10390)]
sikara = pe.meko(X, Z, SIKARA, 0.1) > 0.5


def uslov(x, z, i, j):
    if sikara[i, j]: return 0
    if math.hypot(x - 2652, z - 10445) < 110 and pokriva(x, z, 1.1):
        if not pokriva(x, z, 0.3): o.sadi('grm', x, z, R.uniform(0.6, 1.1))
        return 0
    return 1.0


o.C = o.C.copy()
o.C[(np.hypot(X - 2645, Z - 10500) < 75) & ~otvoreno] = 10          # gusta šuma iznad i oko stijene
o.suma(4.5, uslov, cetinari=0.05)
for _ in range(1500):                                      # šikara i mlada stabla
    x = R.uniform(2525, 2655); z = R.uniform(10285, 10405)
    i, j = o.indeks(x, z)
    if not sikara[i, j] or o.zauzeto[i, j] or pokriva(x, z, 0.45): continue
    if R.random() < 0.72: o.sadi('grm', x, z, R.uniform(0.5, 1.2))
    else: o.sadi('listopadno', x, z, R.uniform(0.4, 0.65))
for _ in range(700):                                       # podrast uz rub zaravni
    u = R.uniform(-36, 36); d = R.uniform(-34, 4)
    x, z = K.xz(u, d); i, j = o.indeks(x, z)
    if o.zauzeto[i, j] or pokriva(x, z, 0.3): continue
    o.sadi('grm', x, z, R.uniform(0.5, 1.2))
for x, z, h, v in police:                                  # raslinje po stijeni i na vrhu
    u, d = K.ud(x, z)
    if v > 1.0:
        if v > 1.2: o.sadi('listopadno', x, z, R.uniform(0.65, 1.1), h - 0.8)
        else: o.sadi('grm', x, z, R.uniform(0.7, 1.4), h - 0.3)
    elif (v > 0.72 or u < -17 or u > 20) and noise.noise(Vector((x * 0.13, z * 0.13, h * 0.13))) > 0.02:
        o.sadi('grm', x, z, R.uniform(0.4, 1.0), h - 0.7)
for _ in range(160):                                       # grmlje preko krajeva stijene
    u = R.choice((R.uniform(24.0, 31.0), R.uniform(-29.0, -24.5))); d = R.uniform(-1.0, 12.0)
    x, z = K.xz(u, d)
    if math.hypot(x - 2687, z - 10455) > 12: o.sadi('grm', x, z, R.uniform(0.8, 1.7))
pe.ocisti(o, K, -18.0, 7.0, -8.0, 6.0)
o.zavrsi()
