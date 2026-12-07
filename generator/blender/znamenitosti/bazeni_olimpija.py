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

# ============================================== bazeni ====================================================
def bazen(C, rub=0.8, voda=VODA, sredina=VODA_S):
    """voda ravne površine s bijelim obodom (obod i voda iznad terena)"""
    P = smjer_ccw([B(p) for p in C]); z = max(zt(p.x, p.y) for p in P)
    V = uvuci(P, -rub)
    for i in range(len(P)):
        j = (i + 1) % len(P)
        m.poly([(V[i].x, V[i].y, z + 0.38), (V[j].x, V[j].y, z + 0.38), (P[j].x, P[j].y, z + 0.38), (P[i].x, P[i].y, z + 0.38)], OBOD)
        m.poly([(V[i].x, V[i].y, z), (V[j].x, V[j].y, z), (V[j].x, V[j].y, z + 0.38), (V[i].x, V[i].y, z + 0.38)], OBOD)
        obje_strane(m, [(P[i].x, P[i].y, z + 0.22), (P[j].x, P[j].y, z + 0.22), (P[j].x, P[j].y, z + 0.38), (P[i].x, P[i].y, z + 0.38)], BIJELO)
    ploha_krova(m, P, z + 0.24, voda)
    if sredina:
        c = sum(P, Vector((0, 0))) / len(P)
        ploha_krova(m, [c.lerp(p, 0.55) for p in P], z + 0.245, tuple(a * 0.6 + b * 0.4 for a, b in zip(voda, sredina)))
    return z

# veliki bazen: sjeverozapadni ugao, jedinični vektor duž (u) i poprijeko prema jugu (v)
O = Vector((-3160.0, -512.75)); EU = Vector((0.919, 0.395)); EV = Vector((-0.395, 0.919)); DUZ, SIR = 49.0, 19.0
def G(u, v):
    p = O + EU * u + EV * v; return (p.x, p.y)
zv = bazen([G(0, 0), G(DUZ, 0), G(DUZ, SIR), G(0, SIR)], rub=1.0, sredina=None)
def letva(a, b, rgb, z, sir):
    a, b = B(a), B(b); c = (a + b) / 2; d = b - a
    m.kutija(c.x, c.y, z, d.length, sir, 0.05, math.atan2(d.y, d.x), rgb)
for j in range(1, 6):                                      # linije po dnu
    letva(G(1.5, SIR * j / 6), G(DUZ - 1.5, SIR * j / 6), boja('#157fb0'), zv + 0.245, 0.28)
for v_ in (4.8, 14.2):                                     # bijeli konopci kod skakaonice
    letva(G(0.5, v_), G(13.0, v_), CRTA, zv + 0.27, 0.35)
letva(G(13.0, 0.4), G(13.0, SIR - 0.4), boja('#e07b3a'), zv + 0.27, 0.18)
for v_ in (1.4, SIR - 1.4):                                # ljestve
    for u_ in (16.0, DUZ - 3.0):
        p = B(G(u_, v_ - (1.2 if v_ < 5 else -1.2))); greda(m, (p.x, p.y, zv + 0.2), (p.x, p.y, zv + 1.2), 0.1, LIM)

# dječiji bazeni (oblik s Esri snimka) i mali kvadratni
LIST_ = [S100(*p) for p in ((272, 478), (300, 456), (345, 455), (372, 476), (374, 504), (396, 516), (392, 548), (356, 551), (334, 572), (302, 570), (290, 546), (262, 538), (262, 516), (288, 500))]
bazen(glatko(LIST_, 3), rub=0.7, voda=boja('#35b8e4'))
OVAL = []
for i in range(24):
    a = 2 * math.pi * i / 24; x_, y_ = 70 * math.cos(a), 43 * math.sin(a); c_, s_ = math.cos(0.28), math.sin(0.28)
    OVAL.append(S100(465 + x_ * c_ - y_ * s_, 538 + x_ * s_ + y_ * c_))
bazen(OVAL, rub=0.7)
bazen([S100(*p) for p in ((190, 464), (243, 481), (229, 521), (171, 500))], rub=0.6)
# mali tobogani u dječijim bazenima i gljiva
def cijev(tacke, deb, rgb, nosaci=True):
    P = [Vector((*B((x, z)), zt(*B((x, z))) + h)) for x, z, h in tacke]
    for a, b in zip(P[:-1], P[1:]): greda(m, a, b, deb, rgb)
    if nosaci:
        for a in P[1:-1:2]:
            if a.z - zt(a.x, a.y) > 1.2: greda(m, (a.x, a.y, zt(a.x, a.y)), a, 0.18, PLAVA_C)
cijev([(*S100(378, 566), 2.0), (*S100(398, 570), 1.4), (*S100(414, 560), 0.8), (*S100(418, 548), 0.5)], 0.8, NARANDZA, False)
c = S100(318, 505); zc = zt(*B(c))
valjak(c, 0.22, zc + 0.3, 1.9, BIJELO, 8); valjak(c, 1.7, zc + 1.9, 0.6, CRVENA, 12, r2=0.3)

# ============================================ šank (osmougao) =============================================
c = S100(216, 398); zc = zt(*B(c))
valjak(c, 4.3, zc, 1.1, boja('#8a6446'), 8, pomak=0.4)
for i in range(8):
    a = 0.4 + 2 * math.pi * i / 8; p = B(c) + Vector((math.cos(a), math.sin(a))) * 5.6
    greda(m, (p.x, p.y, zc), (p.x, p.y, zc + 3.0), 0.2, SATOR)
valjak(c, 6.8, zc + 2.9, 0.25, SATOR, 8, pomak=0.4)
valjak(c, 6.8, zc + 3.15, 2.1, SATOR_S, 8, r2=0.35, pomak=0.4)
greda(m, (*B(c), zc + 5.2), (*B(c), zc + 6.4), 0.18, TIRKIZ)

# ============================================ tobogani ====================================================
def kula(c, vis, sir, platforme, rgb=PLAVA_C):
    """čelični toranj: četiri noge, podesti s ogradom i stepenice"""
    p = B(c); z = zt(p.x, p.y); h = sir / 2
    uglovi = [Vector((p.x - h, p.y - h)), Vector((p.x + h, p.y - h)), Vector((p.x + h, p.y + h)), Vector((p.x - h, p.y + h))]
    for q in uglovi: greda(m, (q.x, q.y, z), (q.x, q.y, z + vis + 1.1), 0.22, rgb)
    for h_ in platforme:
        m.kutija(p.x, p.y, z + h_, sir + 0.5, sir + 0.5, 0.18, 0.0, LIM)
        for a, b in zip(uglovi, uglovi[1:] + uglovi[:1]):
            greda(m, (a.x, a.y, z + h_ + 1.1), (b.x, b.y, z + h_ + 1.1), 0.09, LIM)
            greda(m, (a.x, a.y, z + h_ - 0.1), (b.x, b.y, z + h_ - 1.8), 0.09, rgb)
    dno = 0.0; strana = 1
    for h_ in platforme:                                    # kosa stepeništa uz toranj
        a = (p.x - h * strana, p.y - h - 0.7, z + dno); b = (p.x + h * strana, p.y - h - 0.7, z + h_)
        greda(m, a, b, 0.5, LIM); greda(m, (a[0], a[1], a[2] + 1.0), (b[0], b[1], b[2] + 1.0), 0.08, rgb)
        dno = h_; strana = -strana
    return z

kula(S100(138, 372), 8.0, 4.2, (4.0, 8.0))
# crveni tobogan sa spiralom, zeleni s petljom, narandžasti S prema doskočnom bazenu
def spirala(c, r, h0, h1, krugova, a0, rgb, deb=1.1):
    n = int(18 * krugova); tacke = []
    for i in range(n + 1):
        t = i / n; a = a0 + 2 * math.pi * krugova * t
        tacke.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), h0 + (h1 - h0) * t))
    return tacke
sp = spirala(S100(50, 372), 2.9, 6.2, 2.4, 1.25, 0.0, CRVENA)
cijev([(*S100(120, 366), 8.2), (*S100(96, 350), 7.0)] + sp + [(*S100(80, 400), 1.8), (*S100(118, 420), 1.2), (*S100(168, 470), 0.6)], 1.1, CRVENA)
zl = spirala(S100(46, 318), 3.0, 7.0, 3.6, 0.9, -0.6, ZELENA_S)
cijev([(*S100(128, 362), 8.2), (*S100(95, 318), 7.6)] + zl + [(*S100(40, 372), 3.0), (*S100(52, 420), 2.0), (*S100(90, 452), 1.1), (*S100(172, 482), 0.6)], 1.05, boja('#3f9e4a'))
cijev([(*S100(140, 384), 8.2), (*S100(108, 400), 6.4), (*S100(90, 424), 5.0), (*S100(104, 446), 3.8), (*S100(138, 440), 2.8),
       (*S100(150, 458), 1.8), (*S100(160, 478), 1.0), (*S100(180, 486), 0.6)], 1.1, NARANDZA)
# skakaonica na zapadnom kraju velikog bazena: tri podesta i crveni paneli
c = G(-2.4, 12.5); z = kula(c, 10.0, 3.0, (3.0, 6.0, 10.0))
p = B(c)
for du, h_ in ((2.4, 3.0), (2.8, 6.0), (2.4, 10.0)):        # daske prema vodi
    a = p + Vector((EU.x, -EU.y)) * du
    m.kutija(a.x, a.y, z + h_, 2.6, 1.0, 0.14, math.atan2(-EU.y, EU.x), BIJELO)
for dv, h_ in ((-1.65, 9.0), (1.65, 6.4)):                  # reklamni paneli
    q = p + Vector((EV.x, -EV.y)) * dv
    m.kutija(q.x, q.y, z + 0.3, 1.7, 0.1, h_, math.atan2(-EU.y, EU.x), CRVENA)

# ========================================= suncobrani i ležaljke ==========================================
def suncobran(c, rgb, r=1.7, vis=2.4, kvadrat=False, rub=None):
    p = B(c); z = zt(p.x, p.y) + 0.14
    greda(m, (p.x, p.y, z), (p.x, p.y, z + vis), 0.09, LIM)
    seg, pom = (4, math.pi / 4 + 0.38) if kvadrat else (10, 0.0)
    valjak(c, r * (1.2 if kvadrat else 1.0), z + vis - 0.55, 0.6, rgb, seg, r2=0.1, pomak=pom)
    if rub: valjak(c, r * (1.22 if kvadrat else 1.02), z + vis - 0.68, 0.13, rub, seg, pomak=pom)

def lezaljke(c, ang, rgb=BIJELO):
    p = B(c); z = zt(p.x, p.y) + 0.14
    for s in (-1, 1):
        q = p + Vector((math.cos(ang), math.sin(ang))) * (0.9 * s)
        m.kutija(q.x, q.y, z, 0.7, 1.8, 0.3, ang, rgb)

def niz_suncobrana(od, do, br, boje, kvadrat=True, r=1.6, rub=None, lez=True):
    a, b = Vector(od), Vector(do)
    for j in range(br):
        q = a.lerp(b, j / max(1, br - 1))
        suncobran((q.x, q.y), boje[j % len(boje)], r=r, kvadrat=kvadrat, rub=rub)
        if lez: lezaljke((q.x + 0.3, q.y + 1.1), -0.4)

TB2 = (TIRKIZ, BIJELO, TIRKIZ)
niz_suncobrana(G(3, -3.6), G(38, -3.6), 11, TB2, rub=BIJELO)                     # sjeverni rub velikog bazena
niz_suncobrana(G(11, SIR + 3.4), G(44, SIR + 3.4), 11, TB2, rub=BIJELO)          # južni rub
niz_suncobrana(G(DUZ + 3.6, 3.0), G(DUZ + 3.6, 19.0), 5, TB2, rub=BIJELO)        # istočni kraj
niz_suncobrana((-3178.0, -459.5), (-3129.0, -443.5), 13, (TIRKIZ, BIJELO), rub=PLAVA_C)
niz_suncobrana((-3168.0, -452.0), (-3132.0, -449.0), 8, (BIJELO, TIRKIZ), lez=False)
niz_suncobrana((-3213.0, -461.5), (-3182.0, -462.5), 8, (BIJELO,), r=1.5, lez=False)
niz_suncobrana((-3181.0, -534.0), (-3173.0, -510.0), 9, (CRVENA, NARANDZA), r=1.5, lez=False)   # crveni uz zapadnu stranu
niz_suncobrana((-3176.5, -535.0), (-3139.0, -522.5), 10, (ZELENA_S,), kvadrat=False, r=1.4, lez=False)
niz_suncobrana((-3174.0, -529.5), (-3142.0, -519.0), 8, (ZELENA_S,), kvadrat=False, r=1.3, lez=False)
for c, rgb in (((-3132.0, -516.0), CRVENA), ((-3173.0, -508.0), CRVENA), ((-3201.0, -489.0), CRVENA), ((-3198.5, -481.5), CRVENA),
               ((-3190.0, -473.0), CRVENA), ((-3182.0, -466.0), CRVENA), ((-3201.0, -471.0), CRVENA), ((-3148.0, -443.0), NARANDZA),
               ((-3135.0, -440.5), NARANDZA)):
    suncobran(c, rgb, r=2.3, vis=2.7)
niz_suncobrana((-3189.0, -492.0), (-3182.0, -474.0), 5, (BIJELO,), r=1.5)

# ========================================= pomoćni objekti ================================================
def kucica(P, h, zid, krov, vrata_prema=None):
    z = min(zt(p.x, p.y) for p in P)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z)
        ploha(0, L, -0.5, h, zid)
        for j in range(int(L // 2.4)):
            s = 1.4 + j * 2.4; ploha(s - 0.5, s + 0.5, 1.0, 2.2, STAKLO, 0.05)
    mansarda(m, P, z + h, 1.4, 2.2, 0.45, krov)
kucica(smjer_ccw([B(p) for p in ((-3125.5, -462.5), (-3118.5, -459.5), (-3121.0, -453.5), (-3128.0, -456.5))]), 3.0, ROZA, SMEDJE)

# =========================================== restoran =====================================================
RES = tlocrt([(-3114.4, -519.8), (-3091.0, -510.6), (-3093.1, -505.0), (-3101.0, -486.9), (-3107.5, -488.8), (-3110.2, -491.6),
              (-3112.5, -495.4), (-3114.3, -499.3), (-3115.6, -503.6), (-3116.4, -508.0), (-3116.6, -512.2), (-3116.0, -516.4)])
ocisti_zelenilo(lambda t: unutra(RES, t))
zr = min(zt(p.x, p.y) for p in RES); H1, H2 = 3.6, 6.9
def na_krivini(i):
    """stranice zaobljenog pročelja (prema bazenima, zapad i jugozapad)"""
    n = normala(RES, i); a, b = RES[i], RES[(i + 1) % len(RES)]
    return n.x < -0.4 and (a + b).x / 2 < -3105.0
for i in range(len(RES)):
    L, u, n, blok, ploha, tacka = lice(RES, m, i, zr)
    ploha(0, L, -0.6, 0.35, SOKL)
    if na_krivini(i):
        ploha(0, L, 0.35, H1, boja('#e6e1d6'))
        ploha(0.2, L - 0.2, 0.4, 2.9, STAKLO, 0.05)                      # staklo prizemlja
        ploha(0, L, H1, H2, BIJELO)
        ploha(0.15, L - 0.15, H1 + 0.7, H2 - 0.55, STAKLO, 0.05)          # veliki prozori restorana
        ploha(L / 2 - 0.05, L / 2 + 0.05, H1 + 0.7, H2 - 0.55, BIJELO, 0.08)
        blok(L / 2, H1 - 0.15, L + 0.35, 1.9, 0.3, BIJELO, 0.0)           # terasa
        blok(L / 2, H1 + 1.15, L + 0.35, 0.12, 0.1, TAMNO, 1.8)           # ograda terase
        greda(m, tacka(0.1, 0.0, 1.7), tacka(0.1, H1, 1.7), 0.22, BIJELO)
        greda(m, tacka(0.1, H1, 1.85), tacka(0.1, H1 + 1.15, 1.85), 0.07, TAMNO)
    else:
        ploha(0, L, 0.35, H2, BIJELO)
        br = int((L - 1.0) // 5.0)
        for j in range(br):
            s = (L - br * 5.0) / 2 + 5.0 * (j + 0.5)
            ploha(s - 0.75, s + 0.75, H1 + 0.8, H1 + 2.5, TAMNO, 0.05); ploha(s - 0.65, s + 0.65, H1 + 0.9, H1 + 2.4, STAKLO, 0.08)
            if j % 2 == 0: ploha(s - 0.45, s + 0.45, 1.0, 2.2, STAKLO, 0.05)
        if L > 4: blok(L - 0.5, 0.2, 0.14, 0.12, H2 - 0.2, TAMNO)         # oluk
# ravni krov sa širokim vijencem (smeđi nad zaobljenim dijelom)
V = uvuci(RES, -0.9)
for i in range(len(V)):
    j = (i + 1) % len(V)
    rgb = SMEDJE if na_krivini(i) else BIJELO
    obje_strane(m, [(V[i].x, V[i].y, zr + H2), (V[j].x, V[j].y, zr + H2), (V[j].x, V[j].y, zr + H2 + 0.9), (V[i].x, V[i].y, zr + H2 + 0.9)], rgb)
ploha_krova(m, V, zr + H2, BIJELO)
ploha_krova(m, V, zr + H2 + 0.88, KROV)
for x_, z_ in ((-3102.0, -508.0), (-3108.0, -503.0), (-3099.0, -497.0)):
    p = B((x_, z_)); m.kutija(p.x, p.y, zr + H2 + 0.9, 1.4, 1.0, 0.55, 0.4, LIM)
# ulaz s lukom na istočnom kraju sjevernog pročelja i natpis prema cesti
def prema(smjer):
    d = Vector((smjer[0], -smjer[1])).normalized()
    return max(range(len(RES)), key=lambda i: (RES[(i + 1) % len(RES)] - RES[i]).length ** 0.5 * normala(RES, i).dot(d))
i = prema((0.37, -0.93)); L, u, n, blok, ploha, tacka = lice(RES, m, i, zr)
s = 2.6
ploha(s - 1.1, s + 1.1, 0.1, 2.3, TAMNO, 0.07)
m.poly([tacka(s + 1.1 * math.cos(math.pi * j / 10), 2.3 + 1.1 * math.sin(math.pi * j / 10), 0.07) for j in range(11)], TAMNO)
tekst(col, 'Natpis OLIMPIJA', 'OLIMPIJA', tacka(L * 0.55, H2 - 0.65, 0.12), n, 1.1, 11.0, tuple(boja('#1f5fa8')), 1.6)
tekst(col, 'Natpis RESTORAN', 'RESTORAN', tacka(L * 0.55, 3.0, 0.12), n, 0.6, 6.0, tuple(SMEDJE), 1.2)

# kapija s lukom između restorana i tuja (ulaz na bazene)
a, b = B((-3121.8, -522.8)), B((-3116.2, -520.6)); d = b - a; ang = math.atan2(d.y, d.x); zk = zt(a.x, a.y)
for q in (a, b): m.kutija(q.x, q.y, zk, 0.8, 0.8, 3.4, ang, BIJELO); m.kutija(q.x, q.y, zk + 3.4, 1.0, 1.0, 0.25, ang, SMEDJE)
luk = [a.lerp(b, t / 12) for t in range(13)]
for t, (p, q) in enumerate(zip(luk[:-1], luk[1:])):
    greda(m, (p.x, p.y, zk + 3.0 + 1.3 * math.sin(math.pi * t / 12)), (q.x, q.y, zk + 3.0 + 1.3 * math.sin(math.pi * (t + 1) / 12)), 0.45, SMEDJE)

# ============================================ tuje i ograde ===============================================
def tuje(od, do, razmak=2.2, vis=4.4, r=0.95):
    a, b = Vector(od), Vector(do); br = int((b - a).length // razmak)
    for j in range(br + 1):
        q = a.lerp(b, j / max(1, br)); p = B((q.x, q.y)); z = zt(p.x, p.y); h = vis * rnd.uniform(0.85, 1.12)
        valjak((q.x, q.y), r * 0.75, z, h * 0.3, TUJA, 7, r2=r)
        valjak((q.x, q.y), r, z + h * 0.3, h * 0.7, TUJA if j % 3 else TUJA_S, 7, r2=0.08)
tuje((-3178.0, -546.0), (-3123.5, -524.8))                  # red između parkinga i bazena
tuje((-3195.5, -491.5), (-3191.0, -478.0), 2.4, 3.6, 0.8)    # uz tobogane
tuje((-3113.0, -484.0), (-3123.0, -462.0), 3.0, 3.2, 0.8)    # istočni rub

def ograda(tacke, vis, rgb, zid=None, korak=2.8):
    for a_, b_ in zip(tacke[:-1], tacke[1:]):
        a, b = B(a_), B(b_); br = max(1, int((b - a).length / korak))
        for j in range(br):
            p, q = a.lerp(b, j / br), a.lerp(b, (j + 1) / br); zp, zq = zt(p.x, p.y), zt(q.x, q.y)
            if zid:
                c = (p + q) / 2; d = q - p
                m.kutija(c.x, c.y, (zp + zq) / 2 - 0.2, d.length, 0.35, 0.75, math.atan2(d.y, d.x), zid)
                m.kutija(p.x, p.y, zp, 0.55, 0.55, vis + 0.35, math.atan2(d.y, d.x), zid)
            else:
                greda(m, (p.x, p.y, zp), (p.x, p.y, zp + vis), 0.1, rgb)
            for h in ((vis, vis * 0.75) if zid else (vis, vis * 0.6, vis * 0.25)):
                greda(m, (p.x, p.y, zp + h), (q.x, q.y, zq + h), 0.07, rgb)
# žičana ograda oko dvorišta
ograda([(-3180.0, -546.0), (-3191.0, -537.0), (-3200.0, -519.0), (-3217.0, -476.0), (-3217.0, -458.0), (-3188.0, -446.0), (-3122.0, -445.0), (-3112.0, -449.0),
        (-3092.0, -495.0), (-3092.5, -507.0)], 2.1, boja('#7c8084'))
# nizak betonski zid sa stubovima uz cestu (parking) i kameno-željezna ograda livade istočno
ograda([(-3173.0, -562.5), (-3154.0, -558.5)], 0.9, TAMNO, zid=BETON, korak=4.0)
ograda([(-3144.0, -556.5), (-3135.0, -554.0), (-3084.0, -536.0)], 0.9, TAMNO, zid=BETON, korak=4.0)
ograda([(-3078.0, -533.5), (-3045.0, -520.5)], 1.3, TAMNO, zid=ZIDIC, korak=3.4)

# ================================================ parking =================================================
def auta_red(od, do, popuna, razmak=2.8):
    a, b = B(od), B(do); d = b - a; u = d.normalized(); n = Vector((-u.y, u.x)); br = int(d.length // razmak)
    for j in range(br + 1):
        p = a + u * (j * razmak)
        m.poly([(v.x, v.y, zt(v.x, v.y) + 0.16) for v in (p - n * 2.4 - u * 0.06, p - n * 2.4 + u * 0.06, p + n * 2.4 + u * 0.06, p + n * 2.4 - u * 0.06)], CRTA)
        if j < br and rnd.random() < popuna:
            c = p + u * razmak / 2
            auto(m, c, math.atan2(n.y, n.x), zt(c.x, c.y) + 0.12, rnd.choice(AUTA))
auta_red((-3170.0, -546.5), (-3123.0, -528.5), 0.85)        # uz tuje
auta_red((-3165.0, -556.0), (-3088.0, -529.0), 0.6)         # uz cestu
auta_red((-3117.0, -533.0), (-3093.0, -523.5), 0.5)         # pred restoranom
for od, do in (((-3085.5, -499.0), (-3085.5, -479.0)), ((-3064.0, -488.0), (-3064.0, -470.0))):   # ljeti i na livadi istočno
    a, b = Vector(od), Vector(do)
    for j in range(8):
        if rnd.random() < 0.65:
            q = a.lerp(b, j / 7); c = B((q.x, q.y)); auto(m, c, rnd.uniform(-0.15, 0.15), zt(c.x, c.y) + 0.05, rnd.choice(AUTA))

# =========================================== odbojka na pijesku ===========================================
ODBOJKA = [(-3190.7, -512.1), (-3182.4, -508.8), (-3188.3, -493.9), (-3196.6, -497.2)]   # cijeli teren unutar ograde
pod(ODBOJKA, PIJESAK, 0.1)
for a_, b_ in zip(ODBOJKA, ODBOJKA[1:] + ODBOJKA[:1]):         # bijele ivične trake
    p_, q_ = B(a_), B(b_)
    greda(m, (p_.x, p_.y, zt(p_.x, p_.y) + 0.14), (q_.x, q_.y, zt(q_.x, q_.y) + 0.14), 0.18, BIJELO)
a, b = B((-3193.65, -504.65)), B((-3185.35, -501.35))
for q in (a, b): greda(m, (q.x, q.y, zt(q.x, q.y)), (q.x, q.y, zt(q.x, q.y) + 2.6), 0.14, TAMNO)
for h in (1.6, 1.9, 2.2, 2.45):
    greda(m, (a.x, a.y, zt(a.x, a.y) + h), (b.x, b.y, zt(b.x, b.y) + h), 0.05, BIJELO)

# ================================================ rasvjeta ================================================
def svjetiljka(c, ime, vis=6.0):
    p = B(c); z0 = zt(p.x, p.y)
    greda(m, (p.x, p.y, z0), (p.x, p.y, z0 + vis), 0.13, TAMNO)
    tanjiri.kutija(p.x, p.y, z0 + vis, 0.8, 0.8, 0.2, 0.4, BIJELO)
    oznaka(col, 'Svjetiljka ' + ime, (p.x, p.y, z0 + vis - 0.1))
for j, c in enumerate((G(-5, -4), G(14, -5.5), G(32, -5.5), G(50, -5), G(8, SIR + 6), G(26, SIR + 6), G(52, 14),
                       (-3150.0, -447.0), (-3185.0, -483.0), (-3160.0, -541.0), (-3130.0, -544.0), (-3100.0, -521.0))):
    svjetiljka(c, 'Olimpija %d' % (j + 1))

m.objekat(col, kit.mat_atribut('Bazeni Olimpija · boje', 0.75))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir Olimpija', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('Bazeni Olimpija: bazeni, restoran i parking')
