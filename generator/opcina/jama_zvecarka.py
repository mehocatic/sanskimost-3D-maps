"""Detaljno ostrvo: spomen-obilježje Jama Zvečarka uz regionalnu cestu Lušci Palanka - Bosanska Krupa.

blender -b --python-exit-code 1 --python generator/opcina/jama_zvecarka.py
Izgled prema fotografijama (RTV Sana 2024, Radio BK 2024, RTV USK 2026) i Google Street Viewu: okrugli paviljon sa
srebrnom rebrastom kupolom i alemom, kameni zid s lučnim izrezom (iznutra siv, s bijelim ljiljanom i tamnom pločom),
dva kamena stuba, plato sa sivom ogradom s ljiljanima; iza, niže, kamenim stepenicama do ozidanog otvora.
Položaj paviljona (44.77702, 16.34923) dobijen je presjekom dva pogleda sa ceste; cesta iz OSM-a.
Procjene: mjere, tačan raspored stuba i zida, položaj stepenica i otvora jame. Natpisi se namjerno ne ispisuju.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni

o = Ostrvo('jama-zvecarka', 31)
R = o.R; X, Z = o.X, o.Z

P0 = (-25086.8, -1147.6)                                   # sredina paviljona
W = (0.90, 0.44)                                           # strana na kojoj je zid (istok-jugoistok)
J = (-0.35, -0.94)                                         # od paviljona prema otvoru jame (nizbrdo)
OTVOR = (P0[0] + J[0] * 11.0, P0[1] + J[1] * 11.0)
KAMEN = [(0.40, 0.38, 0.33), (0.50, 0.47, 0.40), (0.31, 0.30, 0.27), (0.46, 0.40, 0.30)]
BETON, SIVA, SREBRO, SREBRO2 = (0.60, 0.59, 0.55), (0.36, 0.37, 0.38), (0.62, 0.68, 0.74), (0.42, 0.50, 0.58)


def od(c, r, kut):
    return c[0] + r * math.cos(kut), c[1] + r * math.sin(kut)


KW = math.atan2(W[1], W[0])
KJ = math.atan2(J[1], J[0])

