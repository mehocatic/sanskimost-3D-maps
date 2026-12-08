# Faza znamenitosti (generator): mala trgovina SEJA preko puta vrtića, u ulici Alekse Šantića.
# Po Street Viewu (april i avgust 2024), satelitu i korisnikovom opisu: bijeli blok s bež prizemljem, lođama i
# ulazom u trgovinu pod nadstrešnicom, veliki plavi natpis SEJA, tamni dijelovi na krajevima; južno bijela kuća
# s tamnim krovom, balkonima s cvijećem i zatvorenim bijelim prizemljem; parking uz ulicu i željezna kapija.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Mala SEJA')                      # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Mala SEJA')
rnd = random.Random(171)
m = kit.Mreza('Mala SEJA')

BIJELO = boja('#eeeeea'); BEZ = boja('#d9d3bf'); TAMNO = boja('#3b3e44'); LIM = boja('#6a6e74'); KROV = boja('#34373d')
STAKLO = boja('#3c4a58'); OKVIR = boja('#f4f4f1'); PLAVA = boja('#1d4ea6'); ROLETNA = boja('#b9bbbd'); SOKL = boja('#7d7a74')
PLOCE = boja('#a29e97'); IVICNJAK = boja('#cfccc3'); CVIJET = boja('#b8392f'); LIST = boja('#4d6b35'); DRVO = boja('#8a6243')

ocisti_zelenilo(lambda t: -1054 < t.x < -1029 and 230 < t.y < 272)


def prozor(ploha, blok, c, h, sir, vis, roletna=0.0):
    ploha(c - sir / 2 - 0.09, c + sir / 2 + 0.09, h - 0.09, h + vis + 0.09, OKVIR, 0.03)
    ploha(c - sir / 2, c + sir / 2, h, h + vis, STAKLO, 0.05)
    ploha(c - 0.035, c + 0.035, h, h + vis, OKVIR, 0.07)
    if roletna: ploha(c - sir / 2, c + sir / 2, h + vis * (1 - roletna), h + vis, ROLETNA, 0.08)
    blok(c, h - 0.17, sir + 0.3, 0.14, 0.08, ROLETNA)
