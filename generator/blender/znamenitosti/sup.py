# Faza znamenitosti (generator): ŠUP uz Sanu po Google satelitu i Street Viewu (avgust 2024): duga
# zgrada boje breskve sa smeđim limenim krovom, prizemne radionice s čeličnim prozorima i sivim
# vratima, svijetli magacin s drvenom nadstrešnicom i zastavom EU, parking uz ulicu i zarasla
# parcela s velikim stablom. Stražnje strane i visine su procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('ŠUP')
rnd = random.Random(1961)
m = kit.Mreza('ŠUP')

BRESKVA = boja('#dca583'); SOKL = boja('#a98a76'); KROV = boja('#5a463c'); OKVIR_P = boja('#ece8e0')
STAKLO = boja('#4b5d6d'); BIJELA = boja('#e2e0d8'); CELIK = boja('#7d8894'); LIM = boja('#b9bcbc')
TAMNO = boja('#3a3c40'); DRVO = boja('#6d4a32')

def zgrada(tacke, H, zid):
    P = tlocrt(tacke); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(P, t))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, H, zid)
    return P, z0

# školska zgrada: sprat, visoki prozori, krov na četiri vode
P, z0 = zgrada([(-126.8, -65.0), (-117.5, -61.5), (-95.5, -123.0), (-107.0, -127.5)], 7.2, BRESKVA)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    blok(L / 2, -0.2, L + 0.06, 0.08, 0.9, SOKL, 0.0)
    blok(L / 2, 6.95, L + 0.2, 0.16, 0.25, OKVIR_P, 0.0)
    br = max(1, int((L - 1.0) // 3.3)); w = L / br
    for j in range(br):
        s = w * (j + 0.5)
        for zi in (1.2, 4.4):
            blok(s, zi - 0.12, 1.3, 0.08, 2.04, OKVIR_P, 0.0)
            ploha(s - 0.52, s + 0.52, zi, zi + 1.8, STAKLO, 0.095)
            ploha(s - 0.035, s + 0.035, zi, zi + 1.8, OKVIR_P, 0.11)
mansarda(m, P, z0 + 7.2, 2.9, 4.3, 0.55, KROV)
for f in (0.25, 0.6):                                                # dimnjaci
    p = B((-122.0, -63.0)).lerp(B((-101.0, -125.0)), f)
    m.kutija(p.x, p.y, z0 + 9.4, 0.6, 0.6, 1.5, 0.35, boja('#9a5f4a'))

m.objekat(col, kit.mat_atribut('ŠUP · boje', 0.75))
log('ŠUP: škola, radionice i parking')
