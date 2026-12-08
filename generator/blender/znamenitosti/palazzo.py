# Faza znamenitosti (generator): Club Palazzo (w227926269), po Street Viewu (avgust 2024), fotografijama
# i korisnikovom opisu.
# - na Ključkoj: crvena jednospratnica s natpisom "club palazzo", tamni zastakljeni ulaz i smeđa vrata
# - iza nje duga sala pod kosim krovom prema Sani
# - na riječnoj strani betonska terasa na stubovima, s ogradom, stolovima i crnim krovom
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Club Palazzo')
m = kit.Mreza('Club Palazzo')

CRVENA = boja('#a93a30'); CRVENA_T = boja('#8e2f28'); KREM = boja('#d9c39a'); SOKL = boja('#7d6f62')
STAKLO = boja('#34404c'); OKVIR = boja('#43291c'); ROLETA = boja('#9a7a55'); BIJELO = boja('#ece7da')
ZID = boja('#d6cdbd'); KROV = boja('#6e4a40'); KROV_T = boja('#5d3e36'); BETON = boja('#aaa79f'); BETON_T = boja('#8c8981')
CRNA = boja('#1f2022'); STOL = boja('#cfc6b4')

F = B((12.75, 250.4))                                        # sredina pročelja na Ključkoj
G = B((-33.7, 270.3))                                        # sredina kraja prema Sani
u = (G - F).normalized(); v = Vector((-u.y, u.x)); DUZ = (G - F).length
ang = math.atan2(u.y, u.x)
def W(a, b, z=None):
    p = F + u * a + v * b
    return (p.x, p.y) if z is None else (p.x, p.y, z)
def P4(a0, a1, b0, b1):
    return smjer_ccw([Vector(W(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
z0 = min(zt(*W(a, b)) for a in (1.5, 11.0) for b in (-5.5, 5.5))

