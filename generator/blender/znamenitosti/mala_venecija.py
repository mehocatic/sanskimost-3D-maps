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
from zajedno import log

col = kolekcija('Mala Venecija · mostići')
rnd = random.Random(44)
m = kit.Mreza('Mala Venecija · mostići i zidovi')
vm = kit.Mreza('Mala Venecija · voda')

KAMEN = [boja(h) for h in ('#a8a296', '#97918a', '#b6b0a2', '#8e877b')]
BETON = boja('#b4b1a8'); BETON_T = boja('#8f8c84'); BIJELO = boja('#e4e1d8'); SLJUNAK = boja('#bdb3a0')
DRVO = [boja('#8a5a32'), boja('#79492a'), boja('#996a3e')]; METAL = boja('#2f3234'); ZELENA = boja('#2e5c3a')
CIGLA = boja('#9c4c38'); RDJA = boja('#7c4a33')

