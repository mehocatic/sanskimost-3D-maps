"""Detaljna ostrva dviju seoskih škola: područna škola Usorci i osnovna škola "Josif Pančić".

blender -b --python-exit-code 1 --python generator/opcina/skole.py -- usorci|pancic
Tlocrt škole je iz OSM-a, igralište prema satelitskom snimku. Fotografije pročelja nisu nađene:
visina, boje, prozori, ulaz, ograda i jarbol su PROCJENA.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

IME = sys.argv[sys.argv.index('--') + 1]
o = Ostrvo(IME, 53)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2, (o.zs[0] + o.zs[-1]) / 2


def rel(*p):
    return [(CX + a, CZ + b) for a, b in p]


PODACI = {
    'usorci': dict(zgrada=rel((6, -2), (-13, 5), (-14, 4), (-22, 7), (-26, -3), (2, -13)),
                   igraliste=rel((-8, 6), (10, 3), (21, 46), (2, 50)), pijesak=rel((24, 19), (38, 14), (42, 71), (27, 73)),
                   ulaz=(0.35, 1.0)),
    'pancic': dict(zgrada=rel((2, 9), (-1, 1), (1, 1), (-1, -6), (11, -10), (13, -3), (17, -4), (20, 4)),
                   igraliste=rel((-62, 55), (-38, 60), (-46, 92), (-70, 85)), pijesak=None,
                   ulaz=(-0.3, -1.0)),
}[IME]

zx, zz, du, dv, ang = selo.pravougaonik(PODACI['zgrada'])
TLO = selo.ravnaj(o, zx, zz, du * 0.8, du * 0.8 + 14)
igr = PODACI['igraliste']
ix, iz = sum(p[0] for p in igr) / 4, sum(p[1] for p in igr) / 4
HI = selo.ravnaj(o, ix, iz, 24, 38)
o.teren(o.osnovne_boje())

