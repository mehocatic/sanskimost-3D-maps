"""Detaljno ostrvo: Izletište Vrše uz makadamski put i potok Suhaču (Google Maps "Izletište Vrše", 44.80947, 16.56641).

blender -b --python-exit-code 1 --python generator/opcina/vrse.py
Šumska čistina uz put: južno od puta pokošena livada ~57 x 28 m s izlizanom sredinom (teren za fudbal, golovi na kratkim
stranama), drvena kućica zapadno od livade i mala sjenica istočno; sjeverno od puta drvena brvnara, šupa, sjenica i smeđa
čistina sa stolovima. Izvor: Google satelit (20. i 18. nivo). Satelit je poravnat po OSM putu (pomak 8 m prema jugu).
Nema stadiona s tribinama: "stadion" je livada za fudbal. TODO(verify): golovi, stolovi i oblik objekata (Street View nije pregledan).
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

o = Ostrvo('vrse', 79)


def p20(a, b):
    return (-7973.57 + (a - 400) * 0.1059, -4725.78 + (b - 300) * 0.1059 - 8.3)


def p18(a, b):
    return (-7941.99 + (a - 400) * 0.4237, -4748.02 + (b - 300) * 0.4237)


LIVADA = [p20(70, 205), p20(610, 205), p20(610, 470), p20(70, 470)]
CISTINA = [p18(480, 255), p18(640, 270), p18(640, 340), p18(490, 330)]
CX, CZ = p20(340, 337)
TLO = selo.ravnaj(o, CX, CZ, 42, 75)
o.teren(o.osnovne_boje())
o.putevi()
m = kit.Mreza('Izletište Vrše')
TR = kit.Mreza('Izletište Vrše · trava'); kit.TRAVNATI.add('Izletište Vrše · trava')
DRVO = (0.36, 0.22, 0.10); DRVO_S = (0.46, 0.30, 0.15); CRIJEP = (0.30, 0.14, 0.08); ZEMLJA = (0.55, 0.45, 0.32)


def plato(poli, rgb, iznad, mreza):
    pe.plato(o, mreza, poli, rgb, iznad, 16)


plato(LIVADA, (0.40, 0.58, 0.22), 0.10, TR)
plato([p20(250, 310), p20(500, 300), p20(500, 395), p20(260, 400)], (0.62, 0.55, 0.38), 0.13, m)   # izlizana sredina
plato(CISTINA, ZEMLJA, 0.12, m)


def kuca(cx, cz, w, d, h, ang=0.0, zid=DRVO_S):
    g = o.h_at(cx, cz) - 0.2
    m.kutija(cx, -cz, g, w, d, h, -ang, zid)
    ca, sa = math.cos(ang), math.sin(ang)
    sl = h + min(w, d) * 0.35
    for s_ in (-1, 1):
        a = (cx - s_ * (d / 2 + 0.4) * -sa, -(cz + s_ * (d / 2 + 0.4) * ca))
        pts = []
        for e in (-w / 2 - 0.4, w / 2 + 0.4):
            pts.append((cx + e * ca - s_ * (d / 2 + 0.4) * sa, -(cz + e * sa + s_ * (d / 2 + 0.4) * ca), g + h))
        mid = [(cx + e * ca, -(cz + e * sa), g + sl) for e in (-w / 2 - 0.4, w / 2 + 0.4)]
        q = [pts[0], pts[1], mid[1], mid[0]]
        m.poly(q, CRIJEP); m.poly(q[::-1], CRIJEP)


def sjenica(cx, cz, w=3.0):
    g = o.h_at(cx, cz)
    for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        m.kutija(cx + dx * (w / 2 - 0.1), -(cz + dz * (w / 2 - 0.1)), g, 0.16, 0.16, 2.3, 0.0, DRVO)
    m.kutija(cx, -cz, g + 2.3, w + 0.8, w + 0.8, 0.3, 0.0, CRIJEP)
    m.kutija(cx, -cz, g + 0.7, w - 0.8, 0.8, 0.08, 0.0, DRVO_S)


def gol(x, z, sm):
    g = o.h_at(x, z)
    for dz in (-3.66, 3.66):
        m.kutija(x, -(z + dz), g, 0.12, 0.12, 2.44, 0.0, (0.85, 0.85, 0.82))
        m.kutija(x + sm * 1.4, -(z + dz), g, 0.06, 0.06, 1.8, 0.0, (0.85, 0.85, 0.82))
    m.kutija(x, -z, g + 2.34, 0.12, 7.4, 0.12, 0.0, (0.85, 0.85, 0.82))
    m.kutija(x + sm * 0.7, -z, g + 2.1, 1.5, 7.4, 0.04, 0.0, (0.70, 0.70, 0.70))


for sm, x in ((1, LIVADA[0][0] + 2.0), (-1, LIVADA[1][0] - 2.0)):
    gol(x, p20(0, 338)[1], sm)
kuca(*p20(95, 355), 5.3, 9.5, 3.4, math.pi / 2)                  # kućica zapadno od livade (duža strana sjever-jug)
kuca(*p20(727, 278), 3.5, 3.5, 2.6)
kuca(*p20(615, 40), 9.5, 5.3, 3.8)                                # brvnara sjeverno od puta
kuca(*p20(340, 125), 3.0, 3.0, 2.3)
sjenica(*p20(415, 125))
for i in range(6):                                                # stolovi na čistini
    x, z = p18(500 + (i % 3) * 45, 275 + (i // 3) * 40)
    g = o.h_at(x, z)
    m.kutija(x, -z, g + 0.72, 2.2, 0.8, 0.08, 0.0, DRVO); m.kutija(x, -z, g + 0.42, 2.2, 2.0, 0.07, 0.0, DRVO_S)
    for dz in (-0.8, 0.8): m.kutija(x, -(z + dz), g, 2.0, 0.12, 0.42, 0.0, DRVO)
m.objekat(o.kolekcija('Izletište'), kit.mat_atribut('Vrše · boje', 0.85))
TR.objekat(o.kolekcija('Izletište'), kit.mat_atribut('Izletište Vrše · trava', 0.9))

o.zauzmi([(x, z) for x, z in [p20(a, b) for a in range(60, 640, 60) for b in range(190, 480, 40)]], 3.0)
selo.kuce(o)
selo.zelenilo(o, [LIVADA, CISTINA, [p20(300, 0), p20(700, 0), p20(700, 170), p20(300, 170)], [p20(30, 280), p20(150, 280), p20(150, 430), p20(30, 430)]])
o.zavrsi()
