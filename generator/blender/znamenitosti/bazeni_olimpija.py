# Faza znamenitosti (generator): Bazeni Olimpija (44.77113, 16.62728), zapadni kraj grada, uz Musalu i Prvomajsku.
# Izvori: korisnikovi satelitski snimci (ljeto), Esri satelit (mjere), Google Street View (restoran s ceste) i
# fotografije s wevotravel.com (snimak dronom, veliki bazen sa skakaonicom i toboganima).
# - parking s niskim betonskim zidom uz cestu, red tuja, kapija s lukom
# - restoran: bijela dvospratnica lepezastog tlocrta, ravna prema cesti, zaobljena terasa prema bazenima
# - dvorište: veliki bazen 50 x 19 m, dva dječija bazena, mali kvadratni, osmougaoni šank, tobogani, skakaonica,
#   suncobrani raznih boja, ležaljke, teren za odbojku na pijesku, ograda
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Bazeni Olimpija')               # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Bazeni Olimpija')
rnd = random.Random(83)
m = kit.Mreza('Bazeni Olimpija')
tanjiri = kit.Mreza('Olimpija · tanjiri svjetiljki')

BIJELO = boja('#f1efe9'); SOKL = boja('#9a978f'); STAKLO = boja('#4d6072'); TAMNO = boja('#2c2c2e'); LIM = boja('#b9bcbd')
PLOCE = boja('#d9cdb4'); PLOCE_T = boja('#c9bca2'); OBOD = boja('#efece2'); VODA = boja('#1fa6dd'); VODA_S = boja('#5cc8ea')
ASFALT = boja('#9d978b'); CRTA = boja('#efede6'); BETON = boja('#cbc8bf'); KROV = boja('#d9d8d2'); SMEDJE = boja('#7a5442')
SATOR = boja('#5a4034'); SATOR_S = boja('#6b4d3f'); CRVENA = boja('#d8493a'); NARANDZA = boja('#e8823a')
ZELENA_S = boja('#8cc63f'); TIRKIZ = boja('#7fcbe0'); PLAVA_C = boja('#2766b4'); PIJESAK = boja('#d8bd8a')
TUJA = boja('#33501f'); TUJA_S = boja('#40602a'); ROZA = boja('#d99a92'); ZIDIC = boja('#8f8a80')

