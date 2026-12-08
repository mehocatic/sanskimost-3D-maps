# Faza znamenitosti (generator): žuta zgrada na Trgu ljiljana (ZiraatBank, w1080811874), po Google
# Street Viewu (avgust 2024).
# - široko okruglo pročelje: tri reda prozora u žutoj rešetki (dva zbijena, pa široki žuti pojas i gornji red)
# - crveni pojas s bijelim logom i natpisom ZiraatBank, ispod crni izlozi s vratima, bankomatom i bijelim soklom
# - plitka rebrasta kupola od sivosmeđeg lima s antenama
# - zaobljen popločan plato s dvije žardinjere gustog grmlja i parkiranim autima
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('ZiraatBank')
m = kit.Mreza('ZiraatBank')

ZUTA = boja('#e8b51c'); ZUTA_T = boja('#c99a12'); STAKLO = boja('#3d4c55'); CRVENA = boja('#c8161e')
BIJELO = boja('#efeee8'); SOKL = boja('#d9d7d0'); KUPOLA = boja('#8d857e'); KUPOLA_T = boja('#7a736d'); REBRO = boja('#524d49'); CRNO = boja('#1c1d1f')

C = B((22.3, 222.4)); R, N = 7.7, 36
def krug(r, z, i):
    a = 2 * math.pi * i / N
    return (C.x + r * math.cos(a), C.y + r * math.sin(a), z)
z0 = min(zt(*krug(R, 0, i)[:2]) for i in range(N))
DRUM = [Vector(krug(R, 0, i)[:2]) for i in range(N)]
STRAGA = smjer_ccw([B(p) for p in ((28.3, 228.0), (18.7, 231.8), (16.8, 227.0), (28.0, 217.0), (30.8, 216.8))])
VRH = 9.8                                                    # vijenac ispod kupole
SOKL_H, IZLOG, POJAS = 0.7, 2.65, 3.95                       # sokl, vrh izloga, vrh crvenog pojasa
PROZORI = ((4.4, 5.65), (5.8, 7.05), (8.25, 9.45))           # tri reda prozora
ZUTI = ((POJAS, 4.4), (5.65, 5.8), (7.05, 8.25), (9.45, VRH))

for oblik in (DRUM, STRAGA):
    for i in range(len(oblik)):
        L, u, n, blok, ploha, tacka = lice(oblik, m, i, z0)
        ploha(0, L, -0.5, SOKL_H, BIJELO, 0.02)
        ploha(0, L, SOKL_H, IZLOG, STAKLO)
        blok(0.05, SOKL_H, 0.1, 0.08, IZLOG - SOKL_H, CRNO)    # crni okviri izloga
        blok(L / 2, IZLOG - 0.5, L, 0.07, 0.08, CRNO)
        ploha(0, L, IZLOG, POJAS, CRVENA, 0.14)
        for za, zb in PROZORI: ploha(0, L, za, zb, STAKLO, 0.02)
        for za, zb in ZUTI: blok(L / 2, za, L + 0.05, 0.15, zb - za, ZUTA)
        br = max(1, round(L / 1.35))
        for j in range(br + 1):
            blok(L * j / br, POJAS, 0.13, 0.1, VRH - POJAS, ZUTA if j % 2 else ZUTA_T)
ploha_krova(m, STRAGA, z0 + VRH + 0.2, boja('#787c80'))

# plitka kupola: prstenovi od vijenca prema vrhu, rebra po meridijanima
prsteni = [(R + 0.25, VRH), (R * 0.82, VRH + 0.75), (R * 0.54, VRH + 1.3), (R * 0.26, VRH + 1.65), (0.35, VRH + 1.8)]
for (r0, h0), (r1, h1) in zip(prsteni, prsteni[1:]):
    for i in range(N):
        obje_strane(m, [krug(r0, z0 + h0, i), krug(r0, z0 + h0, i + 1), krug(r1, z0 + h1, i + 1), krug(r1, z0 + h1, i)],
                    KUPOLA if i % 2 else KUPOLA_T)
    for i in range(0, N, 3): greda(m, krug(r0, z0 + h0 + 0.05, i), krug(r1, z0 + h1 + 0.05, i), 0.13, REBRO)
for i in range(N): greda(m, krug(R + 0.25, z0 + VRH + 0.05, i), krug(R + 0.25, z0 + VRH + 0.05, i + 1), 0.16, REBRO)
obje_strane(m, [krug(0.35, z0 + VRH + 1.8, i) for i in range(N)], REBRO)
for dx, h in ((-0.9, 1.1), (0.2, 0.7), (1.0, 1.3)):           # antene na tjemenu
    m.kutija(C.x + dx, C.y + dx * 0.4, z0 + VRH + 1.5, 0.07, 0.07, h + 0.3, 0.0, REBRO)

# natpisi i logo (klas) na crvenom pojasu: prema kružnom toku, prema Ključkoj i prema istoku
for kut in (125.0, 180.0, 70.0):
    a = math.radians(kut); n = Vector((math.cos(a), math.sin(a))); t = Vector((-n.y, n.x))   # t: desno za posmatrača
    q = C + n * (R + 0.27)
    tekst(col, 'Natpis ZiraatBank %d' % int(kut), 'ZiraatBank', (q.x + t.x * 0.45, q.y + t.y * 0.45, z0 + 3.3), n, 0.82, 4.0, tuple(BIJELO), 1.5)
    k0 = q - t * 2.1 + n * 0.02
    greda(m, (k0.x, k0.y, z0 + 2.85), (k0.x, k0.y, z0 + 3.8), 0.09, BIJELO)
    for h in (3.05, 3.3, 3.55):
        for st in (-1, 1):
            vrh = k0 + t * (0.28 * st)
            greda(m, (k0.x, k0.y, z0 + h), (vrh.x, vrh.y, z0 + h + 0.22), 0.13, BIJELO)

# ulazna vrata u sredini pročelja i crveni bankomat desno od njih
for kut, sir, za, zb, rgb in ((125.0, 1.5, 0.05, 2.6, CRNO), (125.0, 0.62, 0.15, 2.45, STAKLO), (150.0, 1.1, 0.75, 2.55, CRVENA), (150.0, 0.55, 1.2, 1.8, BIJELO)):
    a = math.radians(kut); q = C + Vector((math.cos(a), math.sin(a))) * (R + (0.1 if sir > 1.0 else 0.16))
    m.kutija(q.x, q.y, z0 + za, 0.08, sir, zb - za, a, rgb)

# zaobljen popločan plato prema kružnom toku, asfaltni prilaz uz izlog, ivičnjak
PLATO = smjer_ccw([B(p) for p in ((13.2, 227.0), (11.6, 218.5), (13.2, 213.4), (17.0, 210.4), (23.0, 209.4), (28.5, 210.8),
                                  (31.5, 214.5), (31.0, 218.0), (24.0, 219.0))])
ocisti_zelenilo(lambda p: (p - C).length < R + 1.5 or unutra(PLATO, p))
ploha_po_terenu(m, PLATO, lambda p: zt(p.x, p.y) + 0.07, boja('#a08076'), 1.2)
for i in range(len(PLATO)):
    p, q = PLATO[i], PLATO[(i + 1) % len(PLATO)]
    greda(m, (p.x, p.y, zt(p.x, p.y) + 0.09), (q.x, q.y, zt(q.x, q.y) + 0.09), 0.18, boja('#b9b6ae'))
ploha_po_terenu(m, smjer_ccw([B(p) for p in ((15.0, 218.5), (17.5, 214.6), (24.5, 213.8), (28.5, 217.0), (22.0, 219.0))]),
                lambda p: zt(p.x, p.y) + 0.09, boja('#8f8d88'), 1.2)

# žardinjere s gustim grmljem: istočno čempresasti grmovi, zapadno široki
GRM = (boja('#3d6b30'), boja('#4c833a'), boja('#5b9344'))
def grm(p, z, r, h, rgb, faza):
    nivoi = ((0.65, 0.0), (1.0, 0.3), (0.85, 0.65), (0.35, 0.95), (0.05, 1.08))
    prs = [[(p.x + r * k_ * math.cos(faza + i * math.tau / 7), p.y + r * k_ * math.sin(faza + i * math.tau / 7), z + h * v)
            for i in range(7)] for k_, v in nivoi]
    for A_, B_ in zip(prs, prs[1:]):
        for i in range(7): m.poly([A_[i], A_[(i + 1) % 7], B_[(i + 1) % 7], B_[i]], rgb)
def zardinjera(od, do, grmovi):
    a, b = B(od), B(do); d = b - a; c = (a + b) / 2; zc = zt(c.x, c.y)
    m.kutija(c.x, c.y, zc, d.length, 1.7, 0.5, math.atan2(d.y, d.x), boja('#c3c0b8'))
    for j, (k_, pomak, r, h) in enumerate(grmovi):
        q = a + d * k_ + Vector((-d.y, d.x)).normalized() * pomak
        grm(q, zc + 0.35, r, h, GRM[j % 3], j * 1.7)
zardinjera((28.8, 214.9), (25.6, 211.7), ((0.12, 0.1, 0.75, 1.7), (0.37, -0.2, 0.8, 2.1), (0.62, 0.15, 0.75, 1.9), (0.88, -0.1, 0.7, 1.6)))
zardinjera((17.4, 211.4), (13.6, 214.6), ((0.15, 0.2, 1.0, 1.6), (0.45, -0.25, 1.15, 2.0), (0.62, 0.35, 0.9, 1.5), (0.85, 0.0, 1.0, 1.7)))
auto(m, B((27.2, 216.2)), math.radians(-45), zt(*B((27.2, 216.2))) + 0.05, boja('#23262b'))
auto(m, B((15.4, 217.4)), math.radians(62), zt(*B((15.4, 217.4))) + 0.05, boja('#6b7078'))

m.objekat(col, kit.mat_atribut('ZiraatBank · boje', 0.55))
log('ZiraatBank: okrugla žuta zgrada, tlo %.2f' % z0)
