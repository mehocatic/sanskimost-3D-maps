"""Priprema tlocrte kuća kojih nema u OSM-u (Microsoft Global ML Building Footprints, ODbL).

Korak 1 (obični Python):
    python generator/alati/ms_tlocrti.py <ba-120232111.csv.gz> <kandidati.json>
  zadržava tlocrte u okviru "grad" koji ne zalaze u OSM zgrade, ceste, vodu, parkinge, igrališta,
  groblja i parkove, ni u ručno zadane tlocrte iz konfiguracije.

Korak 2 (Blender, na sceni BEZ ovih kuća):
    blender -b generator/build/grad/scene.blend --python generator/alati/ms_provjera.py -- <kandidati.json> data/osm/prosirenje/ms-tlocrti.json
  odbacuje tlocrte na mjestima gdje scena već nešto ima (modeli znamenitosti, firme, platoi).
"""
import gzip, hashlib, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

KORIJEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ulaz = lambda p: json.load(open(os.path.join(KORIJEN, p), encoding='utf-8'))
K = ulaz('generator/config/sanski-most.json'); OSM = ulaz(K['izvori']['osm'])
LAT0, LON0 = K['sidro']['lat'], K['sidro']['lon']; R = 6371008.8
X0, X1 = K['okviri']['grad']['x']; Z0, Z1 = K['okviri']['grad']['z']
PX = 0.5                                                   # mreža zauzetosti (m)
SIR = {'primary': 9, 'secondary': 8, 'tertiary': 6.5, 'residential': 5.6, 'living_street': 5, 'service': 4,
       'primary_link': 6, 'tertiary_link': 5, 'track': 3, 'footway': 1.8, 'path': 1.5}
ZABRANJENO = {'water', 'parking', 'pitch', 'cemetery', 'park', 'sand', 'paved'}

def lokalno(lon, lat):
    return (math.radians(lon - LON0) * R * math.cos(math.radians(LAT0)), -math.radians(lat - LAT0) * R)

def povrsina(p):
    return abs(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2)

def pix(pts):
    return [((x - X0) / PX, (z - Z0) / PX) for x, z in pts]

def zauzeto():
    im = Image.new('1', (int((X1 - X0) / PX), int((Z1 - Z0) / PX)), 0); d = ImageDraw.Draw(im)
    def linija(pts, w):
        d.line(pix(pts), fill=1, width=max(1, int(round(w / PX))), joint='curve')
    def lik(pts, rub=0.0):
        d.polygon(pix(pts), fill=1)
        if rub: linija(list(pts) + [pts[0]], rub * 2)
    for b in OSM['buildings']: lik(b['points'], 2.0)
    for r in OSM['roads']:
        if len(r['points']) > 1: linija(r['points'], (r.get('width') or SIR.get(r['kind'], 4)) + 2.5)
    for w in OSM['waterways']:
        if len(w['points']) > 1: linija(w['points'], (w.get('width') or 4) + 4)
    for a in OSM['areas']:
        if a['kind'] in ZABRANJENO: lik(a['points'])
    def tlocrti(v):                                        # ručno modelirane zgrade iz konfiguracije
        if isinstance(v, dict):
            for ime, e in v.items():
                if ime.endswith('tlocrt') and isinstance(e, list) and len(e) > 2: lik(e, 2.0)
                else: tlocrti(e)
        elif isinstance(v, list):
            for e in v: tlocrti(e)
    tlocrti(K)
    return np.array(im, bool)

def pravougaonik(p):
    """najmanji opisani pravougaonik, smanjen na površinu tlocrta; nepravilni tlocrti ostaju kakvi jesu"""
    P = np.array(p, float); naj = None
    for i in range(len(P)):
        d = P[i] - P[i - 1]; L = np.hypot(*d)
        if L < 0.5: continue
        u = d / L; v = np.array([-u[1], u[0]]); a, c = P @ u, P @ v
        s = np.ptp(a) * np.ptp(c)
        if naj is None or s < naj[0]: naj = (s, u, v, a, c)
    if naj is None or povrsina(p) / naj[0] < 0.74: return p
    s, u, v, a, c = naj
    f = math.sqrt(povrsina(p) / s); ma, mc = (a.max() + a.min()) / 2, (c.max() + c.min()) / 2
    ha, hc = np.ptp(a) / 2 * f, np.ptp(c) / 2 * f
    return [list(u * (ma + i * ha) + v * (mc + j * hc)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

def visina(ident, A):
    """MS ne daje spratove: pomoćni objekti niski, kuće prizemlje + sprat s potkrovljem"""
    t = int(hashlib.md5(ident.encode()).hexdigest()[:6], 16) / 0xffffff
    if A < 55: return round(3.0 + 0.6 * t, 1)
    if A < 80: return round(4.4 + 1.4 * t, 1)
    return round(5.8 + 1.8 * t, 1)

def main(ulazni, izlazni):
    zauz = zauzeto(); van = []; brojac = {'u okviru': 0, 'veličina': 0, 'zauzeto': 0}
    redovi = []
    with gzip.open(ulazni, 'rt', encoding='utf-8') as f:
        for red in f:
            g = json.loads(red)['geometry']
            if g['type'] != 'Polygon': continue
            p = [lokalno(*c[:2]) for c in g['coordinates'][0][:-1]]
            if all(X0 + 5 < x < X1 - 5 and Z0 + 5 < z < Z1 - 5 for x, z in p): redovi.append(p)
    brojac['u okviru'] = len(redovi)
    for p in sorted(redovi, key=povrsina, reverse=True):
        A = povrsina(p)
        if not 30 <= A <= 700: brojac['veličina'] += 1; continue
        q = pravougaonik(p)
        xs, zs = zip(*pix(q)); i0, j0 = int(min(xs)), int(min(zs))
        m = Image.new('1', (int(max(xs)) - i0 + 2, int(max(zs)) - j0 + 2), 0)
        ImageDraw.Draw(m).polygon([(x - i0, z - j0) for x, z in zip(xs, zs)], fill=1)
        m = np.array(m, bool); w = zauz[j0:j0 + m.shape[0], i0:i0 + m.shape[1]]; m = m[:w.shape[0], :w.shape[1]]
        if (w & m).sum() > 0.08 * max(1, m.sum()): brojac['zauzeto'] += 1; continue
        w |= m
        q = [[round(float(x), 2), round(float(z), 2)] for x, z in q]
        cx = sum(x for x, _ in q) / len(q); cz = sum(z for _, z in q) / len(q)
        ident = 'ms_%d_%d' % (round(cx), round(cz))
        van.append({'id': ident, 'points': q, 'height': visina(ident, A)})
    van.sort(key=lambda b: b['id'])
    json.dump(van, open(izlazni, 'w', encoding='utf-8'))
    print(brojac, '| kandidata', len(van))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
