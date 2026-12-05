# Faza znamenitosti (generator): četiri stambene zgrade s tamnim mansardnim krovom u 17. VKB (Front),
# garaže i nadstrešnica uz njih i trospratna kuća od opeke, po Google satelitu i Street Viewu:
# svijetlo krem fasade na sivom soklu, smeđe i oker rolete, balkoni na srednjem dijelu pročelja,
# krovni prozori u mansardi i dimnjaci; kuća je neomalterisana, sa betonskim serklažima i balkonima.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['vkb17_mansarde']; col = kolekcija('17. VKB · mansarde')
KREM = boja('#dcd8cc'); SOKL = boja('#8d8a82'); STAKLO = boja('#4d6072'); OKV = boja('#6b4a33')
ROLO = [boja('#c9a45a'), boja('#8a6a45'), boja('#6b4a33')]; KROV = boja('#3b3b40'); KROV_VRH = boja('#4a4a50')
PLOCA = boja('#c9c5ba'); OGRADA = boja('#4b4038'); DIM = boja('#9a958c'); TAMNO = boja('#3a332e')
CIGLA = boja('#c4653c'); SERKLAZ = boja('#b3afa6'); CRIJEP = boja('#74402f'); BIJELO = boja('#e9e7e0')
LIM = boja('#a9adb0'); DASKA = boja('#3a2f27'); STUB = boja('#7c3a2c'); SIVOZID = boja('#d6d2c6')
KAT = 2.85
rnd = random.Random(171)
m = kit.Mreza('17. VKB · mansarde')

def prozor(ploha, s, z, sir, vis, van=0.0, okvir_=OKV):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, z - 0.09, z + vis + 0.09, okvir_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)

