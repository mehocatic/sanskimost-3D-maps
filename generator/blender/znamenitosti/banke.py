# Faza znamenitosti (generator): zgrada Sparkasse i Bosna Bank International (w959151441) s okolinom,
# po Google Street Viewu (avgust 2024) i satelitu.
# - bijela jednospratnica sa širokom strehom od tamnozelenog crijepa i niskim krovom
# - BBI: kameno prizemlje, tri tamna izloga i plavi natpis
# - Sparkasse: uvučen ulaz pod nadstrešnicama na crnim stubovima, plavi natpis s crvenim znakom
# - straga smeđi sokl, istureni dio s vratima i parking; sjeverno popločan plato s kioskom
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Sparkasse i BBI')
m = kit.Mreza('Sparkasse i BBI')
rnd = random.Random(1997)

BIJELA = boja('#e8e6df'); SOKL = boja('#8a6a55'); STAKLO = boja('#323d47'); OKVIR = boja('#2a2c30'); CRNO = boja('#232427')
STREHA = boja('#46574f'); STREHA_T = boja('#394841'); KROV = boja('#6f6058'); BETON = boja('#b4b1a9'); BETON_T = boja('#98958d')
PLAVA = boja('#1d4796'); CRVENA = boja('#d01f2a'); PLOCE = boja('#b6aea1'); ASFALT = boja('#585c60'); LINIJA = boja('#e9e7df')
KAMEN = [boja(h) for h in ('#b9ae99', '#a79c88', '#c6bca8', '#998f7d')]
H = 6.4

P = tlocrt('w959151441'); z0 = min(zt(p.x, p.y) for p in P)
sredina = sum(P, Vector((0.0, 0.0))) / len(P)

def prozor(ploha, s, sir, za, zb):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, za - 0.09, zb + 0.09, OKVIR, 0.05)
    ploha(s - sir / 2, s + sir / 2, za, zb, STAKLO, 0.08)

def kamen(ploha, s0, s1, za, zb):
    """zid od lomljenog kamena: redovi blokova različite širine i nijanse"""
    ploha(s0, s1, za, zb, KAMEN[1], 0.03)
    z = za
    while z < zb - 0.1:
        h = min(0.38, zb - z); s = s0
        while s < s1 - 0.1:
            w = min(rnd.uniform(0.4, 0.95), s1 - s)
            ploha(s + 0.03, s + w - 0.03, z + 0.03, z + h - 0.03, KAMEN[rnd.randrange(4)], 0.045)
            s += w
        z += h

def klima(blok, s, z):
    blok(s, z, 0.85, 0.3, 0.55, BIJELA); blok(s, z + 0.09, 0.4, 0.04, 0.37, OKVIR, 0.3)

# ---------------------------------------- zidovi ------------------------------------------------------
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, H, BIJELA)
    if n.x > 0.7:                                             # istočno pročelje (lijevo jug, desno sjever)
        BBI = L * 0.6
        kamen(ploha, 0, BBI, -0.5, 3.1)
        for k_ in range(3): prozor(ploha, 1.7 + k_ * (BBI - 2.4) / 3 + 0.4, 2.3, 1.0, 2.8)
        for s in (2.2, 5.9, 9.4, 12.6): prozor(ploha, s * L / 17.0, 2.3, 4.25, 5.65)
        # plavi natpis s bijelim poljem za znak
        ploha(1.0, BBI - 0.6, 3.2, 3.95, PLAVA, 0.12)
        ploha(1.1, 2.2, 3.27, 3.88, BIJELA, 0.15)
        for k_ in range(3): ploha(1.22 + k_ * 0.3, 1.42 + k_ * 0.3, 3.36, 3.79, PLAVA, 0.17)
        tekst(col, 'Natpis BBI', 'Bosna Bank International', tacka((2.4 + BBI - 0.6) / 2, 3.57, 0.2), n, 0.55, BBI - 3.4, tuple(BIJELA), 1.5)
        # uvučen ulaz u Sparkasse
        ploha(BBI + 0.1, BBI + 2.9, 0.35, 3.0, OKVIR, 0.05)
        for k_ in range(3): ploha(BBI + 0.25 + k_ * 0.9, BBI + 0.95 + k_ * 0.9, 0.45, 2.85, STAKLO, 0.08)
        ploha(BBI + 3.2, BBI + 3.9, 0.35, 2.5, PLAVA, 0.07)    # bankomat
        ploha(BBI + 3.3, BBI + 3.8, 1.3, 1.8, STAKLO, 0.1)
        for s in (L - 3.0, L - 1.7): klima(blok, s, 4.55)
        klima(blok, L - 2.6, 1.6)
        # natpis SPARKASSE s crvenim znakom
        tekst(col, 'Natpis Sparkasse', 'SPARKASSE', tacka(L - 2.5, 3.65, 0.12), n, 0.66, 3.4, tuple(PLAVA), 1.2)
        ploha(L - 0.65, L - 0.15, 3.38, 3.92, CRVENA, 0.1)
        tekst(col, 'Znak Sparkasse', 'S', tacka(L - 0.4, 3.65, 0.14), n, 0.5, 0.4, tuple(BIJELA), 1.2)
        # nadstrešnice od crijepa na crnim stubovima
        for s0, s1, z, dub in ((BBI - 2.6, BBI + 1.6, 3.0, 1.5), (BBI + 0.2, BBI + 2.5, 3.75, 2.1), (BBI + 3.0, L - 0.2, 2.8, 2.4)):
            obje_strane(m, [tacka(s0, z + 0.45, 0.05), tacka(s1, z + 0.45, 0.05), tacka(s1, z, dub), tacka(s0, z, dub)], STREHA)
            ploha(s0, s1, z - 0.18, z + 0.02, STREHA_T, dub)
            s = s0
            while s < s1:
                greda(m, tacka(s, z + 0.47, 0.05), tacka(s, z + 0.02, dub), 0.07, STREHA_T); s += 0.45
            for s in (s0 + 0.25, s1 - 0.25): greda(m, tacka(s, 0.0, dub - 0.15), tacka(s, z, dub - 0.15), 0.14, CRNO)
        # podest, stepenice i niski zid rampe
        blok((BBI - 1.0 + L) / 2, -0.3, L - BBI + 1.0, 2.3, 0.65, BETON_T)
        blok((BBI - 1.0 + L) / 2, -0.3, L - BBI + 1.4, 0.45, 0.45, BETON, 2.3)
        blok(BBI / 2 - 0.6, -0.3, BBI - 1.2, 0.22, 0.95, SOKL, 2.1)
        blok(BBI / 2 - 0.6, 0.65, BBI - 1.1, 0.32, 0.12, BETON, 2.05)
    elif n.x < -0.7:                                          # zapadno začelje (lijevo sjever, desno jug)
        ploha(0, L, -0.8, 0.9, SOKL, 0.03)
        sr = L * 0.4
        blok(sr, 0.0, 3.1, 0.55, H, BIJELA)                    # istureni dio s vratima
        ploha(sr - 1.55, sr + 1.55, -0.2, 0.9, SOKL, 0.57)
        ploha(sr - 0.75, sr + 0.75, 0.1, 2.6, OKVIR, 0.58)
        for k_ in range(6): ploha(sr - 0.66 + k_ * 0.24, sr - 0.6 + k_ * 0.24, 0.2, 2.5, BIJELA, 0.61)
        blok(sr, 2.85, 2.0, 0.7, 0.1, BETON, 0.55)
        prozor(ploha, sr, 0.01, 4.2, 4.3); blok(sr, 4.2, 2.1, 0.05, 1.45, STAKLO, 0.55)
        for s in (sr + 3.0, L - 2.2):
            prozor(ploha, s, 2.0, 4.2, 5.65); prozor(ploha, s, 1.5, 1.5, 2.9)
        for s in (sr + 4.6, sr + 5.6): klima(blok, s, 2.2)
        klima(blok, 1.0, 4.4)
        for z in (1.9, 2.4, 2.9, 4.6, 5.1, 5.6): blok(sr - 2.6, z, 0.22, 0.03, 0.22, OKVIR)   # ventilacija
        for s in (1.4, sr + 3.0, L - 2.2): ploha(s - 0.45, s + 0.45, 0.2, 0.6, OKVIR, 0.06)
    else:                                                     # sjeverna i južna strana
        juzna = n.y < 0
        if juzna: kamen(ploha, 0, L, -0.5, 3.1)
        else: ploha(0, L, -0.8, 0.9, SOKL, 0.03)
        for k_ in range(3):
            s = L * (k_ + 0.5) / 3
            prozor(ploha, s, 1.9, 4.25, 5.65)
            if juzna: prozor(ploha, s, 2.1, 1.0, 2.8)

# ---------------------------------------- streha i krov ----------------------------------------------
dno, gore, tjeme = uvuci(P, -0.85), uvuci(P, 0.25), uvuci(P, 5.0)
for i in range(len(P)):
    j = (i + 1) % len(P)
    obje_strane(m, [(dno[i].x, dno[i].y, z0 + H - 0.15), (dno[j].x, dno[j].y, z0 + H - 0.15),
                    (gore[j].x, gore[j].y, z0 + H + 0.95), (gore[i].x, gore[i].y, z0 + H + 0.95)], STREHA)
    d = dno[j] - dno[i]; br = int(d.length / 0.5)
    for k_ in range(br + 1):                                  # rebra crijepa
        a, b = dno[i] + d * (k_ / br), gore[i] + (gore[j] - gore[i]) * (k_ / br)
        greda(m, (a.x, a.y, z0 + H - 0.12), (b.x, b.y, z0 + H + 0.98), 0.07, STREHA_T)
    greda(m, (dno[i].x, dno[i].y, z0 + H - 0.2), (dno[j].x, dno[j].y, z0 + H - 0.2), 0.2, STREHA_T)
    obje_strane(m, [(gore[i].x, gore[i].y, z0 + H + 0.95), (gore[j].x, gore[j].y, z0 + H + 0.95),
                    (tjeme[j].x, tjeme[j].y, z0 + H + 2.5), (tjeme[i].x, tjeme[i].y, z0 + H + 2.5)], KROV)
ploha_krova(m, tjeme, z0 + H + 2.5, KROV)
ploha_krova(m, dno, z0 + H - 0.17, BETON)

# ---------------------------------------- parking iza zgrade ------------------------------------------
A, Bz = B((-245.1, 261.8)), B((-239.6, 277.8))                # zapadni zid: sjeverni i južni ugao
u = (Bz - A).normalized(); v = (A - sredina).dot(Vector((-u.y, u.x)))
v = Vector((-u.y, u.x)) * (1 if v > 0 else -1)                # od zida prema van (na zapad)
Lz = (Bz - A).length
def traka(s0, s1, d0, d1, rgb, dz):
    pts = smjer_ccw([A + u * s + v * d for s, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))])
    ocisti_zelenilo(lambda t: unutra(pts, t))
    ploha_po_terenu(m, pts, lambda p: zt(p.x, p.y) + dz, rgb, 1.5)
traka(-1.0, Lz + 0.5, 0.0, 1.5, PLOCE, 0.09)
traka(-1.0, Lz + 0.5, 1.5, 6.8, ASFALT, 0.06)
ang = math.atan2(v.y, v.x)
for k_ in range(7):
    s = 0.3 + k_ * 2.65
    for d in (1.8, 4.1, 5.9):
        q = A + u * s + v * d; m.kutija(q.x, q.y, zt(q.x, q.y) + 0.07, 1.7 if d < 5 else 1.4, 0.1, 0.02, ang, LINIJA)
    if k_ < 6 and k_ != 2:
        q = A + u * (s + 1.32) + v * 4.0
        auto(m, q, ang + math.pi, zt(q.x, q.y) + 0.06, AUTA[(k_ * 5 + 1) % len(AUTA)])

# ---------------------------------------- plato sjeverno i kiosk --------------------------------------
PLATO = smjer_ccw([B(p) for p in ((-233.0, 257.4), (-245.6, 261.6), (-249.5, 255.0), (-244.0, 248.5), (-236.0, 248.0), (-231.5, 252.0))])
ocisti_zelenilo(lambda t: unutra(PLATO, t) or (t - sredina).length < 13.0)
ploha_po_terenu(m, PLATO, lambda p: zt(p.x, p.y) + 0.075, PLOCE, 1.5)
K = B((-242.8, 254.6)); zk = zt(K.x, K.y)
def sest(r, z): return [(K.x + r * math.cos(i * math.tau / 6), K.y + r * math.sin(i * math.tau / 6), zk + z) for i in range(6)]
def plast(a, b, rgb):
    for i in range(6): obje_strane(m, [a[i], a[(i + 1) % 6], b[(i + 1) % 6], b[i]], rgb)
plast(sest(1.45, 0.0), sest(1.45, 1.0), OKVIR); plast(sest(1.45, 1.0), sest(1.45, 2.2), STAKLO); plast(sest(1.47, 2.2), sest(1.47, 2.6), CRVENA)
plast(sest(2.1, 2.6), sest(0.8, 3.3), OKVIR); plast(sest(0.8, 3.3), sest(0.55, 3.65), CRNO); plast(sest(0.9, 3.65), sest(0.05, 4.2), OKVIR)
obje_strane(m, [(K.x - 2.6, K.y + 0.2, zk + 2.35), (K.x - 1.2, K.y - 1.4, zk + 2.35), (K.x - 1.2, K.y + 1.4, zk + 2.35)], boja('#1f6b45'))

# ---------------------------------------- pločnik ispred pročelja i uz južnu stranu ------------------
for i in range(len(P)):
    L, t, n, blok, ploha, tacka = lice(P, m, i, z0)
    sirina = 4.2 if n.x > 0.7 else 2.4 if n.y < -0.7 else 0.0
    if not sirina: continue
    a, b = P[i] - t * 1.2, P[(i + 1) % len(P)] + t * 1.2
    pts = smjer_ccw([a, b, b + n * sirina, a + n * sirina])
    ocisti_zelenilo(lambda q: unutra(pts, q))
    ploha_po_terenu(m, pts, lambda p: zt(p.x, p.y) + 0.065, PLOCE, 1.2)
    greda(m, (a.x + n.x * sirina, a.y + n.y * sirina, zt(a.x, a.y) + 0.09), (b.x + n.x * sirina, b.y + n.y * sirina, zt(b.x, b.y) + 0.09), 0.18, BETON)

# ---------------------------------------- ugao prema trgu: leja i znak --------------------------------
for x, z in ((-227.0, 276.3), (-226.4, 274.6)):
    q = B((x, z)); zq = zt(q.x, q.y)
    m.kutija(q.x, q.y, zq, 1.9, 1.5, 0.28, 0.3, BETON); m.kutija(q.x, q.y, zq + 0.28, 1.6, 1.2, 0.04, 0.3, boja('#6d5c46'))
q = B((-225.8, 277.2)); zq = zt(q.x, q.y)
m.kutija(q.x, q.y, zq, 0.1, 0.1, 2.4, 0.0, BETON_T)
m.kutija(q.x, q.y, zq + 2.1, 0.7, 0.08, 0.7, 0.0, CRVENA); m.kutija(q.x, q.y, zq + 2.38, 0.5, 0.11, 0.14, 0.0, LINIJA)

m.objekat(col, kit.mat_atribut('Sparkasse i BBI · boje', 0.75))
log('Sparkasse i BBI: zgrada, parking i plato, tlo %.2f' % z0)
