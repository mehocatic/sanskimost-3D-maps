"""Detaljno ostrvo: spomenik poginulim borcima i civilnim žrtvama u Vrhpolju, uz sportski centar.

blender -b --python-exit-code 1 --python generator/opcina/vrhpolje.py
Prema fotografiji i satelitu (Google Maps, 44.66958, 16.74835): stepenasti plato, niz tamnih ploča i visoka
sivo-bijela trouglasta stela (vrh nadolje) s izrezanim ljiljanom, jarboli sa zastavama; jugoistočno ograđeno
igralište s tribinama. PROCJENA: mjere stele i ploča, boje igrališta. Imena i natpisi se namjerno ne ispisuju.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

o = Ostrvo('vrhpolje', 67)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2, (o.zs[0] + o.zs[-1]) / 2


def rel(*p):
    return [(CX + a, CZ + b) for a, b in p]


PLATO = rel((-11, -1), (0.5, -9), (10, 3), (-0.5, 12))
IGRALISTE = rel((1, 14), (26, -7), (42, 27), (19, 46))
DJECIJE = rel((5, -10), (16, -15), (23, -4), (11, 1))
TLO = selo.ravnaj(o, CX + 12, CZ + 12, 38, 56)
o.teren(o.osnovne_boje())
o.putevi()
m = kit.Mreza('Spomenik')

