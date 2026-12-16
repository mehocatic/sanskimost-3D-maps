"""Detaljno ostrvo: stadion "General Mehmed Alagić" (NK Rudar Kamengrad) uz R405 u Donjem Kamengradu.

blender -b --python-exit-code 1 --python generator/opcina/stadion.py
Položaji i mjere sa Google satelita; izgled prema Street View (R405, 11/2025) i fotografijama s utakmica;
ceste i voda iz OSM-a; kuće iz Microsoftovih tlocrta. Reflektori, semafor i reklame prema korisnikovom satelitskom snimku i
fotografijama RTV Sana. Roštilj od opeke je na procijenjenom mjestu.
"""
import math, os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, u_poligonu, udaljenost, zgusni, citaj, log, OVDJE

o = Ostrvo('stadion-rudara', 31)
R = o.R; X, Z = o.X, o.Z

# --- teren za igru: sredina, osa prema istoku-jugoistoku (u) i okomito prema tribinama (v) ---------------
C = (-5654.5, -2006.5)
U = (0.913, 0.408)
V = (-0.408, 0.913)
PD, PS = 51.0, 31.5                                          # pola dužine i širine igrališta


def uv(u, v):
    return C[0] + U[0] * u + V[0] * v, C[1] + U[1] * u + V[1] * v


def s1(a, b):                                                # piksel satelitskog snimka (zgrade, parking)
    return -5759.5 + 0.2118 * a, -2023.0 + 0.2118 * b


def s3(a, b):                                                # piksel snimka preko puta R405 (fabrika)
    return -5925.4 + 0.663 * a, -2024.2 + 0.663 * b


def s4(a, b):                                                # piksel snimka sjeverno od stadiona (njive)
    return -5660.5 + 0.664 * (a - 400), -2146.1 + 0.664 * (b - 286)


def s2(a, b):                                                # piksel krupnog snimka (ulaz, ulica i dvorišta)
    return -5625.0 + 0.332 * (a - 400), -1973.7 + 0.332 * (b - 286)


def ugao(dx, dz):
    return math.atan2(-dz, dx)


def maska(poli):
    m = np.zeros((o.ny, o.nx), bool)
    xs, zs = zip(*poli)
    for i, j in zip(*np.nonzero((X >= min(xs)) & (X <= max(xs)) & (Z >= min(zs)) & (Z <= max(zs)))):
        m[i, j] = u_poligonu(X[i, j], Z[i, j], poli)
    return m


OGRADA_S = [(-5692.0, -2062.5), (-5648.0, -2046.3), (-5587.5, -2018.0)]          # sjever
ZID_I = [(-5587.5, -2018.0), (-5592.5, -2008.0), (-5617.0, -1958.0), uv(52, 34)]  # istok: zid uz ulicu
OGRADA_J = [uv(52, 34), uv(-56, 34)]
OGRADA_Z = [uv(-56, 34), (-5692.0, -2062.5)]
STADION = OGRADA_S + ZID_I[1:] + [uv(-56, 34)]
PARKING = [uv(-33, 56), uv(55, 56), uv(56, 78), uv(56, 92), (-5652.0, -1896.0), (-5651.7, -1891.5), (-5656.7, -1887.9),
           (-5658.3, -1879.0), (-5680.0, -1882.0), (-5678.6, -1890.0), (-5678.0, -1896.8), (-5682.9, -1906.6), (-5687.4, -1916.1),
           s2(190, 430), s2(170, 350)]                          # šljunak do same R405 (korisnikove crte), bez trave na ulazu
SLJUNAK = PARKING
DVORISTE = [uv(-40, 34), uv(52, 34), uv(52, 56), uv(-33, 56), uv(-40, 45)]
FABRIKA = [s3(345, 245), s3(600, 262), s3(668, 405), s3(500, 375), s3(345, 355)]
GUSTIS = [(-5822, -2043), (-5772, -1997), (-5733, -1952), (-5700, -1922), (-5698, -1895), (-5822, -1903)]
LIVADA = [(-5766, -2073), (-5697, -2064), (-5724, -1998), (-5772, -2010)]

# --- reljef: stadion i parking su na jednoj ravni ----------------------------------------------------------
ravan = maska(STADION) | maska(PARKING) | maska(DVORISTE)
TLO = float(np.median(o.H[ravan]))
rub = [STADION + STADION[:1], PARKING + PARKING[:1], DVORISTE + DVORISTE[:1]]
d_rav = np.where(ravan, 0.0, np.minimum.reduce([udaljenost(X, Z, l) for l in rub]))
f = glatko((26.0 - d_rav) / 22.0)
o.H = o.H * (1 - f) + TLO * f

vode = [[tuple(p) for p in v['t'] if o.u_okviru(p[0], p[1], 0)] for v in o.pod['vode']]
vode = [(zgusni(v, 3.0)) for v in vode if len(v) > 1]
d_voda = np.full(X.shape, 1e9)
for v in vode: d_voda = np.minimum(d_voda, udaljenost(X, Z, v))
o.H = o.H - 1.5 * glatko((9.0 - d_voda) / 4.5)

# --- boje terena: njive u trakama, šljunak parkinga, gustiš -------------------------------------------------
col = o.osnovne_boje()
# Stara industrijska parcela zapadno od stadiona sadrži pogrešnu sivu površinu.
# Sačuvaj postojeće zelene dijelove i posebno modelirani prilaz stadionu.
PARCELA_RUDAR = [(-5826.6, -2339.4), (-5901.3, -2308.6), (-5921.8, -2285.6),
                 (-5945.4, -2256.7), (-5955.0, -2238.8), (-5964.6, -2122.7),
                 (-5974.5, -2022.1), (-5982.4, -1946.2), (-5907.4, -1927.4),
                 (-5814.8, -1908.2), (-5685.0, -1883.9), (-5681.5, -1889.6),
                 (-5682.8, -1897.9), (-5701.1, -1955.0), (-5747.0, -2031.6),
                 (-5816.3, -2122.1), (-5811.5, -2184.0)]
parcela = maska(PARCELA_RUDAR) & ~ravan
rgb = col[..., :3]
siva = (np.max(rgb, axis=2) - np.min(rgb, axis=2)) < 0.10
col[parcela & siva, :3] = (0.34, 0.50, 0.18)
traka_ = np.floor((X * 0.95 - Z * 0.31) / 21.0 + np.floor((X * 0.31 + Z * 0.95) / 150.0) * 7).astype(int)
paleta = np.array([(0.36, 0.50, 0.17), (0.43, 0.52, 0.20), (0.50, 0.45, 0.21), (0.30, 0.46, 0.15), (0.45, 0.34, 0.19), (0.37, 0.55, 0.21)])
njive = (o.C == 40) | ((o.C == 30) & (Z < -2075))
def zamuti(a, r=5, puta=3):
    for _ in range(puta):
        for os_ in (0, 1):
            a = sum(np.roll(a, k, os_) for k in range(-r, r + 1)) / (2 * r + 1)
    return a


col[..., :3] = np.where((o.C == 40)[..., None], (0.34, 0.54, 0.20), col[..., :3])
tezina = zamuti(njive.astype(float))
tezina[(X > -5815) & (X < -5390) & (Z < -2034)] *= 0.12
tezina = (tezina * glatko((d_rav - 6.0) / 30.0))[..., None]
col[..., :3] = col[..., :3] * (1 - tezina) + paleta[np.abs(traka_ * 2654435761 % 97) % len(paleta)] * tezina
col[ravan, :3] = (0.33, 0.49, 0.18)
col[maska(LIVADA), :3] = (0.37, 0.51, 0.19)
fabricko = maska(FABRIKA)
col[fabricko, :3] = (0.38, 0.37, 0.34)
col[d_voda < 5.0, :3] = (0.20, 0.22, 0.12)
o.teren(col)
log('ravan stadiona', round(TLO, 1))

kol = o.kolekcija('Stadion')
m = kit.Mreza('Stadion')
BIJELA, KREM = (0.80, 0.80, 0.77), (0.74, 0.68, 0.52)
BETON, BETON2 = (0.42, 0.41, 0.38), (0.30, 0.30, 0.28)
TEGET, ZELENA, TZELENA = (0.030, 0.040, 0.060), (0.015, 0.22, 0.065), (0.012, 0.090, 0.045)
CRNA, STUB, STAKLO = (0.018, 0.020, 0.022), (0.085, 0.13, 0.10), (0.05, 0.09, 0.12)
NATPISI = {}


def kvad(x, z, h0, sx, sy, visina, ang, boja):
    """kutija s dnom na visini h0 iznad ravni stadiona"""
    m.kutija(x, -z, TLO + h0 - o.ZR, sx, sy, visina, ang, boja)


def P(x, z, h):
    return o.P(x, z, TLO + h)


def plocha(tacke, boja, mreza=None):
    """vidljiva s obje strane"""
    mm = mreza or m
    mm.poly(tacke, boja); mm.poly(tacke[::-1], boja)


def stub(x, z, h0, visina, d, boja):
    kvad(x, z, h0, d, d, visina, 0.0, boja)


def greda(a, b, deb, boja):
    """tanka greda između dvije tačke (x, z, h)"""
    pa, pb = P(*a), P(*b)
    dx, dy, dz = (pb[i] - pa[i] for i in range(3))
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * deb / 2, dx / L * deb / 2
    plocha([(pa[0], pa[1], pa[2]), (pb[0], pb[1], pb[2]), (pb[0], pb[1], pb[2] + deb), (pa[0], pa[1], pa[2] + deb)], boja)
    plocha([(pa[0] - nx, pa[1] - ny, pa[2] + deb), (pa[0] + nx, pa[1] + ny, pa[2] + deb),
            (pb[0] + nx, pb[1] + ny, pb[2] + deb), (pb[0] - nx, pb[1] - ny, pb[2] + deb)], boja)


def tekst(sadrzaj, x, z, h, vel, ang, boja, sirina=None):
    """uspravan natpis; ang je smjer čitanja slijeva nadesno (u Blenderu), lice je desno od njega prema dolje"""
    c = bpy.data.curves.new(sadrzaj, 'FONT')
    c.body = sadrzaj; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = vel; c.offset = vel * 0.022
    ime = 'Natpis %.2f %.2f %.2f' % boja
    if ime not in NATPISI: NATPISI[ime] = kit.mat_boja(ime, boja, 0.7)
    c.materials.append(NATPISI[ime])
    ob = bpy.data.objects.new(sadrzaj, c); kol.objects.link(ob)
    ob.location = P(x, z, h); ob.rotation_euler = (math.pi / 2, 0.0, ang)
    bpy.context.view_layer.update()
    if sirina and ob.dimensions.x > sirina: ob.scale.x = sirina / ob.dimensions.x
    return ob


class Okvir:
    """pravougaonik zgrade paralelan s igralištem: u duž terena, v prema parkingu"""
    def __init__(s, u0, u1, v0, v1):
        s.c = uv((u0 + u1) / 2, (v0 + v1) / 2)
        L = math.hypot(*U); s.e = (U[0] / L, U[1] / L); s.n = (-s.e[1], s.e[0])
        s.L, s.D = u1 - u0, v1 - v0
        s.ang = ugao(*s.e)

    def xz(s, a, b):
        return s.c[0] + s.e[0] * a + s.n[0] * b, s.c[1] + s.e[1] * a + s.n[1] * b

    def kutija(s, a, b, h0, du, dv, visina, boja):
        kvad(*s.xz(a, b), h0, du, dv, visina, s.ang, boja)

    def tacka(s, a, b, h):
        return P(*s.xz(a, b), h)

    def natpis(s, sadrzaj, a, b, h, vel, boja, sjever=False, sirina=None):
        x, z = s.xz(a, b)
        return tekst(sadrzaj, x, z, h, vel, s.ang + (math.pi if sjever else 0.0), boja, sirina)


# --- tribine: stepenasta sjedišta pod limenim krovom na čeličnim stubovima ------------------------------------
def tribina(t, h_naprijed, h_nazad, redova, boja_krova):
    L, D = t.L, t.D
    t.kutija(0, 0, -0.4, L, D, 0.55, BETON2)
    sirina_reda = (D - 1.4) / redova
    for i in range(redova):
        b = -D / 2 + 0.9 + sirina_reda * (i + 0.5)
        v = 0.45 + 0.40 * i
        t.kutija(0, b, 0.1, L - 0.5, sirina_reda + 0.02, v, BETON)
        t.kutija(0, b - sirina_reda * 0.18, 0.1 + v, L - 0.8, sirina_reda * 0.38, 0.10, TZELENA if i % 2 else (0.02, 0.15, 0.06))
    # zadnji i bočni zidovi od tamnog rebrastog lima
    t.kutija(0, D / 2, 0.0, L, 0.18, h_nazad, TEGET)
    for a in np.arange(-L / 2 + 0.4, L / 2 - 0.2, 0.8):
        t.kutija(a, D / 2, 0.0, 0.10, 0.28, h_nazad - 0.05, (0.050, 0.065, 0.095))
    for a in (-L / 2, L / 2):
        hs = h_naprijed + (h_nazad - h_naprijed) * 0.5
        plocha([t.tacka(a, -D * 0.05, 0.0), t.tacka(a, D / 2, 0.0), t.tacka(a, D / 2, h_nazad), t.tacka(a, -D * 0.05, hs)], TEGET)
    n = max(2, int(round(L / 5.0)))
    for i in range(n + 1):
        a = -L / 2 + 0.15 + (L - 0.3) * i / n
        stub(*t.xz(a, -D / 2 + 0.15), 0.0, h_naprijed, 0.16, STUB)
        greda((*t.xz(a, -D / 2 - 0.3), h_naprijed - 0.12), (*t.xz(a, D / 2), h_nazad - 0.12), 0.12, STUB)
    # krov: gore sivosmeđi lim, odozdo zelen; blago pada prema nazad
    a0, a1, b0, b1 = -L / 2 - 0.35, L / 2 + 0.35, -D / 2 - 0.55, D / 2 + 0.35
    m.poly([t.tacka(a0, b0, h_naprijed + 0.1), t.tacka(a0, b1, h_nazad + 0.1), t.tacka(a1, b1, h_nazad + 0.1), t.tacka(a1, b0, h_naprijed + 0.1)], boja_krova)
    m.poly([t.tacka(a0, b0, h_naprijed), t.tacka(a1, b0, h_naprijed), t.tacka(a1, b1, h_nazad), t.tacka(a0, b1, h_nazad)], TZELENA)
    for a in np.arange(a0 + 0.5, a1, 1.1):
        greda((*t.xz(a, b0), h_naprijed + 0.1), (*t.xz(a, b1), h_nazad + 0.1), 0.07, tuple(c * 0.75 for c in boja_krova))
    t.kutija(0, b0, h_naprijed - 0.22, a1 - a0, 0.10, 0.34, CRNA)
    t.kutija(0, -D / 2 - 0.15, 0.1, L, 0.08, 1.0, BIJELA)
    t.kutija(0, -D / 2 - 0.2, 0.55, L - 0.6, 0.06, 0.4, TZELENA)


glavna = Okvir(7.8, 28.3, 36.2, 42.5)
tribina(glavna, 5.6, 4.6, 6, (0.28, 0.24, 0.19))
mala = Okvir(-13.4, -5.0, 36.2, 42.5)              # čelo u istoj liniji s velikom
tribina(mala, 5.4, 4.5, 6, (0.10, 0.10, 0.11))
# tabla na vrhu male tribine
mala.kutija(0, -mala.D / 2 - 0.55, 5.55, mala.L + 0.5, 0.16, 1.25, BIJELA)
mala.natpis('NK "RUDAR" KAMENGRAD', 0, -mala.D / 2 - 0.68, 6.17, 0.85, ZELENA, True, mala.L - 0.2)


def prozori(t, b, niz, h0, w, h, okvir_=None):
    """prozori na sjevernoj (b < 0) ili južnoj strani"""
    s = -1 if b < 0 else 1
    for a in niz:
        if okvir_: t.kutija(a, b + s * 0.02, h0 - 0.08, w + 0.18, 0.10, h + 0.16, okvir_)
        t.kutija(a, b + s * 0.07, h0, w, 0.10, h, STAKLO)


def ravni_krov(t, h_sj, h_ju, boja, prepust=0.35, a0=None, a1=None, b0=None, b1=None):
    a0 = -t.L / 2 - prepust if a0 is None else a0; a1 = t.L / 2 + prepust if a1 is None else a1
    b0 = -t.D / 2 - prepust if b0 is None else b0; b1 = t.D / 2 + prepust if b1 is None else b1
    gore = [t.tacka(a0, b0, h_sj), t.tacka(a0, b1, h_ju), t.tacka(a1, b1, h_ju), t.tacka(a1, b0, h_sj)]
    dole = [(x, y, z - 0.18) for x, y, z in gore]
    m.poly(gore, boja); m.poly(dole[::-1], BIJELA)
    for i in range(4):
        plocha([dole[i], dole[(i + 1) % 4], gore[(i + 1) % 4], gore[i]], tuple(c * 0.6 for c in boja))
    for a in np.arange(a0 + 0.6, a1, 1.2):
        greda((*t.xz(a, b0), h_sj), (*t.xz(a, b1), h_ju), 0.06, tuple(c * 0.8 for c in boja))


# --- zgrada iza glavne tribine: bijeli zidovi, smeđi vijenac, dvoja zeleno-crna vrata i ulaz kluba -----------
t = Okvir(6.3, 28.3, 42.6, 53.8)
bs = t.D / 2
t.kutija(0, 0.1, -0.4, t.L, t.D - 0.2, 3.7, BIJELA)
t.kutija(0, bs, 2.75, t.L + 0.05, 0.10, 0.55, (0.28, 0.14, 0.07))
for a in (-3.8, 2.6):
    t.kutija(a, bs + 0.06, 0.0, 3.2, 0.10, 2.65, ZELENA)
    plocha([t.tacka(a - 1.6, bs + 0.13, 0.0), t.tacka(a + 1.6, bs + 0.13, 0.0), t.tacka(a + 1.6, bs + 0.13, 2.65)], CRNA)
prozori(t, bs, (-8.6,), 1.3, 1.5, 1.2, (0.25, 0.25, 0.25))
t.kutija(t.L / 2 - 2.9, bs + 0.15, -0.1, 5.6, 0.30, 3.35, TZELENA)
t.kutija(t.L / 2 - 4.5, bs + 0.34, 0.0, 2.3, 0.06, 3.1, (0.045, 0.050, 0.055))
for a, boja in ((-4.9, (0.75, 0.55, 0.02)), (-4.1, (0.03, 0.20, 0.55))):          # naslikani igrači
    t.kutija(t.L / 2 + a, bs + 0.40, 0.7, 0.38, 0.04, 1.2, boja)
    t.kutija(t.L / 2 + a, bs + 0.40, 1.95, 0.30, 0.04, 0.30, (0.55, 0.32, 0.20))
t.kutija(t.L / 2 - 1.8, bs + 0.34, 1.0, 2.7, 0.06, 1.7, BIJELA)
t.natpis('SPORTSKI CENTAR', t.L / 2 - 1.8, bs + 0.40, 2.35, 0.30, CRNA, False, 2.4)
t.natpis('NK RUDAR', t.L / 2 - 1.8, bs + 0.40, 1.55, 0.62, ZELENA, False, 2.5)
ravni_krov(t, 3.85, 3.45, (0.62, 0.63, 0.62), b1=bs + 1.0)

# --- svlačionice: zeleno-crne uspravne pruge sa svih strana, zelenkasti krov, prema parkingu niži dio ----------
t = Okvir(-12.6, 5.6, 42.9, 49.6)
t.kutija(0, 0, -0.4, t.L, t.D, 3.5, CRNA)
PRUGA = (0.012, 0.25, 0.060)
n = 16
for i in range(0, n, 2):                                       # pruge na strani prema terenu
    w = t.L / n
    for b in (-t.D / 2 - 0.03, ):
        t.kutija(-t.L / 2 + w * (i + 0.5), b, -0.4, w, 0.08, 3.45, PRUGA)
for a in (-t.L / 2 - 0.03, t.L / 2 + 0.03):                    # i na bočnim stranama
    for i in range(0, 6, 2):
        w = t.D / 6
        t.kutija(a, -t.D / 2 + w * (i + 0.5), -0.4, 0.08, w, 3.45, PRUGA)
for a, w, h0, h, ram in ((-6.8, 0.8, 1.55, 1.2, CRNA), (-3.4, 1.2, 2.0, 0.8, BIJELA), (1.0, 1.7, 2.0, 0.75, CRNA),
                         (4.6, 1.2, 2.0, 0.8, BIJELA), (7.6, 0.9, 1.5, 1.3, CRNA)):
    t.kutija(a, -t.D / 2 - 0.08, h0 - 0.08, w + 0.18, 0.08, h + 0.16, ram)
    t.kutija(a, -t.D / 2 - 0.13, h0, w, 0.06, h, (0.45, 0.50, 0.52))
t.kutija(-1.2, -t.D / 2 - 0.1, 0.0, 1.15, 0.08, 2.35, BIJELA)    # vrata toaleta
t.kutija(-1.2, -t.D / 2 - 0.15, 1.55, 0.3, 0.03, 0.3, (0.02, 0.08, 0.40))
t.kutija(0, -t.D / 2 - 0.38, 3.2, t.L + 0.5, 0.14, 0.16, (0.09, 0.05, 0.035))   # oluk
t.kutija(0, t.D / 2 + 2.0, -0.4, t.L - 0.6, 4.0, 3.0, CRNA)      # niži dio prema parkingu, isto u prugama
w = (t.L - 0.6) / n
for i in range(0, n, 2):
    t.kutija(-(t.L - 0.6) / 2 + w * (i + 0.5), t.D / 2 + 4.03, -0.4, w, 0.08, 2.98, PRUGA)
for a in (-(t.L - 0.6) / 2 - 0.03, (t.L - 0.6) / 2 + 0.03):
    for i in range(0, 4, 2):
        t.kutija(a, t.D / 2 + i + 0.5, -0.4, 0.08, 1.0, 2.98, PRUGA)
for a in (-5.6, 0.0, 5.6):
    t.kutija(a, t.D / 2 + 4.1, 1.35, 1.5, 0.08, 0.96, BIJELA)
    t.kutija(a, t.D / 2 + 4.15, 1.43, 1.32, 0.06, 0.8, (0.45, 0.50, 0.52))
ravni_krov(t, 3.55, 3.15, (0.06, 0.24, 0.17))
ravni_krov(t, 2.95, 2.65, (0.68, 0.64, 0.48), 0.2, b0=t.D / 2 + 0.1, b1=t.D / 2 + 4.3)

# --- klupski objekat: crno-sivi sa zelenim okvirom i velikim staklima; prema parkingu zelena stijena s grbom ----
t = Okvir(35.3, 46.0, 43.4, 54.2)
t.kutija(0, 0, -0.4, t.L, t.D, 3.8, (0.040, 0.045, 0.050))
for a in (-t.L / 2, -t.L / 6, t.L / 6, t.L / 2):
    t.kutija(a, -t.D / 2, 0.0, 0.22, 0.25, 3.4, ZELENA)
t.kutija(0, -t.D / 2, 3.15, t.L + 0.1, 0.3, 0.28, ZELENA)
for a in (-t.L / 3, 0.0, t.L / 3):
    t.kutija(a, -t.D / 2 - 0.06, 0.55, t.L / 3 - 0.7, 0.08, 2.3, BIJELA)
    for da in (-0.62, 0.62):
        t.kutija(a + da, -t.D / 2 - 0.12, 0.8, 1.0, 0.04, 1.85, (0.09, 0.15, 0.19))
t.kutija(0, t.D / 2 + 0.05, 0.0, t.L, 0.14, 3.3, TZELENA)
for a in np.arange(-t.L / 2, t.L / 2 + 0.1, t.L / 4):
    t.kutija(a, t.D / 2 + 0.1, 0.0, 0.16, 0.16, 3.45, ZELENA)
grb = [t.tacka(-t.L / 2 + 1.8 + 1.0 * math.cos(math.tau * i / 20), t.D / 2 + 0.2, 1.75 + 1.0 * math.sin(math.tau * i / 20)) for i in range(20)]
plocha(grb, BIJELA)
grb = [t.tacka(-t.L / 2 + 1.8 + 0.62 * math.cos(math.tau * i / 16), t.D / 2 + 0.23, 1.75 + 0.62 * math.sin(math.tau * i / 16)) for i in range(16)]
plocha(grb, ZELENA)
t.natpis('NK RUDAR KAMENGRAD', 1.3, t.D / 2 + 0.2, 2.2, 0.75, BIJELA, False, t.L - 4.2)
t.natpis('GENERAL MEHMED ALAGIĆ', 1.3, t.D / 2 + 0.2, 1.2, 0.55, BIJELA, False, t.L - 4.2)
for a in (-t.L / 2 - 0.03, t.L / 2 + 0.03):
    for b in (-2.2, 1.8):
        t.kutija(a, b, 1.1, 0.10, 1.6, 1.4, STAKLO)
ravni_krov(t, 3.75, 3.55, (0.55, 0.57, 0.58), 0.25)
t.kutija(0.2, -t.D / 4, 3.7, t.L - 2.0, t.D / 2.6, 0.25, (0.07, 0.07, 0.08))

# roštilj od opeke s dimnjakom
x, z = s1(318, 262)
OPEKA = (0.42, 0.12, 0.05)
kvad(x, z, -0.1, 2.6, 1.5, 1.1, glavna.ang, OPEKA)
kvad(x, z, 1.0, 2.8, 1.7, 0.12, glavna.ang, BETON)
for da in (-1.05, 1.05):
    kvad(x + da * glavna.e[0], z + da * glavna.e[1], 1.1, 0.4, 1.4, 1.0, glavna.ang, OPEKA)
kvad(x, z, 2.1, 2.5, 1.4, 0.45, glavna.ang, OPEKA)
kvad(x, z, 2.55, 0.8, 0.8, 1.5, glavna.ang, OPEKA)

# --- šljunčani parking i beton oko objekata: ravne plohe sa zrnastim materijalom --------------------------------
def mat_sljunak(ime, boje, krupno=0.11, sitno=0.9):
    """boje se miješaju po šumu: krupne mrlje i sitno zrno"""
    mat = kit.mat_boja(ime, boje[1], 0.95)
    nt = mat.node_tree; b = nt.nodes.get('Principled BSDF')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    zbir = nt.nodes.new('ShaderNodeMath'); zbir.operation = 'ADD'
    for mjera, tezina, ulaz in ((krupno, 0.75, 0), (sitno, 0.25, 1)):
        sum_ = nt.nodes.new('ShaderNodeTexNoise'); sum_.inputs['Scale'].default_value = mjera; sum_.inputs['Detail'].default_value = 3.0
        puta = nt.nodes.new('ShaderNodeMath'); puta.operation = 'MULTIPLY'; puta.inputs[1].default_value = tezina
        nt.links.new(geo.outputs['Position'], sum_.inputs['Vector']); nt.links.new(sum_.outputs['Fac'], puta.inputs[0])
        nt.links.new(puta.outputs[0], zbir.inputs[ulaz])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.40; cr.elements[0].color = (*boje[0], 1)
    cr.elements[1].position = 0.60; cr.elements[1].color = (*boje[2], 1)
    cr.elements.new(0.50).color = (*boje[1], 1)
    nt.links.new(zbir.outputs[0], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return mat


for ime, poli, h, boje in (('Šljunak', SLJUNAK, 0.03, ((0.33, 0.31, 0.22), (0.42, 0.38, 0.28), (0.49, 0.45, 0.34))),
                           ('Beton', DVORISTE, 0.05, ((0.35, 0.33, 0.28), (0.39, 0.37, 0.30), (0.43, 0.41, 0.34)))):
    pl = kit.Mreza(ime)
    plocha([P(x, z, h) for x, z in poli], boje[1], pl)
    pl.objekat(kol, mat_sljunak(ime, boje, 0.07))


# izvoženi kolotrazi od ulice do ulaza
for pomak in (-0.9, 0.9):
    g = zgusni([uv(56.5, 84 + pomak), uv(46, 76 + pomak), uv(36, 68 + pomak), uv(32 + pomak, 61), uv(31.9 + pomak, 54.5)], 2.0)
    for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
        L = math.dist((ax, az), (bx, bz)) or 1.0; nx_, nz_ = -(bz - az) / L * 0.35, (bx - ax) / L * 0.35
        plocha([P(ax + nx_, az + nz_, 0.045), P(bx + nx_, bz + nz_, 0.045), P(bx - nx_, bz - nz_, 0.045), P(ax - nx_, az - nz_, 0.045)], (0.37, 0.33, 0.24))


# --- ograde ----------------------------------------------------------------------------------------------
def ograda(linija, visina=1.15, razmak=2.5, boja=(0.55, 0.55, 0.52), mreza=False):
    g = zgusni(linija, razmak)
    for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
        stub(ax, az, -0.2, visina + 0.2, 0.11, boja)
        for h in ((visina - 0.08,) if not mreza else (visina - 0.08, visina * 0.55, 0.2)):
            greda((ax, az, h), (bx, bz, h), 0.08, boja)
    stub(*g[-1], -0.2, visina + 0.2, 0.11, boja)


ograda(OGRADA_S, 1.5, mreza=True)
ograda(OGRADA_Z, 1.5, mreza=True)
ograda([uv(52, 34), uv(24, 34)], 1.2, boja=BIJELA)
ograda([uv(24, 34), uv(-56, 34)], 1.2, boja=BIJELA)
# istočni zid od blokova uz ulicu, sa stubovima i lučnim portalom
g = zgusni(ZID_I, 3.0)
for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
    L = math.hypot(bx - ax, bz - az); a = ugao(bx - ax, bz - az)
    kvad((ax + bx) / 2, (az + bz) / 2, -0.3, L + 0.05, 0.28, 1.55, a, (0.46, 0.43, 0.36))
    kvad((ax + bx) / 2, (az + bz) / 2, 1.25, L + 0.05, 0.36, 0.1, a, BETON)
    kvad(ax, az, -0.3, 0.42, 0.42, 1.85, a, BETON)
(ax, az), (bx, bz) = ZID_I[1], ZID_I[2]
a = ugao(bx - ax, bz - az); e = ((bx - ax) / math.hypot(bx - ax, bz - az), (bz - az) / math.hypot(bx - ax, bz - az))
px, pz = ax + (bx - ax) * 0.33, az + (bz - az) * 0.33
for s_ in (-1.3, 1.3):
    kvad(px + e[0] * s_, pz + e[1] * s_, -0.3, 0.6, 0.6, 2.8, a, (0.55, 0.50, 0.40))
for i in range(8):
    p0, p1 = (math.pi * (i + k) / 8 for k in (0, 1))
    greda((px - e[0] * 1.3 * math.cos(p0), pz - e[1] * 1.3 * math.cos(p0), 2.4 + 0.9 * math.sin(p0)),
          (px - e[0] * 1.3 * math.cos(p1), pz - e[1] * 1.3 * math.cos(p1), 2.4 + 0.9 * math.sin(p1)), 0.3, (0.55, 0.50, 0.40))


def lovna_mreza(a, b, visina=7.0):
    """visoka mreža za lopte iza gola"""
    g = zgusni([a, b], 5.0)
    for x, z in g: stub(x, z, -0.2, visina + 0.2, 0.17, STUB)
    for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
        for h in np.arange(2.0, visina + 0.1, 1.0):
            greda((ax, az, h), (bx, bz, h), 0.035, (0.16, 0.20, 0.18))
        for k in range(1, 5):
            stub(ax + (bx - ax) * k / 5, az + (bz - az) * k / 5, 1.5, visina - 1.5, 0.03, (0.16, 0.20, 0.18))


lovna_mreza(uv(53.3, -24), uv(53.3, 24))

# --- ulaz između tribinske zgrade i klupskog objekta: stubovi i otvorena dvokrilna kapija -----------------------
ograda([uv(28.3, 53.8), uv(29.8, 53.8)], 1.7, 0.4, BIJELA, True)
ograda([uv(34.0, 53.8), uv(35.3, 53.8)], 1.7, 0.4, BIJELA, True)
for u_, kraj in ((29.8, 30.5), (34.0, 33.3)):
    kvad(*uv(u_, 53.8), -0.2, 0.34, 0.34, 2.8, glavna.ang, ZELENA)
    kvad(*uv(u_, 53.8), 2.6, 0.46, 0.46, 0.16, glavna.ang, BIJELA)
    ograda([uv(u_, 53.6), uv(kraj, 51.7)], 1.7, 0.3, BIJELA, True)
# bijela metalna ograda od klupskog objekta do ulice i dalje uz nju do ograde igrališta
ograda([uv(46.0, 53.8), uv(55.0, 53.8), uv(55.0, 36.0), uv(52, 34)], 1.5, 1.2, BIJELA, True)
ograda([uv(-12.8, 53.6), uv(-33, 55.5), uv(-40, 45), uv(-40, 34)], 1.4, 2.5, (0.40, 0.40, 0.38), True)

# --- klupe za rezervne igrače na sjevernoj strani -----------------------------------------------------------
for u_ in (-9.0, 9.0):
    ang_u = ugao(*U)
    kvad(*uv(u_, -36.4), -0.1, 5.4, 0.16, 2.0, ang_u, TEGET)
    for s_ in (-2.7, 2.7):
        kvad(*uv(u_ + s_, -35.7), -0.1, 0.16, 1.5, 2.0, ang_u, TEGET)
    plocha([P(*uv(u_ - 2.9, -36.6), 1.9), P(*uv(u_ + 2.9, -36.6), 1.9), P(*uv(u_ + 2.9, -34.5), 2.2), P(*uv(u_ - 2.9, -34.5), 2.2)], CRNA)
    kvad(*uv(u_, -35.9), 0.0, 5.0, 0.45, 0.45, ang_u, ZELENA)

# --- semafor na sredini sjeverne strane, između klupa ----------------------------------------------------------
ang_u = ugao(*U)
SEM = uv(0.0, -37.4)
kvad(*SEM, -0.2, 0.9, 0.9, 0.35, ang_u, BETON)
kvad(*SEM, 0.0, 0.5, 0.5, 4.2, ang_u, CRNA)
kvad(*SEM, 4.0, 6.0, 0.35, 3.3, ang_u, CRNA)
for s_ in (-1, 1):
    kvad(*uv(0.0, -37.4 + s_ * 0.19), 4.15, 5.7, 0.04, 3.0, ang_u, (0.12, 0.12, 0.125))


def na_ogradi(u_):
    """tačka na sjevernoj ogradi (malo prema terenu) za položaj u duž igrališta"""
    g = [((p[0] - C[0]) * U[0] + (p[1] - C[1]) * U[1], (p[0] - C[0]) * V[0] + (p[1] - C[1]) * V[1]) for p in OGRADA_S]
    return uv(u_, float(np.interp(u_, [a for a, _ in g], [b for _, b in g])) + 0.3)


# reklamne table sponzora uz sjevernu ogradu, licem prema terenu
REKLAME = [('', BIJELA, CRNA), ('NK RUDAR', ZELENA, BIJELA), ('MONTAŽA PERŠIĆ', BIJELA, (0.45, 0.02, 0.02)), ('ES MONTAGE', CRNA, BIJELA),
           ('RESTORAN EMIR', BIJELA, TZELENA), ('', BIJELA, CRNA), ('"WOOD TEAM"', CRNA, BIJELA)]
for i in range(22):
    u0_ = -29.0 + i * 2.65
    a, b = na_ogradi(u0_), na_ogradi(u0_ + 2.5)
    x, z, ang_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ugao(b[0] - a[0], b[1] - a[1])
    sadrzaj, pozadina, slova = REKLAME[i % len(REKLAME)]
    kvad(x, z, 0.15, 2.5, 0.08, 1.45, ang_, pozadina)
    if sadrzaj:
        nx_, nz_ = V[0] * 0.07, V[1] * 0.07
        tekst(sadrzaj, x + nx_, z + nz_, 0.9, 0.45, ang_, slova, 2.3)

# --- četiri stuba reflektora uz igralište (položaji s korisnikovog snimka) -----------------------------------
POCINC = (0.36, 0.37, 0.38)
for fx, fz in ((-5671.8, -2055.1), (-5603.6, -2022.0), (-5704.6, -1991.5), (-5637.4, -1956.4)):
    u_ = (fx - C[0]) * U[0] + (fz - C[1]) * U[1]
    cilj = uv(u_ * 0.45, 0.0)
    dx, dz = cilj[0] - fx, cilj[1] - fz; d = math.hypot(dx, dz)
    n_ = (dx / d, dz / d); e_ = (-n_[1], n_[0]); a_ = ugao(*e_)
    kvad(fx, fz, -0.2, 1.2, 1.2, 0.55, a_, BETON)
    for h0, h1, deb in ((0.3, 7.0, 0.55), (7.0, 13.0, 0.44), (13.0, 19.0, 0.34)):
        kvad(fx, fz, h0, deb, deb, h1 - h0, a_, POCINC)
    for red, h in enumerate((18.2, 19.3)):
        kvad(fx + n_[0] * 0.25, fz + n_[1] * 0.25, h, 3.4, 0.16, 0.16, a_, POCINC)
        for k_ in (-1.35, -0.45, 0.45, 1.35):
            lx, lz = fx + e_[0] * k_ + n_[0] * 0.45, fz + e_[1] * k_ + n_[1] * 0.45
            kvad(lx, lz, h + 0.1, 0.72, 0.36, 0.62, a_, (0.07, 0.075, 0.08))
            kvad(lx + n_[0] * 0.2, lz + n_[1] * 0.2, h + 0.17, 0.60, 0.05, 0.48, a_, (0.82, 0.84, 0.80))
            # oznaka lampe za noć (blender/noc.py): nema geometrije, pa dnevni izgled ostaje isti
            e_o = bpy.data.objects.new('Reflektor lampa', None); e_o.location = (lx + n_[0] * 0.23, -(lz + n_[1] * 0.23), TLO + h + 0.41 - o.ZR)
            e_o['n'] = (n_[0], -n_[1]); e_o['e'] = (e_[0], -e_[1]); e_o['stub'] = (fx, -fz)
            e_o['cilj'] = (cilj[0], -cilj[1], TLO + 0.07 - o.ZR); kol.objects.link(e_o)

# --- igralište: trake košene trave, izlizana mjesta, linije, golovi i zastavice ----------------------------------
trava = kit.Mreza('Igralište')
n = 18
for i in range(n):
    a0, a1 = -PD - 2.0 + (2 * PD + 4.0) * i / n, -PD - 2.0 + (2 * PD + 4.0) * (i + 1) / n
    for j in range(10):
        b0, b1 = -PS - 1.8 + (2 * PS + 3.6) * j / 10, -PS - 1.8 + (2 * PS + 3.6) * (j + 1) / 10
        t_ = R.uniform(-0.012, 0.012)
        boja = (0.27 + t_, 0.49 + t_, 0.13) if i % 2 else (0.31 + t_, 0.53 + t_, 0.15)
        trava.poly([P(*uv(a, b), 0.07) for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))], boja)
trava.objekat(kol, bpy.data.materials['Teren · pokrivač'])


def mrlja(u_, v_, ru, rv, boja, h):
    pts = []
    for i in range(18):
        k = 1.0 + R.uniform(-0.25, 0.2)
        pts.append(P(*uv(u_ + ru * k * math.cos(math.tau * i / 18), v_ + rv * k * math.sin(math.tau * i / 18)), h))
    plocha(pts, boja)


for u_ in (-PD + 3.2, PD - 3.2):
    mrlja(u_, 0, 2.8, 4.6, (0.30, 0.31, 0.12), 0.085)
    mrlja(u_ + (1.4 if u_ < 0 else -1.4), 0, 1.0, 2.4, (0.33, 0.26, 0.13), 0.095)

LINIJA = (0.74, 0.76, 0.68)


def crta(tacke, w=0.22):
    for (au, av), (bu, bv) in zip(tacke[:-1], tacke[1:]):
        du, dv = bu - au, bv - av; L = math.hypot(du, dv) or 1.0; nu, nv = -dv / L * w / 2, du / L * w / 2
        plocha([P(*uv(au + nu, av + nv), 0.115), P(*uv(bu + nu, bv + nv), 0.115), P(*uv(bu - nu, bv - nv), 0.115), P(*uv(au - nu, av - nv), 0.115)], LINIJA)


def luk(u_, v_, r, a0, a1, n=24):
    crta([(u_ + r * math.cos(a0 + (a1 - a0) * i / n), v_ + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)])


crta([(-PD, -PS), (PD, -PS), (PD, PS), (-PD, PS), (-PD, -PS)])
crta([(0, -PS), (0, PS)])
luk(0, 0, 9.15, 0, math.tau, 48)
mrlja(0, 0, 0.3, 0.3, LINIJA, 0.12)
for s_ in (-1, 1):
    g0 = s_ * PD
    for dub, pola in ((16.5, 20.16), (5.5, 9.16)):
        crta([(g0, -pola), (g0 - s_ * dub, -pola), (g0 - s_ * dub, pola), (g0, pola)])
    mrlja(g0 - s_ * 11.0, 0, 0.3, 0.3, LINIJA, 0.12)
    fi = math.acos(5.5 / 9.15)
    sred = math.pi if s_ > 0 else 0.0
    luk(g0 - s_ * 11.0, 0, 9.15, sred - fi, sred + fi, 14)
    for k in (-1, 1):
        luk(g0, k * PS, 1.0, math.atan2(-k, -s_) - math.pi / 4, math.atan2(-k, -s_) + math.pi / 4, 6)
        stub(*uv(g0, k * PS), 0.0, 1.6, 0.07, BIJELA)
        plocha([P(*uv(g0, k * PS), 1.6), P(*uv(g0, k * PS), 1.15), P(*uv(g0 - s_ * 0.55, k * PS), 1.38)], (0.75, 0.55, 0.02))
    # gol s mrežom
    for k in (-3.66, 3.66):
        stub(*uv(g0, k), 0.0, 2.44, 0.2, BIJELA)
        greda((*uv(g0, k), 2.38), (*uv(g0 + s_ * 1.2, k), 2.2), 0.08, BIJELA)
        greda((*uv(g0 + s_ * 1.2, k), 2.2), (*uv(g0 + s_ * 2.1, k), 0.05), 0.08, BIJELA)
        greda((*uv(g0, k), 0.05), (*uv(g0 + s_ * 2.1, k), 0.05), 0.08, BIJELA)
    greda((*uv(g0, -3.66), 2.4), (*uv(g0, 3.66), 2.4), 0.2, BIJELA)
    for k in np.arange(-3.66, 3.7, 0.52):
        greda((*uv(g0 + s_ * 1.2, k), 2.2), (*uv(g0 + s_ * 2.1, k), 0.05), 0.035, (0.62, 0.63, 0.62))
        greda((*uv(g0, k), 2.4), (*uv(g0 + s_ * 1.2, k), 2.2), 0.035, (0.62, 0.63, 0.62))

# --- tabla "STADION" uz R405 i jarbol sa zastavama --------------------------------------------------------------
SX, SZ = -5665.0, -1889.0
ang_t = math.radians(35.0)                                    # lice prema cesti (jugoistok)
e_t = (math.cos(ang_t), -math.sin(ang_t))
n_t = (-e_t[1], e_t[0])                                        # prema cesti
for s_ in (-1.9, 1.9):
    stub(SX + e_t[0] * s_, SZ + e_t[1] * s_, -0.3, 2.0, 0.18, ZELENA)
kvad(SX, SZ, 1.6, 4.6, 0.14, 2.5, ang_t, (0.12, 0.20, 0.16))
for s_, ang_ in ((1, ang_t), (-1, ang_t + math.pi)):
    kvad(SX + n_t[0] * 0.09 * s_, SZ + n_t[1] * 0.09 * s_, 1.7, 4.4, 0.05, 2.3, ang_t, BIJELA)
    for sadrzaj, h, vel, boja, sir in (('STADION', 3.45, 1.0, CRNA, 3.2), ('"GENERAL MEHMED ALAGIĆ"', 2.65, 0.4, CRNA, 4.1),
                                       ('NK RUDAR - KAMENGRAD', 2.1, 0.46, ZELENA, 4.1)):
        tekst(sadrzaj, SX + n_t[0] * 0.15 * s_, SZ + n_t[1] * 0.15 * s_, h, vel, ang_, boja, sir)
    for k in (-1.85, 1.85):                                   # grbovi u uglovima table
        c_ = (SX + e_t[0] * k + n_t[0] * 0.15 * s_, SZ + e_t[1] * k + n_t[1] * 0.15 * s_)
        plocha([P(c_[0] + e_t[0] * 0.28 * math.cos(math.tau * i / 12), c_[1] + e_t[1] * 0.28 * math.cos(math.tau * i / 12), 3.45 + 0.28 * math.sin(math.tau * i / 12)) for i in range(12)], ZELENA)
plocha([P(SX + 1.4 + 4.8 * math.cos(math.tau * i / 24) * e_t[0] + 2.2 * math.sin(math.tau * i / 24) * n_t[0],
          SZ - 0.9 + 4.8 * math.cos(math.tau * i / 24) * e_t[1] + 2.2 * math.sin(math.tau * i / 24) * n_t[1], 0.07) for i in range(24)],
       (0.30, 0.45, 0.16))                                     # travnato ostrvo oko table i jarbola
JX, JZ = SX + 3.6, SZ - 2.4
stub(JX, JZ, -0.3, 1.8, 0.24, ZELENA)
stub(JX, JZ, 1.5, 6.5, 0.18, (0.60, 0.60, 0.58))
for s_, boje in ((1, ((0.80, 0.80, 0.76), ZELENA)), (-1, ((0.02, 0.05, 0.38), (0.80, 0.60, 0.02)))):
    zast = [(JX, JZ, 7.6), (JX + e_t[0] * s_ * 1.7, JZ + e_t[1] * s_ * 1.7, 6.9), (JX + e_t[0] * s_ * 1.5, JZ + e_t[1] * s_ * 1.5, 5.9), (JX, JZ, 6.5)]
    plocha([P(*p) for p in zast], boje[0])
    plocha([P(JX + e_t[0] * s_ * 0.4 + n_t[0] * k * 0.03, JZ + e_t[1] * s_ * 0.4 + n_t[1] * k * 0.03, h) for k, h in ((1, 7.2), (1, 6.5))] +
           [P(JX + e_t[0] * s_ * 1.2 + n_t[0] * 0.03, JZ + e_t[1] * s_ * 1.2 + n_t[1] * 0.03, 6.6)], boje[1])

# --- parking: auta poredana uz objekte -------------------------------------------------------------------------
for u_, v_, boja in ((-9.5, 60.0, (0.65, 0.66, 0.68)), (-6.4, 60.2, (0.04, 0.07, 0.20)), (0.0, 59.8, (0.75, 0.75, 0.73)),
                     (12.2, 60.0, (0.03, 0.03, 0.035)), (15.4, 60.1, (0.42, 0.03, 0.02)), (40.5, 60.0, (0.30, 0.32, 0.35))):
    o.auto(m, *uv(u_, v_), ugao(*V) + R.uniform(-0.04, 0.04), boja)

# --- nekadašnja tvornica Sanakeram preko puta R405 -----------------------------------------------------------
PLAVA, LIM = (0.025, 0.11, 0.42), (0.58, 0.62, 0.66)


def hala(x0, y0, x1, y1, visina, zid, krov, ang=math.radians(-5.3), trake=0):
    cx, cz = s3((x0 + x1) / 2, (y0 + y1) / 2)
    sx, sy = (x1 - x0) * 0.663, (y1 - y0) * 0.663
    h = o.h_at(cx, cz) + o.ZR - TLO
    kvad(cx, cz, h - 1.0, sx, sy, visina + 1.0, ang, zid)
    kvad(cx, cz, h + visina, sx + 0.6, sy + 0.6, 0.35, ang, krov)
    ca, sa = math.cos(ang), math.sin(ang)

    def tk(u_, v_): return cx + u_ * ca - v_ * sa, cz - u_ * sa - v_ * ca
    for u_ in np.arange(-sx / 2 + 2.5, sx / 2 - 1.5, 4.5):
        for v_ in (-sy / 2, sy / 2):
            kvad(*tk(u_, v_), h + visina * 0.45, 2.0, 0.16, 1.3, ang, STAKLO)
    for i in range(trake):                                    # tamni krov s redovima nadsvjetala
        v_ = -sy / 2 + sy * (i + 0.5) / trake
        kvad(*tk(0, v_), h + visina + 0.3, sx - 3.0, sy / trake * 0.45, 0.8, ang, (0.045, 0.045, 0.050))
        for u_ in np.arange(-sx / 2 + 4.0, sx / 2 - 3.0, 6.0):
            kvad(*tk(u_, v_), h + visina + 1.1, 2.2, sy / trake * 0.25, 0.25, ang, (0.30, 0.30, 0.30))


hala(357, 257, 506, 349, 6.0, (0.30, 0.27, 0.22), (0.10, 0.095, 0.09), trake=5)
hala(508, 271, 560, 331, 9.0, PLAVA, LIM)
hala(534, 302, 593, 363, 11.0, PLAVA, LIM)
hala(560, 276, 596, 300, 6.0, LIM, LIM)
hala(609, 358, 662, 400, 5.0, (0.45, 0.44, 0.42), (0.20, 0.20, 0.21), math.radians(-8.0))

# Spomen-ploča ubijenim logorašima. Oblik prema fotografiji Udruženja logoraša
# koju je objavio Detektor. Položaj je procijenjen na pojasu uz ulaz s R405.
PX, PZ = -5519.5, -1860.5
PH = o.h_at(PX, PZ) + o.ZR - TLO
for dx in (-0.39, 0.39):
    oslonac = [(PX + dx + a, PZ + b) for a, b in
              ((-0.155, -0.27), (0.155, -0.27), (0.155, 0.27), (-0.155, 0.27))]
    for (ax, az), (bx, bz) in zip(oslonac, oslonac[1:] + oslonac[:1]):
        plocha([P(ax, az, PH - 0.1), P(bx, bz, PH - 0.1),
               P(bx, bz, PH + 0.68 + 0.76 * (bz - PZ + 0.38)),
               P(ax, az, PH + 0.68 + 0.76 * (az - PZ + 0.38))], (0.72, 0.71, 0.66))


def lice_ploce(x, dubina, pomak=0.0):
    return P(PX + x, PZ + dubina, PH + 0.68 + 0.76 * (dubina + 0.38) + pomak)


plocha([lice_ploce(x, d) for x, d in ((-0.75, -0.38), (0.75, -0.38), (0.75, 0.38), (-0.75, 0.38))],
       (0.034, 0.047, 0.064))

# --- stubovi dalekovoda uz R405 -------------------------------------------------------------------------------
for x in np.arange(-5960, -5320, 38.0):
    c = [p for ce in o.pod['ceste'] if ce['v'] == 'secondary' for p in ce['t']]
    c.sort()
    z = float(np.interp(x, [p[0] for p in c], [p[1] for p in c])) - 6.5
    h = o.h_at(x, z) + o.ZR - TLO
    stub(x, z, h - 0.3, 8.5, 0.28, (0.40, 0.37, 0.31))
    kvad(x, z, h + 7.9, 1.4, 0.1, 0.1, math.pi / 2, (0.20, 0.18, 0.15))

# --- dvorišta preko ulice (sa satelita): ograde, popločani dijelovi, vrt i nadstrešnica --------------------------
def na_tlu(x, z, iznad=0.0):
    return o.h_at(x, z) + o.ZR - TLO + iznad


def ograda_tlo(linija, visina, boja, razmak=2.0):
    g = zgusni(linija, razmak)
    for (ax, az), (bx, bz) in zip(g[:-1], g[1:]):
        stub(ax, az, na_tlu(ax, az, -0.3), visina + 0.3, 0.12, boja)
        for h in (visina - 0.08, visina * 0.5):
            greda((ax, az, na_tlu(ax, az, h)), (bx, bz, na_tlu(bx, bz, h)), 0.07, boja)
    stub(*g[-1], na_tlu(*g[-1], -0.3), visina + 0.3, 0.12, boja)


def tlocrt(tacke, boja, iznad=0.14):
    plocha([P(x, z, na_tlu(x, z, iznad)) for x, z in tacke], boja)


SIVA_OGRADA, PLOCNIK = (0.45, 0.45, 0.43), (0.52, 0.50, 0.46)
ograda_tlo([s2(a, b) for a, b in ((512, 214), (678, 250), (672, 318), (556, 322), (490, 276), (512, 214))], 1.3, SIVA_OGRADA)
tlocrt([(s2(562, 272)[0] + 6.4 * math.cos(math.tau * i / 28), s2(562, 272)[1] + 6.4 * math.sin(math.tau * i / 28)) for i in range(28)], PLOCNIK)
gx, gz = s2(603, 290)                                          # mala bijela sjenica u travnjaku
tlocrt([(gx + 2.2 * math.cos(math.tau * i / 12), gz + 2.2 * math.sin(math.tau * i / 12)) for i in range(12)], PLOCNIK, 0.18)
for i in range(6):
    stub(gx + 1.5 * math.cos(math.tau * i / 6), gz + 1.5 * math.sin(math.tau * i / 6), na_tlu(gx, gz), 2.3, 0.14, BIJELA)
for i in range(8):
    a0, a1 = (math.tau * (i + k) / 8 for k in (0, 1))
    plocha([P(gx + 2.0 * math.cos(a0), gz + 2.0 * math.sin(a0), na_tlu(gx, gz, 2.3)), P(gx + 2.0 * math.cos(a1), gz + 2.0 * math.sin(a1), na_tlu(gx, gz, 2.3)),
            P(gx, gz, na_tlu(gx, gz, 3.2))], BIJELA)
ograda_tlo([s2(a, b) for a, b in ((478, 304), (556, 328), (532, 384), (452, 356), (478, 304))], 1.2, SIVA_OGRADA)
# vrt s lijehama
for i in range(9):
    b0 = 194 + i * 5.6
    tlocrt([s2(668, b0), s2(752, b0 + 4), s2(752, b0 + 7), s2(668, b0 + 3)], (0.30, 0.20, 0.11) if i % 2 else (0.20, 0.36, 0.10))
# bijela kuća na uglu uz R405: popločan prilaz, kapija sa stubovima i drvena nadstrešnica
tlocrt([s2(a, b) for a, b in ((418, 494), (494, 492), (496, 546), (420, 548))], (0.46, 0.45, 0.41))
ograda_tlo([s2(366, 552), s2(436, 553)], 1.2, SIVA_OGRADA)
ograda_tlo([s2(472, 554), s2(498, 554), s2(497, 492)], 1.2, SIVA_OGRADA)
for a in (436, 472):
    x, z = s2(a, 553)
    kvad(x, z, na_tlu(x, z, -0.3), 0.55, 0.55, 2.0, 0.0, (0.60, 0.58, 0.52))
x, z = s2(482, 506)
for dx in (-2.4, 2.4):
    for dz in (-1.8, 1.8):
        stub(x + dx, z + dz, na_tlu(x, z), 2.3, 0.18, (0.24, 0.13, 0.06))
kvad(x, z, na_tlu(x, z, 2.3), 5.6, 4.4, 0.2, 0.0, (0.30, 0.14, 0.08))

m.objekat(kol, kit.mat_atribut('Stadion · zidovi', 0.85))

# --- njive sjeverno od stadiona: ravne parcele sa satelita, s brazdama, i drvored među njima ---------------------
polja = kit.Mreza('Njive')
ZAUZETE_NJIVE = np.zeros_like(o.zauzeto)


def njiva(ugaoni, boja, razmak=3.0, brazda=0.86):
    """četiri ugla na snimku: gornji lijevi, gornji desni, donji desni, donji lijevi"""
    A, B, C_, D = (s4(*q) for q in ugaoni)
    sirina = (math.dist(A, B) + math.dist(D, C_)) / 2; duzina = (math.dist(A, D) + math.dist(B, C_)) / 2
    nu, nv = max(2, int(sirina / razmak) * 2), max(2, int(duzina / 2.5))

    def tk(fu, fv, iznad):
        x = (A[0] * (1 - fu) + B[0] * fu) * (1 - fv) + (D[0] * (1 - fu) + C_[0] * fu) * fv
        z = (A[1] * (1 - fu) + B[1] * fu) * (1 - fv) + (D[1] * (1 - fu) + C_[1] * fu) * fv
        return (x, -z, o.h_at(x, z) + iznad)
    for i in range(nu):
        c_ = tuple(c * (brazda if i % 2 else 1.0) for c in boja)
        for j in range(nv):
            plocha([tk(i / nu, j / nv, 0.14), tk((i + 1) / nu, j / nv, 0.14), tk((i + 1) / nu, (j + 1) / nv, 0.14), tk(i / nu, (j + 1) / nv, 0.14)], c_, polja)
    ZAUZETE_NJIVE[:] |= maska([A, B, C_, D])


ORANICA, STRNISTE, KUKURUZ, DJETELINA = (0.40, 0.29, 0.17), (0.55, 0.46, 0.22), (0.22, 0.38, 0.11), (0.34, 0.50, 0.17)
njiva(((183, 95), (243, 92), (262, 300), (214, 305)), DJETELINA, 4.0, 0.93)
njiva(((258, 150), (300, 148), (318, 384), (256, 388)), (0.30, 0.36, 0.16))
njiva(((312, 300), (440, 262), (466, 372), (326, 390)), KUKURUZ, 2.6, 0.72)
njiva(((468, 222), (502, 214), (578, 430), (542, 434)), ORANICA)
njiva(((506, 213), (590, 194), (655, 438), (582, 432)), DJETELINA, 5.0, 0.93)
njiva(((652, 224), (698, 210), (773, 446), (716, 453)), STRNISTE, 3.0, 0.90)
njiva(((701, 209), (734, 198), (792, 438), (776, 445)), (0.29, 0.45, 0.14), 4.0, 0.92)
njiva(((560, 30), (622, 24), (688, 183), (640, 192)), DJETELINA, 4.0, 0.92)
njiva(((660, 24), (690, 22), (730, 170), (701, 178)), STRNISTE, 3.0, 0.90)
njiva(((694, 20), (738, 18), (770, 158), (736, 166)), ORANICA)
polja.objekat(o.kolekcija('Njive'), kit.mat_atribut('Stadion · njive', 0.95))

# --- kuće: OSM i Microsoftovi tlocrti -------------------------------------------------------------------------
k = kit.Mreza('Kuće')
ZIDOVI = [(0.82, 0.78, 0.68), (0.78, 0.62, 0.42), (0.85, 0.84, 0.80), (0.66, 0.30, 0.18), (0.80, 0.66, 0.44)]
KROVOVI = [(0.50, 0.11, 0.06), (0.36, 0.08, 0.05), (0.58, 0.18, 0.07), (0.20, 0.11, 0.08), (0.17, 0.17, 0.18)]
ms = citaj(os.path.join(OVDJE, '..', '..', 'data', 'opcina', 'ms-stadion-rudara.json'))
kuce = [(b['points'], b['height']) for b in ms]
kuce += [([tuple(p) for p in p_], 5.5) for p_ in o.pod['zgrade'] if all(o.u_okviru(x, z) for x, z in p_)]
# kuće koje se prepoznaju na snimcima: (mjesto, zid, krov, visina do strehe)
POZNATE = [((-5581.0, -1983.0), (0.82, 0.60, 0.12), (0.55, 0.10, 0.05), 7.5),   # žuta s crvenim krovom iza istočnog gola
           ((-5630.0, -1893.0), (0.82, 0.82, 0.80), (0.10, 0.11, 0.12), 4.5)]   # bijela sa sivim krovom na uglu uz R405
svoje = {}
for p, zid, krov, vis in POZNATE:
    d, i = min((math.hypot(sum(q[0] for q in pts) / len(pts) - p[0], sum(q[1] for q in pts) / len(pts) - p[1]), i) for i, (pts, _) in enumerate(kuce))
    if d < 22: svoje[i] = (zid, krov, vis)
for br, (pts, vis) in enumerate(kuce):
    if pts[0] == pts[-1]: pts = pts[:-1]
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    if any(u_poligonu(cx, cz, pl) for pl in (STADION, PARKING, DVORISTE, FABRIKA)): continue
    ivice = sorted(((math.hypot(b[0] - a[0], b[1] - a[1]), b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1])), reverse=True)
    _, dx, dz = ivice[0]; L = math.hypot(dx, dz); u = (dx / L, dz / L); v = (-u[1], u[0])
    a_ = [(p[0] - cx) * u[0] + (p[1] - cz) * u[1] for p in pts]; b_ = [(p[0] - cx) * v[0] + (p[1] - cz) * v[1] for p in pts]
    sx, sy = max(a_) - min(a_), max(b_) - min(b_)
    zid, krov, v_ = svoje.get(br, (R.choice(ZIDOVI), R.choice(KROVOVI), max(2.8, vis - 0.8)))
    o.kuca(k, cx, cz, max(sx, 4.0), max(sy, 3.5), ugao(*u), v_, zid, krov, min(2.8, max(1.1, sy * 0.28)))
    o.zauzmi([(cx + u[0] * a + v[0] * b, cz + u[1] * a + v[1] * b) for a in np.arange(-sx / 2, sx / 2 + 1, 3) for b in np.arange(-sy / 2, sy / 2 + 1, 3)], 3.0)
k.objekat(o.kolekcija('Kuće'), kit.mat_atribut('Stadion · kuće', 0.9))

# --- voda, putevi i raslinje ----------------------------------------------------------------------------------
import voda_ostrva                                                         # 16.12.2026.: potok kao u oštrom sloju (svijetlo plav, pruge toka)
voda_ostrva.traka(o.kolekcija('Voda'), 'Voda', vode, 9.0, 0.45)
for v_ in vode: o.zauzmi(v_, 6.0)
for c in o.pod['ceste']:                                       # sjeverna uličica na snimku završava kod klupa
    if c['v'] == 'service':
        c['t'] = [p for p in c['t'] if not (-5700 < p[0] < -5640 and -2080 < p[1] < -2030)]
ULICA = [(-5581.0, -2031.0), (-5583.5, -2022.0), (-5592.0, -1999.0), (-5602.0, -1972.5), (-5615.0, -1947.5), (-5625.0, -1929.0),
         (-5633.5, -1914.0), (-5639.0, -1895.0)]                 # ulica uz stadion po satelitu (OSM je ~5 m bliže zidu)
for c in o.pod['ceste']:
    if c['v'] == 'residential':
        blizu = [i for i, (x, z) in enumerate(c['t']) if -5645 < x < -5576 and -2032 < z < -1890]
        if len(blizu) > 3:
            c['t'] = c['t'][:blizu[0]] + [list(p) for p in ULICA] + c['t'][blizu[-1] + 1:]
o.putevi(preskoci=('secondary',))
cesta = kit.Mreza('Glavna cesta')                              # R405: širi asfalt sa srednjom linijom
for c in o.pod['ceste']:
    p = [(x, z) for x, z in c['t'] if o.u_okviru(x, z, 0)]
    if c['v'] != 'secondary' or len(p) < 2: continue
    g = zgusni(p, 2.0); o.zauzmi(g, 7.0)
    kit.traka(cesta, [(x, -z, o.h_at(x, z)) for x, z in g], 7.0, 0.3, (0.15, 0.15, 0.16), pratiteren=True)
    for n_ in range(0, len(g) - 2, 5):
        kit.traka(cesta, [(x, -z, o.h_at(x, z)) for x, z in g[n_:n_ + 3]], 0.25, 0.36, (0.75, 0.74, 0.68), pratiteren=True)
cesta.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Stadion · asfalt', 0.85))

o.zauzeto |= ravan | fabricko | maska(LIVADA) | ZAUZETE_NJIVE
for dv in (((512, 214), (678, 250), (672, 318), (556, 322), (490, 276)), ((478, 304), (556, 328), (532, 384), (452, 356)),
           ((662, 188), (758, 192), (758, 246), (662, 242)), ((414, 488), (500, 488), (500, 558), (414, 558))):
    o.zauzeto |= maska([s2(*q) for q in dv])                   # po dvorištima i vrtu ne rastu šumska stabla
for x, z in zgusni([s4(646, 232), s4(668, 300), s4(692, 380), s4(712, 440)], 4.5):
    o.sadi('listopadno', x + R.uniform(-1.2, 1.2), z + R.uniform(-1.2, 1.2), R.uniform(0.6, 1.0))
o.zauzmi([uv(a, b) for a in range(-60, 57, 4) for b in range(-38, 38, 4)], 3.0)
o.zauzmi([(SX, SZ), (SX + 8, SZ + 4), (SX - 6, SZ - 3)], 7.0)
gustis = maska(GUSTIS) & ~o.zauzeto


def uslov(x, z, i, j):
    if njive[i, j] and R.random() < 0.85: return 0
    if math.hypot(x - C[0], z - C[1]) < 105 and o.C[i, j] != 10 and R.random() < 0.8: return 0
    return 0 if gustis[i, j] else 1.0


o.suma(4.9, uslov, cetinari=0.08)
for i, j in zip(*np.nonzero(gustis)):                          # zapušteni gustiš zapadno od parkinga
    r_ = R.random()
    x, z = float(X[i, j]) + R.uniform(-0.7, 0.7), float(Z[i, j]) + R.uniform(-0.7, 0.7)
    if r_ < 0.17: o.sadi('grm', x, z, R.uniform(0.8, 2.0))
    elif r_ < 0.20: o.sadi('listopadno', x, z, R.uniform(0.5, 0.9))
for _ in range(26):                                            # grmlje na uglu ulice i uz ogradu dvorišta
    o.sadi('grm', *s2(R.uniform(372, 392), R.uniform(455, 490)), R.uniform(0.7, 1.3))
for x, z in zgusni([s2(674, 252), s2(668, 316)], 2.5):
    o.sadi('grm', x + 1.2, z, R.uniform(0.9, 1.4))
o.zavrsi()
