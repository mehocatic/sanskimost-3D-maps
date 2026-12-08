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

# prizemne radionice: bijeli parapet, čelični prozori na sitna okna, siva dvokrilna vrata, limeni krov
P, z0 = zgrada([(-128.5, -36.0), (-138.5, -40.0), (-129.0, -63.5), (-119.0, -59.8)], 4.0, BIJELA)
zapad = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((-1, 0.4)).normalized()))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    if i in (zapad, (zapad + 2) % 4):
        polja = 6; w = L / polja
        for j in range(polja):
            s0 = w * j; s = s0 + w / 2
            blok(s0 + 0.1, 0.0, 0.2, 0.14, 4.0, CELIK, 0.0)
            if j in (2, 4):
                ploha(s - 1.35, s + 1.35, 0.05, 3.5, CELIK, 0.05)
                ploha(s - 0.03, s + 0.03, 0.05, 3.5, TAMNO, 0.07)
            else:
                ploha(s0 + 0.35, s0 + w - 0.15, 1.5, 3.5, CELIK, 0.04)
                for k in range(5):
                    a = s0 + 0.4 + (w - 0.6) * k / 5
                    for zi in (1.58, 2.22, 2.86):
                        ploha(a + 0.03, a + (w - 0.6) / 5 - 0.03, zi, zi + 0.56, STAKLO, 0.06)
    else:                                                            # čeoni zid s garažnim vratima
        ploha(L / 2 - 1.5, L / 2 + 1.5, 0.05, 3.0, CELIK, 0.05)
        for s in (L / 2 - 0.9, L / 2, L / 2 + 0.9):
            ploha(s - 0.3, s + 0.3, 2.35, 2.75, STAKLO, 0.07)
dvovodni(m, P, z0 + 4.0, 1.5, 0.6, LIM, BIJELA)

# svijetli magacin zapadno od škole i drvena nadstrešnica sa zastavom EU
P, z0 = zgrada([(-140.8, -85.4), (-129.6, -81.6), (-134.9, -65.8), (-146.0, -69.6)], 4.2, boja('#cfccc0'))
jug = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((-0.3, -1)).normalized()))
L, u, n, blok, ploha, tacka = lice(P, m, jug, z0)
ploha(L * 0.62, L * 0.62 + 1.3, 0.05, 2.4, CELIK, 0.04)
for s in (L * 0.18, L * 0.36):
    ploha(s - 0.6, s + 0.6, 2.4, 3.3, STAKLO, 0.04)
dvovodni(m, P, z0 + 4.2, 1.7, 0.35, boja('#d3d5d2'), boja('#cfccc0'))
# poluotvoreni dio sa sjeverne strane (tamni ravni krov s opremom)
P, z0 = zgrada([(-139.5, -92.5), (-129.0, -89.0), (-131.0, -83.0), (-141.5, -86.5)], 2.9, boja('#85878a'))
ploha_krova(m, uvuci(P, -0.3), z0 + 2.95, boja('#4b4e52'))
Q = tlocrt([(-137.6, -66.2), (-132.6, -64.4), (-134.0, -60.4), (-139.0, -62.2)])
z0 = min(zt(p.x, p.y) for p in Q)
ocisti_zelenilo(lambda t: unutra(Q, t))
for p in Q:
    greda(m, (p.x, p.y, z0), (p.x, p.y, z0 + 2.7), 0.2, DRVO)
for i in range(4):
    a, b = Q[i], Q[(i + 1) % 4]
    for h in (1.0, 2.55):
        greda(m, (a.x, a.y, z0 + h), (b.x, b.y, z0 + h), 0.12, DRVO)
dvovodni(m, Q, z0 + 2.7, 1.1, 0.45, boja('#6a4635'), DRVO)
# stub sa zastavom EU i tablom projekta
p = B((-141.2, -61.5)); z = zt(p.x, p.y)
greda(m, (p.x, p.y, z), (p.x, p.y, z + 4.6), 0.14, CELIK)
obje_strane(m, [(p.x + 0.1, p.y, z + 2.4), (p.x + 2.2, p.y + 0.5, z + 2.4), (p.x + 2.2, p.y + 0.5, z + 3.7), (p.x + 0.1, p.y, z + 3.7)], boja('#1d3f94'))
for k in range(12):
    a = math.tau * k / 12
    m.kutija(p.x + 1.15 + math.cos(a) * 0.42, p.y + 0.22 + math.cos(a) * 0.1, z + 3.0 + math.sin(a) * 0.42, 0.12, 0.1, 0.12, 0.23, boja('#f2d23a'))
m.kutija(p.x + 2.75, p.y + 0.65, z + 2.3, 0.9, 0.12, 1.5, 0.23, boja('#e9e7de'))
# metalna ograda s kapijom između radionica i škole
ograda(m, [(-141.8, -58.5), (-137.0, -62.4)], 1.5, TAMNO, 0.5, (0.15, 0.95), 0.05)
ograda(m, [(-132.6, -64.2), (-129.2, -63.6)], 1.5, TAMNO, 0.5, (0.15, 0.95), 0.05)

# prilazi i parking: isti asfalt kao ceste
am = kit.Mreza('ŠUP asfalt')
PARKING = [(-181.0, -62.5), (-172.0, -66.5), (-148.0, -37.5), (-156.0, -30.5)]
for pts in (PARKING,
            [(-150.0, -37.5), (-140.5, -34.5), (-136.0, -41.0), (-127.0, -62.5), (-129.0, -66.0), (-146.0, -69.8),
             (-147.5, -62.0), (-145.5, -48.0)],                       # prilaz ispred radionica i magacina
            [(-128.5, -63.0), (-124.0, -66.0), (-111.0, -104.0), (-114.0, -110.0), (-127.0, -100.0), (-130.5, -82.0)]):
    podloga(am, pts, kit.boja('asfalt'), 0.055)
am.objekat(col, kit.mat_boja('Asfalt · ŠUP', kit.boja('asfalt'), 0.85))
# parkirna mjesta: dva reda, crte okomite na ulicu
A, E = B((-181.0, -62.5)), B((-156.0, -30.5))                         # rub uz ulicu
D_, C_ = B((-172.0, -66.5)), B((-148.0, -37.5))                       # rub uz travu
duz = (E - A).length; br = int(duz // 2.7)
for k in range(br + 1):
    f = k / br
    for g0, g1 in ((0.03, 0.4), (0.6, 0.97)):
        a = A.lerp(E, f).lerp(D_.lerp(C_, f), g0); b = A.lerp(E, f).lerp(D_.lerp(C_, f), g1)
        v = (E - A).normalized() * 0.07
        q = smjer_ccw([a - v, a + v, b + v, b - v])
        m.poly([(p.x, p.y, zt(p.x, p.y) + 0.12) for p in q], boja('#e6e6e2'))
for k in range(br):
    f = (k + 0.5) / br
    for g in (0.21, 0.79):
        if rnd.random() < 0.62:
            p = A.lerp(E, f).lerp(D_.lerp(C_, f), g)
            smjer = D_.lerp(C_, f) - A.lerp(E, f)
            auto(m, p, math.atan2(smjer.y, smjer.x), zt(p.x, p.y) + 0.08, rnd.choice(AUTA))
# šljunčani rub uz parking i zarasla parcela s velikim stablom
podloga(m, [(-172.0, -66.5), (-168.5, -68.5), (-145.0, -41.0), (-148.0, -37.5)], boja('#a89f8c'), 0.07)
PARCELA = [(-168.5, -68.5), (-167.0, -88.0), (-158.0, -90.0), (-153.5, -78.0), (-150.5, -56.0), (-146.5, -43.0), (-145.0, -41.0)]
Q = podloga(m, PARCELA, boja('#7d8148'), 0.07)
xs = [p[0] for p in PARCELA]; zs = [p[1] for p in PARCELA]
for _ in range(520):                                                  # busenje visoke trave i korova
    t = B((rnd.uniform(min(xs), max(xs)), rnd.uniform(min(zs), max(zs))))
    if not unutra(Q, t): continue
    s = rnd.uniform(0.25, 0.7)
    m.kutija(t.x, t.y, zt(t.x, t.y), s, s, rnd.uniform(0.2, 0.6), rnd.uniform(0, 3.1),
             boja(rnd.choice(('#8f8a55', '#a79a66', '#5f7437', '#6d7f3d'))))
drvo(col, (-163.0, -82.0), 1.5, rnd)
for p in ((-165.0, -73.0), (-157.0, -64.0)):
    drvo(col, p, 0.4, rnd)

m.objekat(col, kit.mat_atribut('ŠUP · boje', 0.75))
log('ŠUP: škola, radionice i parking')
