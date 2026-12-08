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
for s0, s1, t0, t1 in ((LU + 4, LU + 12, -6, LV + 16), (64, LU + 5, LV + 4, LV + 16)):   # južni zid i svlačionice bez drveća
    ocisti_zelenilo(lambda t, q=smjer_ccw([T(s0, t0), T(s1, t0), T(s1, t1), T(s0, t1)]): unutra(q, t))
# sjeverno od stadiona do pomoćnog terena je pokošena livada, bez drveća
podloga(m, [(257, 342), (282, 332), (300, 340), (343, 365), (352, 379), (298, 407), (264, 392)], boja('#6d944a'), 0.03)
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

# ------------------------------------------ ograda terena ------------------------------------------
# po fotografijama nema ograde oko cijelog terena: zelena ograda je pred tribinom i iza sjevernog gola
OGRADA_Z = boja('#2f6b45')
ograda(m, [lok(0.5, 0.2), lok(LU - 0.5, 0.2)], 1.1, OGRADA_Z, 2.6, (0.55, 1.0))
ograda(m, [lok(-0.8, 0.2), lok(-0.8, LV)], 1.0, OGRADA_Z, 3.0, (0.9,))
na_travi([(0, LV + 0.3), (68, LV + 0.3), (68, LV + 1.5), (0, LV + 1.5)], boja('#cfccc0'), 0.07)   # staza uz istočnu liniju

# ------------------------------------- zapadna natkrivena tribina ----------------------------------
P = tlocrt('w1080917710')
duge = sorted(range(len(P)), key=lambda i: -(P[(i + 1) % len(P)] - P[i]).length)[:2]
cs = sum(SR, Vector((0, 0))) / 4
pr = min(duge, key=lambda i: ((P[i] + P[(i + 1) % len(P)]) / 2 - cs).length)
a, b = P[pr], P[(pr + 1) % len(P)]; d = b - a; L = d.length; u = d / L; n = normala(P, pr); ang = math.atan2(u.y, u.x)
dub = max((p - a).dot(-n) for p in P); zz = min(zt(p.x, p.y) for p in P)
def tr(s, d_): return a + u * s - n * d_                   # s duž tribine, d_ od prednjeg zida unazad
def kvadar(s, d_, z, sir, dubina, vis, rgb):
    q = tr(s, d_); m.kutija(q.x, q.y, zz + z, sir, dubina, vis, ang, rgb)
# prednji zid: krem s kosim zelenim poljima
kvadar(L / 2, 0.15, -0.3, L, 0.3, 1.8, KREM)
_L, _u, _n, blok, ploha, tacka = lice(P, m, pr, zz)
s = 1.0
while s < L - 7:
    q = [(s, 0.1), (s + 6.5, 0.1), (s + 6.5, 1.2), (s + 2.5, 0.35)]
    m.poly([tacka(x, z, 0.03) for x, z in q], ZELENA)
    s += 9.0
m.poly([tacka(L / 2 - 1.4, 0.55, 0.06), tacka(L / 2 + 1.4, 0.55, 0.06), tacka(L / 2 + 1.4, 1.25, 0.06), tacka(L / 2 - 1.4, 1.25, 0.06)], BIJELO)
tekst(col, 'Tabla na tribini', 'NK PODGRMEČ', tacka(L / 2, 0.9, 0.1), n, 0.42, 2.6, tuple(TAMNO))
# redovi sjedala
redova = 5; korak = (dub - 0.9) / redova
for r in range(redova):
    d_ = 0.5 + korak * (r + 0.5)
    kvadar(L / 2, d_, 0.0, L, korak, 0.9 + r * 0.45, BETON)
    s = 0.7
    while s < L - 0.7:
        kvadar(s, d_ + 0.1, 0.9 + r * 0.45, 0.5, 0.42, 0.28, ZELENA if rnd.random() < 0.75 else BIJELO); s += 0.72
# zadnji i bočni zidovi, stubovi i krov od zelenog lima
kvadar(L / 2, dub - 0.1, -0.3, L, 0.25, 4.9, KREM)
for s in (0.12, L - 0.12):
    kvadar(s, dub * 0.65, -0.3, 0.25, dub * 0.7, 4.4, KREM)
for k_ in range(int(L // 5.6) + 1):
    s = min(L - 0.3, 0.3 + k_ * (L - 0.6) / int(L // 5.6))
    kvadar(s, 0.45, 1.5, 0.2, 0.2, 3.9, KREM)
    greda(m, (*tr(s, 0.0), zz + 5.35), (*tr(s, dub + 0.4), zz + 4.55), 0.22, boja('#8a7a58'))
prednji, zadnji = -0.7, dub + 0.7
krov = [(*tr(-0.5, prednji), zz + 5.55), (*tr(L + 0.5, prednji), zz + 5.55),
        (*tr(L + 0.5, zadnji), zz + 4.65), (*tr(-0.5, zadnji), zz + 4.65)]
obje_strane(m, krov, ZELENI_KROV)
for k_ in range(int(L // 1.6)):                           # rebra lima
    s = 0.8 + k_ * 1.6
    greda(m, (*tr(s, prednji), zz + 5.6), (*tr(s, zadnji), zz + 4.7), 0.09, boja('#3a7a61'))
kvadar(L / 2, prednji + 0.05, 5.15, L + 1.1, 0.16, 0.45, ZELENI_KROV)

# -------------------------------- sjever: mreže za lopte i nadstrešnice ----------------------------
def mreza_za_lopte(od, do, visina=6.0, stub=STUB):
    a, b = Vector((od[0], -od[1])), Vector((do[0], -do[1])); br = max(1, round((b - a).length / 4.5))
    for i in range(br + 1):
        p = a.lerp(b, i / br); z = zt(p.x, p.y)
        greda(m, (p.x, p.y, z), (p.x, p.y, z + visina), 0.14, stub)
        if i == br: break
        q = a.lerp(b, (i + 1) / br); zq = zt(q.x, q.y)
        for k_ in range(1, int(visina / 0.7) + 1):
            h = k_ * 0.7
            greda(m, (p.x, p.y, z + h), (q.x, q.y, zq + h), 0.025, LIM)
        for j in range(1, 4):
            r = p.lerp(q, j / 4); zr = zt(r.x, r.y)
            greda(m, (r.x, r.y, zr + 0.3), (r.x, r.y, zr + visina - 0.1), 0.025, LIM)
mreza_za_lopte(lok(-2.0, 12.0), lok(-2.0, LV - 12.0), 6.5)
mreza_za_lopte(lok(LU + 1.5, 16.0), lok(LU + 1.5, LV - 16.0), 5.0, LIM)
ang_v = math.atan2(vv.y, vv.x); ang_u = math.atan2(uu.y, uu.x)
for t in (8.0, LV - 10.0):                                # klupe za gledaoce iza sjevernog gola
    for dt in (-2.6, 0.0, 2.6):                           # bijele ploče ispred klupa
        q = T(-3.0, t + dt); m.kutija(q.x, q.y, zt(q.x, q.y), 2.4, 0.12, 1.1, ang_v, BIJELO)
    for red, (ds, h) in enumerate(((-4.4, 0.45), (-5.3, 0.85))):
        q = T(ds, t); z = zt(q.x, q.y)
        m.kutija(q.x, q.y, z + h, 7.2, 0.4, 0.1, ang_v, boja('#8a5a32'))
        for dv in (-3.4, -1.1, 1.1, 3.4):
            r = q + vv * dv; m.kutija(r.x, r.y, z, 0.12, 0.12, h + 0.45, ang_v, STUB)

# ------------------------------- istočni zid s reklamama i južni zid -------------------------------
zid(m, [lok(-3.0, LV + 4.0), lok(66.0, LV + 4.0)], 2.0, 0.25, boja('#cfc9b6'), boja('#b8b2a0'))
# veliki betonski zid: južna strana prema Westalu, pa iza svlačionica do zgrade iza stadiona (po korisniku)
zid(m, [lok(LU + 4.0, -12.0), (416.0, 472.0), (411.0, 454.5), (397.5, 432.5), (385.0, 419.0)], 3.8, 0.5,
    boja('#a9a69d'), boja('#bdbab1'))
# reklamne table bez natpisa (koje su stvarno firme, na fotografijama se ne čita)
BOJE = ('#1f4a8c', '#b9332b', '#e9e7df', '#1e6b46', '#24365e', '#d9a51f', '#e9e7df', '#b9332b')
def reklama(s, t, ugao, pomak, hx):
    q = T(s, t); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z + 0.7, 5.6, 0.1, 1.1, ugao, boja(hx))
    r = q + pomak * 0.08
    m.kutija(r.x, r.y, z + 1.1, 3.6, 0.06, 0.3, ugao, BIJELO if hx != '#e9e7df' else boja('#3a3d42'))
for k_ in range(10):
    reklama(4.0 + k_ * 6.3, LV + 3.8, ang_u, -vv, BOJE[k_ % 8])
for k_ in range(6):
    reklama(LU + 3.8, 8.0 + k_ * 9.0, ang_v, -uu, BOJE[(k_ + 3) % 8])
# stub rasvjete stoji uz terenski rub pred tribinom
q = T(LU * 0.42, 1.2); z = zt(q.x, q.y)
m.kutija(q.x, q.y, z, 0.25, 0.25, 14.0, 0, TAMNO)
m.kutija(q.x, q.y, z + 14.0, 1.4, 0.5, 0.45, ang_u, TAMNO)

# --------------------------------------- klupe za igrače -------------------------------------------
ZUTA = boja('#e8c31f')
for s, duz in ((16.0, 3.0), (40.0, 4.6), (57.0, 4.6)):   # žute natkrivene klupe uz istočnu liniju
    q = T(s, LV + 2.3); z = zt(q.x, q.y)
    zad = q + vv * 0.7
    m.kutija(zad.x, zad.y, z, duz, 0.1, 1.9, ang_u, ZUTA)
    for du in (-duz / 2, duz / 2):
        r = q + uu * du; m.kutija(r.x, r.y, z, 0.1, 1.5, 1.7, ang_u, ZUTA)
    m.kutija(q.x, q.y, z + 1.9, duz + 0.2, 1.7, 0.12, ang_u, ZUTA)
    m.kutija(q.x, q.y, z + 0.42, duz - 0.3, 0.45, 0.1, ang_u, TAMNO)

# ------------------------------------- žuta zgrada svlačionica --------------------------------------
S_ = tlocrt('ms_400_445'); zs = min(zt(p.x, p.y) for p in S_)
ZID_S = boja('#e9c53c'); VS = 3.2
ocisti_zelenilo(lambda t: unutra(S_, t))
teren = sum(SR, Vector((0, 0))) / 4
for i in range(len(S_)):
    L_, u_, n_, blok, ploha, tacka = lice(S_, m, i, zs)
    ploha(0, L_, -0.6, VS, ZID_S)
    blok(L_ / 2, -0.2, L_ + 0.04, 0.06, 0.6, boja('#8f8a7c'), 0.0)
    if L_ < 12 or n_.dot(teren - S_[i]) < 0: continue       # vrata i prozori gledaju na teren
    br = int(L_ // 3.2); w = L_ / br
    for j in range(br):
        s = w * (j + 0.5)
        if j % 2: ploha(s - 0.5, s + 0.5, 0.05, 2.2, boja('#6d4a32'), 0.05)
        else:
            ploha(s - 0.65, s + 0.65, 1.1, 2.3, BIJELO, 0.04); ploha(s - 0.55, s + 0.55, 1.2, 2.2, TAMNO, 0.06)
    blok(L_ / 2, 2.55, L_ * 0.5, 1.5, 0.1, BIJELO, 0.0)      # nadstrešnica nad ulazima
# krov na dvije vode od lima, južni dio plavi
i = max(range(len(S_)), key=lambda i: (S_[(i + 1) % len(S_)] - S_[i]).length)
a_, b_ = S_[i], S_[(i + 1) % len(S_)]
duzina = (b_ - a_).length; os_ = (b_ - a_) / duzina; nu = Vector((-os_.y, os_.x))
sir = max((p - a_).dot(nu) for p in S_)
if os_.y < 0:                                              # os ide od sjevera prema jugu
    def kr(s, w, h): p = a_ + os_ * s + nu * w; return (p.x, p.y, zs + h)
else:
    def kr(s, w, h): p = a_ + os_ * (duzina - s) + nu * w; return (p.x, p.y, zs + h)
for s0, s1, rgb in ((-0.3, duzina * 0.76, boja('#a9adb2')), (duzina * 0.76, duzina + 0.3, boja('#3d6fb0'))):
    obje_strane(m, [kr(s0, -0.4, VS), kr(s1, -0.4, VS), kr(s1, sir / 2, VS + 1.0), kr(s0, sir / 2, VS + 1.0)], rgb)
    obje_strane(m, [kr(s0, sir / 2, VS + 1.0), kr(s1, sir / 2, VS + 1.0), kr(s1, sir + 0.4, VS), kr(s0, sir + 0.4, VS)], rgb)
for s in (0.0, duzina):
    obje_strane(m, [kr(s, 0, VS), kr(s, sir, VS), kr(s, sir / 2, VS + 1.0)], ZID_S)

# ------------------------------- pomoćni teren s umjetnom travom -----------------------------------
A = [Vector((260.0, 342.5)), Vector((281.0, 333.8)), Vector((297.3, 370.0)), Vector((276.0, 378.8))]
def pm(s, t):
    """s popreko (0 zapad, 1 istok), t uzduž (0 sjever, 1 jug) -> lokalno"""
    return tuple(A[0].lerp(A[1], s).lerp(A[3].lerp(A[2], s), t))
podloga(m, [pm(-0.09, -0.06), pm(1.09, -0.06), pm(1.09, 1.06), pm(-0.09, 1.06)], boja('#8f8f86'), 0.06)
for i in range(8):
    podloga(m, [pm(0, i / 8), pm(1, i / 8), pm(1, (i + 1) / 8), pm(0, (i + 1) / 8)], UMJETNA[i % 2], 0.085, ocisti=False)
def linija(a, b):
    a, b = B(a), B(b); d = (b - a).normalized(); n = Vector((-d.y, d.x)) * 0.09
    obje_strane(m, [(q.x, q.y, zt(q.x, q.y) + 0.11) for q in (a - n, b - n, b + n, a + n)], CRTA)
def okvir_pm(s0, t0, s1, t1):
    r = [pm(s0, t0), pm(s1, t0), pm(s1, t1), pm(s0, t1)]
    for a, b in zip(r, r[1:] + r[:1]): linija(a, b)
okvir_pm(0.05, 0.03, 0.95, 0.97); linija(pm(0.05, 0.5), pm(0.95, 0.5))
okvir_pm(0.25, 0.03, 0.75, 0.17); okvir_pm(0.25, 0.83, 0.75, 0.97)
k_ = [pm(0.5 + 0.16 * math.cos(i * math.tau / 20), 0.5 + 0.09 * math.sin(i * math.tau / 20)) for i in range(20)]
for a, b in zip(k_, k_[1:] + k_[:1]): linija(a, b)
for t, sm in ((0.03, 1), (0.97, -1)):
    a, b = B(pm(0.38, t)), B(pm(0.62, t))
    for q in (a, b): greda(m, (q.x, q.y, zt(q.x, q.y)), (q.x, q.y, zt(q.x, q.y) + 2.0), 0.14, BIJELO)
    greda(m, (a.x, a.y, zt(a.x, a.y) + 2.0), (b.x, b.y, zt(b.x, b.y) + 2.0), 0.14, BIJELO)
rub = [pm(-0.07, -0.045), pm(1.07, -0.045), pm(1.07, 1.045), pm(-0.07, 1.045), pm(-0.07, -0.045)]
for a, b in zip(rub, rub[1:]): mreza_za_lopte(a, b, 4.2, OGRADA)
for p in rub[:4]:                                         # četiri stuba rasvjete
    q = B(p); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 0.2, 0.2, 8.0, 0, LIM); m.kutija(q.x, q.y, z + 8.0, 0.9, 0.35, 0.35, 0.4, TAMNO)

m.objekat(col, kit.mat_atribut('Stadion Podgrmeč · boje', 0.85))
log('stadion Podgrmeč')
