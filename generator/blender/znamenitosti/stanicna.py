# Faza znamenitosti (generator): ugao Bulevara 7. korpusa i Stanične po Street Viewu (avgust 2024):
# stara željeznička stanica (zapuštena, daskama zatvoreno prizemlje, natpis na dva zida, drvena
# nadstrešnica) i stara oštećena kuća na dnu ulice. Visine i stražnje strane su procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Stanična')
rnd = random.Random(1924)
m = kit.Mreza('Stanična')

TAMNO = boja('#2f2c2a'); DASKE = boja('#8a5f3c'); KAMEN = boja('#cfc8b8'); OPEKA = boja('#a8775c')
DRVO = boja('#6b5138')

def stara(osm, VE, zid, sokl, krov, uvlaka, krov_vis, daske_dolje=True):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(P, t))
    H = 2 * VE
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, H, zid)
        blok(L / 2, -0.2, L + 0.06, 0.08, 0.9, sokl, 0.0)
        blok(L / 2, VE - 0.12, L + 0.06, 0.08, 0.16, KAMEN, 0.0)
        for _ in range(int(L // 4)):                       # mrlje otpale žbuke
            s = rnd.uniform(1.0, L - 1.0); z = rnd.uniform(0.7, H - 1.2)
            ploha(s - rnd.uniform(0.3, 0.9), s + rnd.uniform(0.3, 0.9), z, z + rnd.uniform(0.3, 0.9), sokl, 0.015)
        br = max(1, int(L // 3.4)); w = L / br
        for j in range(br):
            s = w * (j + 0.5)
            for f in range(2):
                z = f * VE
                dolje = f == 0
                a, b = (0.2, 2.5) if dolje else (0.9, 2.6)
                blok(s, z + a - 0.12, 1.35, 0.1, b - a + 0.24, KAMEN, 0.0)
                ispuna = DASKE if (dolje and daske_dolje) or rnd.random() < 0.25 else TAMNO
                ploha(s - 0.5, s + 0.5, z + a, z + b, ispuna, 0.115)
                ploha(s - 0.03, s + 0.03, z + a, z + b, KAMEN, 0.13)
        for z in range(int(H / 0.5)):                      # ugaoni kvaderi
            blok(0.3 if z % 2 else 0.4, z * 0.5, 0.6 if z % 2 else 0.8, 0.1, 0.42, OPEKA, 0.0)
    mansarda(m, P, z0 + H, krov_vis, uvlaka, 0.55, krov)
    return P, z0, H

# stara željeznička stanica
P, z0, H = stara('w1080915298', 3.9, boja('#c3c3bd'), boja('#b39a78'), boja('#5b4a42'), 4.4, 3.0)
c = sum(P, Vector((0, 0))) / len(P)
for dx, dy in ((-1.2, 5.0), (1.0, -4.0)):
    m.kutija(c.x + dx, c.y + dy, z0 + H + 1.2, 0.7, 0.7, 2.6, 0.24, OPEKA)
for strana, mjesto, sir in (((0, 1), 0.5, 6.0), ((1, 0), 0.5, 6.0)):
    i = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector(strana)))
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(L * mjesto - sir / 2, L * mjesto + sir / 2, H - 0.85, H - 0.15, KAMEN, 0.05)
    tekst(col, 'Stanica %d' % i, 'SANSKI MOST', tacka(L * mjesto, H - 0.5, 0.09), n, 0.55, sir - 0.3, TAMNO)
# drvena nadstrešnica na južnom kraju istočnog zida
i = max(range(len(P)), key=lambda i: normala(P, i).dot(Vector((1, 0))))
L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
s0 = 0.3 if u.y > 0 else L - 6.8                          # južni kraj zida
for s in (s0, s0 + 3.25, s0 + 6.5):
    greda(m, tacka(s, 0.0, 3.0), tacka(s, 2.7, 3.0), 0.18, DRVO)
    greda(m, tacka(s, 2.7, 0.0), tacka(s, 2.7, 3.0), 0.14, DRVO)
greda(m, tacka(s0, 2.7, 3.0), tacka(s0 + 6.5, 2.7, 3.0), 0.16, DRVO)
obje_strane(m, [tacka(s0 - 0.4, 3.45, 0.05), tacka(s0 + 6.9, 3.45, 0.05),
                tacka(s0 + 6.9, 2.78, 3.5), tacka(s0 - 0.4, 2.78, 3.5)], boja('#4d423c'))

# stara kuća na dnu ulice
stara('w1080915302', 3.1, boja('#d8ccaa'), boja('#a8987a'), boja('#7a4636'), 4.0, 2.8, False)

m.objekat(col, kit.mat_atribut('Stanična · boje', 0.8))
log('Stanična: stara stanica i kuća')
