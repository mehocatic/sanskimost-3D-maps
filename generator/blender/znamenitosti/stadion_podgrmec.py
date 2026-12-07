# Faza znamenitosti (generator): Stadion NK Podgrmeč (Ulica Muse Ćazima Ćatića 24). Po satelitu i
# fotografijama s Google karata (2021, 2023, 2026): natkrivena tribina sa zelenim krovom i kremastim
# zidom sa zelenim poljima na zapadu, izlizana trava pred golovima, visoke mreže za lopte na sjeveru,
# zid s reklamama na istoku i pomoćni teren s umjetnom travom na sjeverozapadu.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Stadion Podgrmeč')
rnd = random.Random(1946)
m = kit.Mreza('Stadion Podgrmec')

BIJELO = boja('#eeece5'); TAMNO = boja('#33353a'); CRTA = boja('#e6e6da'); KREM = boja('#e3dcc0')
ZELENI_KROV = boja('#2f6a52'); ZELENA = boja('#3c7a52'); OGRADA = boja('#3d4a45'); BETON = boja('#b1aea4')
TRAVA = (boja('#66903f'), boja('#6f9a45')); ZEMLJA = boja('#a08a62'); STUB = boja('#d8c63a')
LIM = boja('#9ca0a4'); UMJETNA = (boja('#3f7f47'), boja('#468a4e'))

SR = [B(p) for p in ((298, 407), (348, 502), (402, 474), (352, 379))]
O = SR[0]; U = SR[1] - SR[0]; V = SR[3] - SR[0]; LU, LV = U.length, V.length; uu, vv = U / LU, V / LV

def T(s, t): return O + uu * s + vv * t                    # s: od sjevera na jug, t: od tribine na istok
def lok(s, t):
    q = T(s, t); return (q.x, -q.y)
def na_travi(pts, rgb, dz):
    Q = smjer_ccw([T(s, t) for s, t in pts]); ploha_po_terenu(m, Q, lambda p: zt(p.x, p.y) + dz, rgb, 3.0)

ocisti_zelenilo(lambda t: unutra(smjer_ccw([T(-9, -13), T(LU + 5, -13), T(LU + 5, LV + 5), T(-9, LV + 5)]), t))
na_travi([(-8, -3), (LU + 3, -3), (LU + 3, LV + 3), (-8, LV + 3)], TRAVA[0], 0.035)
pruga = (LU - 4) / 14
for i in range(14):
    na_travi([(2 + i * pruga, 2), (2 + (i + 1) * pruga, 2), (2 + (i + 1) * pruga, LV - 2), (2 + i * pruga, LV - 2)],
             TRAVA[i % 2], 0.05)
m.objekat(col, kit.mat_atribut('Stadion Podgrmeč · boje', 0.85))
log('stadion Podgrmeč')
