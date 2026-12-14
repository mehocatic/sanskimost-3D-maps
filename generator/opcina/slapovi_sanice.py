"""Detaljno ostrvo: slapovi Sanice kod Vrhpolja (oko 2 km nizvodno od Mostišća).

blender -b --python-exit-code 1 --python generator/opcina/slapovi_sanice.py
Raspored je iz satelitskog snimka (obale, vir uzvodno, kaskade sa zelenim sedrenim otocima, vir nizvodno, šljunčana
obala, betonska ploha na travnatoj istočnoj obali) i OpenStreetMap-a (dvije linije slapa, R-410a, makadam trasom
stare pruge, prilazni put). Fotografije sa zemlje za ovo mjesto nisu nađene: visine skokova i izgled sedre su
procjena prema slapovima kod Mostišća na istoj rijeci.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, OVDJE, citaj, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni
import pecina as pe
import sanica as sa

o = Ostrvo('slapovi-sanice', 12)
R = o.R; X, Z = o.X, o.Z


def px(a, b):
    """piksel satelitskog isječka (16.7318-16.7372 E, 44.6780-44.6816 N, 800 x 600) -> lokalne koordinate"""
    return 5122.0 + (a - 80) * 0.667, 9462.0 + b * 0.667


# obale od juga prema sjeveru
ZAPAD = [(5352, 9900)] + [px(*p) for p in (
    (415, 600), (398, 560), (394, 520), (378, 470), (374, 420), (376, 380), (378, 340), (385, 300), (382, 260), (372, 220),
    (367, 170), (345, 135), (315, 105), (300, 70), (285, 40), (255, 0))] + [(5222, 9430)]
ISTOK = [(5385, 9900)] + [px(*p) for p in (
    (455, 600), (448, 560), (445, 520), (445, 480), (433, 440), (428, 400), (434, 370), (432, 330), (425, 285), (410, 240),
    (406, 180), (386, 140), (356, 100), (332, 70), (302, 30), (292, 0))] + [(5246, 9430)]

# sedrene pregrade (po rastućem x): dvije linije slapa iz OSM-a i manji brzaci sa snimka
SLAP = [(5300, 9650), (5318, 9648), (5324, 9660), (5330, 9658), (5335, 9663), (5338, 9671), (5343, 9670), (5370, 9668)]
SLAP2 = [(5300, 9678), (5327, 9684), (5338, 9678), (5342, 9681), (5352, 9690), (5370, 9692)]
KASKADA = [(5300, 9712), (5326, 9702), (5340, 9710), (5370, 9704)]
BRZAK = [(5300, 9804), (5334, 9802), (5348, 9810), (5400, 9806)]
ZAPAD, ISTOK = sa.uskladi_obale(o, ZAPAD, ISTOK)             # rijeka na rubu ostrva nastavlja liniju i širinu rijeke oštrog sloja
r = sa.Rijeka(o, ZAPAD, ISTOK, 179.6, 0.0012, [(SLAP, 1.9), (SLAP2, 1.1), (KASKADA, 0.55), (BRZAK, 0.4)])

# --- putevi ---------------------------------------------------------------------------------------
PRUGA = [(5152, 9415), (5160, 9423), (5200, 9463), (5224, 9488), (5239, 9513), (5268, 9562), (5288, 9597), (5293, 9633), (5299, 9690), (5305, 9740), (5310, 9789), (5329, 9860), (5337, 9895)]
PRILAZ = [(5234, 9372), (5243, 9397), (5262, 9437), (5282, 9465), (5297, 9491), (5313, 9522), (5334, 9549), (5354, 9590), (5361, 9623), (5366, 9680), (5368, 9712), (5372, 9752)]
cesta = next(c for c in o.pod['ceste'] if c['v'] == 'secondary' and any(5380 < x < 5430 and 9600 < z < 9720 for x, z in c['t']))
R410 = [(x, z) for x, z in cesta['t'] if o.x0 - 30 < x < o.xs[-1] + 30 and o.z0 - 30 < z < o.zs[-1] + 30]

r.usijeci()
sa.zasijek(o, PRUGA, [float(r.nivo(5335, z)) + 3.0 for _, z in PRUGA], 2.4, 9.0)
sirovo = [float(o.H0[o.indeks(x, z)]) for x, z in R410]
visine = [max(float(np.mean(sirovo[max(0, n - 2):n + 3])), float(r.nivo(5335, R410[n][1])) + 6.0) for n in range(len(R410))]
visine = [min(v, float(r.nivo(5335, z)) + 14.0) for v, (_, z) in zip(visine, R410)]
sa.zasijek(o, R410, visine, 4.5, 10.0)
sa.zasijek(o, PRILAZ, [float(r.nivo(5345, z)) + 1.6 for _, z in PRILAZ], 1.8, 5.0)

# betonska ploha na travnatoj istočnoj obali i šljunak uz vir (sa snimka)
PLOHA = [(5302.3, 9500.4), (5312.7, 9493.3), (5327.3, 9514.6), (5316.3, 9521.0)]      # OSM 600520668 (na snimku ravna ploha, ne zgrada)
f = pe.meko(X, Z, PLOHA, 0.8)
h_plohe = float(r.nivo(*PLOHA[0])) + 1.0
d_p = udaljenost(X, Z, PLOHA + [PLOHA[0]])
o.H = o.H + (h_plohe - o.H) * np.where(sa.u_poligonu_mreza(X, Z, PLOHA), 1.0, glatko(1 - d_p / 6.0))
SLJUNAK = [px(*p) for p in ((388, 142), (404, 150), (420, 195), (430, 245), (424, 262), (410, 238), (407, 182))]

# --- boje tla ----------------------------------------------------------------------------------
LIVADE = [([px(*p) for p in ((545, 130), (625, 90), (730, 130), (730, 620), (590, 620), (560, 520), (552, 380), (548, 250))], (0.30, 0.45, 0.16)),
          ([px(*p) for p in ((515, -10), (600, -10), (572, 62), (535, 55))], (0.33, 0.52, 0.17)),
          ([px(*p) for p in ((645, 93), (668, 102), (645, 178), (622, 165))], (0.35, 0.54, 0.18)),
          ([px(*p) for p in ((70, 250), (150, 262), (232, 345), (280, 430), (290, 520), (240, 540), (175, 510), (70, 520))], (0.29, 0.44, 0.15)),
          ([px(*p) for p in ((70, 505), (235, 520), (320, 560), (330, 625), (70, 625))], (0.34, 0.52, 0.18)),
          ([px(*p) for p in ((290, -10), (345, -10), (375, 70), (400, 130), (432, 215), (438, 285), (428, 280), (412, 190), (390, 140), (340, 75), (305, 25))], (0.33, 0.50, 0.17))]
col = o.osnovne_boje()
n0 = o.sum_polje(np.ones(X.shape, bool), 0.04, 5.0)
col[..., :3] = np.array((0.15, 0.30, 0.09)) + n0[..., None] * np.array((0.05, 0.05, 0.02))
otvoreno = np.zeros(X.shape, bool)
for poli, boja in LIVADE:
    f = pe.meko(X, Z, poli, 2.5)
    pe.oboji(col, f, np.array(boja) + n0[..., None] * np.array((0.09, 0.06, 0.02)))
    otvoreno |= f > 0.4
NJIVICA = [px(*p) for p in ((82, 298), (106, 305), (108, 355), (82, 348))]
pe.oboji(col, pe.meko(X, Z, NJIVICA, 1.0), np.array((0.42, 0.40, 0.17)) * (1 - 0.1 * (1 + np.sin((X + Z * 0.4) * 2.2)))[..., None])
r.boje_obale(col)
pe.oboji(col, pe.meko(X, Z, SLJUNAK, 2.0), np.array((0.46, 0.40, 0.24)) + n0[..., None] * 0.1)
pe.oboji(col, pe.meko(X, Z, PLOHA, 0.6), (0.52, 0.50, 0.44))
o.teren(col)
r.voda()
for i, mlazova in ((0, 1.35), (1, 1.2), (2, 1.0), (3, 0.85)):
    r.slapovi(i, mlazova)

# zeleni sedreni otoci među kaskadama (na snimku gust splet zelenila usred toka)
OTOCI = [(5336, 9694, 3.6), (5327, 9712, 2.8), (5343, 9703, 2.6), (5332, 9674, 2.0), (5346, 9722, 2.2), (5322, 9692, 1.6)]
sedra = []
for cx, cz, rad in OTOCI:
    for _ in range(int(rad * 14)):
        x, z = cx + R.gauss(0, rad * 0.55), cz + R.gauss(0, rad * 0.75)
        sedra.append((x, z, float(r.nivo(x, z)) - 0.3))
    r.travke([(cx, cz, int(rad * 11))], rad * 0.6)
    for _ in range(int(rad)):
        x, z = cx + R.gauss(0, rad * 0.4), cz + R.gauss(0, rad * 0.4)
        o.sadi('listopadno', x, z, R.uniform(0.3, 0.55), float(r.nivo(x, z)) - 0.2)
pe.kamenje(o, sedra, 0.4, 1.2, boje=((0.10, 0.14, 0.04), (0.22, 0.18, 0.08), (0.07, 0.11, 0.03), (0.30, 0.26, 0.14)), uronjeno=0.05)
sljunak = []
for _ in range(220):
    a, b = R.randrange(len(SLJUNAK)), R.random()
    (ax, az), (bx, bz) = SLJUNAK[a], SLJUNAK[(a + 1) % len(SLJUNAK)]
    x, z = ax + (bx - ax) * b + R.gauss(0, 1.6), az + (bz - az) * b + R.gauss(0, 1.6)
    sljunak.append((x, z, o.h_at(x, z) + o.ZR))
pe.kamenje(o, sljunak, 0.15, 0.55, boje=((0.48, 0.43, 0.30), (0.36, 0.33, 0.24), (0.55, 0.50, 0.36), (0.24, 0.22, 0.15)))

m = kit.Mreza('Slapovi detalji')
# betonska ploha s niskim rubom
cx, cz = np.mean(PLOHA, axis=0)
for a, b in zip(PLOHA, PLOHA[1:] + PLOHA[:1]):
    m.poly([(cx, -cz, h_plohe - o.ZR + 0.16), (b[0], -b[1], h_plohe - o.ZR + 0.16), (a[0], -a[1], h_plohe - o.ZR + 0.16)], (0.55, 0.53, 0.47))
    m.poly([(a[0], -a[1], h_plohe - o.ZR - 0.4), (b[0], -b[1], h_plohe - o.ZR - 0.4), (b[0], -b[1], h_plohe - o.ZR + 0.16), (a[0], -a[1], h_plohe - o.ZR + 0.16)], (0.38, 0.36, 0.31))
o.zauzmi([(cx, cz)], 16.0)

# --- putevi: makadam bez linija, R-410a asfalt sa srednjom linijom i bankinama ---------------------
sa.put(o, m, PRUGA, 3.4, sa.MAKADAM)
sa.put(o, m, PRILAZ, 2.8, (0.46, 0.39, 0.26))
sa.put(o, m, R410, 8.4, (0.40, 0.36, 0.27), 0.16)                    # bankina
sa.put(o, m, R410, 6.4, kit.boja('asfalt'), 0.24, zauzmi=False)
kit.isprekidana(m, [(x, -z, o.h_at(x, z)) for x, z in zgusni(R410, 1.5)], 0.29)
o.putevi(preskoci=('secondary',))                    # ostali putevi kao u oštrom sloju; R410 je ručno ucrtan gore
for n, (z_, boja) in enumerate(((9560.0, (0.60, 0.04, 0.03)), (9780.0, (0.72, 0.72, 0.70)))):       # auta na cesti
    zz = zgusni(R410, 1.0)
    i = min(range(1, len(zz) - 1), key=lambda i: abs(zz[i][1] - z_))
    (ax, az), (bx, bz) = zz[i - 1], zz[i + 1]
    L = math.hypot(bx - ax, bz - az); s_ = 1 if n else -1
    o.auto(m, zz[i][0] - (bz - az) / L * 1.7 * s_, zz[i][1] + (bx - ax) / L * 1.7 * s_, math.atan2(-(bz - az), bx - ax), boja)

kuce = [b['points'] for b in citaj(os.path.join(OVDJE, '..', '..', 'data', 'opcina', 'ms-slapovi-sanice.json'))]
kuce += [p_ for p_ in o.pod['zgrade'] if o.u_okviru(*p_[0]) and math.hypot(p_[0][0] - cx, p_[0][1] - cz) > 25]
sa.kuce_iz_tlocrta(o, m, kuce)
for x, z, boja in ((5362.0, 9618.0, (0.03, 0.10, 0.35)), (5364.0, 9648.0, (0.60, 0.04, 0.03))):       # ribolovac i šetač
    o.covjek(m, x - 7.0, z, o.h_at(x - 7.0, z) + o.ZR + 0.1, boja)
m.objekat(o.kolekcija('Detalji'), kit.mat_atribut('Slapovi · detalji', 0.85))

# --- raslinje --------------------------------------------------------------------------------------
o.zauzeto |= (r.d > -2.0) | (pe.meko(X, Z, SLJUNAK, 2.0) > 0.1) | (pe.meko(X, Z, NJIVICA, 2.0) > 0.1)
METE = [(5326.0, 9650.0, float(r.nivo(5326, 9640))), (5340.0, 9668.0, float(r.nivo(5340, 9660))), (5335.0, 9684.0, float(r.nivo(5335, 9675))),
        (5333.0, 9706.0, float(r.nivo(5333, 9700))), (5341.0, 9625.0, float(r.nivo(5341, 9625))), (5340.0, 9806.0, float(r.nivo(5340, 9800)))]


def pokriva(x, z, vel):
    return pe.zaklanja(o, x, z, o.h_at(x, z) + o.ZR + 9.0 * vel, METE, (45, 135, 225, 315), el=36.0, pola=6.0)


def blizu(x, z):
    return math.hypot(x - 5335, z - 9690) < 170


def uslov(x, z, i, j):
    if otvoreno[i, j]:
        if R.random() < 0.05: o.sadi('listopadno', x, z, R.uniform(0.5, 0.95))
        elif R.random() < 0.08: o.sadi('grm', x, z, R.uniform(0.5, 1.0))
        return 0
    f = min(1.0, 0.62 + max(0.0, -r.d[i, j] - 3) / 40.0)
    if blizu(x, z) and pokriva(x, z, f * 1.1):
        for ff in (0.6, 0.4):
            if not pokriva(x, z, ff): return ff
        o.sadi('grm', x, z, R.uniform(0.5, 0.9))
        return 0
    return f


o.C = o.C.copy(); o.C[:] = 10
o.suma(4.4, uslov, cetinari=0.04)
sa.obalno_raslinje(o, r, 1.7, izuzmi=lambda x, z: blizu(x, z) and pokriva(x, z, 0.35))
for _ in range(2200):
    x, z = R.uniform(5270, 5400), R.uniform(9560, 9760)
    i, j = o.indeks(x, z)
    if o.zauzeto[i, j] or otvoreno[i, j] or pokriva(x, z, 0.22): continue
    o.sadi('grm', x, z, R.uniform(0.4, 0.9))
o.zavrsi()
