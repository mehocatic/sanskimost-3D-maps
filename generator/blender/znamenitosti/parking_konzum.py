# Faza znamenitosti (generator): parking kod Konzuma i Megacentra, po Street Viewu i satelitu: tamni
# asfalt bez trave, bijele linije mjesta, dva reda auta, ivičnjak i betonske žardinjere uz cestu.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['parking_konzum']; col = kolekcija('Parking kod Konzuma (asfalt)')
P = [B(p) for p in K['tlocrt']]
a, b = B(K['rub_ceste'][0]), B(K['rub_ceste'][1])
u = (b - a).normalized(); v = Vector((-u.y, u.x))
if v.dot(sum(P, Vector((0, 0))) / len(P) - a) < 0: v = -v        # v ide od ceste prema Konzumu
LD = (b - a).length; ang = math.atan2(u.y, u.x)
ASFALT = boja('#55575b'); LINIJA = boja('#e6e4da'); IVIC = boja('#c4c1b8')
KOTA = K['kota'] - k['z_ref']
def zp(p): return max(zt(p.x, p.y) + 0.07, KOTA)
m = kit.Mreza('Parking Konzum'); rnd = random.Random(11)
ploha_po_terenu(m, P, zp, ASFALT, 2.0)
def crta(p, duz, sir, kut):
    ca, sa = Vector((math.cos(kut), math.sin(kut))), Vector((-math.sin(kut), math.cos(kut)))
    q = [p + ca * (duz / 2 * s) + sa * (sir / 2 * t) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.poly([(t.x, t.y, zp(p) + 0.02) for t in q], LINIJA)

kut_v = math.atan2(v.y, v.x); mjesta = auta = 0
for v0 in K['redovi']:
    s = 1.0
    while s < LD - 1.0:
        p = a + u * s + v * (v0 + 2.5)
        if all(unutra(P, p + v * t + u * w) for t in (-2.3, 2.3) for w in (-1.2, 1.2)):
            crta(p - u * 1.3, 4.8, 0.11, kut_v)
            if not unutra(P, p + u * 2.6): crta(p + u * 1.3, 4.8, 0.11, kut_v)
            mjesta += 1
            if rnd.random() < 0.78:
                auto(m, p + v * rnd.uniform(-0.15, 0.15), kut_v + (math.pi if rnd.random() < 0.5 else 0), zp(p), rnd.choice(AUTA)); auta += 1
        s += 2.6
for s in range(1, int(LD) - 1):                                   # ivičnjak i žardinjere uz cestu
    p = a + u * s + v * 0.15
    m.kutija(p.x, p.y, zp(p) - 0.1, 1.05, 0.3, 0.26, ang, IVIC)
    if s % 5 == 2:
        q = a + u * s + v * 0.75
        m.kutija(q.x, q.y, zp(q), 1.5, 0.55, 0.45, ang, boja('#dedcd4'))
        m.kutija(q.x, q.y, zp(q) + 0.45, 1.3, 0.4, 0.3, ang, boja('#4f7a35'))
for x, z_ in K['svjetiljke']:
    p = B((x, z_))
    e = D.objects.new('Svjetiljka parkinga', None); col.objects.link(e); e.location = (p.x, p.y, zp(p))
    m.kutija(p.x, p.y, zp(p), 0.2, 0.2, 6.5, 0.0, boja('#5a5e64'))
    m.kutija(p.x, p.y, zp(p) + 6.5, 0.6, 0.6, 0.18, 0.0, boja('#e9e7dd'))
m.objekat(col, kit.mat_atribut('Parking Konzum · boje', 0.8))
log('Parking kod Konzuma: %d mjesta, %d auta' % (mjesta, auta))
