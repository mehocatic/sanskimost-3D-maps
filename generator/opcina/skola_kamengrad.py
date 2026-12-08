"""OŠ „Skender Kulenović“ u Donjem Kamengradu (kod Fajtovaca), uz put R405.

Tlocrt, igralište i parking su sa satelitskog snimka (44.78722, 16.57506), a pročelje na sprat s
prozorima, ulaz s bijelim trijemom, jarboli, bijeli stubići, živica i visoki borovi prema Street
Viewu (nov 2025).
PROCJENA: visine, strane koje se ne vide s puta (dvorane i zapadno krilo), tačan tekst na trijemu.
"""
import math
from ostrvo import kit, zgusni
from skola_dijelovi import Zgrada, prozor, krov, natpis

ZID = (0.86, 0.82, 0.70); SOKL = (0.28, 0.28, 0.27); LIM = (0.55, 0.57, 0.58); RUB = (0.22, 0.23, 0.24)
BIJELO = (0.84, 0.84, 0.82); ASFALT = (0.25, 0.25, 0.25); SLJUNAK = (0.48, 0.44, 0.36); METAL = (0.55, 0.57, 0.60)
LINIJA = (0.74, 0.74, 0.70)


def T(*p):
    return [(-7266.0 + (a - 445) * 0.275, -2280.0 + (b - 230) * 0.275) for a, b in p]


def zona():
    """školsko zemljište: bez generičkih kuća i slučajnog drveća"""
    return T((330, 95), (545, 210), (610, 235), (600, 270), (530, 330), (520, 430), (490, 500), (285, 465), (292, 350), (290, 160))


def zaravni(zaravni_):
    (x, z), = T((410, 300))
    zaravni_(x, z, 34.0, 18.0)


def nacrtaj(o):
    m = kit.Mreza('Škola Skender Kulenović')
    kol = o.kolekcija('Škola Skender Kulenović')
    tlo = o.h_at(*T((420, 210))[0])

    def tijelo(px, py, du, dv, ugao, h, sljeme, prozori=(), spratova=2, dh=0.0):
        """krilo škole: zidovi, sokl, prozori na navedenim stranama i limeni dvovodni krov"""
        (x, z), = T((px, py))
        g = Zgrada(o, m, x, z, du, dv, ugao, tlo)
        for ime in ('sjever', 'jug', 'istok', 'zapad'):
            L, ploha, blok = g.strana(ime)
            ploha(0, L, -1.2, h + dh, ZID); ploha(0, L, -1.2, 0.5, SOKL, 0.04)
            if ime in prozori:
                br = max(2, int(L / 3.1)); w = L / br
                for j in range(br):
                    for f in range(spratova):
                        prozor(ploha, w * (j + 0.5), 1.1 + f * 3.35, min(1.9, w - 0.8), 1.9, 3)
        krov(g, h + dh, h + dh, h + dh + sljeme, 0.0, LIM, RUB, ZID, 0.55)
        return g

    # sjeverno krilo uz put, s ulazom na istočnom zabatu
    N = tijelo(420, 207.4, 52.8, 11.2, 26.3, 7.2, 1.9, ('sjever', 'jug', 'zapad'))
    tijelo(335.4, 212.3, 20.5, 11.0, 116.3, 7.2, 1.8, ('sjever', 'jug', 'istok'), dh=0.03)  # zapadno krilo
    tijelo(388, 252, 22.0, 15.0, 116.3, 7.2, 2.2, ('sjever', 'jug', 'istok'), dh=0.06)      # srednji trakt prema igralištu
    D = tijelo(341, 319, 20.5, 18.0, 116.3, 5.6, 1.7)                                       # dvorana
    for ime in ('sjever', 'jug'):                                                           # visoki prozori dvorane
        L, ploha, blok = D.strana(ime)
        for j in range(5): prozor(ploha, L * (j + 0.5) / 5, 3.4, 2.4, 1.3, 3)
    L, ploha, blok = D.strana('istok'); ploha(2.0, 3.8, 0.05, 2.4, (0.12, 0.13, 0.15), 0.12)
    for u, v in ((-14.0, 0.0), (9.0, 0.0)):                                                 # dimnjaci sjevernog krila
        N.kutija(u, v, 8.4, 0.9, 0.9, 2.8, ZID)
        N.kutija(u, v, 11.2, 1.15, 1.15, 0.2, SOKL)

    # istočni zabat: tri stupca prozora na dva sprata, vrata i bijeli trijem s natpisom
    L, ploha, blok = N.strana('istok')                     # t = 0 na južnom uglu
    for t in (2.2, 5.4, 8.8):
        prozor(ploha, t, 4.45, 1.7, 1.9, 2)
    for t in (2.2, 9.4):
        prozor(ploha, t, 1.1, 1.5, 1.9, 2)
    ploha(4.6, 6.8, 0.1, 2.7, (0.10, 0.12, 0.15), 0.08)
    ploha(5.67, 5.73, 0.1, 2.7, BIJELO, 0.1)
    for t in (3.5, 7.9):
        for van in (0.4, 2.5): blok(t, 0.0, 0.36, 0.36, 3.2, BIJELO, van)
    blok(5.7, 3.2, 5.2, 3.0, 0.85, BIJELO)
    blok(5.7, -0.3, 5.6, 3.4, 0.45, (0.50, 0.49, 0.46))
    ploha(3.4, 8.0, 3.28, 3.98, BIJELO, 3.02)
    (x, z), = T((420, 207.4))
    P = Zgrada(o, m, x, z, 52.8 + 6.04, 11.2, 26.3, tlo)   # prednja ploha trijema za natpis
    natpis(kol, P, 'istok', 5.7, 3.8, [('OSNOVNA ŠKOLA', 0.75), ('„SKENDER KULENOVIĆ“', 0.75)], 0.42)
    m.objekat(kol, kit.mat_atribut('Škola SK · zidovi', 0.85))

    dvoriste(o, kol)


def dvoriste(o, kol):
    t = kit.Mreza('Dvorište SK')
    IGRALISTE = T((383, 297), (518, 356), (478, 492), (296, 456), (356, 366))
    PARKING = T((502, 262), (545, 240), (598, 252), (560, 292), (528, 330), (520, 420), (492, 495), (480, 490), (519, 355), (488, 305))
    o.ploha(t, IGRALISTE, ASFALT, 0.2, 0.7)
    o.ploha(t, PARKING, SLJUNAK, 0.18, 0.8)
    o.ploha(t, T((503, 245), (548, 222), (596, 250), (562, 284), (506, 280)), (0.30, 0.30, 0.30), 0.22, 0.7)

    def crta(a, b, sir=0.18):
        kit.traka(t, [(x, -z, o.h_at(x, z)) for x, z in zgusni([a, b], 1.0)], sir, 0.27, LINIJA, pratiteren=True)

    def teren(px, py, du, dv, ugao, krug):
        """linije igrališta: obrub, sredina, krug i prostori pred golovima ili koševima"""
        (cx, cz), = T((px, py))
        a = math.radians(ugao); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0])
        def p(i, j): return (cx + u[0] * i + v[0] * j, cz + u[1] * i + v[1] * j)
        r = [p(-du / 2, -dv / 2), p(du / 2, -dv / 2), p(du / 2, dv / 2), p(-du / 2, dv / 2)]
        for i in range(4): crta(r[i], r[(i + 1) % 4])
        crta(p(0, -dv / 2), p(0, dv / 2))
        luk = [p(krug * math.cos(k * math.pi / 12), krug * math.sin(k * math.pi / 12)) for k in range(25)]
        for q, w in zip(luk, luk[1:]): crta(q, w)
        for s in (-1, 1):
            pol = [p(s * du / 2 - s * dv * 0.28 * math.cos(k * math.pi / 12 - math.pi / 2), dv * 0.28 * math.sin(k * math.pi / 12 - math.pi / 2))
                   for k in range(13)]
            for q, w in zip(pol, pol[1:]): crta(q, w)
        return p

    p = teren(406, 420, 36.0, 19.0, 13.5, 2.8)             # mali nogomet
    for s in (-1, 1):                                       # golovi
        for j in (-1.5, 1.5):
            x, z = p(s * 18.2, j); t.kutija(x, -z, o.h_at(x, z), 0.14, 0.14, 2.1, 0.0, BIJELO)
        x, z = p(s * 18.2, 0); t.kutija(x, -z, o.h_at(x, z) + 2.05, 0.12, 3.1, 0.12, -math.radians(13.5), BIJELO)
    p = teren(443, 346, 28.0, 14.0, 26.3, 1.8)              # košarka
    for s in (-1, 1):
        x, z = p(s * 14.6, 0); h = o.h_at(x, z)
        t.kutija(x, -z, h, 0.16, 0.16, 3.1, 0.0, METAL)
        x, z = p(s * 14.2, 0); t.kutija(x, -z, h + 2.8, 0.1, 1.7, 1.05, -math.radians(26.3), BIJELO)
        x, z = p(s * 13.85, 0); t.kutija(x, -z, h + 2.9, 0.5, 0.5, 0.06, 0.0, (0.60, 0.16, 0.03))

    for (x, z), ang, boja in zip(T((545, 262), (556, 272), (535, 305), (524, 345)), (-0.45, -0.45, 0.1, 0.1),
                                 ((0.03, 0.05, 0.16), (0.60, 0.62, 0.64), (0.55, 0.56, 0.58), (0.05, 0.05, 0.06))):
        o.auto(t, x, z, ang, boja)
    for i in range(6):                                      # bijeli stubići po travnjaku pred ulazom
        for a, b in (((512, 214), (540, 228)), ((506, 232), (532, 244))):
            (p0,), (p1,) = T(a), T(b)
            x, z = p0[0] + (p1[0] - p0[0]) * i / 5, p0[1] + (p1[1] - p0[1]) * i / 5
            t.kutija(x, -z, o.h_at(x, z), 0.22, 0.22, 1.05, 0.0, BIJELO)
    for (x, z), boje in zip(T((522, 238), (530, 246)),
                            (((0.03, 0.08, 0.35), (0.80, 0.62, 0.05)), ((0.03, 0.20, 0.08), (0.70, 0.70, 0.70)))):
        h = o.h_at(x, z)
        t.kutija(x, -z, h, 0.14, 0.14, 8.0, 0.0, METAL)
        for i, c in enumerate(boje):
            t.kutija(x + 0.75, -z, h + 7.4 - 0.45 * i, 1.35, 0.05, 0.45, 0.0, c)
    zivica = zgusni(T((348, 90), (440, 137), (522, 182), (540, 205)), 1.2)
    for (x, z), (a, b) in zip(zivica, zivica[1:]):
        t.kutija(x, -z, o.h_at(x, z) - 0.1, 1.35, 0.8, 1.05, math.atan2(-(b - z), a - x), (0.10, 0.17, 0.03))
    t.objekat(kol, kit.mat_atribut('Škola SK · tlo', 0.9))


def drvece(o):
    """visoki borovi i smrče iza živice, dva stabla uz parking"""
    R = o.R
    for a, b in ((358, 108), (382, 121), (405, 133), (452, 156), (470, 166), (487, 176), (504, 184)):
        (x, z), = T((a, b))
        o.sadi('cetinar', x + R.uniform(-0.8, 0.8), z + R.uniform(-0.8, 0.8), R.uniform(1.25, 1.6))
    for a, b in ((428, 141), (505, 268), (520, 318)):
        (x, z), = T((a, b))
        o.sadi('listopadno', x, z, R.uniform(0.95, 1.2))
    for a, b in ((290, 180), (285, 250), (280, 470)):
        (x, z), = T((a, b))
        o.sadi('listopadno', x, z, R.uniform(0.8, 1.1))
