"""Brzi probni pogled na jedno mjesto karte, bez pločica: isti ugao kamere kao /mapa, mali isječak.

blender -b generator/build/<okvir>/scena.blend --python generator/alati/pregled_mjesta.py -- \
    --x -1640 --z -505 --sirina 170 [--moduli cat_deluxe] [--azimuti 225 45] [--noc] [--px 1600] [--ime probe]

Prvo (ako su zadani) pokreće module znamenitosti na već izgrađenoj sceni: iz zgrada koje generator
napravi briše tlocrte koje modul zamjenjuje (znamenitosti.zamjenjuju_osm), pa modul crta svoje.
Scena se ne sprema. Izlaz: generator/build/<okvir>/pregled/<ime>_a<azimut>[_noc].png
"""
import bpy, bmesh, os, sys, math, runpy
from mathutils import Vector
KOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOR, 'faze')); sys.path.insert(0, os.path.join(KOR, 'blender'))
from zajedno import konfig, okvir, izlaz, citaj, log

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opcija(ime, pretp, n=1, tip=float):
    if '--' + ime not in arg: return pretp
    i = arg.index('--' + ime); vr = []
    for a in arg[i + 1:]:
        if a.startswith('--'): break
        vr.append(tip(a))
    return vr if n != 1 else vr[0]
X, Z = opcija('x', 0.0), opcija('z', 0.0); SIR = opcija('sirina', 160.0); PX = int(opcija('px', 1600))
moduli = opcija('moduli', [], 0, str); azimuti = opcija('azimuti', [225.0], 0, float)
ime = opcija('ime', 'pregled', 1, str); noc_ = '--noc' in arg

k = konfig(); o = okvir(k); K = k['karta']; sc = bpy.context.scene; D = bpy.data
if moduli:
    zamjena = k['znamenitosti']['zamjenjuju_osm']
    tl = {b['id']: b['points'] for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
    def unutra(P, x, y):
        h = False
        for i in range(len(P)):
            (ax, ay), (bx, by) = P[i - 1], P[i]
            if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay): h = not h
        return h
    def blizu(P, x, y, d=0.4):
        for i in range(len(P)):
            a, b = Vector(P[i - 1]), Vector(P[i]); t = Vector((x, y)); ab = b - a
            s = max(0.0, min(1.0, (t - a).dot(ab) / max(ab.length_squared, 1e-9)))
            if (a + ab * s - t).length < d: return True
        return unutra(P, x, y)
    brisi = [[(p[0], -p[1]) for p in tl[i]] for i, m in zamjena.items() if i in tl and any(x in m for x in moduli)]
    okviri = [(min(p[0] for p in P) - 1, max(p[0] for p in P) + 1, min(p[1] for p in P) - 1, max(p[1] for p in P) + 1) for P in brisi]
    def zamijenjena(c):
        return any(a <= c.x <= b and e <= c.y <= f and blizu(P, c.x, c.y) for P, (a, b, e, f) in zip(brisi, okviri))
    for ob in [o_ for o_ in D.objects if o_.name.startswith('Zgrade · ')]:
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
        van = [f for f in bm.faces if zamijenjena(f.calc_center_median())] if brisi else []
        if van: bmesh.ops.delete(bm, geom=van, context='FACES'); bm.to_mesh(ob.data); log('pregled: obrisano', len(van), 'ploha iz', ob.name)
        bm.free()
    mapa = os.path.join(KOR, 'blender', 'znamenitosti')
    for m in moduli: runpy.run_path(os.path.join(mapa, m + '.py'), run_name='__main__')
if noc_:
    import noc; noc.pripremi(sc, k)

el = math.radians(K['elevacija']); sunce = bpy.data.objects['Sunce']; rot0 = sunce.rotation_euler.copy()
h = 0.0
from mathutils.bvhtree import BVHTree
ter = bpy.data.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
hit = TB.ray_cast(Vector((X, -Z, 900)), Vector((0, 0, -1)))[0]; h = hit.z if hit else 0.0
cam = bpy.data.cameras.new('Pregled'); cam.type = 'ORTHO'; cam.ortho_scale = SIR; cam.clip_end = 20000
co = bpy.data.objects.new('Kamera pregled', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x = PX; sc.render.resolution_y = int(PX * 0.7); sc.render.resolution_percentage = 100
for az_ in azimuti:
    az = math.radians(az_)
    sunce.rotation_euler = rot0.copy(); sunce.rotation_euler.z -= math.radians(az_ - K['azimuti'][0])
    pogled = -Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).normalized()
    co.rotation_euler = pogled.to_track_quat('-Z', 'Y').to_euler()
    co.location = Vector((X, -Z, h)) - pogled * 3000
    sc.render.filepath = izlaz(o['ime'], 'pregled', '%s_a%03d%s.png' % (ime, az_, '_noc' if noc_ else ''))
    bpy.ops.render.render(write_still=True); log('pregled', sc.render.filepath)
