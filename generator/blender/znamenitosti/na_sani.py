# Faza znamenitosti (generator): objekti na Sani po Google satelitu i fotografijama.
# - ljetna terasa kluba Palazzo: drvena paluba na stubovima od staze do vode, crna ograda, stolovi,
#   suncobrani, šank i natpis; natpis i na zapadnom zidu kluba
# - restoran "Splav na Sani": plutajuća platforma na buradima s krovom na stubovima, kuhinjom,
#   ogradom, stolovima i mostićem do obale; uz njega manji splav
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

