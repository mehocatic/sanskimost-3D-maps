# Faza znamenitosti (generator): tvornica REMUS na Musali, istočno od trgovine SEJA, sa susjednim halama.
# Izvori: korisnikov satelitski snimak (tlocrt i krovovi) i Google Street View, maj 2025 (pročelje):
# - pročelje prema cesti: zakrivljena staklena zavjesa u sredini, krila od sivog valovitog lima s uskim
#   prozorima gore i okruglim prozorima dolje, plave čelične nadstrešnice s kosim jarbolima nad ulazima
# - iza uredskog dijela: velika hala s kremastim krovom i redovima ventilacije, srednji dio s bijelim
#   krovom i južna hala sa 6 redova svjetlarnika; niži aneksi i nadstrešnice sa strane
# - sprijeda pun parking, istočno hale s crvenim i sivim krovom (ENCOM)
# Mjere su u okviru zgrade: w = metri prema zapadu duž pročelja, s = metri prema jugu u dubinu
# (negativan s je ispred pročelja, prema cesti). STAKLO i STAKLO_2 su nijanse koje noc.py pali noću.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('REMUS')                          # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('REMUS')
rnd = random.Random(88)
m = kit.Mreza('REMUS')
tanjiri = kit.Mreza('REMUS · tanjiri svjetiljki')

LIM = boja('#aaaeb2'); LIM_R = boja('#8d9298'); LIM_T = boja('#8b9095'); SOKL = boja('#85837e'); BIJELO = boja('#eeede8')
STAKLO = boja('#3b4e62'); ZAVJESA = boja('#1b2b52'); STAKLO_2 = boja('#304052'); OKVIR = boja('#0f1626'); PLAVA = boja('#1f3f9e'); TAMNO = boja('#2c2d30')
KROV = boja('#e4ddcd'); KROV_2 = boja('#efeade'); KROV_J = boja('#c9bfab'); KROV_J2 = boja('#bfb5a2'); KROV_B = boja('#eeede8')
KROV_S = boja('#cfd1ce'); KUPOLA = boja('#f4f3ee'); OTVOR = boja('#5d5d5a'); NADSTR = boja('#7f9c9a'); VRATA = boja('#777d82')
ASFALT = boja('#85868a'); BETON = boja('#a8a59c'); TRAVA = boja('#6d8f45'); NJIVA = boja('#8b8657'); IVICNJAK = boja('#d2cfc6')
CRTA = boja('#e6e4dc'); CRVENI_KROV = boja('#9c4b40'); CRVENI_ZID = boja('#9a3f34'); SIVI_ZID = boja('#b4b6b4')

IZVOR = Vector((-1838.64, -372.03))                          # sjeveroistočni ugao pročelja (x, z)
EW = Vector((-0.919, 0.395)); ES = Vector((0.395, 0.919))
def T(w, s):
    p = IZVOR + EW * w + ES * s; return (p.x, p.y)
def TB_(w, s): return B(T(w, s))
def poli(pts): return smjer_ccw([TB_(*p) for p in pts])
def pravokutnik(w0, w1, s0, s1): return poli(((w0, s0), (w1, s0), (w1, s1), (w0, s1)))
def z_tla(P): return min(zt(p.x, p.y) for p in P)
def smjer(w, s):
    d = EW * w + ES * s; return Vector((d.x, -d.y)).normalized()
UGAO = math.atan2(smjer(1, 0).y, smjer(1, 0).x)              # kut kutija poravnatih s pročeljem

