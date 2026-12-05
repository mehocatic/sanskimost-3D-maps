# Faza znamenitosti (generator): objekti na Sani po Google satelitu i fotografijama.
# - ljetna terasa kluba Palazzo: drvena paluba na stubovima od staze do vode, crna ograda, stolovi,
#   suncobrani, šank i natpis; natpis i na zapadnom zidu kluba
# - restoran "Splav na Sani": plutajuća platforma na buradima s krovom na stubovima, kuhinjom,
#   ogradom, stolovima i mostićem do obale; uz njega manji splav
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Na Sani · terasa i splav')
rnd = random.Random(61)
m = kit.Mreza('Na Sani · gradnja')

DRVO = [boja(h) for h in ('#9a6b43', '#87592f', '#a67a50')]; GRED = boja('#5a3d26'); CRNA = boja('#232527')
BIJELO = boja('#ecebe5'); KROV = boja('#b9bcbc'); KROV_T = boja('#8f9395'); STAKLO = boja('#4d6072')
CRVENA = boja('#a8302a'); KREM = boja('#eadfc2'); BURE = boja('#2f5d8c'); TAMNO = boja('#3a2d24')
VODA = -3.1

def okvir_(c, smjer):
    c = B(c); u = Vector((smjer[0], -smjer[1])).normalized(); v = Vector((-u.y, u.x))
    return (lambda s, t: c + u * s + v * t), u, v, math.atan2(u.y, u.x)

def kut(T, ang, s, t, z, ds, dt, h, rgb):
    q = T(s, t); m.kutija(q.x, q.y, z, ds, dt, h, ang, rgb)

def paluba(T, ang, L, W, z):
    br = int(W / 0.5)
    for i in range(br):
        kut(T, ang, 0, -W / 2 + (i + 0.5) * W / br, z - 0.12, L, W / br - 0.05, 0.12, DRVO[i % 3])
    for t in (-W / 2 + 0.1, 0, W / 2 - 0.1): kut(T, ang, 0, t, z - 0.45, L, 0.2, 0.33, GRED)

def ograda(T, ang, od, do, z, rgb=CRNA):
    (s0, t0), (s1, t1) = od, do
    L = math.hypot(s1 - s0, t1 - t0); br = max(1, int(L / 1.6))
    for i in range(br + 1):
        k_ = i / br; kut(T, ang, s0 + (s1 - s0) * k_, t0 + (t1 - t0) * k_, z, 0.09, 0.09, 1.05, rgb)
    for h in (0.45, 0.75, 1.03):
        a, b = T(s0, t0), T(s1, t1)
        greda(m, (a.x, a.y, z + h), (b.x, b.y, z + h), 0.06, rgb)

def sto(T, ang, s, t, z, suncobran=None):
    kut(T, ang, s, t, z, 0.1, 0.1, 0.7, CRNA); kut(T, ang, s, t, z + 0.7, 0.85, 0.85, 0.07, KREM)
    for ds, dt in ((0.75, 0), (-0.75, 0), (0, 0.75), (0, -0.75)):
        kut(T, ang, s + ds, t + dt, z, 0.4, 0.4, 0.45, TAMNO)
        kut(T, ang, s + ds * 1.22, t + dt * 1.22, z + 0.45, 0.4 if dt else 0.08, 0.08 if dt else 0.4, 0.45, TAMNO)
    if suncobran:
        q = T(s, t)
        kut(T, ang, s, t, z + 0.7, 0.08, 0.08, 1.7, CRNA)
        r = 1.25; vrh = (q.x, q.y, z + 2.75)
        rub = [(q.x + r * math.cos(ang + i * math.pi / 3), q.y + r * math.sin(ang + i * math.pi / 3), z + 2.25) for i in range(6)]
        for i in range(6): obje_strane(m, [rub[i], rub[(i + 1) % 6], vrh], suncobran)

def stubovi(T, ang, L, W, z, korak=3.5):
    ns, nt = int(L / korak), int(W / korak)
    for i in range(ns + 1):
        for j in range(nt + 1):
            s, t = -L / 2 + 0.3 + i * (L - 0.6) / max(1, ns), -W / 2 + 0.3 + j * (W - 0.6) / max(1, nt)
            q = T(s, t); dno = min(zt(q.x, q.y), VODA) - 0.8
            kut(T, ang, s, t, dno, 0.26, 0.26, z - 0.4 - dno, GRED)

# ======================================= terasa kluba Palazzo =======================================
T, u, v, ang = okvir_((-48.8, 274.5), (0.34, 0.94))                       # duž obale
L, W = 21.0, 10.0
z = 0.45
PT = smjer_ccw([T(s, t) for s, t in ((-L / 2 - 1, -W / 2 - 1), (L / 2 + 1, -W / 2 - 1), (L / 2 + 1, W / 2 + 1), (-L / 2 - 1, W / 2 + 1))])
ocisti_zelenilo(lambda p: unutra(PT, p))
stubovi(T, ang, L, W, z)
paluba(T, ang, L, W, z)
# v pokazuje prema rijeci ili kopnu; rijeka je zapadno (Blender -x)
r = -1.0 if v.x > 0 else 1.0
ograda(T, ang, (-L / 2, r * W / 2), (L / 2, r * W / 2), z)
ograda(T, ang, (-L / 2, -r * W / 2), (-L / 2, r * W / 2), z)
ograda(T, ang, (L / 2, -r * W / 2), (L / 2, r * W / 2), z)
ograda(T, ang, (-L / 2, -r * W / 2), (-2.0, -r * W / 2), z)
ograda(T, ang, (2.0, -r * W / 2), (L / 2, -r * W / 2), z)                  # ulaz sa staze
for i, s in enumerate((-8.0, -4.2, -0.4, 3.4)):
    sto(T, ang, s, r * 3.4, z, KREM if i % 2 == 0 else CRVENA)
    sto(T, ang, s + 0.6, r * 0.2, z, CRVENA if i % 2 == 0 else KREM)
# šank s krovom na sjevernoj/južnoj strani palube
kut(T, ang, 8.0, 0, z, 2.6, 4.2, 1.1, GRED); kut(T, ang, 8.0, 0, z + 1.1, 2.8, 4.4, 0.08, KREM)
for ds in (-1.5, 1.5):
    for dt in (-2.3, 2.3): kut(T, ang, 8.0 + ds, dt, z, 0.14, 0.14, 2.9, CRNA)
kut(T, ang, 8.0, 0, z + 2.9, 3.6, 5.2, 0.16, TAMNO)
n_ = Vector((-u.x, -u.y)); q = T(8.0 - 1.85, 0)
tekst(col, 'Natpis terasa', 'PALAZZO', (q.x, q.y, z + 2.55), n_, 0.55, 4.0, tuple(KREM), 1.5)
# stubići sa svjetiljkama uz ogradu prema rijeci
for s in (-10.2, -5.0, 0.2, 5.4, 10.2):
    kut(T, ang, s, r * (W / 2 - 0.15), z, 0.1, 0.1, 2.4, CRNA)
    kut(T, ang, s, r * (W / 2 - 0.15), z + 2.4, 0.3, 0.3, 0.3, boja('#f3e3ab'))
# staza od terase do puta uz obalu
a, b = T(0, -r * W / 2), T(0, -r * (W / 2 + 4.5))
d = b - a; sir = Vector((-d.y, d.x)).normalized() * 1.6
m.poly([(a.x - sir.x, a.y - sir.y, z), (a.x + sir.x, a.y + sir.y, z),
        (b.x + sir.x, b.y + sir.y, zt(b.x, b.y) + 0.1), (b.x - sir.x, b.y - sir.y, zt(b.x, b.y) + 0.1)], DRVO[1])

# natpis na zapadnom zidu kluba
P = tlocrt('w227926269'); z0 = min(zt(p.x, p.y) for p in P)
kandidati = [i for i in range(len(P)) if (P[(i + 1) % len(P)] - P[i]).length > 4]
i = max(kandidati, key=lambda i: -normala(P, i).x)
Lz, uz, nz, blok, ploha, tacka = lice(P, m, i, z0)
blok(Lz / 2, 3.0, min(Lz - 0.6, 6.0), 0.1, 1.1, CRNA, 0.02)
tekst(col, 'Natpis Palazzo', 'CLUB PALAZZO', tacka(Lz / 2, 3.55, 0.2), nz, 0.7, min(Lz - 1.0, 5.6), tuple(KREM), 2.0)

# ============================================ splav na Sani =========================================
T, u, v, ang = okvir_((-21.7, 366.0), (0.42, 0.91))
L, W = 22.0, 11.5
z = VODA + 0.65
PS = smjer_ccw([T(s, t) for s, t in ((-L / 2 - 2, -W / 2 - 2), (L / 2 + 2, -W / 2 - 2), (L / 2 + 2, W / 2 + 2), (-L / 2 - 2, W / 2 + 2))])
ocisti_zelenilo(lambda p: unutra(PS, p))
for i in range(11):                                       # burad ispod palube
    for t in (-W / 2 + 0.7, 0, W / 2 - 0.7):
        kut(T, ang, -L / 2 + 1.0 + i * 2.0, t, VODA - 0.35, 1.5, 1.0, 0.6, BURE)
paluba(T, ang, L, W, z)
istok = 1.0 if v.x > 0 else -1.0                          # strana prema obali
for a_, b_ in (((-L / 2, -W / 2), (L / 2, -W / 2)), ((-L / 2, W / 2), (L / 2, W / 2)),
               ((-L / 2, -W / 2), (-L / 2, W / 2)), ((L / 2, -W / 2), (L / 2, W / 2))):
    ograda(T, ang, a_, b_, z, GRED)
# krov na stubovima i zatvoreni dio s kuhinjom
for s in (-9.5, -5.7, -1.9, 1.9, 5.7, 9.5):
    for t in (-4.7, 4.7): kut(T, ang, s, t, z, 0.18, 0.18, 2.8, BIJELO)
hs, ht = 10.2, 5.4
for i, t in enumerate((-ht / 2, ht / 2)):                 # krov na dvije blage vode
    z_rub, z_sljeme = z + 2.8, z + 3.55
    a, b = T(-hs, t * 2 * 0.98), T(hs, t * 2 * 0.98); c, d_ = T(hs, 0), T(-hs, 0)
    obje_strane(m, [(a.x, a.y, z_rub), (b.x, b.y, z_rub), (c.x, c.y, z_sljeme), (d_.x, d_.y, z_sljeme)], KROV if i else KROV_T)
kut(T, ang, 6.4, 0, z, 5.4, 6.4, 2.75, BIJELO)
for t in (-3.25, 3.25):
    for s in (4.8, 6.4, 8.0):
        kut(T, ang, s, t, z + 1.0, 1.1, 0.08, 1.2, STAKLO)
for t in (-1.7, 0.2, 2.1): kut(T, ang, 3.65, t, z + 1.0, 0.08, 1.2, 1.2, STAKLO)
for s in (-8.0, -4.4, -0.8):
    for t in (-3.0, 0.0, 3.0): sto(T, ang, s, t, z)
n_ = v * istok
q = T(-2.0, istok * (ht + 0.05))
kut(T, ang, -2.0, istok * ht, z + 2.5, 8.4, 0.1, 0.8, CRVENA)
tekst(col, 'Natpis splav', 'SPLAV NA SANI', (q.x + n_.x * 0.12, q.y + n_.y * 0.12, z + 2.9), n_, 0.62, 8.0, tuple(BIJELO), 1.5)
# mostić do obale
a = T(-6.0, istok * W / 2)
b = a + v * istok * 1.0
while zt(b.x, b.y) < z - 0.1 and (b - a).length < 25: b = b + v * istok * 0.5
b = b + v * istok * 1.0
d = b - a; br = int(d.length / 0.5) + 1; sir = u * 0.8
for i in range(br):
    p0, p1 = a + d * (i / br), a + d * ((i + 0.88) / br)
    z0_, z1_ = z + (zt(b.x, b.y) + 0.15 - z) * i / br, z + (zt(b.x, b.y) + 0.15 - z) * (i + 1) / br
    obje_strane(m, [(p0.x - sir.x, p0.y - sir.y, z0_), (p0.x + sir.x, p0.y + sir.y, z0_),
                    (p1.x + sir.x, p1.y + sir.y, z1_), (p1.x - sir.x, p1.y - sir.y, z1_)], DRVO[i % 3])
for s_ in (-1, 1):
    greda(m, (a.x + sir.x * s_, a.y + sir.y * s_, z + 0.95), (b.x + sir.x * s_, b.y + sir.y * s_, zt(b.x, b.y) + 1.1), 0.08, GRED)
# manji splav sjeverno
T, u, v, ang = okvir_((-21.0, 342.0), (0.42, 0.91))
z = VODA + 0.5
for i in range(4):
    kut(T, ang, -3.0 + i * 2.0, 0, VODA - 0.35, 1.5, 4.2, 0.5, BURE)
paluba(T, ang, 9.0, 5.0, z)
kut(T, ang, 0.5, 0, z, 6.0, 3.8, 2.4, KREM); kut(T, ang, 0.5, 0, z + 2.4, 6.8, 4.6, 0.18, KROV)
for s in (-1.5, 0.5, 2.5):
    for t in (-1.93, 1.93): kut(T, ang, s, t, z + 0.9, 1.0, 0.07, 1.0, STAKLO)

m.objekat(col, kit.mat_atribut('Na Sani · boje', 0.75))
log('na Sani: terasa Palazzo, splav i manji splav')
