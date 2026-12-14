"""Detaljno ostrvo: most preko Sane u Vrhpolju i spomen-obilježje na njegovom sjevernom kraju.

blender -b --python-exit-code 1 --python generator/opcina/vrhpolje_most.py
Prema Street Viewu i satelitu: betonski most magistralnog puta sa zahrđalom čeličnom ogradom; na sjeveroistočnom
kraju betonska skulptura (kosi klin koji prelazi u uspravno krilo) na ploči i visok jarbol.
PROCJENA: visina skulpture (oko 3 m), širina rijeke, stubovi mosta. Natpisi se ne ispisuju.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, udaljenost, zgusni
import pecina as pe
import selo

o = Ostrvo('vrhpolje-most', 71)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2, (o.zs[0] + o.zs[-1]) / 2


def rel(a, b):
    return (CX + a, CZ + b)


SANA = [rel(*p) for p in ((230, 86), (173, 61), (56, 10), (-5, -20), (-70, -55), (-182, -88), (-230, -100))]
PUT = [rel(*p) for p in ((-70, 151), (-33, 63), (-13, 13), (17, -55), (38, -101), (55, -140), (59, -180), (60, -215))]
d = udaljenost(o.X, o.Z, SANA)
VODA = float(np.percentile(o.H[d < 14], 15)) - 0.8
OBALA = VODA + 3.4
o.H = np.where(d < 40, np.minimum(o.H, OBALA) * (1 - glatko((40 - d) / 12)) + OBALA * glatko((40 - d) / 12), o.H)
korito = glatko((27 - d) / 9)
o.H = o.H * (1 - korito) + (VODA - 2.0) * korito
# zaravan uz sjeverni kraj mosta
K_J, K_S = rel(-23, 36), rel(24, -71)                      # krajevi mosta
SP = rel(32, -69)                                          # spomen-obilježje
HM = OBALA + 0.9
for kraj in (K_J, K_S, SP):
    f = glatko((20 - np.hypot(o.X - kraj[0], o.Z - kraj[1])) / 12) * (1 - korito)
    o.H = o.H * (1 - f) + HM * f
col = o.osnovne_boje()
col[d < 29, :3] = (0.46, 0.40, 0.28)
col[d < 22, :3] = (0.14, 0.20, 0.12)
o.teren(col)

w = kit.Mreza('Rijeka')
voda = zgusni(SANA, 5.0)
voda = [p for p in voda if o.u_okviru(*p, 1)]
kit.traka(w, [(x, -z, VODA - o.ZR) for x, z in voda], 46.0, 0.0, (0.03, 0.16, 0.14), pratiteren=False)
w.objekat(o.kolekcija('Voda'), kit.mat_voda())          # ista boja kao rijeka u oštrom sloju (tamna voda ostrva se vidjela kao zaplata)

# --- put i most --------------------------------------------------------------------------------------
m = kit.Mreza('Most')
cijeli = zgusni(PUT, 2.0)
du_ = [0.0]
for a, b in zip(cijeli[:-1], cijeli[1:]):
    du_.append(du_[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
s_j = du_[min(range(len(cijeli)), key=lambda i: math.dist(cijeli[i], K_J))]
s_s = du_[min(range(len(cijeli)), key=lambda i: math.dist(cijeli[i], K_S))]


def visina_puta(i):
    x, z = cijeli[i]
    teren = o.h_at(x, z) + o.ZR
    if s_j <= du_[i] <= s_s: return HM + 0.35
    f = min(1.0, min(abs(du_[i] - s_j), abs(du_[i] - s_s)) / 25.0)
    return max(teren + 0.25, (HM + 0.35) * (1 - f) + (teren + 0.25) * f)      # put ne tone u nasip


tacke = [(x, z, visina_puta(i)) for i, (x, z) in enumerate(cijeli) if o.u_okviru(x, z, 1)]
kit.traka(m, [(x, -z, h - o.ZR) for x, z, h in tacke], 8.4, 0.0, (0.17, 0.17, 0.17), pratiteren=False)


def uz_put(pomak):
    out = []
    for i, (x, z, h) in enumerate(tacke):
        a = tacke[max(i - 1, 0)]; b = tacke[min(i + 1, len(tacke) - 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        out.append((x - (b[1] - a[1]) / L * pomak, z + (b[0] - a[0]) / L * pomak, h))
    return out


for pomak in (-3.5, 3.5):
    kit.traka(m, [(x, -z, h - o.ZR + 0.03) for x, z, h in uz_put(pomak)], 0.18, 0.0, (0.85, 0.85, 0.82), pratiteren=False)
kit.traka(m, [(x, -z, h - o.ZR + 0.03) for x, z, h in tacke], 0.14, 0.0, (0.85, 0.85, 0.82), pratiteren=False)
HRDJA = (0.34, 0.13, 0.04)

def na_mostu(p):
    ex, ez = K_S[0] - K_J[0], K_S[1] - K_J[1]
    return -0.02 <= ((p[0] - K_J[0]) * ex + (p[1] - K_J[1]) * ez) / (ex * ex + ez * ez) <= 1.02


for strana in (-1, 1):
    plocnik = [p for p in uz_put(strana * 4.9) if na_mostu(p)]
    for a, b in zip(plocnik[:-1], plocnik[1:]):
        pe.greda(m, (a[0], -a[1], a[2] - o.ZR - 0.55), (b[0], -b[1], b[2] - o.ZR - 0.55), 1.3, 0.75, (0.52, 0.50, 0.46))
    ograda = [p for p in uz_put(strana * 5.45) if na_mostu(p)]
    for a, b in zip(ograda[:-1], ograda[1:]):
        m.kutija(a[0], -a[1], a[2] - o.ZR, 0.14, 0.14, 1.15, math.atan2(-(b[1] - a[1]), b[0] - a[0]), HRDJA)
        for h in (0.6, 1.1):
            pe.greda(m, (a[0], -a[1], a[2] - o.ZR + h), (b[0], -b[1], b[2] - o.ZR + h), 0.1, 0.12, HRDJA)
smjer = (K_S[0] - K_J[0], K_S[1] - K_J[1]); L = math.hypot(*smjer)
ang = math.atan2(-smjer[1], smjer[0])
kit.traka(m, [(p[0], -p[1], HM + 0.3 - o.ZR - 0.9) for p in (K_J, K_S)], 8.8, 0.0, (0.30, 0.29, 0.27), pratiteren=False)
for f in (0.2, 0.4, 0.6, 0.8):
    x, z = K_J[0] + smjer[0] * f, K_J[1] + smjer[1] * f
    m.kutija(x, -z, VODA - o.ZR - 2.5, 1.6, 7.0, HM - VODA + 2.0, ang, (0.46, 0.44, 0.40))

# --- spomen-obilježje: ploča, kosi klin i uspravno krilo -----------------------------------------------
BETON, TAMNI = (0.52, 0.52, 0.50), (0.05, 0.05, 0.06)
h0 = o.h_at(*SP) + 0.05
F = (-smjer[1] / L, smjer[0] / L)
if F[0] > 0: F = (-F[0], -F[1])                            # kosa strana gleda na put (zapad)
T = (-F[1], F[0])


def S(v, u, h):
    """v prema putu, u uz put, h iznad ploče"""
    return (SP[0] + F[0] * v + T[0] * u, -(SP[1] + F[1] * v + T[1] * u), h0 + h)


def prizma(profil, sirina, boja):
    """profil [(v, h)] izvučen po širini"""
    for u in (-sirina / 2, sirina / 2):
        p = [S(v, u, h) for v, h in profil]
        m.poly(p, boja); m.poly(p[::-1], boja)
    for (va, ha), (vb, hb) in zip(profil, profil[1:] + profil[:1]):
        p = [S(va, -sirina / 2, ha), S(vb, -sirina / 2, hb), S(vb, sirina / 2, hb), S(va, sirina / 2, ha)]
        m.poly(p, boja); m.poly(p[::-1], boja)


prizma([(-1.4, -0.3), (3.6, -0.3), (3.6, 0.18), (-1.4, 0.18)], 3.4, (0.60, 0.59, 0.55))
prizma([(-0.5, 0.18), (1.8, 0.18), (2.0, 0.55), (1.7, 0.9), (0.1, 1.75), (-0.5, 1.9)], 1.5, BETON)
prizma([(-0.55, 1.2), (-0.05, 1.2), (-0.05, 3.3), (-0.42, 3.35)], 0.55, BETON)
p = [S(v, u, h) for v, u, h in ((1.52, -0.55, 1.01), (1.52, 0.55, 1.01), (0.35, 0.55, 1.64), (0.35, -0.55, 1.64))]
p = [(x, y, z + 0.03) for x, y, z in p]
m.poly(p, TAMNI); m.poly(p[::-1], TAMNI)
selo.zastava(o, m, SP[0] - F[0] * 1.9 + T[0] * 0.8, SP[1] - F[1] * 1.9 + T[1] * 0.8, h0 + o.ZR, 10.0,
             ((0.03, 0.08, 0.35), (0.80, 0.62, 0.05)))
m.objekat(o.kolekcija('Spomen'), kit.mat_atribut('Vrhpolje most · spomen i most', 0.7))

# --- ostali putevi, kuće, zelenilo ---------------------------------------------------------------------
o.pod = dict(o.pod, ceste=[c for c in o.pod['ceste'] if not any(math.dist(p, K_J) < 12 or math.dist(p, rel(17, -55)) < 3 for p in c['t'])])
o.putevi()
o.zauzmi([(x, z) for x, z, h in tacke], 7.0)
o.zauzmi([(SP[0] + a, SP[1] + b) for a in range(-8, 9, 2) for b in range(-8, 9, 2)], 1.5)
o.zauzeto |= d < 25
selo.kuce(o)
selo.zelenilo(o, korak=4.4)
for x, z in zgusni(SANA, 3.5):                              # vrbe i šiblje po obalama
    for strana in (-1, 1):
        px, pz = x + o.R.uniform(-2, 2) + 0.45 * strana * o.R.uniform(24, 34), z + strana * o.R.uniform(22, 30)
        i, j = o.indeks(px, pz)
        if o.u_okviru(px, pz, 4) and 23 < d[i, j] < 36 and not o.zauzeto[i, j]:
            o.sadi('grm' if o.R.random() < 0.5 else 'listopadno', px, pz, o.R.uniform(0.5, 0.95))
o.zavrsi()
