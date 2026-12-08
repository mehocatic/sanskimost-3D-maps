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


