# Zajednički dijelovi za module Ključke ulice (nije modul): kuća po tlocrtu s uličnim pročeljem.
# Mjesta na pročelju zadaju se udjelom t od 0 (lijevo) do 1 (desno), kako se vidi s ulice.
import math
from mathutils import Vector
from dijelovi import *
from krovovi import krov_nad, prozori

# osa ulice od Gradskog mosta prema OŠ "Hasan Kikić" (x, z)
OSA = [B(p) for p in ((-8, 199), (-6, 205), (7, 232), (9, 236), (38, 298), (42, 306), (48, 318), (134, 506))]

BIJELO = boja('#ebe8df'); STAKLO = boja('#44535f'); TAMNO = boja('#33302e'); SOKL = boja('#8a8279')
CIGLA = boja('#a5705f'); CRIJEP = boja('#a4503d'); CRIJEP_T = boja('#7d4a3d'); LIM = boja('#77736d')

def na_osi(p):
    """najbliža tačka ose"""
    naj = None
    for a, b in zip(OSA, OSA[1:]):
        d = b - a
        q = a + d * max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
        if naj is None or (p - q).length < (p - naj).length: naj = q
    return naj

