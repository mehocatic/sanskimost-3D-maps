"""Automatski mostovi preko vode: za svaki OSM most na cesti odredi ploču (raspon i visinu), blage
prilaze i, za ceste koje samo idu uz potok, obalu da kolovoz ne uđe u vodu. Koristi ih faza teren.

Podešavanja su u konfiguraciji (teren.mostovi_auto):
  svijetlo   visina kolovoza iznad vode po vrsti ceste (m)
  rub        koliko ploča prelazi rub vode na svakoj strani (m)
  mostovi    po OSM id-u: preskoci, kota (m n. v.), svijetlo, od / do (m od prelaza), ograda
"""
import heapq, math
import numpy as np

GLAVNE = ('primary', 'secondary', 'tertiary', 'primary_link', 'tertiary_link')
PJESACKE = ('footway', 'path')
kljuc = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))


def _duzine(pts):
    return np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])])]


def _na(pts, cs, s):
    return float(np.interp(s, cs, [p[0] for p in pts])), float(np.interp(s, cs, [p[1] for p in pts]))


