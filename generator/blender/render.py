"""Faza 6 - probni renderi sa svih imenovanih kamera (iste kamere za svako poređenje).

blender -b generator/build/<okvir>/scena.blend --python-exit-code 1 --python generator/blender/render.py -- [kamera ...] [--sirina 1600]
Izlaz: generator/build/<okvir>/renderi/<kamera>.png
"""
import bpy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, izlaz, log

arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sir = 1600
if '--sirina' in arg:
    i = arg.index('--sirina'); sir = int(arg[i + 1]); del arg[i:i + 2]
sc = bpy.context.scene; okv = sc.get('okvir')
sc.render.resolution_x = sir; sc.render.resolution_y = int(sir * 0.625); sc.render.resolution_percentage = 100
kamere = [o for o in sc.objects if o.type == 'CAMERA' and (not arg or o.name.replace('Kamera ', '') in arg)]
for c in kamere:
    sc.camera = c; ime = c.name.replace('Kamera ', '')
    sc.render.filepath = izlaz(okv, 'renderi', ime + '.png')
    bpy.ops.render.render(write_still=True); log('render', ime)
