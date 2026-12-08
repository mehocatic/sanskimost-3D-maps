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


