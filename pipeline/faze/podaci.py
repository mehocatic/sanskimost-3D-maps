"""Faza 1 - podaci: izdvaja OSM slojeve koji dodiruju aktivni okvir.

Ulaz:  public/data/city.json (OSM, već u lokalnim koordinatama; pokriva 3 x 3 km)
Izlaz: pipeline/build/<okvir>/podaci.json  (zgrade, ceste, površine, voda, drveće, rasvjeta)

Kad okvir izađe iz 3 x 3 km (Blihe, Korčanica), ovdje se umjesto city.json čita regionalni
OSM izvoz (Geofabrik) - ostale faze se ne mijenjaju.
"""
from zajedno import *

k = konfig(); o = okvir(k)
x0, x1 = o['x']; z0, z1 = o['z']; M = 30.0
d = citaj(putanja(k['izvori']['osm']))

def dodiruje(pts):
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    return min(xs) < x1 + M and max(xs) > x0 - M and min(zs) < z1 + M and max(zs) > z0 - M

van = {'okvir': o, 'izvor': k['izvori']['osm'], 'atribucija': d['meta'].get('osmAttribution')}
for sloj in ('buildings', 'roads', 'areas', 'waterways'):
    van[sloj] = [e for e in d[sloj] if dodiruje(e['points'])]
for sloj in ('trees', 'lamps'):
    van[sloj] = [p for p in d[sloj] if x0 - M < p[0] < x1 + M and z0 - M < p[1] < z1 + M]
van['pois'] = [p for p in d['pois'] if x0 - M < p['x'] < x1 + M and z0 - M < p['z'] < z1 + M]

# izvor visine po zgradi (za izvještaj): osm visina / etaže / procjena
izv = {}
for b in van['buildings']:
    s = b.get('heightSource', 'estimate'); izv[s] = izv.get(s, 0) + 1
van['izvori_visina'] = izv
pisi(izlaz(o['ime'], 'podaci.json'), van)
log('okvir', o['ime'], '| zgrada', len(van['buildings']), '| cesta', len(van['roads']),
    '| površina', len(van['areas']), '| visine', izv)
