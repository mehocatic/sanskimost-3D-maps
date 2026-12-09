"""Izvlači trokute modela iz Blender scene za okviri_obrisi.py.

KOL='^(Litica|Voda)' blender -b scena.blend --python generator/alati/okviri_trokuti.py -- <izlazna mapa>
KOL je regularni izraz s nazivima kolekcija. Za svaki objekat (osim drveća i terena) upisuje <n>.npz (w = tačke u svijetu,
t = trokuti) i index.json s ključevima "kolekcija|objekat".
"""
import bpy, sys, re, json, os
import numpy as np
izlaz = sys.argv[-1]; os.makedirs(izlaz, exist_ok=True)
kol = re.compile(os.environ['KOL'])
isklj = re.compile(r'stabl|Proto|Veget|Teren')
index = {}
for c in bpy.data.collections:
    if not kol.search(c.name): continue
    for o in c.objects:
        if o.type != 'MESH' or isklj.search(o.name): continue
        me = o.data
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        if nt == 0: continue
        n = len(me.vertices)
        v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1,3)
        M = np.array(o.matrix_world, dtype=np.float64)
        w = (v @ M[:3,:3].T + M[:3,3]).astype(np.float32)
        t = np.empty(nt*3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1,3)
        key = f'{c.name}|{o.name}'
        fn = f'{len(index)}.npz'
        np.savez_compressed(os.path.join(izlaz, fn), w=w, t=t)
        index[key] = fn
json.dump(index, open(os.path.join(izlaz, 'index.json'),'w',encoding='utf-8'), ensure_ascii=False)
print('@@ok', len(index))
