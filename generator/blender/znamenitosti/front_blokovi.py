# Faza znamenitosti (generator): stambeni blokovi na Frontu (naselje 17. VKB) po Google satelitu i
# Street Viewu. Svaki tip bloka izgleda kao u stvarnosti: obični krem blokovi na istoku, krem blokovi
# s tamnim drvenim roletama i balkonima, dugi blok s narandžastim trakama, bijeli blok s bordo
# stubovima, blok sa zaobljenim balkonima, blok s lokalima, nizovi kuća na kat i šareni niz radnji.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['front_blokovi']; col = kolekcija('Front · blokovi')
rnd = random.Random(1717)
m = kit.Mreza('Front · blokovi')

STAKLO = boja('#4d6072'); BIJELO = boja('#e9e7e0'); TAMNO = boja('#3a332e'); LIM = boja('#a9adb0')
SOKL = boja('#99978f'); PLOCA = boja('#c9c5ba'); DIM = boja('#a8a49b'); KAPA = boja('#4a4846')
DRVO = boja('#6e3d2a'); DRVO2 = boja('#87503a'); DRVO_T = boja('#46302a'); OGRADA_T = boja('#43302a')
KREM = boja('#dcd6c4'); KREM_I = boja('#d8cdb0'); SIVOKREM = boja('#cfcdc4')
KROV_SIVI = boja('#56585c'); KROV_TAMNI = boja('#474b53'); KROV_CRVENI = boja('#8e4a36'); CRIJEP = boja('#9a4c34')
KROV_SMEDI = boja('#5a3a2e'); STREHA = boja('#3f3a36'); PANEL = boja('#232b3e'); PANEL_R = boja('#8d95a6')
NARANDZA = boja('#c47b3c'); OKER = boja('#c99152'); BORDO = boja('#7c2630'); PLAVA = boja('#2b3a5e')
KAT = 2.82

# --- osnovni dijelovi -----------------------------------------------------------------------------
def prozor(ploha, s, z, sir, vis, van=0.0, okvir_=BIJELO, krila=True):
    ploha(s - sir / 2 - 0.08, s + sir / 2 + 0.08, z - 0.08, z + vis + 0.08, okvir_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)
    if krila and sir > 0.9: ploha(s - 0.035, s + 0.035, z, z + vis, okvir_, van + 0.08)

def balkon(blok, ploha, s, z, sir, dub, puno, ograda, vrata=True):
    """balkon: ploča, vrata iza i ograda, puna (puno=True) ili od šipki"""
    if vrata: prozor(ploha, s, z + 0.15, min(1.6, sir - 0.5), 2.1)
    blok(s, z - 0.02, sir, dub, 0.16, PLOCA)
    if puno:
        blok(s, z + 0.14, sir, 0.08, 0.95, ograda, dub - 0.08)
        for strana in (-1, 1): blok(s + strana * (sir / 2 - 0.04), z + 0.14, 0.08, dub, 0.95, ograda)
    else:
        blok(s, z + 1.06, sir, 0.08, 0.08, ograda, dub - 0.08)
        for t in range(int(sir / 0.3) + 1):
            blok(s - sir / 2 + 0.03 + t * 0.3, z + 0.14, 0.05, 0.05, 0.92, ograda, dub - 0.07)
        for strana in (-1, 1): blok(s + strana * (sir / 2 - 0.03), z + 1.06, 0.06, dub, 0.08, ograda)

def lica(P, z0, najmanje=0.25):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (i, normala(P, i)) + r

def osnova(osm):
    P = tlocrt(osm); return P, min(zt(p.x, p.y) for p in P)

def okvir_zgrade(P):
    """(sredina, osa duž dužeg brida, okomica, pola dužine, pola širine) pravougaonog tlocrta"""
    i = max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length)
    d = (P[(i + 1) % len(P)] - P[i]).normalized(); p = Vector((-d.y, d.x))
    us = [q.dot(d) for q in P]; vs = [q.dot(p) for q in P]
    c = d * ((min(us) + max(us)) / 2) + p * ((min(vs) + max(vs)) / 2)
    return c, d, p, (max(us) - min(us)) / 2, (max(vs) - min(vs)) / 2

def tacka3(c, d, p, a, b, z): q = c + d * a + p * b; return (q.x, q.y, z)

def krov_dvije_vode(c, d, p, pd, ps, z, uspon, rgb, zabat=None, pre=0.5, kapa=0.0):
    """krov na dvije vode; kapa>0 daje skošene krajeve (zabat odrezan), duljine kapa"""
    a, w = pd + pre, ps + pre
    zs = z - uspon * pre / ps; zv = z + uspon
    for s in (-1, 1):
        obje_strane(m, [tacka3(c, d, p, -a, s * w, zs), tacka3(c, d, p, a, s * w, zs),
                        tacka3(c, d, p, a - kapa, 0, zv), tacka3(c, d, p, -a + kapa, 0, zv)], rgb)
        obje_strane(m, [tacka3(c, d, p, -a, s * w, zs - 0.16), tacka3(c, d, p, a, s * w, zs - 0.16),
                        tacka3(c, d, p, a, s * w, zs), tacka3(c, d, p, -a, s * w, zs)], STREHA)
    for e in (-1, 1):
        if kapa > 0:
            obje_strane(m, [tacka3(c, d, p, e * a, -w, zs), tacka3(c, d, p, e * a, w, zs),
                            tacka3(c, d, p, e * (a - kapa), 0, zv)], zabat or rgb)
        else:
            obje_strane(m, [tacka3(c, d, p, e * pd, -ps, z), tacka3(c, d, p, e * pd, ps, z),
                            tacka3(c, d, p, e * pd, 0, zv - 0.08)], zabat or rgb)

def dimnjak(c, d, p, a, b, ps, z, uspon, rgb=DIM, vis=1.3):
    q = c + d * a + p * b; zk = z + uspon * (1 - abs(b) / ps)
    m.kutija(q.x, q.y, zk - 0.2, 0.62, 0.62, vis, math.atan2(d.y, d.x), rgb)
    m.kutija(q.x, q.y, zk - 0.2 + vis, 0.82, 0.82, 0.14, math.atan2(d.y, d.x), KAPA)

