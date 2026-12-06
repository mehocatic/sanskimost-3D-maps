"""Pogled točno odozgo (ortografski, sjever gore) na isječak scene, za usporedbu sa satelitskim snimkom.

blender -b generator/build/grad/scena.blend --python generator/alati/odozgo.py -- \
    --x -235.3 --z 223.5 --sirina 124 --px 651 --visina 539 --ime gore [--moduli prijedorska]
Piksel (i, j) odgovara lokalnim koordinatama x = x0 + (i - px/2) * m_po_px, z = z0 + (j - visina/2) * m_po_px.
Izlaz: generator/build/<okvir>/pregled/<ime>.png
"""
import bpy, os, sys, math, runpy
from mathutils import Vector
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
X, Z, SIR = opcija('x', 0.0), opcija('z', 0.0), opcija('sirina', 120.0)
PX, PY = int(opcija('px', 1400)), int(opcija('visina', 980)); ime = opcija('ime', 'gore', 1, str)
moduli = opcija('moduli', [], 0, str)
k = konfig(); o = okvir(k); sc = bpy.context.scene
for m in moduli: runpy.run_path(os.path.join(KOR, 'blender', 'znamenitosti', m + '.py'), run_name='__main__')
cam = bpy.data.cameras.new('Gore'); cam.type = 'ORTHO'; cam.ortho_scale = SIR; cam.clip_end = 20000
co = bpy.data.objects.new('Kamera gore', cam); sc.collection.objects.link(co); sc.camera = co
co.rotation_euler = (0, 0, 0); co.location = (X, -Z, 1000)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = PX, PY, 100
sc.render.filepath = izlaz(o['ime'], 'pregled', ime + '.png')
bpy.ops.render.render(write_still=True); log('gore', sc.render.filepath)
