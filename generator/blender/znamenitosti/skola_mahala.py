# Faza znamenitosti (generator): OŠ "Mahala" i Sportsko-rekreativni centar Mahala (OSM sports_centre
# w1564983626), po Esri satelitu, snimcima dronom (usksport.ba, novembar 2023) i fotografiji škole
# (Wikimedia Commons, maj 2023).
# - škola: dva duga dvoetažna krila sa sivim limenim četverovodnim krovovima i trakama prozora, srednji
#   spoj sa staklenim hodnikom prema dvorištu, bijela sportska sala na jugozapadu i niži bijeli aneks
# - stadion: umjetna trava 93 x 48 m s linijama i golovima, tartan staza s 6 traka i produženim
#   sprinterskim pravcem prema školi, svijetli pojas između staze i terena, klupe za rezerve
# - crveni rukometni teren s plavim golmanskim prostorima i ogradom s obojenim daskama, plavi teniski
#   teren, svlačionice s crvenim krovom, parking ispred škole i dječije igralište s pijeskom
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('OŠ Mahala i sportski centar')
rnd = random.Random(41)
m = kit.Mreza('OŠ Mahala i SRC')
tlo = kit.Mreza('OŠ Mahala · trava'); kit.TRAVNATI.add('OŠ Mahala · trava')
tanjiri = kit.Mreza('OŠ Mahala · tanjiri svjetiljki')

ZID = boja('#dcd8cf'); ZID_G = boja('#c9c5bb'); SOKL = boja('#8f8c86'); BIJELO = boja('#ecebe6')
BIJELO_S = boja('#e2e1db'); STAKLO = boja('#4d6072'); KROV = boja('#6b7177'); KROV_T = boja('#5c6268')
OKVIR = boja('#f2f1ec'); DIMNJAK = boja('#a9a49a'); TAMNO = boja('#2c2c2e')
TARTAN = boja('#b5523f'); TARTAN_T = boja('#a8483a'); BEZ = boja('#d6c8a6'); CRTA = boja('#f1efe8')
TRAVA_1, TRAVA_2 = (0.10, 0.30, 0.07), (0.13, 0.36, 0.09)            # umjetna trava u dva tona (linearno)
RUKOMET = boja('#b04a3c'); PLAVO = boja('#2f6db0'); TENIS = boja('#2a5aa0'); TENIS_R = boja('#3f78b8')
ASFALT = boja('#6f7275'); PIJESAK = boja('#d9c79e'); ZELENA_O = boja('#283f30'); CRVENI_KROV = boja('#b4553a')
DASKE = [boja(h) for h in ('#2f6db0', '#e3bd3a', '#f1efe8')]

def L(p): return B(p)                                           # lokalno (x, z) -> Blender
def pod(pts, rgb, dz, mreza=None, korak=2.0, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(mreza or m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def kvad(ps, dz, rgb, mreza=None):
    """četverougao (lokalne tačke) na terenu, okrenut prema gore"""
    q = [B(p) for p in ps]
    if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
    (mreza or m).poly([(t.x, t.y, zt(t.x, t.y) + dz) for t in q], rgb)

def linija(a, b, rgb, dz, sir=0.12):
    a, b = B(a), B(b); d = b - a
    if d.length < 0.05: return
    n = Vector((-d.y, d.x)).normalized() * sir / 2; k_ = max(1, int(d.length / 3.0))
    for i in range(k_):
        p, q = a + d * (i / k_), a + d * ((i + 1) / k_)
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p - n, q - n, q + n, p + n)], rgb)

def niz(pts, rgb, dz, sir=0.12, zatvoren=False):
    for i in range(len(pts) - (0 if zatvoren else 1)): linija(pts[i], pts[(i + 1) % len(pts)], rgb, dz, sir)

def okvir(o, e1, e2):
    """lokalni okvir: tačka o + e1 * a + e2 * b, rezultat lokalno (x, z)"""
    def f(a, b): p = o + e1 * a + e2 * b; return (p.x, p.y)
    return f

# okvir škole: s uz duga krila (prema sjeveroistoku), t poprijeko (prema jugoistoku), ishodište u
# zapadnom uglu OSM tlocrta w226889071
E1 = Vector((0.722, -0.692)).normalized(); E2 = Vector((-E1.y, E1.x))
S = okvir(Vector((117.0, 1181.0)), E1, E2)
# okvir stadiona: u uz dužu osu terena (prema jugozapadu), b poprijeko (prema jugoistoku), sredina terena
U = Vector((-0.7435, 0.668)).normalized(); V = Vector((-U.y, U.x))
if V.dot(Vector((0.668, 0.7435))) < 0: V = -V
T = okvir(Vector((208.25, 1239.0)), U, V)
BE1, BE2 = Vector((E1.x, -E1.y)), Vector((E2.x, -E2.y))                 # isti smjerovi u Blenderu

# ================================================ škola =============================================
def pravougaonik(f, a0, a1, b0, b1): return [f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)]

def zidovi(P, h, zid, sokl=0.6, z0=None):
    z0 = min(zt(p.x, p.y) for p in P) if z0 is None else z0
    for i in range(len(P)):
        L_, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L_, -0.6, sokl, SOKL); ploha(0, L_, sokl, h, zid)
    return z0

def trake_prozora(P, z0, etaze, korak=2.6, sir=2.2, vis=1.5, dno=1.1, najmanje=8.0, preskoci=()):
    """trake prozora s bijelim okvirima po etažama na stranama dužim od 'najmanje'"""
    for i in range(len(P)):
        L_, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L_ < najmanje or i in preskoci: continue
        broj = int((L_ - 1.0) // korak); s0 = (L_ - broj * korak) / 2
        for e in etaze:
            z = dno + e
            ploha(s0 - 0.12, s0 + broj * korak + 0.12, z - 0.12, z + vis + 0.12, OKVIR, 0.03)
            for k_ in range(broj):
                s = s0 + korak * (k_ + 0.5)
                ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, 0.06)
                ploha(s - 0.04, s + 0.04, z, z + vis, OKVIR, 0.08)

def cetverovodni(P, z, uspon, pre, rgb, sljeme=None):
    """četverovodni krov nad pravougaonikom P (dulja strana P[0]-P[1])"""
    a, b, c, d = uvuci(P, -pre)
    du = (b - a).length; dv = (d - a).length; u_ = (b - a) / du; v_ = (d - a) / dv
    k_ = min(dv / 2, du / 2)
    r0 = a + u_ * k_ + v_ * dv / 2; r1 = b - u_ * k_ + v_ * dv / 2; zv = z + uspon
    for p_, q_, r_, s_ in ((a, b, r1, r0), (c, d, r0, r1)):
        m.poly([(p_.x, p_.y, z), (q_.x, q_.y, z), (r_.x, r_.y, zv), (s_.x, s_.y, zv)], rgb)
    m.poly([(b.x, b.y, z), (c.x, c.y, z), (r1.x, r1.y, zv)], sljeme or rgb)
    m.poly([(d.x, d.y, z), (a.x, a.y, z), (r0.x, r0.y, zv)], sljeme or rgb)
    ploha_krova(m, [a, b, c, d], z - 0.02, KROV_T)

def krilo(s0, s1, t0, t1, h=7.4, krov=True, preskoci=()):
    P = smjer_ccw([B(p) for p in pravougaonik(S, s0, s1, t0, t1)])
    z0 = zidovi(P, h, ZID)
    trake_prozora(P, z0, (0.0, 3.5), preskoci=preskoci)
    for i in range(len(P)):                                           # vijenac između etaža
        L_, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L_, 3.25, 3.4, ZID_G, 0.02); ploha(0, L_, h - 0.25, h, ZID_G, 0.02)
    if krov:
        Q = [B(p) for p in pravougaonik(S, s0, s1, t0, t1)]
        cetverovodni(smjer_ccw(Q) if True else Q, z0 + h, 1.6, 0.45, KROV)
    return P, z0

# sjeverozapadno i jugoistočno krilo (dvije etaže), srednji spoj s ravnim krovom
PA, zA = krilo(20.0, 60.0, 0.0, 9.5)
PB, zB = krilo(20.0, 58.5, 20.5, 31.0)
PC = smjer_ccw([B(p) for p in pravougaonik(S, 20.0, 44.0, 9.5, 20.5)])
zC = zidovi(PC, 7.0, ZID_G)
ploha_krova(m, uvuci(PC, -0.15), zC + 7.05, KROV_T)
for i in range(len(PC)):                                              # stakleni spoj prema dvorištu
    L_, u, n, blok, ploha, tacka = lice(PC, m, i, zC)
    sred = Vector(tacka(L_ / 2, 0)[:2])
    if (sred - B(S(44.0, 15.0))).length < 2.0:
        ploha(0.4, L_ - 0.4, 0.9, 6.6, STAKLO, 0.05)
        for k_ in range(1, int(L_ // 1.6)): ploha(k_ * 1.6 - 0.05, k_ * 1.6 + 0.05, 0.9, 6.6, OKVIR, 0.07)
        ploha(0.4, L_ - 0.4, 3.45, 3.6, OKVIR, 0.07)
# niski stakleni hodnik s kosim krovom između krila (vidi se na fotografiji sa sjevera)
H0 = smjer_ccw([B(p) for p in pravougaonik(S, 44.0, 46.8, 9.5, 20.5)])
zH = zidovi(H0, 3.2, STAKLO, sokl=0.5)
for i in range(len(H0)):
    L_, u, n, blok, ploha, tacka = lice(H0, m, i, zH)
    for k_ in range(0, int(L_ // 1.5) + 1): ploha(k_ * 1.5 - 0.05, k_ * 1.5 + 0.05, 0.5, 3.2, OKVIR, 0.04)
a_, b_, c_, d_ = [B(p) for p in (S(43.8, 9.3), S(47.2, 9.3), S(47.2, 20.7), S(43.8, 20.7))]
m.poly([(a_.x, a_.y, zH + 3.9), (b_.x, b_.y, zH + 3.25), (c_.x, c_.y, zH + 3.25), (d_.x, d_.y, zH + 3.9)][::-1], KROV)
m.poly([(a_.x, a_.y, zH + 3.9), (b_.x, b_.y, zH + 3.25), (c_.x, c_.y, zH + 3.25), (d_.x, d_.y, zH + 3.9)], KROV_T)
d0 = B(S(46.5, 9.0)); zd = zt(d0.x, d0.y)                              # dimnjak kotlovnice
m.kutija(d0.x, d0.y, zd, 1.1, 1.1, 11.0, math.atan2(E1.y * -1, E1.x), DIMNJAK)
m.kutija(d0.x, d0.y, zd + 11.0, 1.3, 1.3, 0.25, math.atan2(-E1.y, E1.x), SOKL)

# bijela sportska sala (jugozapad) s trakom prozora visoko i ravnim svijetlim krovom
PS = smjer_ccw([B(p) for p in pravougaonik(S, -1.0, 19.5, 1.5, 29.0)])
zS = zidovi(PS, 9.6, BIJELO, sokl=0.8)
for i in range(len(PS)):
    L_, u, n, blok, ploha, tacka = lice(PS, m, i, zS)
    if L_ > 22:
        broj = int((L_ - 2) // 3.2); s0 = (L_ - broj * 3.2) / 2
        for k_ in range(broj):
            s = s0 + 3.2 * (k_ + 0.5); ploha(s - 1.35, s + 1.35, 6.4, 8.6, STAKLO, 0.05)
        ploha(0, L_, 9.2, 9.6, BIJELO_S, 0.04)
    else:
        ploha(L_ / 2 - 1.6, L_ / 2 + 1.6, 0.0, 2.6, STAKLO, 0.05)          # ulaz u salu
        ploha(L_ / 2 - 2.2, L_ / 2 + 2.2, 2.6, 2.85, TAMNO, 0.4)
mansarda(m, PS, zS + 9.6, 0.7, 6.0, 0.25, BIJELO_S, vrh=BIJELO)
# niži bijeli aneks uz salu
PX = smjer_ccw([B(p) for p in pravougaonik(S, 19.5, 25.0, 21.5, 29.5)])
zX = zidovi(PX, 4.2, BIJELO, sokl=0.5)
trake_prozora(PX, zX, (0.0,), korak=2.0, sir=1.4, vis=1.3, najmanje=5.0)
ploha_krova(m, uvuci(PX, -0.2), zX + 4.25, BIJELO_S)

# ulaz sa sjeverozapada (staza s ulice dolazi na s ~ 41): nadstrešnica i staklena vrata
for i in range(len(PA)):
    L_, u, n, blok, ploha, tacka = lice(PA, m, i, zA)
    sred = Vector(tacka(L_ / 2, 0)[:2])
    if (sred - B(S(40.0, 0.0))).length < 3.0:
        s_ = (B(S(41.0, 0.0)) - Vector(tacka(0, 0)[:2])).length
        ploha(s_ - 1.6, s_ + 1.6, 0.0, 2.7, STAKLO, 0.08)
        ploha(s_ - 0.05, s_ + 0.05, 0.0, 2.7, OKVIR, 0.1)
        blok(s_, 3.0, 5.5, 2.6, 0.22, BIJELO_S)
        for d_ in (-2.5, 2.5):
            p_ = Vector(tacka(s_ + d_, 0, 2.4)[:2]); greda(m, (p_.x, p_.y, zA), (p_.x, p_.y, zA + 3.0), 0.12, TAMNO)

# svlačionice sa crvenim krovom (OSM w1564983618) uz sprinterski pravac
PV = tlocrt('w1564983618')
zV = zidovi(PV, 3.3, BIJELO, sokl=0.5)
for i in range(len(PV)):
    L_, u, n, blok, ploha, tacka = lice(PV, m, i, zV)
    if L_ > 5:
        for k_ in range(int(L_ // 3.0)):
            s = 1.5 + k_ * 3.0; ploha(s - 0.5, s + 0.5, 1.9, 2.6, STAKLO, 0.05)
    elif L_ > 2.5: ploha(L_ / 2 - 0.5, L_ / 2 + 0.5, 0.0, 2.2, TAMNO, 0.05)
mansarda(m, PV, zV + 3.3, 1.5, 2.6, 0.45, CRVENI_KROV)

# =============================================== stadion ============================================
A_ = 20.0; R_U, R_V = 35.5, 42.5                                       # pola pravca, poluprečnici staze
def oval(r, n=28, korak=4.0, a=A_):
    pts = []
    k_ = max(1, int(2 * a / korak))
    for i in range(n + 1):
        th = -math.pi / 2 + math.pi * i / n; pts.append((a + r * math.cos(th), r * math.sin(th)))
    for j in range(1, k_): pts.append((a - 2 * a * j / k_, r))
    for i in range(n + 1):
        th = math.pi / 2 + math.pi * i / n; pts.append((-a + r * math.cos(th), r * math.sin(th)))
    for j in range(1, k_): pts.append((-a + 2 * a * j / k_, -r))
    return [T(*p) for p in pts]

pod(oval(R_V + 1.0), BEZ, 0.06, korak=3.0)                             # podloga (i čisti drveće)
pod(oval(R_U), BEZ, 0.10, korak=3.0, ocisti=False)
I_, O_ = oval(R_U), oval(R_V)
for i in range(len(I_)):
    j = (i + 1) % len(I_)
    kvad([I_[i], I_[j], O_[j], O_[i]], 0.12, TARTAN)
# sprinterski pravac: trake se nastavljaju preko krivina prema jugozapadu i sjeveroistoku
for k_ in range(-15, 19):
    kvad([T(k_ * 4.0, -R_V), T(k_ * 4.0 + 4.0, -R_V), T(k_ * 4.0 + 4.0, -R_U), T(k_ * 4.0, -R_U)], 0.125, TARTAN)
for k_ in range(7):
    r = R_U + k_ * (R_V - R_U) / 6
    niz(oval(r), CRTA, 0.145, 0.07, zatvoren=True)
    niz([T(-60.0, -r), T(76.0, -r)], CRTA, 0.15, 0.07)
for a in (-60.0, 76.0, 0.0):                                           # start, cilj i kraj pravca
    linija(T(a, -R_V), T(a, -R_U), CRTA, 0.15, 0.35 if a == 0.0 else 0.12)

# teren: pruge umjetne trave, linije, golovi
PU, PB_ = 46.5, 24.25
for k_ in range(14):
    a0 = -PU + k_ * 2 * PU / 14
    pod([T(a0, -PB_), T(a0 + 2 * PU / 14, -PB_), T(a0 + 2 * PU / 14, PB_), T(a0, PB_)],
        TRAVA_1 if k_ % 2 else TRAVA_2, 0.13, korak=3.0, ocisti=False)
niz([T(-PU, -PB_), T(PU, -PB_), T(PU, PB_), T(-PU, PB_)], CRTA, 0.15, zatvoren=True)
linija(T(0, -PB_), T(0, PB_), CRTA, 0.15)
def luk(c, r, a0, a1, n=20):
    return [T(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
niz(luk((0, 0), 9.15, 0, 2 * math.pi, 32), CRTA, 0.15)
for s_ in (-1, 1):
    g = s_ * PU
    niz([T(g, -20.15), T(g - s_ * 16.5, -20.15), T(g - s_ * 16.5, 20.15), T(g, 20.15)], CRTA, 0.15)
    niz([T(g, -9.16), T(g - s_ * 5.5, -9.16), T(g - s_ * 5.5, 9.16), T(g, 9.16)], CRTA, 0.15)
    th = math.acos(5.5 / 9.15)
    if s_ > 0: niz(luk((g - 11.0, 0), 9.15, math.pi - th, math.pi + th, 10), CRTA, 0.15)
    else: niz(luk((g + 11.0, 0), 9.15, -th, th, 10), CRTA, 0.15)
    for b_ in (-1, 1):                                                 # kornerski lukovi prema unutra
        a0, a1 = math.atan2(0, -s_), math.atan2(-b_, 0)
        if a1 - a0 > math.pi: a1 -= 2 * math.pi
        if a0 - a1 > math.pi: a1 += 2 * math.pi
        niz(luk((g, b_ * PB_), 1.0, a0, a1, 4), CRTA, 0.15)
    # gol: stative, prečka, mreža unazad
    zg = zt(*B(T(g, 0)))
    st = [B(T(g, -3.66)), B(T(g, 3.66))]; nz = [B(T(g + s_ * 1.6, -3.66)), B(T(g + s_ * 1.6, 3.66))]
    for p_ in st: greda(m, (p_.x, p_.y, zg), (p_.x, p_.y, zg + 2.44), 0.12, CRTA)
    greda(m, (st[0].x, st[0].y, zg + 2.44), (st[1].x, st[1].y, zg + 2.44), 0.12, CRTA)
    for p_, q_ in zip(st, nz):
        greda(m, (p_.x, p_.y, zg + 2.44), (q_.x, q_.y, zg + 0.1), 0.04, BIJELO_S)
    greda(m, (nz[0].x, nz[0].y, zg + 0.1), (nz[1].x, nz[1].y, zg + 0.1), 0.04, BIJELO_S)
    for k_ in range(1, 8):
        p_ = st[0].lerp(st[1], k_ / 8); q_ = nz[0].lerp(nz[1], k_ / 8)
        greda(m, (p_.x, p_.y, zg + 2.44), (q_.x, q_.y, zg + 0.1), 0.025, BIJELO_S)
# klupe za rezerve na jugoistočnoj strani
for a in (-7.0, 7.0):
    c = B(T(a, 28.0)); zc = zt(c.x, c.y); ang = math.atan2(-U.y, U.x)
    m.kutija(c.x, c.y, zc + 0.1, 5.0, 1.2, 0.45, ang, TAMNO)
    w_ = B(T(a, 28.7)); m.kutija(w_.x, w_.y, zc + 0.1, 5.0, 0.12, 2.0, ang, boja('#9fb6c8'))
    m.kutija(c.x, c.y, zc + 2.1, 5.2, 1.6, 0.08, ang, boja('#9fb6c8'))

# ======================================= rukometni i teniski teren ==================================
K = okvir(Vector((114.5, 1209.5)), E2, E1)                             # a uz dužu stranu, b poprijeko
pod(pravougaonik(K, -21.0, 21.0, -11.5, 11.5), RUKOMET, 0.12)
for s_ in (-1, 1):
    g = s_ * 20.0                                                      # golmanski prostor: 6 m od stativa
    zona = [K(g - s_ * 6.0 * math.sin(f * math.pi / 16), -1.5 - 6.0 * math.cos(f * math.pi / 16)) for f in range(9)] +            [K(g - s_ * 6.0 * math.cos(f * math.pi / 16), 1.5 + 6.0 * math.sin(f * math.pi / 16)) for f in range(9)]
    pod(zona, PLAVO, 0.135, korak=1.5, ocisti=False)
    zg = zt(*B(K(g, 0)))
    st = [B(K(g, -1.5)), B(K(g, 1.5))]
    for p_ in st: greda(m, (p_.x, p_.y, zg), (p_.x, p_.y, zg + 2.0), 0.09, CRTA)
    greda(m, (st[0].x, st[0].y, zg + 2.0), (st[1].x, st[1].y, zg + 2.0), 0.09, CRTA)
niz(pravougaonik(K, -20.0, 20.0, -10.0, 10.0), CRTA, 0.15, zatvoren=True)
linija(K(0, -10.0), K(0, 10.0), CRTA, 0.15)

def ograda(pts, vis, daske=True, korak=3.0):
    for i in range(len(pts)):
        a, b = B(pts[i]), B(pts[(i + 1) % len(pts)]); k_ = max(1, int((b - a).length / korak))
        for j in range(k_):
            p, q = a.lerp(b, j / k_), a.lerp(b, (j + 1) / k_)
            zp, zq = zt(p.x, p.y), zt(q.x, q.y)
            greda(m, (p.x, p.y, zp), (p.x, p.y, zp + vis), 0.09, ZELENA_O)
            for h_ in (vis * 0.5, vis):
                greda(m, (p.x, p.y, zp + h_), (q.x, q.y, zq + h_), 0.05, ZELENA_O)
            if daske:
                obje_strane(m, [(p.x, p.y, zp + 0.05), (q.x, q.y, zq + 0.05), (q.x, q.y, zq + 1.0), (p.x, p.y, zp + 1.0)],
                            DASKE[(i * 7 + j) % 3])
ograda(pravougaonik(K, -22.0, 22.0, -12.5, 12.5), 4.0)

N = okvir(Vector((139.0, 1226.0)), Vector((17.0, -15.0)).normalized(), Vector((7.0, 9.0)).normalized())
pod(pravougaonik(N, -11.6, 11.6, -5.9, 5.9), TENIS_R, 0.12)
pod(pravougaonik(N, -10.6, 10.6, -4.9, 4.9), TENIS, 0.13, ocisti=False)
niz(pravougaonik(N, -10.6, 10.6, -4.9, 4.9), CRTA, 0.15, 0.08, zatvoren=True)
for b_ in (-3.8, 3.8): linija(N(-10.6, b_), N(10.6, b_), CRTA, 0.15, 0.08)
for a in (-5.8, 5.8): linija(N(a, -3.8), N(a, 3.8), CRTA, 0.15, 0.08)
linija(N(-5.8, 0), N(5.8, 0), CRTA, 0.15, 0.08)
p0, p1 = B(N(0, -5.4)), B(N(0, 5.4)); zn = zt(p0.x, p0.y)
for p_ in (p0, p1): greda(m, (p_.x, p_.y, zn), (p_.x, p_.y, zn + 1.07), 0.08, TAMNO)
obje_strane(m, [(p0.x, p0.y, zn + 0.2), (p1.x, p1.y, zn + 0.2), (p1.x, p1.y, zn + 0.95), (p0.x, p0.y, zn + 0.95)], boja('#3a3d42'))
ograda(pravougaonik(N, -12.2, 12.2, -6.5, 6.5), 3.0, daske=False)

# na satelitu i snimku dronom između škole i sprinterskog pravca je otvorena trava, a tereni su bez krošnji
for zona_ in ([S(-5.0, 31.0), S(100.0, 31.0), T(-62.0, -R_V - 3.0), T(78.0, -R_V - 3.0)],
              pravougaonik(K, -25.0, 25.0, -15.0, 15.0), pravougaonik(N, -15.0, 15.0, -9.0, 9.0)):
    Z_ = smjer_ccw([B(p) for p in zona_]); ocisti_zelenilo(lambda q, Z_=Z_: unutra(Z_, q))

# ===================================== parking i dječije igralište ==================================
pod(pravougaonik(S, 0.0, 40.0, -29.0, -3.0), ASFALT, 0.10)
for k_ in range(17):
    s = 0.5 + k_ * 2.5
    linija(S(s, -29.0), S(s, -24.0), CRTA, 0.13, 0.1); linija(S(s, -8.0), S(s, -3.5), CRTA, 0.13, 0.1)
for k_ in rnd.sample(range(16), 9):
    s = 0.5 + k_ * 2.5 + 1.25; red = rnd.choice(((-26.5), (-5.8)))
    p_ = B(S(s, red)); auto(m, p_, math.atan2(E2.y * -1, E2.x), zt(p_.x, p_.y) + 0.1, rnd.choice(AUTA))
c = Vector((78.0, -14.0)); igr = []
for i in range(24):
    th = 2 * math.pi * i / 24; r = 1.0 + 0.12 * math.sin(3 * th + 0.7)
    igr.append(S(c.x + 15.0 * r * math.cos(th), c.y + 10.0 * r * math.sin(th)))
pod(igr, PIJESAK, 0.10)
def sprava_tobogan(s, t):
    p_ = B(S(s, t)); z_ = zt(p_.x, p_.y); ang = math.atan2(-E1.y, E1.x)
    m.kutija(p_.x, p_.y, z_, 2.2, 2.2, 1.6, ang, boja('#9a6a3c'))
    m.kutija(p_.x, p_.y, z_ + 1.6, 2.4, 2.4, 0.15, ang, boja('#8a5a32'))
    m.kutija(p_.x, p_.y, z_ + 2.6, 2.6, 2.6, 0.12, ang, boja('#c8373a'))
    for du in (-1.1, 1.1):
        for dv in (-1.1, 1.1):
            q = p_ + BE1 * du + BE2 * dv; greda(m, (q.x, q.y, z_ + 1.6), (q.x, q.y, z_ + 2.6), 0.08, boja('#8a5a32'))
    e = B(S(s + 3.6, t)); greda(m, (p_.x, p_.y, z_ + 1.6), (e.x, e.y, zt(e.x, e.y) + 0.2), 0.7, boja('#e3bd3a'))
def ljuljacka(s, t):
    a = B(S(s - 1.6, t)); b = B(S(s + 1.6, t)); z_ = zt(a.x, a.y)
    for p_ in (a, b):
        for d_ in (-0.8, 0.8):
            q = p_ + BE2 * d_
            greda(m, (q.x, q.y, z_), (p_.x, p_.y, z_ + 2.3), 0.09, boja('#2f6db0'))
    greda(m, (a.x, a.y, z_ + 2.3), (b.x, b.y, z_ + 2.3), 0.1, boja('#2f6db0'))
    for f in (0.3, 0.7):
        q = a.lerp(b, f); m.kutija(q.x, q.y, z_ + 0.45, 0.5, 0.25, 0.06, math.atan2(-E1.y, E1.x), TAMNO)
sprava_tobogan(72.0, -16.0); sprava_tobogan(86.0, -10.0)
ljuljacka(80.0, -20.0); ljuljacka(70.0, -8.0)
for s, t, rgb in ((84.0, -18.5, '#3f9a4a'), (75.0, -11.5, '#e3bd3a'), (89.0, -15.0, '#c8373a')):
    p_ = B(S(s, t)); m.kutija(p_.x, p_.y, zt(p_.x, p_.y) + 0.1, 1.2, 1.2, 0.6, 0.3, boja(rgb))

# svjetiljke uz parking (noću svijetle)
def svjetiljka(s, t, ime, vis=5.0):
    p_ = B(S(s, t)); z0 = zt(p_.x, p_.y)
    greda(m, (p_.x, p_.y, z0), (p_.x, p_.y, z0 + vis), 0.12, TAMNO)
    for k_ in range(12):
        a0, a1 = 2 * math.pi * k_ / 12, 2 * math.pi * (k_ + 1) / 12
        q0 = (p_.x + 0.4 * math.cos(a0), p_.y + 0.4 * math.sin(a0)); q1 = (p_.x + 0.4 * math.cos(a1), p_.y + 0.4 * math.sin(a1))
        tanjiri.poly([(p_.x, p_.y, z0 + vis + 0.1), (*q0, z0 + vis), (*q1, z0 + vis)][::-1], BIJELO)
        tanjiri.poly([(p_.x, p_.y, z0 + vis - 0.05), (*q0, z0 + vis), (*q1, z0 + vis)], BIJELO)
    oznaka(col, 'Svjetiljka ' + ime, (p_.x, p_.y, z0 + vis - 0.1))
for k_, s in enumerate((4.0, 20.0, 36.0)): svjetiljka(s, -16.0, 'OŠ Mahala parking %d' % (k_ + 1))

m.objekat(col, kit.mat_atribut('OŠ Mahala · boje', 0.8))
tlo.objekat(col, kit.mat_atribut('OŠ Mahala · trava', 0.9))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir OŠ Mahala', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('OŠ Mahala i Sportsko-rekreativni centar Mahala: w226889071, w1564983618, stadion, tereni')
