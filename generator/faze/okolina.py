"""Faza 3 - okolina: gdje stoje stabla i rasvjeta.

Stabla: OSM ih ima vrlo malo, pa se mjesta čitaju s karte visine krošnji Meta/WRI (oko 1 m,
CC BY 4.0, data/krosnje/): krošnja je gdje je vegetacija viša od 3 m, grmlje od 1 do 3 m.
Stabla se ne stavljaju na zgrade, ceste ni vodu. U parkovima gušće, uz OSM stabla.
Boja tla po poljima (smeđe oranice, žute i zelene njive) uzima se sa Sentinel-2 snimka.
Rasvjeta: OSM svjetiljke + svjetiljke duž glavnih ulica svakih ~30 m, naizmjenično.
Izlaz: generator/build/<okvir>/okolina.json
"""
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from zajedno import *

k = konfig(); o = okvir(k)
pod = citaj(izlaz(o['ime'], 'podaci.json')); ceste = citaj(izlaz(o['ime'], 'ceste.json'))
t = np.load(izlaz(o['ime'], 'teren.npz')); C = t['C']; S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0'])
KL = json.loads(str(t['klase']))
g = citaj(putanja(k['izvori']['satelit']))
img = np.asarray(Image.open(os.path.join(os.path.dirname(putanja(k['izvori']['satelit'])), g['file'])).convert('RGB')).astype(float)
bx0, bz0, bx1, bz1 = g['boundsXZ']; px_m = (bx1 - bx0) / img.shape[1]
rnd = random.Random(20261203)

def klasa(x, z):
    i = int(round((z - z0) / S)); j = int(round((x - x0) / S))
    if 0 <= i < C.shape[0] and 0 <= j < C.shape[1]: return int(C[i, j])
    return -1
# udaljenost od zgrada / cesta / vode (u metrima) na mreži terena
blok = (C == KL['zgrada']) | (C == KL['cesta']) | (C == KL['voda']) | (C == KL['asfalt']) | (C == KL['makadam'])
dist_blok = ndimage.distance_transform_edt(~blok) * S
dist_zgr = ndimage.distance_transform_edt(C != KL['zgrada']) * S
def d_at(A, x, z):
    i = int(round((z - z0) / S)); j = int(round((x - x0) / S))
    return float(A[i, j]) if 0 <= i < A.shape[0] and 0 <= j < A.shape[1] else 0.0

# karta visine krošnji: Web Mercator, metri visine po pikselu
gk = citaj(putanja(k['izvori']['krosnje']))
KR = np.asarray(Image.open(os.path.join(os.path.dirname(putanja(k['izvori']['krosnje'])), gk['file'])))
pokriv = ndimage.uniform_filter((KR >= 3).astype(np.float32), 5)      # udio krošnje oko piksela
vrh = ndimage.maximum_filter(KR, 5)
def na_krosnji(x, z):
    lat = math.radians(44.7667 - z / 111195); lon = math.radians(16.667 + x / 78946)
    c = int((6378137.0 * lon - gk['X0']) / gk['px'])
    r = int((gk['Y0'] - 6378137.0 * math.log(math.tan(math.pi / 4 + lat / 2))) / gk['px'])
    if not (0 <= r < KR.shape[0] and 0 <= c < KR.shape[1]): return 0.0, 0
    return float(pokriv[r, c]), int(vrh[r, c])
# četinari dolaze u skupinama
sum_ = ndimage.gaussian_filter(np.random.default_rng(11).normal(size=(220, 220)), 2.0)
def cetinarska(x, z): return sum_[int((z + 6000) / 55) % 220, int((x + 6000) / 55) % 220] > 0.2

stabla = []
xa, xb = o['x']; za, zb = o['z']
zabranjeno = (-1, KL['zgrada'], KL['cesta'], KL['voda'], KL['asfalt'], KL['makadam'], KL['igraliste'])
zauzeto = set()
def dodaj(x, z, vrsta, vel, var):
    stabla.append([round(x, 2), round(z, 2), vrsta, round(vel, 2), var]); zauzeto.add((int(x // 4), int(z // 4)))
korak = 5.0
for x in np.arange(xa + 2, xb, korak):
    for z in np.arange(za + 2, zb, korak):
        jx = round(x + rnd.uniform(-1.8, 1.8), 2); jz = round(z + rnd.uniform(-1.8, 1.8), 2)   # provjera na spremljenim koordinatama
        if klasa(jx, jz) in zabranjeno: continue
        if d_at(dist_blok, jx, jz) < 2.2 or d_at(dist_zgr, jx, jz) < 3.0: continue
        udio, h = na_krosnji(jx, jz)
        if udio < 0.35 or h < 3: continue
        if udio < 0.55 and rnd.random() < 0.35: continue
        vel = min(1.35, max(0.6, 0.55 + h / 22 + rnd.uniform(-0.15, 0.18)))
        if rnd.random() < (0.55 if cetinarska(jx, jz) and klasa(jx, jz) == KL['suma'] else 0.05):
            dodaj(jx, jz, 'cetinar', vel, rnd.randrange(2))
        else:
            dodaj(jx, jz, 'listopadno', vel, rnd.randrange(8))
glavnih = len(stabla)
# sitnije: pojedinačna mala stabla i grmlje po međama, dvorištima i obalama
for x in np.arange(xa + 4.5, xb, korak):
    for z in np.arange(za + 4.5, zb, korak):
        jx = round(x + rnd.uniform(-2.0, 2.0), 2); jz = round(z + rnd.uniform(-2.0, 2.0), 2)
        if klasa(jx, jz) in zabranjeno or (int(jx // 4), int(jz // 4)) in zauzeto: continue
        if d_at(dist_blok, jx, jz) < 1.5 or d_at(dist_zgr, jx, jz) < 2.0: continue
        udio, h = na_krosnji(jx, jz)
        if h >= 3 and udio >= 0.12:
            dodaj(jx, jz, 'listopadno', rnd.uniform(0.42, 0.66), rnd.randrange(8))
        elif 1 <= h < 5 and rnd.random() < 0.6:
            dodaj(jx, jz, 'grm', rnd.uniform(0.7, 1.35), rnd.randrange(3))
log('iz karte krošnji: stabala', glavnih, '| sitnog', len(stabla) - glavnih)
# parkovi: gusto staro drveće i kad ga satelit od 10 m ne razluči, ali ne na stazama
staze = [np.array(r['points'], float) for r in pod['roads'] if r['kind'] in ('footway', 'path')]
def d_staza(x, z):
    m = 1e9
    for a in staze:
        for (ax, az), (bx, bz) in zip(a[:-1], a[1:]):
            dx, dz = bx - ax, bz - az; L = max(1e-6, dx * dx + dz * dz)
            tt = min(1, max(0, ((x - ax) * dx + (z - az) * dz) / L)); m = min(m, math.hypot(x - ax - tt * dx, z - az - tt * dz))
    return m
blizu = lambda x, z: any(math.hypot(x - s[0], z - s[1]) < 5.0 for s in stabla[-400:])
for x in np.arange(xa + 2, xb, 7.0):
    for z in np.arange(za + 2, zb, 7.0):
        jx = round(x + rnd.uniform(-2.5, 2.5), 2); jz = round(z + rnd.uniform(-2.5, 2.5), 2)
        if klasa(jx, jz) != KL['park'] or rnd.random() > 0.8: continue
        if d_at(dist_blok, jx, jz) < 3.0 or d_staza(jx, jz) < 2.5 or blizu(jx, jz): continue
        stabla.append([round(jx, 2), round(jz, 2), 'cetinar' if rnd.random() < 0.18 else 'listopadno',
                       round(rnd.uniform(1.1, 1.45), 2), rnd.randrange(8)])
for x, z in pod['trees']:                     # OSM stabla prolaze iste provjere
    if klasa(x, z) in (KL['zgrada'], KL['cesta'], KL['voda']) or d_at(dist_blok, x, z) < 1.5: continue
    stabla.append([x, z, 'listopadno', 1.0, rnd.randrange(8)])

# drveće kojeg u stvarnosti više nema (provjereno na terenu)
nema = k.get('uklonjena_stabla', {}).get('mjesta', [])
stabla = [s for s in stabla if not any(math.hypot(s[0] - x, s[1] - z) < r for x, z, r in nema)]

# veliki okvir: dalje od centra svako drugo stablo, ali veće, da pokrivenost ostane slična
PR = k.get('prorijedi_stabla')
if PR:
    cx_, cz_ = PR['centar']; r2 = random.Random(7)
    nova = []
    for s in stabla:
        if math.hypot(s[0] - cx_, s[1] - cz_) <= PR['od']: nova.append(s)
        elif r2.random() < PR['udio']: nova.append([s[0], s[1], s[2], round(s[3] * PR['uvecaj'], 2), s[4]])
    stabla = nova
# ni jedno drvo ne raste iz kamenog zida uz Sanu
import os
ZIDOVI = citaj(izlaz(o['ime'], 'zidovi.json')) if os.path.exists(izlaz(o['ime'], 'zidovi.json')) else []
tacke_zida = np.array([t['p'] for z_ in ZIDOVI for t in z_['tacke']] or [[1e9, 1e9]])
def u_zidu(x, z, r): return float(np.hypot(tacke_zida[:, 0] - x, tacke_zida[:, 1] - z).min()) < r
stabla = [s for s in stabla if not u_zidu(s[0], s[1], 1.8)]
# stabla provjerena na fotografijama, kojih nema u OSM-u ni na satelitu
stabla += [s for s in k.get('dodana_stabla', {}).get('mjesta', []) if xa < s[0] < xb and za < s[1] < zb]

# boja polja sa Sentinel-2 snimka, i tamno tlo ispod krošnji; scena.py boji teren po ovome
ny, nx = C.shape
gx = x0 + np.arange(nx) * S; gz = z0 + np.arange(ny) * S
sat = ndimage.median_filter(img, size=(3, 3, 1))
kol = np.clip(((gx - bx0) / px_m).astype(int), 0, img.shape[1] - 1)
red = np.clip(((gz - bz0) / px_m).astype(int), 0, img.shape[0] - 1)
v = sat[np.ix_(red, kol)]; R_, G_ = v[..., 0], v[..., 1]
ton = np.zeros((ny, nx), np.uint8)                       # 0 = osnovna boja klase
ton[(R_ - G_ > 20) & (G_ < 82)] = 1                      # smeđa oranica
ton[(R_ - G_ > 14) & (G_ >= 94)] = 2                      # žuta, suha njiva
ton[(R_ - G_ <= 12) & (R_ - G_ > -2) & (ton == 0)] = 3   # maslinasta
ton[(G_ - R_ >= 16) & (G_ >= 70)] = 4                    # svježa livada
ton[(G_ - R_ >= 6) & (G_ < 52)] = 5                      # tamna livada
lat = np.radians(44.7667 - gz / 111195); lon = np.radians(16.667 + gx / 78946)
kc = np.clip(((6378137.0 * lon - gk['X0']) / gk['px']).astype(int), 0, KR.shape[1] - 1)
kr = np.clip(((gk['Y0'] - 6378137.0 * np.log(np.tan(np.pi / 4 + lat / 2))) / gk['px']).astype(int), 0, KR.shape[0] - 1)
ton[ndimage.distance_transform_edt(C != KL['zgrada']) * S < 22.0] = 0     # dvorišta ostaju travnata
sjena = ndimage.gaussian_filter(pokriv[np.ix_(kr, kc)], 1.0)
np.savez_compressed(izlaz(o['ime'], 'tlo.npz'), ton=ton, sjena=sjena.astype(np.float32))

rasvjeta = [[x, z] for x, z in pod['lamps']]
for c in ceste:
    if c['vrsta'] not in ('primary', 'secondary', 'tertiary') or c['most']: continue
    a = np.array(c['tacke']); seg = np.hypot(*np.diff(a[:, :2], axis=0).T); cs = np.r_[0, np.cumsum(seg)]
    off = c['sirina'] / 2 + c['trotoar'] * 0.75 + 0.2
    for k_, s in enumerate(np.arange(8, cs[-1] - 4, 30)):
        i = min(len(seg) - 1, np.searchsorted(cs, s) - 1); tt = (s - cs[i]) / max(1e-6, seg[i])
        p = a[i, :2] + (a[i + 1, :2] - a[i, :2]) * tt; d = (a[i + 1, :2] - a[i, :2]) / max(1e-6, seg[i])
        n = np.array([d[1], -d[0]]) * (1 if k_ % 2 else -1)
        q = p + n * off
        if klasa(*q) in (KL['zgrada'], KL['voda']): continue
        rasvjeta.append([round(float(q[0]), 2), round(float(q[1]), 2)])

rasvjeta = [q for q in rasvjeta if not u_zidu(q[0], q[1], 0.9)]
pisi(izlaz(o['ime'], 'okolina.json'), {'stabla': stabla, 'rasvjeta': rasvjeta})
log('stabala', len(stabla), '| svjetiljki', len(rasvjeta))
