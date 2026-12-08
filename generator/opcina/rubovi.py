"""Pretapa rub detaljnog sloja u preglednu kartu: pravi kopiju pločica s providnošću koja postepeno raste.

python generator/opcina/rubovi.py grad blihe
Ulaz:  public/mapa/<ime>-<azimut>.dzi (najdetaljniji nivo; render se ne ponavlja)
Izlaz: public/mapa/<ime>-rub-<azimut>.dzi i _files/
Maska prati teren po rubu okvira, uvučena i zamućena, pa se ne vidi ni ivica makete ni oštar rez.
"""
import math, os, shutil, sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, OVDJE)
from zajedno import konfig, okvir, citaj, log, uz_varijantu
from slojevi import MAPA, PRETAPANJE, teren, visina, na_sliku

Image.MAX_IMAGE_PIXELS = None
k = konfig(); K = k['karta']; TS = K['dzi_plocica']; OV = K['dzi_preklop']
UMANJI = 8                                   # maska se računa na osmini rezolucije


def ucitaj(ime):
    """najdetaljniji nivo DZI slike kao niz u memoriji"""
    r = ET.parse(os.path.join(MAPA, ime + '.dzi')).getroot()
    W, H = int(r[0].get('Width')), int(r[0].get('Height')); nivo = math.ceil(math.log2(max(W, H)))
    a = np.zeros((H, W, 4), np.uint8)               # cijeli grad je oko 1 GB
    for kx in range(math.ceil(W / TS)):
        for ky in range(math.ceil(H / TS)):
            t = np.asarray(Image.open(os.path.join(MAPA, ime + '_files', str(nivo), '%d_%d.webp' % (kx, ky))).convert('RGBA'))
            x0 = kx * TS - (OV if kx else 0); y0 = ky * TS - (OV if ky else 0)
            a[y0:y0 + t.shape[0], x0:x0 + t.shape[1]] = t
    return a


def maska(ime, pogled, W, H):
    uvuci, sirina = PRETAPANJE[ime]
    o = okvir(k, ime); t = teren(ime)
    d = uvuci + sirina / 2
    xa, xb = o['x'][0] + d, o['x'][1] - d; za, zb = o['z'][0] + d, o['z'][1] - d
    rub = [(x, za) for x in np.arange(xa, xb, 20)] + [(xb, z) for z in np.arange(za, zb, 20)] + \
          [(x, zb) for x in np.arange(xb, xa, -20)] + [(xa, z) for z in np.arange(zb, za, -20)]
    m = Image.new('L', (math.ceil(W / UMANJI), math.ceil(H / UMANJI)), 0)
    pts = [na_sliku(pogled, x, z, visina(t, x, z)) for x, z in rub]
    ImageDraw.Draw(m).polygon([(px / UMANJI, py / UMANJI) for px, py in pts], fill=255)
    # zamućenje: prelaz je širok otprilike 'sirina' metara
    return m.filter(ImageFilter.GaussianBlur(sirina / pogled['m_po_pikselu'] / UMANJI / 3.0))


def piramida(a, ime):
    H, W = a.shape[:2]
    fdir = os.path.join(MAPA, ime + '_files')
    if os.path.exists(fdir): shutil.rmtree(fdir)
    maxn = math.ceil(math.log2(max(W, H)))
    for nivo in range(maxn, -1, -1):
        h, w = a.shape[:2]
        d = os.path.join(fdir, str(nivo)); os.makedirs(d)
        for kx in range(math.ceil(w / TS)):
            for ky in range(math.ceil(h / TS)):
                t = np.ascontiguousarray(a[ky * TS - (OV if ky else 0):min(h, (ky + 1) * TS + OV), kx * TS - (OV if kx else 0):min(w, (kx + 1) * TS + OV)])
                if t[..., 3].max() == 0: t = np.zeros_like(t)
                Image.fromarray(t).save(os.path.join(d, '%d_%d.webp' % (kx, ky)), quality=K['kvalitet'])
        if nivo == 0: break
        im = Image.fromarray(np.ascontiguousarray(a)).resize((math.ceil(w / 2), math.ceil(h / 2)), Image.BOX)
        a = np.asarray(im)
    with open(os.path.join(MAPA, ime + '.dzi'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<Image xmlns="http://schemas.microsoft.com/deepzoom/2008" '
                'Format="webp" Overlap="%d" TileSize="%d"><Size Width="%d" Height="%d"/></Image>\n' % (OV, TS, W, H))


for ime in sys.argv[1:]:
    for pogled in citaj(os.path.join(MAPA, ime + '.json'))['pogledi']:
        az = pogled['azimut']
        a = ucitaj('%s-%d' % (uz_varijantu(ime), az)); H, W = a.shape[:2]
        m = maska(ime, pogled, W, H)
        for y in range(0, H, 1024):
            h = min(1024, H - y)
            traka = m.crop((0, y // UMANJI, m.width, math.ceil((y + h) / UMANJI))).resize((m.width * UMANJI, math.ceil(h / UMANJI) * UMANJI), Image.BILINEAR)
            tr = np.asarray(traka, np.uint16)[:h, :W]
            a[y:y + h, :, 3] = (a[y:y + h, :, 3].astype(np.uint16) * tr // 255).astype(np.uint8)
        piramida(a, '%s-rub-%d' % (uz_varijantu(ime), az))
        log(ime, az, W, 'x', H)
