# Faza znamenitosti (generator): velika trgovina SEJA s magacinom i parkingom, uz Remus na Musali.
# Izvori: korisnikov satelitski snimak, Esri satelit (položaj i krovovi) i Google Street View (maj 2025):
# - trgovina: svijetlo plavo-siva fasada prema cesti sa stepenastim zabatom, plavi natpis SEJA, izlozi kafića,
#   plavi limeni krov; pozadi poprečno krilo, zapadno niži dio s ravnim tamnim krovom
# - magacin: nekoliko manjih hala s bijelim i sivim krovovima južno od trgovine
# - parking: sive ploče sa žutim crtama uz cestu, automobili u redovima zapadno od trgovine
# Mjere su u okviru zgrade: w = metri prema zapadu duž pročelja, s = metri prema jugu u dubinu.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Trgovina SEJA')                 # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Trgovina SEJA')
rnd = random.Random(61)
m = kit.Mreza('Trgovina SEJA')
tanjiri = kit.Mreza('SEJA · tanjiri svjetiljki')

FASADA = boja('#c3cddb'); POJAS = boja('#aab7ca'); PLAVA = boja('#1d3f86'); KROV = boja('#2a4f9c'); KROV_S = boja('#3560ae')
BIJELO = boja('#eeede8'); SOKL = boja('#8f8c86'); STAKLO = boja('#2f3944'); TAMNO = boja('#2c2d30'); LIM = boja('#c9cccd')
BIJELI_KROV = boja('#e8e7e2'); SIVI_KROV = boja('#b9bbb8'); RAVNI = boja('#545c58'); ZID_M = boja('#d6d5ce')
PLOCE = boja('#a9a7a1'); PLOCE_T = boja('#9b9994'); ZUTA = boja('#e5bd2c'); IVICNJAK = boja('#d2cfc6')
TRAVA = boja('#6d8f45'); GRM = boja('#c9d3b0'); LONAC = boja('#8a5a42'); LIST = boja('#3f6a2c')

IZVOR = Vector((-1920.75, -338.0))                          # sjeveroistočni ugao pročelja (x, z)
