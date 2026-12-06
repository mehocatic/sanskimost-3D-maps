# Faza znamenitosti (generator): kandilji na Gradskoj džamiji, lampe Gradskog mosta i popis svjetala
# za stranicu /mapa (svjetla.json): mjesta rotacija koje trepću i put policijskog auta koji se vozi.
# Pokreće se poslije svih modula koji postavljaju vozila s rotacijom.
import bpy, os, sys, json, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log, putanja

col = kolekcija('Svjetla · oznake')
# četiri munare Gradske (Hamza-begove) džamije: dvije šerefe i podnožje vrha (mjereno na modelu)
if D.collections.get('Hamzibegova džamija'):
    for x, y in ((-152.9, -323.7), (-184.8, -315.5), (-165.9, -303.4), (-172.2, -335.5)):
        for z, r in ((30.9, 2.1), (39.0, 2.1), (43.9, 1.25)):
            oznaka(col, 'Kandilj', (x, y, z), r=r)
    oznaka(col, 'Džamija svjetlo', (-169.0, -320.0, 3.8), r=24.0)
# šest stubova rasvjete na Gradskom mostu
if D.objects.get('Gradski most'):
    for x, y in ((-127.9, -193.5), (-107.2, -187.4), (-105.3, -197.0), (-85.9, -183.1), (-84.3, -192.8), (-63.1, -189.1)):
        oznaka(col, 'Most lampa', (x, y, 8.0), tlo=2.75, voda=-3.2)

# popis za stranicu: sve rotacije (Blender koordinate = koordinate projekcije u <okvir>.json)
bpy.context.view_layer.update()
# vidljivost po pogledima karte: bit i je 1 kad od tačke prema kameri i-tog azimuta nema kuće ni drveta
dg = bpy.context.evaluated_depsgraph_get()
el_ = math.radians(k['karta']['elevacija'])
kamere = [Vector((math.sin(math.radians(a)) * math.cos(el_), math.cos(math.radians(a)) * math.cos(el_), math.sin(el_)))
          for a in k['karta']['azimuti']]
def vidljivost(p):
    return sum(1 << i for i, d in enumerate(kamere) if not bpy.context.scene.ray_cast(dg, Vector(p) + d * 0.3, d)[0])
treptaji = []
for ob in D.objects:
    if ob.name.startswith('Treptaj '):
        p = ob.matrix_world.translation
        treptaji.append({'p': [round(p.x, 2), round(p.y, 2), round(p.z, 2)], 'boja': ob.name.split()[1].split('.')[0],
                         'faza': int(ob.get('faza', 0)), 'vidi': vidljivost((p.x, p.y, p.z))})

# znak na krovu Hotela Centar: crvena oznaka koja se vrti i svijetli (crta je src/mapa/svjetla.ts)
logo = [{'p': [round(ob.matrix_world.translation.x, 2), round(ob.matrix_world.translation.y, 2), round(ob.matrix_world.translation.z, 2)],
         'vidi': vidljivost((ob.matrix_world.translation.x, ob.matrix_world.translation.y, ob.matrix_world.translation.z + 2.5))}
        for ob in D.objects if ob.name.startswith('Logo ')]

# policijski auto vozi ulicom pored policijske stanice (Muse Ćazima Ćatića), tamo i nazad desnom trakom
ceste = {r['id']: r for r in citaj(izlaz(o['ime'], 'ceste.json'))}
def dio(tacke, od, do):
    return [p for p in tacke if od <= p[0] <= do]
glavna = []
for r in ceste.values():
    if r.get('ime') != 'Muse Ćazima Ćatića': continue
    glavna += dio(r['tacke'], 170.0, 480.0)
glavna.sort(key=lambda p: p[0])
put = []
for p in glavna:
    q = Vector((p[0], -p[1]))
    if not put or (q - put[-1]).length > 5.0: put.append(q)
def traka(tacke, d):
    """put pomjeren udesno u smjeru vožnje"""
    out = []
    for i, p in enumerate(tacke):
        t = (tacke[min(i + 1, len(tacke) - 1)] - tacke[max(i - 1, 0)]).normalized()
        q = p + Vector((t.y, -t.x)) * d
        z = zt(q.x, q.y) + 0.15
        out.append([round(q.x, 2), round(q.y, 2), round(z, 2), vidljivost((q.x, q.y, z + 1.5))])
    return out
voznja = traka(put, 1.6) + traka(put[::-1], 1.6) if len(put) > 1 else []

with open(putanja(os.path.join(k['karta']['izlaz'], 'svjetla.json')), 'w', encoding='utf-8') as f:
    json.dump({'okvir': o['ime'], 'treptaji': treptaji, 'logo': logo, 'voznja': {'brzina': 9.0, 'put': voznja}}, f, separators=(',', ':'))
log('Svjetla: %d rotacija, put policije %d tačaka' % (len(treptaji), len(voznja)))
