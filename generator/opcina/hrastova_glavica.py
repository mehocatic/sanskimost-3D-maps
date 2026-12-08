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

