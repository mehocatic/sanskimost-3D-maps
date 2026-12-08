"""Detaljno ostrvo: Šehidsko mezarje u Vrhpolju, na raskršću magistrale M15 i puta R410.

blender -b --python-exit-code 1 --python generator/opcina/vrhpolje_mezarje.py
Raspored je precrtan sa satelitskog snimka (centar 44.6855, 16.7336; 0,272 m po tački), a izgled je prema
Street Viewu: visoki bijeli nišani u redovima na padini, bijeli otvoreni paviljon s lukovima i tamnim krovom
na vrhu, spomen-česma s lukom u parku uz raskršće, jarboli, živica, niski zid sa željeznom ogradom i
kamenim stubovima uz magistralu, smreke na zapadnom rubu.
PROCJENA: mjere paviljona i česme, broj nišana (redovi su popunjeni po poljima sa snimka), vrsta cvijeća.
Natpisi, imena i grbovi se ne crtaju.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, udaljenost, zgusni, u_poligonu
from zajedno import u_lokalno
import pecina as pe
import selo

o = Ostrvo('vrhpolje-mezarje', 63)
R = o.R
CX, CZ = u_lokalno(o.k, 44.6855, 16.7336)


def T(*p):
    return [(CX + (a - 400) * 0.272, CZ + (b - 300) * 0.272) for a, b in p]


def t(a, b):
    return T((a, b))[0]


MEZARJE = T((430, 207), (502, 232), (566, 238), (533, 332), (493, 440), (458, 506), (380, 572), (262, 650), (212, 606),
            (200, 520), (234, 466), (290, 406), (337, 348), (386, 262))
POLJA = [T((430, 214), (488, 230), (350, 447), (297, 400), (352, 304)),                  # zapadno od glavne staze
         T((294, 417), (396, 523), (370, 541), (290, 600), (270, 590), (266, 556), (236, 548), (218, 520), (234, 478)),  # južno
         T((398, 440), (466, 492), (448, 510), (386, 458))]                              # mali dio uz cestu
PARK = T((420, 140), (505, 148), (574, 176), (570, 232), (502, 230), (432, 206))
ASFALT_P = T((424, 142), (500, 152), (502, 196), (478, 208), (434, 196))
VRT = T((503, 172), (566, 184), (562, 226), (506, 224))
STAZA = T((525, 172), (478, 242), (345, 458))                                            # staze kao u OSM-u
POPRECNA = T((293, 412), (345, 458), (402, 523))
KA_PAVILJONU = T((402, 523), (372, 547), (276, 615), (254, 599))
ZAPADNA = T((293, 412), (230, 474), (212, 520), (230, 559))
PRSTEN = T((254, 599), (261, 579), (255, 564), (242, 557), (230, 559), (220, 571), (222, 591), (238, 601), (254, 599))
PAV = t(241, 579)
CESMA = t(520, 222)

# blaga zaravan pod parkom i česmom
hp = selo.ravnaj(o, *t(505, 190), 18.0, 34.0)
selo.ravnaj(o, *PAV, 5.0, 11.0)

col = o.osnovne_boje()
maska = pe.meko(o.X, o.Z, MEZARJE + [], 2.5)
pe.oboji(col, maska, (0.17, 0.36, 0.07))                    # njegovana kratka trava
pe.oboji(col, pe.meko(o.X, o.Z, PARK, 1.5), (0.19, 0.38, 0.08))
pe.oboji(col, pe.meko(o.X, o.Z, ASFALT_P, 0.8), (0.30, 0.30, 0.29))
o.teren(col)

