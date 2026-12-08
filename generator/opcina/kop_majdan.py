"""Detaljno ostrvo: površinski kop željezne rude kod Starog Majdana.

blender -b --python-exit-code 1 --python generator/opcina/kop_majdan.py
Obrisi ogoljelih etaža i prilaznih puteva precrtani su sa satelitskog snimka oko 44.8415, 16.5972
(2,17 m po tački ekrana). PROCJENA: visina etaža (6 m) i boje zemlje. Mašine i objekti nisu ucrtani jer ih na snimku nema.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, udaljenost, zgusni
from zajedno import u_lokalno
import pecina as pe

o = Ostrvo('kop-majdan', 89)
R = o.R; X, Z = o.X, o.Z
CX, CZ = u_lokalno(o.k, 44.8415, 16.5972)
MPP = 1299 / 600


def T(*p):
    return [(CX + (a - 400) * MPP, CZ + (b - 300) * MPP) for a, b in p]


# (obris na snimku, koliko je ogoljelo 0..1)
ETAZE = [
    (T((322, 102), (346, 104), (376, 124), (397, 140), (407, 170), (388, 200), (366, 206), (350, 186), (357, 171), (314, 166), (321, 130)), 1.0),
    (T((255, 130), (283, 128), (286, 150), (263, 164), (281, 190), (276, 215), (246, 226), (242, 200), (262, 181), (246, 168)), 0.95),
    (T((452, 234), (480, 244), (500, 254), (546, 260), (552, 290), (574, 300), (570, 326), (546, 341), (520, 342), (531, 310), (520, 285), (480, 272), (454, 250)), 0.9),
    (T((408, 207), (431, 207), (449, 230), (424, 237)), 0.85),
    (T((268, 320), (305, 311), (346, 370), (330, 401), (301, 431), (279, 424), (291, 390), (262, 384)), 0.55),
    (T((414, 258), (441, 264), (471, 309), (454, 321), (428, 292)), 0.55),
    (T((290, 160), (316, 168), (308, 196), (286, 188)), 0.7),
]
PUTEVI = [T((362, 5), (376, 22), (391, 42), (401, 70), (406, 102), (409, 160), (392, 176), (366, 168), (346, 150), (332, 130)),
          T((228, 262), (290, 281), (322, 322), (336, 350), (370, 370), (396, 405), (413, 432)),
          T((386, 190), (420, 215), (452, 245), (500, 268), (540, 300), (548, 330))]

f = np.zeros(X.shape); jac = np.zeros(X.shape)
for poli, k in ETAZE:
    m_ = pe.meko(X, Z, poli, 9.0)
    jac = np.maximum(jac, m_ * k)
    f = np.maximum(f, m_)
# etaže: visina se zaokružuje na stepenice od 6 m s kratkim strmim odsjecima
KORAK_E = 6.0
n1 = o.sum_polje(f > 0, 0.02)
v = (o.H + n1 * 3.0) / KORAK_E
stepenasto = (np.floor(v) + glatko((v - np.floor(v) - 0.62) / 0.34)) * KORAK_E - n1 * 3.0 - 2.0
o.H = o.H * (1 - f) + stepenasto * f

s1 = o.sum_polje(jac > 0.02, 0.035, 2.0); s2 = o.sum_polje(jac > 0.02, 0.13, 5.0)
gy, gx = np.gradient(o.H, o.S)
strmo = glatko((np.hypot(gx, gy) - 0.35) / 0.45)
ravno = np.array((0.44, 0.27, 0.16)) + s2[..., None] * np.array((0.18, 0.12, 0.08)) + np.clip(s1, 0, None)[..., None] * np.array((0.22, 0.20, 0.16))
odsjek = np.array((0.33, 0.15, 0.08)) + s2[..., None] * np.array((0.20, 0.11, 0.06))
zemlja = ravno * (1 - strmo[..., None]) + odsjek * strmo[..., None]
col = o.osnovne_boje()
col[o.C != 40, :3] = np.where((o.C != 40)[..., None], (0.19, 0.36, 0.12), 0)[o.C != 40]
vidljivo = np.clip(jac * (1.15 + 0.6 * s1), 0, 1)
pe.oboji(col, vidljivo, zemlja)
for put in PUTEVI:
    pe.oboji(col, glatko((6.0 - udaljenost(X, Z, put)) / 3.0), (0.56, 0.46, 0.33))
o.teren(col)

m = kit.Mreza('Putevi kopa')
for put in PUTEVI:
    g = zgusni(put, 3.0); o.zauzmi(g, 5.0)
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in g], 6.0, 0.35, (0.55, 0.47, 0.35), pratiteren=True)
m.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Kop · put', 0.95))
o.putevi(preskoci=('track',))

# gromade i hrpe jalovine po etažama
boje = ((0.30, 0.14, 0.08), (0.42, 0.24, 0.13), (0.22, 0.10, 0.07), (0.50, 0.38, 0.26))
mats = [kit.mat_boja('Kop · ruda %d' % i, c, 0.95, 0, 0) for i, c in enumerate(boje)]
for i, j in zip(*np.nonzero(vidljivo > 0.55)):
    if R.random() < 0.05:
        x, z = float(X[i, j]) + R.uniform(-1, 1), float(Z[i, j]) + R.uniform(-1, 1)
        r = R.uniform(0.5, 2.0) if R.random() < 0.92 else R.uniform(2.2, 3.8)
        o.grudva((x, -z, o.h_at(x, z) + r * 0.15), r, mats[R.randrange(4)], 0.6, 0.4)

o.zauzeto |= vidljivo > 0.35
o.suma(5.4, lambda x, z, i, j: 1.0 - 0.5 * jac[i, j], cetinari=0.04)
for i, j in zip(*np.nonzero((jac > 0.02) & (vidljivo < 0.75))):   # šiblje koje zarasta rubove
    if R.random() < 0.10:
        o.sadi('grm', float(X[i, j]) + R.uniform(-1.5, 1.5), float(Z[i, j]) + R.uniform(-1.5, 1.5), R.uniform(0.5, 1.4))
o.zavrsi()
