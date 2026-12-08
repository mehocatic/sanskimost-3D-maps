# Faza znamenitosti (generator): Bosnia Granit u industrijskoj zoni Šejkovača, po Street Viewu i
# fotografiji s Google Mapa: svijetlosiva hala s plavim rubom krova, velika staklena stijena u plavom
# okviru na pročelju prema cesti, solarni paneli na krovu, tri jarbola, ograda i plac s kamenom.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Bosnia Granit'); m = kit.Mreza('Bosnia Granit'); rnd = random.Random(31)
PANEL = boja('#c9ced2'); FUGA = boja('#a7adb2'); PLAVA = boja('#1f4f9a'); STAKLO = boja('#22344a')
BIJELO = boja('#eef0ef'); SOKL = boja('#8f9193'); METAL = boja('#8e9498'); KROV = boja('#b9bec2')
SOLAR = boja('#26334f'); SLJUNAK = boja('#b9b3a4')

P = tlocrt('w686399797'); z0 = min(zt(p.x, p.y) for p in P); H = 10.0
# pročelje gleda prema cesti (jugozapad)
cilj = Vector((-0.8, -0.6)).normalized()
pr = max(range(len(P)), key=lambda i: normala(P, i).dot(cilj))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 0.5, SOKL); ploha(0, L, 0.5, H, PANEL)
    s = 3.0
    while s < L - 0.5: ploha(s - 0.03, s + 0.03, 0.5, H - 0.3, FUGA, 0.02); s += 3.0
    blok(L / 2, H - 0.05, L + 0.3, 0.2, 0.3, PLAVA, -0.05)
    if i == (pr + 1) % len(P) or i == (pr - 1) % len(P):          # trake prozora na bočnim stranama
        ploha(1.5, L * 0.55, 5.2, 7.4, STAKLO, 0.06)
        s = 1.5
        while s <= L * 0.55: ploha(s - 0.05, s + 0.05, 5.2, 7.4, BIJELO, 0.08); s += 2.2

# staklena stijena: gledano s ceste od otprilike petine do dvije trećine širine
L, u, n, blok, ploha, tacka = lice(P, m, pr, z0)
od, do = L * 0.17, L * 0.67
ploha(od, do, 0.1, 6.9, STAKLO, 0.06)
br = int((do - od) / 2.0)
for j in range(br + 1):
    s = od + (do - od) * j / br; ploha(s - 0.08, s + 0.08, 0.1, 6.9, PLAVA, 0.09)
for z in (0.1, 2.4, 3.9, 5.4, 6.9): ploha(od, do, z - 0.08, z + 0.08, PLAVA, 0.1)
ulaz = od + (do - od) * 0.86
ploha(ulaz - 1.2, ulaz + 1.2, 0.05, 2.7, BIJELO, 0.12); ploha(ulaz - 1.05, ulaz + 1.05, 0.1, 2.55, STAKLO, 0.14)
ploha(ulaz - 0.04, ulaz + 0.04, 0.1, 2.55, BIJELO, 0.16)
ploha(0.4, od - 0.3, 0.5, 6.9, boja('#dfe3e4'), 0.05)               # svijetli ostakljeni dio lijevo
for j in range(1, 5): s = 0.4 + (od - 0.7) * j / 5; ploha(s - 0.04, s + 0.04, 0.5, 6.9, METAL, 0.07)
blok(L * 0.82, 7.4, 11.0, 0.14, 1.7, BIJELO, 0.04)
tekst(col, 'Natpis Bosnia Granit', 'BOSNIA GRANIT', tacka(L * 0.82, 8.25, 0.34), n, 1.2, 10.4, tuple(PLAVA), 2.0)

# kontejner uz desni kraj pročelja
blok(L * 0.84, 0.1, 6.0, 2.4, 2.7, BIJELO, 1.2)
for ds in (-1.9, 0.0, 1.9):
    ploha(L * 0.84 + ds - 0.65, L * 0.84 + ds + 0.65, 1.0, 2.3, STAKLO, 3.63)
blok(L * 0.84, 2.8, 6.2, 2.5, 0.12, SOKL, 1.15)

# ravan krov s redovima solarnih panela
ploha_krova(m, P, z0 + H, KROV)
a_, b_ = P[pr], P[(pr + 1) % len(P)]; uu = (b_ - a_).normalized(); nn = normala(P, pr); ang = math.atan2(uu.y, uu.x)
sirina = (b_ - a_).length; dubina = max((p - a_).dot(-nn) for p in P)
d = 4.0
while d < dubina - 3.0:
    s = 4.0
    while s < sirina - 4.0:
        q = a_ + uu * (s + 1.5) - nn * d
        m.kutija(q.x, q.y, z0 + H + 0.12, 3.0, 1.7, 0.14, ang, SOLAR)
        s += 3.4
    d += 3.1

def uv(s, v):
    q = a_ + uu * s + nn * v; return q

# plac pred halom: šljunak, ploče i blokovi, bijeli nadgrobni spomenici i vreće
plac = smjer_ccw([uv(-4, 0.3), uv(sirina + 4, 0.3), uv(sirina + 4, 17), uv(-4, 17)])
ocisti_zelenilo(lambda t: unutra(plac, t))
ploha_po_terenu(m, plac, lambda p: zt(p.x, p.y) + 0.07, SLJUNAK, 2.0)
KAMEN = [boja(h) for h in ('#6d6a68', '#9b9794', '#3f3d3f', '#a4796a', '#c8c4bd')]
for j in range(16):                                        # uspravne ploče granita, lijeva polovina
    q = uv(1.5 + j * 1.15, 5.0 + (j % 3) * 1.4); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z + 0.1, 0.85, 0.22, 1.3 + (j % 4) * 0.25, ang, KAMEN[j % 5])
for j in range(26):                                        # bijeli nišani i spomenici, desna polovina
    q = uv(sirina * 0.6 + (j % 13) * 1.35, 9.0 + (j // 13) * 2.2); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z + 0.1, 0.6, 0.35, 0.2, ang, SOKL)
    m.kutija(q.x, q.y, z + 0.3, 0.34, 0.2, 0.8 + (j % 3) * 0.25, ang, boja('#eae8e1') if j % 4 else KAMEN[2])
for j in range(5):                                         # velike bijele vreće
    q = uv(7.0 + j * 1.5 + rnd.uniform(-0.3, 0.3), 14.0 + rnd.uniform(-0.5, 0.5))
    m.kutija(q.x, q.y, zt(q.x, q.y), 1.2, 1.1, 0.9, ang + rnd.uniform(-0.4, 0.4), boja('#dddbd4'))
for j in range(12):                                        # složeni blokovi uz bočni rub placa
    q = uv(sirina + 1.5 - (j % 3) * 2.2, 2.0 + (j // 3) * 2.0)
    m.kutija(q.x, q.y, zt(q.x, q.y), 1.7, 1.3, 0.7 + (j % 3) * 0.3, ang + 0.1 * (j % 4), KAMEN[j % 5])

# ograda uz prednji rub, s otvorom za ulaz
s = -4.0
while s < sirina + 3.9:
    if not sirina * 0.44 < s < sirina * 0.56:
        a, b = uv(s, 17.4), uv(min(s + 2.5, sirina + 4), 17.4); za, zb = zt(a.x, a.y), zt(b.x, b.y)
        greda(m, (a.x, a.y, za), (a.x, a.y, za + 1.5), 0.12, METAL)
        for h in (0.35, 1.3): greda(m, (a.x, a.y, za + h), (b.x, b.y, zb + h), 0.06, METAL)
        for k_ in range(1, 8):
            q = a.lerp(b, k_ / 8); zq = za + (zb - za) * k_ / 8
            greda(m, (q.x, q.y, zq + 0.3), (q.x, q.y, zq + 1.4), 0.04, METAL)
    s += 2.5

# tri jarbola: zastava BiH, njemačka i firmina bijela
def jarbol(s, pojasevi):
    q = uv(s, 15.6); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 0.16, 0.16, 11.0, ang, METAL)
    r = q + uu * 0.7
    for j, rgb in enumerate(pojasevi):
        m.kutija(r.x, r.y, z + 10.2 - (j + 1) * 3.6 / len(pojasevi), 1.2, 0.08, 3.6 / len(pojasevi), ang, rgb)
jarbol(1.0, [PLAVA, boja('#f0c419'), PLAVA])
jarbol(3.2, [boja('#1c1c1c'), boja('#c22a22'), boja('#e8b823')])
jarbol(5.4, [BIJELO, PLAVA, BIJELO])

m.objekat(col, kit.mat_atribut('Bosnia Granit · boje', 0.7))
log('Bosnia Granit: hala %.0f x %.0f m' % (sirina, dubina))
