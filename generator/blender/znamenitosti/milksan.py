# Faza znamenitosti (generator): mljekara Milk-San (Aleja šehida) po Google satelitu i Street Viewu
# (avgust 2024): duga sivo-plava hala sa solarnim panelima i natpisom, četvrtasta hala s dva polja
# panela, dvorište s inox tankovima i cisternama. Visine i sjeverne strane su procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Milk-San')
rnd = random.Random(1968)
m = kit.Mreza('Milk-San')

SIVA = boja('#b6bcc4'); PLAVA = boja('#7fa6cf'); BIJELA = boja('#e4e5e2'); STAKLO = boja('#44596d')
PANEL = boja('#2b3550'); PREGRADA = boja('#8e99ac'); TAMNA = boja('#4a4d52'); INOX = boja('#c8ccd0')
LOGO = boja('#1c4f9c')

def hala(tacke, H, zid):
    P = tlocrt(tacke); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(P, t))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, H, zid)
        blok(L / 2, H, L + 0.2, 0.22, 0.35, BIJELA, -0.11)          # atika
    ploha_krova(m, P, z0 + H, TAMNA)
    return P, z0

def prozori(P, z0, i, od, do, zi, vis, sir=1.15, razmak=1.45):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    s = od + sir / 2
    while s + sir / 2 <= min(do, L - 0.4):
        blok(s, zi - 0.1, sir + 0.16, 0.08, vis + 0.2, BIJELA, 0.0)
        ploha(s - sir / 2, s + sir / 2, zi, zi + vis, STAKLO, 0.095)
        s += razmak

def tacka_krova(A, Bb, C, Dd, s, t):
    return (A.lerp(Bb, s)).lerp(Dd.lerp(C, s), t)

def paneli(cetiri, z, s0, s1, t0, t1, kolona, redova):
    """polje solarnih panela na ravnom krovu zadanom s četiri ugla (x, z)"""
    A, Bb, C, Dd = [B(p) for p in cetiri]
    ds, dt = (s1 - s0) / kolona, (t1 - t0) / redova
    for i in range(kolona):
        for j in range(redova):
            q = [tacka_krova(A, Bb, C, Dd, s0 + ds * (i + a), t0 + dt * (j + b))
                 for a, b in ((0.06, 0.08), (0.94, 0.08), (0.94, 0.9), (0.06, 0.9))]
            q = smjer_ccw(q)
            m.poly([(p.x, p.y, z + 0.18) for p in q], PANEL)

# duga hala
DUGA = [(-145.5, -153.4), (-107.9, -132.2), (-114.2, -120.5), (-151.8, -143.6)]
H = 8.4
P, z0 = hala(DUGA, H, SIVA)
jug = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((-0.4, -1)).normalized()))
sjever = (jug + 2) % 4
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    blok(L / 2, 3.55, L + 0.1, 0.07, 0.75, PLAVA, 0.0)              # plavi pojas
for i in (jug, sjever):
    L = lice(P, m, i, z0)[0]
    prozori(P, z0, i, 1.5, L * 0.46, 5.1, 1.35)
    prozori(P, z0, i, L * 0.56, L * 0.78, 5.1, 1.35)
    prozori(P, z0, i, 1.5, L * 0.46, 1.4, 1.35)
    prozori(P, z0, i, L * 0.56, L * 0.7, 1.4, 1.35)
L, u, n, blok, ploha, tacka = lice(P, m, jug, z0)
ploha(L - 1.6, L, -0.2, H, PLAVA, 0.03)                             # plavi ugao
c_s, c_z, rx, rz = L * 0.86, 6.5, 2.6, 1.15                         # ovalni znak
m.poly([tacka(c_s + math.cos(math.tau * i / 24) * rx, c_z + math.sin(math.tau * i / 24) * rz, 0.1) for i in range(24)], BIJELA)
m.poly([tacka(c_s + math.cos(math.tau * i / 24) * rx * 0.9, c_z + math.sin(math.tau * i / 24) * rz * 0.84, 0.12) for i in range(24)], LOGO)
tekst(col, 'MilkSan znak', 'milksan', tacka(c_s, c_z, 0.17), n, 1.15, rx * 1.55, BIJELA)
ploha(L * 0.5 - 1.6, L * 0.5 + 1.6, 0.0, 3.0, TAMNA, 0.05)           # vrata za utovar
blok(L * 0.5, 3.1, 4.6, 1.4, 0.18, TAMNA, 0.0)                       # nadstrešnica
paneli(DUGA, z0 + H, 0.02, 0.47, 0.08, 0.92, 12, 5)
paneli(DUGA, z0 + H, 0.50, 0.92, 0.08, 0.92, 11, 5)

# četvrtasta hala: bijeli okvir krova, dva polja panela i dva tamna
KVADRAT = [(-164.9, -146.3), (-148.8, -137.2), (-160.8, -115.5), (-177.6, -124.3)]
H2 = 7.0
P, z0 = hala(KVADRAT, H2, SIVA)
for i in range(len(P)):
    L = lice(P, m, i, z0)[0]
    prozori(P, z0, i, 1.6, L - 1.0, 4.4, 1.1, 1.3, 3.2)
i = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((1, -0.5)).normalized()))
L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
for s in (L * 0.3, L * 0.68):
    ploha(s - 1.7, s + 1.7, 0.0, 3.4, TAMNA, 0.04)                   # velika vrata prema dvorištu
A, Bb, C, Dd = [B(p) for p in KVADRAT]
for s0, s1, t0, t1 in ((0.0, 1.0, 0.485, 0.515), (0.485, 0.515, 0.0, 1.0)):
    q = smjer_ccw([tacka_krova(A, Bb, C, Dd, s, t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])
    m.poly([(p.x, p.y, z0 + H2 + 0.3) for p in q], BIJELA)
paneli(KVADRAT, z0 + H2, 0.04, 0.47, 0.04, 0.47, 6, 5)
paneli(KVADRAT, z0 + H2, 0.04, 0.47, 0.53, 0.96, 6, 5)
# niska tamna dogradnja sa sjevera i bijela pomoćna zgrada s jugozapada
hala([(-165.8, -152.2), (-159.0, -161.7), (-150.2, -156.2), (-156.3, -146.5)], 4.6, boja('#8d9096'))
P, z0 = hala([(-177.5, -111.5), (-171.0, -116.5), (-165.5, -109.5), (-172.0, -104.5)], 3.4, BIJELA)
ploha_krova(m, uvuci(P, 0.2), z0 + 3.42, boja('#d4d6d6'))

m.objekat(col, kit.mat_atribut('Milk-San · boje', 0.7))
log('Milk-San: mljekara')
