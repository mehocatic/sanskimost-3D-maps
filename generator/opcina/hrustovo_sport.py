"""Detaljno ostrvo: Sportski centar Hrustovo (Google Maps "Hrustovo Sports Center", 44.67311, 16.71818), uz R410 južno od škole.

blender -b --python-exit-code 1 --python generator/opcina/hrustovo_sport.py
Izgrađen zajedničkim naporima mještana (opis na Google Maps): ograđeni mali teren s umjetnom travom, djelimično natkriven
tamnim krovom, betonski teren uz njega, tri drvene nadstrešnice sa stolovima, zgrada s dječijom igraonicom (sivi krov)
na zapadu, veliki asfaltirani parking sa oznakama i neasfaltirani plato; sjeveroistočno travnata površina.
Izvor: Google satelit (19. nivo, 0,2123 m po pikselu, centar 44,6730 N 16,7185 E). Nema stadiona s tribinama:
u naselju je ovo jedini sportski objekat; "stadion" iz zadatka je mali teren.
TODO(verify): visina krova i zgrade, tačan oblik nadstrešnica (Street View nije pregledan), boje.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

o = Ostrvo('hrustovo-sport', 73)
ZR = o.ZR


def px(a, b):
    return (4065.73 + (a - 400) * 0.2123, 10418.96 + (b - 300) * 0.2123)


CX, CZ = px(330, 360)
TLO = selo.ravnaj(o, CX, CZ, 34, 62)
o.teren(o.osnovne_boje())
o.putevi()

UG = math.atan2(54, 150)                                   # smjer duže ose kompleksa (u pikselima: y prema jugu)
U = (math.cos(UG), math.sin(UG)); V = (-math.sin(UG), math.cos(UG))
A0 = px(273, 368)                                          # sjeverozapadni ugao ograđenog terena


def kf(u, v):
    """okvir terena: u uzduž (m), v poprijeko prema jugozapadu (m) -> lokalno"""
    return (A0[0] + U[0] * u + V[0] * v, A0[1] + U[1] * u + V[1] * v)


def kutija(m, x, z, z0, sx, sz, h, ang_loc, rgb):
    m.kutija(x, -z, z0, sx, sz, h, -ang_loc, rgb)


def poli_tlo(m, poli, rgb, iznad=0.12):
    pe.plato(o, m, poli, rgb, iznad, 14)


m = kit.Mreza('Sportski centar Hrustovo')
BETON = (0.58, 0.57, 0.54); ASFALT = (0.30, 0.30, 0.31); PLATO = (0.62, 0.55, 0.42); BEZ = (0.66, 0.62, 0.54)
TRAVA_V = (0.13, 0.36, 0.12); TAMNI = (0.10, 0.11, 0.13); SIVI = (0.36, 0.38, 0.41); SMEDJI = (0.36, 0.16, 0.10)
ZID = (0.78, 0.76, 0.70); MREZA = (0.28, 0.30, 0.30); BIJELO = (0.85, 0.85, 0.82)

# parking i plato
poli_tlo(m, [px(262, 50), px(322, 50), px(318, 215), px(300, 300), px(205, 262), px(215, 225)], ASFALT, 0.10)
poli_tlo(m, [px(300, 120), px(420, 150), px(440, 245), px(330, 290), px(300, 250)], PLATO, 0.15)
for i in range(6):                                          # oznake parking mjesta
    a, b = px(236 + i * 9, 232), px(240 + i * 9, 262)
    kit.traka(m, [(a[0], -a[1], o.h_at(*a)), (b[0], -b[1], o.h_at(*b))], 0.12, 0.17, BIJELO, pratiteren=False)
for i in range(7):
    a, b = px(240, 70 + i * 17), px(262, 75 + i * 17)
    kit.traka(m, [(a[0], -a[1], o.h_at(*a)), (b[0], -b[1], o.h_at(*b))], 0.12, 0.17, BIJELO, pratiteren=False)
for (a, b, ang) in ((250, 240, -1.2), (275, 250, -1.2), (255, 90, 0.2), (268, 140, 0.2)):
    x, z = px(a, b); o.auto(m, x, z, ang, o.R.choice([(0.7, 0.7, 0.72), (0.05, 0.06, 0.08), (0.5, 0.06, 0.06), (0.12, 0.2, 0.4)]))

# ograđeni teren s umjetnom travom (34 x 24 m), betonski rub i nadstrešnica nad južnim dijelom
DUZ, SIR = 34.0, 24.0
poli_tlo(m, [kf(-1, -1), kf(DUZ + 1, -1), kf(DUZ + 1, SIR + 1), kf(-1, SIR + 1)], BETON, 0.12)
poli_tlo(m, [kf(0, 0), kf(DUZ, 0), kf(DUZ, SIR), kf(0, SIR)], TRAVA_V, 0.16)
for (u0, v0, u1, v1) in ((0, 0, DUZ, 0), (DUZ, 0, DUZ, SIR), (0, SIR, DUZ, SIR), (0, 0, 0, SIR)):
    a, b = kf(u0, v0), kf(u1, v1)
    kit.traka(m, [(a[0], -a[1], o.h_at(*a) + 0.02), (b[0], -b[1], o.h_at(*b) + 0.02)], 0.1, 0.18, BIJELO, pratiteren=False)
a, b = kf(DUZ / 2, 0), kf(DUZ / 2, SIR)
kit.traka(m, [(a[0], -a[1], o.h_at(*a)), (b[0], -b[1], o.h_at(*b))], 0.1, 0.18, BIJELO, pratiteren=False)
# visoka mrežasta ograda (4 m) oko terena, bijeli golovi na kratkim stranama
ob = [kf(-0.5, -0.5), kf(DUZ + 0.5, -0.5), kf(DUZ + 0.5, SIR + 0.5), kf(-0.5, SIR + 0.5)]
for p, q in zip(ob, ob[1:] + ob[:1]):
    n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 2.5))
    for i in range(n + 1):
        x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        m.kutija(x, -z, o.h_at(x, z), 0.1, 0.1, 4.0, 0.0, MREZA)
    for h in (1.0, 2.0, 3.0, 3.95):
        pe.greda(m, (p[0], -p[1], o.h_at(*p) + h), (q[0], -q[1], o.h_at(*q) + h), 0.04, 0.04, MREZA)
for u in (1.0, DUZ - 1.0):
    for dv in (-1.8, 1.8):
        x, z = kf(u, SIR / 2 + dv)
        m.kutija(x, -z, o.h_at(x, z), 0.1, 0.1, 2.0, 0.0, BIJELO)
    pe.greda(m, (*(lambda p: (p[0], -p[1]))(kf(u, SIR / 2 - 1.8)), o.h_at(*kf(u, SIR / 2 - 1.8)) + 2.0),
             (*(lambda p: (p[0], -p[1]))(kf(u, SIR / 2 + 1.8)), o.h_at(*kf(u, SIR / 2 + 1.8)) + 2.0), 0.08, 0.08, BIJELO)
# tamna nadstrešnica (mreža/krov) nad južnom trećinom
for u in np.linspace(1, DUZ - 1, 7):
    for v in (SIR * 0.62, SIR - 0.5):
        x, z = kf(u, v); m.kutija(x, -z, o.h_at(x, z), 0.25, 0.25, 5.2, 0.0, SIVI)
krov = [kf(0, SIR * 0.62), kf(DUZ, SIR * 0.62), kf(DUZ, SIR + 0.5), kf(0, SIR + 0.5)]
hz = o.h_at(*kf(DUZ / 2, SIR * 0.8))
q = [(x, -z, hz + (5.6 if i < 2 else 4.9)) for i, (x, z) in enumerate(krov)]
m.poly(q, TAMNI); m.poly(q[::-1], TAMNI)

# betonski teren (košarka / rukomet) sjeveroistočno, s tamnim zidom uz sjeverozapadnu stranu
poli_tlo(m, [px(352, 312), px(447, 343), px(423, 420), px(330, 385)], BEZ, 0.12)
a, b = px(352, 312), px(447, 343)
n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.6)
for i in range(n):
    x0, z0 = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
    kutija(m, x0, z0, o.h_at(x0, z0), 1.7, 0.3, 3.0, math.atan2(b[1] - a[1], b[0] - a[0]), (0.16, 0.17, 0.19))
for p, q_ in ((px(447, 343), px(423, 420)), (px(423, 420), px(330, 385))):
    for h in (1.0, 2.0, 2.9):
        pe.greda(m, (p[0], -p[1], o.h_at(*p) + h), (q_[0], -q_[1], o.h_at(*q_) + h), 0.04, 0.04, MREZA)
    for i in range(int(math.hypot(q_[0] - p[0], q_[1] - p[1]) / 3) + 1):
        f = i * 3 / max(1e-6, math.hypot(q_[0] - p[0], q_[1] - p[1])); f = min(f, 1)
        x, z = p[0] + (q_[0] - p[0]) * f, p[1] + (q_[1] - p[1]) * f
        m.kutija(x, -z, o.h_at(x, z), 0.1, 0.1, 3.0, 0.0, MREZA)

# tri drvene nadstrešnice sa stolovima (smeđi dvovodni krovovi)
for (cxp, czp, w, d) in ((353, 268, 8.0, 6.4), (345, 305, 6.4, 5.0), (319, 341, 5.0, 4.6)):
    x, z = px(cxp, czp); g = o.h_at(x, z); ang = UG
    for sx_, sz_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        u_ = sx_ * (w / 2 - 0.2); v_ = sz_ * (d / 2 - 0.2)
        m.kutija(x + u_ * math.cos(ang) - v_ * math.sin(ang), -(z + u_ * math.sin(ang) + v_ * math.cos(ang)), g, 0.2, 0.2, 2.5, 0.0, (0.40, 0.25, 0.12))
    kutija(m, x, z, g + 2.5, w + 0.8, d + 0.8, 0.3, ang, SMEDJI)
    kutija(m, x, z, g + 2.8, w - 0.6, d - 0.6, 0.45, ang, SMEDJI)
    kutija(m, x, z, g + 0.72, w - 1.6, 0.9, 0.09, ang, (0.42, 0.26, 0.12))
    kutija(m, x, z, g, w - 1.8, 0.14, 0.72, ang, (0.32, 0.20, 0.10))

# zgrada s dječijom igraonicom (sivi krov) i niži aneks
for (cxp, czp, w, d, h, boja_krova) in ((228, 384, 15.0, 13.4, 6.5, (0.34, 0.35, 0.38)), (220, 308, 6.4, 5.5, 4.4, (0.27, 0.29, 0.33))):
    x, z = px(cxp, czp); g = o.h_at(x, z) - 0.3
    kutija(m, x, z, g, w, d, h, UG, (0.84, 0.82, 0.76))
    kutija(m, x, z, g + h, w + 1.0, d + 1.0, 0.35, UG, boja_krova)
    kutija(m, x, z, g + h + 0.35, w - 1.2, d - 1.2, 0.9, UG, boja_krova)
    for e in np.arange(-w / 2 + 1.8, w / 2 - 1.0, 2.6):
        for s_ in (-1, 1):
            xx = x + e * math.cos(UG) - s_ * (d / 2) * math.sin(UG); zz = z + e * math.sin(UG) + s_ * (d / 2) * math.cos(UG)
            kutija(m, xx, zz, g + h - 2.6, 1.2, 0.16, 1.3, UG, (0.06, 0.10, 0.14))

m.objekat(o.kolekcija('Sport'), kit.mat_atribut('Hrustovo sport · boje', 0.85))

o.zauzmi([px(a, b) for a in range(190, 460, 30) for b in range(40, 430, 30)], 6.0)
selo.kuce(o)
selo.zelenilo(o, [[px(190, 40), px(330, 40), px(450, 430), px(190, 430)]])
o.zavrsi()
