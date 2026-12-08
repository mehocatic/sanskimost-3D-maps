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
w.objekat(o.kolekcija('Voda'), pe.mat_vode(o, 'voda', 0.12))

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

