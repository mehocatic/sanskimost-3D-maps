# Faza znamenitosti (generator): drevni kameni nišan uz Sanu sjeverno od grada (OSM n7176728466).
# Položaj je iz OSM-a; fotografija nema, pa su izgled (visoki stariji nišan s turbanom i niži uz noge),
# drvena ograda, tabla i staza do makadama procjena. Nišan je malo uvećan da se vidi na karti.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Drevni nišan'); m = kit.Mreza('Drevni nišan'); rnd = random.Random(7)
KAMEN = boja('#cfcabb'); SJENA = boja('#a9a492'); LISAJ = boja('#9c9f78'); DRVO = boja('#7a5636')
ZEMLJA = boja('#b3a58a'); SLJUNAK = boja('#c6bba2'); TAMNO = boja('#3a3a36')

C = B((393.0, -1384.6)); z = zt(C.x, C.y)
ocisti_zelenilo(lambda t: (t - C).length < 9.0)
krug = smjer_ccw([C + Vector((math.cos(i * math.tau / 20), math.sin(i * math.tau / 20))) * 4.6 for i in range(20)])
ploha_po_terenu(m, krug, lambda p: zt(p.x, p.y) + 0.32, ZEMLJA, 0.5)

