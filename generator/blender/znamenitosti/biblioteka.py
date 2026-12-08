# Faza znamenitosti (generator): Narodna (gradska) biblioteka, ZAVNOBIH-a 1, po Street Viewu i
# fotografiji: niska narandžasta zgrada s ravnim krovom i tamnim vijencem, niz visokih uskih prozora
# prema Staničnoj, zaobljen zapadni zid i ulaz s nadstrešnicom prema parku sa šadrvanom.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import prozori, klupa
from zajedno import log

col = kolekcija('Narodna biblioteka'); m = kit.Mreza('Narodna biblioteka')
ZID = boja('#e0855a'); SOKL = boja('#6e5348'); VIJENAC = boja('#4a4a4c'); KROV = boja('#a9a8a4')
BIJELO = boja('#f0eee8'); STAKLO = boja('#46586a'); PLOCE = boja('#a96f5c'); TAMNO = boja('#34363a')

P = tlocrt('w226968683'); z0 = min(zt(p.x, p.y) for p in P); H = 6.6

def strana(tacka_xz):
    """stranica tlocrta najbliža tački (x, z)"""
    t = B(tacka_xz)
    def raz(i):
        a, b = P[i], P[(i + 1) % len(P)]; d = b - a
        s = max(0.0, min(1.0, (t - a).dot(d) / d.length_squared)); return (t - a - d * s).length
    return min(range(len(P)), key=raz)

sjever = strana((96, 192))                                   # duga strana prema Staničnoj
ulazna = strana((87, 203))                                   # zaobljeni zid prema parku
zaobljene = {strana(t) for t in ((87, 197), (87.7, 203), (87, 209), (85, 215))}

