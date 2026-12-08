# Faza znamenitosti (generator): susjedi novog KORT-a na Bulevaru 7. korpusa. FIS tržni centar po Street
# Viewu (avgust 2024): ružičasti zidovi, siva limena atika, trakasti prozori na spratu, izlozi u
# prizemlju, parking prema bulevaru. Tehnički pregled sa solarnim panelima i bijela radionica po
# dronskom snimku i satelitu.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Bulevar kod FIS-a')
rnd = random.Random(62)
m = kit.Mreza('Bulevar FIS')

BIJELO = boja('#eeece6'); STAKLO = boja('#4a5c6e'); ROZA = boja('#e5a9a6'); SIVA = boja('#b9bcbd')
SIVA_T = boja('#7d8184'); ZUTA = boja('#e9b81c'); PLAVA = boja('#1f4fa3'); CRVENA = boja('#c33228')
TAMNO = boja('#2f3237'); KROV = boja('#d3d5d4'); ASFALT = boja('#6e7074'); CRTA = boja('#e8e6df')

def zapadna(P):
    return max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length ** 0.5 * normala(P, i).dot(Vector((-1, -0.25)).normalized()))

# ---------------------------------------------- FIS ------------------------------------------------
P = tlocrt('w211332454'); z0 = min(zt(p.x, p.y) for p in P); H = 7.6
ocisti_zelenilo(lambda t: unutra(P, t))
ZAP = zapadna(P)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, H, ROZA)
    ploha(0, L, H, H + 1.1, SIVA, 0.12)
    s = 0.4
    while s < L:                                          # rebra limene atike
        ploha(s - 0.04, s + 0.04, H, H + 1.1, SIVA_T, 0.14); s += 0.8
    ploha(0, L, H - 1.2, H, SIVA, 0.03)
ploha_krova(m, P, z0 + H + 0.9, KROV)
for k_ in range(3):                                       # nadsvjetla na krovu
    a = P[0].lerp(P[1], 0.28 + k_ * 0.22); b = P[3].lerp(P[2], 0.28 + k_ * 0.22)
    a, b = a.lerp(b, 0.12), a.lerp(b, 0.88); c = (a + b) / 2; d = b - a
    m.kutija(c.x, c.y, z0 + H + 0.9, d.length, 3.0, 0.5, math.atan2(d.y, d.x), BIJELO)
    m.kutija(c.x, c.y, z0 + H + 1.4, d.length - 0.6, 1.8, 0.3, math.atan2(d.y, d.x), SIVA)
L, u, n, blok, ploha, tacka = lice(P, m, ZAP, z0)
sjever_prvi = P[ZAP].y > P[(ZAP + 1) % len(P)].y
def traka(d0, d1, za, zb, rgb, van=0.06):
    s0, s1 = sorted((d0, d1)) if sjever_prvi else sorted((L - d0, L - d1))
    ploha(s0, s1, za, zb, rgb, van)
def od_sjevera(d): return d if sjever_prvi else L - d
for d0 in (1.0, 8.5, 16.0, 23.5):                          # trakasti prozori sprata
    traka(d0, d0 + 6.0, 4.5, 5.9, BIJELO, 0.05); traka(d0 + 0.1, d0 + 5.9, 4.6, 5.8, STAKLO, 0.08)
    for k_ in range(1, 4): traka(d0 + 1.5 * k_ - 0.03, d0 + 1.5 * k_ + 0.03, 4.6, 5.8, BIJELO, 0.1)
traka(L - 11.0, L, 3.2, H, SIVA, 0.09)                      # siva obloga južnog dijela
traka(L - 4.5, L - 0.6, 3.6, 6.9, STAKLO, 0.12)
for k_ in range(1, 4): traka(L - 4.5 + k_ - 0.03, L - 4.5 + k_ + 0.03, 3.6, 6.9, BIJELO, 0.14)
traka(8.0, L - 1.0, 0.1, 2.8, STAKLO, 0.1)                  # izlozi
d = 8.0
while d <= L - 1.0: traka(d - 0.05, d + 0.05, 0.1, 2.8, BIJELO, 0.13); d += 2.0
d = 10.0
while d < L - 3.0:
    traka(d, d + 1.2, 2.1, 2.6, ZUTA, 0.15); d += 4.0
blok(od_sjevera(21.5), 3.2, 6.5, 0.18, 1.0, BIJELO, 0.08)
tekst(col, 'Natpis Mercator', 'Mercator', tacka(od_sjevera(21.5), 3.7, 0.32), n, 0.85, 6.0, tuple(CRVENA), 1.0)
blok(od_sjevera(29.5), 3.25, 8.0, 0.18, 0.95, CRVENA, 0.1)
tekst(col, 'Natpis sniženje', '% sezonsko sniženje %', tacka(od_sjevera(29.5), 3.72, 0.34), n, 0.55, 7.5, tuple(BIJELO), 0.5)
blok(od_sjevera(L - 1.9), H + 0.05, 3.2, 0.2, 1.1, ZUTA, 0.18)
tekst(col, 'Natpis FIS', 'FIS', tacka(od_sjevera(L - 1.9), H + 0.6, 0.44), n, 0.95, 2.8, tuple(PLAVA), 2.0)
# parking pred FIS-om, prema bulevaru
sj, ju = B((414.2, 53.3)), B((424.9, 94.3)); uz = (ju - sj).normalized(); van = n
def tp(s, d): return sj + uz * s + van * d
def lok(q): return (q.x, -q.y)
podloga(m, [lok(tp(0, 0.2)), lok(tp(42, 0.2)), lok(tp(42, 9.5)), lok(tp(0, 9.5))], ASFALT, 0.08)
for k_ in range(15):
    s = 1.0 + k_ * 2.7
    a, b = tp(s, 4.0), tp(s, 8.8); t = Vector((uz.x, uz.y)) * 0.06
    obje_strane(m, [(q.x, q.y, zt(q.x, q.y) + 0.12) for q in (a - t, b - t, b + t, a + t)], CRTA)
    if k_ < 14 and rnd.random() < 0.8:
        q = tp(s + 1.35, 6.4); auto(m, q, math.atan2(van.y, van.x) + (math.pi if rnd.random() < 0.5 else 0), zt(q.x, q.y) + 0.08, rnd.choice(AUTA))

# --------------------------------------- bijela radionica ------------------------------------------
P = tlocrt('w1081180660'); z0 = min(zt(p.x, p.y) for p in P)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 5.2, BIJELO)
    ploha(0, L, 4.7, 5.2, SIVA, 0.04)
    br = int((L - 1.0) // 4.2)
    for j in range(br):
        s = (L - br * 4.2) / 2 + 4.2 * (j + 0.5)
        ploha(s - 1.0, s + 1.0, 3.0, 4.1, STAKLO, 0.06)
ploha_krova(m, P, z0 + 5.25, KROV)

# --------------------------------- tehnički pregled sa solarima ------------------------------------
podloga(m, [(440.5, 196.0), (487.0, 195.0), (492.0, 221.0), (446.0, 223.0)], ASFALT, 0.065)
for zc in (207.3, 214.9):                                  # dvije hale istok-zapad, plava čela prema bulevaru
    Q = tlocrt([(456.0, zc - 3.1), (483.0, zc - 3.1), (483.0, zc + 3.1), (456.0, zc + 3.1)])
    z0 = min(zt(p.x, p.y) for p in Q)
    ocisti_zelenilo(lambda t: unutra(Q, t))
    zap = max(range(4), key=lambda i: normala(Q, i).dot(Vector((-1, 0))))
    for i in range(4):
        L, u, n, blok, ploha, tacka = lice(Q, m, i, z0)
        ploha(0, L, -0.8, 4.2, BIJELO)
        ploha(0, L, 3.6, 4.2, PLAVA, 0.05)
    L, u, n, blok, ploha, tacka = lice(Q, m, zap, z0)
    ploha(0, L, -0.1, 4.6, PLAVA, 0.07)
    ploha(1.1, L - 1.1, 0.05, 3.3, TAMNO, 0.1)
    ploha_krova(m, Q, z0 + 4.25, KROV)
    for k_ in range(11):                                   # solarni paneli u nizu
        x = 458.6 + k_ * 2.2; q = B((x, zc))
        m.kutija(q.x, q.y, z0 + 4.3, 1.9, 3.4, 0.14, 0.0, boja('#22324e'))
q = B((453.5, 211.0)); zz = zt(q.x, q.y)
m.kutija(q.x, q.y, zz, 0.2, 0.2, 3.2, 0, SIVA_T); m.kutija(q.x, q.y, zz + 3.2, 0.2, 4.6, 0.9, 0, PLAVA)
tekst(col, 'Natpis tehnički', 'TEHNIČKI PREGLED', (q.x - 0.14, q.y, zz + 3.65), Vector((-1, 0)), 0.5, 4.3, tuple(BIJELO), 1.0)

m.objekat(col, kit.mat_atribut('Bulevar FIS · boje', 0.75))
log('Bulevar kod FIS-a')
