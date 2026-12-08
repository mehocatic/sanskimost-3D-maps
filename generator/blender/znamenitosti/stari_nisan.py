# Faza znamenitosti (generator): drevni kameni nišan uz Sanu sjeverno od grada (OSM n7176728466).
# Položaj je iz OSM-a; fotografija nema, pa su izgled (visoki stariji nišan s turbanom i niži uz noge),
# drvena ograda, tabla i staza do makadama procjena. Nišan je malo uvećan da se vidi na karti.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Drevni nišan'); m = kit.Mreza('Drevni nišan'); rnd = random.Random(7)
KAMEN = boja('#cfcabb'); SJENA = boja('#a9a492'); LISAJ = boja('#9c9f78'); DRVO = boja('#7a5636')
ZEMLJA = boja('#b3a58a'); SLJUNAK = boja('#c6bba2'); TAMNO = boja('#3a3a36')

C = B((393.0, -1384.6)); z = zt(C.x, C.y)
ocisti_zelenilo(lambda t: (t - C).length < 9.0)
krug = smjer_ccw([C + Vector((math.cos(i * math.tau / 20), math.sin(i * math.tau / 20))) * 4.6 for i in range(20)])
ploha_po_terenu(m, krug, lambda p: zt(p.x, p.y) + 0.32, ZEMLJA, 0.5)

def prsten(c, r, h, nagib, br=8):
    return [(c.x + r * math.cos((i + 0.5) * math.tau / br) + nagib * (h - z), c.y + r * math.sin((i + 0.5) * math.tau / br), h)
            for i in range(br)]

def tijelo(c, nivoi, rgb, nagib, br=8):
    """kameni stub od prstenova (visina nad tlom, poluprečnik), blago nagnut"""
    for (h0, r0), (h1, r1) in zip(nivoi[:-1], nivoi[1:]):
        a, b = prsten(c, r0, z + h0, nagib, br), prsten(c, r1, z + h1, nagib, br)
        for i in range(br): m.poly([a[i], a[(i + 1) % br], b[(i + 1) % br], b[i]], rgb)
    m.poly(prsten(c, nivoi[-1][1], z + nivoi[-1][0], nagib, br), rgb)

# bašluk (uzglavni nišan): osmostrani stub, vrat i turban s naborima
g = C + Vector((-0.9, 0.0))
m.kutija(g.x, g.y, z - 0.1, 1.15, 1.15, 0.45, 0.2, SJENA)
tijelo(g, [(0.3, 0.40), (2.15, 0.34), (2.3, 0.24), (2.5, 0.24)], KAMEN, 0.07)
tijelo(g, [(2.5, 0.30), (2.62, 0.52), (2.8, 0.46), (2.9, 0.57), (3.1, 0.50), (3.22, 0.55), (3.45, 0.36), (3.62, 0.14)], KAMEN, 0.07, 10)
tijelo(g, [(0.3, 0.41), (0.9, 0.40)], LISAJ, 0.07)
# čeonik uz noge: niži, nagnut na drugu stranu
f = C + Vector((1.7, 0.15))
m.kutija(f.x, f.y, z - 0.1, 0.8, 0.8, 0.35, -0.1, SJENA)
tijelo(f, [(0.2, 0.30), (1.35, 0.26), (1.6, 0.05)], KAMEN, -0.12, 4)
tijelo(f, [(0.2, 0.31), (0.55, 0.30)], LISAJ, -0.12, 4)
for _ in range(9):                                          # kamenje oko mezara
    q = C + Vector((rnd.uniform(-1.8, 2.4), rnd.choice((-1, 1)) * rnd.uniform(0.7, 1.0)))
    m.kutija(q.x, q.y, zt(q.x, q.y), rnd.uniform(0.35, 0.8), rnd.uniform(0.3, 0.5), rnd.uniform(0.15, 0.3), rnd.uniform(-0.5, 0.5), SJENA)

# drvena ograda s otvorom prema sjeveru, gdje dolazi staza
br = 22
for i in range(br):
    a0, a1 = i * math.tau / br, (i + 1) * math.tau / br
    a = C + Vector((math.cos(a0), math.sin(a0))) * 4.5; b = C + Vector((math.cos(a1), math.sin(a1))) * 4.5
    za, zb = zt(a.x, a.y), zt(b.x, b.y)
    greda(m, (a.x, a.y, za), (a.x, a.y, za + 1.05), 0.16, DRVO)
    if 1.2 < (a0 + a1) / 2 < 1.95: continue
    for h in (0.55, 0.9): greda(m, (a.x, a.y, za + h), (b.x, b.y, zb + h), 0.09, DRVO)

# informativna tabla uz ulaz
t = C + Vector((2.2, 4.8)); zz = zt(t.x, t.y)
for dx in (-0.55, 0.55): greda(m, (t.x + dx, t.y, zz), (t.x + dx, t.y, zz + 1.5), 0.1, DRVO)
m.kutija(t.x, t.y, zz + 0.9, 1.35, 0.1, 0.75, 0.0, boja('#2f5a3f'))
tekst(col, 'Natpis nišan', 'DREVNI NIŠAN', (t.x, t.y + 0.12, zz + 1.27), Vector((0, 1)), 0.2, 1.2, tuple(boja('#f0eee4')))

# staza do najbliže tačke makadama sjeverno
ceste_ = citaj(izlaz(o['ime'], 'ceste.json'))
ulaz = C + Vector((0.0, 4.4)); naj = None
for r in ceste_:
    for p in r['tacke']:
        q = B(p[:2]); d = (q - ulaz).length
        if naj is None or d < naj[0]: naj = (d, q)
if naj and naj[0] < 80:
    kraj = naj[1]; u = (kraj - ulaz).normalized(); v = Vector((-u.y, u.x)) * 0.7
    S = smjer_ccw([ulaz - v, kraj - v, kraj + v, ulaz + v])
    ocisti_zelenilo(lambda t: unutra(S, t))
    ploha_po_terenu(m, S, lambda p: zt(p.x, p.y) + 0.14, SLJUNAK, 0.9)

m.objekat(col, kit.mat_atribut('Drevni nišan · boje', 0.9))
log('drevni nišan: do puta %.0f m' % (naj[0] if naj else -1))
