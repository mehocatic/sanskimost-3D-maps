# Faza znamenitosti (generator): mala trgovina SEJA preko puta vrtića, u ulici Alekse Šantića.
# Po Street Viewu (april i avgust 2024), satelitu i korisnikovom opisu: bijeli blok s bež prizemljem, lođama i
# ulazom u trgovinu pod nadstrešnicom, veliki plavi natpis SEJA, tamni dijelovi na krajevima; južno bijela kuća
# s tamnim krovom, balkonima s cvijećem i zatvorenim bijelim prizemljem; parking uz ulicu i željezna kapija.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Mala SEJA')                      # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Mala SEJA')
rnd = random.Random(171)
m = kit.Mreza('Mala SEJA')

BIJELO = boja('#eeeeea'); BEZ = boja('#d9d3bf'); TAMNO = boja('#3b3e44'); LIM = boja('#6a6e74'); KROV = boja('#34373d')
STAKLO = boja('#3c4a58'); OKVIR = boja('#f4f4f1'); PLAVA = boja('#1d4ea6'); ROLETNA = boja('#b9bbbd'); SOKL = boja('#7d7a74')
PLOCE = boja('#a29e97'); IVICNJAK = boja('#cfccc3'); CVIJET = boja('#b8392f'); LIST = boja('#4d6b35'); DRVO = boja('#8a6243')

ocisti_zelenilo(lambda t: -1054 < t.x < -1029 and 230 < t.y < 272)


def prozor(ploha, blok, c, h, sir, vis, roletna=0.0):
    ploha(c - sir / 2 - 0.09, c + sir / 2 + 0.09, h - 0.09, h + vis + 0.09, OKVIR, 0.03)
    ploha(c - sir / 2, c + sir / 2, h, h + vis, STAKLO, 0.05)
    ploha(c - 0.035, c + 0.035, h, h + vis, OKVIR, 0.07)
    if roletna: ploha(c - sir / 2, c + sir / 2, h + vis * (1 - roletna), h + vis, ROLETNA, 0.08)
    blok(c, h - 0.17, sir + 0.3, 0.14, 0.08, ROLETNA)


# --------------------------------------------- blok s trgovinom -----------------------------------------------
P = tlocrt([(-1036.0, -253.0), (-1051.5, -255.0), (-1050.5, -267.0), (-1034.2, -268.2)])
z0 = min(zt(p.x, p.y) for p in P)
PRIZ, VIS = 3.8, 10.4
for i in range(len(P)):
    L, u_, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0.0, L, -1.0, 0.25, SOKL)
    ploha(0.0, L, 0.25, PRIZ, BEZ)
    ploha(0.0, L, PRIZ, VIS, BIJELO)
    blok(L / 2, VIS, L + 0.1, 0.22, 0.22, TAMNO, -0.1)
    if n.x > 0.8:                                               # pročelje prema ulici (s = od juga prema sjeveru)
        k = L / 15.2
        prozor(ploha, blok, 1.8 * k, 6.5, 1.15, 1.35)
        for s0, s1 in ((3.8, 6.6), (8.2, 11.5)):                # dvije lođe: udubljene, s vratima
            ploha(s0 * k, s1 * k, 6.0, 8.5, boja('#c9cac8'), 0.02)
            ploha((s0 + 0.3) * k, (s1 - 0.7) * k, 6.0, 7.75, STAKLO, 0.04)
            ploha((s0 + s1) / 2 * k - 0.04, (s0 + s1) / 2 * k + 0.04, 6.0, 7.75, OKVIR, 0.06)
            blok((s0 + s1) / 2 * k, 8.5, (s1 - s0) * k + 0.3, 0.2, 0.16, OKVIR)
            blok((s0 + s1) / 2 * k, 5.85, (s1 - s0) * k + 0.3, 0.2, 0.16, OKVIR)
            for s in (s0, s1): blok(s * k, 5.85, 0.16, 0.2, 2.8, OKVIR)
        prozor(ploha, blok, 13.6 * k, 6.7, 1.7, 1.25)
        # ulaz u trgovinu, ormar kod ulaza, plakat
        ploha(7.1 * k, 11.9 * k, 0.25, 3.05, OKVIR, 0.03)
        for j in range(5):
            ploha((7.2 + j * 0.93) * k, (8.05 + j * 0.93) * k, 0.35, 2.35, STAKLO, 0.05)
            ploha((7.2 + j * 0.93) * k, (8.05 + j * 0.93) * k, 2.45, 2.95, STAKLO, 0.05)
        ploha(10.1 * k, 10.9 * k, 0.35, 2.3, boja('#2f8a45'), 0.07)
        blok(4.7 * k, 0.25, 2.7 * k, 0.8, 1.9, LIM); blok(4.7 * k, 2.15, 2.85 * k, 1.0, 0.18, TAMNO)
        ploha(6.35 * k, 6.95 * k, 1.35, 2.2, boja('#c64a3a'), 0.04)
        # nadstrešnica pred ulazom na tankim stubovima
        blok(11.4 * k, 3.15, 8.2 * k, 2.4, 0.12, ROLETNA)
        blok(11.4 * k, 3.27, 8.2 * k, 2.4, 0.05, boja('#cdd5da'))
        for s in (8.0, 14.8):
            blok(s * k, 0.0, 0.1, 0.1, 3.15, LIM, 2.25)
        # gajbe s voćem i povrćem desno od ulaza
        for j in range(6):
            s = (12.4 + (j % 3) * 0.85) * k
            blok(s, 0.15 + (j // 3) * 0.55, 0.75, 0.6, 0.45, DRVO, 0.1)
            blok(s, 0.58 + (j // 3) * 0.55, 0.6, 0.45, 0.08, rnd.choice((boja('#c9531f'), boja('#7aa032'), boja('#d8b52a'))), 0.18)
        # veliki plavi natpis SEJA ispod lođa
        mjesto = tacka(7.6 * k, 4.85, 0.12)
        tekst(col, 'SEJA ulica', 'SEJA', mjesto, n, 2.55, 9.0, tuple(PLAVA), 0.25)
        blok(7.6 * k, 3.98, 8.8, 0.06, 0.16, PLAVA)
        # tamna obloga na sjevernom i južnom kraju
        blok(L - 0.9, 0.0, 1.9, 0.75, 7.2, TAMNO)
        for j in range(6): blok(L - 1.7 + j * 0.3, 0.2, 0.05, 0.8, 6.9, LIM)
        blok(0.75, 8.6, 1.5, 0.3, 3.4, LIM)
        for j in range(5): blok(0.2 + j * 0.28, 8.6, 0.06, 0.34, 3.4, TAMNO)
        blok(0.9, 8.0, 1.0, 0.45, 0.7, OKVIR, 0.3)              # vanjska jedinica klime
    elif n.y > 0.8:                                             # sjeverni zid: slijep, s velikim natpisom
        mjesto = tacka(L / 2, 6.6, 0.12)
        tekst(col, 'SEJA sjever', 'SEJA', mjesto, n, 3.9, L - 3.0, tuple(PLAVA), 0.25)
        blok(L / 2, 4.55, L - 3.2, 0.06, 0.28, PLAVA)
    elif n.x < -0.8 or n.y < -0.8:
        br = max(1, int(L // 3.6))
        for j in range(br):
            c = (j + 0.5) * L / br
            prozor(ploha, blok, c, 6.5, 1.3, 1.35)
            if n.x < -0.8: prozor(ploha, blok, c, 1.2, 1.3, 1.2)
ploha_krova(m, P, z0 + VIS - 0.05, boja('#8b8f93'))
for x, z in ((-1045.0, -262.0), (-1040.0, -258.0)):
    q = B((x, z)); m.kutija(q.x, q.y, z0 + VIS, 1.4, 1.0, 0.7, 0.1, ROLETNA)

# --------------------------------------------- bijela kuća ----------------------------------------------------
K = tlocrt([(-1036.6, -236.4), (-1049.0, -237.2), (-1048.2, -253.2), (-1036.0, -253.0)])
zk = min(zt(p.x, p.y) for p in K)
STREHA = 8.3
for i in range(len(K)):
    L, u_, n, blok, ploha, tacka = lice(K, m, i, zk)
    ploha(0.0, L, -1.0, STREHA, BIJELO)
    if n.x > 0.8:                                               # prema ulici (s = od juga)
        k = L / 16.6
        br = 14                                                 # zatvoreno prizemlje od bijelih panela
        for j in range(br):
            ploha((j + 0.05) * L / br, (j + 0.95) * L / br, 0.25, 1.4, OKVIR, 0.06)
            ploha((j + 0.05) * L / br, (j + 0.95) * L / br, 1.48, 2.75, OKVIR, 0.06)
        ploha(0.0, L, 0.0, 2.9, boja('#d5d6d4'), 0.04)
        blok(L / 2, 2.95, L + 0.2, 0.75, 0.14, ROLETNA)
        for h in (3.6, 6.15):
            prozor(ploha, blok, 2.9 * k, h + 0.35, 2.2, 1.3, 0.7)
            prozor(ploha, blok, 14.0 * k, h + 0.35, 1.5, 1.3, 0.75)
        for h in (3.2, 5.85):                                   # dva balkona s ogradom i cvijećem
            ploha(5.6 * k, 11.4 * k, h, h + 2.35, boja('#d8d9d6'), 0.02)
            ploha(7.0 * k, 9.6 * k, h + 0.1, h + 2.1, STAKLO, 0.04)
            ploha(8.27 * k, 8.34 * k, h + 0.1, h + 2.1, OKVIR, 0.06)
            blok(8.5 * k, h - 0.05, 6.2 * k, 1.25, 0.18, OKVIR)
            blok(8.5 * k, h + 1.05, 6.2 * k, 0.07, 0.08, TAMNO, 1.17)
            for j in range(22):
                blok((5.45 + j * 0.29) * k, h + 0.13, 0.05, 0.05, 0.95, TAMNO, 1.18)
            for j in range(7):
                s = (5.7 + j * 0.93) * k
                blok(s, h + 1.12, 0.4, 0.3, 0.2, DRVO, 1.1)
                blok(s, h + 1.3, 0.36, 0.32, 0.22, rnd.choice((CVIJET, LIST, CVIJET)), 1.09)
                blok(s + 0.1, h + 0.35, 0.18, 0.12, 0.75, LIST, 1.22)
        for s in (0.35, L - 0.35):
            blok(s, 0.0, 0.14, 0.12, STREHA, TAMNO)
    else:
        br = max(1, int(L // 3.8))
        for j in range(br):
            for h in (1.1, 3.9, 6.5):
                prozor(ploha, blok, (j + 0.5) * L / br, h, 1.2, 1.25, 0.4 if h > 2 else 0.0)

# tamni četverovodni krov sa sljemenom sjever-jug i zabatom prema ulici


def t(x, z, h):
    q = B((x, z)); return (q.x, q.y, zk + h)


kr = [(-1035.6, -235.5), (-1050.0, -236.3), (-1049.2, -253.4), (-1035.1, -253.2)]
s0, s1 = (-1042.8, -241.8), (-1042.4, -248.6)
for tacke in (((0, 1), (s0,)), ((1, 2), (s1, s0)), ((2, 3), (s1,)), ((3, 0), (s0, s1))):
    (a, b), vrh = tacke
    obje_strane(m, [t(*kr[a], STREHA), t(*kr[b], STREHA)] + [t(*p, STREHA + 2.9) for p in vrh], KROV)
for a, b in zip(kr, kr[1:] + kr[:1]):
    greda(m, t(*a, STREHA - 0.05), t(*b, STREHA - 0.05), 0.35, TAMNO)
greda(m, t(*s0, STREHA + 2.95), t(*s1, STREHA + 2.95), 0.28, TAMNO)
# istaknuti zabat nad balkonima
a, b, v = (-1034.9, -241.6), (-1034.7, -248.4), (-1034.8, -245.0)
leda = (-1041.0, -245.0)
for p in (a, b):
    obje_strane(m, [t(*p, 8.55), t(*v, 10.7), t(*leda, 10.7), t(-1040.0, p[1], 8.55)], KROV)
    greda(m, t(*p, 8.55), t(*v, 10.7), 0.3, TAMNO)
obje_strane(m, [t(-1036.1, -242.2, STREHA - 0.1), t(-1036.0, -247.8, STREHA - 0.1), t(-1036.0, -245.0, 10.4)], BIJELO)
# istureni južni dio s vlastitim malim krovom
q = B((-1036.0, -238.4)); m.kutija(q.x, q.y, zk + 2.9, 1.4, 3.4, 5.4, 0.04, BIJELO)
for h in (3.9, 6.5):
    m.kutija(q.x + 0.72, q.y, zk + h, 0.06, 1.2, 1.2, 0.04, STAKLO)
for s in (-1, 1):
    obje_strane(m, [t(-1034.9, -238.4 - s * 2.1, 8.3), t(-1034.9, -238.4, 9.5), t(-1039.0, -238.4, 9.5), t(-1039.0, -238.4 - s * 2.1, 8.3)], KROV)

# --------------------------------------------- dvorište, kapija i parking --------------------------------------
podloga(m, [(-1036.1, -236.0), (-1029.6, -236.4), (-1029.0, -268.4), (-1034.2, -268.6)], PLOCE, 0.08)
podloga(m, [(-1052.0, -231.0), (-1030.0, -231.5), (-1030.2, -236.2), (-1052.2, -235.6)], PLOCE, 0.07)
zid(m, [(-1029.5, -236.4), (-1028.9, -268.4)], 0.14, 0.3, IVICNJAK)
# kocke na parkingu: tanke tamnije fuge u oba smjera
FUGA = boja('#86827c')
for j in range(36):                                          # poprečno na ulicu
    z = -237.0 - j * 0.88
    xz, xi = -1036.0 + (z + 236.0) * -0.056, -1029.6 + (z + 236.0) * -0.0188
    a_, b_ = B((xz + 0.15, z)), B((xi - 0.2, z))
    greda(m, (a_.x, a_.y, zt(a_.x, a_.y) + 0.07), (b_.x, b_.y, zt(b_.x, b_.y) + 0.07), 0.05, FUGA)
for dx in (1.1, 2.2, 3.3, 4.4, 5.5):                         # uzduž ulice
    a_, b_ = B((-1036.0 + dx, -237.0)), B((-1034.4 + dx, -267.8))
    for i in range(8):
        p, q = a_.lerp(b_, i / 8), a_.lerp(b_, (i + 1) / 8)
        if p.x < -1029.8: greda(m, (p.x, p.y, zt(p.x, p.y) + 0.07), (q.x, q.y, zt(q.x, q.y) + 0.07), 0.05, FUGA)
for i, z in enumerate((-238.6, -241.4, -244.2, -249.4, -252.2, -257.5, -262.8)):
    q = B((-1032.3, z))
    auto(m, q, math.radians(4 if i % 3 else -6), zt(q.x, q.y) + 0.08, rnd.choice((AUTA[1], AUTA[1], AUTA[5], AUTA[2], AUTA[4])))
# ukrasna željezna kapija južno od kuće
for z in (-231.4, -235.9):
    q = B((-1035.9, z)); m.kutija(q.x, q.y, zt(q.x, q.y), 0.3, 0.3, 2.2, 0.05, TAMNO)
for j in range(15):
    q = B((-1035.9, -231.7 - j * 0.28)); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z + 0.15, 0.06, 0.07, 1.6 + 0.35 * math.sin(math.pi * j / 14), 0.05, TAMNO)
for h in (0.35, 1.45):
    greda(m, (-1035.9, 231.6, zt(-1035.9, 231.6) + h), (-1035.9, 235.8, zt(-1035.9, 235.8) + h), 0.08, TAMNO)

m.objekat(col, kit.mat_atribut('Mala SEJA · boje', 0.8))
log('mala SEJA: blok s trgovinom, bijela kuća i parking')
