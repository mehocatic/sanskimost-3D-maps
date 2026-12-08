# Faza znamenitosti (generator): Narodna (gradska) biblioteka, ZAVNOBIH-a 1, po Street Viewu i
# fotografiji: niska narandžasta zgrada s ravnim krovom i tamnim vijencem, niz visokih uskih prozora
# prema Staničnoj, zaobljen zapadni zid i ulaz s nadstrešnicom prema parku sa šadrvanom.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import prozori, klupa
from zajedno import log

col = kolekcija('Narodna biblioteka'); m = kit.Mreza('Narodna biblioteka')
ZID = boja('#e0855a'); SOKL = boja('#6e5348'); VIJENAC = boja('#4a4a4c'); KROV = boja('#a9a8a4')
BIJELO = boja('#f0eee8'); STAKLO = boja('#46586a'); PLOCE = boja('#a96f5c'); TAMNO = boja('#34363a')

P = tlocrt('w226968683'); z0 = min(zt(p.x, p.y) for p in P); H = 6.6

def strana(tacka_xz):
    """stranica tlocrta najbliža tački (x, z)"""
    t = B(tacka_xz)
    def raz(i):
        a, b = P[i], P[(i + 1) % len(P)]; d = b - a
        s = max(0.0, min(1.0, (t - a).dot(d) / d.length_squared)); return (t - a - d * s).length
    return min(range(len(P)), key=raz)

sjever = strana((96, 192))                                   # duga strana prema Staničnoj
ulazna = strana((87, 203))                                   # zaobljeni zid prema parku
zaobljene = {strana(t) for t in ((87, 197), (87.7, 203), (87, 209), (85, 215))}

for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 0.55, SOKL); ploha(0, L, 0.55, H, ZID)
    blok(L / 2, H - 0.12, L + 0.12, 0.2, 0.34, VIJENAC, -0.06)
    if i == sjever:
        prozori(ploha, 0.7, L - 0.7, 1.75, 0.95, 1.3, 3.85, BIJELO, STAKLO)
        for j in range(int((L - 1.4) // 1.75)):              # donja prečka na visokim prozorima
            s = 0.7 + (L - 1.4) * (j + 0.5) / int((L - 1.4) // 1.75)
            ploha(s - 0.48, s + 0.48, 2.28, 2.36, BIJELO, 0.11)
        for t in (0.15, 0.75):                               # mali otvori za zrak pod krovom
            ploha(L * t - 0.18, L * t + 0.18, 5.2, 5.5, BIJELO, 0.05)
    elif i not in zaobljene and L > 3.0:
        prozori(ploha, 0.5, L - 0.5, 2.2, 1.1, 1.3, 3.5, BIJELO, STAKLO)
ploha_krova(m, P, z0 + H + 0.05, KROV)
c = sum(P, Vector((0, 0))) / len(P)
for dx, dy in ((4, 6), (6, -9), (1, -3)):                    # svjetlarnici i ventilacija
    q = c + Vector((dx, dy))
    if unutra(P, q): m.kutija(q.x, q.y, z0 + H, 1.6, 1.2, 0.45, 0.2, boja('#c4c6c4'))

# ulaz na zaobljenom zidu: vrata, nadstrešnica, stepenik i natpis
L, u, n, blok, ploha, tacka = lice(P, m, ulazna, z0)
s = L / 2
ploha(s - 1.0, s + 1.0, 0.1, 2.9, BIJELO, 0.08); ploha(s - 0.85, s + 0.85, 0.2, 2.75, STAKLO, 0.11)
ploha(s - 0.035, s + 0.035, 0.2, 2.75, BIJELO, 0.13)
blok(s, 3.05, 4.4, 1.7, 0.24, boja('#c9704a'), 0.0)
blok(s, 0.0, 3.4, 1.6, 0.2, boja('#9c978e'), 0.0)
tekst(col, 'Natpis biblioteka', 'NARODNA BIBLIOTEKA', tacka(s, 4.2, 0.2), n, 0.55, 8.0, tuple(BIJELO), 1.5)
blok(L + 1.1, 1.4, 0.55, 0.06, 0.4, boja('#2f6b4a'), 0.02)   # zelena tabla uz ulaz

# popločano pred ulazom i pločnik uz Staničnu
def pod(pts, rgb, dz=0.09):
    Q = smjer_ccw([B(p) for p in pts]); ocisti_zelenilo(lambda t: unutra(Q, t))
    ploha_po_terenu(m, Q, lambda p: zt(p.x, p.y) + dz, rgb, 1.5)
pod([(80, 195.5), (86.5, 194.2), (86.2, 212), (84, 218.5), (79, 216), (81, 205)], PLOCE)
pod([(86, 191.6), (106, 186.6), (106.4, 188.8), (86.5, 193.9)], PLOCE)
for p, kut in (((81.8, 199.5), 1.5), ((81.8, 209.5), 1.65)):
    q = B(p); klupa(m, q, kut, zt(q.x, q.y) + 0.1, boja('#8a5a32'), TAMNO)

m.objekat(col, kit.mat_atribut('Biblioteka · boje', 0.8))
log('narodna biblioteka: %d stranica tlocrta' % len(P))
