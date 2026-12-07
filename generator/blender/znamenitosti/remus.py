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

def pod(pts, rgb, dz, korak=3.0, ocisti=True):
    P = poli(pts)
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def kutija(w, s, z, dw, ds, h, rgb):
    p = TB_(w, s); m.kutija(p.x, p.y, z, dw, ds, h, UGAO, rgb)

# ------------------------------------------------ tlo -----------------------------------------------------
pod([(-43, -12), (-120, -12), (-110, 94), (-43, 94)], NJIVA, 0.06, 5.0)             # njiva istočno
pod([(-14, 96), (-62, 96), (-62, 170), (-14, 170)], TRAVA, 0.07, 5.0)               # bašče jugoistočno
pod([(89, 70), (128, 70), (128, 176), (89, 176)], TRAVA, 0.07, 5.0)                 # livada jugozapadno
pod([(-43, -12), (-30, -22), (-30, 0), (-14, 12), (-14, 94), (-43, 94)], BETON, 0.09)   # plato istočnih hala
pod([(-14, 0), (80, 0), (80, 90), (89, 100), (89, 178), (-14, 178)], BETON, 0.1)     # dvorište tvornice
pod([(-30, -21), (73, -21), (73, 0), (-30, 0)], ASFALT, 0.14)                        # parking pred pročeljem
pod([(-30, -23), (66, -23), (66, -21), (-30, -21)], TRAVA, 0.18, ocisti=False)       # travnati pojas uz cestu
pod([(1, -3.2), (18, -3.2), (18, -0.1), (1, -0.1)], TRAVA, 0.19, ocisti=False)
pod([(52, -3.2), (70, -3.2), (70, -0.1), (52, -0.1)], TRAVA, 0.19, ocisti=False)
for j in range(32):                                                                  # ivičnjak uz cestu
    c = TB_(-28.5 + j * 3.0, -21.0); m.kutija(c.x, c.y, zt(c.x, c.y), 2.8, 0.3, 0.3, UGAO, IVICNJAK)

def crta(a, b, rgb=CRTA, dz=0.2, sir=0.14):
    a, b = TB_(*a), TB_(*b); d = b - a; n = Vector((-d.y, d.x)).normalized() * sir / 2
    m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (a - n, b - n, b + n, a + n)], rgb)

OKOMITO = math.atan2(smjer(0, 1).y, smjer(0, 1).x)
def red_auta(w0, w1, s, popuna):
    br = int((w1 - w0) // 2.6)
    for j in range(br + 1):
        w = w0 + j * 2.6
        crta((w, s - 2.3), (w, s + 2.3))
        if j < br and rnd.random() < popuna:
            c = TB_(w + 1.3, s + rnd.uniform(-0.25, 0.25))
            auto(m, c, OKOMITO + (math.pi if rnd.random() < 0.4 else 0), zt(c.x, c.y) + 0.14, rnd.choice(AUTA))

red_auta(-27.0, 68.0, -17.8, 0.82)                                                   # red uz cestu
red_auta(-12.0, 16.0, -8.2, 0.85)                                                    # red uz zgradu
red_auta(22.0, 68.0, -8.4, 0.7)

listopadna = [c for c in D.collections if c.name.startswith('Proto · listopadno')]
br_stabala = [0]
def stablo(w, s, vel):
    if not listopadna: return
    x, z = T(w, s); i = br_stabala[0]; br_stabala[0] += 1
    e = D.objects.new('REMUS · stablo %d' % i, None); e.instance_type = 'COLLECTION'
    e.instance_collection = listopadna[i % len(listopadna)]
    e.location = (x, -z, zt(x, -z) - 0.1); e.scale = (vel, vel, vel); e.rotation_euler = (0, 0, i * 2.4)
    col.objects.link(e)

stablo(8.0, -12.8, 0.95); stablo(16.5, -12.4, 0.75); stablo(-24.0, -9.0, 0.9)        # stabla na parkingu
for k_ in range(14): stablo(90.5 + rnd.uniform(-1, 1), 88 + k_ * 6.0, rnd.uniform(0.7, 1.0))    # živica zapadno
for r in range(3):
    for k_ in range(6): stablo(97 + k_ * 5.2 + rnd.uniform(-1, 1), 90 + r * 7 + rnd.uniform(-1, 1), rnd.uniform(0.55, 0.8))
for k_ in range(34): stablo(-17 - rnd.uniform(0, 26), 99 + rnd.uniform(0, 66), rnd.uniform(0.55, 0.95))

def svjetiljka(w, s, ime, vis=8.0):
    p = TB_(w, s); z0 = zt(p.x, p.y)
    greda(m, (p.x, p.y, z0), (p.x, p.y, z0 + vis), 0.16, boja('#8d9092'))
    tanjiri.kutija(p.x, p.y, z0 + vis, 0.9, 0.45, 0.22, UGAO, BIJELO)
    oznaka(col, 'Svjetiljka ' + ime, (p.x, p.y, z0 + vis - 0.1))
for j, (w, s) in enumerate(((-20, -12.8), (2, -12.8), (30, -13), (52, -13), (70, -12), (30, 168), (66, 168), (-9, 70), (-9, 120))):
    svjetiljka(w, s, 'REMUS %d' % (j + 1))

# ------------------------------------------------ pročelje: krila od lima i zakrivljeno staklo --------------
H = 9.0                                  # visina uredskog dijela
G0, G1, ISPUPCENJE = 19.0, 49.0, 4.6     # staklo po w i koliko izlazi pred krila
def luk(t): return (G0 + (G1 - G0) * t, -1.2 - (ISPUPCENJE - 1.2) * math.sin(math.pi * t))
N = 20
LUK = [luk(j / N) for j in range(N + 1)]

HALA = poli([(0, 0), (G0, 0)] + LUK + [(G1, 0), (71.4, 0), (73.0, 8.0), (64.0, 10.0), (64.0, 66.0), (0, 66.0)])
z0 = z_tla(HALA); ocisti_zelenilo(lambda t: unutra(HALA, t))

def traka_lima(P, i, z, h, sokl=0.5):
    """zid od vodoravno valovitog lima"""
    L, u, n, blok, ploha, tacka = lice(P, m, i, z)
    ploha(0, L, -0.8, sokl, SOKL); ploha(0, L, sokl, h, LIM)
    r = sokl + 0.45
    while r < h - 0.1: ploha(0, L, r, r + 0.07, LIM_R, 0.02); r += 0.45
    ploha(0, L, h - 0.14, h + 0.12, BIJELO, 0.05)
    return L, u, n, blok, ploha, tacka

def prozor(ploha, s0, s1, za, zb):
    ploha(s0 - 0.09, s1 + 0.09, za - 0.09, zb + 0.09, LIM_T, 0.05); ploha(s0, s1, za, zb, STAKLO, 0.08)

def okrugli(tacka, s, z, r):
    for rr, van, rgb in ((r + 0.14, 0.06, LIM_T), (r, 0.09, STAKLO)):
        pts = [tacka(s + rr * math.cos(a * math.pi / 8), z + rr * math.sin(a * math.pi / 8), van) for a in range(16)]
        obje_strane(m, pts, rgb)
    greda(m, tacka(s, z - r, 0.1), tacka(s, z + r, 0.1), 0.05, LIM_T)

def prednja(a, b):
    """lice od tačke a do b (w, s) na pročelju; s teče slijeva nadesno gledano s ceste"""
    P = [TB_(*a), TB_(*b), TB_((a[0] + b[0]) / 2, 30.0)]
    return P

# istočno krilo (lijevo na fotografiji): w 0..19
P = prednja((0, 0), (G0, 0))
L, u, n, blok, ploha, tacka = traka_lima(P, 0, z0, H)
for j in range(5): prozor(ploha, 1.2 + j * 1.9, 2.3 + j * 1.9, 5.0, 6.8)
prozor(ploha, 11.0, 14.4, 5.4, 6.8)
for j in range(2): prozor(ploha, 15.4 + j * 1.8, 16.7 + j * 1.8, 4.7, 6.9)
for j in range(5): okrugli(tacka, 2.2 + j * 2.3, 2.1, 0.72)
prozor(ploha, 15.0, 18.4, 0.1, 3.0)                                                  # ulaz
# zapadno krilo (desno): w 49..71.4
P = prednja((G1, 0), (71.4, 0))
L, u, n, blok, ploha, tacka = traka_lima(P, 0, z0, H)
prozor(ploha, 4.2, 8.6, 5.7, 6.8)
for s in (0.8, 2.4): prozor(ploha, s, s + 1.0, 4.8, 6.8)
for j in range(7): prozor(ploha, 9.8 + j * 1.65, 10.75 + j * 1.65, 4.8, 6.8)
for j in range(6): okrugli(tacka, 5.0 + j * 2.1, 2.1, 0.7)
for j in range(3): prozor(ploha, 17.6 + j * 1.35, 18.4 + j * 1.35, 1.3, 3.0)
prozor(ploha, 0.6, 3.8, 0.1, 3.0)

# zakrivljena staklena zavjesa
HG = H + 0.45
for j, (a, b) in enumerate(zip(LUK[:-1], LUK[1:])):
    P = prednja(a, b)
    L, u, n, blok, ploha, tacka = lice(P, m, 0, z0)
    ploha(0, L, -0.8, 0.35, TAMNO)
    red, za = 0, 0.35
    while za < HG - 0.1:
        zb = min(HG, za + 1.15)
        ploha(0, L, za, zb, ZAVJESA if (j * 7 + red * 3) % 4 else STAKLO_2)
        ploha(0, L, zb - 0.07, zb, OKVIR, 0.03)
        red += 1; za = zb
    ploha(0, 0.08, 0.35, HG, OKVIR, 0.05)
    ploha(0, L, HG, HG + 0.2, LIM_T, 0.06)
for kraj in (LUK[0], LUK[-1]):                                                        # bočni obrazi stakla
    a = TB_(kraj[0], 0); b = TB_(kraj[0], kraj[1])
    obje_strane(m, [(a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, z0 + HG + 0.2), (a.x, a.y, z0 + HG + 0.2)], LIM_T)
zk = z0 + HG + 0.12                                                                    # krov iza stakla
for a, b in zip(LUK[:-1], LUK[1:]):
    pts = [(*TB_(*a), zk), (*TB_(*b), zk), (*TB_(b[0], 0.4), zk), (*TB_(a[0], 0.4), zk)]
    obje_strane(m, pts, KROV_2)

# plave čelične nadstrešnice s kosim jarbolima uz krajeve stakla
def nadstresnica(w0, w1, wj, nagib):
    def t(w, s, z): p = TB_(w, s); return (p.x, p.y, z0 + z)
    for s in (-0.2, -1.4, -2.7): greda(m, t(w0, s, 3.55), t(w1, s, 3.55), 0.2, PLAVA)
    k_ = int((w1 - w0) // 1.1)
    for j in range(k_ + 1):
        w = w0 + (w1 - w0) * j / k_
        greda(m, t(w, 0.0, 3.55), t(w, -3.0, 3.55), 0.12, PLAVA)
    greda(m, t(wj, -3.4, 0.0), t(wj + nagib, -2.0, 8.2), 0.34, PLAVA)                  # jarbol
    for w in (w0, w1): greda(m, t(wj + nagib * 0.92, -2.1, 7.6), t(w, -2.7, 3.6), 0.09, PLAVA)
    greda(m, t(wj + nagib * 0.7, -2.4, 5.8), t(wj + nagib * 0.7, 0.0, 6.4), 0.12, PLAVA)

nadstresnica(11.5, 20.5, 15.5, -1.3)
nadstresnica(47.8, 59.0, 56.0, -1.6)
tekst(col, 'Natpis REMUS', 'REMUS', (*TB_(9.0, -0.25), z0 + 7.9), smjer(0, -1), 1.7, 10.0, tuple(PLAVA), 1.6)

# ------------------------------------------------ velika hala: bokovi i krov --------------------------------
def bok(P, h, prozori=True, vrata_=0):
    """lim s visokim prozorima na svim stranicama dužim od 3 m; vrata na najdužim"""
    z = z_tla(P)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = traka_lima(P, i, z, h)
        if prozori and L > 8:
            for j in range(int(L // 6)):
                s = L * (j + 0.5) / int(L // 6); prozor(ploha, s - 1.1, s + 1.1, h - 2.4, h - 1.2)
        for j in range(vrata_):
            if L < 20: break
            s = L * (j + 0.5) / vrata_; ploha(s - 2.0, s + 2.0, 0.05, 4.2, VRATA, 0.09)
            for k_ in range(8): ploha(s - 2.0, s + 2.0, 0.45 + k_ * 0.46, 0.5 + k_ * 0.46, TAMNO, 0.11)
    return z

def stranica_zida(a, b, h, prozori=True):
    """zid od a do b (w, s); redoslijed tako da je vanjska strana desno od smjera u Blender koordinatama"""
    P = [TB_(*a), TB_(*b)]
    c = (P[0] + P[1]) / 2
    d = P[1] - P[0]; n = Vector((d.y, -d.x)).normalized()
    if unutra(HALA, c + n * 0.5): P.reverse()
    L, u, n, blok, ploha, tacka = traka_lima(P + [c], 0, z0, h)
    if prozori and L > 8:
        for j in range(int(L // 6)):
            s = L * (j + 0.5) / int(L // 6); prozor(ploha, s - 1.1, s + 1.1, h - 2.4, h - 1.2)

for a, b in (((71.4, 0), (73.0, 8.0)), ((73.0, 8.0), (64.0, 10.0)), ((64.0, 10.0), (64.0, 66.0)), ((0, 66.0), (0, 0))):
    stranica_zida(a, b, H)

KROV_H = poli([(0, 0), (71.4, 0), (73.0, 8.0), (64.0, 10.0), (64.0, 66.0), (0, 66.0)])
ploha_krova(m, KROV_H, z0 + H, KROV)
def traka_krova(w0, w1, s0, s1, z, rgb):
    P = pravokutnik(w0, w1, s0, s1); ploha_krova(m, P, z, rgb)

zr = z0 + H
for j, w in enumerate((3.0, 13.0, 23.0, 33.0, 43.0, 53.0)):                            # naizmjenični pojasevi
    traka_krova(w, w + 9.4, 13.0, 63.0, zr + 0.04, KROV_2 if j % 2 == 0 else boja('#d9d1c0'))
for w in (2.6, 12.7, 22.7, 32.7, 42.7, 52.7, 62.6):                                    # uzdužni nizovi ventilacije
    s = 13.0
    while s < 63.0:
        if rnd.random() < 0.86: kutija(w, s, zr, 0.7, 1.25, 0.35, OTVOR)
        s += 1.9
for s in (25.0, 40.0, 55.0):                                                           # poprečni redovi i kanali
    w = 3.0
    while w < 63.0:
        if rnd.random() < 0.82: kutija(w, s, zr, 1.25, 0.7, 0.35, OTVOR)
        w += 1.9
    for w in (8.0, 28.0, 48.0):
        kutija(w + rnd.uniform(-2, 2), s - 1.6, zr, 6.0, 1.3, 0.8, LIM_T)
for w in (9.0, 24.0, 41.0, 58.0): kutija(w, 6.0, zr, 2.6, 1.8, 0.9, LIM)
for k_ in range(4): kutija(67.0 + (k_ % 2) * 2.6, 3.2 + (k_ // 2) * 2.6, zr, 2.0, 2.0, 1.1, LIM_T)

# ------------------------------------------------ srednji dio s bijelim krovom ------------------------------
for w0_, w1_, rgb in ((33.0, 65.0, KROV_B), (0.5, 33.0, KROV_S)):
    P = pravokutnik(w0_, w1_, 66.0, 90.0); ocisti_zelenilo(lambda t, P=P: unutra(P, t))
    z = bok(P, H + 0.5, prozori=False)
    ploha_krova(m, P, z + H + 0.5, rgb)
    w = w0_ + 2.0
    while w < w1_ - 0.5:
        kutija(w, 78.0, z + H + 0.5, 0.16, 23.6, 0.12, LIM); w += 2.4
for k_ in range(3): kutija(68.5, 71.0 + k_ * 5.5, zt(*TB_(68.5, 71.0 + k_ * 5.5)), 4.0, 3.6, 3.2 + k_ % 2, LIM_T)
for w, s in ((67.5, 86.0), (70.5, 86.5)):                                              # silosi uz zapadni zid
    p = TB_(w, s); zz = zt(p.x, p.y)
    for a in range(4): m.kutija(p.x, p.y, zz, 2.2, 0.95, 7.0, a * math.pi / 4, LIM)
    m.kutija(p.x, p.y, zz + 7.0, 1.2, 1.2, 0.6, UGAO, LIM_T)

# ------------------------------------------------ južna hala sa svjetlarnicima ------------------------------
JUG = pravokutnik(1.0, 77.5, 90.0, 156.0); ocisti_zelenilo(lambda t: unutra(JUG, t))
HJ = 8.0
zj = bok(JUG, HJ, vrata_=4)
ploha_krova(m, JUG, zj + HJ, KROV_J)
traka_krova(1.2, 33.0, 90.2, 155.8, zj + HJ + 0.04, KROV_J2)
kutija(33.0, 123.0, zj + HJ, 0.35, 65.6, 0.18, KROV_2)                                 # sljeme
def kupola(w, s, z):
    kutija(w, s, z, 2.1, 1.7, 0.28, LIM)
    vrh = (*TB_(w, s), z + 0.95)
    ug = [(*TB_(w + dw, s + ds), z + 0.28) for dw, ds in ((-0.95, -0.75), (0.95, -0.75), (0.95, 0.75), (-0.95, 0.75))]
    for a, b in zip(ug, ug[1:] + ug[:1]): obje_strane(m, [a, b, vrh], KUPOLA)
for r in range(6):
    s = 96.5 + r * 10.8
    for c in range(9):
        w = 6.8 + c * 8.0
        if c == 8: kutija(w, s, zj + HJ, 4.6, 1.5, 0.45, KUPOLA)                       # duži svjetlarnik na zapadu
        else: kupola(w, s, zj + HJ + 0.04)

# ------------------------------------------------ aneksi i nadstrešnice ------------------------------------
def aneks(w0, w1, s0, s1, h, krov, zid=LIM, pruge=0.0, vrata_=0):
    P = pravokutnik(w0, w1, s0, s1); ocisti_zelenilo(lambda t, P=P: unutra(P, t))
    z = bok(P, h, prozori=h > 5, vrata_=vrata_)
    ploha_krova(m, P, z + h, krov)
    if pruge:
        s = s0 + pruge
        while s < s1 - 1: kutija((w0 + w1) / 2 + 1.0, s, z + h, (w1 - w0) - 4.0, 1.1, 0.14, BOJA_PRUGE); s += pruge
    return P, z

BOJA_PRUGE = boja('#c5bda9')
aneks(64.0, 76.0, 15.0, 65.0, 6.0, KROV, pruge=4.4)

def lean_to(w_zid, w_van, s0, s1, h):
    """otvorena nadstrešnica: zelenkasto-siv i bijel krov na stupovima"""
    sr = w_zid + (w_van - w_zid) * 0.5
    zz = z_tla(pravokutnik(min(w_zid, w_van), max(w_zid, w_van), s0, s1))
    ocisti_zelenilo(lambda t, P=pravokutnik(min(w_zid, w_van), max(w_zid, w_van), s0, s1): unutra(P, t))
    for a, b, rgb, dz in ((w_zid, sr, NADSTR, 0.0), (sr, w_van, KROV_B, -0.25)):
        obje_strane(m, [(*TB_(a, s0), zz + h + dz), (*TB_(b, s0), zz + h - 0.25 + dz), (*TB_(b, s1), zz + h - 0.25 + dz), (*TB_(a, s1), zz + h + dz)], rgb)
    s = s0 + 0.2
    while s <= s1:
        kutija(w_van, s, zz, 0.25, 0.25, h - 0.5, LIM_T); s += (s1 - s0 - 0.4) / 6.0

lean_to(0.0, -6.2, 15.0, 53.0, 5.2)
lean_to(1.0, -6.6, 122.0, 157.0, 5.0)
lean_to(77.5, 86.2, 124.0, 162.0, 4.8)

# palete, gajbe i kamion u južnom dvorištu
for k_ in range(34):
    w = 8.0 + (k_ % 12) * 4.6 + rnd.uniform(-0.8, 0.8); s = 164.0 + (k_ // 12) * 4.0 + rnd.uniform(-0.5, 0.5)
    p = TB_(w, s)
    for r in range(rnd.randint(1, 3)):
        m.kutija(p.x, p.y, zt(p.x, p.y) + r * 0.5, 1.3, 1.1, 0.45, UGAO, boja(('#b08a5a', '#9a7448', '#6e7479')[(k_ + r) % 3]))
def kamion(w, s):
    z = zt(*TB_(w, s))
    kutija(w, s, z + 0.9, 2.5, 9.0, 2.7, BIJELO)
    kutija(w, s - 5.9, z + 0.6, 2.5, 2.2, 2.5, PLAVA)
    for ds in (-6.0, 1.8, 3.6): kutija(w, s + ds, z, 2.7, 1.0, 0.9, TAMNO)
kamion(-9.0, 150.0); kamion(83.0, 108.0)
for w, s in ((-8.0, 30.0), (-8.5, 38.0)):                                              # kombiji uz istočni zid
    z = zt(*TB_(w, s)); kutija(w, s, z + 0.3, 2.1, 5.0, 1.8, BIJELO); kutija(w, s, z, 2.2, 3.8, 0.4, TAMNO)

# ------------------------------------------------ istočne hale (ENCOM) --------------------------------------
def sljeme_s(w0, w1, s0, s1, h, vis, krov, zid):
    """hala s dvovodnim krovom, sljeme duž dubine"""
    P = pravokutnik(w0, w1, s0, s1); ocisti_zelenilo(lambda t, P=P: unutra(P, t)); z = z_tla(P)
    for i in range(4):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z)
        ploha(0, L, -0.8, 0.4, SOKL); ploha(0, L, 0.4, h, zid)
        for j in range(int(L // 5)):
            s = L * (j + 0.5) / int(L // 5); ploha(s - 0.9, s + 0.9, h - 2.2, h - 1.1, STAKLO, 0.05)
    sr = (w0 + w1) / 2
    for wa, rgb in ((w0 - 0.3, krov), (w1 + 0.3, tuple(c * 0.9 for c in krov))):
        obje_strane(m, [(*TB_(wa, s0), z + h), (*TB_(sr, s0), z + h + vis), (*TB_(sr, s1), z + h + vis), (*TB_(wa, s1), z + h)], rgb)
        s = s0 + 2.4
        while s < s1: greda(m, (*TB_(wa, s), z + h + 0.05), (*TB_(sr, s), z + h + vis + 0.05), 0.07, tuple(c * 0.82 for c in rgb)); s += 2.4
    for s in (s0, s1):
        obje_strane(m, [(*TB_(w0, s), z + h), (*TB_(w1, s), z + h), (*TB_(sr, s), z + h + vis)], zid)
    return P, z

Pc, zc = sljeme_s(-27.0, -16.5, 14.0, 40.0, 5.2, 1.3, CRVENI_KROV, SIVI_ZID)
kutija(-21.75, 13.9, zc + 3.7, 10.5, 0.18, 1.6, CRVENI_ZID)
kutija(-21.75, 13.9, zc + 0.4, 3.4, 0.14, 2.9, CRVENI_ZID)
tekst(col, 'Natpis ENCOM', 'ENCOM', (*TB_(-21.75, 13.7), zc + 4.5), smjer(0, -1), 1.3, 8.0, tuple(boja('#17181a')), 0.4)
sljeme_s(-37.0, -15.0, 40.2, 70.0, 5.8, 1.6, boja('#d3d6d6'), SIVI_ZID)
sljeme_s(-33.0, -15.0, 70.2, 89.0, 5.2, 1.3, boja('#bfc3c3'), SIVI_ZID)
P = pravokutnik(-38.0, -29.5, 1.0, 9.5); ocisti_zelenilo(lambda t: unutra(P, t))
z = bok(P, 3.8, prozori=False); ploha_krova(m, P, z + 3.8, boja('#9a9c98'))

m.objekat(col, kit.mat_atribut('REMUS · boje', 0.7))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir REMUS', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('REMUS: tvornica, parking i istočne hale, stabala %d' % br_stabala[0])
