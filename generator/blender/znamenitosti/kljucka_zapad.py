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

# ============================================ bež blok, Ključka 6 i 8 ==================================
BEZ = boja('#c3a477'); BEZ_T = boja('#a8926f')
k = Kuca(m, col, [(-4.1, 221.7), (7.7, 243.2), (-1.3, 248.3), (-13.1, 226.7)], 12.6, BEZ, sokl=GRANIT, etaze=4)
k.pojas(0.45, 3.45, GRANIT, 0.03)
k.vrata(0.10, 1.1, 2.7, boja('#7c4a28'), boja('#8a5330'))
k.izlog(0.17, 0.28, 0.7, 3.0, BIJELO, polja=3)
k.izlog(0.34, 0.70, 0.7, 3.0, BIJELO, polja=5)
k.izlog(0.73, 0.88, 0.7, 3.0, BIJELO, polja=2)
k.vrata(0.935, 1.3, 2.9, BIJELO)
k.vijenac(3.45, 0.2, GRANIT, 0.25)
for f in range(3):
    z = 3.6 + f * 3.0
    k.pojas(z + 0.8, z + 2.35, BEZ_T, 0.03, 0.26, 0.34)                      # tamnija polja
    k.prozor(0.12, 1.1, z + 0.85, z + 2.3, precke=1)
    k.prozor(0.43, 2.2, z + 0.85, z + 2.3, roleta=(0.75, ROLETNA), precke=2)
    k.prozor(0.68, 1.0, z + 1.2, z + 2.2, precke=0)
    k.prozor(0.87, 2.4, z + 0.55, z + 2.35, roleta=(0.35, ROLETNA), precke=2)
    k.balkon(0.43, 2.3, z + 0.85, 0.28, BEZ_T, ZELJEZO)
for t, z in ((0.56, 9.0), (0.19, 6.1)): k.klima(t, z)
k.ravni(boja('#6f6a64'), 0.7, boja('#4c4440'))
k.plocnik()

