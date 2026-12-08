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

# ============================================ naplatna kućica i rampa ====================================
p = B(u_lotu(0.06, 0.74)); z = zt(p.x, p.y) + 0.14
ang = math.atan2(-(SI.y - SZ.y), SI.x - SZ.x)
m.kutija(p.x, p.y, z, 2.3, 2.0, 1.0, ang, BIJELA)
m.kutija(p.x, p.y, z + 1.0, 2.2, 1.9, 1.15, ang, boja('#526978'))
u = Vector((math.cos(ang), math.sin(ang))); v = Vector((-u.y, u.x))
for su in (-1.1, 1.1):
    for sv in (-0.95, 0.95):
        q = p + u * su + v * sv; m.kutija(q.x, q.y, z + 1.0, 0.14, 0.14, 1.15, ang, BIJELA)
m.kutija(p.x, p.y, z + 2.15, 2.35, 2.05, 0.45, ang, BIJELA)
m.kutija(p.x, p.y, z + 2.6, 3.0, 2.7, 0.14, ang, boja('#b9bcbd'))
q = p - u * 1.18; m.kutija(q.x, q.y, z + 0.5, 0.05, 0.8, 1.2, ang, boja('#4f9a45'))     # zeleni plakat
m.kutija(q.x - u.x * 0.02, q.y - u.y * 0.02, z + 1.1, 0.04, 0.5, 0.45, ang, boja('#f0c733'))
oznaka_p = (p.x - u.x * 1.25, p.y - u.y * 1.25, z + 2.37)
tekst(col, 'Natpis PARKING', 'PARKING', oznaka_p, -u, 0.34, 1.9, boja('#1d4f9c'), 0.5)

# rampa preko ulaza: postolje kraj kućice i crveno-bijela motka
a = B(u_lotu(0.02, 0.66)); b = B(u_lotu(0.02, 0.28)); za = zt(a.x, a.y) + 0.14
m.kutija(a.x, a.y, za, 0.45, 0.45, 1.1, ang, boja('#d8a124'))
for j in range(10):
    p0, p1 = a.lerp(b, j / 10), a.lerp(b, (j + 1) / 10)
    greda(m, (p0.x, p0.y, za + 1.0), (p1.x, p1.y, za + 1.0), 0.14, boja('#c4302b') if j % 2 == 0 else BIJELA)

# modri znak parkinga na ulazu
x, y, z = tl(u_lotu(-0.02, 0.2))
greda(m, (x, y, z), (x, y, z + 2.4), 0.1, STUB)
m.kutija(x, y, z + 2.4, 0.08, 0.8, 0.8, ang, boja('#1d4f9c'))
tekst(col, 'Natpis P', 'P', (x - u.x * 0.07, y - u.y * 0.07, z + 2.8), -u, 0.6, 0.6, boja('#ffffff'), 0.5)

m.objekat(col, kit.mat_atribut('Parking hotel · boje', 0.85))
log('Parking iza Hotela Centar s naplatnom kućicom')
