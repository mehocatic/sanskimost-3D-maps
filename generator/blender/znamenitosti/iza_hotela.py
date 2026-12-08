# Faza znamenitosti (generator): zgrade iza Hotel Centra i Kina Sana po Google Street Viewu: stari sivi
# stambeni blok s narandžastim poljima, crveni blok, šljunčani parking s drvenim i zidanim garažama.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import krov_nad
from zajedno import log

col = kolekcija('Iza Hotela Centar'); m = kit.Mreza('Iza hotela')
rnd = random.Random(1971)
BIJELO = boja('#e6e4de'); STAKLO = boja('#46535e'); TAMNO = boja('#33302e'); SOKL = boja('#7f786d')
CIGLA = boja('#a4654c')

def prozor(ploha, s, sir, za, zb, staklo=STAKLO, roleta=None, okvir=BIJELO):
    ploha(s - sir / 2 - 0.08, s + sir / 2 + 0.08, za - 0.08, zb + 0.08, okvir, 0.05)
    ploha(s - sir / 2, s + sir / 2, za, zb, staklo, 0.07)
    ploha(s - 0.03, s + 0.03, za, zb, okvir, 0.09)
    if roleta: ploha(s - sir / 2, s + sir / 2, zb - (zb - za) * roleta[0], zb, roleta[1], 0.1)

def krov_bloka(P, z, rgb, i_duga, bok):
    """niski dvovodni limeni krov s dimnjacima; i_duga je duža stranica"""
    a, b = P[i_duga], P[(i_duga + 1) % len(P)]; u = (b - a).normalized(); v = Vector((-u.y, u.x))
    uu = [p.dot(u) for p in P]; vv = [p.dot(v) for p in P]
    c = u * (min(uu) + max(uu)) / 2 + v * (min(vv) + max(vv)) / 2
    duz, sir = max(uu) - min(uu), max(vv) - min(vv)
    krov_nad(m, (c.x, -c.y), math.degrees(math.atan2(u.y, u.x)), duz, sir, z, 1.3, rgb, zabat=bok, pre=0.35)
    ang = math.atan2(u.y, u.x)
    for j in range(6):
        q = c + u * (-duz / 2 + (j + 0.5) * duz / 6) + v * rnd.uniform(-1.2, 1.2)
        m.kutija(q.x, q.y, z + 0.5, 0.6, 0.5, 1.5, ang, boja('#9a8c80'))

# ============================================ stari sivi blok (w959149487) ===============================
SIVA = boja('#b9ae97'); SIVA_B = boja('#a49a88'); NAR = boja('#c8852e'); ZUCKA = boja('#c6c795')
P = tlocrt('w959149487'); z0 = min(zt(p.x, p.y) for p in P); H = 10.0
ocisti_zelenilo(lambda t: unutra(uvuci(P, -2.0), t))
duge = [i for i in range(len(P)) if (P[(i + 1) % len(P)] - P[i]).length > 20]
jug = max(duge, key=lambda i: normala(P, i).dot(Vector((0.6, -0.8))))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 1.0, SOKL)
    ploha(0, L, 1.0, H, SIVA if i == jug else SIVA_B)
    blok(L / 2, H, L + 0.5, 0.35, 0.28, boja('#8d857a'), 0.0)
    if L > 20:
        for j in range(8):                                                    # podrumski prozori
            ploha(L * (j + 0.5) / 8 - 0.5, L * (j + 0.5) / 8 + 0.5, 0.3, 0.75, TAMNO, 0.04)
        for f in range(3):
            z = 1.0 + f * 3.0
            if i == jug: ploha(0, L, z + 0.68, z + 0.82, boja('#8f8576'), 0.04)
            for j in range(9):
                s = L * (j + 0.5) / 9
                if i == jug and (j + 2 * f) % 7 == 2:                          # narandžasta polja
                    ploha(s - 1.15, s + 0.15, z + 0.85, z + 2.2, NAR, 0.05); prozor(ploha, s + 0.8, 0.9, z + 0.9, z + 2.2)
                    continue
                staklo = boja('#3f64a8') if (j * 3 + f) % 11 == 4 else STAKLO
                rol = (rnd.uniform(0.6, 1.0), boja('#a9a8a6')) if rnd.random() < 0.3 else None
                prozor(ploha, s, 2.1 if i == jug else 1.2, z + 0.9, z + 2.2, staklo, rol)
        if i == jug:                                                          # veš na prvom spratu
            greda(m, tacka(0.6, 1.75, 0.55), tacka(L * 0.52, 1.75, 0.55), 0.04, TAMNO)
            boje = [boja(h) for h in ('#c8423a', '#3d6fb0', '#e8e6e0', '#2f2f35', '#d6b04a', '#8aa7c9')]
            s = 1.0
            while s < L * 0.5:
                sir = rnd.uniform(0.35, 0.75)
                obje_strane(m, [tacka(s, 1.72, 0.55), tacka(s + sir, 1.72, 0.55), tacka(s + sir, 0.85, 0.55),
                                tacka(s, 0.85, 0.55)], boje[rnd.randrange(len(boje))])
                s += sir + rnd.uniform(0.12, 0.5)
        else:                                                                 # otpala žbuka na sjevernoj strani
            for s, z, w, h in ((0.5, 6.8, 4.0, 2.6), (L * 0.36, 3.6, 2.2, 1.6), (L - 4.5, 1.2, 3.6, 2.8)):
                ploha(s, s + w, z, z + h, CIGLA, 0.02)
    else:                                                                     # zabati: cigla i blijeda žbuka
        ploha(0, L, 7.0, H, CIGLA, 0.03); ploha(0, L * 0.34, 1.0, 7.0, CIGLA, 0.03)
        ploha(L * 0.34, L * 0.78, 3.9, 7.0, ZUCKA, 0.04)
        for f in range(3): prozor(ploha, L * 0.56, 1.1, 1.9 + f * 3.0, 3.2 + f * 3.0)
krov_bloka(P, z0 + H + 0.2, boja('#a9a8a3'), jug, SIVA_B)

# ============================================ crveni blok (w959149488) ===================================
CRV = boja('#c57a69'); CRV_B = boja('#b86f5e'); OTPALO = boja('#c9a08c')
P = tlocrt('w959149488'); z0 = min(zt(p.x, p.y) for p in P); H = 10.0
ocisti_zelenilo(lambda t: unutra(uvuci(P, -2.0), t))
duge = [i for i in range(len(P)) if (P[(i + 1) % len(P)] - P[i]).length > 20]
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 0.9, SOKL)
    ploha(0, L, 0.9, H, CRV if L > 20 else CRV_B)
    blok(L / 2, H, L + 0.5, 0.35, 0.28, boja('#8c5f52'), 0.0)
    if L > 20:
        for f in range(3):
            z = 1.0 + f * 3.0
            for j in range(8):
                s = L * (j + 0.5) / 8
                rol = (rnd.uniform(0.4, 1.0), boja('#b5b3ae')) if rnd.random() < 0.35 else None
                prozor(ploha, s, 2.0 if j % 3 else 1.1, z + 0.9, z + 2.25, STAKLO, rol)
                if rnd.random() < 0.18:
                    blok(s + 1.3, z + 0.7, 0.8, 0.3, 0.55, boja('#d8d8d4'), 0.05)   # klima
    else:
        for s, z, w, h in ((0.3, 7.2, 3.5, 2.5), (L - 3.0, 1.0, 2.6, 3.4), (L * 0.3, 4.4, 1.6, 1.4)):
            ploha(s, s + w, z, z + h, OTPALO, 0.02)
        for f in range(3): prozor(ploha, L * 0.62, 0.9, 1.9 + f * 3.0, 3.2 + f * 3.0)
        blok(L * 0.15, 1.0, 0.16, 0.16, H - 1.0, boja('#6f6a66'), 0.05)
krov_bloka(P, z0 + H + 0.2, boja('#c3c1bb'), duge[0], CRV_B)

# ============================================ šljunčani parking među blokovima ===========================
def red_auta(a, b, popuna=0.8, razmak=2.8):
    a, b = B(a), B(b); L = (b - a).length; u = (b - a) / L; ang = math.atan2(u.y, u.x) + math.pi / 2
    s = razmak / 2
    while s < L:
        if rnd.random() < popuna:
            p = a + u * s; auto(m, p, ang, zt(p.x, p.y) + 0.1, AUTA[rnd.randrange(len(AUTA))])
        s += razmak

podloga(m, [(-263.0, 101.5), (-242.0, 84.5), (-228.5, 99.0), (-248.5, 116.0)], boja('#b6ae9d'), 0.08)
red_auta((-259.5, 102.5), (-250.0, 113.0))
red_auta((-240.5, 88.5), (-233.0, 97.5), 0.7)
for p in ((-244.5, 112.0), (-239.5, 108.0), (-234.5, 104.0)):                 # stupići uz travnjak
    q = B(p); z = zt(q.x, q.y)
    greda(m, (q.x, q.y, z), (q.x, q.y, z + 0.85), 0.09, BIJELO)
    greda(m, (q.x, q.y, z + 0.65), (q.x, q.y, z + 0.85), 0.11, boja('#c0392f'))

# betonska kućica kraj zapadnog zabata i drveni stub s vodovima
q = B((-250.5, 120.0)); z = zt(q.x, q.y); ang = math.radians(39)
m.kutija(q.x, q.y, z, 3.6, 2.8, 2.6, ang, boja('#8f8577'))
m.kutija(q.x, q.y, z + 2.6, 4.0, 3.2, 0.18, ang, boja('#6f685d'))
q = B((-251.8, 122.8)); z = zt(q.x, q.y)
greda(m, (q.x, q.y, z), (q.x, q.y, z + 8.5), 0.26, boja('#6b4a30'))

# ============================================ drvene garaže na kraju parkinga (ms_-235_83) ===============
DASKA = boja('#6e4a33'); DASKA_T = boja('#55382a')
P = tlocrt([(-241.8, 85.0), (-231.6, 96.0), (-227.4, 92.2), (-237.6, 81.2)])
z0 = min(zt(p.x, p.y) for p in P)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.4, 2.5, DASKA)
    s = 0.25
    while s < L: ploha(s - 0.025, s + 0.025, 0.0, 2.5, DASKA_T, 0.03); s += 0.45
    if L > 8:
        for j in range(4):
            s = L * (j + 0.5) / 4; ploha(s - 1.35, s + 1.35, 0.0, 0.07, DASKA_T, 0.05)
            for d in (-1.35, 0.0, 1.35): ploha(s + d - 0.05, s + d + 0.05, 0.0, 2.15, DASKA_T, 0.05)
ploha_krova(m, P, z0 + 2.55, boja('#7a6a5c'))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0); blok(L / 2, 2.5, L + 0.3, 0.2, 0.14, DASKA_T, 0.0)

# ============================================ zidane garaže s crvenim vratima (ms_-202_106) ==============
P = tlocrt('ms_-202_106'); z0 = min(zt(p.x, p.y) for p in P)
prema = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((-0.35, -0.94))))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.5, 2.9, CIGLA)
    if i == prema:
        for t in (0.27, 0.73):
            s = t * L; ploha(s - 1.35, s + 1.35, 0.0, 2.35, boja('#d8d2c4'), 0.04); ploha(s - 1.22, s + 1.22, 0.0, 2.25, boja('#a8342c'), 0.06)
            ploha(s - 0.03, s + 0.03, 0.0, 2.25, boja('#6e221d'), 0.08)
c = sum(P, Vector((0.0, 0.0))) / len(P)
u_ = (P[(prema + 1) % len(P)] - P[prema]).normalized()
duz = (P[(prema + 1) % len(P)] - P[prema]).length
sir = (P[(prema + 2) % len(P)] - P[(prema + 1) % len(P)]).length
krov_nad(m, (c.x, -c.y), math.degrees(math.atan2(u_.y, u_.x)), duz, sir, z0 + 2.9, 1.2, boja('#8e4a3a'), pre=0.35)

# ============================================ bijela kuća s tamnim krovom (w959149489) ===================
BIJELA = boja('#eceae3'); KAMEN = boja('#8d8474'); KROV_T = boja('#3c3b40')
P = tlocrt('w959149489'); z0 = min(zt(p.x, p.y) for p in P)
prema = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((-0.7, -0.7))))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.6, 3.0, KAMEN); ploha(0, L, 3.0, 6.0, BIJELA)
    for t in (0.26, 0.74):
        prozor(ploha, t * L, 1.4, 1.0, 2.3, okvir=boja('#4a4a4e'))
        prozor(ploha, t * L, 1.5, 3.9, 5.3, okvir=boja('#4a4a4e'))
    if i == prema:
        ploha(L * 0.5 - 0.7, L * 0.5 + 0.7, 0.0, 2.4, boja('#4a342a'), 0.06)
        blok(L * 0.5, 2.9, L * 0.55, 1.2, 0.16, BIJELA, 0.0)
        for j in range(10): blok(L * 0.5 - L * 0.27 + j * L * 0.06, 3.05, 0.05, 0.05, 0.9, KROV_T, 1.1)
        blok(L * 0.5, 3.95, L * 0.56, 0.1, 0.08, KROV_T, 1.07)
c = sum(P, Vector((0.0, 0.0))) / len(P)
u_ = (P[(prema + 1) % len(P)] - P[prema]).normalized()
duz = (P[(prema + 1) % len(P)] - P[prema]).length
sir = (P[(prema + 2) % len(P)] - P[(prema + 1) % len(P)]).length
krov_nad(m, (c.x, -c.y), math.degrees(math.atan2(u_.y, u_.x)), duz, sir, z0 + 6.0, 2.2, KROV_T, pre=0.65)
m.kutija(c.x + 1.2, c.y + 0.6, z0 + 6.8, 0.6, 0.6, 2.0, 0.7, KAMEN)

m.objekat(col, kit.mat_atribut('Iza hotela · boje', 0.85))
log('Iza hotela: dva bloka, garaže i bijela kuća')
