"""Faza 7 - automatske provjere izgrađene scene (izlazni kod 1 ako nešto ne valja).

- svaki poligon krova gleda prema gore, nijedan krov ne visi ispod streha
- nijedno stablo ne stoji u zgradi, na cesti ni u vodi
- zgrade stoje na terenu (dno zidova je ispod tla)
- voda je ispod obale (nema poplavljenog kopna)
"""
import bpy, os, sys, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, izlaz, log

sc = bpy.context.scene; okv = sc.get('okvir'); k = konfig(); ZR = k['z_ref']
t = np.load(izlaz(okv, 'teren.npz')); H = t['H'] - ZR; C = t['C']; S = float(t['korak'])
x0 = float(t['x0']); z0 = float(t['z0']); KL = json.loads(str(t['klase']))
greske = []
def kl(x, y):
    i = int(round((-y - z0) / S)); j = int(round((x - x0) / S))
    return int(C[i, j]) if 0 <= i < C.shape[0] and 0 <= j < C.shape[1] else -1

kr = bpy.data.objects.get('Zgrade · krovovi')
if not kr: greske.append('nema krovova')
else:
    dole = sum(1 for p in kr.data.polygons if p.normal.z < 0.05 and p.area > 0.05)
    if dole: greske.append('%d poligona krova ne gleda prema gore' % dole)
    log('krovova (poligona)', len(kr.data.polygons), '| okrenutih nadolje', dole)

zl = 0
stabla = [o.location for o in bpy.data.collections['Stabla'].objects if o.instance_type == 'COLLECTION']
for o in bpy.data.collections['Stabla'].objects:        # i stabla kao Geometry Nodes tačke
    if o.type == 'MESH' and o.modifiers: stabla += [v.co for v in o.data.vertices]
for p in stabla:
    c = kl(p.x, p.y)
    if c in (KL['zgrada'], KL['voda'], KL['cesta']): zl += 1
if zl: greske.append('%d stabala stoji u zgradi, na cesti ili u vodi' % zl)
log('stabala', len(stabla), '| na pogrešnom mjestu', zl)

zid = bpy.data.objects.get('Zgrade · zidovi'); lebdi = 0
if zid:
    me = zid.data; vs = me.vertices
    for p in me.polygons:
        zmin = min(vs[i].co.z for i in p.vertices)
        if p.normal.z > 0.5 or p.normal.z < -0.5: continue
        cx = sum(vs[i].co.x for i in p.vertices) / len(p.vertices); cy = sum(vs[i].co.y for i in p.vertices) / len(p.vertices)
        i_ = int(round((-cy - z0) / S)); j_ = int(round((cx - x0) / S))
        if 0 <= i_ < H.shape[0] and 0 <= j_ < H.shape[1] and zmin > H[i_, j_] + 0.05 and zmin < H[i_, j_] + 1.0: lebdi += 1
    if lebdi > len(me.polygons) * 0.01: greske.append('%d zidova lebdi iznad terena' % lebdi)
    log('zidova', len(me.polygons), '| lebdi', lebdi)

kopno_pod_vodom = int(((C != KL['voda']) & (C != KL['cesta']) & (H < ((t['W'] if 'W' in t.files else float(t['nivo_vode'])) - ZR) - 0.05)).sum())
if kopno_pod_vodom > 50: greske.append('%d ćelija kopna je ispod nivoa vode' % kopno_pod_vodom)
log('kopno ispod vode (ćelija)', kopno_pod_vodom)

if greske:
    for g in greske: log('GREŠKA:', g)
    sys.exit(1)
log('sve provjere prošle')
