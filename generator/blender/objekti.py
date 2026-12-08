# Objekti koji se na /mapa mogu odabrati (public/mapa/objekti.json): tlocrt i visina za obris,
# uz naziv i opis za karticu. Popis i tekstovi su u generator/config/objekti.json.
#   blender -b generator/build/grad/scena.blend --python generator/blender/objekti.py
# Visina se mjeri na gotovoj sceni (zraci odozgo), pa obris prati i ručno modelirane zgrade.
import bpy, json, math, os
from mathutils import Vector

KOR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def citaj(p): return json.load(open(os.path.join(KOR, p), encoding='utf-8'))
k = citaj('generator/config/sanski-most.json')
popis = citaj('generator/config/objekti.json')
osm = citaj(k['izvori']['osm'])

TLOCRT = {b['id']: b['points'] for vrsta in ('buildings', 'areas', 'roads') for b in osm[vrsta]}
TLOCRT.update({z['id']: z['tlocrt'] for z in k['dodane_zgrade']['zgrade']})

scena = bpy.context.scene
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()


def odozgo(x, y):
    pogodak, p = scena.ray_cast(dg, Vector((x, y, 900.0)), Vector((0, 0, -1)))[:2]
    return p.z if pogodak else None


def unutra(p, x, y):
    r = False
    for a, b in zip(p, p[-1:] + p[:-1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: r = not r
    return r


def uzorci(p, n=14):
    xs, ys = [q[0] for q in p], [q[1] for q in p]
    for i in range(n):
        for j in range(n):
            x = min(xs) + (max(xs) - min(xs)) * (i + 0.5) / n; y = min(ys) + (max(ys) - min(ys)) * (j + 0.5) / n
            if unutra(p, x, y): yield x, y


def udio(v, f): return sorted(v)[min(len(v) - 1, int(len(v) * f))]


def pojas(linija, sirina):
    """linija mosta -> ploha zadane širine"""
    lijevo, desno = [], []
    for i, p in enumerate(linija):
        a, b = linija[max(i - 1, 0)], linija[min(i + 1, len(linija) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized(); n = Vector((-t.y, t.x)) * sirina / 2
        lijevo.append([p[0] + n.x, p[1] + n.y]); desno.append([p[0] - n.x, p[1] - n.y])
    return lijevo + desno[::-1]


out = []
for o in popis:
    dijelovi = []
    for osm_id in o['tlocrt']:
        if osm_id not in TLOCRT:
            print('[objekti] nema tlocrta', o['id'], osm_id); continue
        p = [[x, -z] for x, z in TLOCRT[osm_id]]                  # Blender: Y = -z
        if len(p) > 2 and p[0] == p[-1]: p = p[:-1]
        if o.get('linija'): p = pojas(p, o['linija'])
        # tlo: najniže izmjereno tik uz tlocrt
        cx, cy = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
        oko = [odozgo(q[0] + (q[0] - cx) / max(1.0, math.dist(q, (cx, cy))) * 4, q[1] + (q[1] - cy) / max(1.0, math.dist(q, (cx, cy))) * 4) for q in p]
        oko = [z for z in oko if z is not None]
        krov = [z for z in (odozgo(x, y) for x, y in uzorci(p)) if z is not None]
        if not oko or not krov:
            print('[objekti] bez mjere', o['id'], osm_id); continue
        tlo = udio(oko, 0.2)
        if o.get('linija'): tlo, vrh = udio(krov, 0.5) - 1.0, udio(krov, 0.5) + 1.2       # ploča mosta
        elif o.get('ploha'): tlo = udio(krov, 0.3); vrh = tlo + 0.6
        else: vrh = max(tlo + 3.0, udio(krov, 0.8))
        dijelovi.append({'p': [[round(x, 1), round(y, 1)] for x, y in p], 'z': round(tlo, 1), 'v': round(vrh, 1)})
    if not dijelovi: continue
    for x, y in o.get('tornjevi', []):
        vrh = odozgo(x, y) or dijelovi[0]['v']
        r = 1.5
        dijelovi.append({'p': [[round(x + r * math.cos(a), 1), round(y + r * math.sin(a), 1)] for a in (i * math.pi / 3 for i in range(6))],
                         'z': dijelovi[0]['z'], 'v': round(vrh, 1)})
    zapis = {key: o[key] for key in ('id', 'naziv', 'vrsta', 'opis', 'pretraga', 'slika', 'autor', 'veza') if o.get(key)}
    zapis['dijelovi'] = dijelovi
    out.append(zapis)
    print('[objekti] %-18s visina %s' % (o['id'], ', '.join('%.1f' % (d['v'] - d['z']) for d in dijelovi)))

with open(os.path.join(KOR, k['karta']['izlaz'], 'objekti.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('[objekti] zapisano', len(out))
