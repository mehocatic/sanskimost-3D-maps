# Faza znamenitosti (generator): poslovno-stambene zgrade istočno od ZiraatBanke na Trgu ljiljana
# (w1080811875 i w1080811882), po Google Street Viewu (avgust 2024).
# - tamni mansardni krov s krovnim prozorima
# - kremaste fasade sa zaobljenim balkonima, žuti prvi sprat
# - u prizemlju izlozi, niz firmi i bašta kafića s bijelim suncobranima
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Square')
m = kit.Mreza('Square')

KREM = boja('#e4dac3'); KREM_T = boja('#d3c8ae'); ZUTA = boja('#e5bf55'); STAKLO = boja('#3d4c55'); BIJELO = boja('#f0ede4')
CRNO = boja('#232427'); MANSARDA = boja('#3a3436'); MANSARDA_T = boja('#4a4244'); ZELENA = boja('#2f6b4a')
NATPISI = [boja(h) for h in ('#1f5fa8', '#e8e6e0', '#2f7d46', '#26282c', '#c1272d', '#e8e6e0')]
H = 9.4                                                       # tri etaže pod mansardom

for osm in ('w1080811875', 'w1080811882'):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(uvuci(P, -2.5), t))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ulica = n.y > 0.6                                     # sjeverno pročelje prema trgu
        ploha(0, L, -0.6, 3.2, CRNO if ulica else KREM_T)
        ploha(0, L, 3.2, 6.2, ZUTA); ploha(0, L, 6.2, H, KREM)
        for z in (3.2, 6.2, H - 0.12): blok(L / 2, z, L + 0.1, 0.14, 0.16, BIJELO)
        br = int(L // 2.6)
        if not br: continue
        korak = L / br
        for j in range(br):
            s = korak * (j + 0.5)
            if ulica:
                ploha(s - korak / 2 + 0.12, s + korak / 2 - 0.12, 0.25, 2.55, STAKLO, 0.05)
                blok(s, 2.7, korak - 0.3, 0.14, 0.55, NATPISI[(j + len(P)) % len(NATPISI)])   # firme
            else:
                ploha(s - 0.65, s + 0.65, 1.0, 2.3, STAKLO, 0.05)
            for z in (3.9, 6.9):
                ploha(s - 0.72, s + 0.72, z - 0.08, z + 1.6, BIJELO, 0.04)
                ploha(s - 0.62, s + 0.62, z, z + 1.5, STAKLO, 0.07)
            if ulica and j % 2 == 0:                          # zaobljeni balkoni
                for z in (3.35, 6.35):
                    luk = [(s + 1.25 * math.cos(math.pi * (1 - k_ / 6)), 0.95 * math.sin(math.pi * k_ / 6)) for k_ in range(7)]
                    obje_strane(m, [tacka(a, z, d) for a, d in luk], KREM_T)
                    for (a0, d0), (a1, d1) in zip(luk, luk[1:]):
                        obje_strane(m, [tacka(a0, z, d0), tacka(a1, z, d1), tacka(a1, z + 0.95, d1), tacka(a0, z + 0.95, d0)], BIJELO)
                        greda(m, tacka(a0, z + 1.0, d0), tacka(a1, z + 1.0, d1), 0.07, CRNO)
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
        for i in range(len(P)):
            L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
            if n.y > 0.6 and L > 8:
                obje_strane(m, [tacka(1.0, H, 0.2), tacka(5.6, H, 0.2), tacka(5.6, H + 2.2, 0.2), tacka(3.3, H + 3.5, 0.2), tacka(1.0, H + 2.2, 0.2)], KREM)
                for a, b_ in (((1.0, H + 2.2), (3.3, H + 3.5)), ((3.3, H + 3.5), (5.6, H + 2.2))):
                    greda(m, tacka(a[0], a[1], 0.3), tacka(b_[0], b_[1], 0.3), 0.25, MANSARDA)
                for s in (2.2, 4.4): ploha(s - 0.6, s + 0.6, H + 0.5, H + 1.9, STAKLO, 0.25)
        # tenda i bašta kafića
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if n.y <= 0.6 or L < 8: continue
        if osm == 'w1080811882':
            obje_strane(m, [tacka(1.0, 2.75, 0.1), tacka(13.0, 2.75, 0.1), tacka(13.0, 2.35, 2.4), tacka(1.0, 2.35, 2.4)], ZELENA)
            for s in (1.1, 4.1, 7.1, 10.1, 12.9): greda(m, tacka(s, 0.0, 2.35), tacka(s, 2.35, 2.35), 0.1, BIJELO)
        s = 2.2
        while s < min(L - 1.5, 14.0):
            q = tacka(s, 0.0, 3.1); zq = zt(q[0], q[1])
            m.kutija(q[0], q[1], zq, 0.08, 0.08, 0.72, 0.0, CRNO); m.kutija(q[0], q[1], zq + 0.72, 0.75, 0.75, 0.06, 0.0, BIJELO)
            for d in (-0.7, 0.7): m.kutija(q[0] + u.x * d, q[1] + u.y * d, zq, 0.4, 0.4, 0.45, math.atan2(u.y, u.x), CRNO)
            if int(s) % 2 == 0:                               # bijeli suncobran
                m.kutija(q[0], q[1], zq, 0.07, 0.07, 2.4, 0.0, CRNO)
                vrh = (q[0], q[1], zq + 2.85)
                rub = [(q[0] + 1.25 * math.cos(k_ * math.tau / 8), q[1] + 1.25 * math.sin(k_ * math.tau / 8), zq + 2.35) for k_ in range(8)]
                for k_ in range(8): obje_strane(m, [rub[k_], rub[(k_ + 1) % 8], vrh], BIJELO)
            s += 2.4

m.objekat(col, kit.mat_atribut('Square · boje', 0.65))
log('Square: dvije zgrade s mansardom')
