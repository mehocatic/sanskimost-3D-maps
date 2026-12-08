# Faza znamenitosti (generator): istočna strana Ključke od Trga ljiljana do Ulice 10. oktobra, po Google
# Street Viewu: zgrada s apotekom i mansardom, plava stara kuća, roza kuća s balkonom, narandžasta kuća s
# drvenim balkonom, crvena kuća iz 1910. i roza kuća na uglu.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from kljucka_dijelovi import *
from zajedno import log

col = kolekcija('Ključka · istok'); m = kit.Mreza('Ključka istok')

# ============================================ zgrada s apotekom (w1080811873) ==========================
ZUTA = boja('#e8b422'); CIGLA_S = boja('#cdc3b2'); MANSARDA = boja('#6e3f35')
k = Kuca(m, col, 'w1080811873', 9.6, CIGLA_S, bok=boja('#d5cfc2'), etaze=3)
k.pojas(0.1, 0.75, BIJELO, 0.05)
k.izlog(0.04, 0.40, 0.8, 3.0, ZUTA, polja=5)
k.vrata(0.48, 1.3, 2.6, ZUTA)
k.izlog(0.56, 0.97, 0.8, 3.0, ZUTA, polja=5)
k.pojas(3.15, 3.55, ZUTA, 0.14)
k.izlog(0.03, 0.97, 3.75, 6.2, ZUTA, polja=14, gore=0.75)          # staklena traka prvog sprata
k.pojas(6.35, 6.65, ZUTA, 0.12)
k.prozor(0.17, 1.9, 7.5, 8.8, precke=2)
k.prozor(0.45, 1.9, 7.5, 8.8, precke=2)
k.izlog(0.70, 0.94, 7.1, 9.3, ZUTA, polja=4, gore=0.9)             # žuti zastakljeni dio na desnom kraju
for t, z in ((0.1, 4.0), (0.88, 4.0), (0.5, 2.5), (0.33, 7.9)): k.klima(t, z)
k.oluk(0.52, boja('#8c3b30'))
k.natpis(0.79, 3.35, 'APOTEKA', 0.45, 3.0, BIJELO, boja('#2f8a4c'))
for w_, h_ in ((0.22, 0.75), (0.75, 0.22)):      # zeleni križ ljekarne
    k.blok(k.L * 0.93, 3.9 - h_ / 2, w_, 0.12, h_, boja('#2f9a52'), 0.18)
mansarda(m, k.P, k.z0 + 9.6, 2.5, 1.5, 0.35, MANSARDA, vrh=boja('#8b8580'))
for t in (0.25, 0.72):                                                       # prozori mansarde
    k.blok(t * k.L, 10.05, 2.1, 1.1, 1.35, MANSARDA, -0.85)
    k.ploha(t * k.L - 0.8, t * k.L + 0.8, 10.25, 11.2, ZUTA, 0.27)
    k.ploha(t * k.L - 0.68, t * k.L + 0.68, 10.35, 11.1, STAKLO, 0.3)
k.plocnik()

