"""OŠ „Vrhpolje“: bijela zgrada na sprat s dvovodnim tamnim krovom, dvorana na istoku i dvorište.

Položaj je sa satelitskog snimka i OSM-a (44.685257, 16.735857), a zapadni zabat s natpisom, južno
pročelje i uvučeni ulaz prema fotografiji (RTV Sana) i Street Viewu (aug 2024).
PROCJENA: visine, sjeverna i istočna strana, izgled dvorane i koš na igralištu.
"""
import math
import selo
from ostrvo import kit
from zajedno import u_lokalno
from skola_dijelovi import Zgrada, prozor, krov, natpis, STAKLO

ZID = (0.80, 0.80, 0.77); SOKL = (0.30, 0.30, 0.29); KROV = (0.045, 0.045, 0.055); RUB = (0.10, 0.07, 0.05)
DRVO = (0.16, 0.08, 0.04); BLOKOVI = (0.28, 0.36, 0.37); LIM = (0.62, 0.63, 0.62); ASFALT = (0.20, 0.20, 0.20)
IVICA = (0.62, 0.60, 0.55); METAL = (0.55, 0.57, 0.60)


def mjesta(o):
    sx, sz = u_lokalno(o.k, 44.685257, 16.735857)

    def T(*p):
        return [(sx + (a - 432) * 0.275, sz + (b - 296) * 0.275) for a, b in p]
    return T


def zona(o):
    """poligon školskog zemljišta: bez generičkih kuća i slučajnog drveća"""
    return mjesta(o)((125, 232), (300, 225), (470, 205), (580, 195), (675, 280), (645, 345), (480, 380), (300, 355), (125, 345))


def zaravni(o):
    (x, z), = mjesta(o)((430, 285))
    return selo.ravnaj(o, x, z, 34.0, 60.0)


def nacrtaj(o):
    T = mjesta(o)
    m = kit.Mreza('Škola Vrhpolje')
    kol = o.kolekcija('Škola Vrhpolje')

    # --- glavna zgrada: zapadni zabat prema prilazu, južno pročelje prema livadi --------------------
    (x, z), = T((380, 285))
    g = Zgrada(o, m, x, z, 44.5, 19.0, 7.5)
    HS, HJ, HR, SV = 6.2, 7.2, 10.6, -1.9
    for ime in ('sjever', 'jug', 'istok', 'zapad'):
        L, ploha, blok = g.strana(ime)
        h = HJ if ime == 'jug' else HS
        ploha(0, L, -1.0, h, ZID); ploha(0, L, -1.0, 0.45, SOKL, 0.04)
    for u in (-g.du / 2, g.du / 2):                       # zabat iznad zidova, i na strani s višom strehom
        g.poly([(u, -g.dv / 2, HS), (u, g.dv / 2, HS), (u, g.dv / 2, HJ), (u, SV, HR - 0.05)], ZID)
    krov(g, HS, HJ, HR, SV, KROV, RUB, ZID, 0.7, zabati=False)
    g.kutija(-g.du / 2 + 3.0, -6.0, 7.0, 0.9, 0.9, 3.2, ZID)                    # dimnjak
    g.kutija(-g.du / 2 + 3.0, -6.0, 10.2, 1.15, 1.15, 0.2, SOKL)

    L, ploha, blok = g.strana('zapad')                    # t = 0 na sjevernom uglu
    sred = g.dv / 2 + SV
    ploha(sred - 1.55, sred + 1.55, 7.35, 9.55, (0.60, 0.62, 0.62), 0.05)      # staklene prizme pod sljemenom
    ploha(sred - 1.4, sred + 1.4, 7.5, 9.4, BLOKOVI, 0.08)
    for i in range(1, 6): ploha(sred - 1.4 + i * 0.47, sred - 1.36 + i * 0.47, 7.5, 9.4, (0.55, 0.58, 0.58), 0.1)
    for i in range(1, 4): ploha(sred - 1.4, sred + 1.4, 7.5 + i * 0.47, 7.54 + i * 0.47, (0.55, 0.58, 0.58), 0.1)
    natpis(kol, g, 'zapad', sred - 0.4, 6.75, [('OSNOVNA ŠKOLA', 0.6), ('„VRHPOLJE“', 1.0)], 1.15)
    prozor(ploha, sred, 3.4, 3.0, 1.9, 3, DRVO)
    ploha(sred - 1.0, sred - 0.05, 3.6, 4.7, (0.03, 0.06, 0.35), 0.15)          # zastava u prozoru
    ploha(sred - 0.7, sred - 0.25, 3.85, 4.45, (0.75, 0.58, 0.04), 0.17)
    prozor(ploha, sred, 0.7, 3.0, 1.7, 3, DRVO)
    prozor(ploha, 2.6, 0.7, 1.9, 1.7, 2, DRVO)

    L, ploha, blok = g.strana('jug')                      # t = 0 na zapadnom uglu
    # uvučeni ulaz: tamna niša, ostakljeni vjetrobran, staklene prizme iznad i rukohvati
    ploha(0.8, 8.2, 0.0, 6.5, (0.55, 0.55, 0.53), 0.02)
    ploha(1.1, 4.4, 3.3, 6.3, BLOKOVI, 0.06)
    for i in range(1, 6): ploha(1.1 + i * 0.55, 1.14 + i * 0.55, 3.3, 6.3, (0.55, 0.58, 0.58), 0.08)
    blok(3.6, 0.0, 5.2, 1.5, 2.9, (0.78, 0.78, 0.76))
    for i in range(7): prozor(ploha, 1.4 + i * 0.73, 0.9, 0.6, 1.75, 1, van=1.5)
    blok(3.6, 2.9, 5.5, 1.7, 0.18, LIM)
    ploha(6.5, 8.0, 0.1, 2.5, (0.03, 0.04, 0.05), 0.06)
    for t in (0.6, 2.2, 3.8, 5.4, 7.0, 8.4):
        blok(t, 0.0, 0.08, 0.08, 1.05, METAL, 2.6)
    for h in (0.6, 1.0): blok(4.5, h, 7.9, 0.07, 0.07, METAL, 2.6)
    blok(4.5, -0.2, 8.4, 2.7, 0.3, (0.55, 0.54, 0.50))
    n = 13; w = (L - 9.6) / n
    for j in range(n):                                     # dva niza prozora duž cijele zgrade
        t = 9.3 + w * (j + 0.5)
        prozor(ploha, t, 4.3, w - 0.45, 2.0, 3, DRVO)
        prozor(ploha, t, 0.9, w - 0.45, 2.1, 3, DRVO)
    blok(8.8, 0.0, 0.14, 0.14, HJ - 0.1, (0.25, 0.26, 0.27), 0.04)
    blok(L - 0.4, 0.0, 0.14, 0.14, HJ - 0.1, (0.25, 0.26, 0.27), 0.04)

    L, ploha, blok = g.strana('sjever')                   # procjena
    for j in range(12):
        t = L * (j + 0.5) / 12
        prozor(ploha, t, 3.9, 2.4, 1.6, 3, DRVO); prozor(ploha, t, 0.9, 2.4, 1.6, 3, DRVO)

    # --- dvorana: bijeli limeni dvovodni krov, sljeme sjever–jug ------------------------------------
    (x, z), = T((500, 263))
    d = Zgrada(o, m, x, z, 22.5, 17.0, 97.5, g.tlo)
    for ime in ('sjever', 'jug', 'istok', 'zapad'):
        L, ploha, blok = d.strana(ime)
        ploha(0, L, -1.0, 6.4, ZID); ploha(0, L, -1.0, 0.45, SOKL, 0.04)
        if ime in ('sjever', 'istok'):
            for j in range(4):
                prozor(ploha, L * (j + 0.5) / 4, 3.6, 2.6, 1.5, 3)
    krov(d, 6.4, 6.4, 8.3, 0.0, LIM, SOKL, ZID, 0.45)
    m.objekat(kol, kit.mat_atribut('Škola Vrhpolje · zidovi', 0.85))

    # --- dvorište: prilaz s ivičnjacima, parking, asfaltirano igralište, kapija i šupa ----------------
    t = kit.Mreza('Dvorište Vrhpolje')
    PRILAZ = T((127, 258), (170, 268), (230, 276), (268, 262), (298, 258), (298, 330), (240, 322), (170, 306), (127, 300))
    JUZNI = T((298, 322), (462, 345), (462, 362), (298, 340))
    IGRALISTE = T((538, 205), (578, 200), (668, 282), (645, 322), (560, 318), (528, 305))
    for poli in (PRILAZ, JUZNI): o.ploha(t, poli, ASFALT, 0.2, 0.7)
    o.ploha(t, IGRALISTE, (0.26, 0.26, 0.25), 0.2, 0.8)
    for linija in (PRILAZ[0:4], PRILAZ[5:]):
        for a, b in zip(linija, linija[1:]):
            d_ = math.hypot(b[0] - a[0], b[1] - a[1])
            for k in range(int(d_ / 1.1)):
                f = (k + 0.5) / int(d_ / 1.1)
                px, pz = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                t.kutija(px, -pz, o.h_at(px, pz), 1.0, 0.25, 0.35, math.atan2(-(b[1] - a[1]), b[0] - a[0]), IVICA)
    for (px, pz), ang, boja in zip(T((236, 268), (254, 266), (272, 265)), (1.45, 1.5, 1.55),
                                   ((0.03, 0.03, 0.035), (0.04, 0.04, 0.05), (0.55, 0.57, 0.60))):
        o.auto(t, px, pz, ang, boja)
    (a, b) = T((297, 332), (297, 356))                      # metalna kapija južno od ulaza
    for k in range(9):
        px, pz = a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8
        t.kutija(px, -pz, o.h_at(px, pz), 0.1, 0.1, 1.3, 0.0, METAL)
    t.kutija((a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, o.h_at(*a) + 1.15, 0.08, b[1] - a[1], 0.1, 0.0, METAL)
    (px, pz), = T((258, 342))                               # rasvjetni stub uz prilaz
    t.kutija(px, -pz, o.h_at(px, pz), 0.18, 0.18, 8.5, 0.0, METAL)
    t.kutija(px, -pz + 0.5, o.h_at(px, pz) + 8.4, 0.3, 1.0, 0.18, 0.0, METAL)
    (px, pz), = T((498, 360))                               # mala šupa uz dvoranu
    o.kuca(t, px, pz, 6.5, 5.5, -0.12, 2.9, (0.80, 0.80, 0.77), (0.55, 0.56, 0.56), 0.9)
    (px, pz), = T((645, 270))                               # koš na asfaltu (procjena)
    t.kutija(px, -pz, o.h_at(px, pz), 0.16, 0.16, 3.2, 0.0, METAL)
    t.kutija(px - 0.5, -pz, o.h_at(px, pz) + 2.9, 0.08, 1.7, 1.1, 0.0, (0.80, 0.80, 0.80))
    t.kutija(px - 0.85, -pz, o.h_at(px, pz) + 3.0, 0.55, 0.55, 0.06, 0.0, (0.60, 0.16, 0.03))
    t.objekat(kol, kit.mat_atribut('Škola Vrhpolje · tlo', 0.9))


def drvece(o):
    """dva stabla pred zabatom, voćke južno od prilaza, tuje uz parking i grmlje uz igralište"""
    T = mjesta(o); R = o.R
    for x, z in T((272, 288), (284, 268)):
        o.sadi('listopadno', x, z, 0.9)
    for a in range(140, 292, 19):
        (x, z), = T((a, 322 + (a - 140) * 0.17))
        o.sadi('listopadno', x, z + 3.0, R.uniform(0.45, 0.6))
    for a in range(232, 300, 9):
        (x, z), = T((a, 250))
        o.sadi('cetinar', x, z, R.uniform(0.25, 0.35))
    for a, b in ((540, 340), (560, 350), (590, 345), (615, 350), (660, 300), (655, 245), (610, 215), (475, 385), (520, 388),
                 (330, 195), (355, 190), (385, 200), (410, 185), (440, 195)):
        (x, z), = T((a, b))
        o.sadi('listopadno', x + R.uniform(-2, 2), z + R.uniform(-2, 2), R.uniform(0.7, 1.0))
