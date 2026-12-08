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

