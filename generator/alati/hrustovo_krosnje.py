"""Maska krošnji oko sportskog centra Hrustovo sa Google satelita (z19), da raslinje stoji samo gdje ga satelit pokazuje.

python generator/alati/hrustovo_krosnje.py [slika.jpg]   (bez argumenta skida 5 x 5 pločica)
Izlaz: data/opcina/hrustovo-sport-krosnje.npz (maska 1280 x 1280, Xc, Zc, M: lokalno središte i metara po pikselu).
Krošnja = tamna i izrazito teksturirana zelena površina, bez sitnih mrlja. Sjene zgrada ostaju djelimično, zato modul još
izbacuje pojas oko tlocrta kuća.
"""
import io, math, os, sys, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
KOR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(KOR, 'generator', 'faze'))
from zajedno import konfig, u_lokalno

Z, TX, TY, R = 19, 286492, 189271, 2
if len(sys.argv) > 1:
    im = Image.open(sys.argv[1]).convert('RGB')
else:
    im = Image.new('RGB', (256 * (2 * R + 1),) * 2)
    for i in range(-R, R + 1):
        for j in range(-R, R + 1):
            d = urllib.request.urlopen(urllib.request.Request('https://mt1.google.com/vt/lyrs=s&x=%d&y=%d&z=%d' % (TX + i, TY + j, Z), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
            im.paste(Image.open(io.BytesIO(d)), ((i + R) * 256, (j + R) * 256))
a = np.asarray(im).astype(float); lum = a.mean(2)
sm = ndi.uniform_filter(lum, 5); sd = np.sqrt(np.maximum(ndi.uniform_filter(lum ** 2, 7) - ndi.uniform_filter(lum, 7) ** 2, 0))
m = (sm < 62) & (sd > 9) & (a[..., 1] >= a[..., 0] - 8)
m = ndi.binary_closing(ndi.binary_opening(m), iterations=2)
m = ndi.binary_opening(m, structure=np.ones((5, 5)))
n = 2 ** Z
la = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (TY + .5) / n)))); lo = (TX + .5) / n * 360 - 180
Xc, Zc = u_lokalno(konfig(), la, lo)
np.savez_compressed(os.path.join(KOR, 'data', 'opcina', 'hrustovo-sport-krosnje.npz'), m=m, Xc=Xc, Zc=Zc, M=156543.03 / 2 ** Z * math.cos(math.radians(la)))
print('krošnje %.1f %%' % (100 * m.mean()), Xc, Zc)
