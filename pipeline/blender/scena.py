"""Faza 5 - Blender scena iz pripremljenih podataka (pokreće se bez prozora).

blender -b --python-exit-code 1 --python pipeline/blender/scena.py

Čita pipeline/build/<okvir>/{podaci,ceste,okolina}.json i teren.npz, gradi:
teren (s bojama pokrivača i ivicom makete), vodu, ceste, trotoare, staze, oznake, most,
zgrade (iz kompleta dijelova, zgrade.py), stabla i rasvjetu kao instance, sunce, nebo i kamere.
Izlaz: pipeline/build/<okvir>/scena.blend
"""
import bpy, bmesh, math, os, sys, json, random, hashlib
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zajedno import konfig, okvir, izlaz, citaj, log
import zgrade as ZG
import kit

k = konfig(); o = okvir(k); ZR = k['z_ref']
pod = citaj(izlaz(o['ime'], 'podaci.json')); ceste = citaj(izlaz(o['ime'], 'ceste.json'))
ok = citaj(izlaz(o['ime'], 'okolina.json'))
t = np.load(izlaz(o['ime'], 'teren.npz')); H = t['H'].astype(float) - ZR; C = t['C']
S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0']); KL = json.loads(str(t['klase']))
WZ = float(t['nivo_vode']) - ZR

# --- prazna scena ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.name = 'Sanski Most'
D = bpy.data
def kolekcija(ime, roditelj=None):
    c = D.collections.new(ime); (roditelj or sc.collection).children.link(c); return c

def h_at(x, z):
    """visina terena (Blender Z) u lokalnim koordinatama, bilinearno"""
    fx = (x - x0) / S; fz = (z - z0) / S
    j = min(max(int(fx), 0), H.shape[1] - 2); i = min(max(int(fz), 0), H.shape[0] - 2)
    u = min(max(fx - j, 0), 1); v = min(max(fz - i, 0), 1)
    return (H[i, j] * (1 - u) * (1 - v) + H[i, j + 1] * u * (1 - v) + H[i + 1, j] * (1 - u) * v + H[i + 1, j + 1] * u * v)
kit.h_at = h_at

