"""Popis džamija i mesdžida općine Sanski Most: OSM (Overpass, izvoz u izvjestaj/osm_dzamije.json) naspram onoga što je na karti.

Pokretanje (običan Python, bez Blendera):  python generator/alati/popis_dzamija.py
Piše izvjestaj/dzamije_popis.json; tabela za čitanje je izvjestaj/dzamije-popis.md.
Granica općine je OSM relacija 2528261 (izvjestaj/granica_opcine.json).
"""
import json, math, os, sys
KOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
IZV = os.path.join(KOR, 'izvjestaj')
sys.path.insert(0, os.path.join(KOR, 'generator', 'opcina'))
from dzamije_sela import SELA, POSEBNE

# gradske džamije sa svojim modelima (OSM id -> naziv modela); Hamza-begova je ručni model iz Centar.blend
GRAD = {'w614520946': 'Zdena (znamenitosti/dzamije.py)', 'w294800384': 'Šehovci (znamenitosti/dzamije.py)',
        'w346175347': 'džamija bosanskih muhadžira (znamenitosti/dzamije.py)', 'w387996518': 'Podbriježje (znamenitosti/dzamije.py)',
        'w346178044': 'Hamza-begova (ručni model iz Centar.blend)'}
# ostrva s vlastitim modelima (opcina/majdan.py, opcina/kamengrad.py) i OSM tačka bez objekta na satelitu
OSTRVA = {'w447353526': 'ostrvo Stari Majdan (opcina/majdan.py, džamija s kupolom)', 'w447355423': 'ostrvo Stari Majdan (opcina/majdan.py, Gornji Utriš)',
          'w292142674': 'ostrvo Kamengrad (opcina/kamengrad.py, džamija sultana Mehmeda Fatiha)', 'n519029537': 'ostrvo Kamengrad (opcina/kamengrad.py, musalla)',
          'w1550136994': 'NEMA OBJEKTA: šuma na obali Sane, satelit 2026-12-12 (dzamije_sela.BEZ_OBJEKTA)'}


def udaljenost(a, b):
    return math.hypot((a[1] - b[1]) * 111320 * math.cos(math.radians(a[0])), (a[0] - b[0]) * 111320)


def granica():
    rel = json.load(open(os.path.join(IZV, 'granica_opcine.json')))['elements'][0]
    seg = [[(p['lat'], p['lon']) for p in m['geometry']] for m in rel['members'] if m['type'] == 'way' and m['role'] == 'outer']
    prsten = seg.pop(0)
    while seg:
        for i, s in enumerate(seg):
            if s[0] == prsten[-1]: prsten += s[1:]
            elif s[-1] == prsten[-1]: prsten += s[::-1][1:]
            elif s[-1] == prsten[0]: prsten = s[:-1] + prsten
            elif s[0] == prsten[0]: prsten = s[::-1][:-1] + prsten
            else: continue
            seg.pop(i); break
        else: raise SystemExit('granica se ne spaja')
    return prsten


def unutra(p, prsten):
    y, x = p; u = False
    for (y1, x1), (y2, x2) in zip(prsten, prsten[1:] + prsten[:1]):
        if (x1 > x) != (x2 > x) and y < (y2 - y1) * (x - x1) / (x2 - x1) + y1: u = not u
    return u


def main():
    pr = granica()
    mod = {ime: p for ime, (p, _) in SELA.items()}; mod.update(POSEBNE)
    redovi = []
    for e in json.load(open(os.path.join(IZV, 'osm_dzamije.json')))['elements']:
        t = e.get('tags', {})
        p = (e.get('lat') or e['center']['lat'], e.get('lon') or e['center']['lon'])
        oid = e['type'][0] + str(e['id'])
        r = {'osm': oid, 'ime': t.get('name', ''), 'lat': round(p[0], 6), 'lon': round(p[1], 6), 'u_opcini': unutra(p, pr), 'vjera': t.get('religion', '')}
        if oid in GRAD: r.update(stanje='ima', model=GRAD[oid])
        elif oid in OSTRVA: r.update(stanje='nema objekta' if oid == 'w1550136994' else 'ima', model=OSTRVA[oid])
        else:
            ime, dd = min(((i, udaljenost(p, q)) for i, q in mod.items()), key=lambda z: z[1])
            if dd < 70: r.update(stanje='ima', model=f'dzamije_sela: {ime} ({dd:.0f} m od OSM tačke)')
            else: r.update(stanje='fali' if r['u_opcini'] else 'izvan općine', najblize=f'{ime} {dd:.0f} m')
        redovi.append(r)
    json.dump(redovi, open(os.path.join(IZV, 'dzamije_popis.json'), 'w'), ensure_ascii=False, indent=1)
    bez_osm = [i for i, q in mod.items() if min(udaljenost(q, (r['lat'], r['lon'])) for r in redovi) > 70]
    print('u dzamije_sela.py, a nema ih u OSM-u:', bez_osm)
    for r in sorted(redovi, key=lambda r: (not r['u_opcini'], r['stanje'], r['lat'])):
        print(r['osm'], 'OPĆINA' if r['u_opcini'] else 'van   ', r['stanje'], r['lat'], r['lon'], r['ime'] or '-', '|', r.get('model') or r.get('najblize'))


if __name__ == '__main__': main()
