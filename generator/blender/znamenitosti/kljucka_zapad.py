# Faza znamenitosti (generator): zapadna strana Ključke, po Google Street Viewu: bež blok s radnjama
# (Ključka 6 i 8), stara kuća na broju 12, stambeni blok s haustorom (14), stara kuća s kamenim balkonom iz
# 1914. (16), bež trospratnica (18), Brijačnica Emil (20), ornamentirana ugaona kuća (26), kuća "Dejla" (28)
# i prizemne kuće nasuprot škole. Club Palazzo (10) ima svoj modul.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from kljucka_dijelovi import *
from zajedno import log

col = kolekcija('Ključka · zapad'); m = kit.Mreza('Ključka zapad'); rnd = random.Random(14)
GRANIT = boja('#9d9a95'); ROLETNA = boja('#cfd0cd'); ZELJEZO = boja('#3f4246')

# ============================================ bež blok, Ključka 6 i 8 ==================================
BEZ = boja('#c3a477'); BEZ_T = boja('#a8926f')
k = Kuca(m, col, [(-4.1, 221.7), (7.7, 243.2), (-1.3, 248.3), (-13.1, 226.7)], 12.6, BEZ, sokl=GRANIT, etaze=4)
k.pojas(0.45, 3.45, GRANIT, 0.03)
k.vrata(0.10, 1.1, 2.7, boja('#7c4a28'), boja('#8a5330'))
k.izlog(0.17, 0.28, 0.7, 3.0, BIJELO, polja=3)
k.izlog(0.34, 0.70, 0.7, 3.0, BIJELO, polja=5)
k.izlog(0.73, 0.88, 0.7, 3.0, BIJELO, polja=2)
k.vrata(0.935, 1.3, 2.9, BIJELO)
k.vijenac(3.45, 0.2, GRANIT, 0.25)
for f in range(3):
    z = 3.6 + f * 3.0
    k.pojas(z + 0.8, z + 2.35, BEZ_T, 0.03, 0.26, 0.34)                      # tamnija polja
    k.prozor(0.12, 1.1, z + 0.85, z + 2.3, precke=1)
    k.prozor(0.43, 2.2, z + 0.85, z + 2.3, roleta=(0.75, ROLETNA), precke=2)
    k.prozor(0.68, 1.0, z + 1.2, z + 2.2, precke=0)
    k.prozor(0.87, 2.4, z + 0.55, z + 2.35, roleta=(0.35, ROLETNA), precke=2)
    k.balkon(0.43, 2.3, z + 0.85, 0.28, BEZ_T, ZELJEZO)
for t, z in ((0.56, 9.0), (0.19, 6.1)): k.klima(t, z)
k.ravni(boja('#6f6a64'), 0.7, boja('#4c4440'))
k.plocnik()

# ============================================ stara kuća na broju 12 ====================================
ZUCKASTA = boja('#d9bd7e'); BJELKASTA = boja('#d8d2c0'); KAMEN = boja('#9c9486')
k = Kuca(m, col, 'w1080811907', 6.8, ZUCKASTA, bok=boja('#c9b184'), sokl=KAMEN)
k.pojas(0.45, 3.35, BJELKASTA, 0.03)
for j in range(7): k.pojas(3.95 + j * 0.36, 3.99 + j * 0.36, boja('#bfa365'), 0.05)
for t in (0.19, 0.79):
    k.pojas(3.75, 6.05, BJELKASTA, 0.06, t - 0.12, t + 0.12)
    k.prozor(t, 1.35, 3.95, 5.85, BIJELO, precke=1)
k.pojas(4.6, 5.95, BJELKASTA, 0.06, 0.45, 0.58)
k.klima(0.47, 5.0)
for t in (0.2, 0.8):
    k.izlog(t - 0.1, t + 0.1, 0.8, 2.75, BIJELO, boja('#3b362f'), polja=1, gore=0.4)
    k.pojas(1.0, 1.9, boja('#d9c27a'), 0.13, t - 0.085, t + 0.085)
k.blok(0.2 * k.L, 1.9, 0.75, 0.06, 0.95, BIJELO, 0.2); k.blok(0.2 * k.L, 2.15, 0.42, 0.04, 0.5, boja('#2346a0'), 0.27)
k.blok(0.8 * k.L, 1.95, 0.7, 0.06, 0.85, boja('#173a8c'), 0.2); k.blok(0.8 * k.L, 2.15, 0.28, 0.04, 0.45, boja('#e8c32a'), 0.27)
k.vrata(0.52, 1.6, 2.75, BIJELO)
k.natpis(0.52, 3.05, 'FITNES FORMA', 0.28, 2.2, boja('#b52a2a'), boja('#2b2826'))
k.vijenac(3.35, 0.18, boja('#c9ad70'), 0.16)
k.vijenac(6.55, 0.28, BJELKASTA, 0.24)
k.dvovodni(1.8, CRIJEP_T)
k.oluk(0.99)
q = Vector(k.tacka(k.L * 0.5, 0, -6.0)[:2])                                  # uski sivi dograđeni dio iza
ang = math.atan2(k.u.y, k.u.x)
m.kutija(q.x, q.y, k.z0 + 6.0, 2.6, 2.4, 3.2, ang, boja('#8f8c86'))
krov_nad(m, (q.x, -q.y), math.degrees(ang), 2.6, 2.4, k.z0 + 9.2, 0.7, CRIJEP_T, zabat=boja('#8f8c86'), pre=0.2)
f_ = q + k.n * 1.22
m.kutija(f_.x, f_.y, k.z0 + 7.7, 0.7, 0.06, 1.0, ang, STAKLO)
k.plocnik()

# ============================================ stambeni blok s haustorom (14) ============================
BLOK = boja('#c9a875')
k = Kuca(m, col, 'w1080811908', 12.4, BLOK, sokl=GRANIT, etaze=4)
k.pojas(0.45, 3.35, GRANIT, 0.03)
k.izlog(0.02, 0.66, 0.75, 3.0, boja('#d9d6cf'), polja=8)
k.vrata(0.22, 1.2, 2.7, boja('#d9d6cf'))
k.pojas(0.05, 3.0, boja('#262320'), 0.09, 0.74, 0.97)                          # haustor
for t in (0.74, 0.97): k.blok(t * k.L, 0.0, 0.18, 0.12, 3.05, GRANIT, 0.06)
for j in range(7): k.blok((0.745 + j * 0.011) * k.L, 0.1, 0.04, 0.05, 2.5, ZELJEZO, 0.14)
k.natpis(0.855, 2.78, '14', 0.3, 1.0, BIJELO, boja('#6e675c'))
k.vijenac(3.3, 0.22, GRANIT, 0.3)
for f in range(3):
    z = 3.55 + f * 2.95
    k.pojas(z + 0.15, z + 2.6, boja('#e3dccc'), 0.04, 0.06, 0.40)              # uvučena lođa
    k.prozor(0.30, 1.2, z + 0.3, z + 2.25, precke=1)
    k.balkon(0.23, k.L * 0.36, z + 0.1, 0.95, boja('#c19f6c'), BLOK, puna=True)
    k.prozor(0.62, 2.7, z + 0.85, z + 2.35, roleta=(0.65, ROLETNA), precke=2)
    k.prozor(0.9, 1.5, z + 0.85, z + 2.35, roleta=(0.5, ROLETNA), precke=1)
k.oluk(0.99)
k.ravni(boja('#716b64'), 0.7, boja('#4c4440'))
k.plocnik()

# ============================================ stara kuća s kamenim balkonom (16) ========================
STARA = boja('#cfb274'); OLJUSTENO = boja('#a58a66')
k = Kuca(m, col, 'w1564244786', 7.2, STARA, bok=boja('#bfa57c'), sokl=KAMEN)
k.pojas(0.45, 3.35, boja('#d6d0c2'), 0.03)
for j in range(5): k.pojas(0.75 + j * 0.55, 0.79 + j * 0.55, boja('#b5ad9c'), 0.05)
for t in (0.2, 0.82):
    k.izlog(t - 0.11, t + 0.11, 0.55, 2.9, boja('#4a403a'), boja('#cfccc2'), polja=1, gore=0.65)
k.natpis(0.2, 2.6, 'KIN ZID', 0.3, 1.6, BIJELO, boja('#6a2c2a'))
k.vrata(0.54, 1.5, 2.75, boja('#6d655c'), boja('#c9c6bc'))
for t in (0.2, 0.54, 0.84):
    k.pojas(3.9, 6.05, boja('#d8d0bc'), 0.06, t - 0.1, t + 0.1)
    k.prozor(t, 1.1, 4.1, 5.85, boja('#bfb7a4'), boja('#40464a'), precke=1)
k.balkon(0.57, k.L * 0.4, 3.85, 1.0, boja('#a59d8c'), boja('#b8b0a0'), stubici=0.34)
for t in (0.46, 0.68): k.blok(t * k.L, 3.05, 0.35, 0.55, 0.6, boja('#a59d8c'), 0.0)      # konzole
k.natpis(0.57, 3.2, '1914', 0.34, 1.4, boja('#8a7f68'))
for od, z, s_, v_ in ((0.02, 6.2, 0.12, 0.6), (0.62, 2.9, 0.1, 0.45), (0.38, 0.5, 0.07, 0.7)):
    k.pojas(z, z + v_, OLJUSTENO, 0.08, od, od + s_)                             # otpala žbuka
k.vijenac(6.8, 0.3, boja('#d8d0bc'), 0.25)
k.blok(0.54 * k.L, 7.1, 2.0, 0.35, 0.95, STARA, -0.25)                           # atika iznad sredine
k.blok(0.54 * k.L, 8.05, 2.3, 0.45, 0.18, boja('#d8d0bc'), -0.3)
k.dvovodni(1.4, CRIJEP_T, pre=0.2)
k.plocnik()

# ============================================ bež trospratnica (18) =====================================
BEZ3 = boja('#c4a582'); ROZE = boja('#dcb1a0'); KAPAK = boja('#7a5b48')
k = Kuca(m, col, 'w1564244787', 9.5, BEZ3, sokl=boja('#8d7a6c'), etaze=3)
k.pojas(0.45, 3.1, ROZE, 0.03)
k.izlog(0.06, 0.34, 0.6, 2.75, BIJELO, polja=3)
k.vrata(0.46, 0.9, 2.7, boja('#7a3a34'))
k.izlog(0.60, 0.94, 0.4, 2.8, boja('#8a4038'), polja=3)
for f in (0, 1):
    z = 3.35 + f * 2.95
    for t, w in ((0.24, 0.95), (0.72, 1.9)):
        k.prozor(t, w, z + 0.7, z + 2.2, boja('#b39a80'), roleta=(0.55, KAPAK), precke=1 if w > 1 else 0)
k.oluk(0.015, boja('#4a4038'))
k.ravni(boja('#615a55'), 0.75, boja('#3e3835'))
k.plocnik()

# ============================================ Brijačnica Emil (20) ======================================
OKER = boja('#c2a77c'); TEGET = boja('#2f3044'); VINO = boja('#8c2f36')
k = Kuca(m, col, 'w1564244788', 6.6, OKER, sokl=TEGET)
k.pojas(0.45, 3.3, TEGET, 0.03)
k.izlog(0.12, 0.66, 0.75, 2.85, BIJELO, boja('#6d3038'), polja=4, gore=0.5)
k.vrata(0.8, 1.05, 2.6, BIJELO, boja('#5a4c52'))
k.natpis(0.38, 1.85, 'BRIJAČNICA', 0.26, 2.6, BIJELO, ime='Emil 1')
k.natpis(0.38, 1.35, 'EMIL', 0.46, 2.0, BIJELO, ime='Emil 2')
k.pojas(3.9, 5.65, boja('#a99274'), 0.04, 0.38, 0.80)
k.prozor(0.59, 1.35, 4.1, 5.45, BIJELO, precke=0)
k.blok(0.04 * k.L, 3.35, 0.12, 0.7, 0.75, boja('#e8e6e0'), 0.0)                   # okrugli znak uz ugao
k.ravni(boja('#5d5752'), 0.8, boja('#352f2d'))
k.plocnik()

# ============================================ ornamentirana ugaona kuća (26) ============================
KREM = boja('#c9bb99'); UKRAS = boja('#ddd2b6'); SJENA = boja('#a0937a')
k = Kuca(m, col, 'w1564244789', 7.6, KREM, bok=boja('#c2b391'), sokl=KAMEN)
for j in range(9):                                                              # grubo kamenje u podnožju
    k.pojas(0.45, 0.95, KAMEN if j % 2 else boja('#b0a999'), 0.08, j / 9, (j + 0.93) / 9)
for t in (0.02, 0.30, 0.62, 0.98):                                               # pilastri
    k.blok(t * k.L, 0.9, 0.38, 0.14, 6.2, UKRAS, 0.0)
for t in (0.16, 0.46, 0.80):
    k.pojas(4.15, 6.35, UKRAS, 0.06, t - 0.075, t + 0.075)
    k.prozor(t, 1.05, 4.35, 6.1, SJENA, boja('#47423c'), precke=1)
    k.blok(t * k.L, 6.35, k.L * 0.17, 0.2, 0.22, UKRAS, 0.0)
    k.blok(t * k.L, 3.95, k.L * 0.16, 0.18, 0.12, UKRAS, 0.0)
k.vrata(0.16, 1.1, 2.8, BIJELO, boja('#8d8f8a'))
k.vrata(0.46, 1.5, 2.9, SJENA, boja('#8a6a45'))
k.izlog(0.72, 0.9, 1.0, 2.85, SJENA, boja('#554a40'), polja=2, gore=0.5)
k.natpis(0.81, 3.2, 'MUZIKA', 0.34, 2.6, boja('#7a2d22'), BIJELO)
k.blok(0.56 * k.L, 1.5, 0.45, 0.12, 0.45, boja('#c9972c'), 0.08)                  # poštanski sandučić
k.vijenac(3.45, 0.25, UKRAS, 0.2)
k.vijenac(7.2, 0.4, UKRAS, 0.35)
k.cetverovodni(1.6, CRIJEP_T, pre=0.3)
k.plocnik()

# ============================================ kuća "Dejla" (28) =========================================
SIVOKREM = boja('#c8bfa9'); CRVENA_V = boja('#8c2f33')
k = Kuca(m, col, 'w1564244790', 7.0, SIVOKREM, bok=boja('#bfb6a0'))
for t in (0.2, 0.72):
    k.prozor(t, 1.4, 4.4, 5.9, boja('#a79e88'), boja('#2f3438'), precke=2)
    k.blok(t * k.L, 4.2, 1.8, 0.2, 0.12, boja('#b3ab97'), 0.0)
for j in range(6): k.pojas(0.5 + j * 0.5, 0.53 + j * 0.5, boja('#a89f8a'), 0.05, 0.86, 1.0)
k.pojas(0.1, 3.0, boja('#4a4440'), 0.07, 0.55, 0.85)
k.pojas(0.1, 2.25, CRVENA_V, 0.1, 0.56, 0.84)                                      # crvena garažna vrata
k.izlog(0.565, 0.835, 2.35, 2.9, boja('#4a4440'), boja('#59666e'), polja=3, gore=0)
for t in (0.66, 0.75): k.pojas(0.1, 2.25, boja('#5c2024'), 0.12, t - 0.003, t + 0.003)
k.natpis(0.34, 2.9, 'DEJLA', 0.55, 3.0, boja('#6a6f78'), boja('#dbd6c6'), ime='Dejla 1')
k.natpis(0.34, 2.15, 'TRGOVINA I UGOSTITELJSTVO', 0.2, 3.0, boja('#6a6f78'), boja('#dbd6c6'), ime='Dejla 2')
k.prozor(0.12, 1.4, 1.1, 2.55, boja('#a79e88'), boja('#4a3f3a'), precke=1)
k.vijenac(6.75, 0.2, boja('#a79e88'), 0.25)
k.dvovodni(1.8, CRIJEP_T)
k.plocnik()

# ============================================ prizemne kuće nasuprot škole ==============================
def prizemnica(tlo, zid, krov, H=3.4, ograda=True, vrata=0.7):
    k = Kuca(m, col, tlo, H, zid, etaze=1)
    k.prozor(0.22, 1.3, 1.1, 2.4, boja('#6a4332'), roleta=(0.4, boja('#7a4c36')), precke=1)
    k.prozor(0.50, 1.3, 1.1, 2.4, boja('#6a4332'), roleta=(0.4, boja('#7a4c36')), precke=1)
    k.vrata(vrata + 0.12, 1.0, 2.3, boja('#5a3426'), boja('#4a2a1e'))
    k.klima(0.37, 2.4)
    k.cetverovodni(2.0, krov, pre=0.55)
    k.dimnjak(0.5, 4.0, 2.4, boja('#a9a59c'))
    if ograda:                                          # niska metalna ograda i grmovi u predbašti
        a, b = Vector(k.tacka(0.0, 0, 2.2)[:2]), Vector(k.tacka(k.L, 0, 2.2)[:2])
        br = int((b - a).length / 0.4)
        for j in range(br + 1):
            p = a.lerp(b, j / br); z = zt(p.x, p.y)
            greda(m, (p.x, p.y, z), (p.x, p.y, z + 1.05), 0.05, ZELJEZO)
        for h in (0.25, 0.95): greda(m, (a.x, a.y, zt(a.x, a.y) + h), (b.x, b.y, zt(b.x, b.y) + h), 0.07, ZELJEZO)
        for t in (0.12, 0.36, 0.62):
            p = Vector(k.tacka(t * k.L, 0, 1.2)[:2]); z = zt(p.x, p.y)
            m.kutija(p.x, p.y, z, 1.1, 1.0, 0.9, rnd.random(), boja('#4c7a38'))
            m.kutija(p.x, p.y, z + 0.8, 0.75, 0.7, 0.45, rnd.random(), boja('#5f8f45'))
    k.plocnik(od_ose=3.5)
    return k

prizemnica('w813973198', boja('#e6d3a2'), CRIJEP)
prizemnica('w813973199', boja('#dcdad2'), boja('#93503f'))
k = Kuca(m, col, 'w1080917707', 5.8, boja('#dfd8c8'))
for t in (0.2, 0.5, 0.8): k.prozor(t, 1.2, 3.6, 4.9, boja('#6a4332'))
k.izlog(0.1, 0.55, 0.6, 2.6, boja('#6a4332'), polja=4, gore=0.5)
k.vrata(0.75, 1.1, 2.4, boja('#6a4332'))
k.natpis(0.35, 3.0, 'DANICOM NAMJEŠTAJ PO MJERI', 0.28, 5.5, BIJELO, boja('#2d4f86'), ime='Danicom')
k.dvovodni(2.4, CRIJEP_T)
k.plocnik()

m.objekat(col, kit.mat_atribut('Ključka zapad · boje', 0.8))
log('Ključka zapad: od broja 6 do kuća nasuprot škole')
