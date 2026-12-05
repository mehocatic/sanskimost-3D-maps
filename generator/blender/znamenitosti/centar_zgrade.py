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
