# Faza znamenitosti (generator): bitne javne zgrade i firme, po Google satelitu, Street Viewu i
# fotografijama: policija, sud, dom zdravlja i bolnica, Robot, Bingo kod stadiona, Hiper Kort, Mega
# Centar, autobuska stanica s peronima, stadion NK Podgrmeč, džamije, Remus, GAT, Bosnia Granit i Eše.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Bitne zgrade i firme')
rnd = random.Random(77)
m = kit.Mreza('Bitne zgrade')
imena = []

STAKLO = boja('#4d6072'); BIJELO = boja('#eeece5'); SOKL = boja('#8f8c84'); TAMNO = boja('#35373b')
CRVENA = boja('#b9332b'); CRIJEP = boja('#9a4a37'); LIM = boja('#c3c6c8'); LIM_T = boja('#8e9295')
PLAVA = boja('#1f4a8c'); ZELENA = boja('#4f7f45'); ASFALT = boja('#6c6e71'); CRTA = boja('#e8e6df')
PLOCE = boja('#aaa69d'); KREM = boja('#e9e2cd'); ZUTA = boja('#e8c21e'); BRONZA = boja('#4a4038')

def sredina(P): return sum(P, Vector((0, 0))) / len(P)

def pod(pts, rgb, dz=0.07, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, 2.0)
    return P

def najbolja(P, prema):
    """duga stranica koja najviše gleda prema smjeru (x, z)"""
    s = Vector((prema[0], -prema[1])).normalized()
    return max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length ** 0.6 * normala(P, i).dot(s))

def krov(P, z, tip, rgb, vis=2.2):
    if tip == 'kosi':
        a = min((P[(i + 1) % len(P)] - P[i]).length for i in range(len(P)) if (P[(i + 1) % len(P)] - P[i]).length > 3)
        mansarda(m, P, z, vis, min(3.2, a * 0.42), 0.45, rgb)
    else:
        ploha_krova(m, P, z, rgb)
        for i in range(len(P)):
            L, u, n, blok, ploha, tacka = lice(P, m, i, z)
            blok(L / 2, 0.0, L + 0.15, 0.22, 0.45, BIJELO, -0.2)

