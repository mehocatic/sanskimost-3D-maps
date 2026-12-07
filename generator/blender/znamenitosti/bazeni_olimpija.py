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

def pod(pts, rgb, dz, korak=3.0, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def S100(sx, sy):
    """piksel pomoćnog Esri snimka (8 px/m, sredina -3140, -490) -> lokalno (x, z)"""
    return (-3140.0 + (sx - 400) / 8.0, -490.0 + (sy - 320) / 8.0)

def valjak(c, r, z0, h, rgb, seg=12, r2=None, pomak=0.0):
    r2 = r if r2 is None else r2; p = B(c)
    for i in range(seg):
        a0, a1 = pomak + 2 * math.pi * i / seg, pomak + 2 * math.pi * (i + 1) / seg
        m.poly([(p.x + r * math.cos(a0), p.y + r * math.sin(a0), z0), (p.x + r * math.cos(a1), p.y + r * math.sin(a1), z0),
                (p.x + r2 * math.cos(a1), p.y + r2 * math.sin(a1), z0 + h), (p.x + r2 * math.cos(a0), p.y + r2 * math.sin(a0), z0 + h)], rgb)
        m.poly([(p.x, p.y, z0 + h), (p.x + r2 * math.cos(a0), p.y + r2 * math.sin(a0), z0 + h),
                (p.x + r2 * math.cos(a1), p.y + r2 * math.sin(a1), z0 + h)], rgb)

def glatko(P, n=4):
    out = []; N = len(P)
    for i in range(N):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for k_ in range(n):
            t = k_ / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out

# ================================================ tlo ====================================================
TRAVNJAK = [(-3180.0, -549.0), (-3113.0, -523.0), (-3095.0, -508.0), (-3092.0, -495.0), (-3112.0, -449.0), (-3122.0, -442.0),
            (-3188.0, -446.0), (-3217.0, -458.0), (-3217.0, -476.0), (-3200.0, -519.0), (-3191.0, -537.0)]
_Y = smjer_ccw([B(p) for p in TRAVNJAK]); ocisti_zelenilo(lambda t: unutra(_Y, t))
PARKING = [(-3172.0, -561.0), (-3150.0, -556.5), (-3135.0, -552.5), (-3084.0, -534.5), (-3077.0, -531.0), (-3089.0, -509.0),
           (-3113.0, -520.0), (-3118.0, -523.5), (-3178.0, -547.0)]
pod(PARKING, ASFALT, 0.12)
PLATO = [S100(*p) for p in ((228, 66), (400, 135), (560, 200), (590, 190), (662, 330), (652, 345), (612, 460), (578, 560), (548, 606),
                            (490, 612), (420, 592), (330, 612), (250, 585), (165, 522), (160, 455), (140, 385), (112, 300), (150, 232))]
pod(PLATO, PLOCE, 0.14, korak=2.5)

