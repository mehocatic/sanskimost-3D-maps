# Faza znamenitosti (generator): Vatrogasni dom Sanski Most u ulici 17. VKB, po Street Viewu: garaže
# boje breskve s natpisom i sivim rolo vratima, ružičasti sprat s nizom prozora, visoki betonski
# toranj za sušenje crijeva s platformama i stepenicama, žuto krilo s velikim prozorima, asfaltno
# dvorište s crvenim vatrogasnim vozilima i crveno-bijela rampa na ulazu.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['vatrogasni']; col = kolekcija('Vatrogasni dom')
BRESKVA = boja('#eab97c'); ROZA = boja('#e3bfae'); ZUTA = boja('#ead28a'); BIJELO = boja('#efede6')
VRATA = boja('#9a9da1'); STAKLO = boja('#5b6f80'); KROV = boja('#8a8d90'); BETON = boja('#b9b5aa')
TAMNO = boja('#34363a'); CRVENA = boja('#c4201c'); ASFALT = boja('#5a5c60')
m = kit.Mreza('Vatrogasni dom · zgrade')

# --- glavna zgrada s garažama ------------------------------------------------------------------------
P = tlocrt(K['osm']); z0 = min(zt(p.x, p.y) for p in P); G, H = 4.6, 7.8
zapad = B((-1, 0.06)).normalized()
fi = max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length * max(0.0, normala(P, i).dot(zapad)) ** 4)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    if L < 0.25: continue
    ploha(0, L, -0.8, G, BRESKVA); ploha(0, L, G, H, ROZA)
    ploha(0, L, -0.8, 0.4, BETON, 0.04); blok(L / 2, G - 0.12, L + 0.1, 0.2, 0.24, BIJELO)
    br = int(L / 2.4)
    for j in range(br):
        s = L * (j + 0.5) / br
        ploha(s - 0.75, s + 0.75, G + 0.9, G + 2.3, BIJELO, 0.05)
        ploha(s - 0.65, s + 0.65, G + 1.0, G + 2.2, STAKLO, 0.08)
        ploha(s - 0.03, s + 0.03, G + 1.0, G + 2.2, BIJELO, 0.1)
    if i == fi:
        br = max(3, min(5, int(L / 4.4))); w = L / br
        for j in range(br):                                       # rolo vrata garaža
            s = w * (j + 0.5)
            ploha(s - w * 0.43, s + w * 0.43, 0.05, 3.5, BIJELO, 0.05)
            ploha(s - w * 0.39, s + w * 0.39, 0.05, 3.4, VRATA, 0.08)
            z = 0.4
            while z < 3.35: blok(s, z, w * 0.78, 0.03, 0.05, TAMNO, 0.08); z += 0.38
        blok(L / 2, 3.65, L - 0.6, 0.1, 0.85, BRESKVA)
        tekst(col, 'Vatrogasni · natpis', 'VATROGASNI  DOM', tacka(L / 2, 4.07, 0.22), n, 0.8, L - 2.0, boja('#8e1b17'))
    else:
        for j in range(br):
            s = L * (j + 0.5) / br
            ploha(s - 0.6, s + 0.6, 1.1, 2.7, STAKLO, 0.06)
    blok(L / 2, H - 0.2, L + 0.5, 0.35, 0.3, BIJELO)
mansarda(m, P, z0 + H + 0.1, 1.3, 2.2, 0.55, KROV, boja('#9a9d9f'))

# --- žuto krilo s velikim prozorima ------------------------------------------------------------------
P = tlocrt(K['krilo']); z1 = min(zt(p.x, p.y) for p in P)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z1)
    if L < 0.25: continue
    ploha(0, L, -0.8, 5.6, ZUTA); ploha(0, L, -0.8, 0.5, BETON, 0.04)
    br = int(L / 3.2)
    for j in range(br):
        s = L * (j + 0.5) / br
        for za in (0.9, 3.3):
            ploha(s - 1.15, s + 1.15, za, za + 1.7, BIJELO, 0.05)
            ploha(s - 1.03, s + 1.03, za + 0.12, za + 1.58, STAKLO, 0.08)
            ploha(s - 0.04, s + 0.04, za, za + 1.7, BIJELO, 0.1)
    blok(L / 2, 5.45, L + 0.4, 0.3, 0.3, BIJELO)
mansarda(m, P, z1 + 5.7, 0.9, 1.8, 0.4, KROV, boja('#9a9d9f'))

# --- toranj za sušenje crijeva -----------------------------------------------------------------------
c = B(K['toranj']); z = zt(c.x, c.y)
for dx in (-1.5, 1.5):
    for dy in (-1.5, 1.5): m.kutija(c.x + dx, c.y + dy, z - 0.5, 0.45, 0.45, 15.5, 0.0, BETON)
m.kutija(c.x, c.y + 1.5, z, 2.6, 0.2, 14.0, 0.0, BETON)                   # puni zid pozadi
for j, h in enumerate((3.6, 7.0, 10.4, 13.6)):
    m.kutija(c.x, c.y, z + h, 3.9, 3.9, 0.22, 0.0, BETON)
    for d_, sx, sy in (((0, -1.9), 3.9, 0.07), ((-1.9, 0), 0.07, 3.9), ((1.9, 0), 0.07, 3.9)):
        for dz in (0.65, 1.05): m.kutija(c.x + d_[0], c.y + d_[1], z + h + dz, sx, sy, 0.07, 0.0, TAMNO)
    za = h - 3.4 if j else 0.0
    znak = 1 if j % 2 else -1
    for t in range(10):                                                    # kose stepenice
        m.kutija(c.x + znak * (-1.2 + t * 0.27), c.y - 0.6, z + za + (h - za) * (t + 1) / 11, 0.36, 0.9, 0.1, 0.0, TAMNO)
m.kutija(c.x, c.y, z + 15.0, 4.3, 4.3, 0.35, 0.0, KROV)

# --- dvorište, vozila i rampa ------------------------------------------------------------------------
D_ = [B(p) for p in K['dvoriste']]
ploha_po_terenu(m, D_, lambda p: zt(p.x, p.y) + 0.12, ASFALT, 1.6)
for n_, (x, z_, kut) in enumerate(K['vozila']):
    p = B((x, z_)); h = zt(p.x, p.y) + 0.12; u = Vector((math.cos(kut), math.sin(kut)))
    m.kutija(p.x, p.y, h + 0.6, 6.4, 2.4, 0.5, kut, TAMNO)
    q = p - u * 1.0; m.kutija(q.x, q.y, h + 1.1, 4.2, 2.45, 1.7, kut, CRVENA)
    m.kutija(q.x, q.y, h + 1.55, 4.24, 2.49, 0.16, kut, BIJELO)
    q = p + u * 2.25; m.kutija(q.x, q.y, h + 1.1, 1.9, 2.4, 1.0, kut, CRVENA)
    m.kutija(q.x, q.y, h + 2.1, 1.8, 2.34, 0.75, kut, STAKLO); m.kutija(q.x, q.y, h + 2.85, 1.9, 2.4, 0.15, kut, CRVENA)
    rotacija(col, q, kut, h + 3.0, 0.5, trepce=n_ == 0)      # rotacija radi samo na prvom kamionu
    rotacija(col, p - u * 2.95, kut, h + 2.85, 0.8, trepce=n_ == 0)
    for du in (-2.2, -0.7, 2.2):
        r = p + u * du; m.kutija(r.x, r.y, h, 1.0, 2.55, 0.95, kut, boja('#1d1d1f'))
    for dv in (-0.45, 0.45):                                               # ljestve na krovu
        r = p - u * 1.0 + Vector((-u.y, u.x)) * dv; m.kutija(r.x, r.y, h + 2.9, 4.4, 0.1, 0.1, kut, boja('#d9dadc'))
a, b = B(K['rampa'][0]), B(K['rampa'][1]); u = (b - a).normalized(); LR = (b - a).length; ang = math.atan2(u.y, u.x)
h = zt(a.x, a.y)
m.kutija(a.x, a.y, h, 0.4, 0.4, 1.2, ang, BIJELO)
br = int(LR / 0.6)
for j in range(br):
    p = a + u * (LR * (j + 0.5) / br)
    m.kutija(p.x, p.y, h + 1.0, LR / br + 0.02, 0.14, 0.14, ang, CRVENA if j % 2 else BIJELO)
# parking južno od doma (satelit) i prilaz s ulice bez trotoara preko dvorišta
PK = smjer_ccw([B(p) for p in ((-625.3, -70.0), (-590.5, -72.0), (-590.5, -62.0), (-603.0, -61.5), (-626.2, -64.0))])
ocisti_zelenilo(lambda t: unutra(PK, t) or unutra(D_, t))
ploha_po_terenu(m, PK, lambda p: zt(p.x, p.y) + 0.1, boja('#77797c'), 1.6)
for j in range(9):
    x = -619.0 + j * 3.0
    a_, b_ = B((x - 1.5, -69.6)), B((x - 1.5, -64.8))
    v_ = Vector((0.06, 0.0))
    m.poly([(q.x, q.y, zt(q.x, q.y) + 0.14) for q in (a_ - v_, b_ - v_, b_ + v_, a_ + v_)][::-1], boja('#e8e6df'))
    if j % 4 != 2:
        q = B((x, -67.1)); auto(m, q, math.pi / 2, zt(q.x, q.y) + 0.1, AUTA[(j * 5 + 2) % len(AUTA)])
import bmesh
for ime_ in ('Trotoari',):
    ob_ = D.objects.get(ime_)
    if ob_:
        bm = bmesh.new(); bm.from_mesh(ob_.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if unutra(D_, f.calc_center_median().xy) or unutra(PK, f.calc_center_median().xy)], context='FACES')
        bm.to_mesh(ob_.data); bm.free()

m.objekat(col, kit.mat_atribut('Vatrogasni dom · boje', 0.7))
log('Vatrogasni dom: zgrada, krilo, toranj i %d vozila' % len(K['vozila']))
