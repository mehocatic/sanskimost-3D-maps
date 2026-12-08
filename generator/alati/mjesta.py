"""Popis mjesta i ulica za pretragu na /mapa (public/mapa/mjesta.json).

python generator/alati/mjesta.py [teren.npz]
Ulaz:  public/data/city.json (OSM tačke i ceste), teren grada (generator/build/grad/teren.npz)
Izlaz: [{n: naziv, k: kategorija, p: [x, y, z]}], u istim koordinatama kao projekcija pogleda.
"""
import json, math, os, sys
import numpy as np

KOR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
k = json.load(open(os.path.join(KOR, 'generator', 'config', 'sanski-most.json'), encoding='utf-8'))
grad = json.load(open(os.path.join(KOR, 'public', 'data', 'city.json'), encoding='utf-8'))
t = np.load(sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOR, 'generator', 'build', 'grad', 'teren.npz'))
H, X0, Z0, KORAK = t['H'], float(t['x0']), float(t['z0']), float(t['korak'])


def tacka(x, z):
    i = int(np.clip(round((z - Z0) / KORAK), 0, H.shape[0] - 1)); j = int(np.clip(round((x - X0) / KORAK), 0, H.shape[1] - 1))
    return [round(float(x), 1), round(float(-z), 1), round(float(H[i, j]) - k['z_ref'], 1)]


# vrsta iz OSM-a -> kategorija na stranici
VRSTE = {
    'znamenitost': 'townhall post_office bridge fountain cinema hotel public hostel motel library bus_station',
    'priroda': 'park river stream water sand beach',
    'vjera': 'place_of_worship cemetery',
    'obrazovanje': 'school kindergarten',
    'zdravlje': 'clinic hospital pharmacy dentist doctors',
    'sport': 'sports_centre stadium pitch sports_hall fitness_centre',
    'ugostiteljstvo': 'restaurant cafe bar nightclub fast_food',
    'usluge': 'supermarket mall convenience fuel bank',
}
KATEGORIJA = {v: kat for kat, vrste in VRSTE.items() for v in vrste.split()}
# OSM imena koja na karti ne pomažu: None se preskače, ostalo se preimenuje
PRESKOCI = {'79260 Sanski Most': 'Pošta', 'VK': None, 'Sanski Most': None, 'Podgrmeč': None,
            'Osnovna škola': 'Osnovna škola Prva sanska'}
PO_IMENU = [('strelište', 'sport'), ('dvorana', 'sport'), ('hotel', 'znamenitost'), ('prenoćište', 'znamenitost'),
            ('džamij', 'vjera'), ('crkv', 'vjera'), ('spomen', 'spomen'), ('memorij', 'spomen'), ('nišan', 'spomen'),
            ('most', 'znamenitost'), ('plaža', 'priroda'), ('jezero', 'priroda'), ('dom zdravlja', 'zdravlje'),
            ('apoteka', 'zdravlje'), ('stadion', 'sport'), ('biblioteka', 'znamenitost'), ('stanica', 'znamenitost'),
            ('pekara', 'ugostiteljstvo'), ('banka', 'usluge'), ('bank', 'usluge')]
# mjesta kojih u OSM tačkama nema; koordinate su lokalne (x istok, z jug), iz konfiguracije i modula
RUCNO = [('Hotel Centar', 'znamenitost', -289.5, 118.6), ('Plaža Kožara', 'priroda', 537, 1034)]

mjesta, vidjeno = [], []


def dodaj(naziv, kat, x, z, razmak=120):
    if any(n == naziv.lower() and math.hypot(x - a, z - b) < razmak for n, a, b in vidjeno): return
    vidjeno.append((naziv.lower(), x, z))
    mjesta.append({'n': naziv, 'k': kat, 'p': tacka(x, z)})


for n, kat, x, z in RUCNO: dodaj(n, kat, x, z)
for p in grad['pois']:
    ime = (p.get('name') or '').strip()
    if not ime or ime.startswith(('Parkiralište', 'Bingo Parkiralište')) or p['kind'] == 'parking' or ime.endswith('parkiralište'): continue
    if ime in PRESKOCI:
        ime = PRESKOCI[ime]
        if not ime: continue
    kat = next((kat for dio, kat in PO_IMENU if dio in ime.lower()), None)
    if p['kind'] == 'bridge' and 'most' not in ime.lower(): continue
    if p['kind'] in ('suburb', 'village', 'town'): kat = 'naselje'
    dodaj(ime, kat or KATEGORIJA.get(p['kind'], 'ostalo'), p['x'], p['z'], 500 if p['kind'] in ('river', 'stream') else 120)


# ulice: po jedna tačka, sredina najdužeg dijela
def duzina(pts): return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


ulice = {}
for r in grad['roads']:
    ime = (r.get('name') or r['tags'].get('name') or '').strip()
    if ime and (ime not in ulice or duzina(r['points']) > duzina(ulice[ime])): ulice[ime] = r['points']
for ime, pts in ulice.items():
    pola, s = duzina(pts) / 2, 0.0
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        if s + d >= pola:
            f = (pola - s) / d if d else 0
            dodaj(ime, 'znamenitost' if 'most' in ime.lower() else 'ulica', a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            break
        s += d

mjesta.sort(key=lambda m: m['n'])
with open(os.path.join(KOR, k['karta']['izlaz'], 'mjesta.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(mjesta, f, ensure_ascii=False, separators=(',', ':'))
br = {}
for m in mjesta: br[m['k']] = br.get(m['k'], 0) + 1
print('[mjesta]', len(mjesta), br)
