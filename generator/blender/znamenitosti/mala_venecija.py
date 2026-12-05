# Faza znamenitosti (generator): "Mala Venecija" u Muhićima - Zdena uz Ulicu braće Muhić, po
# fotografijama s Google Mapa i Street Viewu.
# - uz kuće (sjeverna obala) kameni i betonski zid, prema cesti travnata kosina
# - mnogo malih mostića, svaki drugačiji: betonske ploče (s ogradom i bez), drveni, lučni, kameni
#   i oni sa stubićima i kapijom; od svakog vodi stazica do najbliže kuće
# - dva šira kolska mosta na mjestu odvojaka ceste, i nekoliko vrba uz vodu
import bpy, os, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
