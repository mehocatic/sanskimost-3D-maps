# Faza znamenitosti (generator): žuta zgrada na Trgu ljiljana (ZiraatBank, w1080811874), po Google
# Street Viewu (avgust 2024).
# - široko okruglo pročelje: dva sprata stakla u žutoj rešetki
# - crveni pojas s bijelim natpisom ZiraatBank nad zastakljenim prizemljem
# - plitka segmentna kupola od sivog stakla s tamnim rebrima
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('ZiraatBank')
m = kit.Mreza('ZiraatBank')

ZUTA = boja('#e8b51c'); ZUTA_T = boja('#c99a12'); STAKLO = boja('#3d4c55'); CRVENA = boja('#c8161e')
BIJELO = boja('#efeee8'); SOKL = boja('#d9d7d0'); KUPOLA = boja('#8e969b'); KUPOLA_T = boja('#767e85'); REBRO = boja('#4a4f55')

C = B((22.3, 222.4)); R, N = 7.7, 28
def krug(r, z, i):
    a = 2 * math.pi * i / N
    return (C.x + r * math.cos(a), C.y + r * math.sin(a), z)
z0 = min(zt(*krug(R, 0, i)[:2]) for i in range(N))
DRUM = [Vector(krug(R, 0, i)[:2]) for i in range(N)]
STRAGA = smjer_ccw([B(p) for p in ((28.3, 228.0), (18.7, 231.8), (16.8, 227.0), (28.0, 217.0), (30.8, 216.8))])
P1, P2, VRH = 3.9, 6.8, 9.7                                  # podovi spratova i vijenac

for oblik in (DRUM, STRAGA):
    for i in range(len(oblik)):
        L, u, n, blok, ploha, tacka = lice(oblik, m, i, z0)
        ploha(0, L, 0, 0.45, SOKL, 0.02)
        ploha(0, L, 0.45, 2.75, STAKLO)
        ploha(0, L, 2.75, P1, CRVENA, 0.14)
        blok(0.06, 0.45, 0.14, 0.1, 2.3, BIJELO)              # okvir izloga
        ploha(0, L, P1, VRH, STAKLO, 0.02)
        for z, h in ((P1, 0.28), (P2 - 0.35, 0.8), (VRH - 0.3, 0.55)):
            blok(L / 2, z, L + 0.06, 0.16, h, ZUTA)
        for z in (P1 + 1.55, P2 + 1.55):
            blok(L / 2, z, L, 0.09, 0.1, ZUTA)
        br = max(1, round(L / 0.9))
        for j in range(br + 1):
            blok(L * j / br, P1, 0.16 if j in (0, br) else 0.09, 0.1, VRH - P1, ZUTA_T if j in (0, br) else ZUTA)
ploha_krova(m, STRAGA, z0 + VRH + 0.2, boja('#787c80'))

# plitka kupola: prstenovi od vijenca prema vrhu, rebra po meridijanima
prsteni = [(R + 0.15, VRH + 0.25), (R * 0.8, VRH + 1.05), (R * 0.52, VRH + 1.65), (R * 0.24, VRH + 2.0), (0.35, VRH + 2.12)]
for (r0, h0), (r1, h1) in zip(prsteni, prsteni[1:]):
    for i in range(N):
        obje_strane(m, [krug(r0, z0 + h0, i), krug(r0, z0 + h0, i + 1), krug(r1, z0 + h1, i + 1), krug(r1, z0 + h1, i)],
                    KUPOLA if i % 2 else KUPOLA_T)
    for i in range(0, N, 2): greda(m, krug(r0, z0 + h0 + 0.04, i), krug(r1, z0 + h1 + 0.04, i), 0.1, REBRO)
    for i in range(N): greda(m, krug(r0, z0 + h0 + 0.04, i), krug(r0, z0 + h0 + 0.04, i + 1), 0.08, REBRO)
obje_strane(m, [krug(0.35, z0 + VRH + 2.12, i) for i in range(N)], REBRO)

# natpisi na crvenom pojasu: prema kružnom toku, prema Ključkoj i prema istoku
for kut in (125.0, 185.0, 65.0):
    a = math.radians(kut); n = Vector((math.cos(a), math.sin(a)))
    q = C + n * (R + 0.26)
    tekst(col, 'Natpis ZiraatBank %d' % int(kut), 'ZiraatBank', (q.x, q.y, z0 + 3.3), n, 0.72, 4.2, tuple(BIJELO), 1.5)

# popločan plato prema kružnom toku i dvije žardinjere s grmljem (kao na Street Viewu)
PLATO = smjer_ccw([B(p) for p in ((13.0, 224.5), (12.4, 216.0), (17.0, 211.0), (24.0, 209.8), (31.5, 214.5), (31.0, 220.0), (22.0, 221.0))])
ocisti_zelenilo(lambda p: (p - C).length < R + 1.5 or unutra(PLATO, p))
ploha_po_terenu(m, PLATO, lambda p: zt(p.x, p.y) + 0.07, boja('#a98474'), 1.2)
GRM = (boja('#3f6e32'), boja('#4f8a3c'))
for (x0_, z0_), (x1_, z1_) in (((14.0, 214.5), (18.0, 211.8)), ((26.5, 211.8), (30.0, 214.6))):
    a, b = B((x0_, z0_)), B((x1_, z1_)); d = b - a; t = math.atan2(d.y, d.x); c = (a + b) / 2; zc = zt(c.x, c.y)
    m.kutija(c.x, c.y, zc, d.length, 1.5, 0.45, t, boja('#c3c0b8'))
    for j in range(int(d.length / 0.8) + 1):
        q = a + d * (j / (int(d.length / 0.8) + 1) + 0.06)
        m.kutija(q.x, q.y, zc + 0.4, 0.95, 1.2, 0.75 + 0.35 * (j % 2), t + 0.5 * j, GRM[j % 2])
m.objekat(col, kit.mat_atribut('ZiraatBank · boje', 0.55))
log('ZiraatBank: okrugla žuta zgrada, tlo %.2f' % z0)
