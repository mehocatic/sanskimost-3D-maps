# Faza znamenitosti (generator): okolina Šehidskog spomen-obilježja Lijeva obala (sam spomenik dolazi iz
# Centar.blend, modul iz_centra). Po Street Viewu: raskrsnica Mahale i Ulice Muhameda Ćehajića, popločan
# ugao oko spomenika, crna kovana ograda i zelenilo iza njega. Ovdje se sastaju ceste iz Centar.blend i
# iz generatora pa je ostajala rupa u kolovozu; modul je pokriva asfaltom.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Lijeva obala · okolina spomenika'); rnd = random.Random(19)
asf = kit.Mreza('Lijeva obala · kolovoz'); m = kit.Mreza('Lijeva obala · uređenje')
ASFALT = kit.boja('asfalt'); PLOCE = boja('#a8735f'); RUB = boja('#cfcabd'); TAMNO = boja('#26272a')
GRM = boja('#3f6a33'); GRM_S = boja('#56813d')

# --- kolovoz i trotoar po osama iz ceste.json, samo na spoju ----------------------------------------
SPOJ = B((-108.0, 545.0)); DOMET = 42.0
ceste_ = [r for r in citaj(izlaz(o['ime'], 'ceste.json')) if r['id'] in ('w41072320', 'w41072327', 'w208037597')]

def traka(mreza, tacke, od, do, dz, rgb):
    """traka uz osu između bočnih odmaka od i do"""
    for i in range(len(tacke) - 1):
        a, b = tacke[i], tacke[i + 1]
        def bok(j):
            d = tacke[min(j + 1, len(tacke) - 1)] - tacke[max(j - 1, 0)]
            return Vector((-d.y, d.x)).normalized()
        na, nb = bok(i), bok(i + 1)
        q = [a + na * od, b + nb * od, b + nb * do, a + na * do]
        if (q[1] - q[0]).cross(q[3] - q[0]) < 0: q.reverse()
        mreza.poly([(p.x, p.y, zt(p.x, p.y) + dz) for p in q], rgb)

ose = []
for r in ceste_:
    t = [B(p[:2]) for p in r['tacke']]
    t = [p for p in t if (p - SPOJ).length < DOMET]
    if len(t) > 1: ose.append((t, r['sirina'] / 2))
for j, (t, pola) in enumerate(ose):
    traka(asf, t, -pola - 0.1, pola + 0.1, 0.085 + j * 0.003, ASFALT)

def na_kolovozu(p, dodatak=0.2):
    for t, pola in ose:
        for a, b in zip(t, t[1:]):
            d = b - a
            s = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
            if (p - a - d * s).length < pola + dodatak: return True
    return False

# --- popločan ugao oko spomenika, u klinu između Mahale i Ćehajića (kolovoz leži preko ruba) -------
SPOMENIK = B((-113.0, 548.0))
UGAO = smjer_ccw([B(p) for p in ((-111.6, 541.0), (-103.6, 557.0), (-111.5, 562.0), (-119.0, 558.0), (-117.0, 546.0))])
ocisti_zelenilo(lambda t: unutra(UGAO, t) or (t - SPOMENIK).length < 7.0)
ploha_po_terenu(m, UGAO, lambda p: zt(p.x, p.y) + 0.06, PLOCE, 1.2)

