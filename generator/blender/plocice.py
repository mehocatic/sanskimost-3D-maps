"""Faza ploča: jedna velika izometrijska slika okvira, renderovana u pločicama (kao karta Sarajeva).

blender -b generator/build/<okvir>/scena.blend --python-exit-code 1 --python generator/blender/plocice.py
Kamera je ortografska, ugao i rezolucija iz konfiguracije (karta). Svaka pločica je isti pogled
pomjeren u ravni kamere, pa se spajaju bez šavova. Uz slike se sprema projekcija
(lokalne koordinate -> piksel), da stranica /mapa može postaviti oznake.
Izlaz: generator/build/<okvir>/plocice/r<red>_k<kolona>.png i projekcija.json
"""
import bpy, os, sys, json, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, okvir, izlaz, log, uz_varijantu

k = konfig(); o = okvir(k); K = k['karta']; sc = bpy.context.scene; ZR = k['z_ref']
t = np.load(izlaz(o['ime'], 'teren.npz')); hmin = float(t['H'].min()) - ZR; hmax = float(t['H'].max()) - ZR + 25
el = math.radians(K['elevacija'])
sunce = bpy.data.objects['Sunce']; sunce_rot = sunce.rotation_euler.copy()
NOC = os.environ.get('NOC') == '1'
ZIMA = os.environ.get('ZIMA') == '1'
# PODRUCJE="x0,z0,x1,z1[;x0,z0,x1,z1...]" (lokalne koordinate): renderuj samo pločice koje ti pravougaonici dodiruju (ostale ostaju iz ranijeg rendera)
PODRUCJA = [[float(a) for a in r.split(',')] for r in os.environ.get('PODRUCJE', '').split(';') if r.strip()]
OBRUB = float(os.environ.get('OBRUB', '20'))      # m, rezerva oko područja (sjene, visoke zgrade)
POD = uz_varijantu('plocice')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if ZIMA:                                         # snijeg po materijalima (blender/zima.py)
    import zima
    zima.pripremi(sc)
if NOC:                                          # noćni pogledi: ista kamera, druga rasvjeta (blender/noc.py)
    import noc
    noc.pripremi(sc, k)

for azimut in [int(a) for a in os.environ.get('AZIMUTI', '').split(',') if a] or K['azimuti']:
    az = math.radians(azimut)
    # sunce se okreće s kamerom, da svaki pogled ima isti odnos svijetle i sjenovite strane
    sunce.rotation_euler = sunce_rot; sunce.rotation_euler.z -= math.radians(azimut - K['azimuti'][0])
    # smjer gledanja: kamera je na azimutu az (od sjevera, +Y) i gleda prema centru okvira
    pogled = -Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).normalized()
    desno = pogled.cross(Vector((0, 0, 1))).normalized(); gore = desno.cross(pogled).normalized()
    xa, xb = o['x']; za, zb = o['z']
    ugl = [Vector((x, -z, h)) for x in (xa, xb) for z in (za, zb) for h in (hmin, hmax)]
    cx = sum(p.x for p in ugl) / 8; cy = sum(p.y for p in ugl) / 8; cz = sum(p.z for p in ugl) / 8
    C = Vector((cx, cy, cz))
    u = [(p - C).dot(desno) for p in ugl]; v = [(p - C).dot(gore) for p in ugl]
    W = max(u) - min(u); Hh = max(v) - min(v)
    res = o.get('m_po_pikselu', K['m_po_pikselu']); T = K['plocica']
    nx = math.ceil(W / (res * T)); ny = math.ceil(Hh / (res * T))
    u0 = (max(u) + min(u)) / 2 - nx * res * T / 2; v1 = (max(v) + min(v)) / 2 + ny * res * T / 2   # gornji lijevi ugao
    cam = bpy.data.cameras.new('Karta'); cam.type = 'ORTHO'; cam.ortho_scale = res * T; cam.clip_end = max(20000, 3 * o.get('kamera_udaljenost', 7000))
    co = bpy.data.objects.new('Kamera karta', cam); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = pogled.to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = T; sc.render.resolution_y = T; sc.render.resolution_percentage = 100
    sc.render.film_transparent = True              # pozadina oko makete je providna (boja stranice)
    sc.render.image_settings.color_mode = 'RGBA'
    zahvati = []     # okviri područja u ravni kamere (u, v), s visinama od tla do vrha scene
    for P in PODRUCJA:
        px = [Vector((x, -z, h)) for x in (P[0] - OBRUB, P[2] + OBRUB) for z in (P[1] - OBRUB, P[3] + OBRUB) for h in (hmin, hmax)]
        pu = [(p - C).dot(desno) for p in px]; pv = [(p - C).dot(gore) for p in px]; zahvati.append((min(pu), max(pu), min(pv), max(pv)))
    dist = float(o.get('kamera_udaljenost', 7000.0))   # kamera mora biti ispred cijelog okvira (5 x 4,4 km), inače se bliži dio odsiječe
    for r in range(ny):
        for c in range(nx):
            su = u0 + (c + 0.5) * res * T; sv = v1 - (r + 0.5) * res * T
            if zahvati and not any(su + res * T / 2 >= a and su - res * T / 2 <= b and sv + res * T / 2 >= c_ and sv - res * T / 2 <= d for a, b, c_, d in zahvati): continue
            co.location = C + desno * su + gore * sv - pogled * dist
            sc.render.filepath = izlaz(o['ime'], POD, 'a%03d' % azimut, 'r%02d_k%02d.png' % (r, c))
            bpy.ops.render.render(write_still=True)
        log('red', r + 1, '/', ny)
    proj = {'okvir': o['ime'], 'azimut': azimut, 'sirina_px': nx * T, 'visina_px': ny * T, 'plocica': T, 'redova': ny, 'kolona': nx,
            'm_po_pikselu': res, 'centar': list(C), 'desno': list(desno), 'gore': list(gore), 'u0': u0, 'v1': v1,
            'z_ref': ZR, 'napomena': 'piksel = ((p-centar)·desno - u0, v1 - (p-centar)·gore) / m_po_pikselu; p = (x, -z, visina - z_ref)'}
    with open(izlaz(o['ime'], POD, 'a%03d' % azimut, 'projekcija.json'), 'w', encoding='utf-8') as f: json.dump(proj, f, indent=1)
    log('azimut', azimut, '| pločica', nx, 'x', ny, '=', nx * ny, '| slika', nx * T, 'x', ny * T, 'px |', res, 'm/px')
