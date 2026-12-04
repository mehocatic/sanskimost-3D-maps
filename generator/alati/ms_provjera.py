"""Korak 2 pripreme MS tlocrta (vidi ms_tlocrti.py): zraka odozgo kroz svaki tlocrt smije pogoditi
samo teren (stabla se preskaču); sve drugo znači da je mjesto u sceni već zauzeto."""
import bpy, json, sys, collections
from mathutils import Vector

ulazni, izlazni = sys.argv[sys.argv.index('--') + 1:]
D = bpy.data
proto = {o.name for o in D.collections['Prototipovi'].all_objects}
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
dolje = Vector((0, 0, -1))

def pogodak(x, y):
    z = 600.0
    for _ in range(40):
        ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, Vector((x, y, z)), dolje)
        if not ok: return None
        if ob.original.name not in proto: return ob.original.name
        z = loc.z - 0.05
    return None

def uzorci(p):
    cx = sum(x for x, _ in p) / len(p); cz = sum(z for _, z in p) / len(p)
    yield cx, cz
    for i in range(len(p)):
        a, b = p[i - 1], p[i]
        for q in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
            for t in (0.95, 0.5):
                yield cx + (q[0] - cx) * t, cz + (q[1] - cz) * t

K = json.load(open(ulazni, encoding='utf-8')); van = []; smetnje = collections.Counter()
for b in K:
    udari = [pogodak(x, -z) for x, z in uzorci(b['points'])]
    lose = [u for u in udari if u != 'Teren']
    if lose: smetnje[str(lose[0])] += 1; continue
    van.append(b)
with open(izlazni, 'w', encoding='utf-8', newline='\n') as f:
    f.write('[\n' + ',\n'.join(json.dumps(b, separators=(',', ':')) for b in van) + '\n]\n')
print('MS: prošlo', len(van), 'od', len(K), '| smetnje', smetnje.most_common(15))
