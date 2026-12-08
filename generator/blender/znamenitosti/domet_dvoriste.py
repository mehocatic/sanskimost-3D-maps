# Faza znamenitosti (generator): dvorište naselja "Domet" po satelitu i Street Viewu: ograđeni betonski
# teren za igru, dječije igralište, popločani parkinzi s autima i niz garaža s kontejnerima.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import klupa
from zajedno import log

col = kolekcija('Naselje Domet · dvorište'); m = kit.Mreza('Domet dvorište')
rnd = random.Random(1984)

def tl(p, h=0.0):
    q = B(p); return (q.x, q.y, zt(q.x, q.y) + h)

def crta(a, b, rgb=boja('#e9e7e0'), h=0.16, deb=0.14):
    greda(m, tl(a, h), tl(b, h), deb, rgb)

# ============================================ ograđeni betonski teren ===================================
T = [(663.0, 716.5), (679.5, 712.5), (691.0, 749.0), (674.5, 753.5)]       # SZ, SI, JI, JZ
podloga(m, T, boja('#bcb8ae'), 0.1)

def u_terenu(a, b):
    """tačka terena: a ide od zapada prema istoku, b od sjevera prema jugu (0..1)"""
    s = Vector(T[0]).lerp(Vector(T[1]), a); j = Vector(T[3]).lerp(Vector(T[2]), a)
    p = s.lerp(j, b); return (p.x, p.y)

for a, b in (((0.07, 0.05), (0.93, 0.05)), ((0.93, 0.05), (0.93, 0.95)), ((0.93, 0.95), (0.07, 0.95)),
             ((0.07, 0.95), (0.07, 0.05)), ((0.07, 0.5), (0.93, 0.5))):
    crta(u_terenu(*a), u_terenu(*b))
krug = [u_terenu(0.5 + 0.18 * math.cos(i / 16 * math.tau), 0.5 + 0.08 * math.sin(i / 16 * math.tau)) for i in range(17)]
for a, b in zip(krug, krug[1:]): crta(a, b)
for kraj_, unutra_ in ((0.05, 1), (0.95, -1)):                              # golovi
    for a in (0.36, 0.64):
        greda(m, tl(u_terenu(a, kraj_)), tl(u_terenu(a, kraj_), 2.1), 0.12, boja('#eeece6'))
        greda(m, tl(u_terenu(a, kraj_), 2.1), tl(u_terenu(a, kraj_ - unutra_ * 0.025), 0.1), 0.07, boja('#8f9294'))
    greda(m, tl(u_terenu(0.36, kraj_), 2.1), tl(u_terenu(0.64, kraj_), 2.1), 0.12, boja('#eeece6'))

# visoka ograda: stubovi sa žicom okolo, ulaz sa zapadne strane gore
STUB = boja('#5d6266')
rub = [u_terenu(*q) for q in ((-0.04, 0.1), (-0.04, -0.03), (1.04, -0.03), (1.04, 1.03), (-0.04, 1.03), (-0.04, 0.17))]
ograda(m, rub, 4.4, STUB, 3.2, (0.22, 0.62, 1.0), 0.06)
for a, b in zip(rub, rub[1:]):                                              # donji dio gušće mreže
    ograda(m, [a, b], 1.2, boja('#7d8488'), 0.8, (0.5, 1.0), 0.035)

# ============================================ dječije igralište istočno od terena ========================
podloga(m, [(684.5, 713.0), (690.5, 711.5), (701.0, 744.0), (695.0, 746.0)], boja('#cdbd98'), 0.08)
for p, kut in (((688.5, 715.5), 1.9), ((699.0, 741.0), 1.9), ((694.0, 727.0), 1.9)):
    q = B(p); klupa(m, q, kut, zt(q.x, q.y), boja('#8a5a34'), boja('#43474b'))
for x_ in (690.0, 693.0):                                                    # ljuljačke
    for d in (-0.8, 0.8): greda(m, tl((x_, 721.0 + d)), tl((x_, 721.0), 2.3), 0.11, boja('#c0392f'))
greda(m, tl((690.0, 721.0), 2.3), tl((693.0, 721.0), 2.3), 0.12, boja('#c0392f'))
for x_ in (690.9, 692.1):
    greda(m, tl((x_, 721.0), 2.25), tl((x_, 721.0), 0.55), 0.04, boja('#44474a'))
    q = B((x_, 721.0)); m.kutija(q.x, q.y, zt(q.x, q.y) + 0.5, 0.55, 0.25, 0.07, 0.0, boja('#f0b429'))
q = B((695.0, 734.0)); z = zt(q.x, q.y)                                       # tobogan
m.kutija(q.x, q.y, z + 1.3, 1.1, 1.1, 0.12, 0.3, boja('#2f6fb5'))
for dx, dy in ((-0.45, -0.45), (0.45, -0.45), (0.45, 0.45), (-0.45, 0.45)):
    greda(m, (q.x + dx, q.y + dy, z), (q.x + dx, q.y + dy, z + 2.1), 0.1, boja('#2f6fb5'))
obje_strane(m, [(q.x - 0.4, q.y - 0.55, z + 1.4), (q.x + 0.4, q.y - 0.55, z + 1.4),
                (q.x + 0.4, q.y - 2.9, z + 0.25), (q.x - 0.4, q.y - 2.9, z + 0.25)], boja('#e8b52a'))

# ============================================ garaže, spremišta i kontejneri ============================
P = tlocrt('ms_669_707'); z0 = min(zt(p.x, p.y) for p in P)
ZID_G = boja('#a69c8c'); VRATA_G = boja('#4f3328'); MREZA_G = boja('#3f6b4a')
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.5, 2.7, ZID_G)
    blok(L / 2, 2.7, L + 0.3, 0.2, 0.22, boja('#7d766a'), 0.0)
    if L > 10:
        for j in range(5):
            s = L * (j + 0.5) / 5
            if j in (0, 3):                                                  # mrežasta zelena vrata
                ploha(s - 1.1, s + 1.1, 0.05, 2.3, MREZA_G, 0.05); ploha(s - 0.98, s + 0.98, 0.15, 2.2, boja('#2c2e2c'), 0.07)
                for k_ in range(1, 6): ploha(s - 1.1 + k_ * 0.37, s - 1.06 + k_ * 0.37, 0.15, 2.2, MREZA_G, 0.09)
            else:
                ploha(s - 1.2, s + 1.2, 0.05, 2.35, VRATA_G, 0.05); ploha(s - 0.03, s + 0.03, 0.05, 2.35, boja('#33211a'), 0.07)
ploha_krova(m, P, z0 + 2.75, boja('#8d887d'))
for p, rgb in (((657.4, 709.6), boja('#2f5fa8')), ((656.9, 708.0), boja('#2f5fa8')), ((681.2, 704.8), boja('#3c7a45'))):
    q = B(p); z = zt(q.x, q.y)                                               # kontejneri
    m.kutija(q.x, q.y, z + 0.15, 1.35, 1.05, 1.0, 0.35, rgb); m.kutija(q.x, q.y, z + 1.15, 1.45, 1.15, 0.16, 0.35, boja('#33383d'))

# ============================================ popločani parkinzi i parkirani auti ========================
OPEKA = boja('#a9a198'); ASF = boja('#8b8a88')
podloga(m, [(633.0, 700.0), (664.5, 685.0), (669.5, 697.0), (639.5, 712.5)], OPEKA, 0.07)       # južno od zapadnog
podloga(m, [(669.0, 688.0), (684.0, 679.0), (716.0, 664.0), (722.0, 678.0), (702.0, 692.0), (683.0, 699.5),
            (672.0, 699.0)], ASF, 0.07)                                                          # kod L bloka
podloga(m, [(664.0, 648.5), (707.0, 628.0), (710.5, 636.0), (668.0, 657.0)], OPEKA, 0.07)        # pred sjevernim
podloga(m, [(657.0, 718.0), (662.5, 716.5), (673.5, 754.0), (668.5, 756.0)], OPEKA, 0.08)        # uz narandžasti
podloga(m, [(761.0, 643.5), (838.0, 612.0), (840.0, 617.0), (763.0, 649.0)], ASF, 0.07)          # pred dugim

def red_auta(a, b, razmak=2.7, popuna=0.7, uzduz=False):
    """auti u redu od a do b; poprijeko (okomito na red) ili uzduž"""
    a, b = B(a), B(b); L = (b - a).length; u = (b - a) / L
    ang = math.atan2(u.y, u.x) + (0.0 if uzduz else math.pi / 2)
    korak = 5.2 if uzduz else razmak
    s = korak / 2
    while s < L:
        if rnd.random() < popuna:
            p = a + u * s; auto(m, p, ang, zt(p.x, p.y) + 0.1, AUTA[rnd.randrange(len(AUTA))])
        s += korak

red_auta((636.5, 701.5), (660.0, 690.0))
red_auta((676.0, 686.0), (702.0, 673.5), popuna=0.65)
red_auta((685.0, 697.0), (701.0, 689.0), popuna=0.5)
red_auta((660.5, 719.0), (671.0, 753.0), popuna=0.75)
red_auta((667.0, 650.5), (690.0, 639.5), popuna=0.4)
red_auta((766.0, 650.5), (830.0, 624.0), popuna=0.45)

for p, vel in (((683.0, 756.0), 0.8), ((698.5, 752.0), 0.65), ((703.0, 735.0), 0.55), ((762.0, 662.0), 0.6)):
    drvo(col, p, vel, rnd)

m.objekat(col, kit.mat_atribut('Domet dvorište · boje', 0.85))
log('Domet: teren, igralište, garaže i parkinzi')
