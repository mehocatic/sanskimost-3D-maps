# Faza znamenitosti (generator): stari hotel na Banjalučkoj 11 (danas Hotel Asi), po Google satelitu i
# fotografijama: krem pročelje s lučnim otvorima i zeleni zid s natpisom kraj ulaza, strmi sivi krov sa
# zabatnim prozorima potkrovlja, a iza niska sala za svadbe s ravnim svijetlim krovom i dograđeni trakt.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import krov_nad, prozori, luk
from zajedno import log

col = kolekcija('Stari hotel'); m = kit.Mreza('Stari hotel')
KREM = boja('#e8dfc6'); VIJENAC = boja('#f3eedf'); SOKL = boja('#8b857a'); STAKLO = boja('#47586a')
OKVIR = boja('#2e2c2a'); SKRILJ = boja('#6f7074'); BIJELO = boja('#eceae2'); KROV = boja('#d9d9d3')
ZELENO = boja('#3f6b33'); ZLATO = boja('#d9b45a')

# --- glavna zgrada uz ulicu ------------------------------------------------------------------------
P = tlocrt('w1080814805'); z0 = min(zt(p.x, p.y) for p in P); H = 7.2
ulica = Vector((1.0, -0.15)).normalized()
pr = max(range(len(P)), key=lambda i: normala(P, i).dot(ulica))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 0.45, SOKL); ploha(0, L, 0.45, H, KREM)
    for z in (0.95, 1.55, 2.15, 2.75): ploha(0, L, z - 0.03, z + 0.03, SOKL, 0.02)      # rustika u prizemlju
    blok(L / 2, 3.65, L + 0.2, 0.18, 0.22, VIJENAC)
    blok(L / 2, H - 0.25, L + 0.5, 0.3, 0.3, VIJENAC)
    br = max(1, int(L // 3.2))
    for j in range(br):                                     # lučni prozori u prizemlju, prozori na spratu
        s = L * (j + 0.5) / br
        if i == pr and j == br // 2: continue
        luk(m, tacka, s, 1.75, 0.75, 2.4, VIJENAC, 0.05); luk(m, tacka, s, 1.4, 0.9, 2.4, STAKLO, 0.08)
        ploha(s - 0.035, s + 0.035, 0.9, 3.05, OKVIR, 0.1); ploha(s - 0.7, s + 0.7, 2.36, 2.44, OKVIR, 0.1)
    prozori(ploha, 0.5, L - 0.5, 2.6, 1.1, 4.55, 6.35, VIJENAC, STAKLO)

# ulaz: veliki luk s dvokrilnim staklenim vratima, zeleni zid s natpisom i saksije
L, u, n, blok, ploha, tacka = lice(P, m, pr, z0)
br = max(1, int(L // 3.2)); s = L * (br // 2 + 0.5) / br
luk(m, tacka, s, 2.7, 0.0, 2.55, VIJENAC, 0.12); luk(m, tacka, s, 2.3, 0.0, 2.55, OKVIR, 0.15)
luk(m, tacka, s, 2.1, 0.05, 2.55, STAKLO, 0.18)
for ds in (-0.55, 0.0, 0.55): ploha(s + ds - 0.03, s + ds + 0.03, 0.05, 2.55, BIJELO, 0.2)
