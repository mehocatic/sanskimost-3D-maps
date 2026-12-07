"""Kuće za detaljno ostrvo: Microsoftovi tlocrti (ODbL) koji nisu već u OSM-u niti na cesti.

python generator/opcina/ms_okvir.py <ime okvira> <ba-120232111.csv.gz>
Upisuje data/opcina/ms-<ime>.json ([{points, height}] u lokalnim koordinatama).
"""
import gzip, json, math, os, sys

OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'alati'))
from ms_tlocrti import K, KORIJEN, lokalno, povrsina, pravougaonik, visina

ime, ulazni = sys.argv[1], sys.argv[2]
(x0, x1), (z0, z1) = K['okviri'][ime]['x'], K['okviri'][ime]['z']
pod = json.load(open(os.path.join(KORIJEN, 'generator', 'build', 'opcina', 'podaci.json'), encoding='utf-8'))


def sredina(p):
    return sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)


def do_linije(x, z, t):
    d = 1e9
    for (ax, az), (bx, bz) in zip(t[:-1], t[1:]):
        ex, ez = bx - ax, bz - az
        f = max(0, min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez or 1)))
        d = min(d, math.hypot(x - ax - f * ex, z - az - f * ez))
    return d


osm = [sredina(p) for p in pod['zgrade'] if x0 - 50 < p[0][0] < x1 + 50 and z0 - 50 < p[0][1] < z1 + 50]
ceste = [c['t'] for c in pod['ceste'] if any(x0 - 80 < x < x1 + 80 and z0 - 80 < z < z1 + 80 for x, z in c['t'])]
van = []
with gzip.open(ulazni, 'rt', encoding='utf-8') as f:
    for red in f:
        g = json.loads(red)['geometry']
        if g['type'] != 'Polygon': continue
        p = [lokalno(*c[:2]) for c in g['coordinates'][0][:-1]]
        if not all(x0 + 5 < x < x1 - 5 and z0 + 5 < z < z1 - 5 for x, z in p): continue
        A = povrsina(p)
        if not 30 <= A <= 700: continue
        cx, cz = sredina(p)
        if any(math.hypot(cx - a, cz - b) < 12 for a, b in osm): continue
        if any(do_linije(cx, cz, t) < 5.0 for t in ceste): continue
        q = [[round(float(x), 2), round(float(z), 2)] for x, z in pravougaonik(p)]
        van.append({'points': q, 'height': visina('ms_%d_%d' % (round(cx), round(cz)), A)})
os.makedirs(os.path.join(KORIJEN, 'data', 'opcina'), exist_ok=True)
json.dump(van, open(os.path.join(KORIJEN, 'data', 'opcina', 'ms-%s.json' % ime), 'w', encoding='utf-8'))
print('kuća', len(van))
