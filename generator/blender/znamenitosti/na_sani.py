# Faza znamenitosti (generator): objekti na Sani po Google satelitu i fotografijama.
# - ljetna terasa kluba Palazzo: drvena paluba na stubovima od staze do vode, crna ograda, stolovi,
#   suncobrani, šank i natpis; natpis i na zapadnom zidu kluba
# - restoran "Splav na Sani": plutajuća platforma na buradima s krovom na stubovima, kuhinjom,
#   ogradom, stolovima i mostićem do obale; uz njega manji splav
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Na Sani · terasa i splav')
rnd = random.Random(61)
m = kit.Mreza('Na Sani · gradnja')

DRVO = [boja(h) for h in ('#9a6b43', '#87592f', '#a67a50')]; GRED = boja('#5a3d26'); CRNA = boja('#232527')
BIJELO = boja('#ecebe5'); KROV = boja('#b9bcbc'); KROV_T = boja('#8f9395'); STAKLO = boja('#4d6072')
CRVENA = boja('#a8302a'); KREM = boja('#eadfc2'); BURE = boja('#2f5d8c'); TAMNO = boja('#3a2d24')
VODA = -3.1

def okvir_(c, smjer):
    c = B(c); u = Vector((smjer[0], -smjer[1])).normalized(); v = Vector((-u.y, u.x))
    return (lambda s, t: c + u * s + v * t), u, v, math.atan2(u.y, u.x)

