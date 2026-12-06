"""Pogled s ulice (perspektiva) iz točke Street View panorame, za usporedbu sa fotografijom.

blender -b generator/build/grad/scena.blend --python generator/alati/ulicni_pogled.py -- \
    --lat 44.7651386 --lon 16.6634352 --yaw 225 [315 45 ...] --fov 100 --px 1024 --ime sv60 [--moduli prijedorska] [--visina 2.5] [--osa]
yaw je kompasni smjer (0 = sjever, 90 = istok), kao u thumbnail adresi Street Viewa. Izlaz je veličine
fotografije (px x px * 0,583), generator/build/<okvir>/pregled/<ime>_y<yaw>.png.
"""
import bpy, os, sys, math, runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOR, 'faze')); sys.path.insert(0, os.path.join(KOR, 'blender'))
from zajedno import konfig, okvir, izlaz, log
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opcija(ime, pretp, n=1, tip=float):
    if '--' + ime not in arg: return pretp
    i = arg.index('--' + ime); vr = []
    for a in arg[i + 1:]:
        if a.startswith('--'): break
        vr.append(tip(a))
    return vr if n != 1 else vr[0]
k = konfig(); o = okvir(k); sc = bpy.context.scene
sidro = k['sidro']
LAT, LON = opcija('lat', sidro['lat']), opcija('lon', sidro['lon'])
yaw = opcija('yaw', [225.0], 0, float); FOV = opcija('fov', 100.0); PX = int(opcija('px', 1024))
ime = opcija('ime', 'sv', 1, str); moduli = opcija('moduli', [], 0, str); VIS = opcija('visina', 2.5)
x = (LON - sidro['lon']) * 111320 * math.cos(math.radians(sidro['lat'])); z = -(LAT - sidro['lat']) * 111320
if '--osa' in arg:      # položaj panorame iz lat/lon je nekoliko metara pogrešan: prišij ga uz os Korza
    osa = [Vector((p[0], p[1])) for p in k['korzo']['osa']]; t0 = Vector((x, z)); naj = None
    for a_, b_ in zip(osa, osa[1:]):
        d_ = b_ - a_; u_ = max(0.0, min(1.0, (t0 - a_).dot(d_) / d_.length_squared)); q = a_ + d_ * u_
        if naj is None or (q - t0).length < (naj - t0).length: naj = q
    x, z = naj.x, naj.y
for m in moduli: runpy.run_path(os.path.join(KOR, 'blender', 'znamenitosti', m + '.py'), run_name='__main__')
ter = bpy.data.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
hit = TB.ray_cast(Vector((x, -z, 900)), Vector((0, 0, -1)))[0]; h = (hit.z if hit else 0.0) + VIS
cam = bpy.data.cameras.new('Ulica'); cam.type = 'PERSP'; cam.angle = math.radians(FOV); cam.clip_start = 0.3; cam.clip_end = 3000
co = bpy.data.objects.new('Kamera ulica', cam); sc.collection.objects.link(co); sc.camera = co
sc.render.resolution_x = PX; sc.render.resolution_y = int(PX * 0.583); sc.render.resolution_percentage = 100
for y in yaw:
    a = math.radians(y); d = Vector((math.sin(a), math.cos(a), 0.0))
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); co.location = (x, -z, h)
    sc.render.filepath = izlaz(o['ime'], 'pregled', '%s_y%03d.png' % (ime, y))
    bpy.ops.render.render(write_still=True); log('ulica', sc.render.filepath)
