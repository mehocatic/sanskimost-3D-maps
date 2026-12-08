# Faza znamenitosti (generator): zgrada Sparkasse i Bosna Bank International (w959151441) s okolinom,
# po Google Street Viewu (avgust 2024) i satelitu.
# - bijela jednospratnica sa širokom strehom od tamnozelenog crijepa i niskim krovom
# - BBI: kameno prizemlje, tri tamna izloga i plavi natpis
# - Sparkasse: uvučen ulaz pod nadstrešnicama na crnim stubovima, plavi natpis s crvenim znakom
# - straga smeđi sokl, istureni dio s vratima i parking; sjeverno popločan plato s kioskom
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Sparkasse i BBI')
m = kit.Mreza('Sparkasse i BBI')
rnd = random.Random(1997)

BIJELA = boja('#e8e6df'); SOKL = boja('#8a6a55'); STAKLO = boja('#323d47'); OKVIR = boja('#2a2c30'); CRNO = boja('#232427')
STREHA = boja('#46574f'); STREHA_T = boja('#394841'); KROV = boja('#6f6058'); BETON = boja('#b4b1a9'); BETON_T = boja('#98958d')
PLAVA = boja('#1d4796'); CRVENA = boja('#d01f2a'); PLOCE = boja('#b6aea1'); ASFALT = boja('#585c60'); LINIJA = boja('#e9e7df')
KAMEN = [boja(h) for h in ('#b9ae99', '#a79c88', '#c6bca8', '#998f7d')]
H = 6.4

P = tlocrt('w959151441'); z0 = min(zt(p.x, p.y) for p in P)
sredina = sum(P, Vector((0.0, 0.0))) / len(P)

def prozor(ploha, s, sir, za, zb):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, za - 0.09, zb + 0.09, OKVIR, 0.05)
    ploha(s - sir / 2, s + sir / 2, za, zb, STAKLO, 0.08)

def kamen(ploha, s0, s1, za, zb):
    """zid od lomljenog kamena: redovi blokova različite širine i nijanse"""
    ploha(s0, s1, za, zb, KAMEN[1], 0.03)
    z = za
    while z < zb - 0.1:
        h = min(0.38, zb - z); s = s0
        while s < s1 - 0.1:
            w = min(rnd.uniform(0.4, 0.95), s1 - s)
            ploha(s + 0.03, s + w - 0.03, z + 0.03, z + h - 0.03, KAMEN[rnd.randrange(4)], 0.045)
            s += w
        z += h

def klima(blok, s, z):
    blok(s, z, 0.85, 0.3, 0.55, BIJELA); blok(s, z + 0.09, 0.4, 0.04, 0.37, OKVIR, 0.3)

