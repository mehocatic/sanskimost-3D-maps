"""Katolička crkva Rođenja Blažene Djevice Marije u Sasini, sa župnim dvorištem i grobljem.

Po fotografijama sa sasina.info i Google satelitu: bijela crkva s oker vijencima, zvonik sa satom i tamnom
šiljastom kapom na pročelju, drveni trijem s crvenim crijepom, sjenica, župni dom, parking, ograda i groblje.
Procjena su mjere, apsida i strane župnog doma koje se na snimcima ne vide.
"""
import math, os, random, sys
import numpy as np
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
sys.path.insert(0, OVDJE)
from dzamija_kit import Dzamija, boja, DRVO, KAMEN
from dzamije_sela import lok, ploce, ograda

CENTAR = lok(44.798837, 16.738469)          # sredina lađe
OSA = 60.0                                  # od ulaza prema oltaru (kompas)
GROBLJE_OKO = lok(44.79882, 16.73751)
GROBLJE = [(CENTAR[0] + a, CENTAR[1] + b) for a, b in ((-58, 7), (-87, 23), (-95, 8), (-66, -7))]
# krugovi bez generičkih kuća i drveća
ZONE = [(CENTAR[0], CENTAR[1], 24.0), (CENTAR[0] - 24, CENTAR[1] + 10, 18.0), (CENTAR[0] - 36, CENTAR[1] - 1, 18.0),
        (GROBLJE_OKO[0], GROBLJE_OKO[1], 17.0),
        (CENTAR[0] + 2, CENTAR[1] + 20, 15.0), (CENTAR[0] + 21, CENTAR[1] - 8, 15.0), (CENTAR[0] - 14, CENTAR[1] + 30, 11.0)]
# svijetli krug koji slika tla ima oko OSM oznake bogomolje: tu je u stvarnosti trava
KRUG_TLA = (CENTAR[0] - 0.4, CENTAR[1] - 1.0, 14.5)
UZORAK = (-26.0, -24.0)                    # pomak do livade s koje se trava prepisuje

BIJELA = boja('#efede6'); OKER = boja('#c8a35c'); VIJENAC = boja('#4c3b34'); KROV = boja('#7d5549')
KAPA = boja('#33363c'); OKVIR = boja('#b98a45'); STAKLO = boja('#5a4332'); CRIJEP = boja('#a9462f')
CRIJEP_T = boja('#7e3426'); PLOCE = boja('#a9a59c'); SLJUNAK = boja('#bdb6a8'); SOKL = boja('#8d877c')
STEPENICE = boja('#8e4a3c'); LIM = boja('#6f757c'); GRANIT = boja('#3d3f44'); MERMER = boja('#d8d6cf')
ZELENILO = boja('#2f5a2e')


def zauzeto(x, z):
    return any(math.hypot(x - a, z - b) < r for a, b, r in ZONE)


def sredi(bogomolje):
    """OSM oznaka crkve bi nacrtala generičku crkvu preko naše"""
    return [b for b in bogomolje if math.hypot(b['x'] - CENTAR[0], b['z'] - CENTAR[1]) > 60]


def bez_groblja(groblja):
    """katoličko groblje crta ovaj modul, s krstovima umjesto nišana"""
    return [p for p in groblja if math.hypot(sum(a for a, _ in p) / len(p) - GROBLJE_OKO[0],
                                             sum(b for _, b in p) / len(p) - GROBLJE_OKO[1]) > 30]


def zatravi(rgb, TLO, x0, z0, P, kol0, red0):
    """u isječku slike tla (od kolone kol0 i reda red0) prepiše svijetli krug travom s livade"""
    cx, cz, r = KRUG_TLA
    visina, sirina = rgb.shape[:2]
    j = np.arange(kol0, kol0 + sirina); i = np.arange(red0, red0 + visina)
    d2 = (x0 + (j + 0.5) * P - cx) ** 2 + (z0 + (i[:, None] + 0.5) * P - cz) ** 2
    ii, jj = np.nonzero(d2 < r * r)
    if not len(ii): return rgb
    rgb = np.array(rgb)
    rgb[ii, jj] = TLO[i[ii] + int(round(UZORAK[1] / P)), j[jj] + int(round(UZORAK[0] / P))]
    return rgb


def tlo(d, h_at, u, v):
    p = d.p(u, v, 0)
    return h_at(p[0], -p[1])


def krst(d, u, v, h, vis, rgb=KAPA, debljina=0.1):
    """krst okrenut pročelju: poprečna prečka ide po širini crkve"""
    d.kvadar(u, v, h, debljina, debljina, vis, rgb)
    d.kvadar(u, v, h + vis * 0.62, debljina, vis * 0.6, debljina, rgb)


def dvovodni(d, u0, u1, cv, pola, h, uspon, rgb, rub=VIJENAC):
    """krov sa sljemenom po osi u"""
    for s in (-1, 1):
        d.poly([(u0, cv + s * pola, h), (u1, cv + s * pola, h), (u1, cv, h + uspon), (u0, cv, h + uspon)][::s * -1], rgb)
        d.kvadar((u0 + u1) / 2, cv + s * pola, h - 0.18, u1 - u0, 0.14, 0.2, rub)
    d.kvadar((u0 + u1) / 2, cv, h + uspon - 0.05, u1 - u0, 0.22, 0.14, rub)
