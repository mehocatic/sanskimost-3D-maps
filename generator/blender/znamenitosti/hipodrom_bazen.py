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
def sume(ime, poly_px, razmak, vel=(0.75, 1.1), mimo=(), cetinara=0.0):
    """slučajno drveće po poligonu (razmak u m); mimo = popis (zatvorena kriva, širina) gdje se ne sadi"""
    P = smjer_ccw([B(HIP(*p)) for p in poly_px]); ocisti_zelenilo(lambda t: unutra(P, t))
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
PL_SR = Q((425, 270), (465, 262), (472, 305), (545, 318), (560, 350), (556, 452), (548, 480), (520, 492), (440, 488), (424, 440))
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
# sjeverni veliki bazen s pješčanim otokom (otok r ~ 6 m, ploča s obodom)
BAZ_SJ = Q((550, 236), (606, 228), (646, 230), (670, 262), (666, 306), (642, 338), (606, 346), (580, 340), (558, 318), (548, 280))
bazen(BAZ_SJ)
otok = BAZ(582, 306); pod(krug(otok, 7.4, 24), OBOD, 0.26, korak=2.5, ocisti=False); pod(krug(otok, 6.4, 24), SLJUNAK, 0.28, korak=2.5, ocisti=False)
# dva spojena okrugla bazena na zapadu i mali okrugli na jugoistoku
for c_px, r_px in (((483, 392), 28), ((510, 427), 31), ((582, 410), 20)):
    kruzni_bazen(BAZ(*c_px), r_px * 0.2)
# obojeni ležaljke-suncobrani oko bazena
def suncobran(c, rgb, r=1.6, vis=2.4):
    p_ = B(c); z_ = zt(p_.x, p_.y)
    greda(m, (p_.x, p_.y, z_), (p_.x, p_.y, z_ + vis), 0.08, TAMNO)
    valjak(c, r, z_ + vis - 0.45, 0.45, rgb, seg=10, r2=0.12)
for i in range(11):
    suncobran(BAZ(436 + i * 11, 460 - (i % 3) * 3), (CRVENA_S, ZUTA, PLAVA_S, BIJELO)[i % 4])
for i in range(7):
    suncobran(BAZ(715 + i * 10, 138 + (i % 2) * 14), (CRVENA_S, BIJELO, ZUTA)[i % 3])

# ---------------------------------------------- zgrade aquaparka ----------------------------------------
def prozori_niz(P, i, z0, z, vis, korak, sir, rgb=STAKLO, najmanje=6.0):
    L_, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    if L_ < najmanje: return
    broj = int((L_ - 1.0) // korak); s0 = (L_ - broj * korak) / 2
    for k_ in range(broj):
        s = s0 + korak * (k_ + 0.5); ploha(s - sir / 2, s + sir / 2, z, z + vis, rgb, 0.05)

# recepcija (sjever): niska bijela zgrada, ravan svijetli krov, natkrivena terasa prema bazenu
REC = smjer_ccw([B(p) for p in Q((545, 123), (665, 114), (666, 181), (546, 187))])
zr = zidovi_obj(REC, 4.0, BIJELO, sokl=0.5)
for i in range(len(REC)):
    prozori_niz(REC, i, zr, 1.0, 2.0, 3.2, 2.2)
ploha_krova(m, uvuci(REC, -0.5), zr + 4.05, boja('#cfc9bb'))
for i in range(len(REC)):                                              # atika
    L_, u, n, blok, ploha, tacka = lice(REC, m, i, zr); ploha(0, L_, 3.7, 4.3, BIJELO_S, 0.1)
# kiosk / trafostanica zapadno od recepcije
KIO = smjer_ccw([B(p) for p in Q((436, 140), (478, 138), (479, 170), (437, 172))])
zk = zidovi_obj(KIO, 3.2, boja('#8f8a82'), sokl=0.4)
ploha_krova(m, uvuci(KIO, -0.3), zk + 3.25, boja('#4a4d52'))

# zgrada "srce" (OSM w832503969): smeđi paneli, crveno-smeđi krov s dva zaobljena tornja
SRCE = tlocrt('w832503969'); zs = zidovi_obj(SRCE, 5.6, boja('#a3694c'), sokl=0.5)
for i in range(len(SRCE)):
    prozori_niz(SRCE, i, zs, 1.6, 1.8, 3.0, 1.5, najmanje=5.0)
mansarda(m, SRCE, zs + 5.6, 1.7, 1.8, 0.5, boja('#8b3f2f'), vrh=boja('#7a3628'))
c_s = Vector((sum(p.x for p in SRCE) / len(SRCE), sum(p.y for p in SRCE) / len(SRCE)))
for dx, dy, r_, h_ in ((-3.5, 3.5, 4.2, 2.2), (3.5, -3.0, 3.6, 2.6)):
    q_ = c_s + Vector((dx, dy))
    valjak((q_.x, -q_.y), r_, zs + 7.3, h_, boja('#7a3628'), seg=14)
    kupola((q_.x, -q_.y), r_, zs + 7.3 + h_, boja('#a04a37'), sy=0.55, seg=14, rgb2=boja('#8b3f2f'))

# dvoranski bazen (OSM w1082302304): tamnosmeđi zidovi, krov od membrane s dva zaobljena ravna sljemena
DV = tlocrt('w1082302304'); zd = zidovi_obj(DV, 6.4, boja('#6a5547'), sokl=0.5)
for i in range(len(DV)):
    prozori_niz(DV, i, zd, 3.0, 1.6, 3.2, 2.2, rgb=boja('#3d4954'), najmanje=8.0)
mansarda(m, DV, zd + 6.4, 2.6, 4.4, 0.5, boja('#6f6258'), vrh=boja('#8c7f72'))
c_d = Vector((sum(p.x for p in DV) / len(DV), sum(p.y for p in DV) / len(DV)))
# rebra krova: tri tamna pojasa preko dvorane
for k_ in (-8, -2, 4, 10):
    a_ = c_d + Vector((-1, 1)).normalized() * k_ - Vector((1, 1)).normalized() * 14
    b_ = c_d + Vector((-1, 1)).normalized() * k_ + Vector((1, 1)).normalized() * 14
# toranj tobogana (OSM w1082302305): okrugla smeđa kula sa stožastim krovom
TOR = tlocrt('w1082302305'); c_t = Vector((sum(p.x for p in TOR) / len(TOR), sum(p.y for p in TOR) / len(TOR)))
zT = zt(c_t.x, c_t.y)
valjak((c_t.x, -c_t.y), 5.4, zT - 0.3, 9.3, boja('#5d4639'), seg=20)
valjak((c_t.x, -c_t.y), 6.0, zT + 8.9, 0.5, boja('#6f6258'), seg=20)
valjak((c_t.x, -c_t.y), 6.0, zT + 9.4, 3.2, boja('#6f6258'), seg=20, r2=1.0)
# --- KRAJ ---

m.objekat(col, kit.mat_atribut('Hipodrom i bazeni · boje', 0.85))
tlo.objekat(col, kit.mat_atribut('Hipodrom · trava', 0.9))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir hipodrom', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('Hipodrom Šejkovac i Bazeni Sanski Most')
