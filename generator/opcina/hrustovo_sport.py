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
from ostrvo import zgusni as zgusni_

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
BETON = (0.62, 0.57, 0.50); ASFALT = (0.30, 0.29, 0.27); PLATO = (0.56, 0.48, 0.35); PLOCE = (0.66, 0.62, 0.55)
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


def prizma(poli, h, zid, krov, rise=1.3, k=0.55, strehe=0.5, z_off=0.0):
    """zgrada nepravilnog tlocrta (konveksnog): zidovi do h, pa niski četverovodni krov koji se sužava do k"""
    cx = sum(p[0] for p in poli) / len(poli); cz = sum(p[1] for p in poli) / len(poli)
    z0 = min(g(*p) for p in poli) - 0.3 + z_off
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
    """stub sa nosačem; visoki (>10 m) ima tri bloka svjetiljki, niski jednu"""
    box(x, z, 0, 0.3 if visina > 10 else 0.22, 0.3 if visina > 10 else 0.22, visina, 0, (0.62, 0.60, 0.56) if visina > 10 else (0.34, 0.34, 0.36))
    if visina > 10:
        box(x, z, visina - 0.2, 4.4, 0.18, 0.18, AL, (0.55, 0.55, 0.57))
        for d_ in (-1.8, 0, 1.8):
            xx, zz = x + d_ * math.cos(AL), z + d_ * math.sin(AL)
            box(xx, zz, visina, 1.2, 0.35, 0.9, AL, (0.22, 0.22, 0.24)); box(xx, zz, visina + 0.1, 1.05, 0.05, 0.7, AL, (1.0, 0.97, 0.82))
    else:
        box(x, z, visina, 1.1, 0.45, 0.3, AL, (0.20, 0.20, 0.22)); box(x, z, visina - 0.05, 0.9, 0.3, 0.06, AL, (0.95, 0.92, 0.70))


# ---- asfaltna traka (parking uz OSM cestu), pješčani plato, ploče ------------------------------------------------
# Prilazna traka i proširenje parkinga dijele rub. Svaki dio može se popločati od težišta do ruba.
asfalt = (((372, -12), (560, -12), (545, 170), (482, 300), (472, 346), (324, 346), (325, 300), (345, 100)),
          ((324, 346), (472, 346), (597, 410), (606, 470), (520, 562), (500, 690), (452, 733),
           (420, 563), (370, 552), (370, 500), (322, 487)))
for dio in asfalt:
    tlo([sp(*p) for p in dio], ASFALT, 0.10)
plato = [sp(*p) for p in ((470, 330), (500, 245), (565, 205), (660, 215), (770, 255), (935, 375), (965, 470), (905, 560), (800, 600), (705, 560), (640, 470), (600, 420))]
tlo(plato, PLATO, 0.13)
plocnik = [sp(*p) for p in ((455, 705), (500, 610), (560, 575), (660, 560), (720, 610), (650, 700), (560, 748), (480, 740))]
tlo(plocnik, PLOCE, 0.16)
apron = [sp(*p) for p in ((210, 845), (418, 880), (430, 960), (188, 930))]
tlo(apron, (0.70, 0.66, 0.58), 0.12)
# asfaltni prilaz od R410 do trake (OSM servisna cesta: (4048, 10337) .. (4030, 10377)); satelitski snimak počinje tek južnije, pa je ranije
# traka završavala usred livade. Ista boja i širina kao ostale asfaltne ceste, jedan komad s kolovozom R410
veza = [(4046.0, 10332.0), (4048.0, 10337.0), (4044.0, 10346.0), (4040.0, 10355.0), (4037.0, 10361.0)]
kit.traka(m, [(x, -z, g(x, z)) for x, z in zgusni_(veza, 2.0)], 5.4, 0.25, kit.boja('asfalt'), pratiteren=True)
o.zauzmi(zgusni_(veza, 2.0), 3.0)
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

# ---- ograđeni kompleks: teren s umjetnom travom + tribina pored njega, betonski teren sa stepenastom tribinom ----------
# (po fotografijama: dron, noćni snimak, tribina od tirkiznih sjedišta, klupe za rezerve, LED ekran i reflektori na stubovima)
DUZ, SIR_T = 40.9, 20.8                                     # cijeli sklop (m) do ruba tribine
PIT = 15.0                                                  # igralište: trava v 0..15; od 15 do 20,8 tribina; do 24,3 hodnik iza nje
TURF = (0.14, 0.33, 0.14); TIRK = (0.16, 0.56, 0.56); TIRK2 = (0.86, 0.90, 0.88)
UC = 12.0                                                   # zapadni rub betonskog terena (zapadnije je ploča s dječijim igralištem, van ograde)
poli_o = [kf(-1.0, 0.0), kf(UC - 0.5, 0.0), kf(UC - 0.5, -24.2), kf(DUZ + 4.5, -24.2), kf(DUZ + 4.5, 25.3), kf(-1.0, 25.3)]
tlo(poli_o, BETON, 0.12)                                    # podloga ispod ograde
tlo([kf(0, 0), kf(DUZ, 0), kf(DUZ, PIT), kf(0, PIT)], TURF, 0.17)
tlo([kf(UC, -23.6), kf(DUZ + 3.5, -23.6), kf(DUZ + 3.5, -0.4), kf(UC, -0.4)], BETON, 0.16)         # betonski teren
tlo([kf(0, SIR_T), kf(DUZ, SIR_T), kf(DUZ, SIR_T + 3.5), kf(0, SIR_T + 3.5)], (0.66, 0.66, 0.64), 0.40)  # hodnik iza tribine
for (a, b) in (((0, 0), (DUZ, 0)), ((DUZ, 0), (DUZ, PIT)), ((DUZ, PIT), (0, PIT)), ((0, PIT), (0, 0)), ((DUZ / 2, 0), (DUZ / 2, PIT)),
               ((0, 3.0), (4.5, 3.0)), ((4.5, 3.0), (4.5, PIT - 3.0)), ((4.5, PIT - 3.0), (0, PIT - 3.0)),
               ((DUZ, 3.0), (DUZ - 4.5, 3.0)), ((DUZ - 4.5, 3.0), (DUZ - 4.5, PIT - 3.0)), ((DUZ - 4.5, PIT - 3.0), (DUZ, PIT - 3.0))):
    traka_l(kf(*a), kf(*b), 0.10, BIJELO, 0.22)
for u in (0.0, DUZ):                                        # golovi (3 x 2 m, bijeli okvir)
    for dv in (-1.5, 1.5):
        x, z = kf(u, PIT / 2 + dv); box(x, z, 0, 0.1, 0.1, 2.0, 0, BIJELO)
    a, b = kf(u, PIT / 2 - 1.5), kf(u, PIT / 2 + 1.5)
    pe.greda(m, (a[0], -a[1], g(*a) + 2.0), (b[0], -b[1], g(*b) + 2.0), 0.1, 0.1, BIJELO)
# tribina: pet stepenika s tirkiznim i bijelim sjedištima, dva stepeništa, bez krova
NT = 4; DT = (SIR_T - PIT) / NT
for r_ in range(NT):
    v0 = PIT + r_ * DT; hh = 0.35 + 0.42 * r_
    x, z = kf(DUZ / 2, v0 + DT / 2); box(x, z, 0, DUZ - 1.0, DT, hh, AL, (0.74, 0.74, 0.72))                 # betonski stepenik
    x, z = kf(DUZ / 2, v0 + DT * 0.72); box(x, z, hh, DUZ - 1.4, 0.45, 0.07, AL, TIRK if r_ % 2 == 0 else TIRK2)  # sjedala (naizmjenično)
    x, z = kf(DUZ / 2, v0 + DT * 0.30); box(x, z, hh, DUZ - 1.4, 0.45, 0.07, AL, TIRK2 if r_ % 2 == 0 else TIRK)
for us in (DUZ * 0.28, DUZ * 0.72):                         # stepeništa
    x, z = kf(us, PIT + (SIR_T - PIT) / 2); box(x, z, 0, 1.3, SIR_T - PIT, 0.45 + 0.42 * (NT - 1) + 0.02, AL, (0.82, 0.82, 0.80))
x, z = kf(DUZ / 2, SIR_T + 0.1); box(x, z, 0, DUZ - 1.0, 0.2, 0.35 + 0.42 * (NT - 1) + 1.0, AL, (0.85, 0.86, 0.84))   # zid iza tribine
traka_l(kf(0.2, SIR_T + 3.5), kf(DUZ - 0.2, SIR_T + 3.5), 0.1, MREZA, 0.45)
# klupe za rezerve (natkrivene, zelena bočna ploča) uz suprotnu dužu stranu terena
for u in (9.5, 27.0):
    x, z = kf(u, 0.9); box(x, z, 0, 3.8, 0.9, 0.45, AL, (0.90, 0.90, 0.88))                                  # sjedala
    x, z = kf(u, 0.35); box(x, z, 0.5, 4.0, 0.08, 1.9, AL, (0.82, 0.88, 0.86))                               # prozirna leđna ploča
    x, z = kf(u, 0.75); box(x, z, 2.2, 4.2, 1.5, 0.07, AL, (0.74, 0.82, 0.80))                               # krov
    x, z = kf(u - 2.0, 0.75); box(x, z, 0.1, 0.1, 1.5, 2.1, AL, (0.55, 0.78, 0.60))                          # zelena bočna ploča
# betonski teren: linije, koševi, zid, stepenasta tribina uz sjeverni zid, LED ekran
for (a, b) in (((UC + 1, -23.0), (DUZ + 3, -23.0)), ((DUZ + 3, -23.0), (DUZ + 3, -1.0)), ((DUZ + 3, -1.0), (UC + 1, -1.0)), ((UC + 1, -1.0), (UC + 1, -23.0)), ((26, -23), (26, -1))):
    traka_l(kf(*a), kf(*b), 0.08, (0.80, 0.80, 0.78), 0.20)
for u in (UC + 2.5, DUZ + 1.5):
    x, z = kf(u, -12.0); box(x, z, 0, 0.18, 0.18, 3.1, 0, (0.55, 0.15, 0.12)); box(x, z, 3.0, 0.5, 1.2, 0.08, AL, BIJELO)
n = int((DUZ + 3.5 - UC - 2.0) / 1.7)
for i in range(n):                                          # betonski zid ~3 m s mrežom iznad
    x, z = kf(UC + 2.0 + 0.85 + i * 1.7, -24.0); box(x, z, 0, 1.75, 0.32, 3.0, AL, (0.74, 0.70, 0.62))
for r_ in range(2):                                         # dva reda tirkiznih sjedišta uz zid
    x, z = kf(UC + 2.0 + (DUZ + 3.5 - UC - 2.0) / 2, -23.4 + r_ * 0.9); box(x, z, 0, DUZ - UC - 2.0, 0.9, 0.35 + 0.35 * (1 - r_), AL, (0.72, 0.72, 0.70)); box(x, z, 0.35 + 0.35 * (1 - r_), DUZ - UC - 2.0, 0.5, 0.06, AL, TIRK if r_ == 0 else TIRK2)
x, z = kf(30.0, -24.6)                                       # LED ekran na dva stuba iznad zida
for dd in (-2.8, 2.8):
    xx, zz = kf(30.0 + dd, -24.6); box(xx, zz, 0, 0.22, 0.22, 6.8, 0, (0.30, 0.30, 0.32))
box(x, z, 3.4, 6.2, 0.25, 3.0, AL, (0.12, 0.13, 0.15)); box(x, z + 0.15, 3.55, 5.8, 0.06, 2.7, AL, (0.55, 0.76, 0.96))
# mrežasta ograda 4 m oko cijelog kompleksa, niža između terena i tribine
ob = [kf(-0.5, -0.3), kf(UC - 0.5, -0.3), kf(UC - 0.5, -24.2), kf(DUZ + 4.5, -24.2), kf(DUZ + 4.5, 25.3), kf(-0.5, 25.3)]


def ograda(a, b, hh=4.0, korak=2.8):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n_ = max(2, int(L / korak))
    for i in range(n_ + 1):
        x, z = a[0] + (b[0] - a[0]) * i / n_, a[1] + (b[1] - a[1]) * i / n_
        box(x, z, 0, 0.1, 0.1, hh, 0, MREZA)
    for h_ in (1.0, 2.0, 3.0, hh - 0.05):
        pe.greda(m, (a[0], -a[1], g(*a) + h_), (b[0], -b[1], g(*b) + h_), 0.04, 0.04, MREZA)


for p, q_ in zip(ob, ob[1:] + ob[:1]): ograda(p, q_)
ograda(kf(UC - 0.5, -0.3), kf(DUZ + 4.5, -0.3), 3.0)
ograda(kf(-0.4, PIT), kf(DUZ + 0.4, PIT), 1.3)
# reflektori: visoki stubovi s tri svjetiljke (po fotografiji), uz igralište
for (u, v) in ((-1.6, 3.0), (-1.6, 12.0), (DUZ + 5.5, -23.0), (DUZ + 5.5, 24.0)):
    stub_svjetlo(*kf(u, v), 12.0)
# zastave iza tribine (bijeli transparenti na jarbolima)
for u in (5.0, 13.5, 22.0, 30.5):
    x, z = kf(u, SIR_T + 6.0); box(x, z, 0, 0.1, 0.1, 5.5, 0, (0.75, 0.75, 0.77)); box(x + 0.5 * math.cos(AL), z + 0.5 * math.sin(AL), 2.6, 0.9, 0.04, 2.6, AL, (0.92, 0.92, 0.90))

# ---- zgrada s dječijom igraonicom (po fotografiji: bijela dvospratnica, tamni ravni krov s debelim vijencem, staklo) ----
KR_T = (0.16, 0.17, 0.19); TAM = (0.20, 0.21, 0.23); STAKLO = (0.08, 0.13, 0.17); OKVIR_B = (0.93, 0.93, 0.91)
# Tamne površine na satelitu uz zgradu su sjene (sunce s juga), a ne zgrade: zgrada je JEDAN pravokutni volumen
# (siva ravna krovna ploča 14 x 16 m), a sivi "kvadar" sjeverno od nje je mali aneks s dimnjakom.
def pravokutnik(cp, w, d, ang_deg):
    x, z = sp(*cp); a_ = math.radians(ang_deg); ca, sa = math.cos(a_), math.sin(a_)
    return [(x + u * ca - v * sa, z + u * sa + v * ca) for (u, v) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


B1 = pravokutnik((367, 780), 14.0, 15.8, 22.3)
B3 = pravokutnik((335, 595), 6.4, 6.8, 22.0)
prizma(B1, 6.8, ZID, KR_T, 0.55, 0.97, 0.6)                 # glavna zgrada: bijeli zidovi, ravni tamni krov s vijencem
prizma(B3, 3.4, (0.90, 0.90, 0.88), KR_T, 0.3, 0.97, 0.4)   # aneks s tamnim vratima i dimnjakom
bx, bz = sp(345, 590); box(bx, bz, 3.8, 0.55, 0.55, 1.3, 0, (0.80, 0.80, 0.78))                # dimnjak aneksa


def otvori(P, vis, vrsta):
    cxp = sum(p[0] for p in P) / len(P); czp = sum(p[1] for p in P) / len(P)
    for a_, b_ in zip(P, P[1:] + P[:1]):
        L = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        if L < 4: continue
        ex, ez = (b_[0] - a_[0]) / L, (b_[1] - a_[1]) / L; nx_, nz_ = ez, -ex
        if (a_[0] - cxp) * nx_ + (a_[1] - czp) * nz_ < 0: nx_, nz_ = -nx_, -nz_
        ang = math.atan2(ez, ex)
        def tacka(t, d=0.1): return (a_[0] + (b_[0] - a_[0]) * t + nx_ * d, a_[1] + (b_[1] - a_[1]) * t + nz_ * d)
        if vrsta == 'zgrada':
            k_ = max(1, int((L - 1.0) / 3.6))
            for i in range(k_):                              # prizemlje: velike kližne staklene stijene s tamnim okvirom
                x, z = tacka((0.5 + (i + 0.5) * (L - 1.0) / k_) / L)
                box(x, z, 0.3, (L - 1.0) / k_ - 0.3, 0.12, 2.6, ang, (0.10, 0.11, 0.13)); box(*tacka((0.5 + (i + 0.5) * (L - 1.0) / k_) / L, 0.14), 0.4, (L - 1.0) / k_ - 0.7, 0.05, 2.4, ang, STAKLO)
            x, z = tacka(0.5); box(x, z, vis - 2.5, L - 2.4, 0.12, 1.7, ang, OKVIR_B); box(*tacka(0.5, 0.14), vis - 2.3, L - 2.8, 0.05, 1.3, ang, STAKLO)   # sprat: vrpca prozora u bijelom okviru
        else:                                                # aneks: dva tamna vrata
            for t in (0.3, 0.65):
                x, z = tacka(t); box(x, z, 0.1, 1.5, 0.1, 2.3, ang, (0.10, 0.11, 0.12))


otvori(B1, 6.8, 'zgrada'); otvori(B3, 3.4, 'aneks')
stub_svjetlo(*sp(480, 562), 7.5)

# ---- dječija igrališta (maroon gumena podloga, ljuljačke, drveni toranj s toboganom) ---------------------------------
GUMA = (0.42, 0.11, 0.12); PLAVA = (0.30, 0.65, 0.88); DRVO_ = (0.62, 0.42, 0.22); SIVO_ZEL = (0.58, 0.66, 0.62)
for (cp, w, d, ang_d) in (((683, 497), 8.6, 8.6, 32), ((667, 553), 8.0, 7.0, 32), ((605, 672), 6.4, 6.4, 32)):
    x, z = sp(*cp); ang = math.radians(ang_d)
    box(x, z, 0.0, w + 1.6, d + 1.6, 0.14, ang, SIVO_ZEL)                                  # pločnik oko podloge
    box(x, z, 0.0, w, d, 0.20, ang, GUMA)                                                  # gumena podloga
    ca, sa = math.cos(ang), math.sin(ang)

    def pl(u, v): return (x + u * ca - v * sa, z + u * sa + v * ca)
    if (cp[0], cp[1]) == (683, 497):                         # ljuljačka (dvostruka, svijetloplavi lukovi) + tobogan
        for du_ in (-1.6, 1.6):
            xx, zz = pl(du_, -2.0); box(xx, zz, 0.2, 0.12, 0.12, 2.4, ang, PLAVA)
        xx, zz = pl(0, -2.0); box(xx, zz, 2.55, 3.4, 0.12, 0.1, ang, (0.35, 0.36, 0.38))
        for du_ in (-0.5, 0.5):
            xx, zz = pl(du_, -2.0); box(xx, zz, 0.55, 0.03, 0.03, 2.0, ang, (0.5, 0.5, 0.5)); box(xx, zz, 0.5, 0.4, 0.25, 0.05, ang, (0.1, 0.1, 0.12))
    elif (cp[0], cp[1]) == (667, 553):                       # drveni toranj s crvenim krovićem i toboganom
        xx, zz = pl(-1.0, 0.5)
        for sx_, sz_ in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)):
            box(xx + sx_ * ca - sz_ * sa, zz + sx_ * sa + sz_ * ca, 0.2, 0.12, 0.12, 2.6, ang, DRVO_)
        box(xx, zz, 1.3, 1.6, 1.6, 0.1, ang, DRVO_); hip(xx, zz, g(xx, zz) + 2.8, 1.9, 1.9, 0.9, ang, (0.75, 0.15, 0.12))
        xx2, zz2 = pl(1.6, 0.5); box(xx2, zz2, 0.2, 2.6, 0.5, 0.12, ang + 0.0, (0.95, 0.80, 0.15))
    else:                                                    # ljuljačka na oprugama / klackalica
        xx, zz = pl(0, 0); box(xx, zz, 0.2, 2.6, 0.3, 0.12, ang, DRVO_); box(xx, zz, 0.2, 0.2, 0.3, 0.5, ang, PLAVA)
for (ip, jp) in ((660, 440), (748, 470), (640, 590), (700, 640)):          # busenje lavande uz pločnik
    x, z = sp(ip, jp); box(x, z, 0, 0.7, 0.7, 0.4, 0, (0.45, 0.52, 0.45))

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
