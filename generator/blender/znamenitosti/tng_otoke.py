# Faza znamenitosti (generator): trgovina TNG computers na Otokama (Zdena), odmah iza mosta preko potoka Zdene.
# Izvori: Google Street View (august 2024, panorame 3, 6 i 8 Otoke) i Google satelit; tlocrt je OSM w235366233.
# - bijela trospratnica (prizemlje trgovina + dva sprata stanova), crveno-smeđi okviri prozora, balkoni s bijelom ogradom
# - zapadni zabat (prema cesti): izlog s dva velika prozora i staklenim vratima u crvenom okviru, crvena traka s natpisom TNG
# - tamnosmeđi dvovodni krov s prepustom, niskog nagiba, sljeme istok-zapad
# - ispred: niski bijeli zid s cvjetnjacima, crna kovana kapija sa stupovima, šljunak, crvena opeka, reklamni pano na stubovima,
#   nadstrešnica od lima na sjeverozapadu s crnim autom
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('TNG · Otoke')
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('TNG · Otoke')
m = kit.Mreza('TNG · zgrada')

ZID = boja('#ebe9e2'); SOKL = boja('#8e8b85'); KROV = boja('#4d3731'); KROV_R = boja('#3b2a26')
OKVIR = boja('#a9452f'); STAKLO = boja('#46586a'); STAKLO_I = boja('#55738a'); CRVENA = boja('#c3271e'); BIJELA = boja('#f4f3ee')
OGRADA = boja('#ecebe5'); KAPIJA = boja('#1d1e20'); SLJUNAK = boja('#cdc5b3'); OPEKA = boja('#a95f4c'); OPEKA_2 = boja('#97503f')
PANO = boja('#15171a'); ZELENA = boja('#4f9d3a'); LIM = boja('#6f8794'); STUB = boja('#6a6d70'); ZELENILO = boja('#4a7a30')

P = tlocrt('w235366233')
zmin = min(zt(p.x, p.y) for p in P)
z0 = max(zt(p.x, p.y) for p in P if p.x < min(q.x for q in P) + 0.5)   # razina prizemlja: tlo uz zapadno pročelje (cesta i dvorište)
DUB = z0 - zmin + 0.5                                                  # zidovi dolje do tla na padini prema potoku
ETAZA = (3.2, 2.9, 2.9); H = sum(ETAZA); E1 = ETAZA[0]; E2 = E1 + ETAZA[1]

def rub(smjer):
    """stranica tlocrta čija vanjska normala najbolje gleda u smjer (x, y u Blenderu), uz dužinu kao težinu"""
    s = Vector(smjer).normalized()
    return max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length * max(0.0, normala(P, i).dot(s)) ** 2)

# --- zidovi, sokl, vijenci ---------------------------------------------------------------------------
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -DUB, H, ZID)
    ploha(0, L, -DUB, 0.55, SOKL, 0.03)
    ploha(0, L, E1 - 0.08, E1 + 0.08, BIJELA, 0.05)
    ploha(0, L, E2 - 0.06, E2 + 0.06, BIJELA, 0.05)

def prozor(ploha, s, za, w, h, rgb_okvir=OKVIR):
    ploha(s - w / 2 - 0.1, s + w / 2 + 0.1, za - 0.1, za + h + 0.1, rgb_okvir, 0.06)
    ploha(s - w / 2, s + w / 2, za, za + h, STAKLO, 0.09)
    ploha(s - 0.025, s + 0.025, za, za + h, rgb_okvir, 0.10)            # srednji štok
    ploha(s - w / 2, s + w / 2, za + h * 0.58, za + h * 0.58 + 0.04, rgb_okvir, 0.10)
    ploha(s - w / 2 - 0.18, s + w / 2 + 0.18, za - 0.14, za - 0.04, BIJELA, 0.14)   # klupica

def balkon(blok, ploha, s, za, sir, dub):
    blok(s, za - 0.18, sir, dub, 0.18, BIJELA)                          # ploča
    blok(s, za, sir, 0.07, 1.05, BIJELA, dub - 0.07)                    # čelna ograda
    for d in (-1, 1): blok(s + d * (sir / 2 - 0.035), za, 0.07, dub, 1.05, BIJELA)

# --- zapadno pročelje (zabat prema cesti): izlog, vrata, natpis ------------------------------------------
iw = rub((-1, 0)); L, u, n, blok, ploha, tacka = lice(P, m, iw, z0)
# crveno-bijeli okvir izloga; s teče od juga prema sjeveru ili obrnuto, zato mjere uzimam od sredine
sr = L / 2
for s0, s1 in ((sr - 3.4, sr - 0.7), (sr + 0.9, sr + 3.4)):
    ploha(s0 - 0.1, s1 + 0.1, 0.35, 2.55, CRVENA, 0.06)
    ploha(s0, s1, 0.5, 2.4, STAKLO_I, 0.09)
    ploha((s0 + s1) / 2 - 0.03, (s0 + s1) / 2 + 0.03, 0.5, 2.4, CRVENA, 0.10)
ploha(sr - 0.6, sr + 0.6, 0.0, 2.4, CRVENA, 0.06); ploha(sr - 0.5, sr + 0.5, 0.1, 2.3, STAKLO, 0.10)     # vrata
ploha(sr - 3.9, sr + 3.9, 2.6, 3.15, CRVENA, 0.12)                                                      # crvena traka s natpisom
tekst(col, 'TNG · natpis', 'TNG', (tacka(sr, 2.88, 0.2)[0], tacka(sr, 2.88, 0.2)[1], z0 + 2.88), n, 0.42, 2.0, BIJELA)
blok(sr, 2.95, 2.0, 1.0, 0.1, SOKL, 0.0)                                                          # nadstrešak iznad vrata
# gornji katovi
for e, za in ((1, E1 + 0.9), (2, E2 + 0.9)):
    prozor(ploha, 4.5, za, 1.1, 1.35); prozor(ploha, 6.4, za, 1.1, 1.35)
balkon(blok, ploha, 1.6, E1 + 0.02, 2.4, 1.3)
balkon(blok, ploha, 1.6, E2 + 0.02, 2.4, 1.3)

# --- sjeverno pročelje (dugo, sa balkonima) -------------------------------------------------------------
ins = rub((0, 1)); L, u, n, blok, ploha, tacka = lice(P, m, ins, z0)
for s0, s1 in ((1.0, 3.2), (4.6, 6.8)):                       # izlog uz uglove prizemlja
    ploha(s0 - 0.1, s1 + 0.1, 0.35, 2.55, CRVENA, 0.06); ploha(s0, s1, 0.5, 2.4, STAKLO_I, 0.09)
for s in (2.2, 7.6, 11.0):
    prozor(ploha, s, E1 + 0.9, 1.3, 1.35); prozor(ploha, s, E2 + 0.9, 1.3, 1.35)
balkon(blok, ploha, 5.2, E1 + 0.02, 3.2, 1.4); balkon(blok, ploha, 5.2, E2 + 0.02, 3.2, 1.4)
prozor(ploha, 9.3, 1.0, 1.0, 1.1)

# --- istočno i južno pročelje -------------------------------------------------------------------------
ie = rub((1, 0)); L, u, n, blok, ploha, tacka = lice(P, m, ie, z0)
for s in (L * 0.3, L * 0.7):
    for za in (1.0, E1 + 0.9, E2 + 0.9): prozor(ploha, s, za, 1.1, 1.3)
iz = rub((0, -1)); L, u, n, blok, ploha, tacka = lice(P, m, iz, z0)
for s in (L * 0.25, L * 0.55, L * 0.85):
    for za in (1.0, E1 + 0.9, E2 + 0.9): prozor(ploha, s, za, 1.2, 1.3)
for i in range(len(P)):                                       # uvučeni ugao (kapija): prozori na zidu uz dvorište
    if i in (iw, ins, ie, iz): continue
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    if L > 2.0:
        for za in (E1 + 0.9, E2 + 0.9): prozor(ploha, L / 2, za, 1.1, 1.3)

# --- krov: dvovodni, sljeme duž x, prepust --------------------------------------------------------------
xa, xb = min(p.x for p in P), max(p.x for p in P); ya, yb = min(p.y for p in P), max(p.y for p in P)
ys = (ya + yb) / 2; RIS = 2.7; PRE = 0.5
for sj, (yr, yv) in ((1, (yb + PRE, ys)), (-1, (ya - PRE, ys))):
    m.poly([(xa - PRE, yr, z0 + H - 0.5), (xb + PRE, yr, z0 + H - 0.5), (xb + PRE, yv, z0 + H + RIS), (xa - PRE, yv, z0 + H + RIS)][::sj], KROV)
    m.poly([(xa - PRE, yr, z0 + H - 0.62), (xb + PRE, yr, z0 + H - 0.62), (xb + PRE, yr, z0 + H - 0.5), (xa - PRE, yr, z0 + H - 0.5)][::sj], KROV_R)
for x, sm in ((xa, -1), (xb, 1)):                              # zabati
    tri = [(x, yb, z0 + H), (x, ya, z0 + H), (x, ys, z0 + H + RIS * (1 - PRE * 0.0) - 0.0)]
    m.poly(tri if sm > 0 else tri[::-1], ZID)
    m.kutija(x - 0.0, ys, z0 + H + RIS - 0.12, 0.2, 0.2, 0.2, 0, KROV_R)
for i in range(int(2)):
    pass
m.kutija(xb - 2.2, ys + 1.2, z0 + H + 1.0, 0.7, 0.7, 2.2, 0.0, SOKL)       # dimnjak
# donja ploha strehe (da prepust nije proziran)
m.poly([(xa - PRE, ya - PRE, z0 + H - 0.5), (xb + PRE, ya - PRE, z0 + H - 0.5), (xb + PRE, yb + PRE, z0 + H - 0.5), (xa - PRE, yb + PRE, z0 + H - 0.5)], KROV_R)

# --- ispred zgrade: tlo, ograda, kapija, pano, nadstrešnica ------------------------------------------------
tlo = kit.Mreza('TNG · okoliš')
def pod(pts, rgb, dz=0.05):
    ploha_po_terenu(tlo, [Vector(p) for p in pts], lambda t: zt(t.x, t.y) + dz, rgb)
xw = xa                                                        # zapadna ivica zgrade
pod([(xw - 11.5, -89.5), (xw - 1.0, -89.5), (xw - 1.0, -75.0), (xw - 11.5, -75.0)], SLJUNAK, 0.05)        # šljunčani plato
pod([(xw - 8.6, -86.6), (xw - 3.2, -86.6), (xw - 3.2, -80.0), (xw - 8.6, -80.0)], OPEKA, 0.07)          # crvena opeka
pod([(xw - 8.6, -80.0), (xw - 6.0, -80.0), (xw - 6.0, -78.0), (xw - 8.6, -78.0)], OPEKA_2, 0.07)
pod([(xw - 1.0, -88.6), (xa + 4.1, -88.6), (xa + 4.1, -83.8), (xw - 1.0, -83.8)], OPEKA_2, 0.07)         # dvorište iza kapije

def zid_niski(a, b, vis=0.9, deb=0.28, rgb=OGRADA):
    a, b = Vector(a), Vector(b); d = b - a; ang = math.atan2(d.y, d.x); br = max(1, int(d.length / 1.5))
    for i in range(br):
        c = a + d * ((i + 0.5) / br); m.kutija(c.x, c.y, zt(c.x, c.y) - 0.1, d.length / br + 0.02, deb, vis + 0.1, ang, rgb)
def stupic(p, vis=1.35):
    m.kutija(p[0], p[1], zt(p[0], p[1]) - 0.1, 0.42, 0.42, vis + 0.1, 0.0, OGRADA); m.kutija(p[0], p[1], zt(p[0], p[1]) + vis, 0.5, 0.5, 0.1, 0.0, SOKL)
xo = xw - 1.9                                                  # niski bijeli zid ispred izloga
zid_niski((xo, -75.8), (xo, -80.5), 0.75); stupic((xo, -80.7))
zid_niski((xo, -80.7 - 0.0), (xo, -82.4), 0.35)
stupic((xo, -83.0))
for yk in (-83.5, -84.5, -85.5, -86.5):                         # krila kapije (crna kovana)
    m.kutija(xo, yk, zt(xo, yk) + 0.1, 0.05, 0.05, 1.5, 0.0, KAPIJA)
m.kutija(xo, -85.0, zt(xo, -85.0) + 0.25, 0.04, 3.6, 0.05, 0.0, KAPIJA); m.kutija(xo, -85.0, zt(xo, -85.0) + 1.3, 0.04, 3.6, 0.05, 0.0, KAPIJA)
stupic((xo, -87.0))
zid_niski((xo, -87.2), (xo, -89.2), 0.75)
for yc in (-77.0, -79.0, -81.2):                                  # cvjetnjaci i grmlje uz zid
    m.kutija(xo + 0.9, yc, zt(xo + 0.9, yc), 1.3, 0.9, 0.45, 0.0, SOKL)
    m.kutija(xo + 0.9, yc, zt(xo + 0.9, yc) + 0.45, 1.1, 0.7, 0.5, 0.0, ZELENILO)
# reklamni pano na dva stuba (crna ploča sa zelenom trakom), okrenut cesti
px, py = xw - 4.2, -86.2
for dy in (-1.4, 1.4): m.kutija(px, py + dy, zt(px, py + dy) - 0.1, 0.14, 0.14, 3.3, 0.0, STUB)
m.kutija(px - 0.08, py, zt(px, py) + 1.0, 0.1, 3.4, 2.1, 0.0, PANO)
m.kutija(px - 0.14, py, zt(px, py) + 1.15, 0.04, 3.1, 0.55, 0.0, ZELENA)
m.kutija(px - 0.14, py + 0.4, zt(px, py) + 1.85, 0.04, 2.2, 0.6, 0.0, BIJELA)
tekst(col, 'TNG · pano natpis', 'TNG computers', (px - 0.2, py, zt(px, py) + 2.6), Vector((-1, 0)), 0.38, 2.9, BIJELA)
# nadstrešnica sjeverozapadno: stubovi i limeni krov, ispod crno auto
cx0, cx1, cy0, cy1 = xw - 7.0, xw - 2.6, -74.5, -70.0
for x in (cx0, cx1):
    for y in (cy0, cy1): m.kutija(x, y, zt(x, y) - 0.1, 0.1, 0.1, 2.6, 0.0, STUB)
m.poly([(cx0 - 0.3, cy0 + 0.3, zt(cx0, cy0) + 2.5), (cx1 + 0.3, cy0 + 0.3, zt(cx0, cy0) + 2.5), (cx1 + 0.3, cy1 - 0.3, zt(cx0, cy0) + 2.9), (cx0 - 0.3, cy1 - 0.3, zt(cx0, cy0) + 2.9)], LIM)
m.poly([(cx0 - 0.3, cy1 - 0.3, zt(cx0, cy0) + 2.9), (cx1 + 0.3, cy1 - 0.3, zt(cx0, cy0) + 2.9), (cx1 + 0.3, cy0 + 0.3, zt(cx0, cy0) + 2.5), (cx0 - 0.3, cy0 + 0.3, zt(cx0, cy0) + 2.5)], LIM)
auto(m, Vector(((cx0 + cx1) / 2, (cy0 + cy1) / 2)), math.pi / 2, zt(cx0, cy0), boja('#14161a'))

m.objekat(col, kit.mat_atribut('TNG · zgrada', 0.75))
tlo.objekat(col, kit.mat_atribut('TNG · okoliš', 0.95))
log('TNG · Otoke', 'visina', H, 'ploha', len(m.f))
