# Faza znamenitosti (generator): dvorište naselja "Domet" po satelitu i Street Viewu: ograđeni betonski
# teren za igru, dječije igralište, popločani parkinzi s autima i niz garaža s kontejnerima.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import klupa
from zajedno import log

col = kolekcija('Naselje Domet · dvorište'); m = kit.Mreza('Domet dvorište')
rnd = random.Random(1984)

def tl(p, h=0.0):
    q = B(p); return (q.x, q.y, zt(q.x, q.y) + h)

def crta(a, b, rgb=boja('#e9e7e0'), h=0.16, deb=0.14):
    greda(m, tl(a, h), tl(b, h), deb, rgb)

# ============================================ ograđeni betonski teren ===================================
T = [(663.0, 716.5), (679.5, 712.5), (691.0, 749.0), (674.5, 753.5)]       # SZ, SI, JI, JZ
podloga(m, T, boja('#bcb8ae'), 0.1)

def u_terenu(a, b):
    """tačka terena: a ide od zapada prema istoku, b od sjevera prema jugu (0..1)"""
    s = Vector(T[0]).lerp(Vector(T[1]), a); j = Vector(T[3]).lerp(Vector(T[2]), a)
    p = s.lerp(j, b); return (p.x, p.y)

for a, b in (((0.07, 0.05), (0.93, 0.05)), ((0.93, 0.05), (0.93, 0.95)), ((0.93, 0.95), (0.07, 0.95)),
             ((0.07, 0.95), (0.07, 0.05)), ((0.07, 0.5), (0.93, 0.5))):
    crta(u_terenu(*a), u_terenu(*b))
krug = [u_terenu(0.5 + 0.18 * math.cos(i / 16 * math.tau), 0.5 + 0.08 * math.sin(i / 16 * math.tau)) for i in range(17)]
for a, b in zip(krug, krug[1:]): crta(a, b)
for kraj_, unutra_ in ((0.05, 1), (0.95, -1)):                              # golovi
    for a in (0.36, 0.64):
        greda(m, tl(u_terenu(a, kraj_)), tl(u_terenu(a, kraj_), 2.1), 0.12, boja('#eeece6'))
        greda(m, tl(u_terenu(a, kraj_), 2.1), tl(u_terenu(a, kraj_ - unutra_ * 0.025), 0.1), 0.07, boja('#8f9294'))
    greda(m, tl(u_terenu(0.36, kraj_), 2.1), tl(u_terenu(0.64, kraj_), 2.1), 0.12, boja('#eeece6'))

# visoka ograda: stubovi sa žicom okolo, ulaz sa zapadne strane gore
STUB = boja('#5d6266')
rub = [u_terenu(*q) for q in ((-0.04, 0.1), (-0.04, -0.03), (1.04, -0.03), (1.04, 1.03), (-0.04, 1.03), (-0.04, 0.17))]
ograda(m, rub, 4.4, STUB, 3.2, (0.22, 0.62, 1.0), 0.06)
for a, b in zip(rub, rub[1:]):                                              # donji dio gušće mreže
    ograda(m, [a, b], 1.2, boja('#7d8488'), 0.8, (0.5, 1.0), 0.035)
