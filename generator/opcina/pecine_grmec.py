"""Detaljna ostrva manjih pećina (Kerkezova, Dvogrla, Čelić) i izvora Japre.

blender -b --python-exit-code 1 --python generator/opcina/pecine_grmec.py -- kerkezova|dvogrla|celic|japra-izvor
Položaji su iz OSM-a. Poznato iz izvora: Kerkezova pećina je na strani vrtače, ulaz oko 10 m od puta
(bs.wikipedia); Dvogrla se grana u dva smjera, pa ima dva otvora (reprezent.ba); Japra izvire ispod Grmeča.
Fotografije ulaza nisu nađene: oblik stijene i otvora, vrtača i vrelo su PROCJENA.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, udaljenost, zgusni
from zajedno import u_lokalno
import pecina as pe

IME = sys.argv[sys.argv.index('--') + 1]
o = Ostrvo(IME, 83)
R = o.R
# geografski položaj, smjer u koji stijena gleda (x istok, z jug), visina i širina stijene, otvori (u, pola, visina)
PODACI = {
    'kerkezova': ((44.74844, 16.40885), (1.0, -0.35), 9.0, 26.0, ((0.0, 2.6, 4.2),), 7.0),
    'dvogrla': ((44.64999, 16.59853), None, 11.0, 32.0, ((-6.0, 2.0, 4.6), (6.5, 1.8, 3.8)), 3.0),
    'celic': ((44.66088, 16.59271), None, 9.5, 24.0, ((0.0, 1.9, 3.4),), 3.0),
    'japra-izvor': ((44.77738, 16.40246), (-0.74, 0.67), 8.0, 28.0, ((0.0, 2.8, 2.2),), 0.0),
}
(LAT, LON), SMJER, VIS, SIR, OTVORI, VRTACA = PODACI[IME]
CX, CZ = u_lokalno(o.k, LAT, LON)
if SMJER is None:                                          # stijena gleda niz padinu
    i, j = o.indeks(CX, CZ)
    n = int(20 / o.S)
    gz = (o.H[i + n, j] - o.H[i - n, j]); gx = (o.H[i, j + n] - o.H[i, j - n])
    L_ = math.hypot(gx, gz) or 1.0
    SMJER = (-gx / L_, -gz / L_)
F = pe.Okvir(CX, CZ, *SMJER)
U = ((o.X - CX) * F.r[0] + (o.Z - CZ) * F.r[1])
D = -((o.X - CX) * F.f[0] + (o.Z - CZ) * F.f[1])
POD = float(o.H[o.indeks(*F.xz(0, -6))]) - VRTACA

