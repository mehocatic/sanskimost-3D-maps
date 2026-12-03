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

# --- 2. kontrolne tačke -------------------------------------------------------------------------
kt = citaj(putanja(k['izvori']['kontrolne_tacke']))['tacke']
tlo = []
for t in kt:
    if t['vrsta'] != 'tlo': continue
    x, z = u_lokalno(k, t['lat'], t['lon']); tlo.append((x, z, t['a'] - T['visina_kamere_street_view'], t['opis']))
tx = np.array([p[0] for p in tlo]); tz = np.array([p[1] for p in tlo]); th = np.array([p[2] for p in tlo])
pomak = float(np.median(dem_at(tx, tz) - th))
H -= pomak
R = T['radijus_ispravke']
def gl(z, A=None):   # bilinearno iz mreže
    A = H if A is None else A
    return ndimage.map_coordinates(A, [(np.asarray(z[1]) - z0) / S, (np.asarray(z[0]) - x0) / S], order=1, mode='nearest')
def ispravi(A, R, krug=4):
    """Gaussova ispravka prema kontrolnim tačkama, ponovljena dok greška ne spadne."""
    for _ in range(krug):
        r_ = th - gl((tx, tz), A)
        num = np.zeros_like(A); den = np.full_like(A, 0.15)
        for x, z, r in zip(tx, tz, r_):
            w = np.exp(-((X - x) ** 2 + (Z - z) ** 2) / R ** 2); num += w * r; den += w
        A = A + num / den
    return A
res = th - gl((tx, tz))
log('DEM pomak prema tlu (krovovi/krošnje)', round(pomak, 2), 'm | odstupanje DEM-a na tačkama', np.round(res, 2).tolist())

# --- pokrivač tla -------------------------------------------------------------------------------
KLASE = {'trava': 0, 'voda': 1, 'park': 2, 'suma': 3, 'asfalt': 4, 'njiva': 5, 'groblje': 6,
         'igraliste': 7, 'cesta': 8, 'zgrada': 9, 'naselje': 10, 'pijesak': 11}
POVRSINE = {'park': 'park', 'grass': 'park', 'forest': 'suma', 'parking': 'asfalt', 'paved': 'asfalt',
            'farmland': 'njiva', 'orchard': 'njiva', 'cemetery': 'groblje', 'pitch': 'igraliste',
            'residential': 'naselje', 'commercial': 'naselje', 'industrial': 'asfalt', 'sand': 'pijesak'}
P = np.c_[X.ravel(), Z.ravel()]
C = np.full(X.shape, KLASE['trava'], dtype=np.uint8)
def maska(poly):
    return Path(poly).contains_points(P).reshape(X.shape)
red = ['residential', 'commercial', 'industrial', 'farmland', 'orchard', 'forest', 'cemetery', 'grass', 'park', 'pitch', 'sand', 'paved', 'parking']
for vrsta in red:
    for a in pod['areas']:
        if a['kind'] == vrsta and a['kind'] in POVRSINE: C[maska(a['points'])] = KLASE[POVRSINE[a['kind']]]
voda = np.zeros(X.shape, bool)
for a in pod['areas']:
    if a['kind'] == 'water': voda |= maska(a['points'])
for w in pod['waterways']:               # potoci kao trake
    pts = np.array(w['points']); wd = max(2.0, w.get('width', 3))
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        dx, dz = bx - ax, bz - az; L = max(1e-6, dx * dx + dz * dz)
        t = np.clip(((X - ax) * dx + (Z - az) * dz) / L, 0, 1)
        voda |= np.hypot(X - ax - t * dx, Z - az - t * dz) < wd / 2

# --- 3. rijeka i obala ----------------------------------------------------------------------------
W = T['nivo_vode']; dist = ndimage.distance_transform_edt(~voda) * S
ss = np.clip(dist / T['sirina_obale'], 0, 1); ss = ss * ss * (3 - 2 * ss)
H = (W + 0.4) + (H - (W + 0.4)) * ss            # obala se spušta do 0,4 m iznad vode
H = np.maximum(H, W + 0.3)                      # kopno nikad ispod vode (DEM uz rijeku zna biti nizak)
H = np.where(voda, W - T['dubina_korita'], H)
H = ispravi(H, R)                               # kontrolne tačke imaju prednost nad obalom
H = np.where(voda, W - T['dubina_korita'], H)
C[voda] = KLASE['voda']

