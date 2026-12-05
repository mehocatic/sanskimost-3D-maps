# Faza znamenitosti (generator): zgrade i spomenici u centru po Google Street Viewu (avgust 2024)
# i fotografijama na Google Mapama.
# - BH Pošta i BH Telecom: jedna dugačka zgrada; sjeverni dio bijeli s trakom prozora i isturenim
#   gornjim spratom s uskim okomitim prozorima, južni kraj od žute opeke s bijelim balkonima,
#   ogradom na krovu i velikim antenskim stubom (kraj prema fontani)
# - spomenik civilnim žrtvama uz južni zid: pognuta tamna figura zatočenika i duga bijela ploča s imenima
# - Općina: krem spratovi, maslinasto-zelena sokla, bijeli prozori, crvenosmeđi krov na četiri vode
# - roza općinska zgrada između parka i džamije: kameno prizemlje, dva roza sprata, parking
# - Centralni gradski park: kameni stub sa Cvijetom Srebrenice, popločan trg, klupe, cvjetno ostrvo
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Centar · zgrade i spomenici')
rnd = random.Random(2412)
m = kit.Mreza('Centar · zgrade')

STAKLO = boja('#4d6072'); BIJELO = boja('#ece9e1'); KREM = boja('#e8e1cd'); TAMNO = boja('#352d27')
LIM = boja('#aeb2b5'); CELIK = boja('#8f949a'); KROV_RAVNI = boja('#8a8a86'); ASFALT = boja('#55575a')
OPEKA = boja('#c8a56c'); OPEKA_T = boja('#a9894f'); ZUTA = boja('#e8c21e'); PLAVA = boja('#1f4f9c')
SAGE = boja('#9dad92'); SAGE_T = boja('#7f9077'); CRIJEP = boja('#8c4535'); CRIJEP_T = boja('#6f372c')
ROZA = boja('#d9a196'); ROZA_T = boja('#c48a80'); KAMEN = boja('#b9ab93'); KAMEN_T = boja('#8f836f')
KAMEN_S = boja('#cfc4ae'); SMEDI = boja('#5b4036'); PLOCNIK = boja('#77746f'); PLOCNIK_S = boja('#8d8982')
BRONZA = boja('#3d3833'); MERMER = boja('#e6e4de'); ZELENA = boja('#1f6b3a'); ZUTE_KLUPE = boja('#e3b81f')
CRVENA = boja('#b23a30'); LISCE = boja('#4c7a33'); ZASTAVA = boja('#22438f'); CIGLA_PLOCNIK = boja('#a8695a')

def tlo(P): return min(zt(p.x, p.y) for p in P)

def strane(P, z0, najmanje=0.3):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (i, normala(P, i)) + r

def zidovi(P, z0, za, zb, rgb):
    for i, n, L, u, nn, blok, ploha, tacka in strane(P, z0, 0.01): ploha(0, L, za, zb, rgb)

def prozor(ploha, s, z, sir, vis, van=0.0, krila=1, okvir_=BIJELO):
    ploha(s - sir / 2 - 0.08, s + sir / 2 + 0.08, z - 0.08, z + vis + 0.08, okvir_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)
    for k_ in range(1, krila + 1):
        x = s - sir / 2 + sir * k_ / (krila + 1)
        ploha(x - 0.035, x + 0.035, z, z + vis, okvir_, van + 0.08)

def redom(L, korak, rub=0.6):
    n = int((L - 2 * rub) // korak)
    return [(L - n * korak) / 2 + korak * (i + 0.5) for i in range(n)]

def valjak(p, z0, z1, r0, r1, rgb, n=10):
    A = [(p.x + math.cos(2 * math.pi * i / n) * r0, p.y + math.sin(2 * math.pi * i / n) * r0, z0) for i in range(n)]
    G = [(p.x + math.cos(2 * math.pi * i / n) * r1, p.y + math.sin(2 * math.pi * i / n) * r1, z1) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; m.poly([A[i], A[j], G[j], G[i]], rgb)
    m.poly(G, rgb)

def disk(c, n, r, rgb, N=16):
    """uspravan krug sa središtem c, normale n (vidljiv s obje strane)"""
    t = Vector((-n.y, n.x, 0)).normalized(); g = Vector((0, 0, 1))
    obje_strane(m, [tuple(Vector(c) + t * math.cos(2 * math.pi * i / N) * r + g * math.sin(2 * math.pi * i / N) * r)
                    for i in range(N)], rgb)

def cetverovodni(c4, z, uspon, rgb, pre=0.6):
    """krov na četiri vode nad četverouglom"""
    Q = smjer_ccw([B(p) for p in c4])
    if (Q[1] - Q[0]).length < (Q[2] - Q[1]).length: Q = Q[1:] + Q[:1]
    dno = uvuci(Q, -pre)
    d = ((Q[1] - Q[0]) + (Q[2] - Q[3])).normalized()
    s0, s1 = (dno[3] + dno[0]) / 2, (dno[1] + dno[2]) / 2
    pola = ((dno[3] - dno[0]).length + (dno[2] - dno[1]).length) / 4
    a, b = s0 + d * pola, s1 - d * pola
    zv = z + uspon
    A, Bb = (a.x, a.y, zv), (b.x, b.y, zv)
    D4 = [(p.x, p.y, z) for p in dno]
    obje_strane(m, [D4[0], D4[1], Bb, A], rgb)
    obje_strane(m, [D4[2], D4[3], A, Bb], rgb)
    obje_strane(m, [D4[1], D4[2], Bb], boja('#7c3d30'))
    obje_strane(m, [D4[3], D4[0], A], boja('#7c3d30'))
    ploha_krova(m, dno, z - 0.03, TAMNO)
    for i in range(4): greda(m, (dno[i].x, dno[i].y, z - 0.08), (dno[(i + 1) % 4].x, dno[(i + 1) % 4].y, z - 0.08), 0.16, SMEDI)
    greda(m, A, Bb, 0.2, CRIJEP_T)

