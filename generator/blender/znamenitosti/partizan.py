# Faza znamenitosti (generator): sportsko igralište DTV Partizan između ulica 10. oktobar i Stanične.
# Po Google satelitu i Street Viewu (avgust 2024): ljubičasti košarkaški i sivi rukometni teren, plave
# tribine na sjeveru, zid od starih guma, betonski prilaz iz Stanične, sivi zid s crvenom metalnom
# ogradom na zapadu i crveni zid s grafitima uz ulicu.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Igralište Partizan')
rnd = random.Random(14)
m = kit.Mreza('Partizan')

BIJELO = boja('#eeece5'); TAMNO = boja('#34363a'); CRTA = boja('#e8e6df')
BETON = boja('#bdb9ae'); BETON_S = boja('#a9a69d'); ASFALT = boja('#8f9194'); LJUBICASTA = boja('#8272a6')
TRAVA = boja('#7e9e50'); PLAVA = boja('#2f5fa6'); CRVENA = boja('#b23a30'); CRVENI_ZID = boja('#a8443a')
SIVI_ZID = boja('#74798a'); NARANDZASTA = boja('#c7652f'); DRVO = boja('#8a6243')

def linija(a, b, rgb=CRTA, deb=0.16, dz=0.14):
    a, b = B(a), B(b); d = (b - a).normalized(); n = Vector((-d.y, d.x)) * deb / 2
    pts = [(q.x, q.y, zt(q.x, q.y) + dz) for q in (a - n, b - n, b + n, a + n)]
    obje_strane(m, pts, rgb)

def U(Q, s, t):
    """tačka u četverouglu Q (SZ, SI, JI, JZ): s od zapada, t od sjevera, oboje 0..1"""
    g = Vector(Q[0]).lerp(Vector(Q[1]), s); d = Vector(Q[3]).lerp(Vector(Q[2]), s)
    return tuple(g.lerp(d, t))

def pravougaonik(Q, s0, t0, s1, t1, rgb=CRTA, dz=0.14):
    r = [U(Q, s0, t0), U(Q, s1, t0), U(Q, s1, t1), U(Q, s0, t1)]
    for a, b in zip(r, r[1:] + r[:1]): linija(a, b, rgb, 0.16, dz)

# tlo: izlizani beton i zemlja između terena
podloga(m, [(204, 66), (234, 61), (264, 57), (267, 95), (265, 131), (250, 137), (236, 139), (232, 104), (207, 103)], BETON_S, 0.04)
m.objekat(col, kit.mat_atribut('Partizan · boje', 0.8))
log('Partizan: igralište')
