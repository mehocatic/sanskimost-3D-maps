"""Faza 2 - teren: visinska mreža tla, pokrivač tla i visinski profili cesta.

1. Copernicus DEM (površinski model: uključuje krovove i krošnje) se uzorkuje na mreži od
   'korak' metara i spušta za medijan razlike prema kontrolnim tačkama -> približno golo tlo.
2. Kontrolne tačke iz Street Viewa (pipeline/config/kontrolne-tacke.json) ispravljaju teren
   lokalno (Gaussova težina, 'radijus_ispravke'); daleko od tačaka ispravka nestaje.
3. Rijeka: korito ispod 'nivo_vode', obala se blago spušta prema vodi.
4. Ceste: profil uz osu ceste se izgladi i teren ispod ceste i trotoara se poravna s njim.

Izlaz: pipeline/build/<okvir>/teren.npz (H u m n. v., klase pokrivača) i ceste.json (profili).
"""
import numpy as np
from scipy import ndimage
from matplotlib.path import Path
from zajedno import *

k = konfig(); o = okvir(k); T = k['teren']
pod = citaj(izlaz(o['ime'], 'podaci.json'))
S = T['korak']; x0, x1 = o['x']; z0, z1 = o['z']
xs = np.arange(x0, x1 + S / 2, S); zs = np.arange(z0, z1 + S / 2, S)
X, Z = np.meshgrid(xs, zs)            # [red = z, kolona = x]
