"""Podaci za oštri sloj cijele općine (0,35 m/px): reljef, slika tla, kuće, ceste, vode i stabla.

python generator/opcina/ostro_podaci.py
Ulaz:  generator/build/opcina/izvori/ (kao priprema.py) i Microsoftovi tlocrti (varijabla MS_TLOCRTI)
Izlaz: generator/build/ostro/{H.npy, H0.npy, tlo.npy, stabla.npz, objekti.json}
Sve je zadano jednom za cijelu općinu, pa se komadi koje renderuje ostro_scena.py spajaju bez šavova.
"""
import gzip, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, os.path.join(OVDJE, '..', 'alati'))
sys.path.insert(0, OVDJE)
from zajedno import konfig, okvir, izlaz, pisi, log, u_lokalno
import priprema
from ms_tlocrti import lokalno, povrsina, pravougaonik, visina

Image.MAX_IMAGE_PIXELS = None
k = konfig(); o = okvir(k, 'opcina')
X0, X1 = o['x']; Z0, Z1 = o['z']
T = 6.0           # korak mreže terena (m)
P = 1.5           # piksel slike tla (m)
KANTA = 500.0     # stabla se čuvaju po kvadratima ove veličine
MS = os.environ.get('MS_TLOCRTI', r'C:\Projekti\ms-tlocrti\ba-120232111.csv.gz')

SIRINE = {'trunk': 7.5, 'primary': 7.5, 'secondary': 7.0, 'tertiary': 6.0, 'unclassified': 4.6, 'residential': 4.4,
          'living_street': 4.2, 'service': 3.2, 'track': 3.0, 'path': 1.5, 'footway': 1.5, 'trunk_link': 5.5, 'primary_link': 5.5,
          'secondary_link': 5.0, 'tertiary_link': 5.0, 'pedestrian': 4.0, 'steps': 1.5, 'cycleway': 1.8, 'bridleway': 1.5}
MAKADAM = {'unpaved', 'ground', 'gravel', 'compacted', 'dirt', 'grass', 'fine_gravel', 'earth', 'sand', 'mud'}
RIJEKE = {'Sana': 46.0, 'Sanica': 20.0, 'Japra': 13.0, 'Bliha': 11.0, 'Zdena': 10.0, 'Dabar': 9.0, 'Majdanuša': 7.0}


def lin_u_srgb(c):
    c = np.asarray(c, float)
    return tuple(int(round(v * 255)) for v in np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055))


def sum_polje(X, Z, mjerilo, sjeme):
    """glatki šum po koordinatama svijeta (isti bez obzira na blok)"""
    x = X / mjerilo; z = Z / mjerilo
    i = np.floor(x).astype(np.int64); j = np.floor(z).astype(np.int64)
    fx = x - i; fz = z - j; fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + sjeme * 982451653) & 0x7fffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
        return (n ^ (n >> 16)) / 0x7fffffff * 2 - 1
    gore = h(i, j) * (1 - fx) + h(i + 1, j) * fx
    dolje = h(i, j + 1) * (1 - fx) + h(i + 1, j + 1) * fx
    return gore * (1 - fz) + dolje * fz


def zagladi(a, r, puta=2):
    """prosjek po prozoru (2r+1), ponovljen: približno Gaussovo zamućenje"""
    for _ in range(puta):
        for os_ in (0, 1):
            p = np.pad(a, [(r + 1, r) if i == os_ else (0, 0) for i in range(2)], mode='edge')
            c = np.cumsum(p, axis=os_, dtype=np.float64)
            n = a.shape[os_]
            a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=os_) - np.take(c, range(n), axis=os_)) / (2 * r + 1)).astype(np.float32)
    return a


# --- OSM ------------------------------------------------------------------------------------
cvor, put, _ = priprema.citaj_osm()
cvorovi_tagovi = []
import glob, xml.etree.ElementTree as ET
for f in sorted(glob.glob(os.path.join(priprema.IZV, 'osm-*.osm.gz'))):
    with gzip.open(f, 'rb') as g:
        for _, e in ET.iterparse(g):
            if e.tag == 'node':
                t = {c.get('k'): c.get('v') for c in e.findall('tag')}
                if t.get('amenity') == 'place_of_worship': cvorovi_tagovi.append((float(e.get('lat')), float(e.get('lon')), t))
            if e.tag != 'tag': e.clear()


def tacke(refs):
    return [[round(v, 2) for v in u_lokalno(k, *cvor[r])] for r in refs if r in cvor]


def dodiruje(p, rub=100):
    xs = [a for a, _ in p]; zs = [b for _, b in p]
    return max(xs) > X0 - rub and min(xs) < X1 + rub and max(zs) > Z0 - rub and min(zs) < Z1 + rub


ceste, vode, plohe, zgrade, bogomolje = [], [], [], [], []
for wid, (refs, t) in sorted(put.items()):
    p = tacke(refs)
    if len(p) < 2 or not dodiruje(p): continue
    zatvoren = refs[0] == refs[-1] and len(p) > 3
    if t.get('highway') in SIRINE:
        mak = t['highway'] in ('track', 'path', 'bridleway') or t.get('surface') in MAKADAM
        ceste.append({'v': t['highway'], 't': p, 's': SIRINE[t['highway']], 'makadam': mak, 'most': t.get('bridge', 'no') != 'no'})
    elif t.get('waterway') in ('river', 'stream', 'canal'):
        ime = t.get('name', '')
        vode.append({'v': t['waterway'], 'ime': ime, 't': p, 's': RIJEKE.get(ime, 11.0 if t['waterway'] == 'river' else 3.5)})
    elif zatvoren:
        if t.get('amenity') == 'place_of_worship' or t.get('building') in ('mosque', 'church'):
            xs = [a for a, _ in p[:-1]]; zs = [b for _, b in p[:-1]]
            bogomolje.append({'x': sum(xs) / len(xs), 'z': sum(zs) / len(zs), 'vjera': t.get('religion', 'muslim' if t.get('building') != 'church' else 'christian'), 'ime': t.get('name', '')})
        elif 'building' in t:
            zgrade.append({'id': 'w' + wid, 'points': p[:-1], 'tags': {n: t[n] for n in ('roof:shape', 'building') if n in t},
                           'height': float(t['building:levels']) * 3.0 + 1.5 if t.get('building:levels', '').isdigit() else None})
        for kljuc, vrijednosti in (('natural', ('water', 'wood', 'scrub', 'heath', 'grassland')), ('landuse', ('residential', 'forest', 'farmland', 'meadow', 'orchard', 'cemetery', 'quarry', 'industrial', 'commercial', 'grass', 'farmyard')),
                                   ('leisure', ('pitch',)), ('amenity', ('grave_yard', 'parking', 'school')), ('waterway', ('riverbank',))):
            if t.get(kljuc) in vrijednosti:
                plohe.append({'id': wid, 'v': {'grave_yard': 'cemetery', 'riverbank': 'water', 'wood': 'forest'}.get(t[kljuc], t[kljuc]), 't': p[:-1]})
                break
# Parcele koje na satelitu uopće nisu to što piše u OSM-u (CORINE kamenolomi su obrasli šumom, 443923347 je šuma uz put):
# ne crtaju se, pa ostaje pokrivač tla i šuma.
BEZ_PLOHE = {'190489633', '190489696', '190489649', '443923347'}
plohe = [pl for pl in plohe if pl.get('id') not in BEZ_PLOHE]
# Bara kod mezarja u Vrhpolju: OSM poligon (14.500 m2) obuhvata i okolno drveće, a na satelitu je otvorena voda
# (zamočvarena bara) tek oko 4.000 m2; zato se poligon stisne prema središtu.
SMANJI_VODU = {'600521584': 0.55}
for pl in plohe:
    f_ = SMANJI_VODU.get(pl.get('id'))
    if f_ and pl['v'] == 'water':
        cx_ = sum(q[0] for q in pl['t']) / len(pl['t']); cz_ = sum(q[1] for q in pl['t']) / len(pl['t'])
        pl['t'] = [[round(cx_ + (q[0] - cx_) * f_, 2), round(cz_ + (q[1] - cz_) * f_, 2)] for q in pl['t']]
for lat, lon, t in cvorovi_tagovi:
    x, z = u_lokalno(k, lat, lon)
    if X0 < x < X1 and Z0 < z < Z1 and not any(math.hypot(x - b['x'], z - b['z']) < 30 for b in bogomolje):
        bogomolje.append({'x': x, 'z': z, 'vjera': t.get('religion', 'muslim'), 'ime': t.get('name', '')})
log('ceste', len(ceste), '| vode', len(vode), '| plohe', len(plohe), '| OSM zgrade', len(zgrade), '| bogomolje', len(bogomolje))

# --- kuće: OSM + Microsoft ------------------------------------------------------------------
resetke = {}
for z_ in zgrade:
    pt = z_['points']; cx = sum(a for a, _ in pt) / len(pt); cz = sum(b for _, b in pt) / len(pt)
    z_['c'] = (cx, cz)
    if z_['height'] is None: z_['height'] = visina(z_['id'], povrsina(pt))
    resetke.setdefault((int(cx // 25), int(cz // 25)), []).append((cx, cz))


def ima_u_blizini(x, z, r):
    gx, gz = int(x // 25), int(z // 25)
    return any(math.hypot(x - a, z - b) < r for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in resetke.get((gx + i, gz + j), []))


n_ms = 0
with gzip.open(MS, 'rt', encoding='utf-8') as f:
    for red in f:
        g = json.loads(red)['geometry']
        if g['type'] != 'Polygon': continue
        p = [lokalno(*c[:2]) for c in g['coordinates'][0][:-1]]
        cx = sum(a for a, _ in p) / len(p); cz = sum(b for _, b in p) / len(p)
        if not (X0 + 5 < cx < X1 - 5 and Z0 + 5 < cz < Z1 - 5): continue
        A = povrsina(p)
        if not 28 <= A <= 1500 or ima_u_blizini(cx, cz, 11): continue
        q = [[round(float(a), 2), round(float(b), 2)] for a, b in pravougaonik(p)]
        ident = 'ms_%d_%d' % (round(cx), round(cz))
        zgrade.append({'id': ident, 'points': q, 'tags': {}, 'height': visina(ident, A), 'c': (cx, cz)}); n_ms += 1
        resetke.setdefault((int(cx // 25), int(cz // 25)), []).append((cx, cz))
zgrade = [z_ for z_ in zgrade if not any(math.hypot(z_['c'][0] - b['x'], z_['c'][1] - b['z']) < 14 for b in bogomolje)]
log('Microsoft zgrade', n_ms, '| ukupno', len(zgrade))

# --- reljef ---------------------------------------------------------------------------------
dem = priprema.Dem()
xs = np.arange(X0, X1 + T, T); zs = np.arange(Z0, Z1 + T, T)
H = np.zeros((len(zs), len(xs)), np.float32)
for i in range(0, len(zs), 256):
    X, Z = np.meshgrid(xs, zs[i:i + 256]); H[i:i + 256] = dem(X, Z)
H = zagladi(H, 2)
# unutar grada važi teren grada (s ispravkama), da se slojevi poklope
pg = izlaz('grad', 'teren.npz')
if os.path.exists(pg):
    g = np.load(pg); G = g['H'].astype(np.float32); s = float(g['korak']); gx0 = float(g['x0']); gz0 = float(g['z0'])
    j0, j1 = np.searchsorted(xs, [gx0, gx0 + (G.shape[1] - 1) * s]); i0, i1 = np.searchsorted(zs, [gz0, gz0 + (G.shape[0] - 1) * s])
    X, Z = np.meshgrid(xs[j0:j1], zs[i0:i1])
    gi = np.clip(((Z - gz0) / s).round().astype(int), 0, G.shape[0] - 1); gj = np.clip(((X - gx0) / s).round().astype(int), 0, G.shape[1] - 1)
    rub = np.minimum.reduce([X - xs[j0], xs[j1 - 1] - X, Z - zs[i0], zs[i1 - 1] - Z])
    f = np.clip(rub / 150.0, 0, 1).astype(np.float32)
    H[i0:i1, j0:j1] = H[i0:i1, j0:j1] * (1 - f) + G[gi, gj] * f
    log('teren grada uklopljen')
H0 = H.copy()          # tlo bez korita: po njemu idu ceste, pa preko vode ostaje most


def visina_tla(M, x, z):
    fx = np.clip((np.asarray(x) - X0) / T, 0, M.shape[1] - 1.001); fz = np.clip((np.asarray(z) - Z0) / T, 0, M.shape[0] - 1.001)
    j = fx.astype(int); i = fz.astype(int); u = fx - j; v = fz - i
    return M[i, j] * (1 - u) * (1 - v) + M[i, j + 1] * u * (1 - v) + M[i + 1, j] * (1 - u) * v + M[i + 1, j + 1] * u * v


def zgusni(p, korak):
    out = []
    for (ax, az), (bx, bz) in zip(p[:-1], p[1:]):
        n = max(1, int(math.ceil(math.hypot(bx - ax, bz - az) / korak)))
        out += [(ax + (bx - ax) * i / n, az + (bz - az) * i / n) for i in range(n)]
    out.append(tuple(p[-1]))
    return out


# vode: nivo prati dolinu i ne penje se nizvodno; korito se urezuje ispod nivoa
KORITO = np.full(H.shape, 1e9, np.float32)
for v in sorted(vode, key=lambda v: v['s']):
    g = zgusni(v['t'], 6.0)
    a = np.array(g); h = visina_tla(H0, a[:, 0], a[:, 1])
    if h[0] < h[-1]: g = g[::-1]; a = a[::-1]; h = h[::-1]
    h = np.minimum.accumulate(h)
    if len(h) > 12: h = np.convolve(np.pad(h, 6, mode='edge'), np.ones(13) / 13, 'valid')
    dubina = 1.6 if v['s'] > 15 else 0.9 if v['s'] > 6 else 0.5
    nivo = h - (1.0 if v['s'] > 15 else 0.4)
    v['t'] = [[round(x, 2), round(z, 2), round(float(n), 2)] for (x, z), n in zip(g, nivo)]
    pola = v['s'] / 2; obala = 7.0
    n = int(math.ceil((pola + obala) / T)) + 1
    for (x, z), wl in zip(g, nivo):
        j = int((x - X0) / T + 0.5); i = int((z - Z0) / T + 0.5)
        if not (n <= i < H.shape[0] - n and n <= j < H.shape[1] - n): continue
        d = np.hypot(xs[j - n:j + n + 1][None, :] - x, zs[i - n:i + n + 1][:, None] - z)
        dno = np.where(d <= pola + 1.5, wl - dubina, wl - dubina + (d - pola - 1.5) / obala * (dubina + 1.2))
        blok = KORITO[i - n:i + n + 1, j - n:j + n + 1]
        np.minimum(blok, np.where(d <= pola + obala, dno, 1e9).astype(np.float32), out=blok)
H = np.minimum(H, KORITO)
del KORITO
# Na ušću Sanice DEM je dao različite nivoe za dvije rijeke koje se sastaju.
# Razliku postepeno uklanjamo uzvodno, bez promjene ostatka toka.
sana = next((v for v in vode if v['ime'] == 'Sana'), None)
sanica = next((v for v in vode if v['ime'] == 'Sanica'), None)
if sana and sanica:
    A = np.asarray(sana['t'], dtype=float)
    B = np.asarray(sanica['t'], dtype=float)
    cilj = np.array((4775.49, 8443.22))
    i = int(np.argmin(np.linalg.norm(B[:, :2] - cilj, axis=1)))
    j = int(np.argmin(np.linalg.norm(A[:, :2] - B[i, :2], axis=1)))
    if np.linalg.norm(B[i, :2] - A[j, :2]) < 10:
        udaljenost = np.linalg.norm(B[:, :2] - B[i, :2], axis=1)
        f = np.clip(1 - udaljenost / 400.0, 0, 1)
        f = f * f * (3 - 2 * f)
        B[:, 2] -= (B[i, 2] - A[j, 2]) * f
        sanica['t'] = B.round(2).tolist()
# jezera i proširenja korita: nivo uz rijeku prati rijeku, inače je ravan; teren unutra ide ispod vode
rijecne = np.array([p for v in vode if v['s'] > 6 for p in v['t']])
jezera = []
for pl in plohe:
    if pl['v'] != 'water': continue
    a = np.array(pl['t'], float)
    ravno = float(np.percentile(visina_tla(H0, a[:, 0], a[:, 1]), 20)) - 0.3
    nivoi = []
    for x, z in a:
        d2 = (rijecne[:, 0] - x) ** 2 + (rijecne[:, 1] - z) ** 2
        n = int(d2.argmin())
        nivoi.append(float(rijecne[n, 2]) - 0.05 if d2[n] < 70 ** 2 else ravno)
    jezera.append([[round(float(x), 2), round(float(z), 2), round(h, 2)] for (x, z), h in zip(a, nivoi)])
    j0 = max(0, int((a[:, 0].min() - X0) / T)); j1 = min(len(xs) - 1, int((a[:, 0].max() - X0) / T) + 1)
    i0 = max(0, int((a[:, 1].min() - Z0) / T)); i1 = min(len(zs) - 1, int((a[:, 1].max() - Z0) / T) + 1)
    if j1 <= j0 or i1 <= i0: continue
    lik = Image.new('1', (j1 - j0 + 1, i1 - i0 + 1), 0)
    ImageDraw.Draw(lik).polygon([((x - X0) / T - j0, (z - Z0) / T - i0) for x, z in a], fill=1, outline=1)
    blok = H[i0:i1 + 1, j0:j1 + 1]
    np.minimum(blok, np.where(np.array(lik), min(nivoi) - 0.9, 1e9).astype(np.float32), out=blok)
np.save(izlaz('ostro', 'H.npy'), H.astype(np.float32)); np.save(izlaz('ostro', 'H0.npy'), H0.astype(np.float32))
log('reljef', H.shape, 'visine %.0f - %.0f m' % (H.min(), H.max()))

# --- slika tla i maska zauzetosti -----------------------------------------------------------
W = int((X1 - X0) / P); V = int((Z1 - Z0) / P)
BOJE = {10: (0.17, 0.34, 0.12), 20: (0.27, 0.46, 0.17), 30: (0.36, 0.55, 0.22), 40: (0.40, 0.48, 0.18),
        50: (0.44, 0.55, 0.27), 60: (0.56, 0.52, 0.42), 80: (0.24, 0.34, 0.30), 90: (0.30, 0.46, 0.28)}
LUT = np.zeros((256, 3), np.float32); LUT[:] = (0.36, 0.55, 0.22)
for kl, b in BOJE.items(): LUT[kl] = b

# klase ESA (10 m) s izlomljenim koordinatama i zaglađene: bez nazubljenih rubova
KS = 3.0
kx = np.arange(X0, X1 + KS, KS); kz = np.arange(Z0, Z1 + KS, KS)
KL = np.zeros((len(kz), len(kx)), np.uint8)
for i in range(0, len(kz), 512):
    X, Z = np.meshgrid(kx, kz[i:i + 512])
    wx = X + 9 * sum_polje(X, Z, 31.0, 1) + 4 * sum_polje(X, Z, 11.0, 2)
    wz = Z + 9 * sum_polje(X, Z, 31.0, 3) + 4 * sum_polje(X, Z, 11.0, 4)
    KL[i:i + 512] = priprema.pokrivac(wx, wz)
log('klase', KL.shape)
tlo = Image.new('RGB', (W, V))
for i0 in range(0, V, 2048):
    h = min(2048, V - i0)
    a = max(0, int(i0 * P / KS) - 6); b = min(len(kz), int((i0 + h) * P / KS) + 8)
    boje = LUT[KL[a:b]]
    boje = np.stack([zagladi(boje[..., c], 2) for c in range(3)], -1)
    boje = np.where(boje <= 0.0031308, boje * 12.92, 1.055 * np.power(boje, 1 / 2.4) - 0.055)
    mala = Image.fromarray((boje * 255).round().astype(np.uint8))
    okno = (0, i0 * P / KS - a, W * P / KS, (i0 + h) * P / KS - a)
    tlo.paste(mala.resize((W, h), Image.BILINEAR, box=okno), (0, i0))
log('podloga', tlo.size)


def px(pts):
    return [((x - X0) / P, (z - Z0) / P) for x, z, *_ in pts]


d = ImageDraw.Draw(tlo)
maska = Image.new('L', (W, V), 0); dm = ImageDraw.Draw(maska)     # 1 njiva/livada, 2 naselje, 3 uz vodu, 4 zauzeto, 5 živica, 6 šuma po OSM-u
for pl in plohe:
    if pl['v'] == 'forest': dm.polygon(px(pl['t']), fill=6)
rng = np.random.default_rng(31)
POLJA = [(0.30, 0.24, 0.10), (0.46, 0.45, 0.17), (0.41, 0.53, 0.19), (0.31, 0.57, 0.17), (0.25, 0.43, 0.14), (0.46, 0.45, 0.19), (0.36, 0.55, 0.22)]
BOJE_PLOHA = {'meadow': (0.37, 0.56, 0.22), 'grassland': (0.38, 0.54, 0.22), 'grass': (0.34, 0.56, 0.21), 'farmyard': (0.52, 0.47, 0.33),
              'quarry': (0.40, 0.31, 0.21), 'industrial': (0.47, 0.46, 0.43), 'commercial': (0.50, 0.49, 0.46), 'parking': (0.20, 0.20, 0.21),
              'school': (0.46, 0.46, 0.40), 'cemetery': (0.38, 0.52, 0.30), 'orchard': (0.34, 0.52, 0.20), 'heath': (0.40, 0.46, 0.22), 'residential': (0.42, 0.55, 0.25)}
# Industrijske i komercijalne parcele u OSM-u obuhvataju i travu, šumu i šljunak oko hala. Siva ploča (beton, asfalt)
# crta se samo do DVORISTE_M od zgrada unutar parcele, a ostatak ostaje pokrivač tla (trava, šuma) i na njemu rastu stabla.
# Parcele bez ijedne zgrade unutar sebe ne crtaju se sive. IZBACENE: parcele koje na satelitu uopće nisu betonske.
DVORISTE_M = 22.0
SLJUNAK = {'207745404', '481987208'}     # parkirališta koja su na satelitu šljunak i zemlja (Banja Ilidža, Grmeč)
IZBACENE = {'443925844'}     # livada, šljunak, ovalna staza i hala preko puta stadiona Rudara (Kamengrad)
SIVE_PLOHE = ('industrial', 'commercial', 'school')
BOJE_DVORISTA = {'industrial': (0.50, 0.47, 0.41), 'commercial': (0.47, 0.46, 0.43), 'school': (0.46, 0.47, 0.38)}     # industrijska dvorišta su često šljunak i pijesak, ne crni asfalt


def dvoriste_maska(pl):
    """(gdje je dvorište: L maska 0-255 u prozoru plohe, lijevi gornji piksel prozora) ili None ako nema zgrada"""
    ax = [q[0] for q in pl['t']]; az = [q[1] for q in pl['t']]
    ox = int((min(ax) - X0) / P) - 2; oz = int((min(az) - Z0) / P) - 2
    w = int((max(ax) - min(ax)) / P) + 5; h = int((max(az) - min(az)) / P) + 5
    lik = Image.new('L', (w, h), 0); ImageDraw.Draw(lik).polygon([((x - X0) / P - ox, (z - Z0) / P - oz) for x, z in pl['t']], fill=255)
    zona = Image.new('L', (w, h), 0); dz = ImageDraw.Draw(zona); n = 0
    for z_ in zgrade:
        cx, cz = z_['c']
        if not (min(ax) <= cx <= max(ax) and min(az) <= cz <= max(az)): continue
        i = int((cx - X0) / P) - ox; j = int((cz - Z0) / P) - oz
        if not (0 <= i < w and 0 <= j < h) or lik.getpixel((i, j)) == 0: continue
        q = [((x - X0) / P - ox, (z - Z0) / P - oz) for x, z in z_['points']]
        dz.polygon(q, fill=255); dz.line(q + q[:1], fill=255, width=int(2 * DVORISTE_M / P), joint='curve'); n += 1
    if not n: return None
    zona = zona.filter(ImageFilter.GaussianBlur(5))
    from PIL import ImageChops
    return ImageChops.multiply(lik, zona.point(lambda v: 255 if v > 110 else 0)), (ox, oz)


for pl in sorted(plohe, key=lambda p: 0 if p['v'] == 'residential' else 1):
    if pl['v'] in BOJE_PLOHA:
        if pl['v'] in SIVE_PLOHE:
            if pl['id'] in IZBACENE: continue
            r_ = dvoriste_maska(pl)
            if r_ is None: continue
            m_, pozicija = r_
            tlo.paste(Image.new('RGB', m_.size, lin_u_srgb(BOJE_DVORISTA[pl['v']])), pozicija, m_)
            maska.paste(4, pozicija, m_.point(lambda v: 255 if v > 127 else 0))
            continue
        d.polygon(px(pl['t']), fill=lin_u_srgb((0.56, 0.51, 0.40) if pl.get('id') in SLJUNAK else BOJE_PLOHA[pl['v']]))
        dm.polygon(px(pl['t']), fill={'residential': 2, 'meadow': 1, 'grassland': 1, 'heath': 1, 'cemetery': 4, 'orchard': 4, 'quarry': 4, 'industrial': 4, 'commercial': 4, 'parking': 4, 'grass': 1, 'farmyard': 4, 'school': 2}[pl['v']])

# njive: trake pravih ivica po blokovima od ~220 m, samo na ravnijem otvorenom tlu
gz_, gx_ = np.gradient(H0, T)
NAGIB = np.hypot(gx_, gz_)
del gx_, gz_
sloj = Image.new('RGB', (W, V)); ds = ImageDraw.Draw(sloj)
ima = Image.new('L', (W, V), 0); di = ImageDraw.Draw(ima)
zivice = []
B = 230.0


def cijela_otvorena(ug):
    """njiva se crta samo cijela: ako zalazi u šumu ili na strminu, nema je (bez nazubljenih rubova)"""
    a = np.array(ug)
    u = np.linspace(0, 1, 5)[:, None]; v = np.linspace(0, 1, 11)[None, :]
    P_ = (a[0] * ((1 - u) * (1 - v))[..., None] + a[1] * (u * (1 - v))[..., None] + a[2] * (u * v)[..., None] + a[3] * ((1 - u) * v)[..., None]).reshape(-1, 2)
    if P_[:, 0].min() < X0 or P_[:, 0].max() >= X1 or P_[:, 1].min() < Z0 or P_[:, 1].max() >= Z1: return False
    kl_ = KL[((P_[:, 1] - Z0) / KS).astype(int), ((P_[:, 0] - X0) / KS).astype(int)]
    return np.isin(kl_, (30, 40, 50, 60)).all() and NAGIB[((P_[:, 1] - Z0) / T).astype(int), ((P_[:, 0] - X0) / T).astype(int)].max() <= 0.2
for gzi in range(int((Z1 - Z0) // B) + 1):
    for gxi in range(int((X1 - X0) // B) + 1):
        cx = X0 + (gxi + 0.5) * B + rng.uniform(-40, 40); cz = Z0 + (gzi + 0.5) * B + rng.uniform(-40, 40)
        if not (X0 < cx < X1 and Z0 < cz < Z1): continue
        ki = int((cz - Z0) / KS); kj = int((cx - X0) / KS)
        okolo = KL[max(0, ki - 30):ki + 30:6, max(0, kj - 30):kj + 30:6]
        if np.isin(okolo, (30, 40, 50)).mean() < 0.35 or NAGIB[int((cz - Z0) / T), int((cx - X0) / T)] > 0.16: continue
        ang = rng.uniform(0, math.pi); ca, sa = math.cos(ang), math.sin(ang)
        u = -B * 0.62
        while u < B * 0.62:
            sir = rng.uniform(14, 42); duz = rng.uniform(70, B * 1.1); pomak = rng.uniform(-25, 25)
            uglovi = [(cx + a_ * ca - b_ * sa, cz + a_ * sa + b_ * ca) for a_, b_ in ((u + 1.2, pomak - duz / 2), (u + sir, pomak - duz / 2), (u + sir, pomak + duz / 2), (u + 1.2, pomak + duz / 2))]
            boja = np.array(POLJA[rng.integers(len(POLJA))]) * rng.uniform(0.92, 1.08)
            if not cijela_otvorena(uglovi): u += sir; continue
            ds.polygon(px(uglovi), fill=lin_u_srgb(boja)); di.polygon(px(uglovi), fill=int(rng.uniform(165, 215)))
            if rng.random() < 0.17: zivice.append((uglovi[1], uglovi[2]))
            u += sir
# po šumi iz OSM-a nema njiva
dfi = ImageDraw.Draw(ima)
for pl in plohe:
    if pl['v'] in ('forest', 'residential', 'cemetery', 'quarry', 'industrial', 'water', 'parking', 'school', 'commercial'):
        dfi.polygon(px(pl['t']), fill=0 if pl['v'] != 'residential' else 45)
tlo.paste(sloj, (0, 0), ima); del sloj
d = ImageDraw.Draw(tlo)
polje = np.asarray(ima) > 90
m_ = np.asarray(maska).copy(); m_[polje & (m_ == 0)] = 1
maska = Image.fromarray(m_); del m_, polje, ima
dm = ImageDraw.Draw(maska)
for a_, b_ in zivice: dm.line(px([a_, b_]), fill=5, width=2)
log('njive i plohe')


def linija(draw, p, sirina, boja):
    draw.line(px(p), fill=boja, width=max(1, int(round(sirina / P))), joint='curve')


# kamenolomi i kopovi: slojevi zemlje i stijene umjesto jedne boje
for pl in plohe:
    if pl['v'] != 'quarry': continue
    a = np.array(pl['t']); ax0, az0 = a.min(0); ax1, az1 = a.max(0)
    lik = Image.new('L', (int((ax1 - ax0) / P) + 2, int((az1 - az0) / P) + 2), 0)
    ImageDraw.Draw(lik).polygon([((x - ax0) / P, (zz - az0) / P) for x, zz in pl['t']], fill=255)
    X, Z = np.meshgrid(ax0 + np.arange(lik.width) * P, az0 + np.arange(lik.height) * P)
    h = visina_tla(H0, X, Z) + 4 * sum_polje(X, Z, 40.0, 21)
    pojas = (np.floor(h / 6.0) % 3).astype(int)
    boje = np.array([lin_u_srgb(c) for c in ((0.36, 0.25, 0.16), (0.47, 0.37, 0.25), (0.30, 0.24, 0.18))], np.float32)[pojas]
    boje *= (1 + 0.10 * sum_polje(X, Z, 14.0, 22) + 0.06 * sum_polje(X, Z, 4.0, 23))[..., None]
    tlo.paste(Image.fromarray(np.clip(boje, 0, 255).astype(np.uint8)), (int((ax0 - X0) / P), int((az0 - Z0) / P)), lik)
for v in vode: linija(dm, v['t'], v['s'] + (18 if v['s'] > 6 else 10), 3)
for v in vode:
    linija(d, v['t'], v['s'] + 7, lin_u_srgb((0.46, 0.42, 0.30)))
    linija(d, v['t'], v['s'] + 1, lin_u_srgb((0.20, 0.30, 0.27)))
    linija(dm, v['t'], v['s'] + 3, 4)
for pl in plohe:
    if pl['v'] == 'water': dm.polygon(px(pl['t']), fill=4); d.polygon(px(pl['t']), fill=lin_u_srgb((0.20, 0.30, 0.27)))
    if pl['v'] == 'pitch': dm.polygon(px(pl['t']), fill=4); d.polygon(px(pl['t']), fill=lin_u_srgb((0.27, 0.52, 0.22)))
# dvorišta oko kuća: nepravilni četverouglovi u smjeru kuće, negdje šljunak uz jednu stranu
DVORISTA = ((0.44, 0.57, 0.26), (0.46, 0.57, 0.25), (0.40, 0.55, 0.23), (0.49, 0.55, 0.30))
for z_ in zgrade:
    cx, cz = z_['c']; pt = z_['points']
    r = max(math.hypot(a - cx, b - cz) for a, b in pt)
    (ax, az), (bx, bz) = max(zip(pt, pt[1:] + pt[:1]), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
    ang = math.atan2(bz - az, bx - ax); ca, sa = math.cos(ang), math.sin(ang)
    rr = np.random.default_rng(int(abs(cx) * 7 + abs(cz) * 13))

    def lik(pu, pv, du, dv):
        return [(cx + u * ca - v * sa, cz + u * sa + v * ca) for u, v in (
            (pu - du * rr.uniform(0.85, 1.2), pv - dv * rr.uniform(0.85, 1.2)), (pu + du * rr.uniform(0.85, 1.2), pv - dv * rr.uniform(0.85, 1.2)),
            (pu + du * rr.uniform(0.85, 1.2), pv + dv * rr.uniform(0.85, 1.2)), (pu - du * rr.uniform(0.85, 1.2), pv + dv * rr.uniform(0.85, 1.2)))]
    if rr.random() < 0.75:
        d.polygon(px(lik(rr.uniform(-3, 3), rr.uniform(-3, 3), r + 4, r + 3)), fill=lin_u_srgb(DVORISTA[rr.integers(len(DVORISTA))]))
    if rr.random() < 0.4:
        d.polygon(px(lik(rr.choice((-1, 1)) * (r * 0.7), 0, 3.0, r * 0.6)), fill=lin_u_srgb((0.55, 0.52, 0.40)))
    dm.polygon(px(pt), fill=4); linija(dm, pt + pt[:1], 6.0, 4)
for c in ceste:
    linija(d, c['t'], c['s'] + (2.6 if c['s'] > 2 else 1.0), lin_u_srgb((0.52, 0.48, 0.33) if c['makadam'] else (0.50, 0.50, 0.36)))
    linija(dm, c['t'], c['s'] + 5.0, 4)
for b in bogomolje:
    dm.ellipse([((b['x'] - X0 - 16) / P, (b['z'] - Z0 - 16) / P), ((b['x'] - X0 + 16) / P, (b['z'] - Z0 + 16) / P)], fill=4)
    d.ellipse([((b['x'] - X0 - 6) / P, (b['z'] - Z0 - 6) / P), ((b['x'] - X0 + 6) / P, (b['z'] - Z0 + 6) / P)], fill=lin_u_srgb((0.42, 0.50, 0.26)))
np.save(izlaz('ostro', 'tlo.npy'), np.asarray(tlo))
log('slika tla', tlo.size)
del tlo, d

# --- stabla ---------------------------------------------------------------------------------
M = np.asarray(maska)
RAZMAK = 6.0
nx = int((X1 - X0) / RAZMAK); nz = int((Z1 - Z0) / RAZMAK)
sve = {n: [] for n in ('x', 'z', 'vel', 'vrsta')}
for i0 in range(0, nz, 400):
    r = np.random.default_rng(1000 + i0)
    ii, jj = np.mgrid[i0:min(nz, i0 + 400), 0:nx]
    x = X0 + (jj + 0.5) * RAZMAK + r.uniform(-2.4, 2.4, jj.shape); z = Z0 + (ii + 0.5) * RAZMAK + r.uniform(-2.4, 2.4, ii.shape)
    x = np.clip(x, X0, X1 - 0.1).ravel(); z = np.clip(z, Z0, Z1 - 0.1).ravel()
    kl = KL[((z - Z0) / KS).astype(int), ((x - X0) / KS).astype(int)]
    m = M[np.clip(((z - Z0) / P).astype(int), 0, V - 1), np.clip(((x - X0) / P).astype(int), 0, W - 1)]
    p = np.zeros(x.shape)
    p[kl == 10] = 0.96; p[kl == 20] = 0.45; p[kl == 30] = 0.02; p[kl == 40] = 0.006; p[kl == 50] = 0.07; p[kl == 90] = 0.2
    p[m == 6] = np.maximum(p[m == 6], 0.75)
    p[(m == 1) & (kl != 10)] = 0.008
    p[(m == 1) & (kl == 10)] = 0.5
    p[m == 2] = np.where(kl[m == 2] == 10, 0.45, 0.09)
    p[m == 3] = np.maximum(p[m == 3], 0.55)
    p[m == 5] = 0.75
    p[m == 4] = 0.0
    uzmi = r.random(x.shape) < p
    x, z, kl, m = x[uzmi], z[uzmi], kl[uzmi], m[uzmi]
    h = visina_tla(H0, x, z)
    gust = sum_polje(x, z, 45.0, 9) * 0.55 + sum_polje(x, z, 160.0, 10) * 0.35
    vel = np.clip(1.02 + 0.42 * gust + r.uniform(-0.16, 0.16, x.shape), 0.62, 1.55)
    vel[(kl == 10) | (m == 6)] *= 1.07
    vel[(kl != 10) & (m != 6)] *= 0.82
    cet = np.clip((h - 560) / 700, 0.03, 0.62) + 0.5 * np.clip(sum_polje(x, z, 130.0, 11) - 0.35, 0, 1)
    # brda se čitaju po boji šume: sjeverne padine i dolinice tamnije, južne i grebeni svjetliji
    sjever = np.clip((visina_tla(H0, x, z + 18) - visina_tla(H0, x, z - 18)) / 36 * 3.2, -1, 1)
    greben = np.clip((h - (visina_tla(H0, x - 90, z) + visina_tla(H0, x + 90, z) + visina_tla(H0, x, z - 90) + visina_tla(H0, x, z + 90)) / 4) / 7, -1, 1)
    ton = 2.6 - 1.9 * sjever + 1.1 * greben + 1.0 * sum_polje(x, z, 95.0, 12) + r.uniform(-0.8, 0.8, x.shape)
    vrsta = np.clip(ton.round().astype(int), 0, 5)
    vrsta[r.random(x.shape) < cet] = 6
    vrsta[(vrsta == 6) & (r.random(x.shape) < 0.45)] = 7
    sve['x'].append(x.astype(np.float32)); sve['z'].append(z.astype(np.float32))
    sve['vel'].append((vel * 100).astype(np.uint8)); sve['vrsta'].append(vrsta.astype(np.uint8))
# voćnjaci: redovi malih stabala
vx, vz = [], []
for pl in plohe:
    if pl['v'] != 'orchard': continue
    a = [p[0] for p in pl['t']]; b = [p[1] for p in pl['t']]
    for z in np.arange(min(b) + 2, max(b), 6.0):
        for x in np.arange(min(a) + 2, max(a), 5.0):
            unutra = False
            for (ax, az), (bx, bz) in zip(pl['t'], pl['t'][1:] + pl['t'][:1]):
                if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az): unutra = not unutra
            if unutra and X0 < x < X1 and Z0 < z < Z1: vx.append(x); vz.append(z)
sve['x'].append(np.array(vx, np.float32)); sve['z'].append(np.array(vz, np.float32))
sve['vel'].append(np.full(len(vx), 55, np.uint8)); sve['vrsta'].append(np.full(len(vx), 1, np.uint8))
sve = {n: np.concatenate(v) for n, v in sve.items()}
kol = int(math.ceil((X1 - X0) / KANTA))
kanta = ((sve['z'] - Z0) // KANTA).astype(np.int64) * kol + ((sve['x'] - X0) // KANTA).astype(np.int64)
red = np.argsort(kanta, kind='stable')
poc = np.searchsorted(kanta[red], np.arange(int(math.ceil((Z1 - Z0) / KANTA)) * kol + 1))
np.savez(izlaz('ostro', 'stabla.npz'), x=sve['x'][red], z=sve['z'][red], vel=sve['vel'][red], vrsta=sve['vrsta'][red], poc=poc, kol=kol, kanta=KANTA)
log('stabala', len(red))

groblja = [pl['t'] for pl in plohe if pl['v'] == 'cemetery']
igralista = [pl['t'] for pl in plohe if pl['v'] == 'pitch']
pisi(izlaz('ostro', 'objekti.json'), {
    'x0': X0, 'z0': Z0, 'x1': X1, 'z1': Z1, 'korak': T, 'piksel': P,
    'ceste': ceste, 'vode': vode, 'zgrade': [{n: v for n, v in z_.items() if n != 'c'} for z_ in zgrade],
    'bogomolje': bogomolje, 'groblja': groblja, 'jezera': jezera, 'igralista': igralista})
log('gotovo')
