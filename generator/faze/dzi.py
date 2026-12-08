"""Faza dzi: za svaki ugao pogleda spaja renderovane pločice u jednu sliku i pravi Deep Zoom
(DZI) piramidu za OpenSeadragon (kao sarajevo.mapa.ba).

Ulaz:  generator/build/<okvir>/plocice/a<azimut>/*.png i projekcija.json, teren.npz
Izlaz: public/mapa/<okvir>-<azimut>.dzi, <okvir>-<azimut>_files/<nivo>/<kolona>_<red>.webp,
       public/mapa/<okvir>.json (pogledi s projekcijom, granica zuma)
"""
import math, shutil
import numpy as np
from PIL import Image
from zajedno import *

k = konfig(); o = okvir(k); K = k['karta']
cilj = putanja(K['izlaz']); os.makedirs(cilj, exist_ok=True)
pogledi = []
NOC = os.environ.get('NOC') == '1'
POD = uz_varijantu('plocice')
PREFIKS = uz_varijantu(o['ime'])
for azimut in K['azimuti']:
    pod = 'a%03d' % azimut
    pr = citaj(izlaz(o['ime'], POD, pod, 'projekcija.json')); T = pr['plocica']
    W, H = pr['sirina_px'], pr['visina_px']
    # mozaik u memorijski mapiranom nizu (slika cijelog grada ne stane u RAM kao PIL slika)
    mozaik = np.lib.format.open_memmap(izlaz(o['ime'], POD, pod, 'mozaik.npy'), mode='w+', dtype=np.uint8, shape=(H, W, 4))
    for r in range(pr['redova']):
        for c in range(pr['kolona']):
            mozaik[r * T:(r + 1) * T, c * T:(c + 1) * T] = np.asarray(Image.open(izlaz(o['ime'], POD, pod, 'r%02d_k%02d.png' % (r, c))).convert('RGBA'))
    ime = '%s-%d' % (PREFIKS, azimut)
    fdir = os.path.join(cilj, ime + '_files')
    if os.path.exists(fdir): shutil.rmtree(fdir)
    TS = K['dzi_plocica']; OV = K['dzi_preklop']; FMT = K['format']; Q = K['kvalitet']
    maxn = math.ceil(math.log2(max(W, H))); n_plocica = 0
    nivo_img = mozaik
    for nivo in range(maxn, -1, -1):
        h, w = nivo_img.shape[:2]
        d = os.path.join(fdir, str(nivo)); os.makedirs(d)
        for kx in range(math.ceil(w / TS)):
            for ky in range(math.ceil(h / TS)):
                x0 = kx * TS - (OV if kx else 0); y0 = ky * TS - (OV if ky else 0)
                x1 = min(w, (kx + 1) * TS + OV); y1 = min(h, (ky + 1) * TS + OV)
                Image.fromarray(np.ascontiguousarray(nivo_img[y0:y1, x0:x1])).save(os.path.join(d, '%d_%d.%s' % (kx, ky, FMT)), quality=Q)
                n_plocica += 1
        if nivo == 0: break
        # sljedeći nivo: pola veličine, prosjek 2 x 2 piksela, u trakama od 512 redova
        h2, w2 = math.ceil(h / 2), math.ceil(w / 2)
        manji = np.lib.format.open_memmap(izlaz(o['ime'], POD, pod, 'nivo_%d.npy' % (nivo - 1)), mode='w+', dtype=np.uint8, shape=(h2, w2, 4))         if h2 * w2 > 4e6 else np.zeros((h2, w2, 4), np.uint8)
        for y in range(0, h, 1024):
            traka = np.asarray(nivo_img[y:y + 1024], dtype=np.float32)
            if traka.shape[0] % 2: traka = np.concatenate([traka, traka[-1:]], 0)
            if traka.shape[1] % 2: traka = np.concatenate([traka, traka[:, -1:]], 1)
            blokovi = traka.reshape(traka.shape[0] // 2, 2, traka.shape[1] // 2, 2, 4)
            novi = blokovi.mean((1, 3))
            if NOC:                              # noću: sitna svjetla ne smiju nestati pri umanjivanju
                svijetlo = np.clip(blokovi.max((1, 3))[..., :3] - novi[..., :3] - 24, 0, None)
                novi[..., :3] += 0.45 * svijetlo
            manji[y // 2:y // 2 + traka.shape[0] // 2] = np.clip(novi, 0, 255).round().astype(np.uint8)
        nivo_img = manji
    with open(os.path.join(cilj, ime + '.dzi'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<Image xmlns="http://schemas.microsoft.com/deepzoom/2008" '
                'Format="%s" Overlap="%d" TileSize="%d"><Size Width="%d" Height="%d"/></Image>\n' % (FMT, OV, TS, W, H))

    dan = '%s-%d.dzi' % (o['ime'], azimut)
    pogledi.append({'azimut': azimut, 'dzi': dan, 'sirina': W, 'visina': H,
                    **{n: pr[n] for n in ('m_po_pikselu', 'centar', 'desno', 'gore', 'u0', 'v1')}})
    log('DZI', ime, W, 'x', H, '| nivoa', maxn + 1, '| pločica', n_plocica)

# srednja visina tla: stranica po njoj prenosi središte pogleda pri okretanju
tlo = float(np.median(np.load(izlaz(o['ime'], 'teren.npz'))['H'])) - k['z_ref']
noc = all(os.path.exists(os.path.join(cilj, '%s-noc-%d.dzi' % (o['ime'], a))) for a in K['azimuti'])
if os.environ.get('ZIMA') != '1': pisi(os.path.join(cilj, o['ime'] + '.json'), {
    'noc': noc,
    'okvir': o['ime'], 'tlo': round(tlo, 2), 'zum_m_po_pikselu': K['zum_m_po_pikselu'], 'pogledi': pogledi,
    'atribucija': '© OpenStreetMap contributors; Microsoft Building Footprints (ODbL); Copernicus DEM; Contains modified Copernicus Sentinel data 2026; Canopy height: Meta & World Resources Institute (CC BY 4.0)'})
