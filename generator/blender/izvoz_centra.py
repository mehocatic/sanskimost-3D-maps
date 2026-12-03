"""Faza centar: iz blender/Centar.blend (ručno rađen centar iz ranijih sesija) izvozi
1. visine starog terena na mreži aktivnog okvira (za zapadnu obalu, gdje su znamenitosti
   uklopljene u taj teren) -> centar_teren.npz
2. popis ručno rađenih znamenitosti (ime, OSM id, obuhvat) -> centar_znamenitosti.json

blender -b blender/Centar.blend --python-exit-code 1 --python generator/blender/izvoz_centra.py
"""
import bpy, bmesh, os, sys, re, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, okvir, izlaz, log

k = konfig(); o = okvir(k); S = o.get('korak', k['teren']['korak'])
D = bpy.data
ter = D.objects['Teren i ulice']
bm = bmesh.new(); bm.from_mesh(ter.data); bm.transform(ter.matrix_world); TB = BVHTree.FromBMesh(bm)
xs = np.arange(o['x'][0], o['x'][1] + S / 2, S); zs = np.arange(o['z'][0], o['z'][1] + S / 2, S)
Hc = np.full((len(zs), len(xs)), np.nan, np.float32)
bb = [ter.matrix_world @ Vector(c) for c in ter.bound_box]          # zrake samo unutar starog terena
bx0, bx1 = min(p.x for p in bb), max(p.x for p in bb); by0, by1 = min(p.y for p in bb), max(p.y for p in bb)
for i, z in enumerate(zs):
    if not (by0 <= -z <= by1): continue
    for j, x in enumerate(xs):
        if not (bx0 <= x <= bx1): continue
        h = TB.ray_cast(Vector((x, -z, 200)), Vector((0, 0, -1)))
        if h[0]: Hc[i, j] = h[0].z
np.savez_compressed(izlaz(o['ime'], 'centar_teren.npz'), Hc=Hc, x0=xs[0], z0=zs[0], korak=S)

def obuhvat(objs):
    pts = [ob.matrix_world @ Vector(c) for ob in objs if ob.type == 'MESH' for c in ob.bound_box]
    if not pts: return None
    return [min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts)]
zn = []
def dodaj(vrsta, ime, objs):
    bx = obuhvat(objs)
    if not bx: return
    m = re.search(r'w\d+', ime)
    zn.append({'vrsta': vrsta, 'ime': ime, 'osm': m.group(0) if m else None, 'obuhvat': [round(v, 2) for v in bx]})
for n in ('Hamzibegova džamija', 'Gradski most', 'Cvijet Srebrenice', 'Parking kod Konzuma', 'Parking kod Konzuma.001',
          'Šehidsko spomen obilježje Lijeva obala'):
    r = D.objects.get(n)
    if r: dodaj('korijen', n, [r] + list(r.children_recursive))
kandidati = list(D.objects['Zgrade'].children) + list(D.objects['Mahala i Hamzibegova'].children)
for c in kandidati:
    if c.name == 'Mahala i Hamzibegova' or c.hide_render: continue        # kontejner / skriveni stari modeli
    if c.name.startswith(('Zgrada w', 'Prethodni', 'Prethodna', 'Node_', 'Mesh_')): continue
    dodaj('zgrada', c.name, [c] + [d for d in c.children_recursive if not d.hide_render])
for c in ('Hamzibegova džamija · ulaz i dvorište', 'Mahala i centar · asfalt, trotoari i oznake',
          'Pijaca · natkrivena tržnica', 'Plaza · bijeli kamenčići i klupe'):
    col = D.collections.get(c)
    if col: dodaj('kolekcija', c, list(col.objects))
with open(izlaz(o['ime'], 'centar_znamenitosti.json'), 'w', encoding='utf-8') as f:
    json.dump(zn, f, ensure_ascii=False, indent=1)
log('teren', Hc.shape, 'pogodaka', int(np.isfinite(Hc).sum()), '| znamenitosti', len(zn),
    '| zgrade', sum(1 for z in zn if z['vrsta'] == 'zgrada'))
