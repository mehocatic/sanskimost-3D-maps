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

# --- 1. DEM -------------------------------------------------------------------------------
dem = citaj(putanja(k['izvori']['dem']))
Hd = np.array(dem['heights'], dtype=float).reshape(dem['rows'], dem['cols'])
# golo tlo: DEM vidi krovove i krošnje, pa uzimamo lokalni minimum (3 x 3 ćelije = 180 m),
# ali bez rijeke (inače bi obale propale do vode), pa izgladimo
_gx = dem['x0'] + np.arange(dem['cols']) * dem['step']; _gz = dem['z0'] + np.arange(dem['rows']) * dem['step']
_GX, _GZ = np.meshgrid(_gx, _gz); _P = np.c_[_GX.ravel(), _GZ.ravel()]
_voda = np.zeros(Hd.shape, bool)
for a in pod['areas']:
    if a['kind'] == 'water': _voda |= Path(a['points']).contains_points(_P).reshape(Hd.shape)
_tmp = np.where(_voda, np.inf, Hd)
_min = ndimage.minimum_filter(_tmp, size=3, mode='nearest')
_min = np.where(np.isinf(_min), Hd, _min)
Hd = np.where(_voda, Hd, ndimage.gaussian_filter(_min, 0.8))
def dem_at(x, z):
    fx = (np.asarray(x) - dem['x0']) / dem['step']; fz = (np.asarray(z) - dem['z0']) / dem['step']
    return ndimage.map_coordinates(Hd, [fz, fx], order=1, mode='nearest')
H = dem_at(X, Z)
