# Faza znamenitosti (generator): Hipodrom Šejkovac i Aquapark "Bazeni Sanski Most" (M-15, istočno od grada).
# Izvori: Esri satelit (ljeto, bazeni puni), Google satelit u većem uvećanju (bazeni prazni, "privremeno zatvoreno"),
# koordinate koje je dao korisnik (44.74539, 16.68154 hipodrom; 44.74428, 16.68231 bazen). Hipodrom nije u OSM-u.
# - hipodrom: ovalna pješčana staza (oko 1 km kruga) oko zarasle livade, trava u sredini, kućice i parking
# - aquapark: recepcija, "srce" zgrada sa smeđim krovom, dvoranski bazen, bazeni, tobogani, terakota ploče, ograda
# Položaji se crtaju u pikselima satelitskih snimaka (HIP za snimak hipodroma, BAZ za snimak bazena), a modul ih
# pretvara u lokalne metre; snimci su poravnati po OSM objektima (M-15, farma, ring staze oko bazena).
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Hipodrom i Bazeni Sanski Most')       # ponovno pokretanje na istoj sceni (pregled): ukloni staro
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Hipodrom i Bazeni Sanski Most')
rnd = random.Random(52)
m = kit.Mreza('Hipodrom i bazeni')
tlo = kit.Mreza('Hipodrom · trava'); kit.TRAVNATI.add('Hipodrom · trava')
tanjiri = kit.Mreza('Hipodrom · tanjiri svjetiljki')

STAZA = boja('#cbb085'); STAZA_T = boja('#bda276'); STAZA_S = boja('#cfb98f'); SIVO = boja('#8d8b86')
BIJELO = boja('#ecebe6'); BIJELO_S = boja('#dcdad3'); TAMNO = boja('#2c2c2e'); SOKL = boja('#8f8c86')
ASFALT = boja('#6f7275'); SLJUNAK = boja('#d1c4a4'); SLJUNAK_T = boja('#bfb190'); CRTA = boja('#f1efe8')
TERAKOTA = boja('#c7826a'); TERAKOTA_T = boja('#b97158'); TERAKOTA_S = boja('#d39a82')
VODA = boja('#2fb4d6'); VODA_S = boja('#69cfe6'); VODA_T = boja('#1d8fb8'); OBOD = boja('#e9e4d6')
SMEDJE = boja('#8a5338'); SMEDJE_T = boja('#6d3f2b'); CRVENI = boja('#b4553a'); STAKLO = boja('#4d6072')
STIJENA = boja('#7a6354'); STIJENA_S = boja('#93796a'); ZUTA = boja('#e3bd3a'); ZELENA_O = boja('#26352b')
RUZICASTA = boja('#e07b8a'); CRVENA_S = boja('#d2453c'); NARANDZASTA = boja('#e8903a'); PLAVA_S = boja('#2f6db0')

def HIP(px, py):
    """piksel snimka hipodroma (Esri, 0,62 m/px, sjever gore) -> lokalno (x, z)"""
    return (1230.0 + (px - 672.0) * 0.62, 2495.0 + (py - 650.0) * 0.62)
def BAZ(px, py):
    """piksel snimka bazena (Google, 0,2 m/px, sjever gore) -> lokalno (x, z)"""
    return (1230.0 + (px - 680.0) * 0.2, 2495.0 + (py - 440.0) * 0.2)

def pod(pts, rgb, dz, mreza=None, korak=2.0, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(mreza or m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def kvad(ps, dz, rgb, mreza=None):
    """četverougao (lokalne tačke) na terenu, okrenut prema gore"""
    q = [B(p) for p in ps]
    if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
    (mreza or m).poly([(t.x, t.y, zt(t.x, t.y) + dz) for t in q], rgb)

def linija(a, b, rgb, dz, sir=0.12):
    a, b = B(a), B(b); d = b - a
    if d.length < 0.05: return
    n = Vector((-d.y, d.x)).normalized() * sir / 2; k_ = max(1, int(d.length / 3.0))
    for i in range(k_):
        p, q = a + d * (i / k_), a + d * ((i + 1) / k_)
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p - n, q - n, q + n, p + n)], rgb)

def niz(pts, rgb, dz, sir=0.12, zatvoren=False):
    for i in range(len(pts) - (0 if zatvoren else 1)): linija(pts[i], pts[(i + 1) % len(pts)], rgb, dz, sir)

def glatko(P, n=12, zatvoren=True):
    """Catmull-Rom kroz tačke P (lokalne), n tačaka po segmentu"""
    out = []; N = len(P)
    for i in range(N if zatvoren else N - 1):
        p0, p1, p2, p3 = P[(i - 1) % N], P[i], P[(i + 1) % N], P[(i + 2) % N]
        if not zatvoren:
            p0 = P[max(i - 1, 0)]; p3 = P[min(i + 2, N - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    if not zatvoren: out.append(tuple(P[-1]))
    return out

def pomaknuta(C, d):
    """zatvorena kriva C pomaknuta za d metara po normali (pozitivno = prema van za krivu u smjeru kazaljke na satu u x-z)"""
    out = []
    for i in range(len(C)):
        a, b = Vector(C[i - 1]), Vector(C[(i + 1) % len(C)]); t = (b - a).normalized()
        out.append(tuple(Vector(C[i]) + Vector((-t.y, t.x)) * d))
    return out

# ================================================ hipodrom ==========================================
OVAL_PX = [(575, 108), (640, 112), (700, 132), (758, 170), (803, 220), (828, 285), (837, 350), (829, 412), (803, 460),
           (760, 490), (700, 506), (630, 514), (540, 515), (450, 509), (372, 493), (306, 470), (254, 438), (216, 396),
           (196, 352), (196, 318), (214, 286), (258, 248), (320, 208), (385, 176), (460, 143), (520, 120)]
SREDNJA = glatko([HIP(*p) for p in OVAL_PX], 10)                       # srednja linija staze
if True:                                                               # smjer: u x-z "kazaljka na satu" (z prema jugu)
    s_ = sum(SREDNJA[i - 1][0] * SREDNJA[i][1] - SREDNJA[i][0] * SREDNJA[i - 1][1] for i in range(len(SREDNJA)))
    if s_ < 0: SREDNJA.reverse()
SIR_STAZE = 8.0
VAN, UNUTRA = pomaknuta(SREDNJA, SIR_STAZE / 2), pomaknuta(SREDNJA, -SIR_STAZE / 2)
if sum((Vector(v) - Vector((1133, 2284))).length for v in VAN) < sum((Vector(v) - Vector((1133, 2284))).length for v in UNUTRA):
    VAN, UNUTRA = UNUTRA, VAN
log('hipodrom: staza %d tačaka' % len(SREDNJA))

# staza: pješčana traka između VAN i UNUTRA, s tamnijim tragom konja uz unutrašnji rub
_P = smjer_ccw([B(p) for p in VAN]); ocisti_zelenilo(lambda t: unutra(_P, t))   # nema drveća ni grmlja na stazi i u sredini
pod([(p[0], p[1]) for p in UNUTRA], (0.15, 0.37, 0.09), 0.05, mreza=tlo, korak=4.0, ocisti=False)   # livada u sredini
TRAG = [tuple(Vector(a).lerp(Vector(b), 0.30)) for a, b in zip(UNUTRA, VAN)]   # tamniji trag konja uz unutrašnji rub
for i in range(len(VAN)):
    j = (i + 1) % len(VAN)
    kvad([VAN[i], VAN[j], TRAG[j], TRAG[i]], 0.08, STAZA)
    kvad([TRAG[i], TRAG[j], UNUTRA[j], UNUTRA[i]], 0.085, STAZA_T)

# ogoljele krpe u sredini livade (na satelitu: smeđe mrlje uz istočni i zapadni rub)
for c_px, rx, ry, ang_ in (((735, 335), 32, 24, 0.5), ((690, 320), 20, 14, -0.4), ((300, 330), 18, 28, 0.9), ((380, 420), 20, 12, 0.3),
                           ((765, 380), 18, 26, 0.2)):
    pts = []
    for i in range(18):
        th = 2 * math.pi * i / 18; r = 1.0 + 0.18 * math.sin(3 * th + c_px[0])
        x, y = rx * r * math.cos(th), ry * r * math.sin(th)
        pts.append(HIP(c_px[0] + x * math.cos(ang_) - y * math.sin(ang_), c_px[1] + x * math.sin(ang_) + y * math.cos(ang_)))
    pod(pts, boja('#86763f'), 0.07, korak=3.0, ocisti=False)

# parking uz južnu stranu staze (šljunak, desetine automobila na satelitu)
PARK = [HIP(*p) for p in [(375, 528), (440, 533), (500, 540), (556, 552), (556, 598), (532, 626), (498, 636), (452, 626), (416, 598), (390, 566)]]
pod(PARK, SLJUNAK, 0.06, korak=3.0)
PP = smjer_ccw([B(p) for p in PARK]); dpark = math.atan2(-398, 487)
cars_ = []
for _ in range(1500):
    q = Vector((rnd.uniform(1040, 1160), -rnd.uniform(2415, 2510)))
    if not unutra(PP, q): continue
    if any((q - c).length < 4.6 for c in cars_) or len(cars_) >= 110: continue
    cars_.append(q)
    auto(m, q, dpark + rnd.choice((0, 0, math.pi / 2)) + rnd.uniform(-0.12, 0.12), zt(q.x, q.y) + 0.06, rnd.choice(AUTA))
log('hipodrom: parking %d automobila' % len(cars_))

# ---------------------------------------------- drveće u pojasevima (pikseli snimka hipodroma) ---------------
LISTOPADNO = [c_ for c_ in D.collections if c_.name.startswith('Proto · listopadno')]
CETINAR = D.collections.get('Proto · četinar')
def sume(ime, poly_px, razmak, vel=(0.75, 1.1), mimo=(), cetinara=0.0, f=HIP):
    """slučajno drveće po poligonu (razmak u m); mimo = popis (zatvorena kriva, širina) gdje se ne sadi"""
    P = smjer_ccw([B(f(*p)) for p in poly_px]); ocisti_zelenilo(lambda t: unutra(P, t))
    xs = [p.x for p in P]; ys = [p.y for p in P]; grupe = {}
    k_ = 0
    for gx in range(int(min(xs)), int(max(xs)), int(razmak)):
        for gy in range(int(min(ys)), int(max(ys)), int(razmak)):
            q = Vector((gx + rnd.uniform(0, razmak), gy + rnd.uniform(0, razmak)))
            if not unutra(P, q): continue
            if any(unutra(Z, q) for Z in mimo): continue
            proto = CETINAR if (CETINAR and rnd.random() < cetinara) else LISTOPADNO[rnd.randrange(len(LISTOPADNO))]
            grupe.setdefault(proto, []).append((q.x, q.y, zt(q.x, q.y) - 0.1, rnd.uniform(*vel), rnd.uniform(0, 6.28))); k_ += 1
    for pr, tacke in grupe.items(): kit.instance_na_tackama(col, 'Hipodrom · stabla ' + ime + ' ' + pr.name[-3:], tacke, pr)
    return k_
Z_STAZA = [smjer_ccw([B(p) for p in pomaknuta(SREDNJA, 5.5)])]
brojac = 0
brojac += sume('sjever', [(400, 0), (470, 0), (560, 40), (640, 36), (760, 66), (855, 160), (872, 230), (840, 232), (770, 170), (690, 108), (560, 92), (470, 120), (405, 160), (380, 130)], 6.0, mimo=Z_STAZA)
brojac += sume('zapad', [(70, 300), (120, 255), (200, 215), (290, 190), (300, 232), (250, 292), (190, 340), (120, 366), (65, 332)], 6.0, mimo=Z_STAZA)
brojac += sume('industrija', [(180, 0), (300, 0), (330, 40), (260, 70), (190, 40)], 7.5, mimo=Z_STAZA)
brojac += sume('m15', [(300, 525), (345, 520), (470, 640), (650, 800), (640, 828), (590, 828), (440, 700), (330, 590)], 8.0)
log('hipodrom: %d stabala u pojasevima' % brojac)

# ================================================ aquapark ==========================================
def Q(*pts): return [BAZ(*p) for p in pts]
def van(C, d):
    """zatvorena kriva C (lokalne tačke) pomaknuta prema van za d metara, bez obzira na smjer obilaska"""
    s_ = sum(C[i - 1][0] * C[i][1] - C[i][0] * C[i - 1][1] for i in range(len(C)))
    out = pomaknuta(C, d)
    return out if s_ > 0 else pomaknuta(C, -d)
def krug(c, r, n=20): return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def valjak(c, r, z0, h, rgb, seg=16, r2=None):
    """uspravan valjak (ili krnji stožac ako je zadan r2), plašt i poklopac"""
    r2 = r if r2 is None else r2; p0 = B(c); pts = []
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        m.poly([(p0.x + r * math.cos(a0), p0.y + r * math.sin(a0), z0), (p0.x + r * math.cos(a1), p0.y + r * math.sin(a1), z0),
                (p0.x + r2 * math.cos(a1), p0.y + r2 * math.sin(a1), z0 + h), (p0.x + r2 * math.cos(a0), p0.y + r2 * math.sin(a0), z0 + h)][::-1], rgb)
        m.poly([(p0.x, p0.y, z0 + h), (p0.x + r2 * math.cos(a0), p0.y + r2 * math.sin(a0), z0 + h), (p0.x + r2 * math.cos(a1), p0.y + r2 * math.sin(a1), z0 + h)][::-1], rgb)
def kupola(c, r, z0, rgb, sy=0.6, seg=16, prstenova=4, rgb2=None):
    """polukugla (spljoštena sa sy) nad tačkom c"""
    p0 = B(c)
    for k in range(prstenova):
        a0 = math.pi / 2 * k / prstenova; a1 = math.pi / 2 * (k + 1) / prstenova
        for i in range(seg):
            b0, b1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            P = [(p0.x + r * math.cos(a0) * math.cos(b0), p0.y + r * math.cos(a0) * math.sin(b0), z0 + r * sy * math.sin(a0)),
                 (p0.x + r * math.cos(a0) * math.cos(b1), p0.y + r * math.cos(a0) * math.sin(b1), z0 + r * sy * math.sin(a0)),
                 (p0.x + r * math.cos(a1) * math.cos(b1), p0.y + r * math.cos(a1) * math.sin(b1), z0 + r * sy * math.sin(a1)),
                 (p0.x + r * math.cos(a1) * math.cos(b0), p0.y + r * math.cos(a1) * math.sin(b0), z0 + r * sy * math.sin(a1))]
            if k == prstenova - 1: P = P[:3] if False else [P[0], P[1], (p0.x, p0.y, z0 + r * sy)]
            m.poly(P[::-1], (rgb2 if rgb2 and i % 2 else rgb))

def zidovi_obj(P, h, rgb, sokl=0.4, rgb_sokl=None, z0=None):
    z0 = min(zt(p.x, p.y) for p in P) if z0 is None else z0
    for i in range(len(P)):
        L_, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L_, -0.6, sokl, rgb_sokl or SOKL); ploha(0, L_, sokl, h, rgb)
    return z0

# tlo: livada unutar ograde (prsten staze OSM w832503964), pa terakota ploče, bazeni
PRSTEN = [(1233.03, 2433.94), (1247.58, 2432.34), (1251.48, 2432.6), (1253.26, 2433.32), (1255.92, 2435.18), (1275.53, 2460.66), (1275.8, 2462.16),
          (1274.9, 2463.67), (1250.24, 2486.67), (1230.72, 2505.93), (1224.6, 2513.64), (1208.54, 2532.55), (1205.88, 2535.66), (1202.06, 2537.61),
          (1198.33, 2538.05), (1194.88, 2536.1), (1174.65, 2521.1), (1162.41, 2510.9), (1161.61, 2509.47), (1161.51, 2507.96), (1161.34, 2506.19),
          (1163.42, 2488.76), (1164.43, 2480.32), (1166.12, 2472.96), (1171.89, 2466.92), (1173.21, 2463.28), (1173.48, 2456.98), (1175.08, 2450.32),
          (1179.07, 2444.9), (1186.52, 2440.73), (1192.03, 2439.66), (1233.03, 2433.94)]
pod(PRSTEN[:-1], (0.17, 0.40, 0.10), 0.03, mreza=tlo, korak=4.0)
PL_SR = Q((425, 268), (466, 262), (474, 304), (548, 300), (548, 232), (640, 222), (676, 262), (692, 330), (668, 352), (606, 372), (600, 400), (562, 470), (548, 488), (520, 494), (440, 490), (424, 440))
PL_NE = Q((680, 130), (745, 118), (785, 100), (805, 170), (800, 240), (790, 300), (765, 330), (742, 305), (705, 250), (682, 200))
PL_SJ = Q((470, 172), (548, 168), (550, 250), (470, 250))
for PL in (PL_SR, PL_NE, PL_SJ):
    pod(PL, TERAKOTA, 0.07, korak=3.0)

# ---------------------------------------------- bazeni ------------------------------------------------
def bazen(C, r_ob=0.9, voda=VODA, sjaj=VODA_S):
    """voda s obodom: svijetli obod, voda, svjetlija sredina"""
    ob = van(C, r_ob); pod(ob, OBOD, 0.12, korak=3.0)
    pod(C, voda, 0.20, korak=2.0, ocisti=False)
    return C
def kruzni_bazen(c, r, r_ob=1.0):
    return bazen(krug(c, r, 28), r_ob)
# veliki bazen (laguna) oko gljiva i kafića, po ljetnom satelitu s punim bazenima; mali okrugli bazen za djecu
LAGUNA = [HIP(*p) for p in [(626, 574), (668, 573), (672, 588), (692, 600), (694, 624), (676, 630), (655, 626), (645, 620), (636, 626), (628, 632),
                            (623, 645), (626, 660), (615, 668), (600, 664), (596, 648), (605, 635), (615, 625), (620, 608), (627, 592)]]
bazen(glatko(LAGUNA, 4), 1.0)
kruzni_bazen(HIP(643, 653), 4.3)
# obojeni ležaljke-suncobrani oko bazena
def suncobran(c, rgb, r=1.6, vis=2.4):
    p_ = B(c); z_ = zt(p_.x, p_.y)
    greda(m, (p_.x, p_.y, z_), (p_.x, p_.y, z_ + vis), 0.08, TAMNO)
    valjak(c, r, z_ + vis - 0.45, 0.45, rgb, seg=10, r2=0.12)
for i in range(11):
    suncobran(BAZ(436 + i * 11, 460 - (i % 3) * 3), (boja('#7fc4d6'), boja('#2a4f86'), BIJELO, boja('#7fc4d6'))[i % 4])
for i in range(7):
    suncobran(BAZ(715 + i * 10, 138 + (i % 2) * 14), (boja('#7fc4d6'), boja('#2a4f86'), BIJELO)[i % 3])

# ---------------------------------------------- zgrade aquaparka ----------------------------------------
def prozori_niz(P, i, z0, z, vis, korak, sir, rgb=STAKLO, najmanje=6.0):
    L_, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    if L_ < najmanje: return
    broj = int((L_ - 1.0) // korak); s0 = (L_ - broj * korak) / 2
    for k_ in range(broj):
        s = s0 + korak * (k_ + 0.5); ploha(s - sir / 2, s + sir / 2, z, z + vis, rgb, 0.05)

# tribina (sjever, "nešto kao tribina"): stepenasta sjedišta plavo-bijelih redova okrenuta prema bazenu, iza niska
# bijela zgrada s ravnim krovom i malom crvenom kulicom
TX0, TX1 = 1203.0, 1227.0; ZF, ZB = 2444.4, 2429.8; UGAO = 0.075
tc = Vector(((TX0 + TX1) / 2, -(ZF + ZB) / 2))
def tr(dx, dz): return Vector((tc.x + dx * math.cos(UGAO) - (-dz) * math.sin(UGAO), tc.y + dx * math.sin(UGAO) + (-dz) * math.cos(UGAO)))
zr = zt(tc.x, tc.y)
RED, DUB, VIS = 8, 1.5, 0.5
for k_ in range(RED):
    dz = (ZF - ZB) / 2 - (k_ + 0.5) * DUB - 3.0                       # od prednje ivice prema nazad (lokalno z opada)
    q = tr(0, dz); m.kutija(q.x, q.y, zr, TX1 - TX0, DUB, 0.4 + VIS * (k_ + 1), UGAO, BIJELO_S if k_ % 2 else boja('#d8d4ca'))
    q2 = tr(0, dz + DUB * 0.15); m.kutija(q2.x, q2.y, zr + 0.4 + VIS * (k_ + 1), TX1 - TX0 - 0.6, DUB * 0.55, 0.12, UGAO, boja('#2f6db0') if k_ % 2 == 0 else boja('#4f8fd0'))
qz = tr(0, (ZF - ZB) / 2 - RED * DUB - 4.2); m.kutija(qz.x, qz.y, zr, TX1 - TX0, 3.0, 0.4 + VIS * RED + 1.0, UGAO, BIJELO)
m.kutija(qz.x, qz.y, zr + 0.4 + VIS * RED + 1.0, TX1 - TX0 + 0.6, 3.6, 0.2, UGAO, boja('#cfc9bb'))
qk = tr(0, (ZF - ZB) / 2 - RED * DUB - 4.2); m.kutija(qk.x, qk.y, zr + 0.4 + VIS * RED + 1.2, 2.4, 2.4, 1.6, UGAO, BIJELO)
valjak((qk.x, -qk.y), 1.9, zr + 0.4 + VIS * RED + 2.8, 1.4, CRVENA_S, seg=4, r2=0.1)
# kiosk / trafostanica zapadno od recepcije
KIO = smjer_ccw([B(p) for p in Q((436, 140), (478, 138), (479, 170), (437, 172))])
zk = zidovi_obj(KIO, 3.2, boja('#8f8a82'), sokl=0.4)
ploha_krova(m, uvuci(KIO, -0.3), zk + 3.25, boja('#4a4d52'))

# zgrada "srce" (OSM w832503969): smeđi paneli, crveno-smeđi krov s dva zaobljena tornja
SRCE = tlocrt('w832503969'); zs = zidovi_obj(SRCE, 3.8, boja('#efe9dc'), sokl=0.4)
for i in range(len(SRCE)):
    prozori_niz(SRCE, i, zs, 0.9, 2.2, 2.6, 1.6, rgb=boja('#5a6b78'), najmanje=4.0)
mansarda(m, SRCE, zs + 3.8, 2.4, 3.2, 1.4, boja('#9a4d33'), vrh=boja('#8a4330'))
c_s = Vector((sum(p.x for p in SRCE) / len(SRCE), sum(p.y for p in SRCE) / len(SRCE)))

# dvoranski bazen (OSM w1082302304): tamnosmeđi zidovi, krov od membrane s dva zaobljena ravna sljemena
DV = tlocrt('w1082302304'); zd = zidovi_obj(DV, 5.6, boja('#eceae3'), sokl=0.5)
for i in range(len(DV)):
    prozori_niz(DV, i, zd, 0.8, 3.6, 2.6, 2.3, rgb=boja('#7fa6c4'), najmanje=3.0)
mansarda(m, DV, zd + 5.6, 1.1, 1.6, 0.9, boja('#1d1d21'), vrh=boja('#242428'))
niz_ = [B(p) for p in DV]
for i_ in range(len(DV)): m.poly([(niz_[i_].x, niz_[i_].y, zd + 5.6), (niz_[(i_+1)%len(DV)].x, niz_[(i_+1)%len(DV)].y, zd + 5.6), (niz_[(i_+1)%len(DV)].x, niz_[(i_+1)%len(DV)].y, zd + 5.3), (niz_[i_].x, niz_[i_].y, zd + 5.3)][::-1], boja('#4a9cff'))
c_d = Vector((sum(p.x for p in DV) / len(DV), sum(p.y for p in DV) / len(DV)))
# rebra krova: tri tamna pojasa preko dvorane
for k_ in (-8, -2, 4, 10):
    a_ = c_d + Vector((-1, 1)).normalized() * k_ - Vector((1, 1)).normalized() * 14
    b_ = c_d + Vector((-1, 1)).normalized() * k_ + Vector((1, 1)).normalized() * 14
# toranj tobogana (OSM w1082302305): okrugla smeđa kula sa stožastim krovom
TOR = tlocrt('w1082302305'); c_t = Vector((sum(p.x for p in TOR) / len(TOR), sum(p.y for p in TOR) / len(TOR)))
zT = zt(c_t.x, c_t.y)
valjak((c_t.x, -c_t.y), 5.4, zT - 0.3, 4.3, boja('#ecebe6'), seg=20)
valjak((c_t.x, -c_t.y), 6.6, zT + 3.6, 0.5, boja('#1d1d21'), seg=20)
valjak((c_t.x, -c_t.y), 6.6, zT + 4.1, 1.8, boja('#1d1d21'), seg=20, r2=0.8)

# mala zgrada (OSM w1082302303, WC i blagajna) umjesto kuće sa kosim krovom
WC = tlocrt('w1082302303'); zw = zidovi_obj(WC, 3.3, BIJELO, sokl=0.4)
for i in range(len(WC)): prozori_niz(WC, i, zw, 1.2, 1.3, 2.4, 1.2, najmanje=4.0)
ploha_krova(m, uvuci(WC, -0.35), zw + 3.35, boja('#a9a49a'))

# bijeli tobogan: kula (kvadratna, crveni krov) i bijela cijev koja se spušta do malog bazena za doskok
TA = B(BAZ(752, 146)); zta = zt(TA.x, TA.y)
for dx, dy in ((-1.4, -1.4), (1.4, -1.4), (1.4, 1.4), (-1.4, 1.4)):
    greda(m, (TA.x + dx, TA.y + dy, zta), (TA.x + dx, TA.y + dy, zta + 8.0), 0.22, boja('#d8d4ca'))
m.kutija(TA.x, TA.y, zta + 7.6, 3.4, 3.4, 0.25, 0.0, boja('#d8d4ca'))
mansarda(m, [Vector((TA.x - 1.9, TA.y - 1.9)), Vector((TA.x + 1.9, TA.y - 1.9)), Vector((TA.x + 1.9, TA.y + 1.9)), Vector((TA.x - 1.9, TA.y + 1.9))],
         zta + 8.7, 1.4, 1.5, 0.3, CRVENA_S)
for k_ in range(0, 5):                                                 # stepenište na kuli
    m.kutija(TA.x - 2.3, TA.y - 1.0 + k_ * 0.5, zta + k_ * 1.5, 1.2, 0.5, 0.2, 0.0, TAMNO)
TB_ = B(BAZ(716, 226)); zb_ = zt(TB_.x, TB_.y)
putanja = [(TA.x, TA.y, zta + 7.0), (TA.x - 1.5, TA.y + 2.5, zta + 6.2), (TA.x - 3.8, TA.y + 5.5, zta + 4.6),
           (TA.x - 5.4, TA.y + 8.8, zta + 3.0), (TB_.x + 1.0, TB_.y - 2.0, zb_ + 1.4), (TB_.x, TB_.y, zb_ + 0.5)]
for a_, b_ in zip(putanja[:-1], putanja[1:]): greda(m, a_, b_, 1.15, boja('#f2f1ec'))
for a_ in putanja[1:-1]:
    greda(m, (a_[0], a_[1], zt(a_[0], a_[1])), a_, 0.16, boja('#d8d4ca'))
doskok = krug(BAZ(716, 234), 3.2, 16); bazen(doskok, 0.6)

# plutajuće "gljive" u sjevernom bazenu
def gljiva(c, r, rgb, vis=2.7):
    p_ = B(c); z_ = zt(p_.x, p_.y) + 0.2
    greda(m, (p_.x, p_.y, z_), (p_.x, p_.y, z_ + vis), 0.25, boja('#e9e4d6'))
    valjak(c, r, z_ + vis - 0.7, 0.7, rgb, seg=14, r2=0.25)
    valjak(c, r * 1.02, z_ + vis - 0.74, 0.06, boja('#f2f1ec'), seg=14)
for c_px, r_, rgb in (((638, 610), 4.0, RUZICASTA), ((648, 604), 3.0, RUZICASTA), ((624, 632), 3.4, CRVENA_S), ((622, 675), 3.0, RUZICASTA), ((633, 674), 2.6, RUZICASTA)):
    gljiva(HIP(*c_px), r_, rgb)

# ograda: zeleno-tamna sa sjeverne strane (na satelitu duga sjena zida) i uz ulaz
def ograda(pts, vis, korak=2.8, rgb=ZELENA_O, zatvoren=False):
    n_ = len(pts) if zatvoren else len(pts) - 1
    for i in range(n_):
        a, b = B(pts[i]), B(pts[(i + 1) % len(pts)]); k_ = max(1, int((b - a).length / korak))
        for j in range(k_):
            p, q = a.lerp(b, j / k_), a.lerp(b, (j + 1) / k_); zp, zq = zt(p.x, p.y), zt(q.x, q.y)
            greda(m, (p.x, p.y, zp), (p.x, p.y, zp + vis), 0.1, rgb)
            obje_strane(m, [(p.x, p.y, zp + 0.2), (q.x, q.y, zq + 0.2), (q.x, q.y, zq + vis), (p.x, p.y, zp + vis)], rgb)
ograda(Q((190, 121), (258, 152), (535, 129), (655, 107), (775, 101), (832, 44)), 2.4)

# ulazna rotonda (okrugla kućica sa slamnatim krovom na mjestu gdje staza s parkinga ulazi) i ležaljke
UL = BAZ(372, 352); zU = zt(*B(UL))
valjak(UL, 3.6, zU - 0.2, 2.6, boja('#b89a74'), seg=14)
valjak(UL, 4.6, zU + 2.4, 0.3, boja('#7a5a3a'), seg=14, r2=4.4)
valjak(UL, 4.6, zU + 2.7, 2.6, boja('#8a6a42'), seg=14, r2=0.4)
for i in range(14):                                                    # bijele ležaljke uz južne bazene
    q = B(BAZ(430 + i * 8.5, 438 + (i % 2) * 3.0)); m.kutija(q.x, q.y, zt(q.x, q.y) + 0.1, 1.9, 0.7, 0.35, -0.9, boja('#f2f1ec'))
for i in range(8):                                                     # i uz sjeverni bazen
    q = B(BAZ(690 + (i % 4) * 8.0, 250 + (i // 4) * 9.0)); m.kutija(q.x, q.y, zt(q.x, q.y) + 0.1, 1.9, 0.7, 0.35, 0.6, boja('#2f6db0'))

# svjetiljke (noću svijetle)
def svjetiljka(c, ime, vis=5.0):
    p_ = B(c); z0 = zt(p_.x, p_.y)
    greda(m, (p_.x, p_.y, z0), (p_.x, p_.y, z0 + vis), 0.12, TAMNO)
    for k_ in range(12):
        a0, a1 = 2 * math.pi * k_ / 12, 2 * math.pi * (k_ + 1) / 12
        q0 = (p_.x + 0.4 * math.cos(a0), p_.y + 0.4 * math.sin(a0)); q1 = (p_.x + 0.4 * math.cos(a1), p_.y + 0.4 * math.sin(a1))
        tanjiri.poly([(p_.x, p_.y, z0 + vis + 0.1), (*q0, z0 + vis), (*q1, z0 + vis)][::-1], BIJELO)
        tanjiri.poly([(p_.x, p_.y, z0 + vis - 0.05), (*q0, z0 + vis), (*q1, z0 + vis)], BIJELO)
    oznaka(col, 'Svjetiljka ' + ime, (p_.x, p_.y, z0 + vis - 0.1))
for k_, c_px in enumerate(((450, 300), (520, 470), (600, 480), (700, 345), (730, 150), (600, 200), (360, 420))):
    svjetiljka(BAZ(*c_px), 'bazen %d' % (k_ + 1))
for k_, c_px in enumerate(((420, 560), (470, 580), (500, 610), (445, 545))):
    svjetiljka(HIP(*c_px), 'hipodrom parking %d' % (k_ + 1))

# drveće unutar ograde i uz stazu, pješčano dvorište na sjeverozapadu i šljunak kod farme
brojac += sume('bazen', [(250, 345), (340, 395), (380, 470), (450, 545), (540, 605), (555, 684), (250, 684)], 8.0, f=BAZ, vel=(0.7, 1.0))
brojac += sume('bazen istok', [(800, 90), (900, 150), (860, 320), (790, 300), (805, 170)], 9.0, f=BAZ, vel=(0.7, 1.0))
pod([HIP(*p) for p in [(255, 0), (385, 0), (420, 40), (404, 118), (336, 172), (282, 184), (250, 112)]], boja('#c9b48e'), 0.03, korak=4.0)
log('hipodrom i bazeni: %d stabala ukupno' % brojac)

# cilj: crno-bijela traka poprijeko preko staze na južnoj ravnini i bijeli stubići uz unutrašnji rub svakih ~120 m
def tacka_staze(frac):
    i = int(frac * len(SREDNJA)) % len(SREDNJA); return i
ic = min(range(len(SREDNJA)), key=lambda i: (Vector(SREDNJA[i]) - Vector(HIP(600, 514))).length)
for k_ in range(8):
    a_ = Vector(UNUTRA[ic]).lerp(Vector(VAN[ic]), k_ / 8); b_ = Vector(UNUTRA[(ic + 1) % len(VAN)]).lerp(Vector(VAN[(ic + 1) % len(VAN)]), (k_ + 1) / 8)
    c_ = Vector(UNUTRA[(ic + 3) % len(VAN)]).lerp(Vector(VAN[(ic + 3) % len(VAN)]), (k_ + 1) / 8); d_ = Vector(UNUTRA[(ic + 3) % len(VAN)]).lerp(Vector(VAN[(ic + 3) % len(VAN)]), k_ / 8)
    kvad([tuple(a_), tuple(Vector(UNUTRA[(ic + 3) % len(VAN)]).lerp(Vector(VAN[(ic + 3) % len(VAN)]), k_ / 8)), tuple(Vector(UNUTRA[(ic + 3) % len(VAN)]).lerp(Vector(VAN[(ic + 3) % len(VAN)]), (k_ + 1) / 8)),
          tuple(Vector(UNUTRA[ic]).lerp(Vector(VAN[ic]), (k_ + 1) / 8))], 0.10, TAMNO if k_ % 2 else CRTA)
for i in range(0, len(SREDNJA), 40):
    q = B(UNUTRA[i]); zq = zt(q.x, q.y)
    greda(m, (q.x, q.y, zq), (q.x, q.y, zq + 1.3), 0.12, CRTA)
    greda(m, (q.x, q.y, zq + 1.0), (q.x, q.y, zq + 1.3), 0.14, boja('#d2453c'))
# --- KRAJ ---

m.objekat(col, kit.mat_atribut('Hipodrom i bazeni · boje', 0.85))
tlo.objekat(col, kit.mat_atribut('Hipodrom · trava', 0.9))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir hipodrom', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('Hipodrom Šejkovac i Bazeni Sanski Most')
