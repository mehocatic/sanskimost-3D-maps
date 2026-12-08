# Faza znamenitosti (generator): poslovno-stambene zgrade istočno od ZiraatBanke na Trgu ljiljana
# (w1080811875 i w1080811882), po Google Street Viewu (avgust 2024).
# - tamni mansardni krov s krovnim prozorima
# - kremaste fasade sa zaobljenim balkonima, žuti prvi sprat
# - u prizemlju izlozi, niz firmi i bašta kafića s bijelim suncobranima
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Square')
m = kit.Mreza('Square')

KREM = boja('#e4dac3'); KREM_T = boja('#d3c8ae'); ZUTA = boja('#e5bf55'); STAKLO = boja('#3d4c55'); BIJELO = boja('#f0ede4')
CRNO = boja('#232427'); MANSARDA = boja('#3a3436'); MANSARDA_T = boja('#4a4244'); ZELENA = boja('#2f6b4a')
NATPISI = [boja(h) for h in ('#1f5fa8', '#e8e6e0', '#2f7d46', '#26282c', '#c1272d', '#e8e6e0')]
H = 9.4                                                       # tri etaže pod mansardom

