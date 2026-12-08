# Faza znamenitosti (generator): zapadna strana Ključke, po Google Street Viewu: bež blok s radnjama
# (Ključka 6 i 8), stara kuća na broju 12, stambeni blok s haustorom (14), stara kuća s kamenim balkonom iz
# 1914. (16), bež trospratnica (18), Brijačnica Emil (20), ornamentirana ugaona kuća (26), kuća "Dejla" (28)
# i prizemne kuće nasuprot škole. Club Palazzo (10) ima svoj modul.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from kljucka_dijelovi import *
from zajedno import log

col = kolekcija('Ključka · zapad'); m = kit.Mreza('Ključka zapad'); rnd = random.Random(14)
GRANIT = boja('#9d9a95'); ROLETNA = boja('#cfd0cd'); ZELJEZO = boja('#3f4246')

