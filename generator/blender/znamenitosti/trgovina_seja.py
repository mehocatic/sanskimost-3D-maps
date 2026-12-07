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

# ------------------------------------------------ tlo i parking ---------------------------------------------
PARKING = [(-1971.0, -342.0), (-1914.0, -365.5), (-1912.5, -352.0), T(-0.5, -1.0), T(20.5, -0.5), T(20.5, 22), T(32, 22),
           T(32, 35), T(38, 35), T(56, 38.5), (-1964.0, -285.0), (-1965.5, -297.0), (-1972.0, -308.0), (-1972.5, -323.0), (-1973.5, -337.0)]
pod(PARKING, PLOCE, 0.13)
pod([T(-0.3, -0.5), T(-4.5, -0.5), T(-4.5, 44), T(-0.3, 44)], TRAVA, 0.12)           # travnati pojas prema Remusu
pod([T(-4.5, -9), T(-8.5, -9), T(-8.5, 70), T(-4.5, 70)], PLOCE_T, 0.11)             # prolaz između SEJE i Remusa
pod([T(0, 35), T(56, 38), T(56, 54), T(31, 68), T(0, 68)], PLOCE_T, 0.1)             # dvorište magacina
pod([T(-0.2, -0.2), T(20.7, -0.2), T(20.7, -2.6), T(-0.2, -2.6)], PLOCE_T, 0.17, ocisti=False)   # pločnik pred ulazom

def crta(a, b, rgb=ZUTA, dz=0.19, sir=0.16):
    a, b = B(a), B(b); d = b - a; n = Vector((-d.y, d.x)).normalized() * sir / 2
    m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (a - n, b - n, b + n, a + n)], rgb)

def red_parkinga(od, do, popuna, dubina=5.0, mjesto=2.7):
    """žute crte i auta okomito na liniju od-do (lokalne tačke)"""
    a, b = Vector(od), Vector(do); d = b - a; u = d.normalized(); n = Vector((-u.y, u.x)); br = int(d.length // mjesto)
    for j in range(br + 1):
        p = a + u * (j * mjesto)
        crta(tuple(p - n * dubina / 2), tuple(p + n * dubina / 2))
        if j < br and rnd.random() < popuna:
            c = B(tuple(p + u * mjesto / 2))
            auto(m, c, math.atan2(-n.y, n.x) + (math.pi if rnd.random() < 0.4 else 0), zt(c.x, c.y) + 0.13, rnd.choice(AUTA))

red_parkinga((-1961.0, -343.2), (-1919.0, -360.8), 0.55)                              # red uz cestu
red_parkinga(T(23.5, 0.5), T(23.5, 20.5), 0.75)                                       # uz zapadnu stranu trgovine
red_parkinga(T(35.0, 1.0), T(35.0, 31.0), 0.5)                                        # srednji red
red_parkinga(T(44.0, 8.0), T(44.0, 34.0), 0.35)                                       # zapadni red
# ivičnjak i zeleni pojas uz cestu (ulaz ostaje otvoren na zapadu)
a_, b_ = Vector((-1962.0, -346.6)), Vector((-1913.0, -367.2))
for j in range(20):
    p, q = a_.lerp(b_, j / 20), a_.lerp(b_, (j + 0.93) / 20)
    c = B(tuple((p + q) / 2)); d = q - p
    m.kutija(c.x, c.y, zt(c.x, c.y), d.length, 0.35, 0.28, math.atan2(-d.y, d.x), IVICNJAK)

def svjetiljka(c, ime, vis=8.0):
    p = B(c); z0 = zt(p.x, p.y)
    greda(m, (p.x, p.y, z0), (p.x, p.y, z0 + vis), 0.16, boja('#8d9092'))
    tanjiri.kutija(p.x, p.y, z0 + vis, 0.9, 0.45, 0.22, 0.4, BIJELO)
    oznaka(col, 'Svjetiljka ' + ime, (p.x, p.y, z0 + vis - 0.1))
for j, c in enumerate(((-1955.0, -347.0), (-1928.0, -358.5), T(29.0, 11.0), T(40.0, 26.0), T(22.0, -1.8))):
    svjetiljka(c, 'SEJA %d' % (j + 1))
# znak ULAZ / P na zapadnom ulazu
p = B((-1966.0, -343.0)); z0 = zt(p.x, p.y)
greda(m, (p.x, p.y, z0), (p.x, p.y, z0 + 3.0), 0.12, TAMNO); m.kutija(p.x, p.y, z0 + 2.4, 1.8, 0.1, 1.0, 0.4, PLAVA)

# ------------------------------------------------ trgovina: glavna hala --------------------------------------
W, S1 = 20.5, 35.0
A = pravokutnik(0, W, 0, S1); z0 = z_tla(A); H = 6.2
zidovi(A, z0, H, FASADA)
dvovodni(0, W, 0.35, S1, z0 + H, 1.4, KROV, KROV_S)
for smjer in ((1, 0), (-1, 0)):                                       # bočne strane: visoki prozori i oluci
    i = stranica(A, smjer); L, u, n, blok, ploha, tacka = lice(A, m, i, z0)
    for j in range(1, 8):
        s = L * j / 8; ploha(s - 0.9, s + 0.9, 3.9, 5.0, STAKLO, 0.05); blok(s + 2.0, 0.3, 0.16, 0.12, H - 0.3, LIM)
    ploha(0, L, H - 0.3, H, PLAVA, 0.07)

# pročelje: stepenasti zabat (profil kao na Street Viewu), pojas, izlozi kafića, natpis
i = stranica(A, (0, -1)); L, u, n, blok, ploha, tacka = lice(A, m, i, z0)
profil = [(0.0, 7.2), (0.31, 7.2), (0.37, 8.4), (0.65, 8.4), (0.74, 7.2), (1.0, 7.2)]
for (sa, ha), (sb, hb) in zip(profil[:-1], profil[1:]):
    for van in (0.12, -0.18):
        obje_strane(m, [tacka(sa * L, 0.35, van), tacka(sb * L, 0.35, van), tacka(sb * L, hb, van), tacka(sa * L, ha, van)], FASADA)
    greda(m, tacka(sa * L, ha, -0.03), tacka(sb * L, hb, -0.03), 0.34, PLAVA)                 # plava opšivka po vrhu
ploha(0, L, 3.55, 3.95, POJAS, 0.16)
for s in (0.1, L * 0.27, L * 0.5, L - 0.2): blok(s, 0.0, 0.35, 0.16, 3.55, POJAS, 0.12)       # pilastri
s0, s1 = L * 0.52, L * 0.96                                                                    # izlog i ulaz
ploha(s0, s1, 0.1, 3.4, BIJELO, 0.15); ploha(s0 + 0.12, s1 - 0.12, 0.2, 3.3, STAKLO, 0.18)
for j in range(1, 8):
    s = s0 + (s1 - s0) * j / 8; ploha(s - 0.06, s + 0.06, 0.2, 3.3, BIJELO, 0.2)
for sa in (L * 0.06, L * 0.30):                                                                # prozori istočnog dijela
    ploha(sa, sa + 2.6, 1.1, 2.9, BIJELO, 0.14); ploha(sa + 0.1, sa + 2.5, 1.2, 2.8, STAKLO, 0.17)
blok(L * 0.955, 3.5, 0.22, 0.5, 4.2, TAMNO, 0.12)                                              # tamna vertikala uz zapadni ugao

def natpis(red, mjesto, n_, vis, sir, rgb, kosina=0.0, sjaj=1.6):
    c = D.curves.new('SEJA ' + red, 'FONT'); c.body = red; c.size = vis; c.shear = kosina
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.06; c.offset = vis * 0.025
    ob = D.objects.new('Natpis ' + red, c); col.objects.link(ob); ob.location = mjesto
    ob.rotation_euler = (math.pi / 2, 0, math.atan2(n_.x, -n_.y))
    bpy.context.view_layer.update()
    if ob.dimensions.x > sir: k_ = sir / ob.dimensions.x; ob.scale = (k_, k_, 1)
    c.materials.append(kit.mat_boja('Natpis SEJA %s %.2f %.2f %.2f' % ((red,) + tuple(rgb)), rgb, 0.5, emit=sjaj))

natpis('S E J A', tacka(L * 0.5, 5.8, 0.28), n, 2.5, 9.0, tuple(boja('#2456c4')), kosina=0.28, sjaj=2.4)
for j in (0.60, 0.77):
    natpis('caffe bar SEJA', tacka(L * j, 2.2, 0.26), n, 0.5, 2.6, (0.8, 0.8, 0.82), sjaj=0.8)
# nadstrešnica na zapadnom kraju ulaza, saksije i bijeli grm
blok(L * 0.99 + 1.2, 3.0, 3.0, 2.4, 0.18, BIJELO, 0.1)
for ds in (0.0, 2.4): greda(m, tacka(L + ds, 0.0, 2.3), tacka(L + ds, 3.0, 2.3), 0.1, LIM)
for sa in (0.50, 0.66, 0.83, 0.97):
    blok(L * sa, 0.15, 0.6, 0.6, 0.55, LONAC, 0.9); blok(L * sa, 0.7, 0.8, 0.8, 0.7, LIST, 0.8)
for k_, (dx, r, h) in enumerate(((0.0, 2.2, 1.0), (0.0, 1.8, 1.9), (0.1, 1.1, 2.6))):
    blok(L * 0.36 + dx, h - 1.0 + 0.2, r, r, 0.9, GRM, 1.3 - r / 2)

# ------------------------------------------------ stražnje poprečno krilo ------------------------------------
KR = pravokutnik(0, 38.0, 35.0, 46.5); zk = z_tla(KR); HK = 5.2
zidovi(KR, zk, HK, FASADA)
dvovodni(0, 38.0, 35.0, 46.5, zk + HK, 1.3, KROV, KROV_S, uzduz_s=False)
for i in range(4):
    L, u, n, blok, ploha, tacka = lice(KR, m, i, zk)
    ploha(0, L, HK - 0.28, HK, PLAVA, 0.07)
    for j in range(int(L // 5.5)):
        s = 3.0 + j * 5.5; ploha(s - 0.8, s + 0.8, 3.0, 4.2, STAKLO, 0.05)
i = stranica(KR, (0, -1)); L, u, n, blok, ploha, tacka = lice(KR, m, i, zk)
for s in (L - 4.0, L - 10.5): ploha(s - 1.5, s + 1.5, 0.05, 3.0, boja('#7d8286'), 0.09)       # rolo vrata prema parkingu

# ------------------------------------------------ niži dio s ravnim krovom (zapadno) -------------------------
NZ = pravokutnik(W, 32.0, 22.0, 35.0); zn = z_tla(NZ); HN = 4.4
zidovi(NZ, zn, HN, boja('#ccd3dc'))
ploha_krova(m, NZ, zn + HN, RAVNI)
for i in range(4):
    L, u, n, blok, ploha, tacka = lice(NZ, m, i, zn)
    blok(L / 2, HN - 0.3, L + 0.2, 0.2, 0.5, PLAVA, -0.08)
    for j in range(int(L // 3.6)):
        s = 2.0 + j * 3.6; ploha(s - 1.0, s + 1.0, 0.9, 2.7, BIJELO, 0.05); ploha(s - 0.9, s + 0.9, 1.0, 2.6, STAKLO, 0.08)
for w_, s_ in ((23.5, 25.0), (28.0, 31.0)):
    p = TB_(w_, s_); m.kutija(p.x, p.y, zn + HN, 1.8, 1.2, 0.7, 0.4, LIM)

# ------------------------------------------------ magacin: manje hale s bijelim krovovima --------------------
def hala(w0, w1, s0, s1, h, krov, uzduz_s, zid=ZID_M, vrata=None, nagib=0.9):
    P = pravokutnik(w0, w1, s0, s1); z = z_tla(P)
    ocisti_zelenilo(lambda t, P=P: unutra(P, t))
    zidovi(P, z, h, zid)
    dvovodni(w0, w1, s0, s1, z + h, nagib, krov, tuple(c * 0.92 for c in krov), uzduz_s=uzduz_s, zid=zid)
    if vrata:
        i = stranica(P, vrata); L, u, n, blok, ploha, tacka = lice(P, m, i, z)
        for j in range(max(1, int(L // 7))):
            s = L * (j + 0.5) / max(1, int(L // 7)); ploha(s - 1.5, s + 1.5, 0.05, 3.0, boja('#8b9095'), 0.08)
            for k_ in range(6): ploha(s - 1.5, s + 1.5, 0.45 + k_ * 0.45, 0.5 + k_ * 0.45, TAMNO, 0.1)

hala(44.0, 56.0, 39.0, 52.0, 4.2, BIJELI_KROV, True, vrata=(0, -1))
hala(37.8, 44.0, 46.8, 55.0, 3.6, SIVI_KROV, True, nagib=0.5)
hala(11.0, 30.5, 54.0, 67.0, 4.8, BIJELI_KROV, False, vrata=(1, 0))
hala(11.0, 30.0, 46.7, 53.8, 3.8, SIVI_KROV, False, nagib=0.5)
hala(30.7, 37.6, 46.7, 60.0, 4.0, SIVI_KROV, True)
hala(1.0, 10.6, 46.7, 54.0, 3.4, BIJELI_KROV, False, vrata=(1, 0), nagib=0.4)
# palete i gajbe uz magacin
for k_ in range(18):
    p = TB_(2.0 + (k_ % 4) * 2.1 + rnd.uniform(-0.3, 0.3), 56.5 + (k_ // 4) * 2.2)
    for r in range(rnd.randint(1, 3)):
        m.kutija(p.x, p.y, zt(p.x, p.y) + r * 0.5, 1.2, 1.0, 0.45, 0.4, boja(('#b08a5a', '#9a7448', '#c4a272')[(k_ + r) % 3]))

m.objekat(col, kit.mat_atribut('Trgovina SEJA · boje', 0.75))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir SEJA', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('trgovina SEJA s magacinom i parkingom')
