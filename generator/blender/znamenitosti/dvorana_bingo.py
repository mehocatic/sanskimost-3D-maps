# Faza znamenitosti (generator): okolina Gradske sportske dvorane i Bingo (satelit i fotografije s
# Google Mapa).
# - ispred dvorane (zapadno i južno) nema šume: betonske ploče s fugama kod ulaza, travnati kvadrati
#   u betonskoj mreži na sjeverozapadu, popločano oko okrugle zgrade
# - Bingo: prizemni supermarket sa svijetlom atikom i zelenim natpisom SUPERMARKET, kafić s crvenom
#   tendom; iza njega bijela zgrada od 6 spratova sa zelenim krilom i velikim Bingo znakom
# - veliki asfaltirani parking južno od Binga s linijama, autima, svjetiljkama i zastavama
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Dvorana i Bingo')
rnd = random.Random(171)
m = kit.Mreza('Dvorana i Bingo')

STAKLO = boja('#4d6072'); BIJELO = boja('#ecebe6'); ATIKA = boja('#d9dbd8'); TAMNO = boja('#2e3030')
KROV = boja('#9a9b97'); KROV_T = boja('#6f7173'); ZELENA = boja('#3fa54a'); ZELENA_T = boja('#1d6b3c')
CRVENA = boja('#c22f28'); LIM = boja('#aeb2b5'); BETON = boja('#bdb9b0'); BETON_T = boja('#a29e95')
FUGA = boja('#85827a'); TRAVA = boja('#6f9a4a'); ASFALT = kit.boja('asfalt'); LINIJA = kit.boja('oznaka')

def pod(pts, rgb, dz, korak=1.5):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def pravougaonik(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

def crta(a, b, sir, rgb, dz):
    """tanka traka od a do b (lokalne tačke), prati teren"""
    a, b = B(a), B(b); d = b - a
    n = Vector((-d.y, d.x)).normalized() * sir / 2; k_ = max(1, int(d.length / 2))
    for i in range(k_):
        p, q = a + d * (i / k_), a + d * ((i + 1) / k_)
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p - n, q - n, q + n, p + n)], rgb)

def zidovi(P, z0, za, zb, rgb):
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0); ploha(0, L, za, zb, rgb)

def strane(P, z0, najmanje=2.0):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (normala(P, i),) + r

def zastava(p, rgb):
    z = zt(p.x, p.y)
    greda(m, (p.x, p.y, z), (p.x, p.y, z + 8.0), 0.1, LIM)
    obje_strane(m, [(p.x, p.y, z + 7.9), (p.x + 0.9, p.y, z + 7.8), (p.x + 0.9, p.y, z + 5.4), (p.x, p.y, z + 5.6)], rgb)

proto = D.collections.get('Proto · svjetiljka')
def svjetiljka(x, z_, kut):
    if not proto: return
    p = B((x, z_))
    e = D.objects.new('Svjetiljka parking Bingo', None); e.instance_type = 'COLLECTION'; e.instance_collection = proto
    e.location = (p.x, p.y, zt(p.x, p.y)); e.rotation_euler = (0, 0, kut); col.objects.link(e)

def ocisti(P): ocisti_zelenilo(lambda p: unutra(P, p))

# ====================================== ispred sportske dvorane =====================================
ocisti(smjer_ccw([B(p) for p in pravougaonik(-772, -286, -724, -214)]))
ocisti(smjer_ccw([B(p) for p in pravougaonik(-724, -222.5, -668, -214)]))
# betonske ploče kod ulaza
pod(pravougaonik(-750, -283, -724, -214), BETON, 0.1)
for x in range(-750, -723, 4): crta((x, -283), (x, -214), 0.12, FUGA, 0.115)
for z_ in range(-283, -213, 4): crta((-750, z_), (-724, z_), 0.12, FUGA, 0.115)
pod(pravougaonik(-724, -222.5, -668, -215.5), BETON_T, 0.1)
# sjeverozapad: travnati kvadrati u betonskoj mreži
pod(pravougaonik(-771, -283, -750, -250), BETON, 0.1)
for x in (-769.5, -763.0, -756.5):
    for z_ in (-281.0, -273.0, -265.0, -257.0):
        pod(pravougaonik(x, z_, x + 5.0, z_ + 5.5), TRAVA, 0.12)
# popločano oko okrugle zgrade od cigle
pod(pravougaonik(-771, -250, -750, -217), BETON_T, 0.095)
# ulaz u dvoranu: nadstrešnica na zapadnom zidu, stepenik i kante
e = B((-731.5, -252.0)); ze = zt(e.x, e.y)
m.kutija(e.x, e.y, ze + 3.2, 3.4, 9.0, 0.3, 0.0, KROV_T)
for dz_ in (-4.0, 4.0): greda(m, (e.x - 1.5, e.y + dz_, ze), (e.x - 1.5, e.y + dz_, ze + 3.2), 0.16, LIM)
m.kutija(e.x + 0.4, e.y, ze, 3.0, 8.4, 0.22, 0.0, BETON)
m.kutija(e.x + 1.75, e.y, ze + 0.2, 0.12, 4.2, 2.7, 0.0, STAKLO)
for k_ in range(5):                                                    # ograđeni agregati uz zid
    p = B((-731.0, -279.0 + k_ * 3.4)); m.kutija(p.x, p.y, zt(p.x, p.y), 1.6, 2.4, 1.3, 0.0, BIJELO)
for x, z_, ang in ((-744, -262, 1.57), (-744, -259, 1.57), (-744, -251, 1.57), (-740, -230, 0.1), (-737, -230, 0.1)):
    p = B((x, z_)); auto(m, p, ang + 1.57, zt(p.x, p.y) + 0.12, rnd.choice(AUTA))

