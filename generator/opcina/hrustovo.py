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
import dzamije_sela as DS

o = Ostrvo('hrustovo', 61)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2 + 1.0, (o.zs[0] + o.zs[-1]) / 2 - 10.0
TLO = selo.ravnaj(o, CX, CZ, 12, 24)
o.teren(o.osnovne_boje())
o.putevi()

m = kit.Mreza('Spomen-obilježje')
H = TLO + 0.3


def krug(r, n=40):
    return [(CX + r * math.cos(math.tau * i / n), CZ + r * math.sin(math.tau * i / n)) for i in range(n)]


def valjak(r, h0, h1, boja, n=40):
    k = krug(r, n)
    for a, b in zip(k, k[1:] + k[:1]):
        m.poly([(a[0], -a[1], h0 - o.ZR), (b[0], -b[1], h0 - o.ZR), (b[0], -b[1], h1 - o.ZR), (a[0], -a[1], h1 - o.ZR)][::-1], boja)
    m.poly([(x, -z, h1 - o.ZR) for x, z in k][::-1], boja)


valjak(6.4, TLO - 0.4, TLO + 0.22, (0.62, 0.61, 0.57))
valjak(6.0, TLO, TLO + 0.28, (0.16, 0.30, 0.08))
valjak(3.2, TLO, TLO + 0.55, (0.66, 0.65, 0.60))
BIJELA = (0.85, 0.84, 0.80)
VRH = 9.0
for i in range(8):
    k = math.tau * (i + 0.5) / 8
    a = (CX + 2.8 * math.cos(k), -(CZ + 2.8 * math.sin(k)), H - o.ZR + 0.2)
    b = (CX + 0.45 * math.cos(k), -(CZ + 0.45 * math.sin(k)), H - o.ZR + VRH)
    pe.greda(m, a, b, 0.24, 0.28, BIJELA)
for visina, debljina in ((VRH * 0.68, 0.4), (VRH * 0.98, 0.25)):
    r = 2.8 + (0.45 - 2.8) * visina / VRH + 0.25
    for i in range(24):
        a = math.tau * i / 24; b = math.tau * (i + 1) / 24
        pe.greda(m, (CX + r * math.cos(a), -(CZ + r * math.sin(a)), H - o.ZR + visina),
                 (CX + r * math.cos(b), -(CZ + r * math.sin(b)), H - o.ZR + visina), 0.2, debljina, BIJELA)
m.kutija(CX, -CZ, H - o.ZR + VRH, 0.25, 0.25, 1.1, 0.0, BIJELA)
# tamne ploče u podnožju, bez teksta
for i in range(4):
    k = math.tau * i / 4 + 0.4
    m.kutija(CX + 1.7 * math.cos(k), -(CZ + 1.7 * math.sin(k)), H - o.ZR + 0.25, 0.14, 1.3, 1.2, -k, (0.03, 0.03, 0.035))
selo.zastava(o, m, CX - 4.6, CZ + 1.5, TLO + 0.25, 6.5)
m.objekat(o.kolekcija('Spomen'), kit.mat_atribut('Hrustovo · spomen', 0.7))

for i in range(9):                                       # čempresi po rubu ostrva
    k = math.tau * i / 9 + 0.2
    o.sadi('cetinar', CX + 5.0 * math.cos(k), CZ + 5.0 * math.sin(k), o.R.uniform(0.32, 0.45), TLO + 0.2)
for i in range(26):
    k = math.tau * i / 26
    o.sadi('grm', CX + 3.9 * math.cos(k), CZ + 3.9 * math.sin(k), 0.28, TLO + 0.2)
o.zauzmi([(CX + a, CZ + b) for a in range(-9, 10, 2) for b in range(-9, 10, 2)], 1.5)
# seoska džamija (130 m sjeverno od spomenika) umjesto obične kuće na njenom tlocrtu
DX, DZ = DS.MJESTA['Hrustovo']
md = kit.Mreza('Džamija Hrustovo')
DS.gradi(md, {'x': DX, 'z': DZ, 'model': 'Hrustovo'}, o.h_at)
md.objekat(o.kolekcija('Džamija'), kit.mat_atribut('Hrustovo · džamija', 0.75))
o.zauzmi([(DX + a, DZ + b) for a in range(-14, 15, 2) for b in range(-14, 15, 2)], 1.5)
selo.kuce(o, [(DX, DZ, 14.0)])
selo.zelenilo(o)
o.zavrsi()
