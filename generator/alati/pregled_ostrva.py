"""Probni pregled detaljnog ostrva (ne pločice): pogled odozgo i iso, mali render, za usporedbu sa satelitom.

blender -b generator/build/<ostrvo>/scena.blend --python generator/alati/pregled_ostrva.py -- --x -1330 --z 1770 --sirina 1000 [--iso-sirina 500] [--px 1600] [--azimut 150] [--ime proba]
Koordinate su lokalne (x istok, z jug), kao u okvirima. Scena se ne sprema. Izlaz: generator/build/<ostrvo>/pregled/<ime>_odozgo.png i <ime>_iso.png
"""
import bpy, os, sys, math
from mathutils import Vector
KOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(KOR, 'faze'))
from zajedno import konfig, izlaz
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opcija(ime, pretp, tip=float):
    return tip(arg[arg.index('--' + ime) + 1]) if '--' + ime in arg else pretp
X, Z = opcija('x', 0.0), opcija('z', 0.0); SIR = opcija('sirina', 600.0); ISO = opcija('iso-sirina', SIR * 0.5)
PX = int(opcija('px', 1600)); AZ = opcija('azimut', 150.0); IME = opcija('ime', 'pregled', str); VIS = opcija('visina-cilja', 0.0)
# azimut: smjer s kojeg kamera gleda ostrvo (0 = sjever, 150 = jugoistok)
k = konfig(); sc = bpy.context.scene
ostrvo = os.path.basename(os.path.dirname(bpy.data.filepath))
out = izlaz(ostrvo, 'pregled'); os.makedirs(out, exist_ok=True)
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = PX; sc.render.resolution_y = int(PX * 0.66)
def snimi(ime, loc, tg, ort, rot=None):
    cam = bpy.data.cameras.new(ime); cam.type = 'ORTHO'; cam.ortho_scale = ort; cam.clip_end = 20000
    co = bpy.data.objects.new(ime, cam); sc.collection.objects.link(co); co.location = loc
    co.rotation_euler = rot or (tg - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co; sc.render.filepath = os.path.join(out, '%s_%s.png' % (IME, ime)); bpy.ops.render.render(write_still=True)
tg = Vector((X, -Z, VIS))
snimi('odozgo', (X, -Z, 3000.0), tg, SIR, (0, 0, 0))   # sjever gore, istok desno
a = math.radians(AZ); d = Vector((math.sin(a) * math.cos(math.radians(35)), math.cos(a) * math.cos(math.radians(35)), math.sin(math.radians(35)))) * 3000
snimi('iso', tuple(tg + d), tg, ISO)
