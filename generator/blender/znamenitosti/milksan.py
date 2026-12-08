# Faza znamenitosti (generator): mljekara Milk-San (Aleja šehida) po Google satelitu i Street Viewu
# (avgust 2024): duga sivo-plava hala sa solarnim panelima i natpisom, četvrtasta hala s dva polja
# panela, dvorište s inox tankovima i cisternama. Visine i sjeverne strane su procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Milk-San')
rnd = random.Random(1968)
m = kit.Mreza('Milk-San')

SIVA = boja('#b6bcc4'); PLAVA = boja('#7fa6cf'); BIJELA = boja('#e4e5e2'); STAKLO = boja('#44596d')
PANEL = boja('#2b3550'); PREGRADA = boja('#8e99ac'); TAMNA = boja('#4a4d52'); INOX = boja('#c8ccd0')
LOGO = boja('#1c4f9c')

def hala(tacke, H, zid):
    P = tlocrt(tacke); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(P, t))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, H, zid)
        blok(L / 2, H, L + 0.2, 0.22, 0.35, BIJELA, -0.11)          # atika
    ploha_krova(m, P, z0 + H, TAMNA)
    return P, z0

def prozori(P, z0, i, od, do, zi, vis, sir=1.15, razmak=1.45):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    s = od + sir / 2
    while s + sir / 2 <= min(do, L - 0.4):
        blok(s, zi - 0.1, sir + 0.16, 0.08, vis + 0.2, BIJELA, 0.0)
        ploha(s - sir / 2, s + sir / 2, zi, zi + vis, STAKLO, 0.095)
        s += razmak

def tacka_krova(A, Bb, C, Dd, s, t):
    return (A.lerp(Bb, s)).lerp(Dd.lerp(C, s), t)

def paneli(cetiri, z, s0, s1, t0, t1, kolona, redova):
    """polje solarnih panela na ravnom krovu zadanom s četiri ugla (x, z)"""
    A, Bb, C, Dd = [B(p) for p in cetiri]
    ds, dt = (s1 - s0) / kolona, (t1 - t0) / redova
    for i in range(kolona):
        for j in range(redova):
            q = [tacka_krova(A, Bb, C, Dd, s0 + ds * (i + a), t0 + dt * (j + b))
                 for a, b in ((0.06, 0.08), (0.94, 0.08), (0.94, 0.9), (0.06, 0.9))]
            q = smjer_ccw(q)
            m.poly([(p.x, p.y, z + 0.18) for p in q], PANEL)

# duga hala
DUGA = [(-145.5, -153.4), (-107.9, -132.2), (-114.2, -120.5), (-151.8, -143.6)]
H = 8.4
P, z0 = hala(DUGA, H, SIVA)
jug = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((-0.4, -1)).normalized()))
sjever = (jug + 2) % 4
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    blok(L / 2, 3.55, L + 0.1, 0.07, 0.75, PLAVA, 0.0)              # plavi pojas
for i in (jug, sjever):
    L = lice(P, m, i, z0)[0]
    prozori(P, z0, i, 1.5, L * 0.46, 5.1, 1.35)
    prozori(P, z0, i, L * 0.56, L * 0.78, 5.1, 1.35)
    prozori(P, z0, i, 1.5, L * 0.46, 1.4, 1.35)
    prozori(P, z0, i, L * 0.56, L * 0.7, 1.4, 1.35)
L, u, n, blok, ploha, tacka = lice(P, m, jug, z0)
ploha(L - 1.6, L, -0.2, H, PLAVA, 0.03)                             # plavi ugao
c_s, c_z, rx, rz = L * 0.86, 6.5, 2.6, 1.15                         # ovalni znak
m.poly([tacka(c_s + math.cos(math.tau * i / 24) * rx, c_z + math.sin(math.tau * i / 24) * rz, 0.1) for i in range(24)], BIJELA)
m.poly([tacka(c_s + math.cos(math.tau * i / 24) * rx * 0.9, c_z + math.sin(math.tau * i / 24) * rz * 0.84, 0.12) for i in range(24)], LOGO)
tekst(col, 'MilkSan znak', 'milksan', tacka(c_s, c_z, 0.17), n, 1.15, rx * 1.55, BIJELA)
ploha(L * 0.5 - 1.6, L * 0.5 + 1.6, 0.0, 3.0, TAMNA, 0.05)           # vrata za utovar
blok(L * 0.5, 3.1, 4.6, 1.4, 0.18, TAMNA, 0.0)                       # nadstrešnica
paneli(DUGA, z0 + H, 0.02, 0.47, 0.08, 0.92, 12, 5)
paneli(DUGA, z0 + H, 0.50, 0.92, 0.08, 0.92, 11, 5)

# četvrtasta hala: bijeli okvir krova, dva polja panela i dva tamna
KVADRAT = [(-164.9, -146.3), (-148.8, -137.2), (-160.8, -115.5), (-177.6, -124.3)]
H2 = 7.0
P, z0 = hala(KVADRAT, H2, SIVA)
for i in range(len(P)):
    L = lice(P, m, i, z0)[0]
    prozori(P, z0, i, 1.6, L - 1.0, 4.4, 1.1, 1.3, 3.2)
i = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((1, -0.5)).normalized()))
L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
for s in (L * 0.3, L * 0.68):
    ploha(s - 1.7, s + 1.7, 0.0, 3.4, TAMNA, 0.04)                   # velika vrata prema dvorištu
A, Bb, C, Dd = [B(p) for p in KVADRAT]
for s0, s1, t0, t1 in ((0.0, 1.0, 0.485, 0.515), (0.485, 0.515, 0.0, 1.0)):
    q = smjer_ccw([tacka_krova(A, Bb, C, Dd, s, t) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))])
    m.poly([(p.x, p.y, z0 + H2 + 0.3) for p in q], BIJELA)
paneli(KVADRAT, z0 + H2, 0.04, 0.47, 0.04, 0.47, 6, 5)
paneli(KVADRAT, z0 + H2, 0.04, 0.47, 0.53, 0.96, 6, 5)
# niska tamna dogradnja sa sjevera i bijela pomoćna zgrada s jugozapada
hala([(-165.8, -152.2), (-159.0, -161.7), (-150.2, -156.2), (-156.3, -146.5)], 4.6, boja('#8d9096'))
P, z0 = hala([(-177.5, -111.5), (-171.0, -116.5), (-165.5, -109.5), (-172.0, -104.5)], 3.4, BIJELA)
ploha_krova(m, uvuci(P, 0.2), z0 + 3.42, boja('#d4d6d6'))

# dvorište: svijetli beton s juga, asfalt sa sjevera
podloga(m, [(-151.8, -143.6), (-131.0, -131.8), (-114.2, -120.5), (-116.0, -112.0), (-127.0, -104.5),
            (-136.0, -103.0), (-147.0, -108.0), (-160.8, -115.5), (-150.0, -134.5)], boja('#aaa69d'), 0.075)
am = kit.Mreza('Milk-San asfalt')
for ploha_tla in ([(-190.0, -146.0), (-184.0, -168.0), (-170.0, -176.0), (-151.0, -170.0), (-141.0, -160.0),
                   (-146.0, -154.0), (-165.0, -148.0), (-178.0, -127.0)],
                  [(-114.2, -120.5), (-108.0, -131.5), (-104.5, -134.0), (-100.0, -139.0), (-103.0, -128.0),
                   (-112.0, -108.0), (-116.0, -112.0)]):
    podloga(am, ploha_tla, kit.boja('asfalt'), 0.055)
am.objekat(col, kit.mat_boja('Asfalt · Milk-San', kit.boja('asfalt'), 0.85))

def tank(p, r, h):
    q = B(p); z = zt(q.x, q.y)
    for dx, dy in ((-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)):
        m.kutija(q.x + dx * r, q.y + dy * r, z, 0.25, 0.25, 1.0, 0, TAMNA)
    valjak(m, q, r, z + 0.9, h, INOX, 16, r * 0.35)
    for k in (0.33, 0.66):
        valjak(m, q, r + 0.05, z + 0.9 + h * k, 0.12, TAMNA, 16)

tank((-136.0, -129.5), 1.8, 5.4)
tank((-131.8, -127.2), 1.2, 4.2)

def cisterna(p, ang, rgb, tankom=True):
    """kamion: kabina i cisterna (ili sanduk), dužina u smjeru ang"""
    q = B(p); z = zt(q.x, q.y); u = Vector((math.cos(ang), math.sin(ang)))
    k = q + u * 3.6
    m.kutija(k.x, k.y, z + 0.6, 2.0, 2.4, 1.9, ang, boja('#e8e9ea'))
    m.kutija(k.x + u.x * 0.6, k.y + u.y * 0.6, z + 1.55, 0.85, 2.42, 0.7, ang, STAKLO)
    c = q - u * 0.9
    m.kutija(c.x, c.y, z + 0.6, 6.6, 1.4, 0.35, ang, TAMNA)
    if tankom:
        v = Vector((-u.y, u.x))
        a, b = c - u * 3.2, c + u * 3.2
        for i in range(10):
            f0, f1 = math.tau * i / 10, math.tau * (i + 1) / 10
            def t(p, f): return (p.x + v.x * math.cos(f) * 1.15, p.y + v.y * math.cos(f) * 1.15, z + 2.05 + math.sin(f) * 1.1)
            obje_strane(m, [t(a, f0), t(b, f0), t(b, f1), t(a, f1)], rgb)
        for kraj in (a, b):
            obje_strane(m, [(kraj.x + v.x * math.cos(math.tau * i / 10) * 1.15, kraj.y + v.y * math.cos(math.tau * i / 10) * 1.15,
                             z + 2.05 + math.sin(math.tau * i / 10) * 1.1) for i in range(10)], rgb)
    else:
        m.kutija(c.x, c.y, z + 0.95, 6.6, 2.5, 2.5, ang, rgb)
    for du in (-3.0, -1.6, 3.4):
        t_ = q + u * du
        m.kutija(t_.x, t_.y, z, 1.0, 2.5, 0.95, ang, boja('#232326'))

cisterna((-141.5, -121.0), math.radians(-28), INOX)
cisterna((-134.0, -113.0), math.radians(62), boja('#eef0f2'), False)
cisterna((-172.0, -160.0), math.radians(55), boja('#eef0f2'), False)
# prikolica uz sjevernu stranu
q = B((-156.5, -166.0)); m.kutija(q.x, q.y, zt(q.x, q.y) + 0.9, 11.0, 4.0, 2.8, math.radians(-30), boja('#e9e8e3'))
# palete, bačve i kontejneri po dvorištu
for _ in range(34):
    p = (rnd.uniform(-155.0, -145.0), rnd.uniform(-119.0, -112.0))
    q = B(p); z = zt(q.x, q.y)
    if rnd.random() < 0.5:
        valjak(m, q, 0.34, z, rnd.uniform(0.8, 1.0), boja(rnd.choice(('#b8392f', '#e6e6e2', '#2f5f9e'))), 8)
    else:
        m.kutija(q.x, q.y, z, 1.2, 1.0, rnd.uniform(0.3, 1.3), rnd.uniform(-0.2, 0.2) - 0.5,
                 boja(rnd.choice(('#a8875a', '#d9d8d2', '#6f7580'))))
for p, rgb in (((-125.5, -118.0), '#d9d8d2'), ((-122.5, -116.5), '#2f5f9e'), ((-120.5, -114.0), '#8b8f94')):
    q = B(p); m.kutija(q.x, q.y, zt(q.x, q.y), 2.4, 1.6, 1.4, math.radians(-30), boja(rgb))

# dugi sivi magacin sjeverozapadno: svijetli zidovi, limeni krov na dvije vode, tamni zabati
P = tlocrt('w977819773'); z0 = min(zt(p.x, p.y) for p in P)
ocisti_zelenilo(lambda t: unutra(P, t))
ZID = boja('#cbc5b2')
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 5.6, ZID)
    if L > 20:
        prozori(P, z0, i, 2.0, L - 1.5, 3.4, 1.0, 1.6, 4.6)
    else:
        ploha(L / 2 - 1.8, L / 2 + 1.8, 0.0, 3.6, boja('#5c636b'), 0.04)
dvovodni(m, P, z0 + 5.6, 2.6, 0.45, boja('#a9acae'), boja('#5c636b'))

# asfalt iza duge hale i uz sjeverni kraj škole, zemljani prilaz sjevernom dvorištu sa zapada
am2 = kit.Mreza('Milk-San asfalt iza')
podloga(am2, [(-149.0, -155.5), (-145.5, -153.4), (-107.9, -132.2), (-104.0, -139.0), (-109.0, -148.5),
              (-125.0, -158.0), (-140.0, -166.0), (-151.0, -170.0), (-143.0, -158.0)], kit.boja('asfalt'), 0.06)
am2.objekat(col, kit.mat_boja('Asfalt · Milk-San iza', kit.boja('asfalt'), 0.85))
podloga(m, [(-188.0, -147.0), (-179.0, -142.0), (-177.0, -126.0), (-178.5, -116.0), (-184.0, -111.0),
            (-184.0, -128.0)], boja('#9d9484'), 0.065)

m.objekat(col, kit.mat_atribut('Milk-San · boje', 0.7))
log('Milk-San: mljekara')
