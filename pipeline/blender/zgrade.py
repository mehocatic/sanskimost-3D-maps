"""Zgrade iz OSM tlocrta, složene iz dijelova: zidovi, krov (ravan / dvije vode / četverovodni),
prozori s okvirima, radnje u prizemlju uz glavne ulice, vrata, balkoni, dimnjaci, atika.

Krov je prenesen iz web aplikacije (src/buildings.ts): orijentacija po najmanjem opisanom
pravougaoniku, ravni krovovi su ravni poligon, kosi krov je minimum ravni (strana i, kod
četverovodnog, čela). Radi za bilo koji tlocrt (L, U, nepravilan).

Svaka zgrada ima svoje sjeme (iz OSM id-a): ista zgrada je ista pri svakoj izgradnji,
a susjedne se razlikuju bojom, prozorima, balkonima i krovom.
"""
import math, random, hashlib
from mathutils import Vector, geometry
import kit

FASADE = [(0.93, 0.88, 0.79), (0.84, 0.76, 0.59), (0.86, 0.73, 0.59), (0.81, 0.83, 0.78), (0.71, 0.68, 0.63),
          (0.91, 0.82, 0.58), (0.73, 0.67, 0.58), (0.78, 0.59, 0.52), (0.86, 0.84, 0.78), (0.95, 0.94, 0.91),
          (0.88, 0.80, 0.70), (0.80, 0.70, 0.55)]
BLOK_OPEKA = (0.60, 0.57, 0.53)        # nedovršena fasada od sive blok-opeke (česta u BiH)
CRIJEP = [(0.67, 0.35, 0.25), (0.60, 0.33, 0.24), (0.74, 0.45, 0.34), (0.77, 0.51, 0.38), (0.52, 0.35, 0.30),
          (0.74, 0.53, 0.41), (0.46, 0.31, 0.25), (0.33, 0.32, 0.33), (0.40, 0.38, 0.38)]
RAVNI = [(0.73, 0.72, 0.68), (0.66, 0.64, 0.59), (0.57, 0.58, 0.55), (0.85, 0.84, 0.78)]
STAKLO = (0.16, 0.20, 0.24); OKVIR = (0.95, 0.94, 0.91); VRATA = (0.34, 0.24, 0.17); IZLOG = (0.20, 0.27, 0.31)
ATIKA = (0.80, 0.79, 0.76); DIMNJAK = (0.60, 0.42, 0.32); OGRADA = (0.85, 0.85, 0.85)
VISINA_ETAZE = 3.0

def _povrsina(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) / 2

def _cisti(pts):
    r = []
    for p in pts:
        if not r or math.hypot(p[0] - r[-1][0], p[1] - r[-1][1]) > 0.05: r.append(p)
    if len(r) > 2 and math.hypot(r[0][0] - r[-1][0], r[0][1] - r[-1][1]) < 0.05: r.pop()
    return r

def _dseg(p, a, b):
    d = b - a; L = d.length_squared
    t = 0 if L == 0 else max(0, min(1, (p - a).dot(d) / L)); return (p - a - d * t).length

