"""Detaljno ostrvo: Sportski centar Hrustovo (Google Maps "Hrustovo Sports Center", 44.67311, 16.71818), uz R410 južno od škole.

blender -b --python-exit-code 1 --python generator/opcina/hrustovo_sport.py
Izgrađen zajedničkim naporima mještana: ograđeni kompleks (mali teren s umjetnom travom, dio pod tamnim krovom, i betonski
teren za rukomet/košarku sa tamnim zidom), sa strane zgrada s dječijom igraonicom, parking uz asfaltnu traku, pješčani plato s
trima drvenim nadstrešnicama i klupom u žardinjeri; zapadno mezarje s bijelim nišanima.
Nema stadiona s tribinama: ovo je jedini sportski objekat u naselju (provjereno na satelitu cijelog Hrustova).
Izvor: Google satelit z20 (4 x 4 pločice, 0,1062 m po pikselu); mjere se čitaju u pikselima te slike, vidi `sp`.
TODO(verify): visine zgrade i krovova te raspored unutar ograde (Street View nije bio dostupan).
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

o = Ostrvo('hrustovo-sport', 73)
ZR = o.ZR
MPP = 0.10617                                              # m po pikselu satelitske slike (z20, širina 44,67 N)
X0, Z0 = 4047.826, 10427.250                               # lokalne koordinate središta slike 1280 x 1280


def sp(i, j):
    """piksel satelitske slike -> lokalno (x istok, z jug)"""
    return (X0 + (i - 640) * MPP, Z0 + (j - 640) * MPP)


AL = math.radians(25.5)                                    # osa ograđenog kompleksa (teren) naspram istoka
UU = (math.cos(AL), math.sin(AL)); VV = (-math.sin(AL), math.cos(AL))
OR = sp(495, 742)                                          # sjeverozapadni ugao travnatog terena


def kf(u, v):
    """okvir kompleksa: u uzduž terena, v prema jugozapadu (m) -> lokalno"""
    return (OR[0] + UU[0] * u + VV[0] * v, OR[1] + UU[1] * u + VV[1] * v)


CX, CZ = sp(640, 760)
TLO = selo.ravnaj(o, CX, CZ, 36, 66)
o.teren(o.osnovne_boje())
o.putevi(preskoci=('service',))                             # servisna cesta uz traku je ucrtana ručno (asfalt/beton niže)

m = kit.Mreza('Sportski centar Hrustovo')
BETON = (0.62, 0.57, 0.50); ASFALT = (0.58, 0.56, 0.52); PLATO = (0.56, 0.48, 0.35); PLOCE = (0.66, 0.62, 0.55)
TRAVA_V = (0.20, 0.38, 0.17); TAMNI = (0.09, 0.10, 0.12); SIVI = (0.40, 0.42, 0.45); BIJELO = (0.88, 0.88, 0.84)
MREZA = (0.30, 0.32, 0.32); ZID = (0.84, 0.82, 0.76); MAROON = (0.30, 0.11, 0.13); STUB = (0.36, 0.22, 0.12)


def g(x, z): return o.h_at(x, z)


def box(x, z, z0, sx, sz, h, ang, rgb):
    """kutija u lokalnim koordinatama; z0 relativno od tla, ang u lokalnim (x istok, z jug)"""
    m.kutija(x, -z, g(x, z) + z0, sx, sz, h, -ang, rgb)


def traka_l(a, b, sir, rgb, iznad=0.2):
    kit.traka(m, [(a[0], -a[1], g(*a)), (b[0], -b[1], g(*b))], sir, iznad, rgb, pratiteren=True)


def tlo(poli, rgb, iznad=0.12):
    pe.plato(o, m, poli, rgb, iznad, 14)


def prizma(poli, h, zid, krov, rise=1.3, k=0.55, strehe=0.5):
    """zgrada nepravilnog tlocrta (konveksnog): zidovi do h, pa niski četverovodni krov koji se sužava do k"""
    cx = sum(p[0] for p in poli) / len(poli); cz = sum(p[1] for p in poli) / len(poli)
    z0 = min(g(*p) for p in poli) - 0.3
    donji = [(p[0], -p[1], z0) for p in poli]; gornji = [(p[0], -p[1], z0 + h) for p in poli]
    if sum((b[0] - a[0]) * (b[1] + a[1]) for a, b in zip(gornji, gornji[1:] + gornji[:1])) > 0:    # redoslijed da se normale gledaju prema van
        donji, gornji, poli = donji[::-1], gornji[::-1], poli[::-1]
    for i in range(len(poli)):
        j = (i + 1) % len(poli)
        m.poly([donji[i], donji[j], gornji[j], gornji[i]], zid)
    iz = [(cx + (p[0] - cx) * (1 + strehe / max(1e-3, math.hypot(p[0] - cx, p[1] - cz))), -(cz + (p[1] - cz) * (1 + strehe / max(1e-3, math.hypot(p[0] - cx, p[1] - cz)))), z0 + h) for p in poli]
    un = [(cx + (p[0] - cx) * k, -(cz + (p[1] - cz) * k), z0 + h + rise) for p in poli]
    for i in range(len(poli)):
        j = (i + 1) % len(poli)
        m.poly([iz[i], iz[j], un[j], un[i]], krov)
    m.poly(un[::-1], krov)
    m.poly(iz, krov)
    return z0


def hip(x, z, z0, w, d, h, ang, rgb):
    """četverovodni krov (piramida) na tačci (x, z), tlocrt w x d, ugao ang lokalno; z0 apsolutna Blender visina"""
    ca, sa = math.cos(ang), math.sin(ang)

    def p(u, v, hh): return (x + u * ca - v * sa, -(z + u * sa + v * ca), z0 + hh)
    a = [p(-w / 2, -d / 2, 0), p(w / 2, -d / 2, 0), p(w / 2, d / 2, 0), p(-w / 2, d / 2, 0)]
    r0 = p(-max(0, w - d) / 2, 0, h); r1 = p(max(0, w - d) / 2, 0, h)
    m.poly([a[0], a[1], r1, r0], rgb); m.poly([a[2], a[3], r0, r1], rgb)
    m.poly([a[1], a[2], r1], rgb); m.poly([a[3], a[0], r0], rgb)
    m.poly(a[::-1], rgb)


def stub_svjetlo(x, z, visina=9.0):
    box(x, z, 0, 0.22, 0.22, visina, 0, (0.34, 0.34, 0.36))
    box(x, z, visina, 1.1, 0.45, 0.3, AL, (0.20, 0.20, 0.22))
    box(x, z, visina - 0.05, 0.9, 0.3, 0.06, AL, (0.95, 0.92, 0.70))


from ostrvo import zgusni as selo_zgusni
for c in o.pod['ceste']:                                    # istočni servisni putevi: makadam
    if c['v'] == 'service' and min(x for x, z in c['t']) > 4090:
        kit.traka(m, [(x, -z, g(x, z)) for x, z in selo_zgusni(c['t'], 2.5)][::-1], 3.0, 0.2, (0.56, 0.49, 0.38))
# ---- asfaltna traka (parking uz OSM cestu), pješčani plato, ploče ------------------------------------------------
asfalt = [sp(*p) for p in ((372, 0), (560, 0), (545, 170), (482, 300), (472, 346), (597, 410), (606, 470), (520, 562), (500, 690), (452, 733),
                           (420, 563), (370, 552), (370, 500), (322, 487), (325, 300), (345, 100))]
tlo(asfalt, ASFALT, 0.10)
plato = [sp(*p) for p in ((470, 330), (500, 245), (565, 205), (660, 215), (770, 255), (935, 375), (965, 470), (905, 560), (800, 600), (705, 560), (640, 470), (600, 420))]
tlo(plato, PLATO, 0.13)
plocnik = [sp(*p) for p in ((455, 705), (500, 610), (560, 575), (660, 560), (720, 610), (650, 700), (560, 748), (480, 740))]
tlo(plocnik, PLOCE, 0.16)
apron = [sp(*p) for p in ((210, 845), (418, 880), (430, 960), (188, 930))]
tlo(apron, (0.70, 0.66, 0.58), 0.12)
# makadamski put zapadno od mezarja (neasfaltiran, ~4,5 m)
put = [sp(*p) for p in ((100, 0), (135, 120), (185, 330), (180, 560), (150, 760), (150, 1000), (90, 1280))]
put = [(x, z) for (x0, z0), (x1, z1) in zip(put, put[1:]) for x, z in [(x0 + (x1 - x0) * t / 6, z0 + (z1 - z0) * t / 6) for t in range(6)]] + [put[-1]]
kit.traka(m, [(x, -z, g(x, z)) for x, z in put], 4.5, 0.10, (0.60, 0.52, 0.38))
# parking mjesta (oznake očitane sa z21 satelita): kosi red uz istočni rub trake, dva reda uz plato, i oznaka invalidskog mjesta
for i in range(14):
    a = sp(466 - 7.5 * i, 8 + 20 * i); traka_l(a, (a[0] + 35 * MPP, a[1] + 15 * MPP), 0.13, BIJELO, 0.13)
for i in range(7):
    a = sp(452 + 24.5 * i, 367 + 9.5 * i); traka_l(a, (a[0] - 4 * MPP, a[1] + 34 * MPP), 0.13, BIJELO, 0.13)
for i in range(5):
    a = sp(360 + 22.5 * i, 425 + 9.5 * i); traka_l(a, (a[0] - 3 * MPP, a[1] + 37 * MPP), 0.13, BIJELO, 0.13)
x, z = sp(474, 388); box(x, z, 0.16, 0.9, 0.9, 0.02, -0.3, (0.16, 0.30, 0.62))
# rubovi parking polja
traka_l(sp(452, 358), sp(578, 407), 0.10, BIJELO, 0.13)
traka_l(sp(330, 495), sp(463, 513), 0.10, BIJELO, 0.13)

# ---- ograđeni kompleks: teren s umjetnom travom ispod tamnog krova i betonski teren ---------------------------------
DUZ, SIR_T = 40.9, 20.8                                     # trava (m), do donjeg ruba krova
poli_o = [kf(-1.0, -24.2), kf(DUZ + 4.5, -24.2), kf(DUZ + 4.5, 25.3), kf(-1.0, 25.3)]
tlo(poli_o, BETON, 0.12)                                    # podloga ispod ograde
tlo([kf(0, 0), kf(DUZ, 0), kf(DUZ, SIR_T), kf(0, SIR_T)], TRAVA_V, 0.17)
tlo([kf(7.5, -23.6), kf(DUZ + 3.5, -23.6), kf(DUZ + 3.5, -0.4), kf(7.5, -0.4)], BETON, 0.16)         # betonski teren
tlo([kf(0, SIR_T), kf(DUZ, SIR_T), kf(DUZ, SIR_T + 3.5), kf(0, SIR_T + 3.5)], (0.66, 0.66, 0.64), 0.40)  # betonski hodnik uz krov
traka_l(kf(0.2, SIR_T + 3.5), kf(DUZ - 0.2, SIR_T + 3.5), 0.1, MREZA, 0.45)
# linije malog fudbala
for (a, b) in (((0, 0), (DUZ, 0)), ((DUZ, 0), (DUZ, SIR_T)), ((DUZ, SIR_T), (0, SIR_T)), ((0, SIR_T), (0, 0)), ((DUZ / 2, 0), (DUZ / 2, SIR_T)),
               ((0, 5.5), (4.5, 5.5)), ((4.5, 5.5), (4.5, 15.3)), ((4.5, 15.3), (0, 15.3)),
               ((DUZ, 5.5), (DUZ - 4.5, 5.5)), ((DUZ - 4.5, 5.5), (DUZ - 4.5, 15.3)), ((DUZ - 4.5, 15.3), (DUZ, 15.3))):
    traka_l(kf(*a), kf(*b), 0.10, BIJELO, 0.22)
# golovi (3 x 2 m, bijeli okvir s mrežom)
for u in (0.0, DUZ):
    for dv in (-1.5, 1.5):
        x, z = kf(u, SIR_T / 2 + dv); box(x, z, 0, 0.1, 0.1, 2.0, 0, BIJELO)
    a, b = kf(u, SIR_T / 2 - 1.5), kf(u, SIR_T / 2 + 1.5)
    pe.greda(m, (a[0], -a[1], g(*a) + 2.0), (b[0], -b[1], g(*b) + 2.0), 0.1, 0.1, BIJELO)
# betonski teren: crte, koševi
for (a, b) in (((8.0, -23.0), (DUZ + 3, -23.0)), ((DUZ + 3, -23.0), (DUZ + 3, -1.0)), ((DUZ + 3, -1.0), (8.0, -1.0)), ((8.0, -1.0), (8.0, -23.0)), ((26, -23), (26, -1))):
    traka_l(kf(*a), kf(*b), 0.08, (0.80, 0.80, 0.78), 0.20)
for u in (9.5, DUZ + 1.5):
    x, z = kf(u, -12.0); box(x, z, 0, 0.18, 0.18, 3.1, 0, (0.55, 0.15, 0.12)); box(x, z, 3.0, 0.5, 1.2, 0.08, AL, BIJELO)
# tamni zid (3 m) uz sjevernu stranu betonskog terena
n = int((DUZ + 3.5 - 14.0) / 1.7)
for i in range(n):
    x, z = kf(14.0 + 0.85 + i * 1.7, -24.0); box(x, z, 0, 1.75, 0.32, 3.0, AL, (0.14, 0.15, 0.17))
for i in range(n):
    x, z = kf(14.0 + 0.85 + i * 1.7, -23.4); box(x, z, 0, 1.75, 0.5, 0.9, AL, (0.58, 0.70, 0.64))
# tamni krov nad južnim dijelom terena (v 12,8 .. 20,8): oslonci i kosa ploča
VK0, VK1 = 12.8, SIR_T + 0.2
for u in np.linspace(0.8, DUZ - 0.8, 8):
    for v, hh in ((VK0, 5.9), (VK1, 4.8)):
        x, z = kf(u, v); box(x, z, 0, 0.24, 0.24, hh, 0, SIVI)
q = [kf(-0.3, VK0), kf(DUZ + 0.3, VK0), kf(DUZ + 0.3, VK1 + 0.3), kf(-0.3, VK1 + 0.3)]
hz = g(*kf(DUZ / 2, 16.0))
qq = [(x, -z, hz + (6.0 if i < 2 else 4.9)) for i, (x, z) in enumerate(q)]
m.poly(qq, TAMNI); m.poly(qq[::-1], TAMNI)
# mrežasta ograda 4 m oko cijelog kompleksa i unutarnja između terena
ob = [kf(-0.5, -24.2), kf(DUZ + 4.5, -24.2), kf(DUZ + 4.5, 25.3), kf(-0.5, 25.3)]


def ograda(a, b, hh=4.0, korak=2.8):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n_ = max(2, int(L / korak))
    for i in range(n_ + 1):
        x, z = a[0] + (b[0] - a[0]) * i / n_, a[1] + (b[1] - a[1]) * i / n_
        box(x, z, 0, 0.1, 0.1, hh, 0, MREZA)
    for h_ in (1.0, 2.0, 3.0, hh - 0.05):
        pe.greda(m, (a[0], -a[1], g(*a) + h_), (b[0], -b[1], g(*b) + h_), 0.04, 0.04, MREZA)


for p, q_ in zip(ob, ob[1:] + ob[:1]): ograda(p, q_)
ograda(kf(-0.5, -0.3), kf(DUZ + 4.5, -0.3), 3.0)
# stubovi s reflektorima na uglovima
for (u, v) in ((-0.8, -24.0), (DUZ + 4.3, -24.0), (DUZ + 4.3, 25.0), (-0.8, 25.0)):
    stub_svjetlo(*kf(u, v), 9.5)

# ---- zgrada s dječijom igraonicom (tamni krovovi) ---------------------------------------------------------------------
KR_T = (0.13, 0.15, 0.20); KR_S = (0.29, 0.31, 0.35)
B1 = [sp(*p) for p in ((330, 685), (452, 735), (400, 875), (285, 827))]
B2 = [sp(*p) for p in ((322, 487), (370, 500), (370, 552), (420, 563), (452, 732), (330, 688), (255, 692), (300, 557))]
B3 = [sp(*p) for p in ((255, 692), (330, 688), (285, 827), (262, 795))]
prizma(B2, 6.0, ZID, KR_T, 1.6, 0.55)
prizma(B1, 7.4, ZID, KR_S, 1.5, 0.45)
prizma(B3, 5.2, ZID, KR_T, 1.2, 0.5)
kx, kz = sp(335, 595)
box(kx, kz, 7.4 - 0.4 + 0.2, 6.6, 6.8, 2.2, math.radians(22), (0.46, 0.48, 0.52))             # nadogradnja na tamnom krovu
for P in (B1,):                                                                                  # prozori na istočnoj strani
    for t in (0.2, 0.45, 0.7):
        x = P[1][0] + (P[2][0] - P[1][0]) * t; z = P[1][1] + (P[2][1] - P[1][1]) * t
        box(x, z, 3.5, 0.2, 1.4, 1.3, AL + 0.35, (0.06, 0.10, 0.14))
stub_svjetlo(*sp(480, 562), 7.5)

# ---- tri drvene nadstrešnice sa stolovima (maroon krovovi) -----------------------------------------------------------
for (cp, w, d) in (((683, 497), 8.6, 8.6), ((667, 553), 8.0, 8.0), ((605, 672), 6.4, 6.4)):
    x, z = sp(*cp); gg = g(x, z); ang = math.radians(32)
    for sx_, sz_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        u_ = sx_ * (w / 2 - 0.25); v_ = sz_ * (d / 2 - 0.25)
        box(x + u_ * math.cos(ang) - v_ * math.sin(ang), z + u_ * math.sin(ang) + v_ * math.cos(ang), 0, 0.22, 0.22, 2.6, 0, STUB)
    hip(x, z, gg + 2.6, w + 0.9, d + 0.9, 1.7, ang, MAROON)
    box(x, z, 0.72, w - 2.2, 0.9, 0.09, ang, (0.46, 0.30, 0.16)); box(x, z, 0, w - 2.6, 0.14, 0.72, ang, (0.34, 0.22, 0.12))
# klupa u žardinjeri (duga bež staza ograđena živicom)
a, b = sp(612, 412), sp(582, 585)
for t in np.linspace(0, 1, 6):
    x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    box(x, z, 0, 3.4, 1.0, 0.45, math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2, (0.76, 0.70, 0.58))
ang_z = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
for s_ in (-1, 1):                                          # živica uz obje duže strane žardinjere
    box((a[0] + b[0]) / 2 + s_ * 1.1, (a[1] + b[1]) / 2, 0, 0.6, math.hypot(b[0] - a[0], b[1] - a[1]) + 0.6, 0.7, 0, (0.16, 0.30, 0.12))

# ---- mezarje zapadno od trake: bijele ploče (humke) i uzglavlja, položaji očitani sa satelita --------------------------------
GROBOVI = [(272, 20), (276, 62), (279, 104), (283, 147), (322, 198), (315, 223), (310, 240), (302, 259), (292, 300), (285, 350), (272, 403), (270, 448), (267, 505)]
for (gi, gj) in GROBOVI:
    x, z = sp(gi, gj)
    box(x, z, 0, 1.0, 2.0, 0.28, math.radians(8), (0.88, 0.88, 0.84))
    box(x, z - 1.05, 0, 0.55, 0.14, 0.95, math.radians(8), (0.92, 0.92, 0.88))
a, b = sp(352, 0), sp(330, 470)
box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0, 0.35, math.hypot(b[0] - a[0], b[1] - a[1]), 0.7, math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2, (0.55, 0.52, 0.48))

m.objekat(o.kolekcija('Sport'), kit.mat_atribut('Hrustovo sport · boje', 0.85))

# ---- okolne kuće: istočna iz tlocrta, jugoistočna iz satelita ------------------------------------------------------------
mk = kit.Mreza('Hrustovo sport · kuće')
x, z = sp(1165, 1015)
o.kuca(mk, x, z, 11.4, 9.2, -math.radians(22), visina=3.4, zid=(0.84, 0.82, 0.76), krov=(0.50, 0.44, 0.40), sljeme=2.4)
mk.objekat(o.kolekcija('Kuće'), kit.mat_atribut('Hrustovo sport · kuće', 0.85))
o.zauzmi([sp(i, j) for i in range(250, 1000, 28) for j in range(0, 1150, 28)
          if (250 <= i <= 940 and 480 <= j <= 1140) or (370 <= i <= 960 and 200 <= j <= 600) or (330 <= i <= 560 and 0 <= j <= 480)], 4.0)
o.zauzmi([sp(i, j) for i in range(1085, 1250, 25) for j in range(890, 1090, 25)], 5.0)
selo.kuce(o)
# raslinje samo gdje ga satelit pokazuje (maska krošnji, alat hrustovo_krosnje.py), ne po ESA WorldCover i ne nasumično
kr = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'opcina', 'hrustovo-sport-krosnje.npz'))
KM = kr['m']; Xc, Zc, MM = float(kr['Xc']), float(kr['Zc']), float(kr['M'])
for poli in selo.tlocrti(o):                                # pojas oko kuća (sjene zgrada nisu krošnje)
    xs = [p_[0] for p_ in poli]; zs = [p_[1] for p_ in poli]
    o.zauzmi([(x, z) for x in np.arange(min(xs) - 2, max(xs) + 2.1, 1.5) for z in np.arange(min(zs) - 2, max(zs) + 2.1, 1.5)], 3.0)
D_ = KM.copy()                                              # proširenje maske za 2 piksela (bez scipy)
for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1), (1, -1), (-1, 1)):
    D_ |= np.roll(np.roll(KM, dx_, 1), dz_, 0)
KM = D_
for i_ in range(o.ny):
    for j_ in range(o.nx):
        pi_ = int(round(640 + (o.xs[j_] - Xc) / MM)); pj_ = int(round(640 + (o.zs[i_] - Zc) / MM))
        if not (0 <= pi_ < KM.shape[1] and 0 <= pj_ < KM.shape[0]) or not KM[pj_, pi_]: o.zauzeto[i_, j_] = True
selo.zelenilo(o, [[sp(250, 0), sp(380, 0), sp(380, 480), sp(250, 480)]], vocnjaci=0)
o.zavrsi()
