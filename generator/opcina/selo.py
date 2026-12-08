"""Zajednički dijelovi seoskih ostrva: okolne kuće iz OSM-a i Microsoftovih tlocrta, zelenilo i zastave."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import kit, u_poligonu, zgusni

KORIJEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ZIDOVI = ((0.82, 0.78, 0.68), (0.88, 0.86, 0.80), (0.74, 0.58, 0.40), (0.80, 0.68, 0.52), (0.62, 0.30, 0.20))
KROVOVI = ((0.50, 0.11, 0.06), (0.42, 0.10, 0.06), (0.30, 0.09, 0.06), (0.16, 0.14, 0.14))


def pravougaonik(poli):
    """najmanji opisani pravougaonik: (x, z, duža strana, kraća, ugao u Blenderu)"""
    p = np.array(poli, float)
    najbolji = None
    for a, b in zip(poli, poli[1:] + poli[:1]):
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.5: continue
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        c, s = math.cos(t), math.sin(t)
        u = p[:, 0] * c + p[:, 1] * s; v = -p[:, 0] * s + p[:, 1] * c
        A = (u.max() - u.min()) * (v.max() - v.min())
        if najbolji is None or A < najbolji[0]:
            um, vm = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
            najbolji = (A, um * c - vm * s, um * s + vm * c, u.max() - u.min(), v.max() - v.min(), t)
    _, x, z, du, dv, t = najbolji
    if dv > du: du, dv, t = dv, du, t + math.pi / 2
    return x, z, du, dv, -t


