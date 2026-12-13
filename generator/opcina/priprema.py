"""Pregled općine: iz preuzetih izvora pravi mrežu terena i pojednostavljene podatke.

python generator/opcina/priprema.py
Ulaz:  generator/build/opcina/izvori/{dem.tif, worldcover.tif, osm-*.osm.gz}
Izlaz: generator/build/opcina/{teren.npz, podaci.json}
Izvori: Copernicus DEM GLO-30, ESA WorldCover 2021, © OpenStreetMap contributors (ODbL).
"""
import glob, gzip, math, os, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, okvir, izlaz, pisi, log, u_lokalno, R_ZEMLJE

Image.MAX_IMAGE_PIXELS = None
k = konfig(); o = okvir(k, 'opcina')
IZV = izlaz('opcina', 'izvori')
LA0, LO0 = k['sidro']['lat'], k['sidro']['lon']


def u_geo(x, z):
    """lokalno (nizovi) -> lat, lon"""
    lat = LA0 - np.degrees(z / R_ZEMLJE)
    lon = LO0 + np.degrees(x / (R_ZEMLJE * math.cos(math.radians(LA0))))
    return lat, lon


class Dem:
    def __init__(s):
        im = Image.open(os.path.join(IZV, 'dem.tif'))
        _, _, _, s.zapad, s.sjever, _ = im.tag_v2[33922]
        s.dlon, s.dlat, _ = im.tag_v2[33550]
        s.a = np.asarray(im, dtype=np.float32)

    def __call__(s, x, z):
        lat, lon = u_geo(x, z)
        px = (lon - s.zapad) / s.dlon; py = (s.sjever - lat) / s.dlat
        i = np.clip(np.floor(px).astype(int), 0, s.a.shape[1] - 2); j = np.clip(np.floor(py).astype(int), 0, s.a.shape[0] - 2)
        fx = px - i; fy = py - j
        gore = s.a[j, i] * (1 - fx) + s.a[j, i + 1] * fx
        dolje = s.a[j + 1, i] * (1 - fx) + s.a[j + 1, i + 1] * fx
        return gore * (1 - fy) + dolje * fy


def pokrivac(x, z):
    """klasa ESA WorldCover (10 drveće, 20 grmlje, 30 trava, 40 njive, 50 izgrađeno, 60 golo, 80 voda)"""
    im = Image.open(os.path.join(IZV, 'worldcover.tif'))
    lat, lon = u_geo(x, z)
    col = ((lon - 15.0) * 12000).astype(int); row = ((45.0 - lat) * 12000).astype(int)
    c0, c1, r0, r1 = col.min(), col.max() + 1, row.min(), row.max() + 1
    a = np.asarray(im.crop((int(c0), int(r0), int(c1), int(r1))))
    return a[row - r0, col - c0]


def citaj_osm():
    cvor, put = {}, {}
    slapovi = []
    for f in sorted(glob.glob(os.path.join(IZV, 'osm-*.osm.gz'))):
        with gzip.open(f, 'rb') as g:
            for _, e in ET.iterparse(g):
                if e.tag == 'node':
                    cvor[e.get('id')] = (float(e.get('lat')), float(e.get('lon')))
                    t = {c.get('k'): c.get('v') for c in e.findall('tag')}
                    if t.get('waterway') == 'waterfall': slapovi.append((e.get('id'), t.get('name', '')))
                    e.clear()
                elif e.tag == 'way':
                    put[e.get('id')] = ([c.get('ref') for c in e.findall('nd')], {c.get('k'): c.get('v') for c in e.findall('tag')})
                    e.clear()
    return cvor, put, slapovi


def main():
    S = float(o['korak'])
    xs = np.arange(o['x'][0], o['x'][1] + S, S); zs = np.arange(o['z'][0], o['z'][1] + S, S)
    X, Z = np.meshgrid(xs, zs)
    dem = Dem()
    samo = sys.argv[1:]   # python priprema.py deponija: samo ta ostrva (teren.npz i podaci.json opcine ostaju kakvi jesu)
    if not samo:
        H = dem(X, Z)
        C = pokrivac(X, Z).astype(np.uint8)
        np.savez_compressed(izlaz('opcina', 'teren.npz'), H=H.astype(np.float32), C=C, x0=xs[0], z0=zs[0], korak=S)
        log('teren', H.shape, 'visine %.0f - %.0f m' % (H.min(), H.max()))

    # detaljna ostrva: ista dva izvora (reljef i pokrivač), samo gušća mreža
    OSTRVA = ('blihe', 'bobijasko-oko', 'korcanica', 'kamengrad', 'stadion-rudara', 'dabarska', 'hrustovacka', 'stari-majdan', 'mostisce', 'slapovi-sanice', 'mulez', 'jama-zvecarka', 'hrastova-glavica',
                'kerkezova', 'dvogrla', 'celic', 'japra-izvor', 'kop-majdan', 'deponija', 'usorci', 'pancic', 'hrustovo', 'hrustovo-sport', 'vrhpolje', 'vrhpolje-most', 'vrhpolje-mezarje', 'izletiste-vrse')
    for ime in [i for i in OSTRVA if not samo or i in samo]:
        oo = okvir(k, ime); s = float(oo['korak'])
        ox = np.arange(oo['x'][0], oo['x'][1] + s, s); oz = np.arange(oo['z'][0], oo['z'][1] + s, s)
        OX, OZ = np.meshgrid(ox, oz)
        np.savez_compressed(izlaz(ime, 'teren.npz'), H=dem(OX, OZ).astype(np.float32), C=pokrivac(OX, OZ).astype(np.uint8), x0=ox[0], z0=oz[0], korak=s)

    if samo: return log('teren ostrva', samo)
    cvor, put, slapovi = citaj_osm()
    def tacke(refs):
        return [[round(v, 1) for v in u_lokalno(k, *cvor[r])] for r in refs if r in cvor]
    def unutra(p):
        return any(o['x'][0] <= x <= o['x'][1] and o['z'][0] <= z <= o['z'][1] for x, z in p)
    ceste, vode, jezera, zgrade = [], [], [], []
    for wid, (refs, t) in put.items():
        p = tacke(refs)
        if len(p) < 2 or not unutra(p): continue
        if 'highway' in t: ceste.append({'v': t['highway'], 't': p})
        elif t.get('waterway') in ('river', 'stream'): vode.append({'v': t['waterway'], 'ime': t.get('name', ''), 't': p})
        elif t.get('natural') == 'water' or t.get('waterway') == 'riverbank':
            if refs[0] == refs[-1]: jezera.append(p)
        elif 'building' in t and len(p) > 3: zgrade.append(p)
    sl = [{'ime': ime, 't': [round(v, 1) for v in u_lokalno(k, *cvor[i])]} for i, ime in slapovi]
    pisi(izlaz('opcina', 'podaci.json'), {'ceste': ceste, 'vode': vode, 'jezera': jezera, 'zgrade': zgrade, 'slapovi': sl})
    log('ceste', len(ceste), '| vode', len(vode), '| jezera', len(jezera), '| zgrade', len(zgrade), '| slapovi', sl)


if __name__ == '__main__':
    main()
