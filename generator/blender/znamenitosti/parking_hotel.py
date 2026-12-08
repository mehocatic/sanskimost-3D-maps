# Faza znamenitosti (generator): ograđeni parking iza Hotel Centra s naplatnom kućicom i rampom,
# po satelitu i Street Viewu (Ulica Muharema-Dide Hrnčića).
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Parking iza Hotela Centar'); m = kit.Mreza('Parking hotel')
rnd = random.Random(1972)
# uglovi (x, z): SZ i SI uz sivi blok, JI i JZ uz ulicu
SZ, SI, JI, JZ = Vector((-247.0, 137.2)), Vector((-212.5, 116.5)), Vector((-201.5, 131.0)), Vector((-238.0, 155.0))
BIJELA = boja('#e8e6df'); STUB = boja('#4d5256')

def u_lotu(a, b):
    """a od zapada prema istoku, b od bloka prema ulici (0..1)"""
    p = SZ.lerp(SI, a).lerp(JZ.lerp(JI, a), b); return (p.x, p.y)

def tl(p, h=0.0):
    q = B(p); return (q.x, q.y, zt(q.x, q.y) + h)

podloga(m, [u_lotu(0, 0), u_lotu(1, 0), u_lotu(1, 1), u_lotu(0, 1)], boja('#77777a'), 0.14)

# parkirna mjesta: red uz blok i red uz ulicu, među njima prolaz
BROJ = 14
for b0, b1 in ((0.03, 0.31), (0.69, 0.97)):
    od = 0.06 if b0 > 0.5 else 0.02
    for j in range(BROJ + 1):
        a = od + (0.98 - od) * j / BROJ
        greda(m, tl(u_lotu(a, b0), 0.17), tl(u_lotu(a, b1), 0.17), 0.12, BIJELA)
    for j in range(BROJ):
        a = od + (0.98 - od) * (j + 0.5) / BROJ
        if rnd.random() < 0.6:
            p, q = B(u_lotu(a, b0)), B(u_lotu(a, b1)); s = (p + q) / 2
            auto(m, s, math.atan2(q.y - p.y, q.x - p.x) + (math.pi if rnd.random() < 0.5 else 0),
                 zt(s.x, s.y) + 0.16, AUTA[rnd.randrange(len(AUTA))])

# ograda od tankih stubića s dvije žice uz ulicu, istočnu stranu i blok; zapadno je ulaz
ograda(m, [u_lotu(0.0, 0.76), u_lotu(0.0, 1.0), u_lotu(1.0, 1.0), u_lotu(1.0, 0.0), u_lotu(0.0, 0.0),
           u_lotu(0.0, 0.24)], 1.15, STUB, 2.6, (0.55, 1.0), 0.05)

# rasvjetni stubovi
for a, b in ((0.25, 1.0), (0.62, 1.0), (0.9, 0.0), (0.4, 0.0)):
    x, y, z = tl(u_lotu(a, b))
    greda(m, (x, y, z), (x, y, z + 5.2), 0.14, boja('#9a9fa3'))
    m.kutija(x, y, z + 5.2, 0.55, 0.35, 0.25, 0.5, boja('#e6e8e8'))
