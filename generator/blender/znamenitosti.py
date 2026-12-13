"""Faza znamenitosti: na izgrađenu scenu dodaje ručno modelirana mjesta (Trg Ljiljana: ostrvo
kružnog toka, Hotel Sanus, Pošta i okolne zgrade, Općina, park i parking).

blender -b generator/build/<okvir>/scena.blend --python-exit-code 1 --python generator/blender/znamenitosti.py
Moduli su u generator/blender/znamenitosti/, redoslijed i zgrade koje zamjenjuju u konfiguraciji
(znamenitosti.moduli, znamenitosti.zamjenjuju_osm). Generator zgrada te OSM zgrade preskače.
"""
import bpy, os, sys, runpy, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, log

k = konfig(); mapa = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'znamenitosti')
# MODULI=a,b,c suzava fazu na navedene module (brzi probni renderi)
_samo = [m for m in os.environ.get('MODULI', '').split(',') if m]
for ime in [m for m in k['znamenitosti']['moduli'] if not _samo or m in _samo]:
    t = time.time()
    runpy.run_path(os.path.join(mapa, ime + '.py'), run_name='__main__')
    log('znamenitost', ime, '%.1f s' % (time.time() - t))
bpy.ops.wm.save_mainfile(compress=True)
log('spremljeno', bpy.data.filepath)
