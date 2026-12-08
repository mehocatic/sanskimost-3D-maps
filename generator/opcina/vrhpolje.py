"""Detaljno ostrvo: spomenik poginulim borcima i civilnim žrtvama u Vrhpolju, uz sportski centar.

blender -b --python-exit-code 1 --python generator/opcina/vrhpolje.py
Prema fotografiji i satelitu (Google Maps, 44.66958, 16.74835): stepenasti plato, niz tamnih ploča i visoka
sivo-bijela trouglasta stela (vrh nadolje) s izrezanim ljiljanom, jarboli sa zastavama; jugoistočno ograđeno
igralište s tribinama. PROCJENA: mjere stele i ploča, boje igrališta. Imena i natpisi se namjerno ne ispisuju.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

o = Ostrvo('vrhpolje', 67)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2, (o.zs[0] + o.zs[-1]) / 2


def rel(*p):
    return [(CX + a, CZ + b) for a, b in p]


PLATO = rel((-11, -1), (0.5, -9), (10, 3), (-0.5, 12))
IGRALISTE = rel((1, 14), (26, -7), (42, 27), (19, 46))
DJECIJE = rel((5, -10), (16, -15), (23, -4), (11, 1))
TLO = selo.ravnaj(o, CX + 12, CZ + 12, 38, 56)
o.teren(o.osnovne_boje())
o.putevi()
m = kit.Mreza('Spomenik')

# F = prema posjetiocu (jugozapad, prema putu), R_ = udesno
F = (-0.82, 0.57); RR = (F[1], -F[0])


def L(u, v, h):
    """u udesno, v prema posjetiocu, h iznad tla"""
    return (CX + RR[0] * u + F[0] * v, -(CZ + RR[1] * u + F[1] * v), TLO + h - o.ZR)


def blok(u, v, du, dv, h0, h1, boja):
    q = [(u - du / 2, v - dv / 2), (u + du / 2, v - dv / 2), (u + du / 2, v + dv / 2), (u - du / 2, v + dv / 2)]
    for a, b in zip(q, q[1:] + q[:1]):
        s = [L(*a, h0), L(*b, h0), L(*b, h1), L(*a, h1)]
        m.poly(s, boja); m.poly(s[::-1], boja)
    for h, tk in ((h1, q), (h0, q[::-1])):
        m.poly([L(*p, h) for p in tk], boja); m.poly([L(*p, h) for p in tk[::-1]], boja)


KAMEN, PLOCA, STELA = (0.56, 0.55, 0.52), (0.045, 0.045, 0.055), (0.66, 0.68, 0.70)
blok(0, 0, 13.5, 14.0, -0.5, 0.30, (0.48, 0.47, 0.44))
for k in range(5):                                        # stepenice sprijeda
    blok(0, 6.9 - 0.42 * k, 9.0 - 0.1 * k, 0.5, 0.3, 0.42 + 0.17 * k, KAMEN)
blok(0, -0.9, 11.0, 7.8, 0.3, 1.15, KAMEN)
# niz tamnih ploča sa svijetlim razmacima (imena se ne ispisuju)
for u in (-4.6, -3.1, -1.6, 1.6, 3.1, 4.6):
    blok(u, 0.5, 1.32, 0.35, 1.15, 2.55, PLOCA)
    blok(u, 0.5, 1.46, 0.45, 2.55, 2.68, KAMEN)
    for h in np.arange(1.32, 2.4, 0.13):
        blok(u - 0.1, 0.69, 0.9, 0.02, h, h + 0.03, (0.34, 0.34, 0.36))
# trouglasta stela s ljiljanom: pojasevi po visini, otvor izrezan
VRH, DNO, SIR = 8.8, 1.15, 5.6


def ljiljan(u, h):
    """True unutar izreza u obliku ljiljana, oko (0, 6.2)"""
    y = h - 6.2
    srednja = (u / 0.42) ** 2 + ((y - 0.45) / 1.15) ** 2 < 1
    bocne = any(((u - s * 0.78) / 0.42) ** 2 + ((y - 0.15) / 0.62) ** 2 < 1 and ((u - s * 0.55) / 0.3) ** 2 + ((y + 0.1) / 0.45) ** 2 >= 1 for s in (-1, 1))
    vez = abs(u) < 0.85 and -0.55 < y < -0.28
    dno = abs(u) < 0.2 + 0.6 * max(0.0, -y - 0.6) and -1.15 < y < -0.5
    return srednja or bocne or vez or dno


korak = 0.14
for h in np.arange(DNO, VRH, korak):
    pola = 0.35 + (SIR / 2 - 0.35) * (h - DNO) / (VRH - DNO)
    u = -pola
    while u < pola - 1e-6:
        du = min(0.14, pola - u)
        if not ljiljan(u + du / 2, h + korak / 2):
            blok(u + du / 2, -2.4, du + 0.005, 0.42, h, h + korak + 0.005, STELA if (u + du / 2) < pola * 0.35 else mijesaj(STELA, (0, 0, 0), 0.12))
        u += 0.14
for u in (-3.6, 3.6):
    blok(u, -2.4, 1.8, 0.6, 1.15, 2.4, PLOCA)
for u, boje in ((-6.2, ((0.03, 0.08, 0.35), (0.80, 0.62, 0.05))), (0.0, ((0.85, 0.85, 0.85), (0.10, 0.35, 0.12))), (6.2, ((0.03, 0.08, 0.35), (0.80, 0.62, 0.05)))):
    x, y, _ = L(u, -5.4, 0)
    selo.zastava(o, m, x, -y, TLO + 0.3, 8.0, boje)
m.objekat(o.kolekcija('Spomen'), kit.mat_atribut('Vrhpolje · spomenik', 0.55))

# --- igralište s ogradom i tribinama, dječije igralište --------------------------------------------------
g = kit.Mreza('Sportski centar')
pe.plato(o, g, IGRALISTE, (0.10, 0.26, 0.16), 0.12, 26)
pe.plato(o, g, DJECIJE, (0.42, 0.10, 0.07), 0.12, 12)
a, b, c, d = IGRALISTE


def uv(u, v):
    p = [a[i] + (b[i] - a[i]) * u for i in (0, 1)]; q = [d[i] + (c[i] - d[i]) * u for i in (0, 1)]
    return tuple(p[i] + (q[i] - p[i]) * v for i in (0, 1))


for p, q in (((0.05, 0.05), (0.95, 0.05)), ((0.95, 0.05), (0.95, 0.95)), ((0.95, 0.95), (0.05, 0.95)), ((0.05, 0.95), (0.05, 0.05)), ((0.5, 0.05), (0.5, 0.95))):
    kit.traka(g, [(x, -z, o.h_at(x, z)) for x, z in (uv(*p), uv(*q))], 0.14, 0.17, (0.85, 0.85, 0.82), pratiteren=False)
for p, q in zip(IGRALISTE, IGRALISTE[1:] + IGRALISTE[:1]):
    n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 2.5))
    for i in range(n + 1):
        x, z = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        g.kutija(x, -z, o.h_at(x, z), 0.1, 0.1, 3.6, 0.0, (0.30, 0.32, 0.30))
    for h in (1.2, 2.4, 3.55):
        pe.greda(g, (p[0], -p[1], o.h_at(*p) + h), (q[0], -q[1], o.h_at(*q) + h), 0.05, 0.05, (0.30, 0.32, 0.30))
# tribine uz jugozapadnu stranicu (od a prema d)
n_ = (-(d[1] - a[1]), d[0] - a[0]); L_ = math.hypot(*n_); n_ = (n_[0] / L_, n_[1] / L_)
if n_[0] > 0: n_ = (-n_[0], -n_[1])
for red in range(4):
    p = (a[0] + n_[0] * (1.0 + 0.8 * red), a[1] + n_[1] * (1.0 + 0.8 * red))
    q = (d[0] + n_[0] * (1.0 + 0.8 * red), d[1] + n_[1] * (1.0 + 0.8 * red))
    pe.greda(g, (p[0], -p[1], TLO - o.ZR), (q[0], -q[1], TLO - o.ZR), 0.8, 0.4 + 0.4 * red, (0.70, 0.69, 0.66) if red % 2 else (0.60, 0.59, 0.56))
g.objekat(o.kolekcija('Sport'), kit.mat_atribut('Vrhpolje · sport', 0.85))

o.zauzmi([(CX + a_, CZ + b_) for a_ in range(-10, 11, 2) for b_ in range(-10, 11, 2)], 1.5)
selo.kuce(o, [(CX, CZ, 14), (CX + 22, CZ + 20, 22)])
selo.zelenilo(o, [PLATO, IGRALISTE, DJECIJE, rel((-12, 12), (0, 8), (22, 48), (12, 52))])
o.zavrsi()
