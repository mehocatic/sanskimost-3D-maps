"""Faza 4 - kontrolna mapa prije Blendera (traje sekunde, scena minute).

Sjenčeni teren, zgrade obojene po visini, ceste, voda, stabla, svjetiljke i kontrolne tačke.
Hvata pogrešan okvir, sloj koji fali ili srušene visine dok je ispravka jeftina.
Izlaz: generator/build/<okvir>/provjera.png
"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from zajedno import *

k = konfig(); o = okvir(k)
pod = citaj(izlaz(o['ime'], 'podaci.json')); ceste = citaj(izlaz(o['ime'], 'ceste.json'))
ok = citaj(izlaz(o['ime'], 'okolina.json'))
t = np.load(izlaz(o['ime'], 'teren.npz')); H = t['H']; C = t['C']; S = float(t['korak'])
x0 = float(t['x0']); z0 = float(t['z0']); KL = json.loads(str(t['klase']))
ext = [x0, x0 + S * (H.shape[1] - 1), z0 + S * (H.shape[0] - 1), z0]

fig, ax = plt.subplots(figsize=(12, 12), dpi=110)
gy, gx = np.gradient(H.astype(float), S); sjena = np.clip(0.75 - (gx * 0.7 - gy * 0.7) * 1.5, 0.2, 1)
ax.imshow(H, extent=ext, cmap='terrain', vmin=float(H.min()) - 2, vmax=float(H.max()) + 4, interpolation='bilinear')
ax.imshow(sjena, extent=ext, cmap='gray', alpha=0.35, interpolation='bilinear')
voda = np.ma.masked_where(C != KL['voda'], C); ax.imshow(voda, extent=ext, cmap='Blues', vmin=0, vmax=2, alpha=0.8)
cs = ax.contour(np.linspace(ext[0], ext[1], H.shape[1]), np.linspace(ext[3], ext[2], H.shape[0]), H,
                levels=np.arange(150, 175, 1), colors='k', linewidths=0.3, alpha=0.5)
ax.clabel(cs, fmt='%d', fontsize=6)
seg = [np.array(c['tacke'])[:, :2] for c in ceste]
ax.add_collection(LineCollection(seg, colors=['#444' if not c['most'] else '#c00' for c in ceste],
                                 linewidths=[max(0.6, c['sirina'] / 3) for c in ceste], alpha=0.8))
hs = [b['height'] for b in pod['buildings']]
pc = PolyCollection([b['points'] for b in pod['buildings']], array=np.array(hs), cmap='plasma', edgecolors='k', linewidths=0.2)
ax.add_collection(pc); fig.colorbar(pc, ax=ax, shrink=0.6, label='visina zgrade (m)')
st = np.array([[s[0], s[1]] for s in ok['stabla']]) if ok['stabla'] else np.zeros((0, 2))
ax.scatter(st[:, 0], st[:, 1], s=4, c='#1b6e1b', alpha=0.7, label='stabla (%d)' % len(st))
rs = np.array(ok['rasvjeta']); ax.scatter(rs[:, 0], rs[:, 1], s=6, c='orange', label='rasvjeta (%d)' % len(rs))
for tc in citaj(putanja(k['izvori']['kontrolne_tacke']))['tacke']:
    x, z = u_lokalno(k, tc['lat'], tc['lon'])
    ax.plot(x, z, 'r^' if tc['vrsta'] == 'tlo' else 'ms', ms=6)
    ax.annotate('%d' % tc['a'], (x, z), fontsize=7, color='r', xytext=(3, 3), textcoords='offset points')
zd = o['zona_detalja']; ax.add_patch(plt.Circle(zd['centar'], zd['radijus'], fill=False, ls='--', color='k'))
ax.plot(0, 0, 'k*', ms=12)
ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_aspect('equal')
ax.set_title('%s - %s: %d zgrada, %d cesta (crveni trokuti: Street View visine)' % (k['ime'], o['ime'], len(hs), len(ceste)))
ax.legend(loc='lower right', fontsize=8)
fig.savefig(izlaz(o['ime'], 'provjera.png'), bbox_inches='tight'); log('spremljeno', izlaz(o['ime'], 'provjera.png'))
