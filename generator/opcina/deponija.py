"""Detaljno ostrvo: deponija (na Google Mapama "Mülldeponie") u šumi iznad sela, sa makadamom, livadama i kućama sela istočno.

blender -b --python-exit-code 1 --python generator/opcina/deponija.py
Oznaka na Google Mapama: oko 44.7506994, 16.649511 (pretraga "vrše"). Obrisi, putevi, livade i kuće precrtani su s Appleovog satelitskog
snimka (maps.apple.com, center 44.750776, 16.650168, span 0.005745 x 0.015639; 0,7609 m po tački ekrana, snimak 1624 x 959).
Georeferenciranje provjereno na OSM-u: ceste i tlocrti kuća pokazuju na iste prelaze i raskrsnice (OSM ceste i kuće su na ovom snimku
pomaknute 10-30 m, zato se ne crtaju, nego su precrtani sa satelita).
PROCJENA: visine hrpa, boje otpada, krovovi i veličine kuća. Nema ograde ni kapije na satelitu (vidi TODO(verify) u izvještaju).
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, udaljenost, zgusni, u_poligonu
from zajedno import u_lokalno
import pecina as pe

o = Ostrvo('deponija', 53)
R = o.R; X, Z = o.X, o.Z
CX, CZ = u_lokalno(o.k, 44.750776, 16.650168)       # sredina Appleovog snimka
MPP = 0.7609                                        # metara po tački snimka (1235,6 m / 1624 tačke)
PX0, PY0 = 812, 517                                 # sredina snimka u tačkama (snimak je 1624 x 959, od y = 75 je karta)


def A(a, b):
    return CX + (a - PX0) * MPP, CZ + (b - PY0) * MPP


def T(*p):
    return [A(a, b) for a, b in p]


def ugao(dx, dz):
    return math.atan2(-dz, dx)


def mekano(poli, rub):
    return pe.meko(X, Z, poli, rub)


def zagladi(a, r):
    """pomična sredina (kvadratno okno poluprečnika r ćelija) po obje ose"""
    for ax in (0, 1):
        p = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), axis=ax)
        a = (np.take(p, np.arange(2 * r + 1, p.shape[ax]), axis=ax) - np.take(p, np.arange(0, p.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


# --- obrisi (tačke Appleova snimka) ---------------------------------------------------------------------------
DEP_I = T((780, 520), (800, 505), (830, 495), (880, 488), (905, 490), (930, 505), (955, 520), (962, 545), (962, 575), (950, 600), (930, 620),
          (905, 632), (880, 636), (850, 628), (820, 620), (790, 624))                     # istočni, goli dio (svijetla zemlja i otpad)
DEP_Z = T((545, 630), (550, 615), (575, 595), (600, 580), (640, 572), (665, 566), (700, 548), (740, 530), (780, 520), (790, 624), (760, 632),
          (720, 640), (690, 650), (670, 665), (650, 690), (625, 700), (600, 690), (580, 675), (560, 650))  # zapadni, zarasli dio (smeđe šiblje)
SMECE = T((900, 540), (940, 536), (960, 548), (960, 575), (945, 600), (925, 614), (900, 602), (893, 565))     # sivo kamenje i građevinski otpad
SMECE_JZ = T((600, 685), (625, 678), (650, 682), (652, 698), (625, 702), (605, 697))                          # svijetli šut na jugozapadnom vrhu
TAMNO = [T((905, 545), (922, 540), (930, 556), (912, 562)), T((938, 552), (952, 552), (950, 566), (936, 565)),
         T((772, 556), (786, 556), (788, 572), (774, 572))]                                                    # tamne mrlje (gorjeli ili vlažni otpad)
LIVADE = [  # (obris, boja, jačina)
    (T((850, 300), (900, 268), (960, 235), (1020, 225), (1060, 262), (1050, 312), (990, 346), (920, 346), (872, 336)), (0.52, 0.54, 0.26), 0.9),   # sjeverna livada
    (T((922, 298), (975, 285), (1010, 300), (1000, 340), (945, 342)), (0.36, 0.60, 0.16), 0.9),                                                    # svježe zelena
    (T((1255, 822), (1292, 810), (1330, 848), (1345, 898), (1310, 915), (1270, 900), (1250, 870)), (0.55, 0.48, 0.32), 0.9),                       # suha paša
    (T((1420, 882), (1450, 870), (1490, 886), (1495, 920), (1452, 926), (1420, 910)), (0.40, 0.58, 0.20), 0.9),                                  # zelena livada
    (T((1440, 456), (1480, 446), (1502, 482), (1470, 502), (1440, 492)), (0.62, 0.52, 0.36), 0.85),                                               # ogoljela krčevina
    (T((392, 492), (430, 480), (446, 540), (420, 572), (395, 546)), (0.52, 0.52, 0.30), 0.8),                                                     # livada zapadno
    (T((262, 772), (300, 760), (322, 812), (292, 842), (264, 816)), (0.52, 0.50, 0.30), 0.8),                                                     # livada jugozapadno
    (T((1380, 486), (1420, 480), (1426, 540), (1386, 548), (1374, 520)), (0.62, 0.54, 0.38), 0.9),                                                # utaban plato kod raskrsnice
]

# --- putevi ---------------------------------------------------------------------------------------------------
GLAVNI = T((150, 915), (215, 905), (260, 912), (310, 905), (350, 880), (400, 825), (450, 785), (500, 735), (522, 695), (530, 655), (540, 628), (560, 602),
           (600, 580), (640, 572), (662, 568), (680, 556), (700, 541), (725, 527), (745, 518), (780, 516), (830, 497), (880, 488), (940, 479), (1000, 466),
           (1060, 455), (1140, 463), (1200, 463), (1260, 469), (1300, 490), (1340, 515), (1380, 541), (1405, 553), (1455, 560))
JUZNI = T((1385, 548), (1360, 556), (1345, 576), (1335, 602), (1322, 642), (1305, 690), (1280, 730), (1250, 775), (1235, 820), (1240, 850), (1250, 880), (1255, 920), (1258, 959))
SELO = T((1290, 118), (1320, 150), (1355, 200), (1385, 260), (1405, 320), (1418, 380), (1421, 430), (1425, 470), (1440, 505), (1452, 530), (1462, 558),
         (1472, 590), (1480, 620), (1478, 645), (1485, 690), (1500, 715), (1512, 745), (1522, 775), (1535, 800), (1548, 830), (1560, 860), (1575, 890), (1590, 925), (1605, 955))
STAZE = [T((662, 568), (676, 584), (690, 604), (706, 622)),                         # trag kroz zarasli dio, od raskrsnice
         T((706, 622), (732, 598), (766, 580), (800, 572))]                          # slabo vidljiv trag prema istočnom dijelu
PUTEVI = [(GLAVNI, 4.2, (0.66, 0.58, 0.44)), (JUZNI, 3.2, (0.60, 0.53, 0.40)), (SELO, 4.4, (0.55, 0.52, 0.46))]
ULAZ = T((776, 518), (782, 540), (788, 566), (800, 590))                             # ulaz s makadama u deponiju (trag kamiona)

# --- teren: zaravnjena podloga deponije, humke otpada ------------------------------------------------------------
fi = mekano(DEP_I, 7.0); fz = mekano(DEP_Z, 7.0); fd = np.maximum(fi, fz)
Hg = zagladi(o.H, 14)
o.H = o.H * (1 - 0.7 * fd) + Hg * 0.7 * fd
hum = o.sum_polje(fi > 0.02, 0.045, 3.0)
o.H += fi * (1.1 + 1.6 * hum)
sm = mekano(SMECE, 5.0)
o.H += sm * 0.9

# --- boje tla ------------------------------------------------------------------------------------------------
col = o.osnovne_boje()
n1 = o.sum_polje(fd > 0.02, 0.09, 1.0); n2 = o.sum_polje(fd > 0.02, 0.35, 7.0)
zemlja_i = np.array((0.72, 0.62, 0.47)) + n1[..., None] * np.array((0.10, 0.09, 0.07)) + n2[..., None] * np.array((0.05, 0.05, 0.04))
zarasli = np.array((0.33, 0.28, 0.17)) + n1[..., None] * np.array((0.08, 0.10, 0.04)) + np.clip(n2, 0, None)[..., None] * np.array((-0.05, 0.10, -0.04))
pe.oboji(col, fz, zarasli)
pe.oboji(col, fi, zemlja_i)
for poli, b, k_ in LIVADE:
    nn = o.sum_polje(mekano(poli, 6.0) > 0.02, 0.07, 9.0)
    pe.oboji(col, mekano(poli, 6.0) * k_, np.array(b) + nn[..., None] * 0.05)
pe.oboji(col, mekano(SMECE, 4.0) * 0.85, (0.62, 0.60, 0.56))
pe.oboji(col, mekano(SMECE_JZ, 3.0) * 0.9, (0.72, 0.70, 0.66))
for p in TAMNO: pe.oboji(col, mekano(p, 2.0) * 0.8, (0.22, 0.19, 0.15))
for put, sir, boja in PUTEVI:
    pe.oboji(col, glatko((sir * 0.75 - udaljenost(X, Z, put)) / 2.0), boja)
for put in STAZE + [ULAZ]:
    pe.oboji(col, glatko((1.9 - udaljenost(X, Z, put)) / 1.5) * 0.8, (0.62, 0.54, 0.40))
o.teren(col)

# --- putevi kao trake ----------------------------------------------------------------------------------------
m = kit.Mreza('Putevi deponije')
for put, sir, boja in PUTEVI:
    g = zgusni(put, 3.0); o.zauzmi(g, sir * 0.5 + 1.0)
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in g], sir, 0.18, boja, pratiteren=True)
for put in STAZE + [ULAZ]:
    g = zgusni(put, 2.5); o.zauzmi(g, 2.0)
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in g], 2.2, 0.16, (0.60, 0.52, 0.38), pratiteren=True)
m.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Deponija · put', 0.95))

# --- otpad: hrpe, šut, zapreka ---------------------------------------------------------------------------------
boje = {'sivo': (0.52, 0.50, 0.47), 'zemlja': (0.58, 0.47, 0.34), 'tamno': (0.17, 0.15, 0.13), 'smeđe': (0.34, 0.24, 0.16),
        'bijelo': (0.78, 0.77, 0.74), 'plavo': (0.20, 0.33, 0.58), 'zeleno': (0.24, 0.42, 0.20), 'crveno': (0.55, 0.16, 0.10), 'šut': (0.70, 0.67, 0.62)}
mats = {k_: kit.mat_boja('Deponija · ' + k_, c, 0.95, 0, 0) for k_, c in boje.items()}


def hrpa(poli, n, rmin, rmax, vrste, razmak=0.0, kol='Otpad'):
    xs, zs = zip(*poli); k_ = 0; pok = 0
    while k_ < n and pok < n * 60:
        pok += 1
        x, z = R.uniform(min(xs), max(xs)), R.uniform(min(zs), max(zs))
        if not u_poligonu(x, z, poli): continue
        r = R.uniform(rmin, rmax) if R.random() < 0.9 else R.uniform(rmax, rmax * 1.8)
        o.grudva((x, -z, o.h_at(x, z) + r * 0.2), r, mats[R.choice(vrste)], 0.55, 0.45, kol=kol); k_ += 1


hrpa(DEP_I, 70, 0.6, 2.0, ['sivo', 'zemlja', 'zemlja', 'smeđe', 'šut'])
hrpa(SMECE, 120, 0.4, 1.4, ['sivo', 'sivo', 'šut', 'bijelo', 'tamno', 'smeđe', 'plavo', 'crveno'])
hrpa(SMECE_JZ, 20, 0.4, 1.2, ['šut', 'bijelo', 'sivo'])
hrpa(DEP_Z, 45, 0.5, 1.6, ['smeđe', 'zemlja', 'zeleno', 'tamno'])
for p in TAMNO:
    hrpa(p, 12, 0.5, 1.4, ['tamno', 'smeđe', 'tamno', 'crveno'])
# veće hrpe zemlje i odbačenog materijala (procjena)
for a, b, r in ((838, 540, 5.0), (868, 600, 4.2), (930, 585, 6.0), (815, 585, 3.6), (905, 520, 4.5)):
    x, z = A(a, b); o.grudva((x, -z, o.h_at(x, z) + r * 0.25), r, mats['zemlja'], 0.45, 0.35, kol='Otpad', podjela=2)

# zapreka na ulazu: tri tamna predmeta u nizu uz trag kamiona (TODO(verify): betonski blokovi ili kontejneri?)
mz = kit.Mreza('Zapreka')
for a, b in ((782, 524), (785, 545), (789, 566)):
    x, z = A(a, b)
    mz.kutija(x, -z, o.h_at(x, z) - 0.3, 2.4, 5.0, 1.7, ugao(6.0, 22.0) + 3.14159, (0.20, 0.19, 0.17))
mz.objekat(o.kolekcija('Zapreka'), kit.mat_atribut('Deponija · zapreka', 0.9))

# --- selo istočno: kuće i pomoćni objekti ------------------------------------------------------------------------
KUCE = [  # (tačka snimka, dužina, širina, krov, zid)
    ((1503, 480), 9.0, 6.0, (0.55, 0.16, 0.10), (0.78, 0.74, 0.64)), ((1470, 525), 11.0, 8.0, (0.30, 0.30, 0.32), (0.74, 0.70, 0.62)),
    ((1470, 547), 9.0, 7.0, (0.55, 0.20, 0.12), (0.80, 0.74, 0.62)), ((1486, 598), 9.0, 6.5, (0.58, 0.18, 0.10), (0.78, 0.72, 0.60)),
    ((1514, 614), 9.0, 7.0, (0.34, 0.40, 0.48), (0.76, 0.72, 0.64)), ((1502, 690), 9.0, 7.0, (0.55, 0.18, 0.10), (0.78, 0.74, 0.64)),
    ((1524, 728), 9.0, 7.0, (0.56, 0.20, 0.12), (0.80, 0.76, 0.66)), ((1541, 772), 10.0, 8.0, (0.50, 0.22, 0.14), (0.76, 0.72, 0.62)),
    ((1550, 822), 12.0, 8.0, (0.46, 0.26, 0.16), (0.78, 0.72, 0.60)), ((1563, 853), 9.0, 7.0, (0.56, 0.17, 0.10), (0.80, 0.76, 0.66)),
    ((1580, 882), 9.0, 7.0, (0.56, 0.18, 0.10), (0.78, 0.74, 0.62)), ((1595, 907), 10.0, 8.0, (0.46, 0.27, 0.17), (0.76, 0.72, 0.62)),
    ((1498, 884), 8.0, 6.0, (0.42, 0.40, 0.38), (0.74, 0.70, 0.62)), ((1598, 938), 9.0, 7.0, (0.56, 0.18, 0.10), (0.78, 0.74, 0.64)),
]
mk = kit.Mreza('Kuće sela')
smjer = ugao(0.3, 1.0)
for (a, b), sx, sy, krov, zid in KUCE:
    x, z = A(a, b)
    if not o.u_okviru(x, z, 3.0): continue
    o.kuca(mk, x, z, sx, sy, smjer + R.uniform(-0.15, 0.15), visina=3.6, zid=zid, krov=krov, sljeme=2.0)
    o.zauzmi([(x, z)], 9.0)
for a, b in ((1488, 880), (1514, 626), (1535, 757), (1565, 835), (1590, 868), (1475, 560)):    # šupe i pomoćni objekti
    x, z = A(a, b)
    if o.u_okviru(x, z, 3.0):
        mk.kutija(x, -z, o.h_at(x, z) - 0.3, 4.0, 3.0, 2.2, smjer, (0.52, 0.42, 0.30)); o.zauzmi([(x, z)], 4.0)
mk.objekat(o.kolekcija('Selo'), kit.mat_atribut('Deponija · selo', 0.9))

# --- šuma -----------------------------------------------------------------------------------------------------
for poli in [DEP_I, DEP_Z] + [l[0] for l in LIVADE]:
    ms = mekano(poli, 1.0) > 0.35
    o.zauzeto |= ms
o.zauzeto |= fi > 0.2
o.zauzeto |= fz > 0.3
SADNJA_ZARASLI = fz > 0.3
for i, j in zip(*np.nonzero(SADNJA_ZARASLI & ~(fi > 0.2))):     # šiblje i podmladak na zapadnom, zaraslom dijelu
    if R.random() < 0.05:
        o.sadi('grm', float(X[i, j]) + R.uniform(-1.5, 1.5), float(Z[i, j]) + R.uniform(-1.5, 1.5), R.uniform(0.35, 0.8))
sela = np.zeros(X.shape, bool)
for (a, b), *_ in KUCE:
    x, z = A(a, b); sela |= np.hypot(X - x, Z - z) < 14
o.suma(4.6, lambda x, z, i, j: 0.0 if sela[i, j] else 1.0, cetinari=0.15)
o.zavrsi()
