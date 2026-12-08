# Faza znamenitosti (generator): Club Palazzo (w227926269), po Street Viewu (avgust 2024), fotografijama
# i korisnikovom opisu.
# - na Ključkoj: crvena jednospratnica s natpisom "club palazzo", tamni zastakljeni ulaz i smeđa vrata
# - iza nje duga sala pod kosim krovom prema Sani
# - na riječnoj strani betonska terasa na stubovima, s ogradom, stolovima i crnim krovom
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Club Palazzo')
m = kit.Mreza('Club Palazzo')

CRVENA = boja('#a93a30'); CRVENA_T = boja('#8e2f28'); KREM = boja('#d9c39a'); SOKL = boja('#7d6f62')
STAKLO = boja('#34404c'); OKVIR = boja('#43291c'); ROLETA = boja('#9a7a55'); BIJELO = boja('#ece7da')
ZID = boja('#d6cdbd'); KROV = boja('#6e4a40'); KROV_T = boja('#5d3e36'); BETON = boja('#aaa79f'); BETON_T = boja('#8c8981')
CRNA = boja('#1f2022'); STOL = boja('#cfc6b4')

F = B((12.75, 250.4))                                        # sredina pročelja na Ključkoj
G = B((-33.7, 270.3))                                        # sredina kraja prema Sani
u = (G - F).normalized(); v = Vector((-u.y, u.x)); DUZ = (G - F).length
ang = math.atan2(u.y, u.x)
def W(a, b, z=None):
    p = F + u * a + v * b
    return (p.x, p.y) if z is None else (p.x, p.y, z)
def P4(a0, a1, b0, b1):
    return smjer_ccw([Vector(W(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
z0 = min(zt(*W(a, b)) for a in (1.5, 11.0) for b in (-5.5, 5.5))

# ---------------------------------------- crvena kuća na Ključkoj ------------------------------------
KA0, KA1, KB, KH = 1.5, 11.0, 5.4, 7.8
K = P4(KA0, KA1, -KB, KB)
for i in range(4):
    L, t, n, blok, ploha, tacka = lice(K, m, i, z0)
    celo = n.dot(u) < -0.9
    ploha(0, L, 0, KH, CRVENA if celo else CRVENA_T)
    blok(L / 2, KH - 0.35, L + 0.3, 0.25, 0.35, KREM)
    if celo:
        # zastakljeni ulaz u četiri polja i smeđa vrata sa strane (desno gledano s ulice)
        desno = 1.0                                          # smjer stranice t je desno za posmatrača
        s = lambda d: L / 2 + desno * d
        ploha(*sorted((s(-4.4), s(1.9))), 0.15, 3.25, OKVIR, 0.05)
        for j in range(4):
            a0 = -4.25 + j * 1.52
            ploha(*sorted((s(a0), s(a0 + 1.36))), 0.3, 2.65, STAKLO, 0.09)
            ploha(*sorted((s(a0), s(a0 + 1.36))), 2.75, 3.12, STAKLO, 0.09)
        ploha(*sorted((s(3.0), s(4.4))), 0.15, 2.95, OKVIR, 0.07)
        ploha(*sorted((s(3.2), s(4.2))), 1.5, 2.6, STAKLO, 0.1)
        blok(s(-1.25), 0.0, 6.6, 0.7, 0.18, BETON)
        for d in (-2.2, 2.4):                                # prozori na spratu sa smeđim roletama
            ploha(*sorted((s(d - 1.05), s(d + 1.05))), 5.45, 7.05, KREM, 0.05)
            ploha(*sorted((s(d - 0.92), s(d + 0.92))), 5.55, 6.95, STAKLO, 0.08)
            ploha(*sorted((s(d - 0.92), s(d))), 5.9, 6.95, ROLETA, 0.1)
        n_ = n.copy(); q = tacka(L / 2, 4.35, 0.14)
        tekst(col, 'Natpis club', 'club', (q[0] - t.x * desno * 2.9, q[1] - t.y * desno * 2.9, z0 + 4.92), n_, 0.62, 2.0, tuple(BIJELO), 1.5)
        tekst(col, 'Natpis palazzo', 'palazzo', q, n_, 1.25, 8.2, tuple(BIJELO), 1.5)
ploha_krova(m, K, z0 + KH - 0.02, boja('#6f6a66'))

# ---------------------------------------- sala iza kuće ----------------------------------------------
SA0, SA1, SB, SH, SU = KA1, DUZ, 4.9, 5.2, 2.3
Sd = min(zt(*W(a, b)) for a in (SA0, (SA0 + SA1) / 2, SA1) for b in (-SB, SB))
S = P4(SA0, SA1, -SB, SB)
for i in range(4):
    L, t, n, blok, ploha, tacka = lice(S, m, i, z0)
    ploha(0, L, Sd - z0, 0.6, SOKL, 0.02); ploha(0, L, 0.6, SH, ZID)
    if abs(n.dot(v)) > 0.9:
        br = int(L // 5.5)
        for j in range(br):
            s = (L - br * 5.5) / 2 + 5.5 * (j + 0.5)
            ploha(s - 0.75, s + 0.75, 1.5, 2.9, OKVIR, 0.05); ploha(s - 0.65, s + 0.65, 1.6, 2.8, STAKLO, 0.08)
    elif n.dot(u) > 0.9:                                     # vrata sale na terasu
        ploha(L / 2 - 2.6, L / 2 + 2.6, 2.5, 5.1, OKVIR, 0.05)
        for j in range(4): ploha(L / 2 - 2.45 + j * 1.25, L / 2 - 1.3 + j * 1.25, 2.6, 4.95, STAKLO, 0.09)
for s in (-1, 1):
    obje_strane(m, [W(SA0, s * (SB + 0.4), z0 + SH - 0.1), W(SA1 + 0.3, s * (SB + 0.4), z0 + SH - 0.1),
                    W(SA1 + 0.3, 0, z0 + SH + SU), W(SA0, 0, z0 + SH + SU)], KROV if s > 0 else KROV_T)
for a in (SA0 + 0.02, SA1):
    obje_strane(m, [W(a, -SB, z0 + SH), W(a, SB, z0 + SH), W(a, 0, z0 + SH + SU - 0.1)], ZID)

# ---------------------------------------- betonska terasa s crnim krovom -----------------------------
TA0, TA1, TB, POD = DUZ, DUZ + 12.0, 6.0, z0 + 2.5           # pod je iznad kamenog zida koji prolazi ispod
PT = P4(TA0 - 0.5, TA1 + 1.5, -TB - 1.5, TB + 1.5)
ocisti_zelenilo(lambda p: unutra(PT, p))
c = W((TA0 + TA1) / 2, 0); m.kutija(c[0], c[1], POD - 0.45, TA1 - TA0, 2 * TB, 0.45, ang, BETON)
for a in (TA0 + 0.5, (TA0 + TA1) / 2, TA1 - 0.3):              # betonski stubovi do tla
    for b in (-TB + 0.3, 0.0, TB - 0.3):
        q = W(a, b); dno = zt(*q) - 0.6
        if dno < POD - 0.5: m.kutija(q[0], q[1], dno, 0.42, 0.42, POD - 0.45 - dno, ang, BETON_T)
def ograda(a0, b0, a1, b1):
    L = math.hypot(a1 - a0, b1 - b0); br = max(1, int(L / 1.5))
    for i in range(br + 1):
        k_ = i / br; q = W(a0 + (a1 - a0) * k_, b0 + (b1 - b0) * k_)
        m.kutija(q[0], q[1], POD, 0.09, 0.09, 1.05, ang, CRNA)
    for h in (0.4, 0.7, 1.03): greda(m, W(a0, b0, POD + h), W(a1, b1, POD + h), 0.06, CRNA)
ograda(TA1 - 0.1, -TB + 0.1, TA1 - 0.1, TB - 0.1)
for s in (-1, 1): ograda(TA0 + 0.2, s * (TB - 0.1), TA1 - 0.1, s * (TB - 0.1))
for a in (TA0 + 2.6, TA0 + 6.0, TA0 + 9.4):                    # stolovi i stolice
    for b in (-3.4, 0.0, 3.4):
        q = W(a, b)
        m.kutija(q[0], q[1], POD, 0.1, 0.1, 0.7, ang, CRNA); m.kutija(q[0], q[1], POD + 0.7, 0.8, 0.8, 0.07, ang, STOL)
        for da in (-0.75, 0.75):
            r = W(a + da, b); m.kutija(r[0], r[1], POD, 0.4, 0.45, 0.45, ang, CRNA)
            r = W(a + da * 1.25, b); m.kutija(r[0], r[1], POD + 0.45, 0.08, 0.45, 0.45, ang, CRNA)
for a in (TA0 + 0.3, (TA0 + TA1) / 2, TA1 - 0.25):             # crni krov na stubovima, blago nagnut
    for s in (-1, 1):
        q = W(a, s * (TB - 0.25)); m.kutija(q[0], q[1], POD, 0.16, 0.16, 3.15 - 0.4 * (a - TA0) / (TA1 - TA0), ang, CRNA)
r0, r1 = POD + 3.3, POD + 2.88
gore = [W(TA0, -TB - 0.35, r0), W(TA1 + 0.45, -TB - 0.35, r1), W(TA1 + 0.45, TB + 0.35, r1), W(TA0, TB + 0.35, r0)]
dolje = [(x, y, z - 0.22) for x, y, z in gore]
obje_strane(m, gore, CRNA); obje_strane(m, dolje, boja('#2c2e31'))
for i in range(4):
    j = (i + 1) % 4; obje_strane(m, [dolje[i], dolje[j], gore[j], gore[i]], CRNA)

m.objekat(col, kit.mat_atribut('Club Palazzo · boje', 0.8))
log('Club Palazzo: kuća, sala i terasa, tlo %.2f' % z0)
