# Faza znamenitosti (generator): dječiji vrtić "Krajiška radost" preko puta male Seje.
# Po Google satelitu i Street Viewu (avgust 2024): prizemna ružičasta zgrada iz više paviljona sa zabatima
# prema jugu, široki prozori u bijelim okvirima, sivi limeni krovovi s crvenkastim rubom, natkriven ulaz,
# pješčanik, tobogan, žičana ograda i parking prema južnoj ulici.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Vrtić Krajiška radost')          # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Vrtić Krajiška radost')
rnd = random.Random(23)
m = kit.Mreza('Vrtić')

ZID = boja('#dca597'); ZID_T = boja('#c98b7d'); KROV = boja('#8f9398'); KROV_S = boja('#a4a8ac'); RUB = boja('#9c5145')
BIJELO = boja('#eeece5'); STAKLO = boja('#4d6272'); SOKL = boja('#9a8f87'); VRATA = boja('#7a4b3a')
PLOCE = boja('#b3aea4'); ASFALT = boja('#7d7f82'); PIJESAK = boja('#d8bd84'); DRVO = boja('#8a6243')
CRVENA = boja('#c23a2e'); ZUTA = boja('#e2b42c'); PLAVA = boja('#2f67ad'); ZELENA = boja('#3f8a4a'); STUB = boja('#8e5a50')

ocisti_zelenilo(lambda t: -1018 < t.x < -962 and 229 < t.y < 286)


def okvir_(cx, cz, ugao=-4.0):
    """lokalne ose paviljona: u prema istoku, v prema jugu"""
    a = math.radians(ugao)
    i = Vector((math.cos(a), -math.sin(a))); j = Vector((math.sin(a), math.cos(a))); c = Vector((cx, cz))
    return lambda u, v: tuple(c + i * u + j * v)


Z0 = min(zt(p[0], -p[1]) for p in ((-1010, -283), (-975, -281), (-1012, -244), (-965, -241), (-990, -262)))


def prozori(P, sirina=1.9, razmak=2.5, preskoci=()):
    """redovi širokih prozora po svim stranama tlocrta"""
    for i in range(len(P)):
        L, u_, n, blok, ploha, tacka = lice(P, m, i, Z0)
        if any(n.dot(Vector(s)) > 0.8 for s in preskoci): continue
        br = int((L - 0.8) // razmak)
        for j in range(br):
            c = L / 2 + (j - (br - 1) / 2) * razmak
            ploha(c - sirina / 2 - 0.1, c + sirina / 2 + 0.1, 0.85, 2.65, BIJELO, 0.03)
            ploha(c - sirina / 2, c + sirina / 2, 0.95, 2.55, STAKLO, 0.05)
            for s in (-sirina / 4, 0.0, sirina / 4):
                ploha(c + s - 0.035, c + s + 0.035, 0.95, 2.55, BIJELO, 0.07)
            ploha(c - sirina / 2, c + sirina / 2, 2.05, 2.12, BIJELO, 0.07)
            blok(c, 0.76, sirina + 0.25, 0.12, 0.09, BIJELO)


def paviljon(cx, cz, sir, dub, sljeme, visina=3.2, uspon=1.5, prozorski=True):
    """sljeme 'iz' = istok-zapad, 'sj' = sjever-jug (zabat prema jugu i sjeveru)"""
    T = okvir_(cx, cz); a, b = sir / 2, dub / 2
    P = tlocrt([T(-a, -b), T(a, -b), T(a, b), T(-a, b)])
    for i in range(len(P)):
        L, u_, n, blok, ploha, tacka = lice(P, m, i, Z0)
        ploha(0.0, L, -1.2, 0.5, SOKL)
        ploha(0.0, L, 0.5, visina, ZID)
    if prozorski: prozori(P)

    def t(u, v, h):
        q = B(T(u, v)); return (q.x, q.y, Z0 + h)
    if sljeme == 'sj':                                           # zamijeni ose: sljeme ide po v
        def r(s, d, h): return t(d, s, h)
        duz, pola = b, a
    else:
        def r(s, d, h): return t(s, d, h)
        duz, pola = a, b
    kraj, siroko = duz + 0.45, pola + 0.55
    for strana, rgb in ((-1, KROV_S), (1, KROV)):
        obje_strane(m, [r(-kraj, strana * siroko, visina - 0.05), r(kraj, strana * siroko, visina - 0.05),
                        r(kraj, 0, visina + uspon), r(-kraj, 0, visina + uspon)], rgb)
        greda(m, r(-kraj, strana * siroko, visina - 0.08), r(kraj, strana * siroko, visina - 0.08), 0.18, RUB)
    greda(m, r(-kraj, 0, visina + uspon + 0.03), r(kraj, 0, visina + uspon + 0.03), 0.2, KROV)
    for e in (-1, 1):                                            # zabati s crvenkastim rubom
        obje_strane(m, [r(e * duz, -pola, visina), r(e * duz, pola, visina), r(e * duz, 0, visina + uspon * pola / siroko)], ZID_T)
        for strana in (-1, 1):
            greda(m, r(e * kraj, strana * siroko, visina - 0.05), r(e * kraj, 0, visina + uspon), 0.22, RUB)


# --------------------------------------------- krila (mjere po satelitu) --------------------------------------
paviljon(-992.9, -280.5, 33.0, 7.0, 'iz', 3.2, 1.2)             # sjeverno krilo
paviljon(-993.6, -272.8, 32.8, 8.4, 'iz', 3.3, 1.4)
paviljon(-986.2, -263.2, 18.0, 11.8, 'iz', 3.4, 1.7)            # srednji dio
paviljon(-986.9, -254.4, 17.8, 5.9, 'iz', 3.1, 1.0)
paviljon(-1007.9, -250.7, 10.4, 12.0, 'sj', 3.2, 1.6)           # dva paviljona sa zabatima prema jugu
paviljon(-995.0, -247.8, 9.8, 13.0, 'sj', 3.2, 1.6)
paviljon(-972.3, -246.0, 13.0, 9.4, 'sj', 3.2, 1.5)             # istočni paviljon
for x, z in ((-1001.0, -276.5), (-986.0, -266.0), (-981.0, -273.0)):                          # krovni prozori i dimnjak
    q = B((x, z)); m.kutija(q.x, q.y, Z0 + 4.4, 2.2, 1.2, 0.25, 0.07, boja('#c4cdd3'))
q = B((-979.5, -271.0)); m.kutija(q.x, q.y, Z0 + 3.6, 0.7, 0.7, 1.8, 0.07, RUB)

# niski spojni hodnik s ravnim krovom između paviljona
for cx, cz, sir, dub in ((-1001.4, -251.9, 3.4, 7.5), (-981.8, -246.6, 6.6, 7.0)):
    T = okvir_(cx, cz); a, b = sir / 2, dub / 2
    P = tlocrt([T(-a, -b), T(a, -b), T(a, b), T(-a, b)])
    for i in range(len(P)):
        L, u_, n, blok, ploha, tacka = lice(P, m, i, Z0)
        ploha(0.0, L, -1.2, 2.9, ZID)
    ploha_krova(m, P, Z0 + 2.9, KROV)
    prozori(P, 1.3, 2.0)

# natkriven ulaz: crvenkasta ploča na stubovima, vrata i stepenica
T = okvir_(-981.8, -241.8)
for u in (-3.0, -1.0, 1.0, 3.0):
    q = B(T(u, 1.8)); m.kutija(q.x, q.y, Z0 - 0.3, 0.18, 0.18, 3.1, 0.07, STUB)
q = B(T(0.0, 0.2)); m.kutija(q.x, q.y, Z0 + 2.8, 7.0, 3.8, 0.28, 0.07, RUB)
q = B(T(0.0, -1.25)); m.kutija(q.x, q.y, Z0, 2.0, 0.12, 2.35, 0.07, VRATA)
m.kutija(q.x, q.y - 0.02, Z0 + 0.1, 0.08, 0.14, 2.1, 0.07, BIJELO)
q = B(T(0.0, 0.2)); m.kutija(q.x, q.y, Z0 - 0.5, 6.4, 3.2, 0.62, 0.07, PLOCE)
