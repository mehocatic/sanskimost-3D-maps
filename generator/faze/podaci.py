"""Faza 1 - podaci: izdvaja OSM slojeve koji dodiruju aktivni okvir.

Ulaz:  izvori.osm iz konfiguracije (data/osm/prosirenje/karta.json: OSM u lokalnim koordinatama, oko 5,1 x 4,4 km;
       gradi ga scripts/import_osm.py s --bounds, vidi data/osm/README.md)
Izlaz: generator/build/<okvir>/podaci.json  (zgrade, ceste, površine, voda, drveće, rasvjeta)

Za još veći okvir (Blihe, Korčanica) potreban je regionalni OSM izvoz - ostale faze se ne mijenjaju.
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

# visine: 1) ručno provjerene etaže (Street View, autor) po OSM id-u, 2) pravilo za izdužene stambene
# blokove u gradu (OSM nema etaže, a procjena od 6-10 m ih prikazuje kao kuće), 3) ostalo kao u city.json
V = k.get('visine', {}); rucno = V.get('etaze_rucno', {}); bl = V.get('blokovi')
import math
def _pov(p): return abs(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2)
def _sirina(p):   # najmanja širina opisanog pravougaonika
    best = 1e9
    for i in range(len(p)):
        (ax, az), (bx, bz) = p[i - 1], p[i]; L = math.hypot(bx - ax, bz - az)
        if L < 0.5: continue
        ux, uz = (bx - ax) / L, (bz - az) / L
        ac = [-(x - ax) * uz + (z - az) * ux for x, z in p]; best = min(best, max(ac) - min(ac))
    return best
for b in van['buildings']:
    if b['id'] in rucno:
        e = rucno[b['id']]; b['height'] = round(e['etaze'] * V.get('visina_etaze', 3.0) + 1.2, 1); b['heightSource'] = 'ručno: ' + e.get('izvor', '')
        continue
    if not bl or b.get('heightSource') != 'estimate' or b['kind'] not in bl['vrste']: continue
    if any(r in (b.get('name') or '').lower() for r in bl['iskljuci_ime']): continue
    a = _pov(b['points']); w = _sirina(b['points'])
    cx = sum(p[0] for p in b['points']) / len(b['points']); cz = sum(p[1] for p in b['points']) / len(b['points'])
    if bl['povrsina'][0] <= a <= bl['povrsina'][1] and bl['sirina'][0] <= w <= bl['sirina'][1] and math.hypot(cx, cz) <= bl['radijus']             and a / (w * w) >= bl['izduzenost']:
        b['height'] = round(bl['etaze'] * V.get('visina_etaze', 3.0) + 1.2, 1); b['heightSource'] = 'pravilo: stambeni blok'
# panelni blokovi: poseban izgled (zgrade.py), najmanje zadani broj etaža
PN = k.get('paneli')
for b in van['buildings'] if PN else []:
    if any(r in (b.get('name') or '').lower() for r in (bl or {}).get('iskljuci_ime', []) + ['vrtić', 'vrtic']): continue
    if b['kind'] not in ('yes', 'apartments', 'residential') or b['id'] in PN.get('osim', []): continue
    a = _pov(b['points']); w = _sirina(b['points'])
    cx = sum(p[0] for p in b['points']) / len(b['points']); cz = sum(p[1] for p in b['points']) / len(b['points'])
    if any(math.hypot(cx - x, cz - z) <= r for x, z, r in PN['mjesta']) and PN['povrsina'][0] <= a <= PN['povrsina'][1] \
            and PN['sirina'][0] <= w <= PN['sirina'][1] and a / (w * w) >= PN['izduzenost']:
        b['stil'] = 'panel'; b['height'] = max(float(b.get('height') or 0), PN['etaze'] * V.get('visina_etaze', 3.0) + 1.2)
        log('panel', b['id'], 'x %.0f z %.0f' % (cx, cz), '%.0f m2' % a)
# industrijske hale: poseban izgled (zgrade.py)
HL = {e['id'] for e in k.get('hale', {}).get('zgrade', [])} | set(k.get('stil_hala', {}).get('zgrade', []))
for b in van['buildings']:
    if b['id'] in HL: b['stil'] = 'hala'; b['height'] = max(float(b.get('height') or 0), 8.0)
# zgrade po satelitu i Street Viewu (konfiguracija dodane_zgrade): ulaze u podatke kao OSM zgrade
OBLIK = {'cetverovodni': 'hipped', 'dvije_vode': 'gabled', 'ravan': 'flat'}
for e in k.get('dodane_zgrade', {}).get('zgrade', []):
    if not dodiruje(e['tlocrt']): continue
    b = {'id': e['id'], 'kind': 'yes', 'points': e['tlocrt'], 'height': e['visina'], 'heightSource': 'ručno: satelit i Street View',
         'tags': {'building': 'yes', 'roof:shape': OBLIK[e.get('krov_oblik', 'cetverovodni')]}, 'detalj': True}
    for kljuc in ('fasada', 'krov', 'staklo'):
        if kljuc in e: b[kljuc] = e[kljuc]
    van['buildings'].append(b)
# kuće kojih nema u OSM-u: Microsoftovi tlocrti sa satelita (priprema: generator/alati/ms_tlocrti.py)
MS = k['izvori'].get('ms_tlocrti')
for e in citaj(putanja(MS)) if MS else []:
    if not dodiruje(e['points']): continue
    van['buildings'].append({'id': e['id'], 'kind': 'yes', 'points': e['points'], 'height': e['height'],
                             'heightSource': 'procjena: MS tlocrt', 'tags': {'building': 'yes'}})
# ceste kojih više nema (npr. na parceli nove trgovine), po OSM id-u: konfiguracija uklonjene_ceste
NEMA = set(k.get('uklonjene_ceste', {}).get('ceste', {}))
van['roads'] = [r for r in van['roads'] if r['id'] not in NEMA]
# površine čija vrsta u OSM-u ne odgovara terenu (npr. cijela parcela mljekare kao jedna siva ploha),
# po OSM id-u: konfiguracija povrsine_vrste.povrsine
VRSTE = k.get('povrsine_vrste', {}).get('povrsine', {})
for a in van['areas']:
    if a['id'] in VRSTE: a['kind'] = VRSTE[a['id']]['vrsta']
# izvor visine po zgradi (za izvještaj): osm visina / etaže / procjena / ručno / pravilo
izv = {}
for b in van['buildings']:
    s = b.get('heightSource', 'estimate'); izv[s] = izv.get(s, 0) + 1
van['izvori_visina'] = izv
pisi(izlaz(o['ime'], 'podaci.json'), van)
log('okvir', o['ime'], '| zgrada', len(van['buildings']), '| cesta', len(van['roads']),
    '| površina', len(van['areas']), '| visine', izv)
