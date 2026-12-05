# Faza znamenitosti (generator): bitne javne zgrade i firme, po Google satelitu, Street Viewu i
# fotografijama: policija, sud, dom zdravlja i bolnica, Robot, Bingo kod stadiona, Hiper Kort, Mega
# Centar, autobuska stanica s peronima, stadion NK Podgrmeč, džamije, Remus, GAT, Bosnia Granit i Eše.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Bitne zgrade i firme')
rnd = random.Random(77)
