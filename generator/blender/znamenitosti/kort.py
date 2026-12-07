# Faza znamenitosti (generator): novi Hiper KORT na Bulevaru 7. korpusa 105, preko puta autobuske
# stanice (otvaranje najavljeno za 14. 12. 2026.). Položaj tlocrta po Google satelitu, izgled po
# dronskom snimku investitora s kraja novembra 2026. (smeđi ulazni dio, tamni zid, bijeli ravni krov,
# nadstrešnica na južnom kraju, veliki parking prema bulevaru). Istočna i sjeverna strana su procjena.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('KORT')
rnd = random.Random(105)
m = kit.Mreza('KORT')

BIJELO = boja('#eeede8'); KROV = boja('#dcdedd'); TAMNO = boja('#262d3b'); SMEDJA = boja('#a06d58')
STAKLO = boja('#2d3a48'); OKVIR = boja('#1d2026'); ZELENA = boja('#2f7d1e'); ZUTA = boja('#f2c321')
ASFALT = boja('#66696d'); PLOCE = boja('#b3aea4'); CRTA = boja('#ebe9e2'); TRAVA = boja('#6f9c4a')
RUB = boja('#c9c6bd'); CELIK = boja('#8b9094')

# tlocrt: sjeverozapad, sjeveroistok, jugoistok, jugozapad (lokalno x, z)
SZ, SI, JI, JZ = (463.6, 114.5), (500.0, 104.5), (523.8, 170.1), (480.4, 180.4)
P = tlocrt([SZ, SI, JI, JZ])
z0 = min(zt(p.x, p.y) for p in P)
H = 7.2
ocisti_zelenilo(lambda t: unutra(P, t))

def strana(a, b):
    """indeks stranice tlocrta koja spaja lokalne tačke a i b"""
    a, b = B(a), B(b)
    return min(range(len(P)), key=lambda i: ((P[i] + P[(i + 1) % 4]) / 2 - (a + b) / 2).length)

ZAPAD, SJEVER, ISTOK, JUG = strana(SZ, JZ), strana(SZ, SI), strana(SI, JI), strana(JZ, JI)

# ------------------------------------------------ tijelo ------------------------------------------
for i, rgb in ((ZAPAD, TAMNO), (SJEVER, SMEDJA), (ISTOK, TAMNO), (JUG, TAMNO)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, H, rgb)
    blok(L / 2, H, L + 0.4, 0.35, 0.45, BIJELO, -0.2)
ploha_krova(m, P, z0 + H + 0.12, KROV)
# blagi pregibi krovnih panela i nekoliko jedinica klime
C = [B(p) for p in (SZ, SI, JI, JZ)]
for t in (0.2, 0.4, 0.6, 0.8):
    a, b = C[0].lerp(C[1], t), C[3].lerp(C[2], t)
    greda(m, (a.x, a.y, z0 + H + 0.18), (b.x, b.y, z0 + H + 0.18), 0.12, BIJELO)
for t, s in ((0.7, 0.15), (0.7, 0.22), (0.85, 0.6), (0.3, 0.88)):
    q = C[0].lerp(C[1], t).lerp(C[3].lerp(C[2], t), s)
    m.kutija(q.x, q.y, z0 + H + 0.12, 2.4, 1.6, 0.8, 0.27, CELIK)

# -------------------------------- zapadno pročelje: smeđi dio i ulaz -------------------------------
L, u, n, blok, ploha, tacka = lice(P, m, ZAPAD, z0)
sjever_prvi = P[ZAPAD].y > P[(ZAPAD + 1) % 4].y
def od_sjevera(d): return d if sjever_prvi else L - d
def traka(d0, d1, za, zb, rgb, van):
    s0, s1 = sorted((od_sjevera(d0), od_sjevera(d1))); ploha(s0, s1, za, zb, rgb, van)
SM = 23.0                                                  # dužina smeđeg ulaznog dijela
traka(0, SM, -0.8, H, SMEDJA, 0.04)
traka(2.0, SM - 3.0, 0.05, 3.3, STAKLO, 0.08)              # stakleni ulaz i izlozi
d = 2.0
while d <= SM - 3.0:
    traka(d - 0.05, d + 0.05, 0.05, 3.3, OKVIR, 0.11); d += 1.9
traka(2.0, SM - 3.0, 2.45, 2.55, OKVIR, 0.11)
# bijela ravna nadstrešnica nad ulazom, na tankim stubovima
blok(od_sjevera((SM - 1.0) / 2), 3.5, SM + 1.0, 3.2, 0.35, BIJELO, 0.0)
for d in (0.4, 7.0, 13.5, SM - 1.2):
    q = tacka(od_sjevera(d), 0, 3.0); m.kutija(q[0], q[1], z0, 0.16, 0.16, 3.5, 0, CELIK)
# na tamnom zidu: tanka linija spojeva panela
d = SM + 6.0
while d < L - 1:
    traka(d - 0.03, d + 0.03, 0.05, H - 0.05, boja('#353d4d'), 0.03); d += 6.0

# ------------------------------------------------ natpisi ------------------------------------------
def kort_natpis(i, s, z, sir, visina):
    """bijela tabla sa zelenim KORT i malim žutim kockicama (znak lanca)"""
    L_, u_, n_, blok_, ploha_, tacka_ = lice(P, m, i, z0)
    blok_(s, z - visina / 2, sir, 0.16, visina, BIJELO, 0.05)
    tekst(col, 'Natpis KORT', 'KORT', tacka_(s - sir * 0.08, z - visina * 0.08, 0.28), n_, visina * 0.72, sir * 0.7, tuple(ZELENA), 0.6)
    tekst(col, 'Natpis marketi', 'marketi', tacka_(s - sir * 0.08, z + visina * 0.34, 0.28), n_, visina * 0.2, sir * 0.5, tuple(OKVIR), 0.5)
    for ds, dz, a in ((0.34, 0.12, 0.5), (0.40, -0.08, 0.38), (0.43, 0.22, 0.3)):
        blok_(s + sir * ds, z + visina * dz, visina * a * 0.6, 0.06, visina * a * 0.6, ZUTA, 0.22)

kort_natpis(ZAPAD, od_sjevera(SM / 2 - 0.5), 5.5, 13.0, 2.7)
LS = lice(P, m, SJEVER, z0)[0]
kort_natpis(SJEVER, LS / 2, 5.0, 8.0, 1.8)

# -------------------------------- nadstrešnica na južnom kraju ------------------------------------
NA = [(480.4, 180.4), (509.5, 173.5), (512.0, 184.0), (483.2, 191.4)]
Q = tlocrt(NA)
ocisti_zelenilo(lambda t: unutra(Q, t))
ploha_krova(m, Q, z0 + 5.5, KROV); ploha_krova(m, Q, z0 + 5.28, BIJELO)
for i in range(4):
    L_, u_, n_, blok_, ploha_, tacka_ = lice(Q, m, i, z0)
    ploha_(0, L_, 5.28, 5.5, BIJELO)
a, b = B(NA[3]), B(NA[2])
for k_ in range(6):
    q = a.lerp(b, 0.03 + k_ * 0.188); m.kutija(q.x, q.y, zt(q.x, q.y), 0.2, 0.2, z0 + 5.3 - zt(q.x, q.y), 0.24, CELIK)
podloga(m, NA, PLOCE, 0.1, ocisti=False)
for x, z in ((486.5, 184.0), (491.5, 182.8), (496.5, 181.6), (488.0, 188.0), (498.5, 185.5)):     # bašta kafe-restorana
    q = B((x, z)); zz = zt(q.x, q.y)
    m.kutija(q.x, q.y, zz, 0.1, 0.1, 0.72, 0, OKVIR); m.kutija(q.x, q.y, zz + 0.72, 0.85, 0.85, 0.07, 0.24, BIJELO)
    for du in (-0.75, 0.75):
        m.kutija(q.x + du, q.y, zz + 0.05, 0.45, 0.45, 0.45, 0.24, SMEDJA)

# ------------------------------------------------ parking ------------------------------------------
# prema bulevaru, gdje je ranije na karti stajala zgrada
PARK = [(416.0, 111.0), (462.6, 112.5), (481.5, 187.0), (483.0, 193.0), (437.5, 195.0)]
podloga(m, PARK, ASFALT, 0.07)
PK = smjer_ccw([B(p) for p in PARK])
sz, jz = B(SZ), B(JZ)
uz = (jz - sz).normalized()                               # duž pročelja, prema jugu
van = Vector((uz.y, -uz.x))
if van.x > 0: van = -van                                  # od pročelja prema bulevaru (zapad)

def tacka_p(s, d): return sz + uz * s + van * d
def crta_p(s0, d0, s1, d1, deb=0.13, rgb=CRTA, dz=0.12):
    a, b = tacka_p(s0, d0), tacka_p(s1, d1); t = (b - a).normalized(); nn = Vector((-t.y, t.x)) * deb / 2
    m.poly([(q.x, q.y, zt(q.x, q.y) + dz) for q in (a - nn, b - nn, b + nn, a + nn)], rgb)
    m.poly([(q.x, q.y, zt(q.x, q.y) + dz) for q in (a + nn, b + nn, b - nn, a - nn)], rgb)
def lokalno(q): return (q.x, -q.y)

# pločnik uz pročelje
podloga(m, [lokalno(tacka_p(s, d)) for s, d in ((0, 0.1), (68, 0.1), (68, 4.2), (0, 4.2))], PLOCE, 0.1, ocisti=False)
ang_auta = math.atan2(van.y, van.x)
mjesta = 0
for d0, d1 in ((4.6, 9.8), (16.0, 21.2), (21.2, 26.4), (32.6, 37.8)):       # četiri reda mjesta
    s = 2.0
    while s <= 74.0:
        s_ok = all(unutra(PK, tacka_p(s + ds, dd)) for ds in (0, 2.6) for dd in (d0, d1))
        if s_ok:
            crta_p(s, d0, s, d1); crta_p(s + 2.6, d0, s + 2.6, d1); mjesta += 1
            if rnd.random() < 0.28:
                q = tacka_p(s + 1.3, (d0 + d1) / 2)
                auto(m, q, ang_auta + (math.pi if rnd.random() < 0.5 else 0), zt(q.x, q.y) + 0.07, rnd.choice(AUTA))
        s += 2.6
for s, d in ((10, 13.0), (34, 29.4), (58, 13.0)):          # strelice u prolazima
    crta_p(s, d, s + 3.0, d, 0.22); crta_p(s + 3.0, d, s + 2.1, d - 0.7, 0.22); crta_p(s + 3.0, d, s + 2.1, d + 0.7, 0.22)
s = 5.0
while s < 18.0:                                           # pješački prelaz do ulaza
    crta_p(s, 10.6, s, 15.2, 0.5); s += 1.1
log('KORT: %d parking mjesta' % mjesta)

# ------------------------------------- zelenilo, totem, kolica -------------------------------------
# travnati pojas s niskim drvećem prema pločniku bulevara
POJAS = [(412.0, 111.0), (416.0, 111.0), (437.5, 195.0), (433.5, 195.0)]
podloga(m, POJAS, TRAVA, 0.1)
zid(m, [(416.0, 111.0), (426.4, 153.0)], 0.18, 0.22, RUB)
zid(m, [(429.4, 162.5), (437.5, 195.0)], 0.18, 0.22, RUB)   # otvor za kolski ulaz
podloga(m, [(412.0, 153.0), (427.0, 153.0), (429.4, 162.5), (413.5, 162.5)], ASFALT, 0.13, ocisti=False)
for k_ in range(11):
    t = (k_ + 0.5) / 11
    p = (414.0 + 21.5 * t, 111.0 + 84.0 * t)
    if 150.0 < p[1] < 166.0: continue
    drvo(col, p, 0.42, rnd)
for s, d in ((1.0, 21.2), (66.0, 21.2), (1.0, 10.0)):      # ostrva s travom na krajevima redova
    q = tacka_p(s, d)
    if not unutra(PK, q): continue
    m.kutija(q.x, q.y, zt(q.x, q.y), 1.6, 4.6, 0.2, ang_auta + math.pi / 2, RUB)
    m.kutija(q.x, q.y, zt(q.x, q.y) + 0.2, 1.3, 4.2, 0.08, ang_auta + math.pi / 2, TRAVA)
    drvo(col, lokalno(q), 0.36, rnd)

# visoki totem uz kolski ulaz, čitljiv iz oba smjera
q = B((417.5, 150.0)); zz = zt(q.x, q.y)
m.kutija(q.x, q.y, zz, 0.5, 0.5, 5.2, 0.24, CELIK)
m.kutija(q.x, q.y, zz + 5.2, 3.6, 0.5, 3.0, 0.24, BIJELO)
m.kutija(q.x, q.y, zz + 8.2, 3.7, 0.6, 0.25, 0.24, ZELENA)
nt = Vector((-math.sin(0.24), math.cos(0.24)))
for zn_ in (nt, -nt):
    tekst(col, 'Totem KORT', 'KORT', (q.x + zn_.x * 0.3, q.y + zn_.y * 0.3, zz + 6.9), zn_, 1.2, 3.1, tuple(ZELENA), 2.0)
    tekst(col, 'Totem hiper', 'HIPER', (q.x + zn_.x * 0.3, q.y + zn_.y * 0.3, zz + 5.8), zn_, 0.5, 2.4, tuple(OKVIR), 0.5)
# zastave i spremište za kolica kraj ulaza
for k_ in range(3):
    q = tacka_p(25.0 + k_ * 1.8, 3.4); zz = zt(q.x, q.y)
    m.kutija(q.x, q.y, zz, 0.1, 0.1, 6.0, 0, CELIK)
    m.kutija(q.x - 0.45, q.y, zz + 4.2, 0.8, 0.05, 1.7, 0, ZELENA)
q = tacka_p(14.0, 13.0); zz = zt(q.x, q.y); a_ = math.atan2(uz.y, uz.x)
m.kutija(q.x, q.y, zz + 2.1, 4.6, 2.2, 0.12, a_, BIJELO)
for du in (-2.2, 2.2):
    for dv in (-1.0, 1.0):
        r = q + uz * du + van * dv; m.kutija(r.x, r.y, zz, 0.1, 0.1, 2.1, a_, CELIK)
for k_ in range(6):
    r = q + uz * (-1.8 + k_ * 0.7); m.kutija(r.x, r.y, zz + 0.35, 0.55, 1.3, 0.6, a_, CELIK)
# stubne svjetiljke na parkingu (prazni objekti 'Svjetiljka' pale noćni prikaz)
for s, d in ((12.0, 21.2), (36.0, 21.2), (58.0, 21.2)):
    q = tacka_p(s, d); zz = zt(q.x, q.y)
    m.kutija(q.x, q.y, zz, 0.16, 0.16, 7.0, 0, CELIK); m.kutija(q.x, q.y, zz + 7.0, 1.4, 0.35, 0.18, ang_auta, OKVIR)
    oznaka(col, 'Svjetiljka KORT', (q.x, q.y, zz + 6.8))

m.objekat(col, kit.mat_atribut('KORT · boje', 0.7))
log('KORT: zgrada i parking')
