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

