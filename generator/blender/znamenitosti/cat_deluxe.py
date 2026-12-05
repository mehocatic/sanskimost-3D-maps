# Faza znamenitosti (generator): Bulevar 7. korpusa kod CAT pumpe, istočno od kružnog toka. Po Apple
# satelitu, Google Street Viewu (kol 2024, hotel tada u izgradnji) i fotografijama hotela iz 2025:
# - Vita Nova (OSM w1082193889): bijela zgrada sa zaobljenim zapadnim krajem, 4 etaže + peta na
#   zapadnom dijelu, bijeli pojasevi balkona oko svake etaže, plavo staklo na istoku, tirkizno
#   stubište na sjeveru, nadstrešnica na stubovima nad istočnom terasom; ispred popločan parking s
#   ostrvima, grmljem i FIS tablom
# - Hotel CAT Deluxe (nema ga u OSM-u, tlocrt po satelitu i korisniku): prizemlje tamnosivo sa
#   staklenim izlogom, tri etaže smeđih panela s ukrasnim perforiranim kapcima i zlatnim LED
#   trakama, uvučena gornja etaža pod bijelim okvirom, bijeli zapadni zid s logom, tamna kula
#   stubišta s vanjskim čeličnim stepenicama; ispred kocka, zakrivljena travnata ostrva s ivičnjakom
#   i svjetiljke s okruglim tanjirom
# - CAT praona (w1082193886): nadstrešnica s plavo-bijelim vijencem i natpisom, 4 boksa s tamnim
#   pregradama, kabina u sredini, usisivači; radionica (w1082193885) tamnosiva sa staklom, ravnim
#   prepustom krova, plavom LED linijom i garažnim vratima; dvorište od kocke, travnata traka uz cestu
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('CAT Deluxe, Vita Nova i praona')
rnd = random.Random(405)
m = kit.Mreza('CAT Deluxe i Vita Nova')
imena = []
led = kit.Mreza('CAT LED zlatna'); led_p = kit.Mreza('CAT LED plava'); tanjiri = kit.Mreza('CAT svjetiljke tanjiri')

BIJELO = boja('#e8e6df'); BIJELO_S = boja('#d3d1ca'); KROV_S = boja('#bfc0bc'); STAKLO = boja('#4d6072'); STAKLO_SV = boja('#6a84a6')
TIRKIZ = boja('#3fa0a8'); SIVA_T = boja('#3b3e43'); SIVA = boja('#575d64'); SMEDJA = boja('#6e3b2b')
SMEDJA_T = boja('#5a2f22'); KAPAK = boja('#2a2b2e'); ZLATO = boja('#e6b25a'); PLAVA = boja('#1f5fbf')
PLAVA_T = boja('#1b2a4a'); LIM = boja('#a9b0b6'); KOCKA = boja('#a3a19b'); KOCKA_T = boja('#8f8d87')
BETON = boja('#c4c1b9'); IVICNJAK = boja('#d6d3cc'); TRAVA = (0.28, 0.40, 0.09); GUMA = boja('#262628')
ZAVJESA = boja('#d9d2c4'); OGRADA = boja('#cdd8de'); ZUTA = boja('#e8c21e'); CRVENI_GRM = boja('#7d2f35')

def L(x, z): return B((x, z))                                  # lokalno -> Blender
# trava ide u zasebnu mrežu s istim šarama trave kao teren (tamnija, s krpama), ne ravna zelena boja
tlo = kit.Mreza('CAT · trava'); kit.TRAVNATI.add('CAT · trava')
def pod(pts, rgb, dz, korak=1.5, ocisti=True, mreza=None):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(mreza or m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def elipsa(cx, cz, rx, rz, n=20, ugao=0.0):
    ca, sa = math.cos(ugao), math.sin(ugao)
    return [(cx + rx * math.cos(t) * ca - rz * math.sin(t) * sa, cz + rx * math.cos(t) * sa + rz * math.sin(t) * ca)
            for t in (2 * math.pi * i / n for i in range(n))]

def ostrvo(pts, dz=0.16, sir=0.22):
    """travnato ostrvo s betonskim ivičnjakom (pts lokalno)"""
    P = pod(pts, TRAVA, dz, mreza=tlo)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; d = b - a; c = (a + b) / 2
        if d.length < 0.05: continue
        m.kutija(c.x, c.y, zt(c.x, c.y) + 0.02, d.length + 0.05, sir, dz + 0.04, math.atan2(d.y, d.x), IVICNJAK)
    return P

def svjetiljka(x, z_, ime, vis=4.2, r=0.45):
    """crni stub s okruglim tanjirom (kao ispred hotela); prazni objekat pali svjetlo noću"""
    p = L(x, z_); z0 = zt(p.x, p.y)
    greda(m, (p.x, p.y, z0), (p.x, p.y, z0 + vis), 0.12, KAPAK)
    m.kutija(p.x, p.y, z0, 0.32, 0.32, 0.4, 0.0, KAPAK)
    n = 14
    for k_ in range(n):
        a0, a1 = 2 * math.pi * k_ / n, 2 * math.pi * (k_ + 1) / n
        q0 = (p.x + r * math.cos(a0), p.y + r * math.sin(a0)); q1 = (p.x + r * math.cos(a1), p.y + r * math.sin(a1))
        tanjiri.poly([(p.x, p.y, z0 + vis + 0.1), (*q0, z0 + vis), (*q1, z0 + vis)][::-1], BIJELO)
        tanjiri.poly([(p.x, p.y, z0 + vis - 0.05), (*q0, z0 + vis), (*q1, z0 + vis)], BIJELO)
    oznaka(col, 'Svjetiljka ' + ime, (p.x, p.y, z0 + vis - 0.1))

GRMOVI = [c_ for c_ in D.collections if c_.name.startswith('Proto · grm')]
def grm(x, z_, r=0.7, rgb=None):
    """zeleni grm iz prototipa scene; crveni (žutika) kao zaobljena kupola od osmougla"""
    p = L(x, z_); z0 = zt(p.x, p.y)
    if rgb is None and GRMOVI:
        e = D.objects.new('CAT · grm', None); e.instance_type = 'COLLECTION'
        e.instance_collection = GRMOVI[rnd.randrange(len(GRMOVI))]
        e.location = (p.x, p.y, z0 - 0.05); s_ = r * 0.9; e.scale = (s_, s_, s_); e.rotation_euler = (0, 0, rnd.random() * 6.3)
        col.objects.link(e); return
    prsteni = [(0.0, 0.75), (0.45, 1.0), (0.95, 0.8), (1.3, 0.35)]
    def t(k_, h_, f): a = 2 * math.pi * k_ / 8 + 0.2; return (p.x + r * f * math.cos(a), p.y + r * f * math.sin(a), z0 + r * h_)
    for j in range(len(prsteni) - 1):
        for k_ in range(8):
            m.poly([t(k_, *prsteni[j]), t(k_ + 1, *prsteni[j]), t(k_ + 1, *prsteni[j + 1]), t(k_, *prsteni[j + 1])], rgb or boja('#4f7f3a'))
    for k_ in range(8): m.poly([(p.x, p.y, z0 + r * 1.3), t(k_, *prsteni[-1]), t(k_ + 1, *prsteni[-1])][::-1], rgb or boja('#4f7f3a'))

def strana(P, smjer):
    """indeks stranice tlocrta čija normala najviše gleda u smjer (Blender x, y)"""
    s = Vector(smjer).normalized()
    return max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length ** 0.3 * normala(P, i).dot(s))

def omotac(P):
    """konveksni omotač (za ploče balkona bez zubaca na stepenastoj sjevernoj strani)"""
    T = sorted(P, key=lambda p: (p.x, p.y))
    def x_(o, a, b): return (a - o).cross(b - o)
    dole, gore = [], []
    for p in T:
        while len(dole) > 1 and x_(dole[-2], dole[-1], p) <= 0: dole.pop()
        dole.append(p)
    for p in reversed(T):
        while len(gore) > 1 and x_(gore[-2], gore[-1], p) <= 0: gore.pop()
        gore.append(p)
    return dole[:-1] + gore[:-1]

def odsijeci(P, x_max=None, x_min=None, y_min=None):
    """Sutherland-Hodgman: dio poligona lijevo od x_max, desno od x_min ili iznad y_min (Blender)"""
    if x_max is not None: f = lambda p: x_max - p.x
    elif x_min is not None: f = lambda p: p.x - x_min
    else: f = lambda p: p.y - y_min
    out = []
    for i in range(len(P)):
        a, b = P[i - 1], P[i]; fa, fb = f(a), f(b)
        if fb >= 0:
            if fa < 0: out.append(a + (b - a) * (fa / (fa - fb)))
            out.append(b)
        elif fa >= 0: out.append(a + (b - a) * (fa / (fa - fb)))
    return out

def odsijeci_y(P, z_sjever):
    """dio poligona južno od lokalnog z_sjever (Blender y <= -z_sjever)"""
    return [Vector((p.x, -p.y)) for p in odsijeci([Vector((p.x, -p.y)) for p in P], y_min=z_sjever)]

def ploca(P, z, deb, rgb, rub=None, vrh=None):
    """vodoravna ploča (balkon, krov) debljine deb, gornja strana na z"""
    ploha_krova(m, P, z, vrh or rgb)
    for t in geometry_tris(P): m.poly([(p.x, p.y, z - deb) for p in t[::-1]], rgb)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        m.poly([(a.x, a.y, z - deb), (b.x, b.y, z - deb), (b.x, b.y, z), (a.x, a.y, z)], rub or rgb)

def geometry_tris(P):
    from mathutils import geometry
    for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
        q = [P[i] for i in tri]
        if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
        yield q

def ograda(P, z, vis, rgb):
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        obje_strane(m, [(a.x, a.y, z), (b.x, b.y, z), (b.x, b.y, z + vis), (a.x, a.y, z + vis)], rgb)

# ose cesta iz faze teren (lokalno x, z): ostrva i popločanja idu tačno do trotoara, ne preko njega
_ceste = {c_['id']: c_ for c_ in citaj(izlaz(okvir(konfig())['ime'], 'ceste.json'))}
BULEVAR, PETLJA = 'w759439420', 'w1422950933'          # Bulevar 7. korpusa i petlja parkinga Vita Nove
TROTOAR = 3.75 + 2.0                                     # pola kolovoza i trotoar Bulevara
def uz_cestu(id_, x0, x1, d, korak=1.0):
    """tačke (lokalno x, z) na udaljenosti d lijevo od ose (za cestu prema istoku: sjeverno), od x0 do x1"""
    A = [Vector((t[0], t[1])) for t in _ceste[id_]['tacke']]; out = []
    n_ = max(1, int(abs(x1 - x0) / korak))
    for k_ in range(n_ + 1):
        x = x0 + (x1 - x0) * k_ / n_
        for a, b in zip(A, A[1:]):
            if min(a.x, b.x) <= x <= max(a.x, b.x) and abs(b.x - a.x) > 1e-6:
                c_ = a + (b - a) * ((x - a.x) / (b.x - a.x)); u_ = (b - a).normalized()
                q = c_ + Vector((u_.y, -u_.x)) * d; out.append((q.x, q.y)); break
    return out
def traka_uz_cestu(id_, x0, x1, d0, d1, suzenje=2.0):
    """pojas između udaljenosti d0 i d1 od ose, krajevi suženi za suzenje metara (zaobljeno ostrvo)"""
    return uz_cestu(id_, x0, x1, d0) + uz_cestu(id_, x1 - suzenje, x0 + suzenje, d1)

# ============================================== Vita Nova ===========================================
# OSM tlocrt, ali zapadni kraj je luk (Street View: zaobljeni balkoni), a ne ravna kosa stranica
osm = [Vector(p) for p in tlocrti['w1082193889']]
i0 = min(range(len(osm)), key=lambda i: (osm[i] - Vector((-1712.7, -506.3))).length)
i1 = min(range(len(osm)), key=lambda i: (osm[i] - Vector((-1717.0, -527.5))).length)
C_ = Vector((-1711.0, -517.0)); R_ = 11.2
a0 = math.atan2(osm[i0].y - C_.y, osm[i0].x - C_.x); a1 = math.atan2(osm[i1].y - C_.y, osm[i1].x - C_.x)
if a1 < a0: a1 += 2 * math.pi
luk = [(C_.x + R_ * math.cos(a0 + (a1 - a0) * t / 14), C_.y + R_ * math.sin(a0 + (a1 - a0) * t / 14)) for t in range(15)]
vn = [tuple(p) for p in osm[:i0]] + luk + [tuple(p) for p in osm[i1 + 1:]]
P = tlocrt(vn); z0 = min(zt(p.x, p.y) for p in P)
ocisti_zelenilo(lambda t: unutra(uvuci(P, -2.0), t))
ETAZE = [0.0, 3.6, 6.9, 10.2, 13.5]                     # vrhovi: prizemlje 3.6, pa po 3.3 m
def zidovi_s_prozorima(P, z0, nivoi, staklo_ist=False, razmak=2.6, sir=1.5):
    for i in range(len(P)):
        Ls, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if Ls < 0.3: continue
        ist = staklo_ist and n.x > 0.75 and Ls > 5.0
        ploha(0, Ls, -0.6, nivoi[-1], STAKLO_SV if ist else BIJELO)
        if ist:
            for zz in nivoi[1:-1]: ploha(0, Ls, zz - 0.12, zz + 0.12, BIJELO_S, 0.03)
            continue
        br = int((Ls - 0.4) // razmak) or (1 if Ls > 1.8 else 0)       # i kratke stranice luka dobiju prozor
        sw = min(sir, Ls - 0.6)
        for f in range(len(nivoi) - 1):
            za = nivoi[f] + (0.5 if f == 0 else 0.9); vis = 2.5 if f == 0 else 1.6
            for j in range(br):
                s = (Ls - br * razmak) / 2 + razmak * (j + 0.5) if br * razmak <= Ls else Ls / 2
                ploha(s - sw / 2, s + sw / 2, za, za + vis, STAKLO, 0.04)
                if f == 0: ploha(s - sw / 2, s + sw / 2, za + vis * 0.55, za + vis * 0.6, BIJELO_S, 0.06)
zidovi_s_prozorima(P, z0, ETAZE, staklo_ist=True)
O = smjer_ccw(omotac(P)); SJ = -526.0                                 # balkoni samo s juga, zapada i istoka
for zz in ETAZE[1:4]:                                    # balkonski pojasevi i staklene ograde oko etaža
    Q = odsijeci_y(uvuci(O, -1.25), SJ)
    ploca(Q, z0 + zz + 0.15, 0.32, BIJELO)
    ograda(odsijeci_y(uvuci(O, -1.2), SJ), z0 + zz + 0.15, 1.0, OGRADA)
ploca(uvuci(O, -0.35), z0 + 13.5 + 0.5, 0.6, BIJELO, vrh=KROV_S)  # krov četvrte etaže s atikom
ograda(uvuci(O, -0.3), z0 + 14.0, 0.9, BIJELO)
# peta etaža na zapadnom, zaobljenom dijelu, s okruglom nadstrešnicom
Z5 = smjer_ccw(uvuci(smjer_ccw(odsijeci(O, x_max=-1700.0)), 1.0))
zidovi_s_prozorima(Z5, z0 + 14.0, [0.0, 3.1], razmak=2.4)
ploca(uvuci(Z5, -0.6), z0 + 17.5, 0.35, BIJELO, vrh=KROV_S)
# istočna terasa na krovu: velika nadstrešnica na stubovima (Street View s juga)
# (samo nad južnom polovinom terase, s polukružnim prepustom prema jugoistoku)
cn = L(-1692.0, -509.0); Zi = [Vector((cn.x + 7.0 * math.cos(a_), cn.y + 5.5 * math.sin(a_))) for a_ in (math.pi * k_ / 12 - math.pi * 0.35 for k_ in range(25))]
Zi = [Vector((max(q.x, -1699.0), q.y)) for q in Zi]
ploca(Zi, z0 + 17.0, 0.3, BIJELO, vrh=KROV_S)
for q in (L(-1698.0, -506.0), L(-1698.0, -512.0), L(-1688.0, -505.0), L(-1686.0, -510.5), L(-1692.0, -503.8)):
    greda(m, (q.x, q.y, z0 + 14.0), (q.x, q.y, z0 + 16.7), 0.28, BIJELO_S)
# tirkizno stakleno stubište na sjevernoj strani (izbočina u tlocrtu)
c = L(-1700.0, -531.0); n_ = 18
for k_ in range(n_):
    a, b = 2 * math.pi * k_ / n_, 2 * math.pi * (k_ + 1) / n_
    p, q = (c.x + 3.0 * math.cos(a), c.y + 3.0 * math.sin(a)), (c.x + 3.0 * math.cos(b), c.y + 3.0 * math.sin(b))
    m.poly([(*p, z0 - 0.5), (*q, z0 - 0.5), (*q, z0 + 17.0), (*p, z0 + 17.0)], TIRKIZ)
    m.poly([(c.x, c.y, z0 + 17.3), (*p, z0 + 17.3), (*q, z0 + 17.3)], BIJELO)
    for zz in ETAZE[1:] + [16.6]:
        m.poly([(*p, z0 + zz), (*q, z0 + zz), (*q, z0 + zz + 0.25), (*p, z0 + zz + 0.25)], BIJELO)
# ulaz: stakleni portal sa nadstrešnicom na južnoj strani
i = strana(P, (0, -1)); Ls, u, n, blok, ploha, tacka = lice(P, m, i, z0)
ploha(Ls * 0.45 - 2.0, Ls * 0.45 + 2.0, 0.0, 3.0, STAKLO, 0.08)
blok(Ls * 0.45, 3.2, 5.5, 2.2, 0.25, BIJELO, 0.0)
m.kutija(*tacka(Ls * 0.45, 0, 1.6)[:2], z0 - 0.3, 5.0, 3.2, 0.45, math.atan2(u.y, u.x), BETON)
tekst(col, 'Natpis Vita Nova', 'VITA NOVA', tacka(Ls * 0.45, 3.75, 0.25), n, 0.5, 4.5, boja('#2f5f8f'), 0.0)
imena.append('w1082193889')

# parking ispred Vita Nove: kocka, ostrva, grmlje, auta, FIS tabla i bilbord (Street View s R405)
pod([(-1728, -505.5), (-1700, -505.8), (-1684, -504.5), (-1679, -501)] + uz_cestu(PETLJA, -1684, -1749, -1.9)
    + [(-1748, -499), (-1737, -503)], KOCKA, 0.12)                       # do južnog ruba petlje; dalje je travnjak
# šadrvan na krugu parkinga: travnati prsten s cvijećem, prsten kamenih ploča, kameni bazen s vodom
# i stub sa zdjelom u sredini; kamen u dva tona da se vide blokovi
SX, SZ = -1722.0, -489.5
ostrvo(elipsa(SX, SZ, 3.2, 2.2, 28))
voda = kit.Mreza('CAT · voda šadrvana')
KAMEN, KAMEN_T = boja('#cfc8b8'), boja('#b3ab99')
def prsten(rx0, rz0, rx1, rz1, z0, z1, n, boje, po_terenu=False):
    """eliptični prsten iz n blokova (vrh i vanjska strana), boje se smjenjuju;
    po_terenu: z0 i z1 su visine iznad terena u svakoj tački, ne apsolutne"""
    v0, v1 = elipsa(SX, SZ, rx0, rz0, n), elipsa(SX, SZ, rx1, rz1, n)
    for i in range(n):
        j = (i + 1) % n; c_ = boje[i % len(boje)]
        a0, b0, a1, b1 = L(*v0[i]), L(*v0[j]), L(*v1[i]), L(*v1[j])
        if po_terenu:
            for q in (a0, b0, a1, b1): q.resize_3d(); q.z = zt(q.x, q.y)
            def kv(a_, b_, c__, d_, za, zb, zc, zd, boja_):
                m.poly([(a_.x, a_.y, a_.z + za), (b_.x, b_.y, b_.z + zb), (c__.x, c__.y, c__.z + zc), (d_.x, d_.y, d_.z + zd)], boja_)
            kv(a1, b1, b0, a0, z1, z1, z1, z1, c_); kv(a1, b1, b1, a1, z0, z0, z1, z1, c_)
            continue
        m.poly([(a1.x, a1.y, z1), (b1.x, b1.y, z1), (b0.x, b0.y, z1), (a0.x, a0.y, z1)], c_)
        m.poly([(a1.x, a1.y, z0), (b1.x, b1.y, z0), (b1.x, b1.y, z1), (a1.x, a1.y, z1)], c_)
        m.poly([(a0.x, a0.y, z1), (b0.x, b0.y, z1), (b0.x, b0.y, z0), (a0.x, a0.y, z0)], c_)
c0 = L(SX, SZ); zs = zt(c0.x, c0.y)
prsten(2.05, 1.35, 2.35, 1.62, zs + 0.17, zs + 0.19, 24, (KOCKA, KOCKA_T))            # staza od ploča oko bazena
prsten(1.7, 1.05, 2.05, 1.35, zs + 0.1, zs + 0.62, 18, (KAMEN, KAMEN_T, KAMEN))       # rub bazena
W = [L(*q) for q in elipsa(SX, SZ, 1.72, 1.07, 18)]
voda.poly([(q.x, q.y, zs + 0.5) for q in W], (0.07, 0.20, 0.26))
for r_, z_a, z_b in ((0.26, 0.5, 1.05), (0.14, 1.25, 1.6)):                           # stub i gornji vrh
    prsten(r_ * 0.01, r_ * 0.01, r_, r_, zs + z_a, zs + z_b, 8, (KAMEN_T, KAMEN))
prsten(0.2, 0.2, 0.75, 0.75, zs + 1.05, zs + 1.25, 12, (KAMEN, KAMEN_T))             # zdjela
voda.poly([(c0.x + 0.68 * math.cos(t), c0.y + 0.68 * math.sin(t), zs + 1.22) for t in (2 * math.pi * k / 12 for k in range(12))],
          (0.10, 0.26, 0.32))
CVIJECE = [boja(h) for h in ('#b8283a', '#d9a92e', '#ece8de', '#b8283a', '#8a3a7a')]
for k in range(56):                                                                   # sitno cvijeće u dva reda uz ivičnjak
    t = 2 * math.pi * (k + 0.5) / 56; f_ = (0.84, 0.92)[k % 2]
    q = L(SX + 3.2 * f_ * math.cos(t), SZ + 2.2 * f_ * math.sin(t))
    m.kutija(q.x, q.y, zt(q.x, q.y) + 0.16, 0.16, 0.16, 0.12, t * 1.7, CVIJECE[(k * 3) % 5])
prsten(3.32, 2.32, 4.3, 3.2, 0.10, 0.135, 40, (KOCKA_T, boja('#9a978f')), True)              # krug tamnije kocke oko ostrva
for x in range(-1718, -1687, 3): grm(x, -504.3, 0.45)                      # niski šimšir uz pročelje
for x, z_, r_, c_ in ((-1712, -472.5, 0.9, CRVENI_GRM), (-1704, -474.5, 0.8, None), (-1696, -477.0, 0.9, CRVENI_GRM),
                      (-1720, -471.0, 0.8, None)):
    grm(x, z_, r_, c_)
for j, x in enumerate(range(-1733, -1690, 3)):                             # red auta okrenutih prema zgradi
    if rnd.random() < 0.6:
        p = L(x + 1.3, -500.5); auto(m, p, math.pi / 2, zt(p.x, p.y) + 0.14, rnd.choice(AUTA))
for x in range(-1744, -1727, 3):
    if rnd.random() < 0.55:
        p = L(x + 1.3, -492.0); auto(m, p, math.pi / 2 + 0.3, zt(p.x, p.y) + 0.14, rnd.choice(AUTA))
p = L(-1708.0, -473.0); zz = zt(p.x, p.y)                                  # FIS tabla
for d_ in (-1.1, 1.1): greda(m, (p.x + d_, p.y, zz), (p.x + d_, p.y, zz + 2.6), 0.1, LIM)
m.kutija(p.x, p.y, zz + 1.4, 2.6, 0.1, 1.3, 0.0, ZUTA)
tekst(col, 'Natpis FIS', 'FIS', (p.x, p.y - 0.08, zz + 2.05), Vector((0, -1)), 0.75, 2.2, boja('#1f4a9c'), 0.0)
p = L(-1690.0, -478.0); zz = zt(p.x, p.y)                                  # bilbord
greda(m, (p.x, p.y, zz), (p.x, p.y, zz + 2.8), 0.22, LIM)
m.kutija(p.x, p.y, zz + 2.8, 3.6, 0.25, 2.4, 0.35, boja('#2c3440'))
for x in (-1738, -1716, -1697):                                             # na travnjaku uz petlju, ne među autima
    svjetiljka(*uz_cestu(PETLJA, x, x, -4.2)[0], 'Vita Nova parking', 7.0, 0.35)

# =========================================== Hotel CAT Deluxe =======================================
HX0, HX1, HZ0, HZ1 = -1645.0, -1627.0, -516.0, -501.0      # tlocrt po satelitu (front prema jugu i cesti)
H = tlocrt([(HX0, HZ1), (HX1, HZ1), (HX1, HZ0), (HX0, HZ0)]); hz = min(zt(p.x, p.y) for p in H)
ocisti_zelenilo(lambda t: unutra(uvuci(H, -6.0), t))
GF, F1, F4, TOP, KROV = 4.2, 4.7, 14.3, 14.6, 17.8
jug, zap, ist, sje = strana(H, (0, -1)), strana(H, (-1, 0)), strana(H, (1, 0)), strana(H, (0, 1))
for i in range(4):
    Ls, u, n, blok, ploha, tacka = lice(H, m, i, hz)
    ploha(0, Ls, -0.5, GF, SIVA_T)                                    # tamnosivo prizemlje
    ploha(0, Ls, GF, F1, BIJELO)                                      # bijeli pojas iznad prizemlja
    blok(Ls / 2, GF, Ls + 0.8, 0.6, 0.5, BIJELO, -0.1)
    if i == jug:
        ploha(0, Ls, F1, F4, SMEDJA)
        for zz in (F1 + 3.2, F1 + 6.4): ploha(0, Ls, zz - 0.03, zz + 0.03, SMEDJA_T, 0.03)
        for s in (Ls * k_ / 8 for k_ in range(1, 8)): ploha(s - 0.02, s + 0.02, F1, F4, SMEDJA_T, 0.03)
        for f in range(3):
            za = F1 + f * 3.2 + 0.6
            for b_ in range(4):
                s = Ls * (b_ + 0.5) / 4; lijevo = (f + b_) % 2 == 0
                sw = s - 0.95 if lijevo else s + 0.95; sk = s + 0.75 if lijevo else s - 0.75
                ploha(sw - 0.85, sw + 0.85, za - 0.08, za + 2.08, KAPAK, 0.04)            # okvir prozora
                ploha(sw - 0.75, sw + 0.75, za, za + 2.0, STAKLO, 0.06)
                ploha(sw - 0.7, sw + 0.7, za + 0.05, za + 1.95, ZAVJESA, 0.055)
                blok(sk, za - 0.1, 0.95, 0.12, 2.2, KAPAK, 0.0)                         # ukrasni kapak
                for dz_ in (0.3, 0.75, 1.2, 1.65): blok(sk, za + dz_, 0.6, 0.14, 0.18, SMEDJA_T, 0.0)
                e = sk + (0.55 if lijevo else -0.55)
                lx = tacka(e, za - 0.1, 0.07); ly = tacka(e, za + 2.1, 0.07)          # zlatna LED traka
                d = u * 0.04
                led.poly([(lx[0] - d.x, lx[1] - d.y, lx[2]), (lx[0] + d.x, lx[1] + d.y, lx[2]),
                          (ly[0] + d.x, ly[1] + d.y, ly[2]), (ly[0] - d.x, ly[1] - d.y, ly[2])], ZLATO)
        # prizemlje: ulaz na zapadu, pa stakleni izlog restorana do istočnog ugla
        ploha(0.9, 3.4, 0.0, 3.4, SMEDJA, 0.05); ploha(1.2, 3.1, 0.05, 3.2, STAKLO, 0.08)
        ploha(2.13, 2.17, 0.05, 3.2, KAPAK, 0.09)
        ploha(3.9, Ls - 0.6, 0.15, 3.7, STAKLO, 0.06)
        for s in [3.9 + k_ * (Ls - 4.5) / 5 for k_ in range(6)]: ploha(s - 0.05, s + 0.05, 0.15, 3.7, KAPAK, 0.08)
        for s in (2.2, Ls * 0.45, Ls * 0.8):
            lx = tacka(s, GF - 0.2, 0.62); ly = tacka(s, GF - 0.05, 0.62)
            led.poly([(lx[0] - 0.2, lx[1], lx[2]), (lx[0] + 0.2, lx[1], lx[2]), (lx[0] + 0.2, lx[1] - 0.2, lx[2]),
                      (lx[0] - 0.2, lx[1] - 0.2, lx[2])], ZLATO)
    else:
        ploha(0, Ls, F1, TOP, BIJELO)
        if i in (ist, sje):
            br = int(Ls // 3.6)
            for f in range(3):
                za = F1 + f * 3.2 + 0.6
                for j in range(br):
                    s = (Ls - br * 3.6) / 2 + 3.6 * (j + 0.5)
                    ploha(s - 0.8, s + 0.8, za, za + 2.0, STAKLO, 0.05)
        if i == zap:                                                  # logo CAT Deluxe na bijelom zidu
            sl = Ls * 0.62; c3 = Vector(tacka(sl, F4 - 2.6, 0.12)); nn = Vector((n.x, n.y, 0))
            uu = Vector((u.x, u.y, 0)); g = Vector((0, 0, 1)); N = 28
            for k_ in range(N):
                a, b = 2 * math.pi * k_ / N, 2 * math.pi * (k_ + 1) / N
                pa0 = c3 + uu * 1.35 * math.cos(a) + g * 1.0 * math.sin(a); pb0 = c3 + uu * 1.35 * math.cos(b) + g * 1.0 * math.sin(b)
                pa1 = c3 + uu * 1.15 * math.cos(a) + g * 0.82 * math.sin(a); pb1 = c3 + uu * 1.15 * math.cos(b) + g * 0.82 * math.sin(b)
                led.poly([tuple(pa0), tuple(pb0), tuple(pb1), tuple(pa1)][::-1] if nn.x < 0 else [tuple(pa0), tuple(pb0), tuple(pb1), tuple(pa1)], ZLATO)
            tekst(col, 'Natpis CAT Deluxe', 'CAT', tuple(c3 + nn * 0.05), n, 0.75, 1.9, ZLATO, 1.0)
            tekst(col, 'Natpis CAT Deluxe hotel', 'HOTEL ★★★★', tuple(c3 + nn * 0.05 + g * 0.6), n, 0.18, 1.2, ZLATO, 1.0)
            tekst(col, 'Natpis CAT Deluxe ispod', 'deluxe', tuple(c3 + nn * 0.05 - g * 0.55), n, 0.22, 1.2, ZLATO, 1.0)
# gornja etaža: staklo uvučeno 1,8 m, staklena ograda, bijeli okvir s krovnom pločom i stubom
Ht = tlocrt([(HX0 + 0.6, HZ1 - 1.8), (HX1 - 0.6, HZ1 - 1.8), (HX1 - 0.6, HZ0 + 0.6), (HX0 + 0.6, HZ0 + 0.6)])
for i in range(4):
    Ls, u, n, blok, ploha, tacka = lice(Ht, m, i, hz)
    ploha(0, Ls, TOP, KROV, STAKLO if i == strana(Ht, (0, -1)) else BIJELO)
    if i == strana(Ht, (0, -1)):
        for s in (Ls * k_ / 6 for k_ in range(1, 6)): ploha(s - 0.04, s + 0.04, TOP, KROV, SIVA_T, 0.03)
ploca(H, hz + TOP, 0.3, BIJELO)                                              # pod terase
pj = L(HX0, HZ1); pk = L(HX1, HZ1)
obje_strane(m, [(pj.x, pj.y, hz + TOP), (pk.x, pk.y, hz + TOP), (pk.x, pk.y, hz + TOP + 1.05), (pj.x, pj.y, hz + TOP + 1.05)], OGRADA)
for x in (HX0, HX1 - 0.6, HX0 + 0.72 * (HX1 - HX0)):                         # bijeli stubovi okvira
    q = L(x + 0.3, (HZ1 + HZ1 - 1.8) / 2); m.kutija(q.x, q.y, hz + TOP, 0.6 if x != HX0 + 0.72 * (HX1 - HX0) else 0.9, 1.8, KROV - TOP, 0.0, BIJELO)
Hk = tlocrt([(HX0 - 0.3, HZ1 + 0.6), (HX1 + 0.3, HZ1 + 0.6), (HX1 + 0.3, HZ0 - 0.3), (HX0 - 0.3, HZ0 - 0.3)])
ploca(Hk, hz + KROV + 0.6, 0.6, BIJELO, vrh=KROV_S)
a = L(HX0 + 0.5, HZ1 + 0.45); b = L(HX1 - 0.5, HZ1 + 0.45)                    # LED linija ispod krova
led.poly([(a.x, a.y, hz + KROV - 0.01), (b.x, b.y, hz + KROV - 0.01), (b.x, b.y + 0.12, hz + KROV - 0.01), (a.x, a.y + 0.12, hz + KROV - 0.01)], ZLATO)
# tamna kula stubišta na zapadu i vanjske čelične stepenice
T = tlocrt([(HX0 - 3.6, -507.5), (HX0, -507.5), (HX0, HZ0 + 0.5), (HX0 - 3.6, HZ0 + 0.5)])
for i in range(4):
    Ls, u, n, blok, ploha, tacka = lice(T, m, i, hz); ploha(0, Ls, -0.5, KROV + 1.0, SIVA_T)
ploha_krova(m, T, hz + KROV + 1.0, SIVA)
xs = HX0 - 6.4
for zz in (0.0, 4.7, 7.9, 11.1, 14.3):
    if zz:
        q = L(xs + 1.4, -511.5); m.kutija(q.x, q.y, hz + zz - 0.15, 2.8, 2.6, 0.15, 0.0, SIVA)
        r_ = L(xs + 0.05, -511.5); obje_strane(m, [(r_.x, r_.y - 1.3, hz + zz), (r_.x, r_.y + 1.3, hz + zz), (r_.x, r_.y + 1.3, hz + zz + 1.0), (r_.x, r_.y - 1.3, hz + zz + 1.0)], SIVA_T)
for zx, zz in ((xs, -510.2), (xs, -512.8), (xs + 2.8, -510.2), (xs + 2.8, -512.8)):
    q = L(zx, zz); greda(m, (q.x, q.y, hz), (q.x, q.y, hz + 15.3), 0.14, SIVA_T)
niv = [0.0, 4.7, 7.9, 11.1, 14.3]
for k_ in range(len(niv) - 1):                                               # stepenišni krakovi
    y0 = -510.6 if k_ % 2 == 0 else -512.4
    a = L(xs + 0.4, y0); b = L(xs + 2.4, y0)
    if k_ % 2: a, b = b, a
    greda(m, (a.x, a.y, hz + niv[k_]), (b.x, b.y, hz + niv[k_ + 1]), 0.35, SIVA)
imena.append('hotel CAT Deluxe')

# okolina hotela (dvije male kućice iz OSM-a ne postoje, na njihovom mjestu je travnjak): kocka, travnjak na zapadu, zakrivljeno ostrvo uz cestu, svjetiljke
pod([(-1660, -517.5), (HX0 - 3.6, -517.5), (HX0 - 3.6, -516.5), (-1622, -516.5), (-1620, -505)]
    + uz_cestu(BULEVAR, -1621, -1660, TROTOAR - 0.1), KOCKA, 0.1)
ostrvo([(-1670, -523.5), (-1659, -523.5), (-1652, -516.5), (-1652, -510.5), (-1653.2, -506), (-1656.5, -502), (-1661, -499.8), (-1668, -499.0)], 0.15)
ostrvo(traka_uz_cestu(BULEVAR, -1653, -1635, TROTOAR + 0.4, TROTOAR + 3.2), 0.16)   # ostrvo iza trotoara
for x, z_ in ((-1652.8, -514.5), (-1653.9, -507.5), (-1658.0, -501.6)):     # uz ivičnjak travnjaka, prema kocki
    svjetiljka(x, z_, 'hotel CAT')
for x in (-1648.5, -1639.5): svjetiljka(*uz_cestu(BULEVAR, x, x, TROTOAR + 1.8)[0], 'hotel CAT')
p = L(-1636.0, -498.5); auto(m, p, 0.0, zt(p.x, p.y) + 0.12, boja('#f2f2f0'))
p = L(-1626.0, -498.0); auto(m, p, 0.05, zt(p.x, p.y) + 0.12, boja('#1f2124'))

# ulaz za auta s Bulevara na parking Vita Nove (Street View s R405): široka kocka između travnjaka s
# grmljem (zapad) i travnjaka s paviljonima (sjeveroistok); desni rub prati ivicu travnjaka hotela
ulaz_ = uz_cestu(BULEVAR, -1679, -1660, TROTOAR - 0.1)
lijevo_ = [(-1686.5, -497.0), (-1684.5, -492.0)]                   # zapadni rub, od parkinga prema cesti
desno_ = [(-1656.5, -501.8), (-1661.0, -499.6), (-1668.0, -498.8), (-1675.0, -502.0), (-1681.0, -504.0)]
pod(ulaz_ + desno_ + lijevo_, KOCKA, 0.12)
# travnjak između petlje parkinga i Bulevara: šare trave preko sive mrlje OSM parkinga na terenu
pod(uz_cestu(PETLJA, -1744, -1687, -1.9) + [(-1684.5, -492.0)] + uz_cestu(PETLJA, -1687, -1744, -10.0),
    TRAVA, 0.14, mreza=tlo, ocisti=False)
# dva bijela paviljona s tamnim četverovodnim krovom na travnjaku desno od ulaza (Street View s R405)
for px_, pz_ in ((-1664.0, -505.5), (-1664.5, -513.0)):
    c_ = L(px_, pz_); h_ = zt(c_.x, c_.y); a_ = 2.1
    m.kutija(c_.x, c_.y, h_, 4.6, 4.6, 0.15, 0.0, BETON)
    for dx_ in (-a_, a_):
        for dy_ in (-a_, a_): greda(m, (c_.x + dx_, c_.y + dy_, h_), (c_.x + dx_, c_.y + dy_, h_ + 2.5), 0.14, BIJELO)
    for k_ in range(4):                                                    # bijele rešetke među stubovima
        ug = k_ * math.pi / 2; ux, uy = math.cos(ug), math.sin(ug)
        q = Vector((c_.x + ux * a_, c_.y + uy * a_))
        m.kutija(q.x, q.y, h_ + 2.1, 0.08 if ux else 4.2, 4.2 if ux else 0.08, 0.4, 0.0, BIJELO)
    krov_ = [Vector((c_.x + dx_, c_.y + dy_)) for dx_, dy_ in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6))]
    for i_ in range(4):
        p0, p1 = krov_[i_], krov_[(i_ + 1) % 4]
        m.poly([(p0.x, p0.y, h_ + 2.5), (p1.x, p1.y, h_ + 2.5), (c_.x, c_.y, h_ + 4.0)], SIVA_T)

# ============================================ CAT praona =============================================
W = tlocrt('w1082193886'); wz = min(zt(p.x, p.y) for p in W)
pod(uz_cestu(BULEVAR, -1621, -1560, TROTOAR - 0.1) + [(-1560, -530), (-1617, -528), (-1621, -524), (-1622, -516.5)], KOCKA_T, 0.1)
ostrvo(traka_uz_cestu(BULEVAR, -1616, -1586, TROTOAR + 0.3, TROTOAR + 2.8), 0.15)    # između ulaza i izlaza
xs_ = sorted({round(p.x, 2) for p in W}); X0, X1 = xs_[0], xs_[-1]
ys_ = sorted({round(p.y, 2) for p in W}); Y0, Y1 = ys_[0], ys_[-1]         # Blender y: Y1 = južna strana
pod([(X0, -Y1), (X1, -Y1), (X1, -Y0), (X0, -Y0)], BETON, 0.13, ocisti=False)
Lw = X1 - X0; Dw = Y1 - Y0
boks = [X0, X0 + 5.0, X0 + 10.0, X0 + 13.4, X1 - 5.2, X1]
for x in boks:                                                                 # stubovi i pregrade
    for y in (Y0 + 0.2, Y1 - 0.2): m.kutija(x, y, wz, 0.35, 0.35, 4.3, 0.0, LIM)
    if x not in (X0 + 10.0, X0 + 13.4):
        m.kutija(x, (Y0 + Y1) / 2, wz, 0.12, Dw - 1.2, 2.4, 0.0, PLAVA_T)
        m.kutija(x, (Y0 + Y1) / 2, wz + 0.5, 0.14, Dw - 2.2, 1.3, 0.0, boja('#3a5a8c'))
m.kutija(X0 + 11.7, (Y0 + Y1) / 2, wz, 3.4, Dw - 1.0, 3.0, 0.0, SIVA)         # tehnička kabina
m.kutija(X0 + 11.7, Y1 - 0.48, wz, 1.0, 0.05, 2.2, 0.0, SIVA_T)
m.kutija((X0 + X1) / 2, (Y0 + Y1) / 2, wz + 4.3, Lw + 1.4, Dw + 1.4, 0.25, 0.0, LIM)          # krov
for s_, y in ((1, Y1 + 0.7), (-1, Y0 - 0.7)):                                  # vijenac: sivo, plava kosa pruga
    m.kutija((X0 + X1) / 2, y, wz + 4.1, Lw + 1.4, 0.12, 0.95, 0.0, boja('#c3c8cd'))
    for x_ in (X0 + 1.5, X1 - 6.0):
        obje_strane(m, [(x_, y + s_ * 0.07, wz + 4.15), (x_ + 4.5, y + s_ * 0.07, wz + 4.55), (x_ + 4.5, y + s_ * 0.07, wz + 4.75), (x_, y + s_ * 0.07, wz + 4.35)], PLAVA)
    led_p.poly([(X0 - 0.7, y + s_ * 0.075, wz + 4.08), (X1 + 0.7, y + s_ * 0.075, wz + 4.08),
                (X1 + 0.7, y + s_ * 0.075, wz + 4.16), (X0 - 0.7, y + s_ * 0.075, wz + 4.16)][::s_], PLAVA)
tekst(col, 'Natpis CAT CarWash', 'CAT CarWash', ((X0 + X1) / 2, Y1 + 0.85, wz + 4.55), Vector((0, -1)), 0.55, 6.0, BIJELO, 1.0)
for k_ in range(4):                                                            # usisivači uz hotel
    q = L(-1618.0, -509.0 - k_ * 3.0); m.kutija(q.x, q.y, zt(q.x, q.y), 0.6, 0.6, 1.6, 0.0, boja('#d9dcdf'))
    m.kutija(q.x, q.y, zt(q.x, q.y) + 1.6, 0.7, 0.7, 0.25, 0.0, PLAVA)
for x in (X0 + 2.5, X1 - 2.5):
    q = Vector((x, (Y0 + Y1) / 2)); auto(m, q, math.pi / 2, zt(q.x, q.y) + 0.14, rnd.choice(AUTA))
imena.append('w1082193886')

# ============================================ radionica =============================================
R = tlocrt('w1082193885'); rz = min(zt(p.x, p.y) for p in R); RV = 6.4
ocisti_zelenilo(lambda t: unutra(uvuci(R, -3.0), t))
jr, zr = strana(R, (0, -1)), strana(R, (-1, 0))
for i in range(len(R)):
    Ls, u, n, blok, ploha, tacka = lice(R, m, i, rz)
    if Ls < 0.2: continue
    ploha(0, Ls, -0.5, RV, SIVA)
    for zz in (2.2, 4.4): ploha(0, Ls, zz - 0.03, zz + 0.03, SIVA_T, 0.02)
    if i == zr or (n.x < -0.5 and n.y < 0.5):
        ploha(0.3, Ls - 0.3, 0.2, 4.3, STAKLO, 0.05)
        for s in (0.3 + k_ * (Ls - 0.6) / 4 for k_ in range(5)): ploha(s - 0.05, s + 0.05, 0.2, 4.3, KAPAK, 0.07)
    if i == jr:
        ploha(0.4, Ls * 0.62, 0.2, 4.3, STAKLO, 0.05)
        for s in (0.4 + k_ * (Ls * 0.62 - 0.4) / 5 for k_ in range(6)): ploha(s - 0.05, s + 0.05, 0.2, 4.3, KAPAK, 0.07)
        ploha(Ls * 0.7, Ls * 0.7 + 3.6, 0.0, 3.8, boja('#d4d7da'), 0.05)                       # garažna vrata
        for zz in (0.6, 1.2, 1.8, 2.4, 3.0): ploha(Ls * 0.7, Ls * 0.7 + 3.6, zz - 0.02, zz + 0.02, LIM, 0.07)
        tekst(col, 'Natpis CAT servis', 'CAT', tacka(Ls * 0.3, 5.2, 0.12), n, 0.8, 3.0, BIJELO, 1.0)
    a, b = tacka(0, 4.75, 0.1), tacka(Ls, 4.75, 0.1)                                         # plava LED linija
    led_p.poly([(a[0], a[1], a[2]), (b[0], b[1], b[2]), (b[0], b[1], b[2] + 0.1), (a[0], a[1], a[2] + 0.1)], PLAVA)
ploha_krova(m, R, rz + RV, SIVA_T)
sx_ = sum(q.x for q in R) / len(R)
Rk = [p + Vector((-2.4, 0)) if p.x < sx_ else p for p in uvuci(R, -0.7)]        # dugi prepust na zapad
ploca(Rk, rz + RV + 0.35, 0.3, LIM)                                                         # prepust krova
for k_ in range(9):                                                                         # gume ispred
    q = L(-1574.5 + (k_ % 3) * 0.9, -510.2 + (k_ // 3) * 0.0 - 0.4 * (k_ // 3)); h_ = zt(q.x, q.y)
    for j in range(1 + rnd.randint(0, 3)): m.kutija(q.x, q.y, h_ + j * 0.24, 0.7, 0.7, 0.23, 0.3, GUMA)
for x in (-1610.0, -1592.0): svjetiljka(*uz_cestu(BULEVAR, x, x, TROTOAR + 1.55)[0], 'praona', 7.5, 0.4)
imena.append('w1082193885')

m.objekat(col, kit.mat_atribut('CAT Deluxe · boje', 0.8))
tlo.objekat(col, kit.mat_atribut('CAT · trava', 0.9))
voda.objekat(col, kit.mat_atribut('CAT · voda šadrvana', 0.06))
led.objekat(col, kit.mat_boja('Natpis CAT LED zlatna', ZLATO, 0.4, emit=0.6))
led_p.objekat(col, kit.mat_boja('Natpis CAT LED plava', PLAVA, 0.4, emit=0.4))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir CAT', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('CAT Deluxe, Vita Nova i praona:', ', '.join(imena))
