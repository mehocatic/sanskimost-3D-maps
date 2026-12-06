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

STAZA = boja('#c3a577'); STAZA_T = boja('#b5976b'); STAZA_S = boja('#cfb98f'); SIVO = boja('#8d8b86')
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
SIR_STAZE = 7.0
VAN, UNUTRA = pomaknuta(SREDNJA, SIR_STAZE / 2), pomaknuta(SREDNJA, -SIR_STAZE / 2)
if sum((Vector(v) - Vector((1133, 2284))).length for v in VAN) < sum((Vector(v) - Vector((1133, 2284))).length for v in UNUTRA):
    VAN, UNUTRA = UNUTRA, VAN
log('hipodrom: staza %d tačaka' % len(SREDNJA))

# staza: pješčana traka između VAN i UNUTRA, s tamnijim tragom konja uz unutrašnji rub
_P = smjer_ccw([B(p) for p in VAN]); ocisti_zelenilo(lambda t: unutra(_P, t))   # nema drveća ni grmlja na stazi i u sredini
pod([(p[0], p[1]) for p in UNUTRA], (0.1, 0.3, 0.07), 0.05, mreza=tlo, korak=4.0, ocisti=False)   # livada u sredini
for i in range(len(VAN)):
    j = (i + 1) % len(VAN)
    kvad([VAN[i], VAN[j], UNUTRA[j], UNUTRA[i]], 0.08, STAZA if i % 7 else STAZA_T)
# --- KRAJ ---

m.objekat(col, kit.mat_atribut('Hipodrom i bazeni · boje', 0.85))
tlo.objekat(col, kit.mat_atribut('Hipodrom · trava', 0.9))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir hipodrom', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('Hipodrom Šejkovac i Bazeni Sanski Most')
