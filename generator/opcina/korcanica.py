"""Detaljno ostrvo: spomen-kompleks Korčanica na Grmeču (partizanska bolnica, 1979, Lj. Denković).

blender -b --python-exit-code 1 --python generator/opcina/korcanica.py
Prema fotografijama, spomenikdatabase.org i architectuul.com: dvije bijele polukupole visoke oko 15 m, okrenute
jedna drugoj, na dvoetažnom postolju; dugačka rampa sa zidićima; kružni bazen; manja obilježja u šumi zapadno;
200 m betonske staze od parkinga; uz parking napušteni planinski hotel (prikazan kakav je danas, bez grafita).
Bazen, tlocrt hotela, putevi i staza su iz OSM-a; visine i položaji sitnih obilježja su procjena.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni

o = Ostrvo('korcanica', 11)
R = o.R; X, Z = o.X, o.Z

M = (-18111.8, 8837.8)                                    # sredina između polukupola
A = (0.80, 0.60)                                          # osa polukupola (SZ -> JI)
B = (0.60, -0.80)                                         # prema rampi (SI)
BAZEN = [tuple(p) for p in next(p for p in o.pod['jezera'] if math.hypot(p[0][0] + 18107, p[0][1] - 8799) < 15)][:-1]
RAMPA = [(-18082.0, 8803.0), (-18080.0, 8815.0), (-18085.0, 8826.0), (-18094.0, 8832.5), (-18103.0, 8833.0)]
HOTEL = [(-18062, 8474), (-18046, 8517), (-18064, 8524), (-18080, 8481)]
PARKING = [(-18040, 8446), (-18022, 8441), (-18011, 8478), (-17992, 8532), (-17984, 8558), (-17999, 8562), (-18011, 8530), (-18030, 8486)]


def lok(a, b):
    """koordinate spomenika: a duž ose polukupola, b prema rampi"""
    return M[0] + A[0] * a + B[0] * b, M[1] + A[1] * a + B[1] * b


# --- reljef: zaravni ispod bazena, spomenika, hotela i parkinga --------------------------------
def zaravni(cx, cz, r, rub, visina=None):
    i, j = o.indeks(cx, cz)
    h = float(o.H[i, j]) if visina is None else visina
    f = glatko((r + rub - np.hypot(X - cx, Z - cz)) / rub)
    o.H = o.H * (1 - f) + h * f
    return h


TLO = zaravni(-18108.0, 8822.0, 30.0, 18.0)
TLO_H = zaravni(-18055.0, 8499.0, 36.0, 20.0)
d_rampa = udaljenost(X, Z, RAMPA)
d_bazen_rub = udaljenost(X, Z, BAZEN + BAZEN[:1])
u_bazenu = np.zeros((o.ny, o.nx), bool)
for i, j in zip(*np.nonzero(np.hypot(X + 18105, Z - 8812) < 40)):
    u_bazenu[i, j] = u_poligonu(X[i, j], Z[i, j], BAZEN)
o.H = np.where(u_bazenu, TLO - 1.4, o.H)

col = o.osnovne_boje()
okolo = np.hypot(X - M[0], Z - M[1]) < 90
n1 = o.sum_polje(okolo, 0.12)
trava = np.hypot(X + 18106, Z - 8822) < 34
col[trava, :3] = (np.array((0.24, 0.42, 0.10)) + n1[..., None] * 0.10)[trava]
col[d_bazen_rub < 2.0, :3] = (0.30, 0.29, 0.25)
col[u_bazenu, :3] = (0.05, 0.09, 0.02)
col[(np.hypot(X - M[0], Z - M[1]) < 13) & ~u_bazenu, :3] = (0.33, 0.31, 0.26)
o.teren(col)

m = kit.Mreza('Spomenik')
BETON, TAMNI, KREM, STAZA = (0.50, 0.49, 0.44), (0.24, 0.23, 0.20), (0.72, 0.50, 0.20), (0.36, 0.33, 0.27)


def kvad(cx, cz, h0, sx, sy, visina, ang, boja):
    m.kutija(cx, -cz, h0 - o.ZR, sx, sy, visina, ang, boja)


def ugao(dx, dz):
    return math.atan2(-dz, dx)


# --- bazen: popločan rub i maslinasto zelena voda ---------------------------------------------------
voda = [o.P(x, z, TLO - 0.35) for x, z in BAZEN]
o.objekat('Bazen', voda[::-1], [tuple(range(len(voda)))], kit.mat_boja('Korčanica · voda', (0.07, 0.15, 0.025), 0.05, 0, 0.03), 'Voda')
rub = zgusni(BAZEN + BAZEN[:1], 1.4)
for (ax, az), (bx, bz) in zip(rub[:-1], rub[1:]):
    kvad((ax + bx) / 2, (az + bz) / 2, TLO - 1.0, math.hypot(bx - ax, bz - az) * 0.92, 1.3, 1.15, ugao(bx - ax, bz - az), mijesaj(BETON, TAMNI, R.random() * 0.6))

# --- postolje: okrugla ploča na stubovima, ograda i stepenište -------------------------------------
PLATO = TLO + 4.0
NK = 48


def prsten(r, h):
    return [o.P(M[0] + r * math.cos(math.tau * i / NK), M[1] + r * math.sin(math.tau * i / NK), h) for i in range(NK)]


gore, dolje = prsten(9.5, PLATO), prsten(9.5, PLATO - 0.9)
m.poly(gore[::-1], (0.40, 0.38, 0.32))
for i in range(NK):
    j = (i + 1) % NK
    m.poly([dolje[i], dolje[j], gore[j], gore[i]], BETON)
for i in range(12):
    u = math.tau * i / 12
    kvad(M[0] + 8.2 * math.cos(u), M[1] + 8.2 * math.sin(u), TLO - 1.0, 0.8, 0.8, PLATO - TLO + 0.2, u, TAMNI)
for i in range(NK):                                        # niska ograda, otvorena prema rampi
    u = math.tau * (i + 0.5) / NK
    x, z = M[0] + 9.2 * math.cos(u), M[1] + 9.2 * math.sin(u)
    if (x - M[0]) * B[0] + (z - M[1]) * B[1] > 8.2: continue
    kvad(x, z, PLATO, 0.5, math.tau * 9.2 / NK, 1.0, -u, BETON)
kvad(M[0], M[1], PLATO, 3.4, 3.4, 0.5, ugao(*A), TAMNI)                 # kružni reljef u unutrašnjosti
for i in range(20):                                        # stepenište od ploče do tla (jugozapad)
    x, z = lok(0.0, -9.6 - i * 0.45)
    kvad(x, z, TLO - 0.3, 4.2, 0.5, max(0.3, (PLATO - TLO) * (1 - i / 20)), ugao(*A), BETON)

# --- dvije polukupole ----------------------------------------------------------------------------
mat_kupola = kit.mat_atribut('Korčanica · kupola', 0.85)
SIR, ZID_V, DUB = 5.4, 9.4, 6.0                           # pola širine, visina ravnog dijela, dubina


def obris(skala):
    pts = [(-SIR * skala, z) for z in np.linspace(0, ZID_V, 8)]
    pts += [(-SIR * skala * math.cos(f), ZID_V + SIR * skala * math.sin(f)) for f in np.linspace(0, math.pi, 28)[1:-1]]
    pts += [(SIR * skala, z) for z in np.linspace(ZID_V, 0, 8)]
    return pts


for strana in (-1, 1):
    verts, boje, faces = [], [], []

    def tacka(y, h, t, c):
        x, z = lok(strana * (2.8 + t), y)
        verts.append(o.P(x, z, PLATO - 0.9 + h)); boje.append(c)
        return len(verts) - 1

    def red(skala_sir, t, boja, unutrasnji=False):
        out = []
        for k_, (y, h) in enumerate(obris(1.0)):
            yy = y * skala_sir
            hh = ZID_V + (h - ZID_V) * skala_sir if h > ZID_V else h
            mrlja = noise.noise(Vector((yy * 1.1, t * 0.9, strana * 3.0))) + 0.5 * noise.noise(Vector((yy * 2.7, t * 2.2, hh * 0.08)))  # uspravni tragovi
            c = mijesaj(boja, TAMNI, min(0.85, max(0.0, mrlja) * (0.5 if unutrasnji else 1.3)))
            out.append(tacka(yy, hh, t, c))
        return out

    ND = 14
    vanjski = [red(max(0.06, math.sqrt(max(0.0, 1 - (i / ND) ** 2.4))), DUB * i / ND, BETON) for i in range(ND + 1)]
    celo = red(0.84, 0.0, (0.62, 0.60, 0.52))
    unutra_ = [red(0.84 * max(0.05, math.sqrt(max(0.0, 1 - (i / 8) ** 2))), 4.2 * i / 8, KREM, True) for i in range(1, 9)]
    nizovi = [(vanjski[i], vanjski[i + 1]) for i in range(ND)] + [(vanjski[0], celo), (celo, unutra_[0])] + [(unutra_[i], unutra_[i + 1]) for i in range(7)]
    for a, b in nizovi:
        for k_ in range(len(a) - 1):
            faces.append((a[k_], a[k_ + 1], b[k_ + 1], b[k_]))
    faces += [tuple(vanjski[-1]), tuple(unutra_[-1])]
    o.objekat_boje('Polukupola', verts, faces, boje, mat_kupola, 'Spomenik')

# --- rampa sa zidićima: od tla se penje do ploče ------------------------------------------------------
put = zgusni(RAMPA + [lok(0.0, 9.0)], 1.0)
duz = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(put[:-1], put[1:])])])
for n in range(len(put) - 1):
    (ax, az), (bx, bz) = put[n], put[n + 1]
    L = math.hypot(bx - ax, bz - az); ang = ugao(bx - ax, bz - az)
    h = TLO + 0.15 + (PLATO - TLO - 0.15) * float(glatko(duz[n] / duz[-1]))
    kvad((ax + bx) / 2, (az + bz) / 2, TLO - 0.8, L + 0.25, 4.6, h - TLO + 0.8, ang, (0.30, 0.33, 0.18) if n % 3 == 0 else (0.42, 0.39, 0.31))
    nx, nz = -(bz - az) / L, (bx - ax) / L
    for s_ in (-2.5, 2.5):
        kvad((ax + bx) / 2 + nx * s_, (az + bz) / 2 + nz * s_, TLO - 0.8, L + 0.3, 0.55, h - TLO + 1.9, ang, BETON)

# --- manja obilježja u šumi zapadno: dva nagnuta "panja" i grubi betonski znaci --------------------------
obiljezja = [(-18152.0, 8826.0), (-18168.0, 8850.0)]
staze_z = [lok(-9.0, -4.0), (-18132.0, 8836.0), (-18152.0, 8826.0), (-18168.0, 8850.0), (-18150.0, 8868.0), (-18124.0, 8862.0), lok(0.0, -18.0)]
for x, z in obiljezja:
    h = o.h_at(x, z) + o.ZR
    donji = [o.P(x + 3.4 * math.cos(math.tau * i / 20), z + 3.4 * math.sin(math.tau * i / 20), h - 0.3) for i in range(20)]
    gornji = [o.P(x + 3.0 * math.cos(math.tau * i / 20), z + 3.0 * math.sin(math.tau * i / 20), h + 1.7 + 0.9 * math.cos(math.tau * i / 20)) for i in range(20)]
    m.poly(gornji[::-1], (0.52, 0.50, 0.43))
    for i in range(20): m.poly([donji[i], donji[(i + 1) % 20], gornji[(i + 1) % 20], gornji[i]], BETON)
for x, z in ((-18140, 8848), (-18158, 8840), (-18178, 8836), (-18160, 8872), (-18136, 8870)):
    h = o.h_at(x, z) + o.ZR
    kvad(x, z, h - 0.3, 2.6, 1.2, 1.6 + R.random(), R.uniform(0, 3.1), BETON)
    kvad(x + 0.5, z + 0.3, h + 1.0, 1.2, 0.9, 1.0, R.uniform(0, 3.1), TAMNI)

# --- betonska staza od parkinga i staze među obilježjima --------------------------------------------------
staza = next(c['t'] for c in o.pod['ceste'] if c['v'] == 'path' and any(math.hypot(x + 18082, z - 8801) < 5 for x, z in c['t']))
for linija, sirina in ((staza, 3.0), (staze_z, 1.8)):
    g = zgusni([tuple(p) for p in linija], 2.0); o.zauzmi(g, 3.0)
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in g], sirina, 0.3, STAZA, pratiteren=True)

# --- napušteni hotel: stepenasta zgrada s praznim otvorima i crvenim kosim krovovima ---------------------
hc = (sum(p[0] for p in HOTEL) / 4, sum(p[1] for p in HOTEL) / 4)
du = (HOTEL[1][0] - HOTEL[0][0], HOTEL[1][1] - HOTEL[0][1]); L = math.hypot(*du)
U = (du[0] / L, du[1] / L); V = (U[1], -U[0])               # U duž zgrade, V prema parkingu (istok)
ANG = ugao(*U)
SIRINE = [46.0, 46.0, 38.0, 29.0, 20.0, 11.0]
KAT = 3.1
CRVENI = (0.36, 0.09, 0.045); SIVI = (0.45, 0.43, 0.38); RUPA = (0.025, 0.025, 0.025)
h0 = TLO_H - 0.3


def hp(u, v):
    return hc[0] + U[0] * u + V[0] * v, hc[1] + U[1] * u + V[1] * v


for n, w in enumerate(SIRINE):
    dub = 18.0 if n < 2 else 17.0 - (n - 2) * 1.6
    z0 = h0 + n * KAT
    x, z = hp(0, 0); kvad(x, z, z0, w, dub, KAT, ANG, mijesaj(SIVI, TAMNI, 0.25 * (n % 2)))
    kvad(x, z, z0 + KAT - 0.25, w + 0.8, dub + 1.4, 0.35, ANG, BETON)           # međuspratna ploča
    broj = max(2, int(w // 4.4))
    for i in range(broj):
        u = -w / 2 + w * (i + 0.5) / broj
        for v in (dub / 2, -dub / 2):
            x, z = hp(u, v); kvad(x, z, z0 + 0.45, w / broj - 1.0, 0.5, KAT - 0.9, ANG, RUPA)
            if R.random() < 0.22:                             # čađ nad izgorjelim prozorima
                x, z = hp(u + R.uniform(-0.4, 0.4), v * 1.012); kvad(x, z, z0 + KAT - 0.55, w / broj - R.uniform(0.9, 2.0), 0.35, R.uniform(0.8, 1.7), ANG, (0.07, 0.065, 0.055))
            if n >= 2 and v > 0:
                x, z = hp(u, v + 0.7); kvad(x, z, z0 + 0.35, w / broj - 0.7, 0.15, 0.9, ANG, SIVI)   # parapet balkona
    for e in (-1, 1):                                       # kosi crveni krov niz bočne stepenice
        if n + 1 >= len(SIRINE) or n < 1: continue
        a, b = w / 2 + 0.4, SIRINE[n + 1] / 2
        c = [(e * a, dub / 2), (e * a, -dub / 2), (e * b, -dub / 2), (e * b, dub / 2)]
        vis = [z0 + KAT, z0 + KAT, z0 + 2 * KAT + 0.6, z0 + 2 * KAT + 0.6]
        pts = [o.P(*hp(u, v), hh) for (u, v), hh in zip(c, vis)]
        m.poly(pts if e > 0 else pts[::-1], CRVENI)

        def na_krovu(f, g):                                   # f uz nagib, g po dubini
            dole = Vector(pts[0]).lerp(Vector(pts[1]), g); gore_ = Vector(pts[3]).lerp(Vector(pts[2]), g)
            return tuple(dole.lerp(gore_, f) + Vector((0, 0, 0.12)))
        for _ in range(R.randint(1, 2)):                      # izgorjele rupe u crijepu
            f, g = R.uniform(0.1, 0.55), R.uniform(0.08, 0.65)
            rupa = [na_krovu(f, g), na_krovu(f, g + 0.2), na_krovu(f + 0.28, g + 0.27), na_krovu(f + 0.36, g + 0.04)]
            m.poly(rupa if e > 0 else rupa[::-1], (0.045, 0.03, 0.022))
vrh = h0 + len(SIRINE) * KAT
x, z = hp(0, 0); kvad(x, z, vrh, 12.5, 11.0, 0.8, ANG, CRVENI)
for u in (-3.0, 2.5):
    x, z = hp(u, 0); kvad(x, z, vrh + 0.8, 1.1, 1.1, 2.4, ANG, TAMNI)

# --- parking pred hotelom -------------------------------------------------------------------------------
o.ploha(m, PARKING, (0.40, 0.35, 0.27))
for i, (x, z, a) in enumerate(((-18014, 8505, 0.5), (-18010, 8514, 0.5))):
    o.auto(m, x, z, a, [(0.55, 0.05, 0.03), (0.75, 0.75, 0.72)][i])
o.zauzmi([(x, z) for x in range(-18045, -17983, 3) for z in range(8440, 8563, 3) if u_poligonu(x, z, PARKING)], 4.0)
o.zauzmi([hp(u, v) for u in range(-26, 27, 4) for v in range(-14, 19, 4)], 3.0)
m.objekat(o.kolekcija('Spomenik'), kit.mat_atribut('Korčanica · beton', 0.9))

# --- putevi i jelova šuma ---------------------------------------------------------------------------------
o.putevi(preskoci=('path',))
o.zauzmi(zgusni(RAMPA, 2.0), 9.0)
o.zauzmi(obiljezja, 8.0)


def uslov(x, z, i, j):
    dx, dz = x - M[0], z - M[1]
    if math.hypot(x + 18106, z - 8820) < 27: return 0       # čistina oko bazena i spomenika
    if dx * B[0] + dz * B[1] > 0 and math.hypot(dx, dz) < 40: return 0 if R.random() < 0.75 else 0.7   # pogled sa sjeveroistoka
    return 1.0


o.suma(4.3, uslov, cetinari=0.72)
for _ in range(500):
    u = R.uniform(0, math.tau); r = R.uniform(24, 34)
    x, z = -18106 + r * math.cos(u), 8820 + r * math.sin(u)
    i, j = o.indeks(x, z)
    if not o.zauzeto[i, j]: o.sadi('grm', x, z, R.uniform(0.5, 1.1))
o.zavrsi()
