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


