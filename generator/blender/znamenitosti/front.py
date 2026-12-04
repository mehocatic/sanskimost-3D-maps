# Faza znamenitosti (generator): stambeni blokovi "Front" iza vatrogasnog doma u ulici 17. VKB, po
# Street Viewu: bijelo-sivi šestospratni blokovi s istaknutim dijelovima pročelja, tamnosmeđom
# strehom, balkonima, sivim roletama i klimama; u prizemlju lokali pod tamnom nadstrešnicom.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['front']; col = kolekcija('Front · blokovi')
BIJELO = boja('#e7e6e1'); SIVO = boja('#c7c8c8'); SOKL = boja('#8b8a86'); STAKLO = boja('#586a7a')
ROLO = boja('#a3a6a9'); KROV = boja('#56403a'); TAMNO = boja('#2f2b2c'); PLOCA = boja('#d7d5ce')
OGRADA = boja('#6c7075'); KLIMA = boja('#f4f4f2')
G, KAT = 3.7, 2.95
rnd = random.Random(17)
m = kit.Mreza('Front · fasade')

for B_ in K['blokovi']:
    P = tlocrt(B_['osm']); N_ = B_['katova']
    z0 = min(zt(p.x, p.y) for p in P); H = G + KAT * N_ + 0.4
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        ploha(0, L, -0.8, H, BIJELO); ploha(0, L, -0.8, 0.5, SOKL, 0.04)
        br = max(1, int(L / 5.2)); w = L / br
        for j in range(br):
            s = w * (j + 0.5); istak = L > 9 and j % 2 == 0
            d = 0.7 if istak else 0.0
            if istak:                                           # istaknuti dio pročelja
                blok(s, G, w * 0.9, d, H - G, SIVO)
            for f in range(N_):
                z = G + f * KAT
                for ds in (-w * 0.22, w * 0.22):
                    ploha(s + ds - 0.62, s + ds + 0.62, z + 0.85, z + 2.4, PLOCA, d + 0.05)
                    ploha(s + ds - 0.52, s + ds + 0.52, z + 0.93, z + 2.32, STAKLO, d + 0.08)
                    if rnd.random() < 0.45:
                        ploha(s + ds - 0.52, s + ds + 0.52, z + rnd.choice((0.93, 1.5, 1.9)), z + 2.32, ROLO, d + 0.1)
                if not istak and L > 5:                          # balkon
                    blok(s, z + 0.02, w * 0.74, 1.0, 0.18, PLOCA)
                    blok(s, z + 0.2, w * 0.74, 0.08, 0.8, OGRADA if (f + j) % 3 else SIVO, 0.92)
                    blok(s, z + 1.05, w * 0.74, 0.1, 0.07, TAMNO, 0.91)
                    ploha(s - 0.45, s + 0.45, z + 0.2, z + 2.4, STAKLO, 0.1)
                elif rnd.random() < 0.5:
                    blok(s, z + 0.5, 0.8, 0.28, 0.55, KLIMA, d)
        if L > 8:                                                # lokali pod tamnom nadstrešnicom
            br = max(1, int(L / 3.1)); w = L / br
            for j in range(br):
                s = w * (j + 0.5)
                ploha(s - w * 0.42, s + w * 0.42, 0.2, G - 0.9, STAKLO, 0.76)
                ploha(s - 0.04, s + 0.04, 0.2, G - 0.9, PLOCA, 0.78)
            blok(L / 2, -0.5, L, 0.75, G - 0.4 + 0.5, BIJELO)
            q = [tacka(0, G + 0.15, 0.6), tacka(L, G + 0.15, 0.6), tacka(L, G - 0.55, 2.1), tacka(0, G - 0.55, 2.1)]
            obje_strane(m, q, TAMNO)
            blok(L / 2, G - 0.78, L, 0.1, 0.23, TAMNO, 2.02)
            s = 0.4
            while s < L - 0.3: blok(s, 0.0, 0.12, 0.12, G - 0.6, OGRADA, 1.9); s += 4.2
    mansarda(m, P, z0 + H, 1.7, 1.6, 0.9, KROV, boja('#6b5750'))
    c = sum(P, Vector((0, 0))) / len(P)
    for _ in range(7):
        q = c + Vector((rnd.uniform(-5, 5), rnd.uniform(-5, 5)))
        if unutra(P, q): m.kutija(q.x, q.y, z0 + H + 1.7, 0.8, 0.6, 0.9, 0.1, SOKL)
m.objekat(col, kit.mat_atribut('Front · boje', 0.75))
log('Front: %d bloka' % len(K['blokovi']))
