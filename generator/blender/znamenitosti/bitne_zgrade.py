# Faza znamenitosti (generator): bitne javne zgrade i firme, po Google satelitu, Street Viewu i
# fotografijama: policija, sud, dom zdravlja i bolnica, Robot, Bingo kod stadiona, Hiper Kort, Mega
# Centar, autobuska stanica s peronima, stadion NK Podgrmeč, džamije, Remus, GAT, Bosnia Granit i Eše.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Bitne zgrade i firme')
rnd = random.Random(77)
m = kit.Mreza('Bitne zgrade')
imena = []

STAKLO = boja('#4d6072'); BIJELO = boja('#eeece5'); SOKL = boja('#8f8c84'); TAMNO = boja('#35373b')
CRVENA = boja('#b9332b'); CRIJEP = boja('#9a4a37'); LIM = boja('#c3c6c8'); LIM_T = boja('#8e9295')
PLAVA = boja('#1f4a8c'); ZELENA = boja('#4f7f45'); ASFALT = boja('#6c6e71'); CRTA = boja('#e8e6df')
PLOCE = boja('#aaa69d'); KREM = boja('#e9e2cd'); ZUTA = boja('#e8c21e'); BRONZA = boja('#4a4038')

def sredina(P): return sum(P, Vector((0, 0))) / len(P)

def pod(pts, rgb, dz=0.07, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, 2.0)
    return P

def najbolja(P, prema):
    """duga stranica koja najviše gleda prema smjeru (x, z)"""
    s = Vector((prema[0], -prema[1])).normalized()
    return max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length ** 0.6 * normala(P, i).dot(s))

def krov(P, z, tip, rgb, vis=2.2):
    if tip == 'kosi':
        a = min((P[(i + 1) % len(P)] - P[i]).length for i in range(len(P)) if (P[(i + 1) % len(P)] - P[i]).length > 3)
        mansarda(m, P, z, vis, min(3.2, a * 0.42), 0.45, rgb)
    else:
        ploha_krova(m, P, z, rgb)
        for i in range(len(P)):
            L, u, n, blok, ploha, tacka = lice(P, m, i, z)
            blok(L / 2, 0.0, L + 0.15, 0.22, 0.45, BIJELO, -0.2)

def zgrada(osm, zid, etaza, vis=3.1, prizemlje=None, tip='kosi', rkrov=CRIJEP, prozor=1.2, razmak=2.9, sokl=0.5, okvir_=BIJELO):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P); H = etaza * vis + sokl
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, sokl, SOKL)
        ploha(0, L, sokl, sokl + vis, prizemlje or zid)
        if etaza > 1: ploha(0, L, sokl + vis, H, zid)
        br = int((L - 0.6) // razmak)
        for f in range(etaza):
            z = sokl + f * vis + 0.9
            for j in range(br):
                s = (L - br * razmak) / 2 + razmak * (j + 0.5)
                ploha(s - prozor / 2 - 0.09, s + prozor / 2 + 0.09, z - 0.09, z + 1.59, okvir_, 0.04)
                ploha(s - prozor / 2, s + prozor / 2, z, z + 1.5, STAKLO, 0.07)
                ploha(s - 0.03, s + 0.03, z, z + 1.5, okvir_, 0.09)
    krov(P, z0 + H, tip, rkrov)
    imena.append(osm)
    return P, z0, H

def natpis(P, z0, i, red, visina_z, sirina, slovo, podloga, rgb=BIJELO, sjaj=2.0, pomak=0.5):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    s = L * pomak; sirina = min(sirina, L - 0.4)
    if podloga is not None: blok(s, visina_z - slovo * 0.75, sirina, 0.14, slovo * 1.5, podloga, 0.04)
    tekst(col, 'Natpis ' + red, red, tacka(s, visina_z, 0.3), n, slovo, sirina - 0.4, tuple(rgb), sjaj)

def ulaz(P, z0, i, nadstresnica=TAMNO, sirina=3.2, pomak=0.5):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    s = L * pomak
    ploha(s - sirina / 2, s + sirina / 2, 0.0, 2.9, BIJELO, 0.1)
    ploha(s - sirina / 2 + 0.12, s + sirina / 2 - 0.12, 0.05, 2.75, STAKLO, 0.13)
    ploha(s - 0.04, s + 0.04, 0.05, 2.75, BIJELO, 0.15)
    blok(s, 3.0, sirina + 1.2, 1.4, 0.2, nadstresnica, 0.0)

def zastava(p, rgb=PLAVA):
    z = zt(p.x, p.y)
    m.kutija(p.x, p.y, z, 0.12, 0.12, 6.5, 0, LIM_T)
    m.kutija(p.x + 0.7, p.y, z + 5.3, 1.3, 0.05, 0.85, 0, rgb)
    m.kutija(p.x + 0.75, p.y, z + 5.55, 0.45, 0.07, 0.35, 0.6, ZUTA)

def auta_u_nizu(od, do, ang_dodatni=math.pi / 2, popuna=0.7, boje=None):
    a, b = B(od), B(do); d = b - a; L = d.length; u = d / L; n = Vector((-u.y, u.x)); k_ = int(L // 2.8)
    for j in range(k_ + 1):
        p = a + u * (j * 2.8)
        q0, q1 = p - n * 2.5, p + n * 2.5
        m.poly([(v.x, v.y, zt(v.x, v.y) + 0.1) for v in (q0 - u * 0.06, q0 + u * 0.06, q1 + u * 0.06, q1 - u * 0.06)], CRTA)
        if j < k_ and rnd.random() < popuna:
            c = p + u * 1.4
            auto(m, c, math.atan2(u.y, u.x) + ang_dodatni, zt(c.x, c.y) + 0.06, rnd.choice(boje or AUTA))

def blizu_vani(P, i, s, d):
    """tačka (lokalno x, z) na udaljenosti d ispred i-te stranice, na dijelu s (0..1)"""
    a, b = P[i], P[(i + 1) % len(P)]; q = a.lerp(b, s) + normala(P, i) * d
    return (q.x, -q.y)

# ============================================== policija ============================================
P, z0, H = zgrada('w1080917692', BIJELO, 3, 3.0, prizemlje=boja('#7fa267'), rkrov=boja('#a33b2f'), prozor=1.35)
i = najbolja(P, (0.72, -0.7)); ulaz(P, z0, i, boja('#5c8a4a'))
natpis(P, z0, i, 'POLICIJA', 4.0, 6.0, 0.8, PLAVA)
zastava(B(blizu_vani(P, i, 0.18, 2.5)))
a_, b_ = blizu_vani(P, i, 0.0, 5.0), blizu_vani(P, i, 1.0, 5.0)
auta_u_nizu(a_, b_, popuna=0.0)                        # samo crte parkinga, a na njima policijska kola
a2, b2 = B(a_), B(b_); u_ = (b2 - a2).normalized(); br_ = int((b2 - a2).length // 2.8)
for j in range(br_):
    if j % 3 == 1: continue
    c_ = a2 + u_ * (j * 2.8 + 1.4)
    policijski_auto(col, m, c_, math.atan2(u_.y, u_.x) + math.pi / 2, zt(c_.x, c_.y) + 0.12)

# =============================================== sud ================================================
P, z0, H = zgrada('w1080811899', boja('#e4e2da'), 3, 3.1, prizemlje=boja('#bdb9ae'), tip='ravni', rkrov=LIM_T, razmak=2.6)
i = najbolja(P, (1, 0.1)); ulaz(P, z0, i)
natpis(P, z0, i, 'OPĆINSKI SUD', 3.9, 7.0, 0.65, boja('#2f3d52'))
zastava(B(blizu_vani(P, i, 0.15, 2.2)))

# ====================================== dom zdravlja i bolnica ======================================
# po fotografijama: obje zgrade su zelene (tamnije prizemlje, tamni okviri prozora)
BOLNICA = boja('#a9c197'); BOLNICA_P = boja('#7a976b'); OKVIR_T = boja('#4b463f'); NADSTR = boja('#5f7a55')
def stranica_kod(P, tacka_xz):
    """stranica tlocrta najbliža tački (x, z) i udio (0..1) na njoj"""
    t = B(tacka_xz); naj = None
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; d = b - a
        if d.length < 1.0: continue
        s_ = max(0.0, min(1.0, (t - a).dot(d) / d.length_squared)); r = (t - a - d * s_).length
        if naj is None or r < naj[0]: naj = (r, i, s_)
    return naj[1], naj[2]

P, z0, H = zgrada('w447618600', BOLNICA, 2, 3.2, prizemlje=BOLNICA_P, rkrov=CRIJEP, prozor=1.8, razmak=2.7, okvir_=OKVIR_T)
i = najbolja(P, (1, -0.5)); ulaz(P, z0, i, NADSTR, 4.0)
natpis(P, z0, i, 'DOM ZDRAVLJA', 4.1, 9.0, 0.7, boja('#2e6b4a'))
natpis(P, z0, i, 'APOTEKA', 2.6, 3.0, 0.45, boja('#2f7d4f'), BIJELO, pomak=0.82)
# ulaz u hitnu: sjeverni dio istočnog pročelja, crvena nadstrešnica i natpis
i_h, s_h = stranica_kod(P, (-1257, -172))
ulaz(P, z0, i_h, CRVENA, 3.0, s_h)
natpis(P, z0, i_h, 'HITNA POMOĆ', 4.1, 7.0, 0.62, BIJELO, CRVENA, pomak=s_h)
for mjesto_ in ((-1245, -144), (-1262, -111)):          # sporedni ulazi doma zdravlja
    i_, s_ = stranica_kod(P, mjesto_); ulaz(P, z0, i_, NADSTR, 1.8, s_)

P, z0, H = zgrada('w447618599', BOLNICA, 3, 3.1, prizemlje=BOLNICA_P, tip='ravni', rkrov=boja('#b6babc'), prozor=1.8, razmak=2.5, okvir_=OKVIR_T)
i = najbolja(P, (1, -0.5)); ulaz(P, z0, i, NADSTR, 4.5)
natpis(P, z0, i, 'OPĆA BOLNICA', 4.0, 9.0, 0.75, CRVENA)
for mjesto_ in ((-1296, -171), (-1330, -165), (-1295, -124), (-1274, -98)):   # bolnica ima više ulaza
    i_, s_ = stranica_kod(P, mjesto_); ulaz(P, z0, i_, NADSTR, 2.2, s_)
i = najbolja(P, (1, -0.5))
L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
blok(L * 0.5, 7.3, 1.9, 0.12, 1.9, BIJELO, 0.05); ploha(L * 0.5 - 0.25, L * 0.5 + 0.25, 7.5, 9.0, CRVENA, 0.2)
ploha(L * 0.5 - 0.75, L * 0.5 + 0.75, 8.0, 8.5, CRVENA, 0.21)
for k_ in range(6):                                      # klima i ventilacija na ravnom krovu
    c = sredina(P).lerp(P[(k_ * 2) % len(P)], 0.55); m.kutija(c.x, c.y, z0 + H, 1.6, 1.1, 0.8, 1.1, LIM)
for osm in ('w1081827661', 'w1081827662'):
    zgrada(osm, BOLNICA, 2, 3.0, prizemlje=BOLNICA_P, rkrov=CRIJEP, okvir_=OKVIR_T)
# veliki parking istočno od doma zdravlja i bolnice: asfalt s autima uz oba ruba (satelit)
ISTOK = [(-1232, -189), (-1214, -190), (-1200, -165), (-1199, -141), (-1207, -120), (-1219, -102), (-1230, -103),
         (-1235, -113), (-1226, -129), (-1224, -149), (-1229, -170)]
pod(ISTOK, ASFALT, 0.1)
for niz in ([(-1217, -187), (-1204, -163), (-1203, -141), (-1210, -122), (-1221, -106)],
            [(-1229, -185), (-1226, -170), (-1221, -149), (-1223, -129), (-1231, -113)]):
    for od, do in zip(niz[:-1], niz[1:]): auta_u_nizu(od, do, popuna=0.85)
# iza bolnice: parking uz zapadni prilaz i servisno dvorište između krila
ZAPAD = [(-1344, -176), (-1332, -181), (-1318, -145), (-1323, -139), (-1328, -122), (-1330, -111), (-1338, -108),
         (-1343, -125), (-1345, -152)]
pod(ZAPAD, ASFALT, 0.1)
auta_u_nizu((-1341, -172), (-1341, -150), popuna=0.8)
auta_u_nizu((-1341, -146), (-1336, -114), popuna=0.8)
auta_u_nizu((-1328, -154), (-1322, -141), popuna=0.8)
pod([(-1330, -111), (-1329, -123), (-1318, -141), (-1307, -142), (-1296, -120), (-1303, -112), (-1314, -107),
     (-1322, -108)], boja('#85878a'), 0.085)
auta_u_nizu((-1323, -121), (-1314, -117), popuna=0.7)

# drveće i travnjaci oko bolnice: gusto prema Prijedorskoj i između doma i parkinga, rijetko na livadi južno
from zajedno import citaj as _citaj
ceste_ = [r for r in _citaj(izlaz(o['ime'], 'ceste.json'))]
odsjecci = [(B(a[:2]), B(b[:2]), r['sirina']) for r in ceste_ for a, b in zip(r['tacke'], r['tacke'][1:])
            if -1420 < a[0] < -1150 and -260 < a[1] < -20]
zgrade_ = [tlocrt(i_) for i_, t in tlocrti.items() if -1400 < t[0][0] < -1160 and -250 < t[0][1] < -20]
def slobodno(q, od_ceste, od_kuce):
    for a, b, s in odsjecci:
        d = b - a
        if d.length_squared and (q - a - d * max(0.0, min(1.0, (q - a).dot(d) / d.length_squared))).length < s / 2 + od_ceste: return False
    for Z in zgrade_:
        if unutra(Z, q): return False
        for a, b in zip(Z, Z[1:] + Z[:1]):
            d = b - a
            if (q - a - d * max(0.0, min(1.0, (q - a).dot(d) / max(1e-9, d.length_squared)))).length < od_kuce: return False
    return True
listopadno = [c_ for c_ in D.collections if c_.name.startswith('Proto · listopadno')]
parkinzi = [smjer_ccw([B(p) for p in pts]) for pts in (ISTOK, ZAPAD)]
stabala = 0
# ispred doma zdravlja su u stvarnosti trava i veliko drveće, uz zid samo uska staza
P_ = tlocrt('w447618600'); i_ = najbolja(P_, (1, -0.5))
pod([blizu_vani(P_, i_, 0.0, 0.3), blizu_vani(P_, i_, 1.0, 0.3), blizu_vani(P_, i_, 1.0, 3.2), blizu_vani(P_, i_, 0.0, 3.2)], PLOCE, 0.09)
parkinzi.append(smjer_ccw([B(blizu_vani(P_, i_, s_, d_)) for s_, d_ in ((-0.05, 0.0), (1.05, 0.0), (1.05, 5.5), (-0.05, 5.5))]))
# dvoja kola hitne pomoći: jedna uz ulaz u hitnu, druga na kolovozu kod travnatog ostrva
for od_, do_ in (((-1255.3, -175.4), (-1251.9, -167.4)), ((-1235.6, -179.5), (-1234.7, -170.5))):
    a_, b_ = B(od_), B(do_); c_ = (a_ + b_) / 2; u_ = (b_ - a_).normalized()
    ocisti_zelenilo(lambda t, c_=c_: (t - c_).length < 5.0)
    parkinzi.append(smjer_ccw([c_ + Vector(d_) for d_ in ((-5, -5), (5, -5), (5, 5), (-5, 5))]))
    hitna_pomoc(col, m, c_, math.atan2(u_.y, u_.x), zt(c_.x, c_.y) + 0.14)
# ostrvo usred kružnog prilaza: samo trava i jedna klupa
OSTRVO = smjer_ccw([B(p) for p in ((-1262, -184), (-1250, -165), (-1243, -163), (-1234, -167), (-1232, -174), (-1236, -190))])
ocisti_zelenilo(lambda t: unutra(OSTRVO, t))
parkinzi.append(OSTRVO)
kl_ = B((-1244.5, -175.0)); zk_ = zt(kl_.x, kl_.y)
DRVO_K = boja('#8a5a32')
m.kutija(kl_.x, kl_.y, zk_ + 0.42, 2.2, 0.6, 0.12, 0.5, DRVO_K)
n_k = Vector((-math.sin(0.5), math.cos(0.5)))
q_ = kl_ + n_k * 0.3; m.kutija(q_.x, q_.y, zk_ + 0.6, 2.2, 0.1, 0.5, 0.5, DRVO_K)
for st_ in (-0.85, 0.85):
    q_ = kl_ + Vector((math.cos(0.5), math.sin(0.5))) * st_; m.kutija(q_.x, q_.y, zk_, 0.12, 0.55, 0.45, 0.5, TAMNO)

def gaj(pts, razmak, velicina=(0.7, 1.05)):
    global stabala
    Q = [B(p) for p in pts]
    x = min(q.x for q in Q)
    while x < max(q.x for q in Q):
        y = min(q.y for q in Q)
        while y < max(q.y for q in Q):
            t = Vector((x + rnd.uniform(-0.35, 0.35) * razmak, y + rnd.uniform(-0.35, 0.35) * razmak)); y += razmak
            if not unutra(Q, t) or any(unutra(P_, t) for P_ in parkinzi) or not slobodno(t, 2.0, 3.2): continue
            e = D.objects.new('Bolnica · drvo %d' % stabala, None); e.instance_type = 'COLLECTION'
            e.instance_collection = listopadno[rnd.randrange(len(listopadno))]
            v = rnd.uniform(*velicina); e.location = (t.x, t.y, zt(t.x, t.y) - 0.2); e.scale = (v, v, v)
            e.rotation_euler = (0, 0, rnd.uniform(0, math.tau)); col.objects.link(e); stabala += 1
        x += razmak
gaj([(-1318, -216), (-1272, -224), (-1233, -208), (-1229, -192), (-1262, -190), (-1300, -170), (-1322, -197)], 6.0, (0.8, 1.2))
gaj([(-1254, -184), (-1235, -190), (-1231, -170), (-1226, -149), (-1228, -130), (-1237, -111), (-1247, -113), (-1236, -126), (-1255, -168)], 5.5)
gaj([(-1200, -194), (-1192, -188), (-1193, -100), (-1210, -98), (-1196, -141)], 7.0)
gaj([(-1360, -218), (-1330, -214), (-1342, -188), (-1358, -193)], 6.5)
gaj([(-1346, -86), (-1300, -66), (-1215, -64), (-1198, -102), (-1232, -96), (-1275, -68), (-1332, -92)], 13.0, (0.6, 1.0))
log('Bolnica: parking i %d stabala' % stabala)

# =============================================== Robot ==============================================
SIVA = boja('#b9bcbe'); SIVA_T = boja('#55585d')
P = tlocrt('w173434117'); z0 = min(zt(p.x, p.y) for p in P); H = 7.4; imena.append('w173434117')
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 3.4, SIVA_T); ploha(0, L, 3.4, H, SIVA)
    s = 3.0
    while s < L: ploha(s - 0.03, s + 0.03, 3.4, H, LIM_T, 0.03); s += 3.0
krov(P, z0 + H, 'ravni', boja('#d4d5d3'))
zap = najbolja(P, (-1, 0.25)); sj = najbolja(P, (-0.25, -1))
for i, od, do in ((sj, 0.02, 0.98), (zap, 0.0, 1.0)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    # izlog uz sjeverozapadni ugao
    a_, b_ = (od * L, do * L)
    if i == zap:
        blizi = (P[i] - P[sj]).length < (P[(i + 1) % len(P)] - P[sj]).length
        a_, b_ = (0.2, 15.0) if blizi else (L - 15.0, L - 0.2)
    ploha(a_, b_, 0.1, 3.2, STAKLO, 0.06)
    s = a_
    while s <= b_: ploha(s - 0.05, s + 0.05, 0.1, 3.2, TAMNO, 0.09); s += 1.6
    ploha(a_, b_, 2.35, 2.45, TAMNO, 0.09)
L = (P[(zap + 1) % len(P)] - P[zap]).length
blizi = (P[zap] - P[sj]).length < (P[(zap + 1) % len(P)] - P[sj]).length
natpis(P, z0, zap, 'ROBOT', 5.6, 8.0, 1.5, CRVENA, pomak=(10.0 / L) if blizi else 1 - 10.0 / L)
natpis(P, z0, sj, 'ROBOT', 5.4, 8.0, 1.4, CRVENA)
for i in (zap, sj):
    pod([blizu_vani(P, i, 0.0, 0.2), blizu_vani(P, i, 1.0, 0.2), blizu_vani(P, i, 1.0, 6.0), blizu_vani(P, i, 0.0, 6.0)], PLOCE)
for k_ in range(7):                                      # male jele u travi uz Bulevar
    q = B(blizu_vani(P, zap, 0.08 + k_ * 0.13, 8.0)); z = zt(q.x, q.y)
    for j, (s_, h_) in enumerate(((1.5, 0.3), (1.1, 1.0), (0.7, 1.7))):
        m.kutija(q.x, q.y, z + h_, s_, s_, 0.75, j * 0.7, boja('#2f5a33'))
auta_u_nizu(blizu_vani(P, sj, 0.0, 9.0), blizu_vani(P, sj, 1.0, 9.0), popuna=0.6)
pod([blizu_vani(P, sj, 0.0, 6.0), blizu_vani(P, sj, 1.0, 6.0), blizu_vani(P, sj, 1.0, 13.0), blizu_vani(P, sj, 0.0, 13.0)], ASFALT, 0.05, ocisti=True)

# ========================================= trgovine uz Bulevar ======================================
def trgovina(osm, red, zid, traka, prema, etaza=1, vis=4.6, slovo=1.1):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P); H = etaza * vis; imena.append(osm)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, H + 0.9, zid)
        ploha(0, L, H - 0.55, H + 0.55, traka, 0.04)
        br = int(L // 3.2)
        for f in range(1, etaza):
            for j in range(br):
                s = (L - br * 3.2) / 2 + 3.2 * (j + 0.5); ploha(s - 0.8, s + 0.8, f * vis + 0.9, f * vis + 2.4, STAKLO, 0.06)
    krov(P, z0 + H + 0.9, 'ravni', boja('#d6d6d2'))
    i = najbolja(P, prema)
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(1.0, L - 1.0, 0.1, 2.9, STAKLO, 0.06)
    s = 1.0
    while s <= L - 1.0: ploha(s - 0.05, s + 0.05, 0.1, 2.9, BIJELO, 0.09); s += 1.8
    blok(L / 2, 3.05, L - 1.0, 1.1, 0.16, traka, 0.0)
    natpis(P, z0, i, red, H, 11.0, slovo, traka)
    return P, i

Pb, ib = trgovina('w509621747', 'BINGO', BIJELO, CRVENA, (0.72, -0.7), vis=4.4, slovo=1.3)
Pk, ik = trgovina('w225592691', 'HIPER KORT', boja('#e4e2db'), boja('#1f5fa8'), (-1, 0.2), vis=5.0)
pod([blizu_vani(Pk, ik, 0.0, 1.5), blizu_vani(Pk, ik, 1.0, 1.5), blizu_vani(Pk, ik, 1.0, 9.0), blizu_vani(Pk, ik, 0.0, 9.0)], ASFALT)
auta_u_nizu(blizu_vani(Pk, ik, 0.05, 5.5), blizu_vani(Pk, ik, 0.95, 5.5))
Pm, im_ = trgovina('w731722141', 'MEGA CENTAR', boja('#e8e6e0'), CRVENA, (0.2, 1), etaza=2, vis=3.9)
trgovina('w509629132', 'MEGA CENTAR', boja('#e8e6e0'), PLAVA, (0.2, 1), vis=4.4, slovo=0.8)
q = B(blizu_vani(Pm, im_, 0.7, 2.4)); zz = zt(q.x, q.y)       # dostavni kamion
m.kutija(q.x, q.y, zz + 0.7, 5.2, 2.3, 2.4, 0.1, BIJELO); m.kutija(q.x - 3.3, q.y - 0.33, zz + 0.5, 1.8, 2.3, 1.9, 0.1, CRVENA)
for du in (-3.3, -0.8, 1.8):
    m.kutija(q.x + du, q.y + du * 0.1, zz, 0.9, 2.45, 0.8, 0.1, TAMNO)

# ========================================== autobuska stanica =======================================
P = tlocrt('w1080916725'); imena.append('w1080916725')
rubovi = sorted(range(4), key=lambda i: -(P[(i + 1) % 4] - P[i]).length)[:2]
os_a = (P[rubovi[0]] + P[(rubovi[0] + 1) % 4]) / 2; os_b = (P[rubovi[1]] + P[(rubovi[1] + 1) % 4]) / 2
kratke = [i for i in range(4) if i not in rubovi]
A_ = (P[kratke[0]] + P[(kratke[0] + 1) % 4]) / 2; Bb = (P[kratke[1]] + P[(kratke[1] + 1) % 4]) / 2
d = Bb - A_; L = d.length; u = d / L; v = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
if v.x < 0: v = -v                                        # v prema istoku, na perone
zz = min(zt(A_.x, A_.y), zt(Bb.x, Bb.y))
for k_ in range(int(L // 5) + 1):
    for s in (-2.6, 2.6):
        q = A_ + u * min(L - 0.2, k_ * 5.0 + 0.2) + v * s
        m.kutija(q.x, q.y, zt(q.x, q.y), 0.18, 0.18, zz + 4.1 - zt(q.x, q.y), ang, boja('#3f5f45'))
c = (A_ + Bb) / 2
m.kutija(c.x, c.y, zz + 4.1, L + 1.2, 7.0, 0.16, ang, boja('#3f7a52'))
m.kutija(c.x, c.y, zz + 4.26, L + 0.6, 3.6, 0.28, ang, boja('#356945'))
q = c + v * 3.62
m.kutija(q.x, q.y, zz + 4.1, 11.0, 0.14, 1.1, ang, boja('#1f6b45'))
tekst(col, 'Natpis stanica', 'AUTOBUSKA STANICA', (q.x + v.x * 0.15, q.y + v.y * 0.15, zz + 4.65), v, 0.75, 10.4, tuple(BIJELO), 2.0)
for k_ in range(6):                                       # klupe pod nadstrešnicom
    q = A_ + u * (6 + k_ * 8.0) - v * 1.8
    m.kutija(q.x, q.y, zt(q.x, q.y) + 0.4, 2.2, 0.5, 0.12, ang, boja('#8a5a32'))
plato = [(407, 190), (420, 187), (436, 250), (424, 255)]
pod([(398, 192), (411, 189), (430, 262), (416, 266)], ASFALT, 0.045)
def autobus(p, ang_, rgb):
    q = B(p); z = zt(q.x, q.y) + 0.06; ca, sa = math.cos(ang_), math.sin(ang_)
    m.kutija(q.x, q.y, z + 0.5, 11.0, 2.5, 1.1, ang_, rgb)
    m.kutija(q.x, q.y, z + 1.6, 10.8, 2.52, 1.0, ang_, STAKLO)
    m.kutija(q.x, q.y, z + 2.6, 11.0, 2.5, 0.45, ang_, BIJELO)
    for du in (-3.9, 3.6): m.kutija(q.x + ca * du, q.y + sa * du, z, 1.1, 2.6, 0.95, ang_, TAMNO)
ang_bus = math.atan2(u.y, u.x)
for t, rgb in ((0.22, boja('#e6e7e8')), (0.68, boja('#2b5ea8'))):
    q = A_ + u * (L * t) + v * 6.0; autobus((q.x, -q.y), ang_bus, rgb)

# ========================================= stadion NK Podgrmeč ======================================
SR = [B(p) for p in ((298, 407), (348, 502), (402, 474), (352, 379))]
O = SR[0]; U = SR[1] - SR[0]; V = SR[3] - SR[0]; LU, LV = U.length, V.length; uu, vv_ = U / LU, V / LV
def T(s, t): return O + uu * s + vv_ * t
def na_travi(pts, rgb, dz):
    P_ = smjer_ccw([T(s, t) for s, t in pts]); ploha_po_terenu(m, P_, lambda p: zt(p.x, p.y) + dz, rgb, 3.0)
ocisti_zelenilo(lambda t: unutra(smjer_ccw([T(-3, -3), T(LU + 3, -3), T(LU + 3, LV + 3), T(-3, LV + 3)]), t))
pruga = (LU - 4) / 12
for i in range(12):
    na_travi([(2 + i * pruga, 2), (2 + (i + 1) * pruga, 2), (2 + (i + 1) * pruga, LV - 2), (2 + i * pruga, LV - 2)],
             boja('#5f9a45') if i % 2 else boja('#6fab50'), 0.05)
def crta(s0, t0, s1, t1, deb=0.22):
    a, b = Vector((s0, t0)), Vector((s1, t1)); d_ = (b - a).normalized(); n_ = Vector((-d_.y, d_.x)) * deb / 2
    na_travi([tuple(a - n_), tuple(b - n_), tuple(b + n_), tuple(a + n_)], CRTA, 0.09)
def okvir_crta(s0, t0, s1, t1):
    crta(s0, t0, s1, t0); crta(s1, t0, s1, t1); crta(s1, t1, s0, t1); crta(s0, t1, s0, t0)
okvir_crta(3, 3, LU - 3, LV - 3); crta(LU / 2, 3, LU / 2, LV - 3)
for k_ in range(32):
    a0, a1 = k_ * math.tau / 32, (k_ + 1) * math.tau / 32
    crta(LU / 2 + 9 * math.cos(a0), LV / 2 + 9 * math.sin(a0), LU / 2 + 9 * math.cos(a1), LV / 2 + 9 * math.sin(a1))
for kraj, sm in ((3, 1), (LU - 3, -1)):
    okvir_crta(kraj, LV / 2 - 18, kraj + sm * 15, LV / 2 + 18)
    okvir_crta(kraj, LV / 2 - 8, kraj + sm * 5, LV / 2 + 8)
    for t in (LV / 2 - 3.66, LV / 2 + 3.66):
        q = T(kraj, t); greda(m, (q.x, q.y, zt(q.x, q.y)), (q.x, q.y, zt(q.x, q.y) + 2.44), 0.16, BIJELO)
        r = T(kraj - sm * 1.8, t); greda(m, (q.x, q.y, zt(q.x, q.y) + 2.44), (r.x, r.y, zt(r.x, r.y)), 0.1, BIJELO)
    a, b = T(kraj, LV / 2 - 3.66), T(kraj, LV / 2 + 3.66)
    greda(m, (a.x, a.y, zt(a.x, a.y) + 2.44), (b.x, b.y, zt(b.x, b.y) + 2.44), 0.16, BIJELO)
for s0, t0, s1, t1 in ((0, 0, LU, 0), (LU, 0, LU, LV), (LU, LV, 0, LV), (0, LV, 0, 0)):      # ograda terena
    a, b = T(s0, t0), T(s1, t1); br = int((b - a).length // 3)
    for i in range(br):
        p, q = a.lerp(b, i / br), a.lerp(b, (i + 1) / br)
        greda(m, (p.x, p.y, zt(p.x, p.y)), (p.x, p.y, zt(p.x, p.y) + 1.1), 0.1, LIM)
        greda(m, (p.x, p.y, zt(p.x, p.y) + 1.05), (q.x, q.y, zt(q.x, q.y) + 1.05), 0.1, LIM)
# natkrivena tribina na zapadnoj strani (OSM w1080917710)
P = tlocrt('w1080917710'); imena.append('w1080917710')
duge = sorted(range(len(P)), key=lambda i: -(P[(i + 1) % len(P)] - P[i]).length)[:2]
cs = sum(SR, Vector((0, 0))) / 4
pr = min(duge, key=lambda i: ((P[i] + P[(i + 1) % len(P)]) / 2 - cs).length)
a, b = P[pr], P[(pr + 1) % len(P)]; d = b - a; L = d.length; u = d / L; n = normala(P, pr); ang = math.atan2(u.y, u.x)
dub = max((p - a).dot(-n) for p in P); zz = min(zt(p.x, p.y) for p in P)
for r in range(4):
    q = a + u * (L / 2) - n * (0.6 + r * dub / 4.6)
    m.kutija(q.x, q.y, zz, L, dub / 4.6, 0.55 + r * 0.5, ang, boja('#b4b1a8'))
    s = 0.6
    while s < L - 0.6:
        c = a + u * s - n * (0.6 + r * dub / 4.6)
        m.kutija(c.x, c.y, zz + 0.55 + r * 0.5, 0.55, 0.45, 0.22, ang, PLAVA if int(s / 8) % 2 == 0 else BIJELO); s += 0.75
for k_ in range(int(L // 6) + 1):
    q = a + u * min(L - 0.2, k_ * 6 + 0.2) - n * (dub + 0.2)
    m.kutija(q.x, q.y, zz, 0.25, 0.25, 5.2, ang, TAMNO)
q = a + u * (L / 2) - n * (dub * 0.55)
m.kutija(q.x, q.y, zz + 5.2, L + 1.0, dub + 1.6, 0.18, ang, boja('#3f6ea8'))
q = a + u * (L / 2) + n * 0.25
tekst(col, 'Natpis stadion', 'NK PODGRMEČ', (q.x - n.x * (0.55 * dub - 0.2), q.y - n.y * (0.55 * dub - 0.2), zz + 5.65), n, 0.9, 12.0, tuple(BIJELO), 1.0)

# =============================================== džamije ============================================
def prsten(c, r, z, br=8, faza=0.0):
    return [(c.x + r * math.cos(faza + i * math.tau / br), c.y + r * math.sin(faza + i * math.tau / br), z) for i in range(br)]
def tijelo(c, r0, r1, z0_, z1_, rgb, br=8):
    a, b = prsten(c, r0, z0_, br, math.pi / br), prsten(c, r1, z1_, br, math.pi / br)
    for i in range(br): m.poly([a[i], a[(i + 1) % br], b[(i + 1) % br], b[i]], rgb)

def dzamija(osm, munara_vis=24.0, kupola=boja('#6f7a80')):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P); H = 6.4; imena.append(osm)
    ocisti_zelenilo(lambda t: (t - sredina(P)).length < 13)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, 0.6, SOKL); ploha(0, L, 0.6, H, BIJELO)
        blok(L / 2, H - 0.15, L + 0.3, 0.25, 0.3, boja('#d9d2bf'))
        br = int(L // 3.0)
        for j in range(br):
            s = (L - br * 3.0) / 2 + 3.0 * (j + 0.5)
            ploha(s - 0.62, s + 0.62, 1.5, 4.3, boja('#cfc6ae'), 0.04)
            ploha(s - 0.5, s + 0.5, 1.6, 4.1, STAKLO, 0.07)
            m.poly([tacka(s - 0.5, 4.1, 0.07), tacka(s + 0.5, 4.1, 0.07), tacka(s + 0.25, 4.65, 0.07), tacka(s, 4.85, 0.07), tacka(s - 0.25, 4.65, 0.07)], STAKLO)
    mansarda(m, P, z0 + H, 1.7, 2.6, 0.35, LIM_T, vrh=LIM)
    c = sredina(P); r = min((c - (P[i] + P[(i + 1) % len(P)]) / 2).length for i in range(len(P))) * 0.7
    tijelo(c, r, r, z0 + H + 1.7, z0 + H + 3.2, BIJELO)
    nivoi = [(1.04, 0.0), (0.93, 0.36), (0.72, 0.66), (0.42, 0.87), (0.06, 0.98)]
    for (r0, h0), (r1, h1) in zip(nivoi[:-1], nivoi[1:]):
        tijelo(c, r * r0, r * r1, z0 + H + 3.2 + h0 * r, z0 + H + 3.2 + h1 * r, kupola, 12)
    m.kutija(c.x, c.y, z0 + H + 3.2 + r * 0.95, 0.12, 0.12, 1.3, 0, ZUTA)
    # munara na uglu
    ug = max(P, key=lambda p: p.x - p.y * 0.3); q = ug + (ug - c).normalized() * 0.9
    tijelo(q, 1.15, 1.05, z0 - 0.5, z0 + 7.0, BIJELO)
    tijelo(q, 0.9, 0.75, z0 + 7.0, z0 + munara_vis * 0.72, BIJELO)
    zb = z0 + munara_vis * 0.72
    tijelo(q, 0.75, 1.5, zb - 0.6, zb, boja('#d9d2bf'), 10)
    tijelo(q, 1.5, 1.5, zb, zb + 0.9, BIJELO, 10)
    m.poly(prsten(q, 1.5, zb + 0.9, 10, math.pi / 10), LIM)
    tijelo(q, 0.68, 0.64, zb, z0 + munara_vis, BIJELO)
    tijelo(q, 0.9, 0.04, z0 + munara_vis, z0 + munara_vis + 5.2, kupola, 10)
    m.kutija(q.x, q.y, z0 + munara_vis + 5.0, 0.1, 0.1, 1.0, 0, ZUTA)
    # noću: kandilji oko šerefe i pod vrhom munare, a u džamiji svijetle svi prozori
    oznaka(col, 'Kandilj', (q.x, q.y, zb + 0.9), r=1.7)
    oznaka(col, 'Kandilj', (q.x, q.y, z0 + munara_vis + 0.1), r=1.05)
    oznaka(col, 'Džamija svjetlo', (c.x, c.y, z0), r=max((p - c).length for p in P) + 1.0)
    i = najbolja(P, (-0.6, 1)); ulaz(P, z0, i, boja('#6f7a80'), 2.8)
    pod([(x, -y) for x, y in ((c.x - 11, c.y - 11), (c.x + 11, c.y - 11), (c.x + 11, c.y + 11), (c.x - 11, c.y + 11))], PLOCE, 0.04, ocisti=False)

dzamija('w346175347', 25.0)
dzamija('w387996518', 27.0, boja('#4f7f6a'))
dzamija('w294800384', 22.0)

# ================================================ firme =============================================
def hala(osm, zid, traka, rkrov, vis, red, prema, vrata=3):
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P); imena.append(osm)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, 1.1, SOKL); ploha(0, L, 1.1, vis, zid)
        ploha(0, L, vis - 1.0, vis - 0.15, traka, 0.04)
        s = 2.0
        while s < L: ploha(s - 0.04, s + 0.04, 1.1, vis - 1.0, LIM_T, 0.03); s += 2.0
        br = int(L // 7)
        for j in range(br):
            s = L * (j + 0.5) / br; ploha(s - 1.6, s + 1.6, vis - 2.7, vis - 1.5, STAKLO, 0.06)
    krov(P, z0 + vis, 'ravni', rkrov)
    for k_ in range(10):
        c = sredina(P).lerp(P[k_ % len(P)], 0.25 + 0.05 * k_)
        if unutra(P, c): m.kutija(c.x, c.y, z0 + vis, 4.0, 1.4, 0.25, (P[1] - P[0]).angle_signed(Vector((1, 0))), STAKLO if k_ % 2 else LIM_T)
    i = najbolja(P, prema)
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    for j in range(vrata):
        s = L * (j + 0.5) / vrata - 2.0
        if s - 2.0 < 0: continue
        ploha(s - 2.0, s + 2.0, 0.05, 4.0, boja('#7d8286'), 0.09)
        for k_ in range(8): ploha(s - 2.0, s + 2.0, 0.4 + k_ * 0.45, 0.45 + k_ * 0.45, TAMNO, 0.11)
    natpis(P, z0, i, red, vis - 0.55, 14.0, 1.0, traka, pomak=0.5)
    pod([blizu_vani(P, i, 0.0, 0.3), blizu_vani(P, i, 1.0, 0.3), blizu_vani(P, i, 1.0, 14.0), blizu_vani(P, i, 0.0, 14.0)], ASFALT, 0.05)
    auta_u_nizu(blizu_vani(P, i, 0.05, 10.0), blizu_vani(P, i, 0.6, 10.0), popuna=0.7)
    return P, i

hala('w1145939239', boja('#dcdedd'), PLAVA, boja('#c9ccce'), 8.0, 'REMUS', (1, 0.4), 5)
hala('w686399779', boja('#c9cdd1'), boja('#24457c'), boja('#aeb3b7'), 8.4, 'GAT d.o.o.', (-0.8, -0.5), 3)
hala('w686399797', boja('#d8d8d3'), boja('#4a4e55'), boja('#c0c2c1'), 7.2, 'BOSNIA GRANIT', (0.9, -0.4), 2)
q = B((432, 1806))                                        # naslagani blokovi granita
for k_ in range(14):
    c = q + Vector(((k_ % 5) * 2.4, -(k_ // 5) * 2.2))
    m.kutija(c.x, c.y, zt(c.x, c.y), 1.8, 1.3, 0.7 + (k_ % 3) * 0.35, 0.15 * (k_ % 4), boja(('#6f6a68', '#9b9794', '#4c4a4b', '#a4796a')[k_ % 4]))
trgovina('w686404065', 'EŠE', boja('#e9e5d8'), boja('#3f7f3a'), (-1, 0), vis=4.2, slovo=1.2)

# ======================================= džemat Kruhari-Jezernice ===================================
P = tlocrt('ms_669_707'); z0 = min(zt(p.x, p.y) for p in P)
i = najbolja(P, (0, 1))
natpis(P, z0, i, 'DŽEMAT KRUHARI-JEZERNICE', 3.0, 8.0, 0.5, boja('#1f5a3a'))

# ====================================== sportsko igralište Partizan =================================
def linije(pts, rgb=CRTA, dz=0.13, deb=0.14):
    for a, b in zip(pts, pts[1:] + pts[:1]):
        a_, b_ = B(a), B(b); d_ = (b_ - a_).normalized(); n_ = Vector((-d_.y, d_.x)) * deb / 2
        m.poly([(q.x, q.y, zt(q.x, q.y) + dz) for q in (a_ - n_, b_ - n_, b_ + n_, a_ + n_)], rgb)
def gol(x, z, sirina=3.0, visina=2.0):
    for dz_ in (-sirina / 2, sirina / 2):
        q = B((x, z + dz_)); greda(m, (q.x, q.y, zt(q.x, q.y)), (q.x, q.y, zt(q.x, q.y) + visina), 0.12, BIJELO)
    a_, b_ = B((x, z - sirina / 2)), B((x, z + sirina / 2))
    greda(m, (a_.x, a_.y, zt(a_.x, a_.y) + visina), (b_.x, b_.y, zt(b_.x, b_.y) + visina), 0.12, BIJELO)
pod([(214, 62), (270, 56), (272, 118), (216, 120)], boja('#b8b0a0'), 0.04)
pod([(237, 68), (258, 68), (259.5, 91), (239, 93)], boja('#9a9c9e'), 0.08, ocisti=False)
linije([(238.2, 69.4), (256.8, 69.4), (258.2, 89.8), (240.0, 91.4)])
linije([(247.5, 69.4), (249.0, 90.6)])
for x0_, sm in ((238.9, 1), (257.6, -1)):
    luk = [(x0_ + sm * 6 * math.cos(t * math.pi / 10 - math.pi / 2), 80.5 + 6 * math.sin(t * math.pi / 10 - math.pi / 2)) for t in range(11)]
    for a, b in zip(luk[:-1], luk[1:]): linije([a, b])
    gol(x0_, 80.5)
pod([(216, 65), (228, 65), (230, 91), (218, 93)], boja('#7d6f9e'), 0.08, ocisti=False)
linije([(216.8, 66), (227.3, 66), (229.1, 90.2), (218.7, 91.8)])
linije([(219.8, 66), (224.4, 66), (224.7, 72), (220.1, 72)], boja('#e08a4a'))
for x, z in ((222.2, 66.6), (223.8, 90.6)):
    q = B((x, z)); zz = zt(q.x, q.y)
    m.kutija(q.x, q.y, zz, 0.18, 0.18, 3.4, 0, TAMNO); m.kutija(q.x, q.y, zz + 2.9, 1.8, 0.1, 1.05, 0, BIJELO)
    m.kutija(q.x, q.y - 0.1, zz + 3.05, 0.6, 0.06, 0.45, 0, CRVENA)
pod([(242, 95), (253, 93), (257, 115), (245, 116)], boja('#6fa04c'), 0.09, ocisti=False)
for r in range(4):                                         # zelene stepenaste klupe sjeverno
    a_, b_ = B((236, 65 - r * 1.5)), B((266, 60.5 - r * 1.5)); c = (a_ + b_) / 2; d_ = b_ - a_
    m.kutija(c.x, c.y, zt(c.x, c.y), d_.length, 0.6, 0.45 + r * 0.45, math.atan2(d_.y, d_.x), boja('#4f7a4a'))

# ============================ ograđeni plac s halom uz Bulevar 5. korpusa ===========================
plac = [(-955, 684), (-908, 699), (-854, 690), (-873, 741), (-917, 763), (-945, 733)]
pod(plac, boja('#a89c84'), 0.05)
H_ = smjer_ccw([B(p) for p in ((-957, 669), (-906, 692), (-909, 706), (-960, 683))])
ocisti_zelenilo(lambda t: unutra(H_, t))
z0 = min(zt(p.x, p.y) for p in H_)
for i in range(4):
    L, u, n, blok, ploha, tacka = lice(H_, m, i, z0)
    ploha(0, L, -0.8, 5.4, boja('#c6c8c6'))
    if L > 25:
        for j in range(8): ploha(L * (j + 0.5) / 8 - 1.3, L * (j + 0.5) / 8 + 1.3, 0.05, 3.6, boja('#5c6166') if j % 3 else TAMNO, 0.06)
mansarda(m, H_, z0 + 5.4, 1.8, 5.0, 0.4, boja('#8f959a'), vrh=boja('#a3a9ad'))
imena.append('plac s halom')
for a, b in zip(plac, plac[1:] + plac[:1]):                # žičana ograda
    a_, b_ = B(a), B(b); br = max(1, int((b_ - a_).length // 2.5))
    if a == plac[-1]: continue                              # strana uz cestu ostaje s ulazom
    for i in range(br):
        p, q = a_.lerp(b_, i / br), a_.lerp(b_, (i + 1) / br)
        greda(m, (p.x, p.y, zt(p.x, p.y)), (p.x, p.y, zt(p.x, p.y) + 1.8), 0.1, LIM_T)
        for h_ in (0.7, 1.3, 1.75): greda(m, (p.x, p.y, zt(p.x, p.y) + h_), (q.x, q.y, zt(q.x, q.y) + h_), 0.05, LIM_T)
slog = [boja(h) for h in ('#d8d4ca', '#b9b5ab', '#9d9a92', '#c4a27a', '#8a5a40', '#dfe0df')]
for k_ in range(46):                                      # naslagani materijal
    x, z = -940 + (k_ % 9) * 8.2 + rnd.uniform(-2, 2), 708 + (k_ // 9) * 8.0 + rnd.uniform(-2, 2)
    q = B((x, z))
    if not unutra(smjer_ccw([B(p) for p in plac]), q) or rnd.random() < 0.25: continue
    ang_ = rnd.choice((0.35, 1.9, -0.4))
    for r in range(rnd.randint(1, 3)):
        m.kutija(q.x, q.y, zt(q.x, q.y) + r * 0.45, rnd.uniform(2.5, 4.6), rnd.uniform(1.0, 1.8), 0.4, ang_, rnd.choice(slog))

m.objekat(col, kit.mat_atribut('Bitne zgrade · boje', 0.75))
log('bitne zgrade: %d tlocrta' % len(imena))
