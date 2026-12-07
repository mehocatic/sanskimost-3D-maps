# Faza znamenitosti (generator): Stadion NK Podgrmeč (Ulica Muse Ćazima Ćatića 24). Po satelitu i
# fotografijama s Google karata (2021, 2023, 2026): natkrivena tribina sa zelenim krovom i kremastim
# zidom sa zelenim poljima na zapadu, izlizana trava pred golovima, visoke mreže za lopte na sjeveru,
# zid s reklamama na istoku i pomoćni teren s umjetnom travom na sjeverozapadu.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Stadion Podgrmeč')
rnd = random.Random(1946)
m = kit.Mreza('Stadion Podgrmec')

BIJELO = boja('#eeece5'); TAMNO = boja('#33353a'); CRTA = boja('#e6e6da'); KREM = boja('#e3dcc0')
ZELENI_KROV = boja('#2f6a52'); ZELENA = boja('#3c7a52'); OGRADA = boja('#3d4a45'); BETON = boja('#b1aea4')
TRAVA = (boja('#66903f'), boja('#6f9a45')); ZEMLJA = boja('#a08a62'); STUB = boja('#d8c63a')
LIM = boja('#9ca0a4'); UMJETNA = (boja('#3f7f47'), boja('#468a4e'))

SR = [B(p) for p in ((298, 407), (348, 502), (402, 474), (352, 379))]
O = SR[0]; U = SR[1] - SR[0]; V = SR[3] - SR[0]; LU, LV = U.length, V.length; uu, vv = U / LU, V / LV

def T(s, t): return O + uu * s + vv * t                    # s: od sjevera na jug, t: od tribine na istok
def lok(s, t):
    q = T(s, t); return (q.x, -q.y)
def na_travi(pts, rgb, dz):
    Q = smjer_ccw([T(s, t) for s, t in pts]); ploha_po_terenu(m, Q, lambda p: zt(p.x, p.y) + dz, rgb, 3.0)

ocisti_zelenilo(lambda t: unutra(smjer_ccw([T(-9, -13), T(LU + 5, -13), T(LU + 5, LV + 5), T(-9, LV + 5)]), t))
na_travi([(-8, -3), (LU + 3, -3), (LU + 3, LV + 3), (-8, LV + 3)], TRAVA[0], 0.035)
pruga = (LU - 4) / 14
for i in range(14):
    na_travi([(2 + i * pruga, 2), (2 + (i + 1) * pruga, 2), (2 + (i + 1) * pruga, LV - 2), (2 + i * pruga, LV - 2)],
             TRAVA[i % 2], 0.05)
# izlizana zemlja pred golovima i po sredini
def mrlja(s, t, rs, rt, rgb, dz=0.06):
    na_travi([(s + rs * math.cos(a * math.tau / 12) * rnd.uniform(0.75, 1.15),
               t + rt * math.sin(a * math.tau / 12) * rnd.uniform(0.75, 1.15)) for a in range(12)], rgb, dz)
mrlja(7.5, LV / 2, 4.5, 5.5, ZEMLJA, 0.062)
mrlja(LU - 7.5, LV / 2, 4.5, 5.0, ZEMLJA, 0.063)
for k_ in range(14):
    mrlja(rnd.uniform(14, LU - 14), LV / 2 + rnd.uniform(-8, 8), rnd.uniform(1.0, 3.0), rnd.uniform(0.8, 2.0),
          boja('#7f8f4a'), 0.052 + k_ * 0.0004)

def crta(s0, t0, s1, t1, deb=0.2):
    a, b = Vector((s0, t0)), Vector((s1, t1)); d = (b - a).normalized(); n = Vector((-d.y, d.x)) * deb / 2
    na_travi([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], CRTA, 0.09)
def okvir_crta(s0, t0, s1, t1):
    crta(s0, t0, s1, t0); crta(s1, t0, s1, t1); crta(s1, t1, s0, t1); crta(s0, t1, s0, t0)
def krug(s, t, r, od=0.0, do=math.tau, br=32):
    for i in range(br):
        a0, a1 = od + (do - od) * i / br, od + (do - od) * (i + 1) / br
        crta(s + r * math.cos(a0), t + r * math.sin(a0), s + r * math.cos(a1), t + r * math.sin(a1))
okvir_crta(3, 3, LU - 3, LV - 3); crta(LU / 2, 3, LU / 2, LV - 3)
krug(LU / 2, LV / 2, 9)
for kraj, sm in ((3, 1), (LU - 3, -1)):
    okvir_crta(kraj, LV / 2 - 18, kraj + sm * 15, LV / 2 + 18)
    okvir_crta(kraj, LV / 2 - 8, kraj + sm * 5, LV / 2 + 8)
    krug(kraj + sm * 10.5, LV / 2, 8, -0.95 if sm > 0 else math.pi - 0.95, 0.95 if sm > 0 else math.pi + 0.95, 10)

def gol(sredina_s, sm, sir=7.32, vis=2.44):
    """bijeli okvir gola s mrežom iza"""
    def p3(s, t, h):
        q = T(s, t); return (q.x, q.y, zt(q.x, q.y) + h)
    t0, t1 = LV / 2 - sir / 2, LV / 2 + sir / 2; iza = sredina_s - sm * 1.8
    for t in (t0, t1):
        greda(m, p3(sredina_s, t, 0), p3(sredina_s, t, vis), 0.16, BIJELO)
        greda(m, p3(sredina_s, t, vis), p3(iza, t, vis * 0.8), 0.08, BIJELO)
        greda(m, p3(iza, t, vis * 0.8), p3(iza, t, 0), 0.08, BIJELO)
    greda(m, p3(sredina_s, t0, vis), p3(sredina_s, t1, vis), 0.16, BIJELO)
    for i in range(9):
        t = t0 + sir * i / 8
        greda(m, p3(sredina_s, t, vis), p3(iza, t, vis * 0.8), 0.03, LIM)
        greda(m, p3(iza, t, vis * 0.8), p3(iza, t, 0), 0.03, LIM)
    for h in (0.5, 1.1, 1.7):
        greda(m, p3(iza, t0, h), p3(iza, t1, h), 0.03, LIM)
gol(3, 1); gol(LU - 3, -1)

m.objekat(col, kit.mat_atribut('Stadion Podgrmeč · boje', 0.85))
log('stadion Podgrmeč')
