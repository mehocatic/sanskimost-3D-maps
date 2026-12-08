# Faza znamenitosti (generator): stepenasta žuta stambena zgrada kod 17. VKB (w1082192149), po
# satelitu i Street Viewu (aug 2024): garaže u prizemlju, pet spratova, bež i žuta pročelja, ulazi s
# malim crijepom i betonskim zidićima, stub balkona na uglu svake stepenice, oker lođe prema jugu i
# smeđi krovovi na četiri vode. Sjeverna i istočna strana su sa snimaka, zapadna je procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['front_zuta']; col = kolekcija('Front · žuta zgrada')
rnd = random.Random(1082)
m = kit.Mreza('Front · žuta zgrada')

BEZ = boja('#d3c4a6'); BEZ_S = boja('#ddcda9'); ZUTA = boja('#e0bd73'); OKER = boja('#cf9a45')
SOKL = boja('#6f5648'); STAKLO = boja('#4f6275'); OKVIR_ = boja('#edebe6'); ROLO = boja('#c4c6c3')
GARAZA = boja('#e6e6e3'); FUGA = boja('#a9abaa'); PLOCA = boja('#cbc6b8'); OGRADA = boja('#6d7176')
BETON = boja('#a5a39c'); KROV = boja('#7a4a3a'); KROV2 = boja('#6c4134'); STREHA = boja('#43302a')
CRIJEP = boja('#9a4f38'); LIM = boja('#83868a'); DIM = boja('#b5ada0'); KAPA = boja('#4c4744')
G, KAT, SPRATOVA = 2.7, 2.8, 5
H = G + KAT * SPRATOVA + 0.25

P = tlocrt(K['osm'])
z0 = min(zt(p.x, p.y) for p in P)
x0, z_0 = K['ishodiste']; ugao = math.radians(K['ugao'])
CA, SA = math.cos(ugao), math.sin(ugao)

def uv(p):
    """Blender tačka -> (u prema istoku, v prema jugu) u osama zgrade"""
    dx, dz = p.x - x0, -p.y - z_0
    return dx * CA + dz * SA, -dx * SA + dz * CA

def xy(u, v):
    """(u, v) -> Blender tačka"""
    return B((x0 + u * CA - v * SA, z_0 + u * SA + v * CA))

def prozor(ploha, s, z, sir=1.15, vis=1.35, van=0.0, roleta=None):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, z - 0.09, z + vis + 0.2, OKVIR_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)
    if sir > 0.8: ploha(s - 0.03, s + 0.03, z, z + vis, OKVIR_, van + 0.08)
    r = rnd.random() if roleta is None else roleta
    if r < 0.55:                                               # spuštena roleta, negdje samo dopola
        dno = z if r < 0.34 else z + vis * 0.55
        ploha(s - sir / 2, s + sir / 2, dno, z + vis, ROLO, van + 0.1)

def garaza(ploha, s, sir=2.7, van=0.0):
    ploha(s - sir / 2, s + sir / 2, 0.05, 2.2, GARAZA, van + 0.07)
    for t in range(1, 5): ploha(s - sir / 2, s + sir / 2, 0.05 + t * 0.43, 0.08 + t * 0.43, FUGA, van + 0.09)

def balkon(blok, ploha, s, z, sir, dub, zastakljen=False, van=0.0):
    """ploča, vrata, željezna ograda od šipki; zastakljen: bijeli prozori iznad ograde"""
    ploha(s - 0.55, s + 0.55, z + 0.1, z + 2.25, OKVIR_, van + 0.04)
    ploha(s - 0.45, s + 0.45, z + 0.16, z + 2.18, STAKLO, van + 0.07)
    blok(s, z - 0.04, sir, dub, 0.18, PLOCA, van)
    blok(s, z + 1.08, sir, 0.09, 0.09, OGRADA, van + dub - 0.09)
    blok(s, z + 0.3, sir, 0.05, 0.06, OGRADA, van + dub - 0.07)
    for t in range(int(sir / 0.22) + 1):
        blok(s - sir / 2 + 0.03 + t * (sir - 0.06) / max(1, int(sir / 0.22)), z + 0.14, 0.045, 0.045, 0.96, OGRADA, van + dub - 0.07)
    for k_ in (-1, 1):
        blok(s + k_ * (sir / 2 - 0.04), z + 1.08, 0.07, dub, 0.09, OGRADA, van)
        blok(s + k_ * (sir / 2 - 0.04), z + 0.14, 0.05, 0.05, 0.96, OGRADA, van + dub - 0.07)
    if zastakljen:
        blok(s, z + 1.17, sir - 0.1, 0.06, 1.35, STAKLO, van + dub - 0.12)
        for t in range(5): blok(s - sir / 2 + 0.08 + t * (sir - 0.16) / 4, z + 1.17, 0.09, 0.09, 1.35, OKVIR_, van + dub - 0.1)
        for h_ in (1.17, 1.85, 2.5): blok(s, z + h_, sir - 0.06, 0.1, 0.08, OKVIR_, van + dub - 0.11)

def oluk(blok, s, van=0.0): blok(s, 0.1, 0.12, 0.12, H - 0.2, LIM, van + 0.03)

def zid(ploha, s0, s1, boja_, sokl=True):
    ploha(s0, s1, -0.9, H, boja_)
    if sokl: ploha(s0, s1, -0.9, 0.35, SOKL, 0.03)

def sekcija(L, blok, ploha, tacka, od_istoka):
    """sjeverno pročelje jedne stepenice: bež dio s garažama, žuti dio s ulazom i balkoni na uglu"""
    zid_b = L - 8.7                                            # širina bež dijela
    def raspon(d0, d1): a, b = od_istoka(d0), od_istoka(d1); return min(a, b), max(a, b)
    if zid_b > 0.4: zid(ploha, *raspon(0, zid_b), BEZ)
    zid(ploha, *raspon(max(0, zid_b), L), ZUTA)
    # garaže u prizemlju, oker stubovi između njih
    ploha(*raspon(0, max(0.0, zid_b)), 0.0, G - 0.1, OKER, 0.04) if zid_b > 0.4 else None
    broj = 2 if zid_b > 7 else (1 if zid_b > 2.2 else 0)
    for j in range(broj):
        d = zid_b * (j + 0.5) / broj
        garaza(ploha, od_istoka(d), min(3.0, zid_b / broj - 0.5), 0.0)
    stupci = max(1, int(zid_b / 3.6)) if zid_b > 1.5 else 0
    for j in range(stupci):
        d = zid_b * (j + 0.5) / stupci
        for f in range(SPRATOVA):
            prozor(ploha, od_istoka(d), G + f * KAT + 0.95, min(1.5, zid_b / stupci - 0.5))
    # ulaz: vrata, crijep nad njima, betonski zidići i popločana staza
    d_u = max(1.2, zid_b + 1.5); s = od_istoka(d_u)
    ploha(s - 0.95, s + 0.95, 0.25, 2.55, OKVIR_, 0.06)
    for k_ in (-0.45, 0.45):
        ploha(s + k_ - 0.33, s + k_ + 0.33, 0.55, 2.35, STAKLO, 0.09)
    ploha(s + 1.15, s + 1.5, 1.25, 1.6, boja('#2f8a55'), 0.07)          # tabla s kućnim brojem
    a, b = s - 1.7, s + 1.7
    obje_strane(m, [tacka(a, 3.35, 0.02), tacka(b, 3.35, 0.02), tacka(b, 2.75, 1.35), tacka(a, 2.75, 1.35)], CRIJEP)
    for k_ in (a, b): obje_strane(m, [tacka(k_, 3.35, 0.02), tacka(k_, 2.75, 1.35), tacka(k_, 2.75, 0.02)], STREHA)
    blok(s, 2.68, 3.4, 0.08, 0.1, STREHA, 1.3)
    blok(s, -0.5, 2.3, 3.4, 0.62, boja('#8f8a80'))
    for k_ in (-1.35, 1.35): blok(s + k_, -0.5, 0.3, 3.4, 1.35, BETON)
    # prozori uz stubište
    d_p = d_u + 0.1
    for f in range(1, SPRATOVA):
        prozor(ploha, od_istoka(d_p), G + f * KAT + 0.55, 1.05, 1.3, 0.0, 0.9)
    # izbačeni dio na gornja dva sprata
    d_e = zid_b + 3.7; s = od_istoka(d_e)
    blok(s, G + 3 * KAT + 0.1, 2.4, 0.7, 2 * KAT, ZUTA)
    for f in (3, 4): prozor(ploha, s, G + f * KAT + 0.95, 1.1, 1.25, 0.7)
    for f in (0, 1, 2): prozor(ploha, s, G + f * KAT + 0.95, 1.1, 1.25)
    oluk(blok, od_istoka(L - 3.4))
    # stub balkona na zapadnom uglu, na izbačenom dijelu; dva sprata zastakljena
    s = od_istoka(L - 1.6)
    blok(s, 0.0, 3.0, 0.45, H - 0.1, ZUTA)
    garaza(ploha, s, 2.2, 0.45)
    for f in range(SPRATOVA):
        balkon(blok, ploha, s, G + f * KAT, 3.0, 1.05, f in (2, 3), 0.45)

def slijepo(L, blok, ploha, tacka, sjever_s):
    """istočni zabat: gotovo prazan bež zid, uski prozori uz sjeverni ugao i oluk"""
    zid(ploha, 0, L, BEZ)
    for f in range(SPRATOVA): prozor(ploha, sjever_s(1.1), G + f * KAT + 1.1, 0.65, 0.9)
    oluk(blok, sjever_s(0.2)); oluk(blok, sjever_s(L - 0.2))

def juzni_kraj(L, blok, ploha, tacka, istok_s):
    """južni kraj zapadnog krila: dva stupca prozora i balkoni na uglu, gore zastakljeni"""
    zid(ploha, 0, L, BEZ_S)
    for j in (0, 1):
        s = istok_s(2.6 + j * 4.2)
        for f in range(SPRATOVA): prozor(ploha, s, G + f * KAT + 0.95, 1.3, 1.35)
        garaza(ploha, s, 2.6)
    s = istok_s(L - 2.2)
    for f in range(SPRATOVA):
        balkon(blok, ploha, s, G + f * KAT, 3.4, 1.0, f == SPRATOVA - 1)
    oluk(blok, istok_s(0.25))

def lodje(L, blok, ploha, tacka):
    """pročelja prema jugu i istoku između stepenica: oker lođe s balkonima"""
    zid(ploha, 0, L, BEZ_S)
    sir = min(3.4, L - 0.8); s = L / 2 if L < 9 else L * 0.36
    ploha(s - sir / 2 - 0.15, s + sir / 2 + 0.15, 0.35, H, OKER, 0.025)
    for f in range(SPRATOVA):
        balkon(blok, ploha, s, G + f * KAT, sir, 0.95, rnd.random() < 0.12, 0.03)
        if rnd.random() < 0.2: blok(s + rnd.uniform(-1.0, 1.0), G + f * KAT + 1.0, 0.9, 0.06, 0.5, boja(rnd.choice(('#e9e7e2', '#5f7fa8', '#a8453c'))), 1.0)
    prozor(ploha, s, 1.0, 1.2, 1.1, 0.03)
    if L >= 9:
        for f in range(SPRATOVA): prozor(ploha, L * 0.78, G + f * KAT + 0.95)
        garaza(ploha, L * 0.78)

# --- zidovi po stranicama tlocrta ------------------------------------------------------------------
for i in range(len(P)):
    L, u_, n, blok, ploha, tacka = lice(P, m, i, z0)
    if L < 0.25: continue
    (ua, va), (ub, vb) = uv(P[i]), uv(P[(i + 1) % len(P)])
    nx, nz = n.x, -n.y
    nu, nv = nx * CA + nz * SA, -nx * SA + nz * CA
    od_istoka = (lambda d, L=L, obr=ua < ub: L - d if obr else d)
    if nv < -0.7 and L > 9: sekcija(L, blok, ploha, tacka, od_istoka)
    elif nu > 0.7 and ua > 20: slijepo(L, blok, ploha, tacka, (lambda d, L=L, obr=va > vb: L - d if obr else d))
    elif nv > 0.7 and va > 20: juzni_kraj(L, blok, ploha, tacka, od_istoka)
    elif nu < -0.7 and ua < -23:                              # zapadna strana (procjena)
        zid(ploha, 0, L, BEZ)
        br = max(2, int(L / 4.2))
        for j in range(br):
            s = L * (j + 0.5) / br
            for f in range(SPRATOVA): prozor(ploha, s, G + f * KAT + 0.95, 1.3, 1.35)
            if j % 2 == 0: garaza(ploha, s, 2.6)
        oluk(blok, L / br)
    elif (nv > 0.7 or nu > 0.7) and L >= 4.2: lodje(L, blok, ploha, tacka)
    else:
        zid(ploha, 0, L, BEZ_S)
        if L > 2.4:
            for f in range(SPRATOVA): prozor(ploha, L / 2, G + f * KAT + 0.95, min(1.1, L - 1.0), 1.25)

# --- krovovi na četiri vode, po jedan nad svakom stepenicom ------------------------------------------
def krov(u0, v0, u1, v1, uspon, rgb, pre=0.7, dz=0.0):
    u0 -= pre; v0 -= pre; u1 += pre; v1 += pre
    z = z0 + H + dz
    def t(u, v, h): q = xy(u, v); return (q.x, q.y, h)
    pola = min(u1 - u0, v1 - v0) / 2
    if u1 - u0 >= v1 - v0:
        a, b = (u0 + pola, (v0 + v1) / 2), (u1 - pola, (v0 + v1) / 2)
        plohe = [[(u0, v0), (u1, v0), b, a], [(u1, v1), (u0, v1), a, b], [(u1, v0), (u1, v1), b], [(u0, v1), (u0, v0), a]]
    else:
        a, b = ((u0 + u1) / 2, v0 + pola), ((u0 + u1) / 2, v1 - pola)
        plohe = [[(u0, v1), (u0, v0), a, b], [(u1, v0), (u1, v1), b, a], [(u0, v0), (u1, v0), a], [(u1, v1), (u0, v1), b]]
    for pl in plohe:
        obje_strane(m, [t(u, v, z + uspon if (u, v) in (a, b) else z) for u, v in pl], rgb)
    rub = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for j in range(4):
        (p0, q0), (p1, q1) = rub[j], rub[(j + 1) % 4]
        obje_strane(m, [t(p0, q0, z - 0.22), t(p1, q1, z - 0.22), t(p1, q1, z), t(p0, q0, z)], STREHA)
    obje_strane(m, [t(u, v, z - 0.22) for u, v in rub], STREHA)

for j, (u0, v0, u1, v1, uspon) in enumerate(K['krovovi']):
    krov(u0, v0, u1, v1, uspon, KROV if j % 2 == 0 else KROV2, 0.65, 0.012 * j)
for u, v in K['dimnjaci']:
    q = xy(u, v)
    m.kutija(q.x, q.y, z0 + H + 0.6, 0.65, 0.65, 2.3, -ugao, DIM)
    m.kutija(q.x, q.y, z0 + H + 2.9, 0.85, 0.85, 0.14, -ugao, KAPA)

# --- dvorište: popločani prilaz garažama, auto, drvarnice i složena drva ----------------------------
def povrsina(pts, boja_, dz):
    Q = smjer_ccw([xy(u, v) for u, v in pts])
    ploha_po_terenu(m, Q, lambda t: zt(t.x, t.y) + dz, boja_, 2.2)

for u0, v0, u1, v1 in K['popločano']:
    povrsina([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], boja('#9d9a93'), 0.05)
for j, (u, v, ug) in enumerate(K['auta']):
    q = xy(u, v); auto(m, q, math.radians(ug) - ugao, zt(q.x, q.y) + 0.04, AUTA[(j * 3) % len(AUTA)] if j else boja('#ecedee'))
for u, v, sir, dub in K['drvarnice']:
    q = xy(u, v); h = zt(q.x, q.y)
    m.kutija(q.x, q.y, h, sir, dub, 1.9, -ugao, boja('#6e5038'))
    m.kutija(q.x, q.y, h + 1.9, sir + 0.4, dub + 0.4, 0.14, -ugao, boja('#55565a'))
for u, v, br in K['drva']:
    for red in range(4):
        for j in range(br - red // 2):
            q = xy(u + j * 0.42 + red * 0.1, v); h = zt(q.x, q.y)
            m.kutija(q.x, q.y, h + red * 0.3, 0.36, 0.9, 0.28, -ugao, boja(rnd.choice(('#a77c4f', '#8c6540', '#b98f60'))))

ocisti_zelenilo(lambda t: -27.0 < uv(t)[0] < 24.0 and -21.0 < uv(t)[1] < 27.0
                and (unutra(P, t) or uv(t)[1] < -2.0 or (uv(t)[0] < -6.0 and uv(t)[1] > 20.0)))
m.objekat(col, kit.mat_atribut('Front · žuta zgrada', 0.8))
log('Front: žuta stepenasta zgrada, %d spratova' % SPRATOVA)
