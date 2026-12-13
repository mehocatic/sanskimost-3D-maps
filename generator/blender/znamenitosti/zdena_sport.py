# Faza znamenitosti (generator): sport i izletište u naselju Zdena (zapadno od grada).
# 1) Stadion NK "Radnički" Zdena (Google Maps "Stadion NK Radnički Zdena", OSM pitch w209092113): travnato
#    igralište ograđeno zelenom mrežom uz Prvomajsku, izlizana trava pred golovima, sjeverno asfaltni teren
#    za mali fudbal. Bez tribina (na satelitu ih nema).
# 2) Ribnjak "Eko riba" uz izvor rijeke Zdene (Google Maps 44.76220, 16.62919): izletište s pastrmskim
#    ribnjakom, drvenim stazama s ogradom uz vodu, drvenim stolovima i klupama pod krem suncobranima na
#    travi i šljunku, vrbama uz vodu. Fotografije korisnika Google Maps (maj 2023, jul 2024).
# Položaji: satelit (Google, 19. nivo, 0,212 m po pikselu) poravnat po OSM cesti i OSM tlocrtima.
# TODO(verify): tačan oblik ograde i veličina terena; raspored stolova i staza na ribnjaku (sjena na satelitu).
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Zdena · stadion i ribnjak')
rnd = random.Random(1952)
m = kit.Mreza('Zdena sport')
tlo = kit.Mreza('Zdena sport · trava'); kit.TRAVNATI.add('Zdena sport · trava')

BIJELO = boja('#eeece5'); CRTA = boja('#e6e6da'); TAMNO = boja('#33353a'); LIM = boja('#9ca0a4')
MREZA = boja('#2c6a3a'); ASFALT = boja('#76787a'); ZEMLJA = boja('#a08a62'); SLJUNAK = boja('#c4b79a')
DRVO = boja('#8c5f34'); DRVO_T = boja('#6d4727'); DRVO_S = boja('#b08a58'); KREM = boja('#e9e2cf')
KAMEN = boja('#8d8a82'); TRAVA_A = boja('#7d9a52'); TRAVA_B = boja('#86a05a')


def lok_s(a, b):
    """piksel snimka stadiona (centar 44,7632 N 16,6358 E, 0,212 m/px) -> lokalno (x, z)"""
    return (-2463.12 + (a - 400) * 0.212, 389.18 + (b - 300) * 0.212)


def lok_e(a, b):
    """piksel snimka ribnjaka (centar 44,7622 N 16,6293 E, 0,212 m/px) -> lokalno (x, z)"""
    return (-2976.27 + (a - 400) * 0.212, 500.38 + (b - 300) * 0.212)


def trava_na(pts, rgb, dz, mreza=None):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(mreza or m, P, lambda t: zt(t.x, t.y) + dz, rgb, 2.5)


def gol(a, b, unazad, vis=2.44, dub=1.7, rgb=BIJELO, mreza=True):
    """gol: stative u lokalnim tačkama a i b, 'unazad' je lokalni smjer od terena"""
    A_, B_ = B(a), B(b); U = Vector((unazad[0], -unazad[1])).normalized()
    top = lambda p, h: (p.x, p.y, zt(p.x, p.y) + h)
    for p in (A_, B_):
        greda(m, top(p, 0), top(p, vis), 0.12, rgb)
        q = p + U * dub
        greda(m, top(p, vis), top(q, vis * 0.7), 0.06, rgb)
        greda(m, top(q, vis * 0.7), top(q, 0), 0.06, rgb)
    greda(m, top(A_, vis), top(B_, vis), 0.12, rgb)
    if mreza:
        n = max(3, int((A_ - B_).length / 0.55))
        for i in range(n + 1):
            p = A_.lerp(B_, i / n)
            greda(m, top(p, vis), top(p + U * dub, vis * 0.7), 0.02, LIM)
            greda(m, top(p + U * dub, vis * 0.7), top(p + U * dub, 0), 0.02, LIM)


def stub_rasvjete(p, vis=9.0):
    q = B(p); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 0.22, 0.22, vis, 0, LIM); m.kutija(q.x, q.y, z + vis, 1.2, 0.4, 0.3, 0.4, TAMNO)


# ================================================ 1. stadion NK Radnički ================================================
OGRADA = [lok_s(208, 142), lok_s(468, 172), lok_s(432, 530), lok_s(152, 547)]
TEREN_P = [lok_s(214, 148), lok_s(462, 177), lok_s(426, 524), lok_s(160, 541)]
ASFALT_P = [lok_s(245, 52), lok_s(458, 78), lok_s(462, 163), lok_s(236, 140)]
ocisti_zelenilo(lambda t: unutra(smjer_ccw([B(p) for p in OGRADA]), t))
ocisti_zelenilo(lambda t: unutra(smjer_ccw([B(p) for p in ASFALT_P]), t))

# travnato igralište: dvije nijanse u prugama, izlizana zemlja pred golovima i po sredini
trava_na(TEREN_P, TRAVA_A, 0.04, tlo)
sj_a, sj_b = Vector(TEREN_P[0]), Vector(TEREN_P[1]); ju_a, ju_b = Vector(TEREN_P[3]), Vector(TEREN_P[2])
for i in range(6):
    t0, t1 = i / 6, (i + 1) / 6
    q = [tuple(sj_a.lerp(ju_a, t0)), tuple(sj_b.lerp(ju_b, t0)), tuple(sj_b.lerp(ju_b, t1)), tuple(sj_a.lerp(ju_a, t1))]
    if i % 2: trava_na(q, TRAVA_B, 0.05, tlo)


def mrlja(c, rs, rt, rgb, dz, n=12):
    pts = [(c[0] + rs * math.cos(i * math.tau / n) * rnd.uniform(0.8, 1.15), c[1] + rt * math.sin(i * math.tau / n) * rnd.uniform(0.8, 1.15)) for i in range(n)]
    trava_na(pts, rgb, dz, tlo)


sredina = ((sj_a + sj_b + ju_a + ju_b) / 4)
sjever = (sj_a + sj_b) / 2; jug = (ju_a + ju_b) / 2
os_ = (jug - sjever).normalized()                                # uzdužna osa igrališta (sjever -> jug), lokalno
poprijeko = Vector((-os_.y, os_.x))
for krajnja, sm in ((sjever, 1), (jug, -1)):
    c = krajnja + os_ * (6.0 * sm)
    mrlja((c.x, c.y), 5.0, 3.5, ZEMLJA, 0.062)
mrlja((sredina.x, sredina.y), 4.0, 3.0, ZEMLJA, 0.063)
for k_ in range(26):
    c = sredina + os_ * rnd.uniform(-22, 22) + poprijeko * rnd.uniform(-8, 8)
    mrlja((c.x, c.y), rnd.uniform(1.0, 2.6), rnd.uniform(0.8, 1.8), boja('#7c8f48'), 0.052 + k_ * 0.0004)

# golovi i ograda (zelena mreža: visoka uz zapadnu stranu s kućama, niža uz ostale)
for krajnja, sm in ((sjever, 1), (jug, -1)):
    c = krajnja + os_ * (1.0 * sm)
    a_, b_ = c - poprijeko * 3.66, c + poprijeko * 3.66
    gol((a_.x, a_.y), (b_.x, b_.y), (-os_.x * sm, -os_.y * sm))
# zapadna ograda staje na tribini (tribina je dio ograde): sjeverni i južni komad
fa, fb = Vector(OGRADA[0]), Vector(OGRADA[3]); fu = (fb - fa).normalized(); fL = (fb - fa).length
TR_OD, TR_DO = 5.0, 44.0                                          # tribina duž ograde (m od sjeverozapadnog ugla)
ograda(m, [OGRADA[0], tuple(fa + fu * (TR_OD - 0.5))], 3.0, MREZA, 2.8, (0.34, 0.67, 1.0), 0.06)
ograda(m, [tuple(fa + fu * (TR_DO + 0.5)), OGRADA[3]], 3.0, MREZA, 2.8, (0.34, 0.67, 1.0), 0.06)
ograda(m, [OGRADA[3], OGRADA[2]], 1.4, MREZA, 2.8, (0.5, 1.0), 0.06)                        # jug
ograda(m, [OGRADA[2], OGRADA[1]], 1.4, MREZA, 2.8, (0.5, 1.0), 0.06)                        # istok
ograda(m, [OGRADA[1], OGRADA[0]], 1.4, MREZA, 2.8, (0.5, 1.0), 0.06)                        # sjever
# visoka mreža iza južnog gola (lopte lete prema kućama)
j0 = jug + poprijeko * -12; j1 = jug + poprijeko * 12
ograda(m, [(j0.x + os_.x * 1.6, j0.y + os_.y * 1.6), (j1.x + os_.x * 1.6, j1.y + os_.y * 1.6)], 5.0, MREZA, 4.0, (0.2, 0.4, 0.6, 0.8, 1.0), 0.03)
# klupe za rezerve uz istočnu stranu
for t in (-0.12, 0.12):
    c = sredina + os_ * (t * 70) + poprijeko * 29.5
    z = zt(*B((c.x, c.y)))
    q = B((c.x, c.y)); ang = math.atan2(-os_.y, os_.x)
    m.kutija(q.x, q.y, z + 0.45, 3.6, 0.45, 0.08, ang, DRVO); m.kutija(q.x, q.y, z, 0.12, 0.4, 0.45, ang, LIM)
    for e in (-1.6, 1.6): m.kutija(q.x + e * math.cos(ang), q.y + e * math.sin(ang), z, 0.12, 0.4, 0.45, ang, LIM)


# ---- natkrivena betonska tribina uz zapadnu stranu igrališta (po snimku korisnika: zelena traka ~39 x 6 m, krov iznad) ----
BET_A = boja('#a8a59b'); BET_B = boja('#9a978d'); BET_C = boja('#b7b4a9'); SPOJ = boja('#6f6d66'); SJED = boja('#2f7a3c'); KROV_Z = boja('#3d8a47'); KROV_R = boja('#2b6a35')
fe = Vector((fu.y, -fu.x))                                        # lokalno: okomito na ogradu, prema igralištu (istok)
ang_t = math.atan2(-fu.y, fu.x)                                   # Blender ugao duž tribine
def tr(u, d, z=None):                                             # u: duž ograde od TR_OD, d: udaljenost od prednje ivice prema zapadu (m)
    q = B(fa + fu * (TR_OD + u) + fe * (0.6 - d)); return q
TL = TR_DO - TR_OD; NT = 5; DT = 1.15
zt0 = min(zt(*tr(u, d)) for u in (0, TL) for d in (0, NT * DT))
for i in range(NT):                                               # betonski stepenici: svaki pokriva cijelu dubinu ispod sebe
    d_c = i * DT + (NT - i) * DT / 2 + 0.0
    hh = 0.35 + (i + 1) * 0.42
    c = tr(TL / 2, i * DT + (NT - i) * DT / 2)
    m.kutija(c.x, c.y, zt0 - 0.3, TL, (NT - i) * DT, hh + 0.3, ang_t, BET_A if i % 2 else BET_B)
    pl = max(2, int(TL / 3.0))                                     # ploče 3 m: razlike u boji i vidljive dilatacije
    for k_ in range(pl):
        u0_ = (k_ + 0.5) * TL / pl; q = tr(u0_, i * DT + 0.02)
        m.kutija(q.x, q.y, zt0 + hh - 0.42, TL / pl - 0.06, 0.04, 0.42, ang_t, (BET_C if (k_ + i) % 3 == 0 else BET_B if (k_ + i) % 3 == 1 else BET_A))
    for k_ in range(pl + 1):
        q = tr(k_ * TL / pl, i * DT + 0.0); m.kutija(q.x, q.y, zt0 + hh - 0.4, 0.05, 0.1, 0.4, ang_t, SPOJ)
    q = tr(TL / 2, i * DT + 0.65)                                  # zelena plastična sjedala
    m.kutija(q.x, q.y, zt0 + hh, TL - 0.8, 0.42, 0.08, ang_t, SJED)
    q = tr(TL / 2, i * DT + 0.96)
    m.kutija(q.x, q.y, zt0 + hh, TL - 0.8, 0.06, 0.4, ang_t, SJED)
for u_ in (0.0, TL):                                              # bočni betonski zidovi
    q = tr(u_, NT * DT / 2); m.kutija(q.x, q.y, zt0 - 0.3, 0.3, NT * DT, 0.35 + NT * 0.42 + 0.9, ang_t, BET_C)
q = tr(TL / 2, NT * DT + 0.1); m.kutija(q.x, q.y, zt0 - 0.3, TL, 0.3, 0.35 + NT * 0.42 + 1.2, ang_t, BET_B)   # zadnji zid
# krov: zelena limena ploča nagnuta prema napred, na čeličnim stubovima
hf, hb = 4.3, 5.3
kp = lambda u, d, h: (*tr(u, d), zt0 + h)
obje_strane(m, [kp(-0.5, -0.8, hf), kp(TL + 0.5, -0.8, hf), kp(TL + 0.5, NT * DT + 0.4, hb), kp(-0.5, NT * DT + 0.4, hb)], KROV_Z)
for e_ in range(int(TL // 6) + 2):
    u_ = min(TL, e_ * TL / max(1, int(TL // 6)))
    q = tr(u_, -0.4); m.kutija(q.x, q.y, zt0 - 0.3, 0.16, 0.16, hf + 0.3, ang_t, LIM)
    greda(m, kp(u_, -0.8, hf - 0.1), kp(u_, NT * DT + 0.4, hb - 0.1), 0.12, KROV_R)
greda(m, kp(-0.5, -0.8, hf - 0.1), kp(TL + 0.5, -0.8, hf - 0.1), 0.14, KROV_R)
ocisti_zelenilo(lambda t: unutra(smjer_ccw([B(fa + fu * (TR_OD - 1) + fe * 1.5), B(fa + fu * (TR_DO + 1) + fe * 1.5), B(fa + fu * (TR_DO + 1) - fe * 8), B(fa + fu * (TR_OD - 1) - fe * 8)]), t))

# asfaltni teren za mali fudbal sjeverno od igrališta, s golovima na kratkim stranama
trava_na(ASFALT_P, ASFALT, 0.06)
sa, sb, sc_, sd = [Vector(p) for p in ASFALT_P]
w_os = (sb - sa).normalized(); w_n = Vector((-w_os.y, w_os.x))                              # uzduž i poprijeko
cc = (sa + sb + sc_ + sd) / 4
for kraj in (-1, 1):
    c = cc + w_os * (21.0 * kraj)
    a_, b_ = c - w_n * 1.5, c + w_n * 1.5
    gol((a_.x, a_.y), (b_.x, b_.y), (w_os.x * kraj, w_os.y * kraj), 2.0, 1.1, TAMNO, mreza=False)
# tekstura betonskog/asfaltnog terena: ploče s dilatacijama, mrlje različitih nijansi, napukline i bijele linije igrališta
LW = (sb - sa).length; LH = (sd - sa).length; h_os = (sd - sa).normalized()
def na_terenu(u, v): return sa + w_os * u + h_os * v
for k_ in range(26):                                              # mrlje: svjetlije (suho) i tamnije (mokro/zakrpe)
    cu, cv = rnd.uniform(2, LW - 2), rnd.uniform(2, LH - 2); r_ = rnd.uniform(1.5, 4.5)
    pts = [tuple(na_terenu(cu + r_ * math.cos(i * math.tau / 9) * rnd.uniform(0.7, 1.2), cv + r_ * 0.7 * math.sin(i * math.tau / 9) * rnd.uniform(0.7, 1.2))) for i in range(9)]
    trava_na(pts, boja('#7e7f80') if k_ % 2 else boja('#6e7072'), 0.062 + k_ * 0.0003)
def linija(u0, v0, u1, v1, sir, rgb, dz):
    a_, b_ = na_terenu(u0, v0), na_terenu(u1, v1); d_ = (b_ - a_).normalized(); n_ = Vector((-d_.y, d_.x)) * sir / 2
    trava_na([tuple(a_ - n_), tuple(b_ - n_), tuple(b_ + n_), tuple(a_ + n_)], rgb, dz)
for k_ in range(1, int(LW // 4.0) + 1):                           # dilatacije ploča 4 m
    linija(k_ * 4.0, 0, k_ * 4.0, LH, 0.06, boja('#4c4d4f'), 0.075)
for k_ in range(1, int(LH // 4.0) + 1):
    linija(0, k_ * 4.0, LW, k_ * 4.0, 0.06, boja('#4c4d4f'), 0.075)
for _ in range(14):                                               # napukline
    u_, v_ = rnd.uniform(1, LW - 6), rnd.uniform(1, LH - 1)
    linija(u_, v_, u_ + rnd.uniform(1.5, 5), v_ + rnd.uniform(-1.2, 1.2), 0.05, boja('#3c3d3f'), 0.078)
BL = boja('#d8d8d0')                                              # linije malog fudbala
mu, mv = 2.0, 2.0
linija(mu, mv, LW - mu, mv, 0.1, BL, 0.082); linija(mu, LH - mv, LW - mu, LH - mv, 0.1, BL, 0.082)
linija(mu, mv, mu, LH - mv, 0.1, BL, 0.082); linija(LW - mu, mv, LW - mu, LH - mv, 0.1, BL, 0.082)
linija(LW / 2, mv, LW / 2, LH - mv, 0.1, BL, 0.082)
ograda(m, [tuple(sa), tuple(sb), tuple(sc_), tuple(sd), tuple(sa)], 1.1, MREZA, 3.0, (0.5, 1.0), 0.05)
stub_rasvjete(tuple(cc + w_os * 0 + w_n * 12.0), 8.0)

# ================================================ 2. Ribnjak "Eko riba" ================================================
import bmesh
# OSM voda ovdje je široka mrlja; stvarno je uski potok i nekoliko betonskih bazena u zasjenjenom jarku: izreži OSM vodu
RUP = smjer_ccw([B(p) for p in (lok_e(240, 330), lok_e(470, 330), lok_e(470, 470), lok_e(240, 470))])
RUP2 = smjer_ccw([B(p) for p in (lok_e(255, 225), lok_e(470, 225), lok_e(470, 340), lok_e(255, 340))])
nivo = []
sana = D.objects.get('Sana')
if sana:
    bm = bmesh.new(); bm.from_mesh(sana.data); bm.faces.ensure_lookup_table()
    van = []
    for f in bm.faces:
        c = f.calc_center_median(); t = Vector((c.x, c.y))
        if unutra(RUP, t) or unutra(RUP2, t): van.append(f); nivo.append(c.z)
    bmesh.ops.delete(bm, geom=van, context='FACES'); bm.to_mesh(sana.data); bm.free()
NIVO = (sum(nivo) / len(nivo)) if nivo else zt(*B(lok_e(330, 360))) - 0.2
ocisti_zelenilo(lambda t: unutra(RUP2, t) or unutra(RUP, t))
SUMSKO = boja('#52713a'); VODA = boja('#4f7f78'); BETON = boja('#a9a69c')
voda_m = kit.Mreza('Zdena ribnjak · voda')


def zemlja(pts, rgb, dz=0.12):
    """tlo koje ne pada ispod nivoa vode (bivše korito)"""
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(tlo, P, lambda t: max(zt(t.x, t.y), NIVO) + dz, rgb, 2.0)


def bazen(pts):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(voda_m, P, lambda t: NIVO + 0.2, VODA, 2.0)
    for a, b in zip(pts, pts[1:] + pts[:1]):                       # betonski rub
        a_, b_ = B(a), B(b); d = b_ - a_; u = d / d.length
        m.kutija((a_.x + b_.x) / 2, (a_.y + b_.y) / 2, NIVO - 0.3, d.length + 0.3, 0.3, 0.8, math.atan2(u.y, u.x), BETON)


# istočno: OSM riverbank poligon je 30-40 m širok, a potok je ~5 m: izreži ga i nacrtaj uzak tok
RIJ = [B(p) for p in next(a for a in citaj(izlaz(o['ime'], 'podaci.json'))['areas'] if a['id'] == 'w1088479879')['points']]
cent = []
if sana:
    bm = bmesh.new(); bm.from_mesh(sana.data); bm.faces.ensure_lookup_table()
    van = []
    for f in bm.faces:
        c = f.calc_center_median(); t = Vector((c.x, c.y))
        if c.x > RUP[0].x + 100 - 100 and unutra(RIJ, t) and c.x > lok_e(470, 0)[0]: van.append(f); cent.append((c.x, c.y, c.z))
    bmesh.ops.delete(bm, geom=van, context='FACES'); bm.to_mesh(sana.data); bm.free()


def nivo_u(t):
    if not cent: return NIVO
    return min(cent, key=lambda c: (c[0] - t.x) ** 2 + (c[1] - t.y) ** 2)[2]


if cent:
    ploha_po_terenu(tlo, smjer_ccw([q.copy() for q in RIJ]), lambda t: max(zt(t.x, t.y), nivo_u(t)) + 0.12, boja('#7a9a4c'), 3.0)
    tok = next(w for w in citaj(izlaz(o['ime'], 'podaci.json'))['waterways'] if w['id'] == 'w207790312')['points']
    # jedan neprekinut, gladak tok: od izlaza zadnjeg bazena do OSM vode nizvodno, zajednički vrhovi (bez rupa), širina raste prema OSM koritu
    kraj_x = -2630.0
    osn = [B(lok_e(470, 388))] + [B(p) for p in tok if -2956 < p[0] < kraj_x]
    gl = []                                                        # Catmull-Rom: gladak oblik, tačka svaka ~2 m
    for i in range(len(osn) - 1):
        p0, p1, p2, p3 = osn[max(i - 1, 0)], osn[i], osn[i + 1], osn[min(i + 2, len(osn) - 1)]
        br = max(1, int((p2 - p1).length / 2.0))
        for k_ in range(br):
            t_ = k_ / br; t2 = t_ * t_; t3 = t2 * t_
            gl.append(0.5 * ((2 * p1) + (-p0 + p2) * t_ + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    gl.append(osn[-1])
    niv = []; tren = None
    for t in gl:                                                   # nivo vode: nikad ne raste nizvodno, bez skokova
        n_ = nivo_u(t) + 0.2
        tren = n_ if tren is None else min(tren, n_)
        niv.append(tren)
    pol = []
    for i, t in enumerate(gl):
        d = gl[min(i + 1, len(gl) - 1)] - gl[max(i - 1, 0)]; nrm = Vector((-d.y, d.x)).normalized()
        w_ = 2.4 + 2.2 * max(0.0, min(1.0, (t.x + 2760.0) / 90.0))   # 4,8 m, a prije puta/mosta kao OSM korito (~9 m)
        pol.append((t - nrm * w_, t + nrm * w_))
    for i in range(len(gl) - 1):
        q = [(*pol[i][0], niv[i]), (*pol[i + 1][0], niv[i + 1]), (*pol[i + 1][1], niv[i + 1]), (*pol[i][1], niv[i])]
        if (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]) < 0: q.reverse()
        voda_m.poly(q, VODA)
    for c_ in cent[::40]:
        ocisti_zelenilo(lambda t, c_=c_: (t.x - c_[0]) ** 2 + (t.y - c_[1]) ** 2 < 36)
zemlja([lok_e(255, 235), lok_e(470, 235), lok_e(470, 470), lok_e(255, 470)], SUMSKO)
# poluotok-čistina uz kućice i stolove (svijetlo zelena trava)
trava_na([lok_e(262, 240), lok_e(385, 238), lok_e(385, 330), lok_e(262, 330)], TRAVA_A, 0.2, tlo)
# potok: uzak (4 m), teče od izvora ispod staze prema istoku
bazen([lok_e(236, 352), lok_e(276, 346), lok_e(276, 356), lok_e(236, 360)])
bazen([lok_e(276, 348), lok_e(372, 338), lok_e(372, 357), lok_e(276, 357)])
bazen([lok_e(276, 363), lok_e(372, 363), lok_e(372, 383), lok_e(276, 383)])
bazen([lok_e(290, 389), lok_e(372, 389), lok_e(372, 407), lok_e(290, 407)])
bazen([lok_e(396, 372), lok_e(470, 378), lok_e(470, 398), lok_e(396, 394)])         # potok ispod brane prema istoku
bazen([lok_e(396, 330), lok_e(440, 332), lok_e(440, 350), lok_e(396, 348)])
# šljunak uz stazu prema cesti
trava_na([lok_e(340, 238), lok_e(396, 236), lok_e(398, 262), lok_e(342, 264)], SLJUNAK, 0.22)


def staza(tacke, sirina=2.4, rukohvat=True, visina=0.35):
    for a, b in zip(tacke, tacke[1:]):
        a_, b_ = B(a), B(b); d = b_ - a_; L = d.length; u = d / L; n = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
        br = max(1, int(L / 0.5))
        for i in range(br):
            p = a_ + u * (L * (i + 0.5) / br); z = max(zt(p.x, p.y), NIVO) + visina
            m.kutija(p.x, p.y, z - 0.1, L / br - 0.04, sirina, 0.1, ang, DRVO if i % 2 else DRVO_S)
        if rukohvat:
            for s in (-1, 1):
                r0, r1 = a_ + n * s * sirina / 2, b_ + n * s * sirina / 2
                for h, deb in ((1.0, 0.08), (0.5, 0.05)):
                    greda(m, (r0.x, r0.y, NIVO + visina + h), (r1.x, r1.y, NIVO + visina + h), deb, DRVO_T)
                for i in range(0, br, 4):
                    p = r0.lerp(r1, i / br); m.kutija(p.x, p.y, NIVO, 0.12, 0.12, visina + 1.0, 0, DRVO_T)
        for s in (-1, 1):
            for i in range(0, br, 5):
                p = a_ + n * s * (sirina / 2 - 0.2) + u * (L * i / br)
                m.kutija(p.x, p.y, NIVO - 0.4, 0.14, 0.14, visina + 0.4, 0, DRVO_T)


staza([lok_e(388, 232), lok_e(388, 440)], 2.4)                 # brana s drvenom stazom (sjever-jug)
staza([lok_e(270, 360), lok_e(388, 360)], 1.2, False, 0.3)     # prolazi između bazena
staza([lok_e(270, 386), lok_e(388, 386)], 1.2, False, 0.3)

# drvene kućice i terasa: restoran je drvena brvnara na izvoru
TER = [lok_e(246, 262), lok_e(282, 262), lok_e(282, 300), lok_e(246, 300)]
trava_na(TER, DRVO_S, 0.25)
ograda(m, [TER[0], TER[1], TER[2], TER[3], TER[0]], 0.95, DRVO_T, 2.4, (0.5, 1.0), 0.05)


def sto(p, ang, parasol=True):
    q = B(p); z = zt(q.x, q.y); ca, sa_ = math.cos(ang), math.sin(ang)
    m.kutija(q.x, q.y, z + 0.72, 2.3, 0.85, 0.09, ang, DRVO); m.kutija(q.x, q.y, z, 2.0, 0.14, 0.72, ang, DRVO_T)
    for s in (-1, 1):
        r = (q.x - sa_ * s * 0.85, q.y + ca * s * 0.85)
        m.kutija(r[0], r[1], z + 0.42, 2.3, 0.34, 0.08, ang, DRVO); m.kutija(r[0], r[1], z, 1.9, 0.12, 0.42, ang, DRVO_T)
    if parasol:
        greda(m, (q.x, q.y, z), (q.x, q.y, z + 2.3), 0.07, LIM)
        K = [(q.x + 1.7 * math.cos(i * math.tau / 12), q.y + 1.7 * math.sin(i * math.tau / 12), z + 2.05) for i in range(12)]
        for i in range(12):
            a, b = K[i], K[(i + 1) % 12]
            obje_strane(m, [a, b, (q.x, q.y, z + 2.55)], KREM)


for p, ang in ((lok_e(300, 252), 0.1), (lok_e(325, 262), 0.2), (lok_e(350, 252), 0.0), (lok_e(312, 292), -0.1), (lok_e(345, 292), 0.1), (lok_e(262, 280), 0.0),
               (lok_e(362, 320), 0.2), (lok_e(300, 318), 0.0)):
    sto(p, ang, parasol=rnd.random() < 0.75)
# --- izvor rijeke Zdene: kameni bazen u obliku potkovice, voda iz stijene, stepenice, mostić i tabla ---
iz = B(lok_e(228, 350)); zz = max(zt(iz.x, iz.y), NIVO)
KAMEN_T = boja('#6f6c64'); KAMEN_S = boja('#9b988e')
N_ = 26
for i in range(N_):
    a = math.pi * 0.35 + i * (math.pi * 1.3) / (N_ - 1)           # luk otvoren prema istoku (potok)
    r = 4.2 + 0.25 * math.sin(i * 1.7)
    c = (iz.x + r * math.cos(a + math.pi), iz.y + r * math.sin(a + math.pi))
    h = 1.1 + 0.35 * math.sin(i * 2.3)
    m.kutija(c[0], c[1], zz - 0.4, 1.35, 1.1, h + 0.4, a + math.pi / 2, KAMEN_T if i % 3 else KAMEN_S)
    m.kutija(c[0], c[1], zz + h, 1.4, 1.2, 0.18, a + math.pi / 2, KAMEN_S)   # kapa
for i in range(18):                                                   # kamenje u vodi
    a = i * 0.9; r = 1.0 + 0.4 * (i % 5)
    m.kutija(iz.x + 1.0 + r * math.cos(a), iz.y + r * math.sin(a), zz - 0.1, 0.6, 0.5, 0.35, a, KAMEN)
for i in range(24):
    a0_, a1_ = i * math.tau / 24, (i + 1) * math.tau / 24
    voda_m.poly([(iz.x + 1.0, iz.y, zz + 0.28),
                 (iz.x + 1.0 + 3.7 * math.cos(a1_), iz.y + 3.4 * math.sin(a1_), zz + 0.28),
                 (iz.x + 1.0 + 3.7 * math.cos(a0_), iz.y + 3.4 * math.sin(a0_), zz + 0.28)], VODA)
for i in range(4):                                                    # stepenice ka bazenu (sa istočne strane)
    m.kutija(iz.x + 5.4 + i * 0.5, iz.y + 3.2, zz - 0.2 + i * 0.12, 0.5, 1.8, 0.2, 0.0, KAMEN_S)
tb = B(lok_e(210, 330)); zb = zt(tb.x, tb.y)                          # tabla "Izvor rijeke Zdene"
m.kutija(tb.x, tb.y, zb, 0.12, 0.12, 1.6, 0.0, DRVO_T); m.kutija(tb.x, tb.y, zb + 1.2, 0.1, 1.5, 0.9, 0.0, boja('#2c5a3a'))
sm_ = B(lok_e(250, 372)); zm_ = zt(sm_.x, sm_.y)
staza([lok_e(246, 372), lok_e(272, 372)], 1.2, True, 0.4)             # mostić preko dovodnog kanala

# --- park kraj ribnjaka (južno od ceste): dječije igralište, sjenica, klupe, popločane staze, nadstrešnica ---
CRV = boja('#b3342a'); ZELE = boja('#4f9c3a'); ZUTO = boja('#e2b83c'); KROV_SJ = boja('#4b3a30')
PAVE = boja('#a7a59d')
trava_na([(-2992, 493), (-2956, 491), (-2900, 497), (-2848, 500), (-2848, 505), (-2900, 503), (-2956, 499), (-2992, 499)], PAVE, 0.08)   # staza u luku
trava_na([(-2995, 492), (-2975, 489), (-2975, 497), (-2995, 498)], PAVE, 0.08)
def klupa(x, z, ang):
    g = zt(*B((x, z))); ca, sa = math.cos(ang), math.sin(ang)
    for dx in (-0.7, 0.7):
        m.kutija(x + dx * ca, -(z + dx * sa), g, 0.08, 0.5, 0.45, ang, KAMEN_T)
    m.kutija(x, -z, g + 0.45, 1.8, 0.45, 0.06, ang, CRV); m.kutija(x - 0.2 * sa, -(z + 0.0) - 0.2 * ca, g + 0.75, 1.8, 0.06, 0.4, ang, CRV)
for xk, zk in ((-2990, 497), (-2972, 495), (-2952, 497), (-2936, 500), (-2918, 501), (-2896, 499), (-2874, 500)):
    klupa(xk, zk, 0.0)
# toranj sa tobogan, ljuljačka, razboj
tx, tz = -2927.0, 498.0; g0 = zt(*B((tx, tz)))
for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    m.kutija(tx + dx * 0.9, -(tz + dz * 0.9), g0, 0.14, 0.14, 2.6, 0.0, DRVO)
m.kutija(tx, -tz, g0 + 1.2, 2.0, 2.0, 0.1, 0.0, ZUTO); m.kutija(tx, -tz, g0 + 2.55, 2.4, 2.4, 0.18, 0.0, ZELE)
m.kutija(tx, -(tz - 1.0), g0 + 1.2, 2.0, 0.1, 0.8, 0.0, ZUTO)
for i in range(8):
    m.kutija(tx + 1.3 + i * 0.28, -(tz + 0.9), g0 + 1.15 - i * 0.12, 0.3, 0.8, 0.06, 0.0, ZELE)    # tobogan
sx, sz = -2916.0, 499.0; gs = zt(*B((sx, sz)))
for dz in (-1.2, 1.2):
    greda(m, (sx - 1.2, -(sz + dz), gs), (sx, -(sz + dz), gs + 2.4), 0.08, DRVO); greda(m, (sx + 1.2, -(sz + dz), gs), (sx, -(sz + dz), gs + 2.4), 0.08, DRVO)
greda(m, (sx, -(sz - 1.3), gs + 2.4), (sx, -(sz + 1.3), gs + 2.4), 0.1, DRVO)
rx, rz = -2944.0, 499.5; gr = zt(*B((rx, rz)))                        # razboj (crveno-bijeli)
for dx in (-1.3, 1.3): m.kutija(rx + dx, -rz, gr, 0.14, 0.14, 2.2, 0.0, CRV)
greda(m, (rx - 1.3, -rz, gr + 2.1), (rx + 1.3, -rz, gr + 2.1), 0.07, CRV)
# sjenica (osmerokutna / četverokutna, krov na četiri vode)
gx, gz = -2958.5, 493.5; gg = zt(*B((gx, gz)))
m.kutija(gx, -gz, gg, 4.6, 4.6, 0.2, 0.0, PAVE)
for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    m.kutija(gx + dx * 1.9, -(gz + dz * 1.9), gg + 0.2, 0.18, 0.18, 2.3, 0.0, DRVO)
kv = [(gx - 2.9, -(gz - 2.9), gg + 2.5), (gx + 2.9, -(gz - 2.9), gg + 2.5), (gx + 2.9, -(gz + 2.9), gg + 2.5), (gx - 2.9, -(gz + 2.9), gg + 2.5)]
vr = (gx, -gz, gg + 3.7)
for i in range(4):
    obje_strane(m, [kv[i], kv[(i + 1) % 4], vr], KROV_SJ)
m.kutija(gx, -gz, gg + 0.7, 2.2, 0.7, 0.07, 0.0, DRVO_S)
ocisti_zelenilo(lambda t: (t.x - gx) ** 2 + (t.y + gz) ** 2 < 25 or (t.x - tx) ** 2 + (t.y + tz) ** 2 < 36 or (t.x - sx) ** 2 + (t.y + sz) ** 2 < 12)

# gusto zasjenjeno drveće oko jarka (vrbe uz vodu, bukve i grabovi)
zabr = [(lok_e(a, b)) for a, b in ((300, 252), (325, 262), (350, 252), (312, 292), (345, 292), (262, 280), (362, 320), (300, 318))]
for i in range(70):
    a_, b_ = rnd.uniform(235, 470), rnd.uniform(232, 480)
    p = lok_e(a_, b_)
    if 372 < a_ < 402 and b_ < 445: continue                       # ne na brani
    if 262 < a_ < 385 and 236 < b_ < 336 and rnd.random() < 0.85: continue   # čistina uz kućice
    if any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < 9 for q in zabr): continue
    if 270 < a_ < 380 and 340 < b_ < 410: continue                  # bazeni
    drvo(col, p, rnd.uniform(1.25, 1.9), rnd)

# ================================================ 3. zgrada vodovoda (JKP "VIK") ================================================
P = tlocrt('w1088482874')
zz = min(zt(p.x, p.y) for p in P)
ocisti_zelenilo(lambda t: unutra(P, t))
ZIDV = boja('#cfcdc4'); KROV_T = boja('#2f4247'); KROV_S = boja('#5a6d70'); STAKLO = boja('#46535c'); CRNO = boja('#2a2c30')
n = len(P)
for i in range(n):                                                  # zidovi, trake prozora
    L_, u_, n_, blok, ploha, tacka = lice(P, m, i, zz)
    ploha(0, L_, -0.6, 6.4, ZIDV)
    if L_ > 6:
        ploha(1.0, L_ - 1.0, 3.6, 5.4, STAKLO, 0.03)
        for e in range(int(L_ // 5)):
            blok(1.2 + e * 5.0, 0.0, 2.4, 0.1, 0.0, 3.2, boja('#8c8a84'), 0.0) if False else None
# glavna hala: dvovodni krov (tamno plavo-sivi sjeverni krak, svjetliji južni) po najdužoj stranici
dug = max(range(n), key=lambda i: (P[(i + 1) % n] - P[i]).length)
a0, b0 = P[dug], P[(dug + 1) % n]; os_ = (b0 - a0).normalized(); nn = Vector((os_.y, -os_.x))
if nn.dot(sum(P, Vector((0, 0))) / n - a0) < 0: nn = -nn
sir = max((p - a0).dot(nn) for p in P)
u0 = min((p - a0).dot(os_) for p in P); u1 = max((p - a0).dot(os_) for p in P)
def kr(u, v, h): p = a0 + os_ * u + nn * v; return (p.x, p.y, zz + h)
# glavno tijelo: do dubine sir - 0 (OSM je ujedno hala); sljeme na pola, nagib 3,4 m
for (v0, v1, hv0, hv1, rgb) in ((-0.5, sir / 2, 5.9, 9.3, KROV_S), (sir / 2, sir + 0.5, 9.3, 5.9, KROV_T)):
    obje_strane(m, [kr(u0 - 0.4, v0, hv0), kr(u1 + 0.4, v0, hv0), kr(u1 + 0.4, v1, hv1), kr(u0 - 0.4, v1, hv1)], rgb)
for u in (u0, u1):                                                  # zabati
    obje_strane(m, [kr(u, 0, 6.4), kr(u, sir, 6.4), kr(u, sir / 2, 9.3)], ZIDV)
# dvorište ispred hale: svijetli beton, zelena trava uz zapadnu stranu, ograda uz cestu
trava_na([lok_e(455, 150), lok_e(625, 150), lok_e(625, 215), lok_e(455, 215)], boja('#b9b6aa'), 0.06)
trava_na([lok_e(352, 90), lok_e(405, 90), lok_e(412, 200), lok_e(358, 200)], TRAVA_A, 0.04, tlo)
for (a_, b_) in ((470, 175), (500, 178), (530, 175), (560, 178)):
    auto(m, B(lok_e(a_, b_)), 0.0, zt(*B(lok_e(a_, b_))), AUTA[(a_ // 30) % 6])
ZELOGR = boja('#2f5b3c')


def stap(tacke, vis=1.7):
    """tamnozelena metalna ograda sa šiljcima: stubovi na 3 m, dvije vodoravne šipke, vertikalni štapovi na 0,16 m"""
    for a_, b_ in zip(tacke, tacke[1:]):
        a_, b_ = B(a_), B(b_); d = b_ - a_; L = d.length; u = d / L; ang = math.atan2(u.y, u.x)
        br = max(1, round(L / 3.0))
        for i in range(br + 1):
            p = a_.lerp(b_, i / br); z = zt(p.x, p.y)
            m.kutija(p.x, p.y, z, 0.1, 0.1, vis + 0.15, 0.0, ZELOGR)
        for k in range(int(L / 0.16) + 1):
            p = a_ + u * (k * 0.16); z = zt(p.x, p.y)
            m.kutija(p.x, p.y, z, 0.025, 0.025, vis, 0.0, ZELOGR)
        for h in (0.25, vis - 0.2):
            q0, q1 = a_, b_
            greda(m, (q0.x, q0.y, zt(q0.x, q0.y) + h), (q1.x, q1.y, zt(q1.x, q1.y) + h), 0.04, ZELOGR)


stap([(-2981, 446), (-2979, 460), (-2976, 469), (-2970, 473), (-2888, 488), (-2838, 490)])   # ulična strana i zapadni dio
stap([(-2838, 490), (-2823, 423), (-2814, 425)])
# ulazna kapija (dvokrilna) i betonski stubovi uz parking
kg = (-2930, 481.2); g_ = zt(*B(kg))
for dx in (-2.8, 2.8): m.kutija(kg[0] + dx, -kg[1], g_, 0.35, 0.35, 2.2, 0.0, boja('#b5b2a8'))

m.objekat(col, kit.mat_atribut('Zdena sport · boje', 0.85))
tlo.objekat(col, kit.mat_atribut('Zdena sport · trava', 0.9))
voda_m.objekat(col, kit.mat_voda())
log('Zdena: stadion, ribnjak i vodovod')
