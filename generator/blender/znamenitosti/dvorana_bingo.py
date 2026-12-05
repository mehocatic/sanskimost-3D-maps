# Faza znamenitosti (generator): okolina Gradske sportske dvorane i Bingo (satelit i fotografije s
# Google Mapa).
# - ispred dvorane (zapadno i južno) nema šume: betonske ploče s fugama kod ulaza, travnati kvadrati
#   u betonskoj mreži na sjeverozapadu, popločano oko okrugle zgrade
# - Bingo: prizemni supermarket sa svijetlom atikom i zelenim natpisom SUPERMARKET, kafić s crvenom
#   tendom; iza njega bijela zgrada od 6 spratova sa zelenim krilom i velikim Bingo znakom
# - veliki asfaltirani parking južno od Binga s linijama, autima, svjetiljkama i zastavama
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Dvorana i Bingo')
rnd = random.Random(171)
m = kit.Mreza('Dvorana i Bingo')

STAKLO = boja('#4d6072'); BIJELO = boja('#ecebe6'); ATIKA = boja('#d9dbd8'); TAMNO = boja('#2e3030')
KROV = boja('#9a9b97'); KROV_T = boja('#6f7173'); ZELENA = boja('#3fa54a'); ZELENA_T = boja('#1d6b3c')
CRVENA = boja('#c22f28'); LIM = boja('#aeb2b5'); BETON = boja('#bdb9b0'); BETON_T = boja('#a29e95')
FUGA = boja('#85827a'); TRAVA = boja('#6f9a4a'); ASFALT = kit.boja('asfalt'); LINIJA = kit.boja('oznaka')

def pod(pts, rgb, dz, korak=1.5):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def pravougaonik(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

def crta(a, b, sir, rgb, dz):
    """tanka traka od a do b (lokalne tačke), prati teren"""
    a, b = B(a), B(b); d = b - a
    n = Vector((-d.y, d.x)).normalized() * sir / 2; k_ = max(1, int(d.length / 2))
    for i in range(k_):
        p, q = a + d * (i / k_), a + d * ((i + 1) / k_)
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p - n, q - n, q + n, p + n)], rgb)

