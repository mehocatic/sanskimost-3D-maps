# Faza znamenitosti (generator): katolička crkva Uznesenja Blažene Djevice Marije u Banjalučkoj,
# po Google satelitu i fotografijama posjetilaca (2019–2022).
# - zidovi od žute fasadne opeke sa svijetlim pilastrima, lučni prozori, brod pod crvenim crijepom
# - zvonik na sredini pročelja (prema Banjalučkoj) s tamnim šiljatim krovom i križem
# - ulazni trijem na dva stuba, poligonalna apsida, otvorena betonska lođa na sjeveroistočnoj strani
# - travnjak, staza do ulaza i drvena ograda uz cestu
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Katolička crkva')
m = kit.Mreza('Katolička crkva')

OPEKA = boja('#cda566'); SVIJETLO = boja('#d8d2c2'); SOKL = boja('#8f877a'); CRIJEP = boja('#a2483a')
CRIJEP_T = boja('#8c3d32'); LIM = boja('#454b57'); LIM_T = boja('#383d48'); STAKLO = boja('#3f4a59')
BIJELO = boja('#f1efe8'); BETON = boja('#aaa69c'); DRVO = boja('#8a6f52'); STAZA = boja('#b9b4aa'); KRIZ = boja('#55585e')

F = B((461.6, -253.8))                                   # sredina pročelja (uz cestu)
u = (B((475.6, -234.6)) - F).normalized()                # od pročelja prema apsidi
v = Vector((-u.y, u.x))
if v.x < 0: v = -v                                       # v prema sjeveroistoku (lođa)
ang = math.atan2(u.y, u.x)
def W(a, b, z=None):
    p = F + u * a + v * b
    return (p.x, p.y) if z is None else (p.x, p.y, z)
z0 = min(zt(*W(a, b)) for a in (0, 11, 22) for b in (-6, 6))
def P4(a0, a1, b0, b1):
    return smjer_ccw([Vector(W(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])

def lucni(p, t, n, sir, vis, z, okvir_rgb=SVIJETLO, staklo=STAKLO):
    """lučni prozor: sredina dna p, smjer zida t, normala n"""
    def oblik(s, h, van):
        r = s / 2; pts = [(-r, 0), (r, 0), (r, h - r)]
        pts += [(r * math.cos(i * math.pi / 8), h - r + r * math.sin(i * math.pi / 8)) for i in range(1, 8)]
        pts += [(-r, h - r)]
        return [(p[0] + t.x * a + n.x * van, p[1] + t.y * a + n.y * van, z + c) for a, c in pts]
    obje_strane(m, oblik(sir + 0.3, vis + 0.15, 0.05), okvir_rgb)
    obje_strane(m, oblik(sir, vis, 0.09), staklo)

def kriz(p, z, vis, t, deb=0.14, rgb=KRIZ):
    greda(m, (p[0], p[1], z), (p[0], p[1], z + vis), deb, rgb)
    d = t * vis * 0.28
    greda(m, (p[0] - d.x, p[1] - d.y, z + vis * 0.68), (p[0] + d.x, p[1] + d.y, z + vis * 0.68), deb, rgb)

