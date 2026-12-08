# Faza znamenitosti (generator): žuta zgrada na Trgu ljiljana (ZiraatBank, w1080811874), po Google
# Street Viewu (avgust 2024).
# - široko okruglo pročelje: dva sprata stakla u žutoj rešetki
# - crveni pojas s bijelim natpisom ZiraatBank nad zastakljenim prizemljem
# - plitka segmentna kupola od sivog stakla s tamnim rebrima
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('ZiraatBank')
m = kit.Mreza('ZiraatBank')

ZUTA = boja('#e8b51c'); ZUTA_T = boja('#c99a12'); STAKLO = boja('#3d4c55'); CRVENA = boja('#c8161e')
BIJELO = boja('#efeee8'); SOKL = boja('#d9d7d0'); KUPOLA = boja('#8e969b'); KUPOLA_T = boja('#767e85'); REBRO = boja('#4a4f55')

C = B((22.3, 222.4)); R, N = 7.7, 28
def krug(r, z, i):
    a = 2 * math.pi * i / N
    return (C.x + r * math.cos(a), C.y + r * math.sin(a), z)
z0 = min(zt(*krug(R, 0, i)[:2]) for i in range(N))
DRUM = [Vector(krug(R, 0, i)[:2]) for i in range(N)]
STRAGA = smjer_ccw([B(p) for p in ((28.3, 228.0), (18.7, 231.8), (16.8, 227.0), (28.0, 217.0), (30.8, 216.8))])
P1, P2, VRH = 3.9, 6.8, 9.7                                  # podovi spratova i vijenac

