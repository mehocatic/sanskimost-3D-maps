# Faza znamenitosti (generator): poslovno-stambene zgrade istočno od ZiraatBanke na Trgu ljiljana
# (w1080811875 i w1080811882), po Google Street Viewu (2024) i korisnikovom opisu.
# - tamni mansardni krov s krovnim prozorima, kremaste fasade sa zaobljenim balkonima
# - iznad uvučenog prizemlja galerija s ogradom na kojoj vise reklame; vanjske stepenice do nje
# - bašta kafića Square je pod galerijom, iza smeđih žardinjera (ne na trotoaru); iznad crna tabla "square"
# - do nje bijela pergola kafića Rolex sa zelenom žardinjerom
# Pročelja su povučena od ceste u odnosu na OSM tlocrt, da trotoar ostane slobodan.
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Square')
m = kit.Mreza('Square')

KREM = boja('#e4dac3'); KREM_T = boja('#d3c8ae'); ZUTA = boja('#e5bf55'); STAKLO = boja('#3d4c55'); BIJELO = boja('#f0ede4')
CRNO = boja('#232427'); MANSARDA = boja('#3a3436'); MANSARDA_T = boja('#4a4244'); ZELENA = boja('#2f6b4a')
SMEDJA = boja('#6a4536'); OGRADA = boja('#5a352c'); BETON = boja('#aaa79f'); TEPIH = boja('#8d4a40'); SIVA = boja('#8b8d90')
PLOCE = boja('#a59a92'); LISCE = boja('#4c833a'); CVIJET = boja('#e8e4d8'); PLATNO = boja('#ddd3b4')
REKLAME = [boja(h) for h in ('#1f5fa8', '#e8e6e0', '#2f7d46', '#e8e6e0', '#2f9150', '#e8e6e0')]
H = 9.4                                                       # tri etaže pod mansardom
UVUCENO = 1.8                                                 # koliko je prizemlje iza galerije

TLOCRTI = {
    'w1080811875': ((28.3, 228.0), (34.2, 229.2), (33.7, 231.4), (40.5, 232.9), (43.2, 220.0), (30.6, 217.3)),
    'w1080811882': ((72.5, 241.0), (40.6, 232.9), (43.25, 221.35), (75.4, 229.9)),
}

PROCELJA = {}
for osm, tacke in TLOCRTI.items():
    P = tlocrt([list(p) for p in tacke]); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(uvuci(P, -3.0), t))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ulica = n.y > 0.6 and L > 8                           # sjeverno pročelje prema trgu
        if ulica:
            PROCELJA[osm] = (P, i, z0)
            ploha(0, L, -0.6, 3.1, CRNO, -UVUCENO)            # uvučeni izlozi
            br = int(L // 2.6)
            for j in range(br):
                ploha(L / br * j + 0.12, L / br * (j + 1) - 0.12, 0.25, 2.6, STAKLO, 0.05 - UVUCENO)
            polja = int(L // 4.2)
            for k_ in range(polja + 1):                       # stubovi pod galerijom
                s = 0.15 + k_ * (L - 0.3) / polja
                greda(m, tacka(s, -0.5, -0.25), tacka(s, 3.05, -0.25), 0.3, KREM_T)
            obje_strane(m, [tacka(0, 3.0, -UVUCENO), tacka(L, 3.0, -UVUCENO), tacka(L, 3.0, 0.25), tacka(0, 3.0, 0.25)], KREM_T)
            ploha(0, L, 3.0, 3.32, BETON, 0.25)               # čelo galerije
        else:
            ploha(0, L, -0.6, 3.2, KREM_T)
        ploha(0, L, 3.2, 6.2, ZUTA if osm == 'w1080811875' else STAKLO if ulica else KREM); ploha(0, L, 6.2, H, KREM)
        for z in (6.2, H - 0.12): blok(L / 2, z, L + 0.1, 0.14, 0.16, BIJELO)
        br = int(L // 2.6)
        if not br: continue
        korak = L / br
        for j in range(br):
            s = korak * (j + 0.5)
            if not ulica: ploha(s - 0.65, s + 0.65, 1.0, 2.3, STAKLO, 0.05)
            if ulica and osm == 'w1080811882':                # ostakljena međuetaža u smeđim okvirima
                for k_ in range(4): blok(s - korak / 2 + korak * k_ / 3, 3.3, 0.09, 0.1, 2.9, SMEDJA)
                blok(s, 4.9, korak, 0.1, 0.09, SMEDJA)
            else:
                ploha(s - 0.72, s + 0.72, 3.82, 5.5, BIJELO, 0.04); ploha(s - 0.62, s + 0.62, 3.9, 5.4, STAKLO, 0.07)
            ploha(s - 0.72, s + 0.72, 6.82, 8.5, BIJELO, 0.04); ploha(s - 0.62, s + 0.62, 6.9, 8.4, STAKLO, 0.07)
            if ulica and j % 2 == 0:                          # zaobljeni balkoni
                luk = [(s + 1.25 * math.cos(math.pi * (1 - k_ / 6)), 0.95 * math.sin(math.pi * k_ / 6)) for k_ in range(7)]
                obje_strane(m, [tacka(a, 6.35, d) for a, d in luk], KREM_T)
                for (a0, d0), (a1, d1) in zip(luk, luk[1:]):
                    obje_strane(m, [tacka(a0, 6.35, d0), tacka(a1, 6.35, d1), tacka(a1, 7.3, d1), tacka(a0, 7.3, d0)], BIJELO)
                    greda(m, tacka(a0, 7.35, d0), tacka(a1, 7.35, d1), 0.07, CRNO)
        if ulica:                                             # ograda galerije
            for k_ in range(int(L / 0.9) + 1):
                s = min(L, k_ * 0.9); greda(m, tacka(s, 3.3, 0.22), tacka(s, 4.35, 0.22), 0.07, OGRADA)
            for z in (4.35, 3.85): greda(m, tacka(0, z, 0.22), tacka(L, z, 0.22), 0.09, OGRADA)
    mansarda(m, P, z0 + H, 3.0, 1.5, 0.45, MANSARDA, vrh=MANSARDA_T)
    for i in range(len(P)):                                   # krovni prozori u mansardi
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        br = int(L // 3.4)
        for j in range(br):
            s = L / br * (j + 0.5)
            blok(s, H + 0.55, 1.35, 0.75, 1.55, KREM, -0.75)
            ploha(s - 0.45, s + 0.45, H + 0.75, H + 1.85, STAKLO, 0.02)
            blok(s, H + 2.1, 1.65, 1.15, 0.18, MANSARDA_T, -0.95)
    if osm == 'w1080811875':                                  # zabat iznad dijela prema banci
        L, u, n, blok, ploha, tacka = lice(P, m, PROCELJA[osm][1], z0)
        obje_strane(m, [tacka(5.4, H, 0.2), tacka(10.0, H, 0.2), tacka(10.0, H + 2.2, 0.2), tacka(7.7, H + 3.5, 0.2), tacka(5.4, H + 2.2, 0.2)], KREM)
        for a, b_ in (((5.4, H + 2.2), (7.7, H + 3.5)), ((7.7, H + 3.5), (10.0, H + 2.2))):
            greda(m, tacka(a[0], a[1], 0.3), tacka(b_[0], b_[1], 0.3), 0.25, MANSARDA)
        for s in (6.6, 8.8): ploha(s - 0.6, s + 0.6, H + 0.5, H + 1.9, STAKLO, 0.25)

# ---------------------------------------- trotoar ispred pročelja --------------------------------------
for osm in TLOCRTI:
    P, i, z0 = PROCELJA[osm]; L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    pts = smjer_ccw([Vector(tacka(s, 0.0, d)[:2]) for s, d in ((0, -UVUCENO), (L, -UVUCENO), (L, 2.7), (0, 2.7))])
    ocisti_zelenilo(lambda t: unutra(pts, t))
    ploha_po_terenu(m, pts, lambda p: zt(p.x, p.y) + 0.065, PLOCE, 1.2)

def tlo(tacka, s, van):
    q = tacka(s, 0.0, van); return zt(q[0], q[1])

# ---------------------------------------- reklame na ogradi galerije ----------------------------------
def tabla(tacka, s0, s1, rgb):
    obje_strane(m, [tacka(s0, 3.42, 0.34), tacka(s1, 3.42, 0.34), tacka(s1, 4.32, 0.34), tacka(s0, 4.32, 0.34)], rgb)

P, i, z0 = PROCELJA['w1080811875']; L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
# crna tabla kafića Square s logom: bijeli kvadrat s tamnim središtem i natpis
tabla(tacka, 5.2, 9.9, CRNO)
tekst(col, 'Reklama square', 'square', tacka(7.1, 3.87, 0.4), n, 0.85, 3.0, tuple(BIJELO), 1.5)
for d, rgb, van in ((0.34, BIJELO, 0.37), (0.2, CRNO, 0.39), (0.08, TEPIH, 0.41)):
    obje_strane(m, [tacka(9.2 - d, 3.87 - d, van), tacka(9.2 + d, 3.87 - d, van), tacka(9.2 + d, 3.87 + d, van), tacka(9.2 - d, 3.87 + d, van)], rgb)
for k_, (s0, s1) in enumerate(((0.3, 2.3), (2.6, 4.9), (10.3, 12.4))): tabla(tacka, s0, s1, REKLAME[(k_ + 2) % 6])

# ---------------------------------------- bašta kafića Square (pod galerijom) --------------------------
pod = smjer_ccw([Vector(tacka(s, 0.0, d)[:2]) for s, d in ((4.0, -UVUCENO), (11.2, -UVUCENO), (11.2, 1.2), (4.0, 1.2))])
ploha_po_terenu(m, pod, lambda p: zt(p.x, p.y) + 0.2, TEPIH, 1.2)
ang = math.atan2(u.y, u.x)
for s0, s1 in ((4.0, 7.2), (7.9, 11.2)):                      # smeđe žardinjere na rubu bašte
    z = tlo(tacka, (s0 + s1) / 2, 1.35) - z0
    blok((s0 + s1) / 2, z, s1 - s0, 0.4, 0.55, SMEDJA, 1.15)
    for k_ in range(int((s1 - s0) / 0.55)):
        blok(s0 + 0.35 + k_ * 0.55, z + 0.5, 0.42, 0.3, 0.22 + 0.1 * (k_ % 2), LISCE, 1.2)
for s in (4.9, 6.7, 8.6, 10.4):                               # stolovi i sive stolice
    for van in (0.45, -0.9):
        q = tacka(s, 0.0, van); zq = zt(q[0], q[1]) + 0.2
        m.kutija(q[0], q[1], zq, 0.07, 0.07, 0.68, ang, CRNO); m.kutija(q[0], q[1], zq + 0.68, 0.62, 0.62, 0.05, ang, CRNO)
        for ds in (-0.55, 0.55):
            r = tacka(s + ds, 0.0, van); m.kutija(r[0], r[1], zq, 0.4, 0.42, 0.42, ang, SIVA)
            r = tacka(s + ds * 1.35, 0.0, van); m.kutija(r[0], r[1], zq + 0.42, 0.08, 0.42, 0.45, ang, SIVA)
q = tacka(6.0, 0.0, 0.9); zq = zt(q[0], q[1])                 # sklopljen suncobran
m.kutija(q[0], q[1], zq, 0.09, 0.09, 1.2, ang, CRNO)
rub = [(q[0] + 0.32 * math.cos(k_ * math.tau / 7), q[1] + 0.32 * math.sin(k_ * math.tau / 7), zq + 1.1) for k_ in range(7)]
for k_ in range(7): obje_strane(m, [rub[k_], rub[(k_ + 1) % 7], (q[0], q[1], zq + 2.95)], PLATNO)

# ---------------------------------------- bijela pergola kafića Rolex ----------------------------------
PS0, PS1 = -1.4, 3.7
for k_ in range(6):
    s = PS0 + k_ * (PS1 - PS0) / 5
    greda(m, tacka(s, 3.0, 0.3), tacka(s, 2.7, 1.55), 0.12, BIJELO)
for van, z in ((0.9, 2.86), (1.55, 2.7)): greda(m, tacka(PS0, z, van), tacka(PS1, z, van), 0.14, BIJELO)
for s in (PS0, (PS0 + PS1) / 2, PS1): greda(m, tacka(s, -0.4, 1.5), tacka(s, 2.7, 1.5), 0.13, BIJELO)
z = tlo(tacka, (PS0 + PS1) / 2, 1.7) - z0
blok((PS0 + PS1) / 2, z, PS1 - PS0, 0.4, 0.65, ZELENA, 1.55)
for k_ in range(11): blok(PS0 + 0.25 + k_ * 0.46, z + 0.62, 0.3, 0.28, 0.16, CVIJET if k_ % 3 else LISCE, 1.6)
obje_strane(m, [tacka(PS0 + 0.2, 3.02, 0.36), tacka(PS1 - 0.2, 3.02, 0.36), tacka(PS1 - 0.2, 3.4, 0.36), tacka(PS0 + 0.2, 3.4, 0.36)], ZELENA)
tekst(col, 'Natpis Rolex', 'ROLEX', tacka((PS0 + PS1) / 2, 3.21, 0.42), n, 0.34, 2.4, tuple(BIJELO), 1.0)

# ---------------------------------------- tenda, stepenice i reklame na drugoj zgradi ------------------
P, i, z0 = PROCELJA['w1080811882']; L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
obje_strane(m, [tacka(L - 5.8, 3.0, 0.3), tacka(L - 2.3, 3.0, 0.3), tacka(L - 2.3, 2.45, 1.5), tacka(L - 5.8, 2.45, 1.5)], ZELENA)
S0, S1 = L - 10.7, L - 6.5                                     # stepenice do galerije, penju se prema zapadu
for k_ in range(15):
    s = S0 + (S1 - S0) * (k_ + 0.5) / 15
    blok(s, 3.2 * (k_ + 1) / 15 - 0.28, (S1 - S0) / 15 + 0.03, 1.1, 0.28, BETON, 0.3)
for van in (0.35, 1.4):
    greda(m, tacka(S0, 1.1, van), tacka(S1, 4.25, van), 0.1, SIVA)
    for k_ in range(6):
        s = S0 + (S1 - S0) * k_ / 5
        greda(m, tacka(s, 3.2 * k_ / 5, van), tacka(s, 3.2 * k_ / 5 + 1.1, van), 0.07, SIVA)
greda(m, tacka(S1 - 0.1, -0.4, 1.3), tacka(S1 - 0.1, 3.0, 1.3), 0.25, BETON)
for k_, (s0, s1) in enumerate(((2.0, 4.6), (6.0, 8.2), (10.5, 12.5), (14.0, 16.6), (L - 5.4, L - 2.6))):
    tabla(tacka, s0, s1, REKLAME[k_ % 6])

m.objekat(col, kit.mat_atribut('Square · boje', 0.65))
log('Square: zgrade s galerijom, bašta Square i pergola Rolex')
