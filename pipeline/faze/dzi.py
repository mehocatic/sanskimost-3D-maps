"""Faza dzi: spaja renderovane pločice u jednu sliku i pravi Deep Zoom (DZI) piramidu za
OpenSeadragon (kao sarajevo.mapa.ba), plus oznake znamenitosti u pikselima karte.

Ulaz:  pipeline/build/<okvir>/plocice/*.png, projekcija.json, podaci.json
Izlaz: public/mapa/<okvir>.dzi, public/mapa/<okvir>_files/<nivo>/<kolona>_<red>.webp,
       public/mapa/<okvir>.json (veličina, projekcija, oznake)
"""
import math, glob, shutil
from PIL import Image
from zajedno import *

k = konfig(); o = okvir(k); K = k['karta']
pr = citaj(izlaz(o['ime'], 'projekcija.json')); T = pr['plocica']
W, H = pr['sirina_px'], pr['visina_px']
slika = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for r in range(pr['redova']):
    for c in range(pr['kolona']):
        slika.paste(Image.open(izlaz(o['ime'], 'plocice', 'r%02d_k%02d.png' % (r, c))).convert('RGBA'), (c * T, r * T))
cilj = putanja(K['izlaz']); os.makedirs(cilj, exist_ok=True)
ime = o['ime']; fdir = os.path.join(cilj, ime + '_files')
if os.path.exists(fdir): shutil.rmtree(fdir)
TS = K['dzi_plocica']; OV = K['dzi_preklop']; FMT = K['format']; Q = K['kvalitet']
maxn = math.ceil(math.log2(max(W, H))); n_plocica = 0
for nivo in range(maxn, -1, -1):
    s = 2 ** (maxn - nivo); w = max(1, math.ceil(W / s)); h = max(1, math.ceil(H / s))
    img = slika if s == 1 else slika.resize((w, h), Image.LANCZOS)
    d = os.path.join(fdir, str(nivo)); os.makedirs(d)
    for kx in range(math.ceil(w / TS)):
        for ky in range(math.ceil(h / TS)):
            x0 = kx * TS - (OV if kx else 0); y0 = ky * TS - (OV if ky else 0)
            x1 = min(w, (kx + 1) * TS + OV); y1 = min(h, (ky + 1) * TS + OV)
            img.crop((x0, y0, x1, y1)).save(os.path.join(d, '%d_%d.%s' % (kx, ky, FMT)), quality=Q)
            n_plocica += 1
with open(os.path.join(cilj, ime + '.dzi'), 'w', encoding='utf-8') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<Image xmlns="http://schemas.microsoft.com/deepzoom/2008" '
            'Format="%s" Overlap="%d" TileSize="%d"><Size Width="%d" Height="%d"/></Image>\n' % (FMT, OV, TS, W, H))

# oznake: imenovane tačke iz OSM-a u okviru, projicirane na kartu
import numpy as np
pod = citaj(izlaz(o['ime'], 'podaci.json')); t = np.load(izlaz(o['ime'], 'teren.npz'))
Ht = t['H']; S = float(t['korak']); tx0 = float(t['x0']); tz0 = float(t['z0'])
Cc = pr['centar']; De = pr['desno']; Go = pr['gore']; res = pr['m_po_pikselu']
def u_piksel(x, z):
    i = min(Ht.shape[0] - 1, max(0, int(round((z - tz0) / S)))); j = min(Ht.shape[1] - 1, max(0, int(round((x - tx0) / S))))
    p = (x - Cc[0], -z - Cc[1], float(Ht[i, j]) - pr['z_ref'] + 3 - Cc[2])
    uu = sum(a * b for a, b in zip(p, De)); vv = sum(a * b for a, b in zip(p, Go))
    return (uu - pr['u0']) / res, (pr['v1'] - vv) / res
oznake = []
xa, xb = o['x']; za, zb = o['z']
for p in pod['pois']:
    if not p.get('name') or not (xa < p['x'] < xb and za < p['z'] < zb): continue
    px, py = u_piksel(p['x'], p['z'])
    if 0 <= px < W and 0 <= py < H:
        oznake.append({'ime': p['name'], 'vrsta': p.get('kind'), 'px': round(px), 'py': round(py)})
ZNAM = [('Trg Ljiljana', 18, 194), ('Hamzibegova džamija', -169, 320), ('Gradski most', -95, 191),
        ('Hotel Sanus', -36, 140), ('BH Pošta', 70, 143), ('Općina Sanski Most', 32, 97),
        ('Park Generala Mehmeda Alagića', 14, 147), ('Vakufski tržni centar Plaza', -100, 485)]
imena_zn = {n.lower() for n, _, _ in ZNAM}
oznake = [o_ for o_ in oznake if o_['ime'].lower() not in imena_zn]   # bez duplikata znamenitosti
for n, x, z in ZNAM:
    px, py = u_piksel(x, z)
    if 0 <= px < W and 0 <= py < H: oznake.append({'ime': n, 'vrsta': 'znamenitost', 'px': round(px), 'py': round(py)})
pisi(os.path.join(cilj, ime + '.json'), {'okvir': ime, 'sirina': W, 'visina': H, 'm_po_pikselu': res,
                                         'izvor': 'pipeline (Blender, Eevee)', 'atribucija': '© OpenStreetMap contributors; Copernicus DEM; Contains modified Copernicus Sentinel data 2026',
                                         'oznake': oznake})
log('DZI', W, 'x', H, '| nivoa', maxn + 1, '| pločica', n_plocica, '| oznaka', len(oznake), '->', cilj)
