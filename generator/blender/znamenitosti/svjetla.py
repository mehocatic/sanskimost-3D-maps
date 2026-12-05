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
