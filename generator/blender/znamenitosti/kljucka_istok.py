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

# ============================================ plava stara kuća (w1080811876 + 877) =====================
PLAVA = boja('#b4c3cc'); OBLOGA = boja('#d9dcd8'); STARO = boja('#d3cfc2')
k = Kuca(m, col, [(24.4, 246.4), (29.7, 259.9), (41.4, 255.4), (36.1, 241.8)], 6.3, PLAVA, sokl=boja('#a7a8a4'))
for t in (0.14, 0.37, 0.61, 0.85):
    k.prozor(t, 1.25, 3.9, 5.4, boja('#6f6258'), boja('#3a3a3c'), precke=1)
    k.pojas(4.62, 4.7, boja('#6f6258'), 0.14, t - 0.04, t + 0.04)
for od, do in ((0.19, 0.32), (0.66, 0.80)):                                  # daske između prozora
    k.pojas(3.8, 5.55, OBLOGA, 0.05, od, do)
    for j in range(6): k.pojas(3.95 + j * 0.28, 3.98 + j * 0.28, boja('#a9aca8'), 0.07, od, do)
k.vijenac(3.05, 0.14, STARO, 0.1)
k.vrata(0.07, 0.8, 2.4, STARO, boja('#cfd0ca'))
k.izlog(0.14, 0.27, 0.5, 2.75, STARO, boja('#4a5052'), polja=3)
k.vrata(0.35, 1.2, 2.55, BIJELO, boja('#5a5f60'))
k.izlog(0.43, 0.52, 0.7, 2.75, STARO, polja=4, gore=0.6)
for t in (0.62, 0.76): k.vrata(t, 1.4, 2.55, boja('#b6b3aa'), boja('#515a60'))
k.izlog(0.84, 0.95, 0.7, 2.7, boja('#b6b3aa'), boja('#6c6f6c'), polja=2)
k.vijenac(6.1, 0.2, boja('#8d8478'), 0.3)
k.oluk(0.985)
k.dvovodni(2.0, CRIJEP_T)
k.dimnjak(0.45, 4.0, 2.4); k.dimnjak(0.75, 6.0, 2.2)
k.plocnik()

# ============================================ roza kuća s balkonom (w1080811878) =======================
ROZA = boja('#e3a99d')
k = Kuca(m, col, 'w1080811878', 6.5, ROZA)
k.pojas(3.55, 5.7, boja('#e8ddd4'), 0.04, 0.1, 0.9)                           # uvučena lođa
k.izlog(0.2, 0.78, 3.65, 5.5, BIJELO, polja=3, gore=0.5)
k.balkon(0.5, k.L * 0.86, 3.45, 1.0, boja('#d8d2c8'), boja('#8c9094'))
k.natpis(0.52, 4.0, 'PRODAJA', 0.3, 2.2, boja('#b3261e'), BIJELO)
k.izlog(0.12, 0.42, 0.5, 2.9, BIJELO, polja=2)
k.vrata(0.7, 2.2, 2.8, BIJELO, boja('#3d3a38'))
k.dvovodni(1.7, CRIJEP)
k.plocnik()

# ============================================ narandžasta kuća (w1080811879) ===========================
NAR = boja('#d38a55'); SMEDJA = boja('#5a3a2c'); ZAVJESA = boja('#e0a63c'); ZELENKASTA = boja('#9fb5a4')
k = Kuca(m, col, 'w1080811879', 6.4, NAR, sokl=boja('#b57148'))
for t in (0.2, 0.82):
    k.pojas(3.75, 5.75, BIJELO, 0.04, t - 0.12, t + 0.12)
    k.prozor(t, 2.8, 3.95, 5.55, SMEDJA, STAKLO, roleta=(0.8, ZAVJESA), precke=3)
k.pojas(3.5, 5.95, BIJELO, 0.04, 0.35, 0.68)
k.prozor(0.54, 2.6, 3.55, 5.45, SMEDJA, STAKLO, roleta=(0.7, ZAVJESA), precke=2)
k.balkon(0.47, k.L * 0.57, 3.45, 1.15, boja('#c98250'), SMEDJA, stubici=0.28)
for od, do, polja in ((0.01, 0.12, 2), (0.19, 0.45, 4), (0.52, 0.66, 2), (0.72, 0.97, 4)):
    k.izlog(od, do, 0.2, 2.8, SMEDJA, ZELENKASTA, polja=polja, gore=0.55)
for t in (0.155, 0.62, 0.69): k.blok(t * k.L, 1.5, 0.3, 0.08, 0.55, BIJELO, 0.05)
for t in (0.33, 0.58, 0.84): k.blok(t * k.L, 2.95, 0.55, 0.12, 0.28, BIJELO, 0.05)
k.oluk(0.99)
k.dvovodni(1.9, CRIJEP)
k.dimnjak(0.6, 4.5, 2.3, boja('#b8b2a8')); k.dimnjak(0.68, 4.5, 2.3, boja('#b8b2a8'))
k.plocnik()

# ============================================ crvena kuća iz 1910. (w1080811880) =======================
CRV = boja('#c4435a'); CRV_T = boja('#a93349')
k = Kuca(m, col, 'w1080811880', 6.7, CRV, bok=boja('#bd5560'))
for t in (0.17, 0.39, 0.61, 0.82):
    k.pojas(3.95, 5.65, CRV_T, 0.04, t - 0.07, t + 0.07)
    k.prozor(t, 0.78, 4.1, 5.5, BIJELO, precke=1)
k.natpis(0.5, 6.0, '1910', 0.4, 1.4, boja('#f0d9d4'))
k.izlog(0.17, 0.40, 0.45, 2.85, BIJELO, boja('#e2ddcc'), polja=2, gore=0.5)
k.vrata(0.57, 1.35, 2.85, BIJELO, boja('#d9d5c8'))
k.izlog(0.72, 0.90, 0.75, 2.85, BIJELO, boja('#e2ddcc'), polja=1, gore=0)
for j in range(14): k.pojas(0.5 + j * 0.43, 0.78 + j * 0.43, CRV_T, 0.07, 0.94 if j % 2 else 0.96, 1.0)    # ugaono kamenje
k.vijenac(6.45, 0.25, CRV_T, 0.2)
k.dvovodni(1.9, CRIJEP)
k.dimnjak(0.72, 3.0, 2.6, boja('#8f8a82'))
k.plocnik()

# ============================================ roza kuća na uglu (w1080811881) ==========================
LOSOS = boja('#d4897b'); JARKA = boja('#df3b40')
k = Kuca(m, col, 'w1080811881', 6.5, LOSOS)
k.pojas(0.45, 3.1, JARKA, 0.04, 0.0, 0.62)
for t in (0.22, 0.52, 0.82):
    k.prozor(t, 1.25, 3.9, 5.35, boja('#b9b0a8'), roleta=(1.0, boja('#b7b9ba')), precke=0)
k.vrata(0.24, 1.3, 2.55, boja('#e8c867'), boja('#6b4430'))
k.natpis(0.3, 3.2, 'ŠIŠIĆ', 0.45, 2.4, boja('#6c2c7a'), boja('#f0e4ee'))
k.izlog(0.60, 0.70, 0.3, 2.5, BIJELO, polja=1, gore=0.5)
k.prozor(0.86, 1.1, 1.1, 2.6, boja('#b9b0a8'), boja('#6d5a78'))
k.oluk(0.99, boja('#5a4a42'))
k.dvovodni(2.0, boja('#5e4a46'))
k.plocnik()

m.objekat(col, kit.mat_atribut('Ključka istok · boje', 0.8))
log('Ključka istok: šest zgrada od apoteke do ugla 10. oktobra')
