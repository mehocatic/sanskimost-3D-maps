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
