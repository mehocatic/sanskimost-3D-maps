# Faza znamenitosti (generator): kandilji na Gradskoj džamiji, lampe Gradskog mosta i popis svjetala
# za stranicu /mapa (svjetla.json): mjesta rotacija koje trepću i put policijskog auta koji se vozi.
# Pokreće se poslije svih modula koji postavljaju vozila s rotacijom.
import bpy, os, sys, json, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log, putanja
