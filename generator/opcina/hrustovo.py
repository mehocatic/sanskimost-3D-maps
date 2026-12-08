"""Detaljno ostrvo: šehidsko spomen-obilježje na raskrsnici u Hrustovu.

blender -b --python-exit-code 1 --python generator/opcina/hrustovo.py
Prema fotografiji i satelitu (Google Maps, "Šehidsko spomen obilježje", 44.67428, 16.71790): ostrvo u raskrsnici
s visokom bijelom piramidalnom konstrukcijom od kosih greda, prstenom pri vrhu i tamnim čempresima unaokolo.
PROCJENA: visina (oko 9 m), broj greda, ploče u podnožju i raspored čempresa. Natpisi se ne ispisuju.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit
import pecina as pe
import selo

o = Ostrvo('hrustovo', 61)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2 + 1.0, (o.zs[0] + o.zs[-1]) / 2 - 10.0
TLO = selo.ravnaj(o, CX, CZ, 12, 24)
o.teren(o.osnovne_boje())
o.putevi()

m = kit.Mreza('Spomen-obilježje')
H = TLO + 0.3


