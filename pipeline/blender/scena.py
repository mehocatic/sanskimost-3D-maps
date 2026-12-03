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
