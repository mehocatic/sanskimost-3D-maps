# Faza znamenitosti (generator): konstrukcija automatskih mostova preko potoka i rijeka (faze/mostovi.py
# -> build/<okvir>/mostovi.json). Kolovoz i trotoar crta scena kao i na ostatku ceste; ovdje su ploča
# pod njima, vijenci, ograde po vrsti ceste, upornjaci na rubu vode i stubovi u koritu.
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

ZR = k['z_ref']
mostovi = citaj(izlaz(o['ime'], 'mostovi.json'))
ceste = citaj(izlaz(o['ime'], 'ceste.json'))
_t = np.load(izlaz(o['ime'], 'teren.npz'))
C_, x0_, z0_, S_ = _t['C'], float(_t['x0']), float(_t['z0']), float(_t['korak'])
VODA = json.loads(str(_t['klase']))['voda']

def na_vodi(p):
    i = int(round((-p.y - z0_) / S_)); j = int(round((p.x - x0_) / S_))
    return 0 <= i < C_.shape[0] and 0 <= j < C_.shape[1] and C_[i, j] == VODA

col = kolekcija('Mostovi preko potoka')
m = kit.Mreza('Mostovi · konstrukcija')
BETON = boja('#bab6ac'); BETON_T = boja('#98948a'); VIJENAC = boja('#d2cfc5'); METAL = boja('#8d949a'); CIJEV = boja('#6f747a')
GLAVNE = ('primary', 'secondary', 'tertiary', 'primary_link', 'tertiary_link')

# kolovozi svih cesta: ograda mosta ne smije preko ulice koja se spaja uz most
polja = {}
for c in ceste:
    if c['vrsta'] in ('footway', 'path'): continue
    for p, q in zip(c['tacke'][:-1], c['tacke'][1:]):
        a, b = B(p), B(q); pola = c['sirina'] / 2 + c['trotoar']
        for gx in range(int((min(a.x, b.x) - pola) // 20), int((max(a.x, b.x) + pola) // 20) + 1):
            for gy in range(int((min(a.y, b.y) - pola) // 20), int((max(a.y, b.y) + pola) // 20) + 1):
                polja.setdefault((gx, gy), []).append((a, b, c['sirina'] / 2, pola))

def na_kolovozu(t, s_trotoarom=False):
    for a, b, kol, sve in polja.get((int(t.x // 20), int(t.y // 20)), []):
        pola = sve if s_trotoarom else kol
        d = b - a; u = max(0.0, min(1.0, (t - a).dot(d) / max(1e-6, d.length_squared)))
        if (t - a - d * u).length < pola - 0.1: return True
    return False

