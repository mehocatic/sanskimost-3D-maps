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

