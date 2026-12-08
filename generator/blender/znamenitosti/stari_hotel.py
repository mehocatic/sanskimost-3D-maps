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
blok(s - 2.5, 0.5, 1.9, 0.14, 2.7, ZELENO, 0.12)
tekst(col, 'Natpis Hotel', 'HOTEL', tacka(s - 2.5, 2.55, 0.36), n, 0.36, 1.6, tuple(ZLATO), 1.5)
tekst(col, 'Natpis Asi', 'ASI', tacka(s - 2.5, 1.9, 0.36), n, 0.8, 1.6, tuple(ZLATO), 1.5)
blok(s, 3.85, 5.6, 0.14, 0.7, OKVIR, 0.14)
tekst(col, 'Natpis hotel veliki', 'HOTEL ASI', tacka(s, 4.2, 0.45), n, 0.5, 5.2, tuple(ZLATO), 2.0)
for ds in (-3.8, -1.4, 1.5):
    blok(s + ds, 0.05, 0.5, 0.5, 0.45, SOKL, 0.35); blok(s + ds, 0.5, 0.75, 0.75, 0.5, boja('#8a4a33'), 0.23)

# strmi četverovodni krov i zabatni prozori potkrovlja
mansarda(m, P, z0 + H, 3.4, 4.6, 0.5, SKRILJ, vrh=boja('#7c7d81'))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    mjesta = (0.22, 0.5, 0.78) if i == pr or L > 16 else (0.5,)
    for t in mjesta:
        s = L * t
        blok(s, H + 0.35, 1.7, 1.9, 1.5, KREM, -1.9)
        ploha(s - 0.55, s + 0.55, H + 0.6, H + 1.6, BIJELO, 0.05); ploha(s - 0.45, s + 0.45, H + 0.68, H + 1.52, STAKLO, 0.08)
        sred = tacka(s, 0, -0.95)
        krov_nad(m, (sred[0], -sred[1]), math.degrees(math.atan2(n.y, n.x)), 2.2, 1.7, z0 + H + 1.85, 0.8,
                 SKRILJ, zabat=KREM, pre=0.2)

# --- sala za svadbe iza hotela: niska, s ravnim svijetlim krovom -----------------------------------
for osm, vis in (('w1080814804', 5.2), ('w1080814803', 3.4)):
    S = tlocrt(osm); zs = min(zt(p.x, p.y) for p in S)
    for i in range(len(S)):
        L, u, n, blok, ploha, tacka = lice(S, m, i, zs)
        ploha(0, L, -0.8, 0.45, SOKL); ploha(0, L, 0.45, vis, KREM)
        blok(L / 2, vis - 0.05, L + 0.2, 0.2, 0.4, VIJENAC, -0.05)
        br = int(L // 3.4)
        for j in range(br):
            s = L * (j + 0.5) / br
            if vis > 4: luk(m, tacka, s, 1.7, 0.8, 3.0, VIJENAC, 0.05); luk(m, tacka, s, 1.4, 0.95, 3.0, STAKLO, 0.08)
            else: ploha(s - 0.7, s + 0.7, 1.0, 2.4, VIJENAC, 0.05); ploha(s - 0.6, s + 0.6, 1.1, 2.3, STAKLO, 0.08)
    ploha_krova(m, S, zs + vis, KROV)
S = tlocrt('w1080814804'); zs = min(zt(p.x, p.y) for p in S)
for x, z in ((22, 36), (24, 48), (34, 52), (42, 50), (18, 48)):      # klime i ventilacija na krovu sale
    q = B((x, z))
    if unutra(S, q): m.kutija(q.x, q.y, zs + 5.2, 1.8, 1.2, 0.7, 0.1, boja('#b8bcbe'))

m.objekat(col, kit.mat_atribut('Stari hotel · boje', 0.75))
log('stari hotel (Hotel Asi): zgrada, sala i dogradnja')
