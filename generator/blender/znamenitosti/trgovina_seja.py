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
EW = Vector((-0.92, 0.392)); ES = Vector((0.392, 0.92))
def T(w, s):
    p = IZVOR + EW * w + ES * s; return (p.x, p.y)
def TB_(w, s): return B(T(w, s))
def pravokutnik(w0, w1, s0, s1): return smjer_ccw([TB_(*p) for p in ((w0, s0), (w1, s0), (w1, s1), (w0, s1))])
def z_tla(P): return min(zt(p.x, p.y) for p in P)

def pod(pts, rgb, dz, korak=2.5, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def stranica(P, smjer):
    """indeks stranice čija normala najviše gleda u smjeru (w, s)"""
    d = EW * smjer[0] + ES * smjer[1]; d = Vector((d.x, -d.y))
    return max(range(len(P)), key=lambda i: normala(P, i).dot(d))

def zidovi(P, z0, h, rgb, sokl=0.35):
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, sokl, SOKL); ploha(0, L, sokl, h, rgb)

def dvovodni(w0, w1, s0, s1, z, vis, rgb, rgb2, uzduz_s=True, pre=0.25, zid=FASADA):
    """krov na dvije vode; sljeme duž s (uzduz_s) ili duž w, sa zabatnim trouglovima"""
    if uzduz_s:
        sr = (w0 + w1) / 2
        plohe = (((w0 - pre, s0), (sr, s0), (sr, s1), (w0 - pre, s1)), ((sr, s0), (w1 + pre, s0), (w1 + pre, s1), (sr, s1)))
        visine = ((0, vis, vis, 0), (vis, 0, 0, vis))
        zabati = (((w0, s0), (w1, s0), (sr, s0)), ((w1, s1), (w0, s1), (sr, s1)))
    else:
        sr = (s0 + s1) / 2
        plohe = (((w0, s0 - pre), (w1, s0 - pre), (w1, sr), (w0, sr)), ((w0, sr), (w1, sr), (w1, s1 + pre), (w0, s1 + pre)))
        visine = ((0, 0, vis, vis), (vis, vis, 0, 0))
        zabati = (((w0, s0), (w0, s1), (w0, sr)), ((w1, s1), (w1, s0), (w1, sr)))
    for k_, (pl, vs) in enumerate(zip(plohe, visine)):
        pts = [(*TB_(*p), z + v) for p, v in zip(pl, vs)]
        a, b, c = (Vector(pts[i]) for i in (0, 1, 2))
        if (b - a).cross(c - a).z < 0: pts.reverse()
        m.poly(pts, rgb if k_ == 0 else rgb2)
    for a, b, v in zabati:
        obje_strane(m, [(*TB_(*a), z), (*TB_(*b), z), (*TB_(*v), z + vis)], zid)
    broj = int(((s1 - s0) if uzduz_s else (w1 - w0)) // 2.4)            # rebra lima
    for j in range(1, broj + 1):
        t = j * 2.4
        if uzduz_s:
            for wa in (w0 - pre, w1 + pre):
                greda(m, (*TB_(wa, s0 + t), z + 0.04), (*TB_((w0 + w1) / 2, s0 + t), z + vis + 0.04), 0.07, rgb2)
        else:
            for sa in (s0 - pre, s1 + pre):
                greda(m, (*TB_(w0 + t, sa), z + 0.04), (*TB_(w0 + t, (s0 + s1) / 2), z + vis + 0.04), 0.07, rgb2)

