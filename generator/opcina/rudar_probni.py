"""Probni render stadiona Rudara (dan ili noć) iz jednog pogleda, bez pločica.

OKVIR=stadion-rudara NOC=1 KARTA_BUILD=<build> AZ=225 EL=38 SIRINA=330 IZLAZ=slika.png \
  blender -b <build>/stadion-rudara/scena.blend --python generator/opcina/rudar_probni.py
Središte pogleda je središte igrališta; SIRINA je širina vidnog polja u metrima, PX širina slike (zadano 1800).
"""
import bpy, os, sys, math
from mathutils import Vector
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze')); sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
from zajedno import konfig

k = konfig(); sc = bpy.context.scene; ZR = k['z_ref']
az = math.radians(float(os.environ.get('AZ', 225))); el = math.radians(float(os.environ.get('EL', 38)))
sir = float(os.environ.get('SIRINA', 330)); px = int(os.environ.get('PX', 1800))
sunce = bpy.data.objects['Sunce']; sunce.rotation_euler.z -= az - math.radians(k['karta']['azimuti'][0])
if os.environ.get('NOC') == '1':
    import noc; noc.pripremi(sc, k)
C = Vector((-5654.5, 2006.5, 194.3 - ZR))
pogled = -Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).normalized()
cam = bpy.data.cameras.new('Probna'); cam.type = 'ORTHO'; cam.ortho_scale = sir; cam.clip_end = 5000
co = bpy.data.objects.new('Probna', cam); sc.collection.objects.link(co); sc.camera = co
co.location = C - pogled * 1500; co.rotation_euler = pogled.to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x = px; sc.render.resolution_y = int(px * float(os.environ.get('OMJER', 0.62))); sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.render.filepath = os.environ['IZLAZ']
bpy.ops.render.render(write_still=True)
print('[probni] gotovo', os.environ['IZLAZ'])
