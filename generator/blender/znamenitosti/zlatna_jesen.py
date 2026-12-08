# Faza znamenitosti (generator): Starački dom "Zlatna jesen" (Prvomajska 51A, Centar Fenix) uz Zdenu.
# Tlocrti iz OSM-a, krovovi, kružni prilaz i parking po satelitu, a boje zidova i natpis po fotografiji
# ulaza (bijela fasada, tamnosivi ulaz). Visine, prozori i uređenje dvorišta su procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import krov_nad, prozori, klupa
from zajedno import log

col = kolekcija('Dom Zlatna jesen'); m = kit.Mreza('Zlatna jesen'); rnd = random.Random(51)
BIJELO = boja('#edebe4'); SIVA = boja('#5c6066'); SOKL = boja('#8d8a84'); STAKLO = boja('#475a6c')
CRIJEP = boja('#8e4236'); CRIJEP_S = boja('#c47c55'); ASFALT = boja('#77787a'); PLOCE = boja('#b9b3a8')
ZUTA = boja('#d9862b'); DRVO = boja('#8a5a32'); TAMNO = boja('#34363a'); CRTA = boja('#e8e6df')

def zidovi(osm, H, etaza):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, 0.6, SOKL); ploha(0, L, 0.6, H, BIJELO)
        blok(L / 2, H - 0.2, L + 0.3, 0.2, 0.22, SIVA)
        for f in range(etaza):
            z = 0.6 + f * 3.0
            prozori(ploha, 0.5, L - 0.5, 2.8, 1.3, z + 0.8, z + 2.2, SIVA, STAKLO)
    ploha_krova(m, P, z0 + H, BIJELO)
    return P, z0

# zapadno krilo (uprava i ulaz) i istočno dugo krilo sa sobama
Pz, z0z = zidovi('w1082021763', 6.9, 2)
Pi, z0i = zidovi('w1082021764', 9.6, 3)
krov_nad(m, (-1088.5, 146.8), 0.7, 38.0, 14.0, z0z + 6.9, 3.0, CRIJEP)
krov_nad(m, (-1087.7, 154.6), 90.0, 8.0, 12.8, z0z + 6.9, 2.4, CRIJEP, zabat=BIJELO, pre=0.3)
for x0_, x1_ in ((-1107.8, -1094.5), (-1081.0, -1069.8)):        # svjetlija strelica krova uz južnu stranu
    a, b = B((x0_, 154.4)), B((x1_, 154.4)); c = (a + b) / 2; d = b - a
    m.kutija(c.x, c.y, z0z + 6.75, d.length, 2.2, 0.18, math.atan2(d.y, d.x), CRIJEP_S)
krov_nad(m, (-1058.9, 157.9), -91.6, 43.4, 12.9, z0i + 9.6, 3.0, CRIJEP)
krov_nad(m, (-1074.5, 175.9), 1.8, 20.0, 10.4, z0i + 9.6, 2.5, CRIJEP)
krov_nad(m, (-1068.6, 167.1), 1.8, 9.0, 7.8, z0i + 9.6, 1.9, CRIJEP)
q = B((-1058.8, 139.0)); m.kutija(q.x, q.y, z0i + 9.6, 9.0, 4.0, 2.2, -0.04, BIJELO)      # glava stubišta i lifta
m.kutija(q.x, q.y, z0i + 11.8, 9.3, 4.3, 0.2, -0.04, SIVA)

# ulaz sa sjeverne strane zapadnog krila: tamnosivi okvir, staklena vrata, nadstrešnica, rampa i natpis
def najbliza(P, xz):
    t = B(xz)
    def raz(i):
        a, b = P[i], P[(i + 1) % len(P)]; d = b - a
        s = max(0.0, min(1.0, (t - a).dot(d) / d.length_squared)); return (t - a - d * s).length
    i = min(range(len(P)), key=raz)
    a, b = P[i], P[(i + 1) % len(P)]; d = b - a
    return i, max(0.0, min(1.0, (t - a).dot(d) / d.length_squared)) * d.length

i, s = najbliza(Pz, (-1079.0, 139.9))
L, u, n, blok, ploha, tacka = lice(Pz, m, i, z0z)
ploha(s - 3.6, s + 3.6, 0.0, 4.6, SIVA, 0.13)
ploha(s - 2.1, s + 2.1, 0.1, 3.0, BIJELO, 0.16); ploha(s - 1.95, s + 1.95, 0.15, 2.85, STAKLO, 0.19)
for ds in (-0.9, 0.0, 0.9): ploha(s + ds - 0.04, s + ds + 0.04, 0.15, 2.85, BIJELO, 0.21)
blok(s, 3.15, 7.6, 2.6, 0.24, SIVA, 0.0)
for ds in (-3.4, 3.4): blok(s + ds, 0.0, 0.2, 0.2, 3.15, SIVA, 2.2)
blok(s, 3.55, 7.0, 0.14, 1.1, TAMNO, 0.16)
tekst(col, 'Natpis dom 1', 'Starački dom', tacka(s, 4.35, 0.42), n, 0.45, 5.0, tuple(BIJELO), 1.5)
tekst(col, 'Natpis dom 2', '"ZLATNA JESEN"', tacka(s, 3.87, 0.42), n, 0.55, 6.4, tuple(ZUTA), 2.0)
blok(s, 0.0, 5.0, 2.4, 0.25, PLOCE, 0.0)
for ds in (-2.4, 2.4):
    greda(m, tacka(s + ds, 1.15, 0.1), tacka(s + ds, 0.9, 2.4), 0.07, boja('#c0c4c8'))
    greda(m, tacka(s + ds, 0.2, 2.4), tacka(s + ds, 0.9, 2.4), 0.07, boja('#c0c4c8'))

# pomoćna zgrada zapadno
Pp = tlocrt('w1082021762'); zp = min(zt(p.x, p.y) for p in Pp)
for i in range(len(Pp)):
    L, u, n, blok, ploha, tacka = lice(Pp, m, i, zp)
    ploha(0, L, -0.8, 3.6, BIJELO)
    prozori(ploha, 0.4, L - 0.4, 3.2, 1.3, 1.0, 2.4, SIVA, STAKLO)
krov_nad(m, (-1121.7, 159.2), 55.2, 21.9, 6.5, zp + 3.6, 1.8, CRIJEP, zabat=BIJELO)

# dvorište: plato pred ulazom, travnato ostrvo prilaza sa stablom, parking istočno, staze i klupe
def pod(pts, rgb, dz=0.08):
    Q = smjer_ccw([B(p) for p in pts]); ocisti_zelenilo(lambda t: unutra(Q, t))
    ploha_po_terenu(m, Q, lambda p: zt(p.x, p.y) + dz, rgb, 2.0)
    return Q
pod([(-1092, 133.5), (-1067, 133.5), (-1067, 139.6), (-1092, 139.6)], PLOCE)
pod([(-1071, 118), (-1046, 112), (-1043, 133), (-1066, 134)], ASFALT, 0.07)
for x in range(7):
    p = B((-1066.0 + x * 3.0, 122.0 - x * 0.45)); z = zt(p.x, p.y)
    m.kutija(p.x - 1.5, p.y, z + 0.1, 0.12, 4.8, 0.02, 0.15, CRTA)
    if x < 6 and rnd.random() < 0.8: auto(m, p, math.pi / 2 + 0.15, z + 0.1, rnd.choice(AUTA))
pod([(-1048, 140), (-1044, 140), (-1044, 176), (-1048, 176)], PLOCE)
pod([(-1103, 160), (-1099, 158), (-1086, 170), (-1087, 176), (-1091, 174)], PLOCE)
pod([(-1088, 158.5), (-1085, 158.5), (-1085, 170), (-1088, 170)], PLOCE)

c = B((-1080.0, 126.5))                                       # ostrvo kružnog prilaza
ocisti_zelenilo(lambda t: (t - c).length < 7.0)
for i in range(18):
    a0, a1 = i * math.tau / 18, (i + 1) * math.tau / 18
    a = c + Vector((math.cos(a0), math.sin(a0))) * 4.8; b = c + Vector((math.cos(a1), math.sin(a1))) * 4.8
    greda(m, (a.x, a.y, zt(a.x, a.y) + 0.15), (b.x, b.y, zt(b.x, b.y) + 0.15), 0.3, PLOCE)
zc = zt(c.x, c.y)
m.kutija(c.x, c.y, zc, 0.5, 0.5, 2.4, 0.3, DRVO)
def prsten(r, h): return [(c.x + r * math.cos(i * math.tau / 9), c.y + r * math.sin(i * math.tau / 9), zc + h) for i in range(9)]
nivoi = [(0.6, 1.9), (2.1, 2.5), (2.4, 3.6), (1.9, 4.7), (0.9, 5.4), (0.05, 5.7)]       # žuta jesenja krošnja
for j, ((r0, h0), (r1, h1)) in enumerate(zip(nivoi[:-1], nivoi[1:])):
    a_, b_ = prsten(r0, h0), prsten(r1, h1)
    for i in range(9): m.poly([a_[i], a_[(i + 1) % 9], b_[(i + 1) % 9], b_[i]], ZUTA if (i + j) % 3 else boja('#c96a26'))

for p, kut in (((-1093, 163), 0.0), ((-1081, 164), 1.57), ((-1096, 170), 0.8), ((-1049.5, 150), 1.57)):
    q = B(p); klupa(m, q, kut, zt(q.x, q.y) + 0.08, DRVO, TAMNO)
for p in ((-1100, 164), (-1092, 167), (-1090, 161), (-1104, 156), (-1097, 175)):     # cvjetne gredice
    q = B(p); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 2.2, 1.1, 0.3, rnd.uniform(0, 1.5), boja('#6b4a35'))
    for _ in range(7):
        r = q + Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.4, 0.4)))
        m.kutija(r.x, r.y, z + 0.3, 0.3, 0.3, 0.28, rnd.random(), boja(rnd.choice(('#c8433a', '#e8b42e', '#d86a9a', '#e8e4da'))))

m.objekat(col, kit.mat_atribut('Zlatna jesen · boje', 0.75))
log('starački dom Zlatna jesen: tri zgrade i dvorište')
