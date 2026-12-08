# Faza znamenitosti (generator): gradske džamije, svaka po svom izgledu (Google satelit i Street View):
# Zdena, Šehovci, džamija bosanskih muhadžira i Podbriježje. Hamza-begova je ručni model iz Centar.blend.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log
from dzamija_kit import Dzamija, STAKLO, BIJELO, SOKL, TAMNO, KAMEN, DRVO

col = kolekcija('Džamije')
m = kit.Mreza('Džamije')
rnd = random.Random(1447)

TRAVA = boja('#6f9a45'); PLOCE = boja('#b3aea3'); ASFALT = boja('#6c6e71')


def nova(x, z, kibla, ocisti=14.0):
    """džamija sa sredinom na lokalnoj tački karte (x, z); tlo je najniža tačka pod tijelom"""
    q = B((x, z))
    z0 = min(zt(q.x + dx, q.y + dy) for dx in (-6, 0, 6) for dy in (-6, 0, 6))
    ocisti_zelenilo(lambda t: (t - q).length < ocisti)
    return Dzamija(m, q.x, q.y, z0, kibla)


def noc(d, mu, mv, serefe, vrh_h, r):
    """kandilji na šerefama i pod vrhom munare, a u džamiji svijetle svi prozori"""
    q = d.p(mu, mv, 0)
    for h in serefe: oznaka(col, 'Kandilj', (q[0], q[1], d.z0 + h + 0.95), r=1.7)
    oznaka(col, 'Kandilj', (q[0], q[1], d.z0 + vrh_h + 0.1), r=1.05)
    oznaka(col, 'Džamija svjetlo', (d.x, d.y, d.z0), r=r)


def ograda_po_karti(d, tacke, vrsta, razmak=2.5, rupe=()):
    """ograda po lokalnim tačkama karte (x, z), po terenu"""
    P = [B(p) for p in tacke]
    d.ograda([(p.x, p.y, zt(p.x, p.y)) for p in P], vrsta, razmak, [(B(p).x, B(p).y, r) for p, r in rupe])


def tlo(pts, rgb, dz=0.07):
    podloga(m, pts, rgb, dz)


# =================================================== Zdena =========================================
# bijela džamija na dva nivoa: zeleni pilastri i šiljasta slijepa polja, lučni prozori gore, četvrtasti
# dolje, tamnozeleni četverovodni krov, zastakljen ulazni trijem sa svojim krovom, bijela munara s
# jednom šerefom na jugozapadnoj strani, gasulhana i ograda od betonskih stubova i žice.
ZELENA = boja('#3f9a5c'); KROV_Z = boja('#3d4d3c'); KREC = boja('#f1f0ea')
d = nova(-1557.5, 42.4, 137.6, 20.0)
a, b, H = 8.9, 6.15, 7.1
d.tijelo(a, b, -0.8, 0.45, SOKL)
d.tijelo(a, b, 0.45, H, KREC)
d.vijenac(a, b, H - 0.28, 0.28, ZELENA, 0.08)
d.tijelo(a + 0.05, b + 0.05, 0.45, 0.72, ZELENA)
for strana, polja in (('iza', 'PWP'), ('ulaz', 'PW.P'), ('lijevo', 'PWPWP'), ('desno', 'PWPWP')):
    f = d.lice(strana, a, b); n = len(polja); w = f.sirina / n
    for i in range(n + 1):
        s = -f.sirina / 2 + i * w
        f.ploha(max(-f.sirina / 2, s - 0.16), min(f.sirina / 2, s + 0.16), 0.45, H - 0.2, ZELENA, 0.05)
    for i, vrsta in enumerate(polja):
        s = -f.sirina / 2 + (i + 0.5) * w; sir = w - 0.62
        if vrsta == 'P':                                      # šiljasto slijepo polje sa zelenim rubom
            f.ploha(s - sir / 2, s + sir / 2, 0.9, 4.9, ZELENA, 0.04)
            f.luk(s, 4.9, sir, ZELENA, 0.04, 0.75)
            f.ploha(s - sir / 2 + 0.17, s + sir / 2 - 0.17, 1.07, 4.9, KREC, 0.07)
            f.luk(s, 4.9, sir - 0.34, KREC, 0.07, 0.75)
        elif vrsta == 'W':
            for ds in (-sir * 0.24, sir * 0.24):
                f.prozor(s + ds, 4.1, 0.78, 1.25, ZELENA, rub=0.09)
                f.prozor(s + ds, 1.4, 0.85, 1.35, ZELENA, luk=False, rub=0.09)
d.cetverovodni(a, b, H, 2.9, KROV_Z, 0.7, boja('#2f3b30'))
# ulazni trijem na sjeverozapadnom pročelju, zastakljen, s malim četverovodnim krovom i stepenicama
tu, tv = -a - 1.45, -1.1
d.tijelo(1.45, 2.7, 0.0, 0.45, SOKL, tu, tv, vrh=PLOCE)
d.tijelo(1.45, 2.7, 0.45, 3.0, KREC, tu, tv)
f = d.lice('ulaz', 1.45, 2.7, tu, tv)
f.ploha(-0.2, 2.5, 0.5, 2.85, boja('#2c3438'), 0.04)
for s in (0.5, 1.15, 1.8): f.ploha(s - 0.04, s + 0.04, 0.5, 2.85, DRVO, 0.07)
f.prozor(-1.45, 1.6, 1.6, 0.55, DRVO, rub=0.08)
for strana in ('lijevo', 'desno'):
    d.lice(strana, 1.45, 2.7, tu, tv).prozor(0.0, 1.3, 1.7, 1.0, DRVO, rub=0.08)
d.cetverovodni(1.45, 2.7, 3.0, 1.3, KROV_Z, 0.5, boja('#2f3b30'), tu, tv)
for k_ in range(3): d.kvadar(tu - 1.75 - k_ * 0.35, tv - 1.0, 0.0, 0.36, 3.2, 0.42 - k_ * 0.14, PLOCE)
# oglasna ploča i zastava uz ulaz
d.kvadar(-a - 0.12, 3.6, 1.1, 0.12, 1.7, 1.0, DRVO); d.kvadar(-a - 0.2, 3.6, 1.2, 0.06, 1.45, 0.8, boja('#cfe0d2'))
# munara
mu, mv = -2.9, -b - 1.75
d.munara(mu, mv, 23.0, 0.95, [18.6], 5.2, KREC, siljak=boja('#3b4046'), baza_h=7.2)
d.tijelo(1.5, 1.0, -0.8, 6.4, KREC, mu, -b - 0.9)
d.cetverovodni(1.5, 1.0, 6.4, 0.7, KROV_Z, 0.2, None, mu, -b - 0.9)
noc(d, mu, mv, [18.6], 23.0, 14.0)
# gasulhana: niska bijela zgrada s tamnozelenim krovom i smeđim vratima
G = tlocrt('w1082058068'); gz = min(zt(p.x, p.y) for p in G)
for i in range(len(G)):
    L, u_, n_, blok, ploha, tacka = lice(G, m, i, gz)
    ploha(0, L, -0.8, 3.0, KREC)
    if L > 8:
        for s in (L * 0.3, L * 0.62):
            ploha(s - 0.6, s + 0.6, 0.05, 2.3, DRVO, 0.05)
        ploha(L * 0.82 - 0.4, L * 0.82 + 0.4, 1.1, 2.2, STAKLO, 0.05)
mansarda(m, G, gz + 3.0, 1.5, 2.4, 0.45, KROV_Z)
tlo([(-1559.8, 30.6), (-1568.8, 38.8), (-1573.0, 33.5), (-1561.5, 19.5), (-1554.5, 22.5)], PLOCE)
ograda_po_karti(d, [(-1542.5, 56.5), (-1548.5, 41.0), (-1555.0, 25.0), (-1562.0, 12.5)], 'mreza', rupe=[((-1556.5, 21.5), 2.2)])
ograda_po_karti(d, [(-1542.5, 56.5), (-1569.0, 66.0), (-1571.0, 53.0), (-1585.0, 46.0), (-1587.0, 29.0), (-1562.0, 12.5)], 'mreza')
for p in ((-1548.0, 52.0), (-1553.0, 56.5), (-1560.0, 59.0), (-1565.5, 60.5), (-1550.0, 43.0), (-1566.5, 54.0)):
    drvo(col, p, 0.55, rnd)

# ================================================== Šehovci ========================================
# bijela džamija ravnog krova s velikom tamnosivom kupolom na osmougaonom tamburu, trijem s tri male
# kupole na sjeverozapadu, grupisani uski prozori, munara s dvije šerefe; sjeverno kuća džemata s
# tamnim crijepom i terasom, bijela ograda s lučnim letvicama, travnjak i parking.
OLOVO = boja('#555c66'); OLOVO_S = boja('#3e444c'); BIJ = boja('#f2f1ec'); RUB = boja('#4a4d52')
d = nova(759.9, -1260.8, 145.0, 17.0)
a, b, H = 6.0, 6.0, 8.0
d.tijelo(a, b, -0.8, 0.5, SOKL)
d.tijelo(a, b, 0.5, H, BIJ, vrh=boja('#8b9096'))
d.vijenac(a, b, H, 0.3, RUB, 0.18)
d.tijelo(a - 0.1, b - 0.1, H + 0.3, H + 0.62, BIJ)
for strana in ('iza', 'lijevo', 'desno'):
    f = d.lice(strana, a, b)
    for s in ((-3.5, 3.5) if strana == 'iza' else (-2.9, 2.9)):
        f.ploha(s - 1.5, s + 1.5, 3.9, 6.9, boja('#cfccc2'), 0.02)
        for ds in (-0.9, 0.0, 0.9): f.prozor(s + ds, 4.15, 0.52, 2.0, BIJ, luk=True, rub=0.08)
        for ds in (-0.65, 0.65): f.prozor(s + ds, 1.2, 0.8, 1.5, BIJ, luk=False, rub=0.1)
f = d.lice('iza', a, b)                                         # mihrab
f.blok(0.0, 0.5, 2.6, 0.7, 5.2, BIJ); f.blok(0.0, 5.7, 2.8, 0.8, 0.2, RUB); f.prozor(0.0, 3.6, 0.7, 1.2, RUB, van=0.7)
# tambur i kupole
d.valjak(0, 0, 4.7, 4.7, H + 0.3, H + 1.7, BIJ, 8, vrh=RUB)
d.valjak(0, 0, 4.85, 4.85, H + 1.55, H + 1.8, RUB, 8)
for i in range(8):
    an = i * math.tau / 8
    d.kvadar(math.cos(an) * 4.33, math.sin(an) * 4.33, H + 0.65, 0.22 if i % 2 == 0 else 0.7, 0.7 if i % 2 == 0 else 0.22, 0.75, STAKLO)
d.kupola(0, 0, 4.4, H + 1.75, OLOVO, 0.8, 24, OLOVO_S)
for cu, cv in ((4.7, -4.7), (4.7, 4.7)):
    d.valjak(cu, cv, 1.05, 1.05, H + 0.3, H + 0.95, BIJ, 8, vrh=RUB); d.kupola(cu, cv, 1.0, H + 0.95, OLOVO, 0.9, 12)
# trijem: stubovi, lukovi i tri male kupole
tu = -a - 1.5
d.tijelo(1.5, 5.6, 0.0, 0.4, SOKL, tu, 0.0, vrh=PLOCE)
for cv in (-5.4, -1.85, 1.85, 5.4): d.valjak(tu - 1.25, cv, 0.2, 0.2, 0.4, 3.4, BIJ, 8)
d.tijelo(1.5, 5.6, 3.4, 4.15, BIJ, tu, 0.0, vrh=boja('#8b9096'))
d.vijenac(1.5, 5.6, 4.15, 0.18, RUB, 0.12, tu, 0.0)
for cv in (-3.65, 0.0, 3.65):
    d.valjak(tu, cv, 1.3, 1.3, 4.3, 4.75, BIJ, 8, vrh=RUB); d.kupola(tu, cv, 1.22, 4.75, OLOVO, 0.85, 14)
f = d.lice('ulaz', a, b)
f.vrata(0.0, 1.7, 2.2, DRVO, RUB)
for s in (-3.6, 3.6): f.prozor(s, 1.3, 1.1, 1.6, RUB, rub=0.1)
for s in (-3.4, 0.0, 3.4): f.prozor(s, 5.0, 0.9, 1.4, BIJ, rub=0.1)
# munara
mu, mv = 3.0, -b - 1.35
d.munara(mu, mv, 25.5, 0.98, [16.8, 21.0], 5.6, BIJ, ograda=boja('#c6c8ca'), siljak=boja('#2f343b'), baza_h=9.0)
noc(d, mu, mv, [16.8, 21.0], 25.5, 12.0)

# kuća džemata sjeverno: prizemlje na visokom podrumu, tamni crijep, ulaz s nadstrešnicom i terasa
h_ = nova(755.6, -1281.0, 145.0, 8.0)
CRIJEP_T = boja('#3a3c42'); STREHA = boja('#42362c')
h_.tijelo(5.4, 5.8, -0.8, 1.7, boja('#bdb9ae'))
h_.tijelo(5.4, 5.8, 1.7, 4.8, BIJ)
h_.cetverovodni(5.4, 5.8, 4.8, 2.3, CRIJEP_T, 0.6, STREHA)
f = h_.lice('lijevo', 5.4, 5.8)                                   # pročelje prema ulici
f.prozor(-2.8, 2.5, 1.8, 1.3, boja('#d9d7d0'), luk=False)
f.ploha(0.9, 2.5, 1.75, 4.2, boja('#d5d3cc'), 0.04); f.ploha(1.2, 2.2, 1.75, 3.9, boja('#e8e6df'), 0.06)
f.blok(1.7, 4.3, 3.0, 1.4, 0.22, BIJ)
f.blok(-1.2, 1.5, 7.6, 1.8, 0.2, boja('#cfccc2')); f.blok(-1.2, 1.7, 7.6, 0.14, 1.0, BIJ, 1.66)
for s in (-4.2, -1.2, 1.8): f.blok(s, -0.5, 0.3, 0.3, 2.0, SOKL, 1.4)
for strana in ('iza', 'desno', 'ulaz'):
    f = h_.lice(strana, 5.4, 5.8)
    for s in (-3.0, 0.4, 3.2): f.prozor(s, 2.4, 1.2, 1.4, boja('#d9d7d0'), luk=False)

# travnjak sjeveroistočno, prilaz i parking jugoistočno
tlo([(763.5, -1280.5), (773.5, -1275.0), (770.0, -1266.0), (764.0, -1268.0)], TRAVA, 0.05)
tlo([(761.0, -1272.5), (769.0, -1267.0), (766.5, -1263.5), (760.0, -1268.5)], PLOCE, 0.1)
tlo([(765.0, -1259.5), (782.0, -1262.5), (785.0, -1253.5), (768.0, -1250.5)], ASFALT, 0.09)
for p, an in (((772.0, -1256.0), 1.75), ((777.5, -1257.0), 1.75)):
    q = B(p); auto(m, q, an, zt(q.x, q.y) + 0.1, rnd.choice(AUTA))
ograda_po_karti(d, [(751.0, -1288.5), (761.0, -1286.5), (768.0, -1282.0), (774.0, -1277.5), (780.0, -1272.0),
                    (785.0, -1264.5), (788.0, -1258.5)], 'bijela', 2.8, rupe=[((780.5, -1271.0), 2.4)])
drvo(col, (772.5, -1272.0), 0.7, rnd)
# mezarje zapadno od džamije (OSM w294800383, po satelitu gusto): redovi bijelih nišana
MEZARJE = smjer_ccw([B(p) for p in ((752.0, -1291.0), (741.0, -1285.0), (718.0, -1266.0), (727.0, -1240.0), (748.0, -1243.0),
                                    (751.5, -1250.0), (748.5, -1262.0), (749.0, -1274.0))])
ocisti_zelenilo(lambda t: unutra(MEZARJE, t))
for red in range(-12, 13):
    for k_ in range(-11, 12):
        q = B((736.0 + k_ * 2.2 + red * 0.55, -1264.0 + red * 2.4 - k_ * 0.25)) + Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.3, 0.3)))
        if not unutra(MEZARJE, q) or rnd.random() < 0.18: continue
        z_ = zt(q.x, q.y); v_ = rnd.uniform(0.7, 1.25); kam = BIJ if rnd.random() < 0.8 else boja('#bfc3bc')
        m.kutija(q.x, q.y, z_ - 0.1, 0.24, 0.3, v_, 0.82, kam)
        m.kutija(q.x, q.y, z_ + v_ - 0.1, 0.34, 0.38, 0.2, 0.82, kam)
        m.kutija(q.x - 1.0, q.y - 0.9, z_ - 0.1, 0.18, 0.24, v_ * 0.6, 0.82, kam)

# ======================================= džamija bosanskih muhadžira ===============================
# krem zgrada na tri reda lučnih prozora s rozim ugaonim pilastrima, polukružni mihrab s metalnom
# kapom na kiblenskoj strani, četverovodni krov sa širokom tamnom strehom, visoka kanelirana munara
# s dvije šerefe na zapadnom uglu; kameni potporni zid iza i niski zid sa željeznom ogradom uz cestu.
KREM = boja('#ecdfc8'); ROZA = boja('#d8aa86'); SMEDA = boja('#5a4436'); SREBRO = boja('#a9b0b6')
d = nova(1049.55, 810.55, 137.5, 13.0)
a, b, H = 7.3, 6.0, 10.2
d.tijelo(a, b, -1.5, 0.5, boja('#b79c84'))
d.tijelo(a, b, 0.5, H, KREM)
d.vijenac(a, b, 0.5, 0.35, ROZA, 0.08)
for su in (-1, 1):
    for sv in (-1, 1):
        d.kvadar(su * a, sv * b, 0.5, 0.55, 0.55, H - 0.5, ROZA)
for strana, stupci in (('iza', (-4.0, 4.0)), ('lijevo', (-4.6, -1.55, 1.55, 4.6)), ('desno', (-4.6, -1.55, 1.55, 4.6)), ('ulaz', (-3.7, 0.0, 3.7))):
    f = d.lice(strana, a, b)
    for s in stupci:
        for h in (1.6, 4.5, 7.5):
            if strana == 'ulaz' and s == 0.0 and h < 2: f.vrata(0.0, 1.7, 2.3, SMEDA, ROZA); continue
            f.prozor(s, h, 0.88, 1.15, SMEDA, rub=0.1)
f = d.lice('iza', a, b)                                         # mihrab: poluvaljak s metalnom kapom
d.valjak(a, 0.0, 1.6, 1.6, 3.8, 6.9, ROZA, 16, faza=0.0)
d.valjak(a, 0.0, 1.5, 1.5, 3.55, 3.8, ROZA, 16, vrh=ROZA, faza=0.0)
d.valjak(a, 0.0, 1.82, 1.82, 6.9, 7.05, SREBRO, 8, vrh=SREBRO)
d.valjak(a, 0.0, 1.78, 0.1, 7.05, 8.5, SREBRO, 8)
d.cetverovodni(a, b, H, 2.4, boja('#8a4b3a'), 0.9, boja('#4d4540'))
mu, mv = -a - 0.35, -b - 0.9
d.munara(mu, mv, 25.2, 1.05, [17.6, 21.4], 5.0, boja('#efe9dc'), ograda=boja('#ddd8cc'), siljak=SREBRO,
         baza=ROZA, baza_h=10.6, pruge=boja('#d7cfbd'))
noc(d, mu, mv, [17.6, 21.4], 25.2, 12.0)
for k_ in range(2): d.kvadar(-a - 0.5 - k_ * 0.4, 0.0, 0.0, 0.42, 3.0, 0.4 - k_ * 0.18, PLOCE)
tlo([(1038.0, 811.0), (1047.0, 802.0), (1051.0, 806.0), (1042.0, 815.0)], PLOCE)
tlo([(1052.0, 819.0), (1060.0, 812.0), (1062.5, 815.0), (1055.0, 822.0)], TRAVA, 0.05)
# potporni zid od lomljenog kamena na sjeveroistoku
for p0, p1 in (((1051.5, 796.5), (1058.0, 803.0)), ((1058.0, 803.0), (1065.5, 812.5))):
    q0, q1 = B(p0), B(p1); dd = q1 - q0; n_ = int(dd.length // 0.9) + 1
    for i in range(n_):
        c = q0 + dd * ((i + 0.5) / n_); z_ = zt(c.x, c.y)
        for red in range(5):
            m.kutija(c.x, c.y, z_ + red * 0.62 - 0.2, dd.length / n_ - 0.05, 0.75, 0.57, math.atan2(dd.y, dd.x),
                     rnd.choice((KAMEN, boja('#b4a896'), boja('#8f877a'))))
ograda_po_karti(d, [(1034.5, 812.0), (1041.0, 819.5), (1046.5, 825.0), (1055.0, 822.5), (1064.0, 818.0)], 'zid')
ograda_po_karti(d, [(1034.5, 812.0), (1031.0, 806.5), (1042.0, 797.0), (1051.5, 796.5)], 'mreza')

# ================================================ Podbriježje ======================================
# bijela trospratna džamija uz M15: lučni prozori u prizemlju i na vrhu, četvrtasti u sredini, zelena
# nadstrešnica nad prizemljem i zelena streha, crveni četverovodni krov, munara s jednom šerefom iza;
# uz cestu visok kameni zid sa željeznom ogradom.
ZEL = boja('#3c9155'); CRV = boja('#8d3b2e'); OKV = boja('#565a5e')
d = nova(-1986.7, -755.7, 141.0, 16.0)
a, b, H = 9.7, 6.7, 9.6
d.tijelo(a, b, -1.8, 0.4, SOKL)
d.tijelo(a, b, 0.4, H, BIJ)
for strana, stupci in (('lijevo', (-7.6, -5.6, -3.0, -1.0, 1.0, 4.4, 6.9)), ('desno', (-6.6, -2.2, 2.2, 6.6)),
                       ('iza', (-4.2, 4.2)), ('ulaz', (-4.0, 0.0, 4.0))):
    f = d.lice(strana, a, b)
    for s in stupci:
        f.prozor(s, 4.35, 0.95, 1.25, OKV, luk=False, rub=0.09)
        f.prozor(s, 6.95, 0.95, 1.1, OKV, rub=0.09)
        if strana == 'lijevo' and abs(s - 1.0) < 0.1: f.vrata(s, 1.3, 2.0, DRVO, OKV, False)
        else: f.prozor(s, 0.9, 1.15, 1.1, OKV, rub=0.09)
    f.blok(0.0, 3.15, f.sirina + 0.5, 0.75, 0.22, ZEL)                  # zelena nadstrešnica
    f.ploha(-f.sirina / 2, f.sirina / 2, 3.37, 3.6, ZEL, 0.04)
f = d.lice('iza', a, b); f.blok(0.0, 0.4, 2.4, 0.6, 3.6, BIJ)
d.vijenac(a, b, H - 0.3, 0.3, ZEL, 0.12)
d.cetverovodni(a, b, H, 2.9, CRV, 0.65, ZEL)
mu, mv = -1.0, -b - 1.5
d.munara(mu, mv, 22.6, 0.98, [18.4], 5.2, BIJ, ograda=boja('#d8d8d6'), siljak=boja('#33383f'), baza_h=10.0)
noc(d, mu, mv, [18.4], 22.6, 15.0)
tlo([(-1975.5, -752.0), (-1987.5, -767.5), (-1980.0, -772.0), (-1968.0, -756.0)], PLOCE)
# visoki potporni zid od kamena i željezna ograda na njemu, uz M15
zid_t = [B(p) for p in ((-1955.0, -742.0), (-1965.0, -753.0), (-1972.5, -764.0), (-1980.0, -777.0))]
for q0, q1 in zip(zid_t[:-1], zid_t[1:]):
    dd = q1 - q0; n_ = int(dd.length // 0.85) + 1
    for i in range(n_):
        c = q0 + dd * ((i + 0.5) / n_); z_ = zt(c.x, c.y)
        for red in range(3):
            m.kutija(c.x, c.y, z_ + red * 0.55 - 0.3, dd.length / n_ - 0.05, 0.55, 0.5, math.atan2(dd.y, dd.x),
                     rnd.choice((KAMEN, boja('#b4ab9c'), boja('#8d887d'))))
d.ograda([(p.x, p.y, zt(p.x, p.y) + 1.35) for p in zid_t], 'zid', 2.4, rupe=[(B((-1969.0, -759.0)).x, B((-1969.0, -759.0)).y, 2.0)])
for p in ((-1997.0, -742.0), (-2003.0, -751.0), (-2000.0, -765.0), (-1993.0, -773.0)): drvo(col, p, 0.9, rnd)

m.objekat(col, kit.mat_atribut('Džamije', 0.8))
log('džamije: Zdena, Šehovci, bosanskih muhadžira, Podbriježje')
