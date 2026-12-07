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
STAKLO = boja('#2d3a48'); OKVIR = boja('#1d2026'); ZELENA = boja('#4e9a34'); ZUTA = boja('#f2c321')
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
    tekst(col, 'Natpis KORT', 'KORT', tacka_(s - sir * 0.08, z - visina * 0.08, 0.28), n_, visina * 0.72, sir * 0.7, tuple(ZELENA), 2.0)
    tekst(col, 'Natpis marketi', 'marketi', tacka_(s - sir * 0.08, z + visina * 0.34, 0.28), n_, visina * 0.2, sir * 0.5, tuple(OKVIR), 0.5)
    for ds, dz, a in ((0.34, 0.12, 0.5), (0.40, -0.08, 0.38), (0.43, 0.22, 0.3)):
        blok_(s + sir * ds, z + visina * dz, visina * a * 0.6, 0.06, visina * a * 0.6, ZUTA, 0.22)

kort_natpis(ZAPAD, od_sjevera(SM / 2 - 0.5), 5.4, 10.0, 2.2)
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

m.objekat(col, kit.mat_atribut('KORT · boje', 0.7))
log('KORT: zgrada i parking')
