# Faza znamenitosti (generator): trgovački centar Tehnomobil (Džemala Bijedića) i zgrade oko njegovog
# zapadnog ulaza: dvije visoke stambene zgrade, niz garaža, nedovršena zgrada od blok opeke i šarena kuća.
# Izvori: korisnikovi satelitski snimci i fotografije, Google Street View (august 2024):
# - Tehnomobil zapad: zabat sav u plavom staklu od prvog sprata do krova, antenski nosač na sljemenu,
#   bijelo prizemlje s ulazom; sredina: duga bijela krila; istok: zaobljeno pročelje s narandžastim trakama
# - zapadna visoka zgrada (44.76742, 16.66074): sivo-losos, balkoni, natpis na vrhu, smeđi krov
# - istočna visoka zgrada (44.76743, 16.66117): siva, tamni krov s zabatima (većinom po satelitu)
# - garaže (44.76756, 16.65996): dugi niz pod svijetlim limom
# Mjere svake zgrade su u njenom okviru: u = metri duž duže osi, v = metri poprijeko.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Tehnomobil')                    # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Tehnomobil')
rnd = random.Random(52)
m = kit.Mreza('Tehnomobil')
tanjiri = kit.Mreza('Tehnomobil · tanjiri svjetiljki')

BIJELO = boja('#eeede8'); BIJELI_ZID = boja('#e6e5df'); SOKL = boja('#8f8c86'); TAMNO = boja('#2c2d30')
STAKLO = boja('#3b4e62'); STAKLO_P = boja('#34516f'); STAKLO_S = boja('#47647f'); OKVIR_ST = boja('#c3c8cc')
NARANDZA = boja('#d98a5c'); LOSOS = boja('#e29a80'); SIVA = boja('#b9b9b5'); SIVA_T = boja('#a3a4a2')
KROV_SMEDJI = boja('#6e5249'); KROV_SIVI = boja('#8a807a'); KROV_TAMNI = boja('#55464a'); KROV_CRIJEP = boja('#b4553c')
KROV_RAVNI = boja('#a9abab'); STREHA = boja('#4a3a36'); OGRADA = boja('#7d8388'); PLOCA = boja('#c9c6bf')
OPEKA = boja('#bd6038'); OPEKA_T = boja('#a9522f'); SERKLAZ = boja('#a6a29a'); LIM = boja('#cfd2d1'); LIM_R = boja('#b2b6b6')
VRATA_G = boja('#9a9e9c'); BRESKVA = boja('#eab9a0'); ROZA = boja('#b8567c'); ZELENA_K = boja('#5fb447'); DRVO = boja('#8a5a33')
BETON = boja('#a8a59c'); ASFALT = boja('#8b8c8e'); ZIVICA = boja('#3e6a2e'); ZIVICA_2 = boja('#4d7a33'); CRTA = boja('#e6e4dc')


class Okvir:
    """pravokutni okvir zgrade: ishodište (x, z), smjer osi u (x, z); v je desno od u (prema jugu za u na istok)"""
    def __init__(s, x, z, ux, uz):
        s.o = Vector((x, z)); s.u = Vector((ux, uz)).normalized(); s.v = Vector((-s.u.y, s.u.x))
        a = B((s.u.x, s.u.y)); s.ang = math.atan2(a.y, a.x)

    def p(s, u, v):
        q = s.o + s.u * u + s.v * v; return B((q.x, q.y))

    def n(s, du, dv):
        d = s.u * du + s.v * dv; return Vector((d.x, -d.y)).normalized()

    def poli(s, pts): return smjer_ccw([s.p(*q) for q in pts])

    def rect(s, u0, u1, v0, v1): return s.poli(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))

    def kutija(s, u, v, z, du, dv, h, rgb):
        c = s.p(u, v); m.kutija(c.x, c.y, z, du, dv, h, s.ang, rgb)

    def lice(s, P, smjer, z0):
        d = s.n(*smjer); i = max(range(len(P)), key=lambda i: normala(P, i).dot(d))
        return lice(P, m, i, z0)


def z_tla(P): return min(zt(p.x, p.y) for p in P)


def zgrada(P, rgb, h, sokl=0.4, rgb_sokla=SOKL):
    """zidovi po tlocrtu; vraća kotu tla"""
    z0 = z_tla(P); ocisti_zelenilo(lambda t: unutra(P, t))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        ploha(0, L, -0.8, sokl, rgb_sokla); ploha(0, L, sokl, h, rgb)
    return z0


def prozor(ploha, s0, s1, za, zb, okvir_=BIJELO, staklo_=STAKLO, krilo=True):
    ploha(s0 - 0.09, s1 + 0.09, za - 0.09, zb + 0.09, okvir_, 0.04); ploha(s0, s1, za, zb, staklo_, 0.07)
    if krilo: ploha((s0 + s1) / 2 - 0.04, (s0 + s1) / 2 + 0.04, za, zb, okvir_, 0.09)


def red_prozora(lc, s0, s1, za, zb, razmak=2.6, sir=1.2, **kw):
    L, u, n, blok, ploha, tacka = lc
    br = max(1, int((s1 - s0) // razmak)); korak = (s1 - s0) / br
    for j in range(br):
        c = s0 + korak * (j + 0.5); prozor(ploha, c - sir / 2, c + sir / 2, za, zb, **kw)


def dvovodni(f, u0, u1, v0, v1, z, vis, rgb, zid, uzduz_u=True, pre=0.45, prez=0.5, zabati=(True, True)):
    """krov na dvije vode nad pravokutnikom; sljeme duž u (uzduz_u) ili duž v; zabati u boji zida"""
    def T(a, c, zz):
        q = f.p(a, c) if uzduz_u else f.p(c, a); return (q.x, q.y, zz)
    a0, a1, c0, c1 = (u0, u1, v0, v1) if uzduz_u else (v0, v1, u0, u1)
    sr = (c0 + c1) / 2; pad = vis / ((c1 - c0) / 2); zs = z - pre * pad
    for rub in (c0 - pre, c1 + pre):
        obje_strane(m, [T(a0 - prez, rub, zs), T(a1 + prez, rub, zs), T(a1 + prez, sr, z + vis), T(a0 - prez, sr, z + vis)], rgb)
        greda(m, T(a0 - prez, rub, zs), T(a1 + prez, rub, zs), 0.18, STREHA)
        for a in (a0 - prez, a1 + prez): greda(m, T(a, rub, zs), T(a, sr, z + vis), 0.2, STREHA)
    greda(m, T(a0 - prez, sr, z + vis), T(a1 + prez, sr, z + vis), 0.24, STREHA)
    for a, ima in zip((a0, a1), zabati):
        if ima: obje_strane(m, [T(a, c0, z), T(a, c1, z), T(a, sr, z + vis - 0.06)], zid)


def cetverovodni(f, u0, u1, v0, v1, z, vis, rgb, pre=0.7):
    """krov na četiri vode sa sljemenom duž u i tamnom strehom"""
    a0, a1, c0, c1 = u0 - pre, u1 + pre, v0 - pre, v1 + pre
    sr = (c0 + c1) / 2; uv = min((c1 - c0) / 2, (a1 - a0) / 2 - 0.2)
    def T(a, c, zz):
        q = f.p(a, c); return (q.x, q.y, zz)
    s0, s1 = T(a0 + uv, sr, z + vis), T(a1 - uv, sr, z + vis)
    uglovi = [T(a0, c0, z), T(a1, c0, z), T(a1, c1, z), T(a0, c1, z)]
    obje_strane(m, [uglovi[0], uglovi[1], s1, s0], rgb); obje_strane(m, [uglovi[2], uglovi[3], s0, s1], rgb)
    obje_strane(m, [uglovi[1], uglovi[2], s1], rgb); obje_strane(m, [uglovi[3], uglovi[0], s0], rgb)
    for i in range(4): greda(m, uglovi[i], uglovi[(i + 1) % 4], 0.28, STREHA)
    greda(m, s0, s1, 0.24, STREHA)


def dimnjak(f, u, v, z, h=1.6):
    f.kutija(u, v, z, 0.7, 0.7, h, boja('#7a6a62')); f.kutija(u, v, z + h, 0.85, 0.85, 0.18, TAMNO)


def pod(pts, rgb, dz, korak=2.5, ocisti=True):
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P


# ================================================ TEHNOMOBIL =================================================
# okvir: u = od zapadnog (staklenog) kraja prema istoku (Džemala Bijedića), v = od sjevera prema jugu
T = Okvir(-468.6, -145.0, 0.944, -0.331)
SIR = 13.4

# ---------------------------------------- zapadni dio: stakleni zabat -----------------------------------------
ZH, ZV, ZU = 9.0, 1.9, 25.0                     # streha, visina zabata, dužina dijela
SPRAT = 3.2                                     # od ove visine sve je staklo
P = T.rect(0, ZU, 0, SIR)
z0 = zgrada(P, BIJELI_ZID, ZH)
for strana in ((0, -1), (0, 1)):                # bočne strane: dva reda prozora i prizemlje
    lc = T.lice(P, strana, z0)
    for za, zb in ((1.1, 2.4), (4.2, 5.6), (6.8, 8.2)): red_prozora(lc, 1.0, lc[0] - 1.0, za, zb, 2.9, 1.2)
    lc[4](0, lc[0], SPRAT - 0.1, SPRAT + 0.15, SIVA_T, 0.04)

# stakleni zid, istaknut ispred prizemlja
ISTAK = 1.1


def stup_stakla(v):
    """visina stakla na poprečnoj koordinati v (prati zabat)"""
    return ZH + ZV * (1 - abs(v - SIR / 2) / (SIR / 2)) - 0.12


def staklo_ploha(u, va, vb, za, zb_a, zb_b, rgb, du=0.0):
    p, q = T.p(u - du, va), T.p(u - du, vb)
    obje_strane(m, [(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb_b), (p.x, p.y, z0 + zb_a)], rgb)


BR = 12
for j in range(BR):                             # mreža plavih stakala
    va, vb = SIR * j / BR, SIR * (j + 1) / BR
    za = SPRAT
    while za < max(stup_stakla(va), stup_stakla(vb)) - 0.1:
        ta, tb = min(za + 1.15, stup_stakla(va)), min(za + 1.15, stup_stakla(vb))
        if ta > za and tb > za:
            rgb = STAKLO_P if rnd.random() < 0.68 else (STAKLO_S if rnd.random() < 0.6 else STAKLO)
            staklo_ploha(-ISTAK, va + 0.05, vb - 0.05, za + 0.05, ta - 0.05, tb - 0.05, rgb, 0.04)
        za += 1.15
    staklo_ploha(-ISTAK, va, vb, SPRAT, stup_stakla(va), stup_stakla(vb), OKVIR_ST)      # podloga = okviri
for rub in (0.0, SIR):                          # bokovi istaka
    a, b = T.p(-ISTAK, rub), T.p(0, rub)
    obje_strane(m, [(a.x, a.y, z0 + SPRAT), (b.x, b.y, z0 + SPRAT), (b.x, b.y, z0 + ZH), (a.x, a.y, z0 + ZH)], OKVIR_ST)
T.kutija(-ISTAK / 2, SIR / 2, z0 + SPRAT - 0.3, ISTAK, SIR + 0.1, 0.3, BIJELO)
for j in (2, 9, 10):                            # otvorena krila prozora
    va = SIR * j / BR
    p, q = T.p(-ISTAK - 0.45, va + 0.08), T.p(-ISTAK - 0.45, va + 1.04)
    a, b = T.p(-ISTAK - 0.05, va + 0.08), T.p(-ISTAK - 0.05, va + 1.04)
    obje_strane(m, [(p.x, p.y, z0 + 6.7), (q.x, q.y, z0 + 6.7), (b.x, b.y, z0 + 7.8), (a.x, a.y, z0 + 7.8)], STAKLO_S)

# prizemlje zapadnog pročelja: lijevo (sjever) bijeli zid sa staklenim ciglama, desno stakleni ulaz
lc = T.lice(P, (-1, 0), z0)
for v_a, v_b, vrsta in ((1.0, 5.4, 'cigle'), (7.4, 12.6, 'ulaz')):
    for j in range(int((v_b - v_a) / 0.86)):
        va = v_a + j * 0.86
        if vrsta == 'cigle':
            staklo_ploha(0, va, va + 0.8, 1.7, 2.25, 2.25, STAKLO_S, 0.05); staklo_ploha(0, va, va + 0.8, 2.3, 2.85, 2.85, STAKLO_S, 0.05)
        else:
            staklo_ploha(0, va, va + 0.8, 0.1, 2.3, 2.3, STAKLO, 0.06); staklo_ploha(0, va, va + 0.8, 2.4, 2.85, 2.85, STAKLO, 0.06)
    staklo_ploha(0, v_a - 0.1, v_b + 0.05, 1.6 if vrsta == 'cigle' else 0.05, 2.95, 2.95, BIJELO if vrsta == 'cigle' else OKVIR_ST, 0.025)
T.kutija(-0.05, 6.4, z0, 0.1, 0.9, 2.2, VRATA_G)

dvovodni(T, 0, ZU, 0, SIR, z0 + ZH, ZV, KROV_SIVI, BIJELI_ZID, pre=0.45, prez=ISTAK + 0.25, zabati=(False, True))
for v in (0.05, SIR - 0.05):                    # bijeli rub zabata nad staklom
    a, b = T.p(-ISTAK - 0.1, v), T.p(-ISTAK - 0.1, SIR / 2)
    greda(m, (a.x, a.y, z0 + ZH), (b.x, b.y, z0 + ZH + ZV), 0.3, BIJELO)

# antenski nosač na sljemenu (rešetkasti okvir)
zn = z0 + ZH + ZV
for u in (0.6, 2.4):
    for v in (SIR / 2 - 1.7, SIR / 2 + 1.7):
        a, b = T.p(u, v), T.p(u, SIR / 2 + (v - SIR / 2) * 0.75)
        greda(m, (a.x, a.y, zn - 0.6), (b.x, b.y, zn + 1.5), 0.12, OGRADA)
for zz in (0.7, 1.5):
    r = [T.p(u, v) for u, v in ((0.6, SIR / 2 - 1.3), (2.4, SIR / 2 - 1.3), (2.4, SIR / 2 + 1.3), (0.6, SIR / 2 + 1.3))]
    for i in range(4): greda(m, (r[i].x, r[i].y, zn + zz), (r[(i + 1) % 4].x, r[(i + 1) % 4].y, zn + zz), 0.1, OGRADA)
for v in (SIR / 2 - 1.5, SIR / 2 + 1.5):
    a = T.p(1.5, v); greda(m, (a.x, a.y, zn + 1.5), (a.x, a.y, zn + 2.5), 0.07, TAMNO)

# ---------------------------------------- srednje krilo ------------------------------------------------------
SH, SV, SU = 6.8, 2.0, 48.0
P = T.rect(ZU, SU, 0.6, SIR - 0.6)
z0s = zgrada(P, BIJELI_ZID, SH)
for strana in ((0, -1), (0, 1)):
    lc = T.lice(P, strana, z0s)
    red_prozora(lc, 0.6, lc[0] - 0.6, 0.9, 2.5, 2.5, 1.5)
    red_prozora(lc, 0.6, lc[0] - 0.6, 4.0, 5.5, 2.3, 1.1)
    lc[4](0, lc[0], 3.1, 3.35, SIVA_T, 0.04)
dvovodni(T, ZU, SU, 0.6, SIR - 0.6, z0s + SH, SV, boja('#807d7a'), BIJELI_ZID, prez=0.05)
for u in (29.0, 36.5, 44.0): dimnjak(T, u, SIR / 2 - 2.0, z0s + SH + 0.6)

# ---------------------------------------- istočni dio: zaobljeno pročelje -------------------------------------
IH, IV, IU = 9.4, 2.9, 66.0
LUK = 2.4                                       # koliko zaobljeno pročelje izlazi
N = 18


def luk(t): return (IU + LUK * math.sin(math.pi * t) ** 0.8, 0.5 + (SIR - 1.0) * t)


ARC = [luk(j / N) for j in range(N + 1)]
P = T.poli([(SU, 0), (IU, 0)] + ARC + [(IU, SIR), (SU, SIR)])
z0i = zgrada(P, BIJELI_ZID, 7.9)
for strana in ((0, -1), (0, 1)):
    d = T.n(*strana)
    for i in range(len(P)):                     # samo duge bočne stranice
        if normala(P, i).dot(d) > 0.99 and (P[(i + 1) % len(P)] - P[i]).length > 8:
            lc = lice(P, m, i, z0i)
            for za, zb in ((1.0, 2.5), (4.1, 5.6), (6.8, 8.0)): red_prozora(lc, 1.0, lc[0] - 1.0, za, zb, 3.4, 1.2)


def traka_luka(za, zb, rgb, van):
    for j in range(N):
        (ua, va), (ub, vb) = ARC[j], ARC[j + 1]
        a, b = T.p(ua + van, va), T.p(ub + van, vb)
        obje_strane(m, [(a.x, a.y, z0i + za), (b.x, b.y, z0i + za), (b.x, b.y, z0i + zb), (a.x, a.y, z0i + zb)], rgb)


for za, zb in ((0.55, 2.7), (4.35, 6.3)):       # izlozi i prozori u luku
    traka_luka(za - 0.12, zb + 0.12, BIJELO, 0.04)
    for j in range(N):
        if j % 6 == 0: continue                 # bijeli stupci između skupina prozora
        (ua, va), (ub, vb) = ARC[j], ARC[j + 1]
        for ra, rb in ((za, zb - 0.62), (zb - 0.52, zb)):
            a, b = T.p(ua + 0.08, va + 0.05), T.p(ub + 0.08, vb - 0.05)
            obje_strane(m, [(a.x, a.y, z0i + ra), (b.x, b.y, z0i + ra), (b.x, b.y, z0i + rb), (a.x, a.y, z0i + rb)], STAKLO)
traka_luka(3.0, 4.05, NARANDZA, 0.14)
traka_luka(6.65, 7.95, NARANDZA, 0.14)
for zz in (3.0, 4.05, 6.65, 7.95): traka_luka(zz - 0.05, zz + 0.05, BIJELO, 0.18)
vrh = T.p(IU + LUK + 0.22, SIR / 2)
tekst(col, 'Natpis tehnomobil', 'tehnomobil', (vrh.x, vrh.y, z0i + 3.52), T.n(1, 0), 0.9, 5.6, BIJELO, 1.0)
for j in (N - 4, N - 3):                        # tamna ulazna vrata (južna strana luka)
    (ua, va), (ub, vb) = ARC[j], ARC[j + 1]
    a, b = T.p(ua + 0.12, va), T.p(ub + 0.12, vb)
    obje_strane(m, [(a.x, a.y, z0i), (b.x, b.y, z0i), (b.x, b.y, z0i + 2.5), (a.x, a.y, z0i + 2.5)], TAMNO)

# ravni vrh zaobljenog dijela i zabat iznad njega
ploha_krova(m, T.poli([(IU - 0.2, 0.5)] + [(a + 0.14, b) for a, b in ARC] + [(IU - 0.2, SIR - 0.5)]), z0i + 7.96, KROV_RAVNI)
P = T.rect(SU, IU, 0, SIR)
for i in range(len(P)):
    L, u_, n_, blok, ploha, tacka = lice(P, m, i, z0i)
    ploha(0, L, 7.9, IH, BIJELI_ZID)
    if n_.dot(T.n(1, 0)) > 0.9:
        prozor(ploha, L / 2 - 1.3, L / 2 + 1.3, 8.5, 9.25)
        red_prozora((L, u_, n_, blok, ploha, tacka), 0.6, L / 2 - 2.0, 8.3, 9.1, 2.4, 0.9)
dvovodni(T, SU, IU, 0, SIR, z0i + IH, IV, KROV_TAMNI, BIJELI_ZID, pre=0.9, prez=1.3)
for u in (52.0, 60.0): dimnjak(T, u, SIR / 2 + 2.2, z0i + IH + 1.0)

# ============================================ ZAPADNA VISOKA ZGRADA ==========================================
# okvir: u = od sjevernog kraja prema jugu, v = od istoka (ulica) prema zapadu
A = Okvir(-492.9, -111.0, 0.362, 0.932)
AD, AW = 30.0, 13.0                             # dužina i širina (v = 0 istočni rub, v = AW zapadni)
SPR, BRS, PODNOZJE = 2.9, 6, 2.1
AH = PODNOZJE + SPR * BRS


def balkon(f, lc, s, z, sir, ostakljen=False):
    L, u, n, blok, ploha, tacka = lc
    blok(s, z - 0.12, sir, 1.25, 0.2, PLOCA)
    for du in (-sir / 2 + 0.05, sir / 2 - 0.05):
        greda(m, tacka(s + du, z + 0.1, 0.05), tacka(s + du, z + 1.1, 0.05), 0.07, OGRADA)
        greda(m, tacka(s + du, z + 1.1, 0.05), tacka(s + du, z + 1.1, 1.22), 0.07, OGRADA)
    greda(m, tacka(s - sir / 2, z + 1.1, 1.22), tacka(s + sir / 2, z + 1.1, 1.22), 0.09, OGRADA)
    for j in range(int(sir / 0.28) + 1):
        x = s - sir / 2 + j * 0.28; greda(m, tacka(x, z + 0.08, 1.22), tacka(x, z + 1.1, 1.22), 0.035, OGRADA)
    ploha(s - sir / 2 + 0.35, s - sir / 2 + 1.25, z + 0.1, z + 2.2, BIJELO, 0.03)
    ploha(s - sir / 2 + 0.45, s - sir / 2 + 1.15, z + 0.9, z + 2.1, STAKLO, 0.06)
    prozor(ploha, s + 0.0, s + sir / 2 - 0.35, z + 0.9, z + 2.1)
    if ostakljen:
        for j in range(5):
            x = s - sir / 2 + j * sir / 5
            obje_strane(m, [tacka(x + 0.06, z + 1.15, 1.2), tacka(x + sir / 5 - 0.06, z + 1.15, 1.2),
                            tacka(x + sir / 5 - 0.06, z + 2.5, 1.2), tacka(x + 0.06, z + 2.5, 1.2)], STAKLO_S)
            greda(m, tacka(x, z + 1.1, 1.22), tacka(x, z + 2.6, 1.22), 0.09, BIJELO)
        blok(s, z + 2.55, sir, 1.25, 0.14, BIJELO)


def prozori_spratova(lc, mjesta, z0_, sir=1.15):
    L, u, n, blok, ploha, tacka = lc
    for s in mjesta:
        for k_ in range(BRS):
            z = PODNOZJE + k_ * SPR
            ploha(s - sir / 2 - 0.1, s + sir / 2 + 0.1, z + 0.75, z + 2.3, BIJELO, 0.04)
            ploha(s - sir / 2, s + sir / 2, z + 0.85, z + 2.2, STAKLO if rnd.random() < 0.6 else SIVA, 0.07)
        ploha(s - 0.45, s + 0.45, 0.7, 1.4, STAKLO, 0.05)


def pruga(lc, s0, s1, za, zb, rgb):
    lc[4](s0, s1, za, zb, rgb, 0.025)


def sa(lc, f, u_, v_):
    """koordinata s na stranici za tačku okvira (u, v)"""
    L, u, n, blok, ploha, tacka = lc
    a = Vector(tacka(0, 0)[:2]); return (f.p(u_, v_) - a).dot(u)


P = A.rect(0, AD, 0, AW)
z0 = zgrada(P, SIVA, AH, 0.5)
# sjeverna strana: balkoni uz istočni ugao, losos trake i natpis na vrhu
lc = A.lice(P, (-1, 0), z0)
for k_ in range(BRS): balkon(A, lc, sa(lc, A, 0, 2.7), PODNOZJE + k_ * SPR, 3.9, ostakljen=(k_ == 3))
prozori_spratova(lc, [sa(lc, A, 0, v) for v in (6.3, 9.2, 11.8)], z0)
for v0_, v1_ in ((7.4, 8.2), (12.5, 13.0), (0.0, 0.45)):
    a, b = sorted((sa(lc, A, 0, v0_), sa(lc, A, 0, v1_))); pruga(lc, a, b, 0.5, AH, LOSOS)
a, b = sorted((sa(lc, A, 0, 5.0), sa(lc, A, 0, 13.0))); pruga(lc, a, b, AH - SPR + 0.05, AH, LOSOS)
for v in (6.3, 11.8):
    c = sa(lc, A, 0, v); prozor(lc[4], c - 0.55, c + 0.55, AH - 2.05, AH - 0.7, krilo=False)
c = sa(lc, A, 0, 8.7); lc[4](c - 1.35, c + 1.35, AH - 1.95, AH - 0.55, TAMNO, 0.08)
for dx, dz_ in ((-0.8, 0.0), (0.8, 0.0)):       # žuti krov na tabli
    greda(m, lc[5](c + dx, AH - 1.25 + dz_, 0.1), lc[5](c, AH - 0.8, 0.1), 0.16, boja('#e8b021'))
p = lc[5](c, AH - 1.6, 0.13)
tekst(col, 'Natpis na visokoj zgradi', 'www.Elios.info', p, lc[2], 0.34, 2.4, boja('#e8b021'), 0.8)
c = sa(lc, A, 0, 10.4); lc[4](c - 0.4, c + 0.4, AH - 1.8, AH - 0.7, boja('#7f8a63'), 0.08)
greda(m, lc[5](sa(lc, A, 0, 4.9), 0.2, 0.12), lc[5](sa(lc, A, 0, 4.9), AH, 0.12), 0.14, TAMNO)   # oluk

# duge strane: losos polja, prozori i dva stupca balkona
for strana, v_ in (((0, -1), 0.0), ((0, 1), AW)):
    lc = A.lice(P, strana, z0)
    for u0_, u1_ in ((0.0, 0.5), (10.5, 15.5), (22.0, 27.5)):
        a, b = sorted((sa(lc, A, u0_, v_), sa(lc, A, u1_, v_))); pruga(lc, a, b, PODNOZJE, AH, LOSOS)
    prozori_spratova(lc, [sa(lc, A, u, v_) for u in (1.8, 8.8, 11.9, 14.2, 20.6, 23.4, 26.0, 28.6)], z0, 1.05)
    for u in (5.2, 17.7):
        for k_ in range(BRS): balkon(A, lc, sa(lc, A, u, v_), PODNOZJE + k_ * SPR, 3.4)
lc = A.lice(P, (1, 0), z0)                      # južna strana
prozori_spratova(lc, [2.0, 4.8, 8.2, 11.0], z0)
a, b = lc[0] / 2 - 0.9, lc[0] / 2 + 0.9; pruga(lc, a, b, PODNOZJE, AH, LOSOS)
lc = A.lice(P, (0, -1), z0)
c = sa(lc, A, 8.8, 0.0); lc[4](c - 1.4, c + 1.4, 0.0, 1.95, VRATA_G, 0.08)                      # garažna vrata

# povučeni dio uz zapadni ugao sjeverne strane (terasa na vrhu)
A.kutija(2.2, AW + 0.6, z0 - 0.5, 3.6, 1.2, AH - SPR + 0.5, SIVA)
lc_t = A.lice(P, (-1, 0), z0)
balkon(A, lc_t, sa(lc_t, A, 0, AW + 0.7), AH - SPR, 1.4)

# krov: ravni sivi dio na sjeveru, smeđi četverovodni sa zabatima prema jugu
for i in range(len(P)):
    L, u_, n_, blok, ploha, tacka = lice(P, m, i, z0)
    blok(L / 2, AH, L + 1.3, 0.65, 0.18, STREHA)
ploha_krova(m, A.rect(-0.4, 8.0, -0.4, AW + 0.4), z0 + AH + 0.2, KROV_RAVNI)
for u in (1.6, 3.6, 5.6):
    for v in (2.5, 5.2, 7.9, 10.6): A.kutija(u, v, z0 + AH + 0.2, 1.4, 1.9, 0.16, boja('#c4c7c8'))
cetverovodni(A, 7.6, AD, 0, AW, z0 + AH + 0.18, 3.3, KROV_SMEDJI)
for u in (13.0, 25.0):
    dvovodni(A, u - 2.6, u + 2.6, -0.2, AW + 0.2, z0 + AH + 0.2, 1.9, KROV_SMEDJI, SIVA, uzduz_u=False, pre=0.3, prez=0.3)
for u, v in ((11.0, 4.0), (19.0, 8.5), (22.0, 4.2)): dimnjak(A, u, v, z0 + AH + 1.6)

# ============================================ ISTOČNA VISOKA ZGRADA ==========================================
# okvir kao gore: u = od sjevera prema jugu, v = od istoka prema zapadu
C = Okvir(-451.7, -96.3, 0.360, 0.933)
CD, CW, CS = 22.0, 14.2, 5
CH = PODNOZJE + SPR * CS
P = C.rect(0, CD, 0, CW)
z0 = zgrada(P, SIVA, CH, 0.5)
BRS = CS
for strana, v_ in (((0, -1), 0.0), ((0, 1), CW)):
    lc = C.lice(P, strana, z0)
    prozori_spratova(lc, [sa(lc, C, u, v_) for u in (2.0, 4.8, 12.4, 17.0, 20.0)], z0, 1.1)
    for k_ in range(CS): balkon(C, lc, sa(lc, C, 8.6, v_), PODNOZJE + k_ * SPR, 3.5)
    a, b = sorted((sa(lc, C, 6.4, v_), sa(lc, C, 10.8, v_))); pruga(lc, a, b, PODNOZJE, CH, SIVA_T)
for strana, u_ in (((-1, 0), 0.0), ((1, 0), CD)):
    lc = C.lice(P, strana, z0)
    prozori_spratova(lc, [sa(lc, C, u_, v) for v in (2.2, 5.4, 8.8, 12.0)], z0, 1.15)
    a, b = sorted((sa(lc, C, u_, 6.6), sa(lc, C, u_, 7.6))); pruga(lc, a, b, PODNOZJE, CH, BIJELI_ZID)
lc = C.lice(P, (0, 1), z0)
c = sa(lc, C, 15.0, CW); lc[4](c - 0.8, c + 0.8, 0.0, 2.1, TAMNO, 0.08)                         # ulaz
for i in range(len(P)):
    L, u_, n_, blok, ploha, tacka = lice(P, m, i, z0)
    blok(L / 2, CH, L + 1.2, 0.6, 0.18, STREHA)
ploha_krova(m, C.rect(-0.4, 7.4, -0.4, CW + 0.4), z0 + CH + 0.2, boja('#8f9294'))
for v in (3.0, 7.1, 11.2): C.kutija(3.4, v, z0 + CH + 0.2, 4.6, 0.25, 0.14, KROV_RAVNI)
cetverovodni(C, 7.0, CD, 0, CW, z0 + CH + 0.18, 3.1, KROV_TAMNI)
for u in (10.8, 18.0):
    dvovodni(C, u - 2.2, u + 2.2, -0.3, CW + 0.3, z0 + CH + 0.2, 2.1, KROV_TAMNI, SIVA, uzduz_u=False, pre=0.3, prez=0.35)
dimnjak(C, 14.4, 4.0, z0 + CH + 1.8); dimnjak(C, 14.4, 10.2, z0 + CH + 1.8)

# ========================================== ZGRADA OD BLOK OPEKE =============================================
# nedovršena: crvena opeka, sivi serklaži, tamni krov; istočni zabat s dvoja vrata i dva prozora
O = Okvir(-518.3, -126.2, 0.941, -0.337)
OD, OW, OH, OV = 19.9, 10.0, 5.9, 2.3
P = O.rect(0, OD, 0, OW)
z0 = zgrada(P, OPEKA, OH, 0.25, SERKLAZ)
for i in range(len(P)):
    L, u_, n_, blok, ploha, tacka = lice(P, m, i, z0)
    for j in range(int((OH - 0.3) / 0.42)):
        if abs(0.3 + j * 0.42 - 2.9) > 0.35: ploha(0, L, 0.3 + j * 0.42, 0.34 + j * 0.42, OPEKA_T, 0.015)
    ploha(0, L, 2.75, 3.1, SERKLAZ, 0.04)
    for j in range(int(L / 4.6) + 1):
        x = min(L - 0.16, 0.16 + j * L / max(1, int(L / 4.6))); ploha(x - 0.16, x + 0.16, 0.25, OH, SERKLAZ, 0.045)
lc = O.lice(P, (1, 0), z0)
for c in (2.6, 7.4):
    prozor(lc[4], c - 0.8, c + 0.8, 3.6, 5.5, staklo_=STAKLO_S)
    for zz in (4.2, 4.85): lc[4](c - 0.8, c + 0.8, zz - 0.04, zz + 0.04, BIJELO, 0.1)
    lc[4](c - 1.5, c + 1.5, 0.1, 2.45, BIJELO, 0.06); lc[4](c - 1.4, c + 1.4, 0.1, 2.35, VRATA_G, 0.08)
    lc[4](c - 0.04, c + 0.04, 0.1, 2.35, BIJELO, 0.1)
lc[3](lc[0] / 2, 2.85, lc[0] + 0.5, 0.8, 0.16, SERKLAZ)                                         # betonska streha
for strana in ((0, -1), (0, 1)):
    lc = O.lice(P, strana, z0)
    for c in (4.0, 9.0, 15.0): prozor(lc[4], c - 0.45, c + 0.45, 1.3, 2.2, krilo=False)
dvovodni(O, 0, OD, 0, OW, z0 + OH, OV, boja('#4f3b34'), OPEKA, pre=0.7, prez=0.9)
dimnjak(O, 14.5, 2.6, z0 + OH + 0.8, 2.4)

# ================================================= GARAŽE ====================================================
# niz garaža pod svijetlim valovitim limom, vrata prema sjeveru (dvorište stambenih blokova)
G = Okvir(-558.6, -97.6, 0.887, -0.462)
GD, GW, BOKS = 43.0, 6.6, 3.07
br = int(round(GD / BOKS))
for j in range(br):
    u0_, u1_ = j * GD / br, (j + 1) * GD / br
    P = G.rect(u0_, u1_, -GW / 2, GW / 2)
    h = 2.75 + (0.12 if j % 3 == 0 else 0.0)
    z0 = zgrada(P, boja('#d3d0c8') if j % 4 else boja('#c4bfb4'), h, 0.15)
    lc = G.lice(P, (0, -1), z0)
    rgb = rnd.choice([VRATA_G, boja('#6f4a38'), boja('#7d8a94'), boja('#b9bcbc'), boja('#5f6b58')])
    lc[4](lc[0] / 2 - 1.2, lc[0] / 2 + 1.2, 0.05, 2.25, rgb, 0.05)
    for zz in (0.6, 1.15, 1.7): lc[4](lc[0] / 2 - 1.2, lc[0] / 2 + 1.2, zz, zz + 0.05, TAMNO, 0.07)
    # jednovodni krov: viši rub nad vratima
    a, b = G.p(u0_ + 0.03, -GW / 2 - 0.45), G.p(u1_ - 0.03, -GW / 2 - 0.45)
    c, d = G.p(u1_ - 0.03, GW / 2 + 0.3), G.p(u0_ + 0.03, GW / 2 + 0.3)
    obje_strane(m, [(a.x, a.y, z0 + h + 0.55), (b.x, b.y, z0 + h + 0.55), (c.x, c.y, z0 + h + 0.08), (d.x, d.y, z0 + h + 0.08)],
                LIM if j % 5 else LIM_R)
    for t in (0.25, 0.5, 0.75):
        p0, p1 = a.lerp(b, t), d.lerp(c, t)
        greda(m, (p0.x, p0.y, z0 + h + 0.57), (p1.x, p1.y, z0 + h + 0.1), 0.07, LIM_R)
    lc2 = G.lice(P, (0, 1), z0); lc2[4](0, lc2[0], h, h + 0.1, LIM_R, 0.03)
    for strana in ((-1, 0), (1, 0)):
        l = G.lice(P, strana, z0)
        obje_strane(m, [l[5](0, h), l[5](l[0], h), l[5](0 if strana == (-1, 0) else l[0], h + 0.5)], boja('#d3d0c8'))

# ============================================== ŠARENA KUĆA ==================================================
# breskva kuća s roza erkerima, zelenim udubljenjem i crvenim krovovima; šarena strana gleda na zapad
H_ = Okvir(-475.2, -164.3, 0.954, -0.300)       # u = na istok, v = na jug
HD, HW, HH = 14.0, 12.4, 7.4
P = H_.rect(1.4, HD, 0, HW)
z0 = zgrada(P, BRESKVA, HH, 0.3)
for strana in ((0, -1), (0, 1), (1, 0)):
    lc = H_.lice(P, strana, z0)
    for za, zb in ((1.1, 2.4), (3.7, 5.0), (5.9, 6.9)): red_prozora(lc, 0.8, lc[0] - 0.8, za, zb, 3.2, 1.1, okvir_=DRVO)
lc = H_.lice(P, (-1, 0), z0)
nj = lambda v: sa(lc, H_, 1.4, v)
for v, za, zb in ((1.5, 3.7, 4.9), (3.6, 3.7, 4.9), (1.5, 6.0, 7.0), (3.6, 6.0, 7.0)):
    prozor(lc[4], nj(v) - 0.5, nj(v) + 0.5, za, zb, okvir_=DRVO, krilo=False)
lc[4](nj(2.4) - 1.6, nj(2.4) + 1.6, 0.05, 2.4, BIJELO, 0.07)                                     # garaža
lc[4](nj(7.2) - 1.3, nj(7.2) + 1.3, 0.05, 2.5, DRVO, 0.07); lc[4](nj(7.2) - 1.15, nj(7.2) + 1.15, 0.2, 2.35, STAKLO, 0.1)
for va, vb, rgb, van in ((4.8, 8.4, ROZA, 1.4), (8.4, 10.6, ZELENA_K, 0.4), (10.6, HW, ROZA, 1.4)):
    H_.kutija(1.4 - van / 2, (va + vb) / 2, z0 + 2.9, van, vb - va, 2.9, rgb)
    c = H_.p(1.4 - van - 0.06, (va + vb) / 2)
    m.kutija(c.x, c.y, z0 + 3.7, 0.05, 1.0, 1.3, H_.ang, DRVO)
    m.kutija(c.x - H_.n(1, 0).x * 0.03, c.y - H_.n(1, 0).y * 0.03, z0 + 3.78, 0.04, 0.82, 1.14, H_.ang, STAKLO)
for va, vb in ((4.5, 8.7), (10.3, HW + 0.3)):   # mali crijepni krovovi nad erkerima
    a, b = H_.p(-0.4, va), H_.p(-0.4, vb); c, d = H_.p(1.5, vb), H_.p(1.5, va)
    obje_strane(m, [(a.x, a.y, z0 + 5.75), (b.x, b.y, z0 + 5.75), (c.x, c.y, z0 + 6.7), (d.x, d.y, z0 + 6.7)], KROV_CRIJEP)
a = H_.p(-0.1, 8.3); greda(m, (a.x, a.y, z0), (a.x, a.y, z0 + 5.8), 0.28, BIJELO)                 # stub
H_.kutija(0.5, 9.5, z0 + 2.75, 1.9, 2.4, 0.18, BIJELO)                                           # balkon
dvovodni(H_, 1.4, HD, 0, 4.8, z0 + HH + 0.7, 1.7, boja('#8c8b8a'), BRESKVA, uzduz_u=True, pre=0.5, prez=0.9)
H_.kutija((1.4 + HD) / 2, 2.4, z0 + HH, HD - 1.4, 4.8, 0.7, BRESKVA)
dvovodni(H_, 1.4, HD, 4.8, HW, z0 + HH, 2.2, KROV_CRIJEP, BRESKVA, uzduz_u=True, pre=0.6, prez=0.5)
dimnjak(H_, 9.0, 7.0, z0 + HH + 0.9)

# ================================================ DVORIŠTA ===================================================
pod([(-492.6, -147.2), (-472.0, -148.5), (-468.6, -145.2), (-464.0, -132.0), (-473.0, -127.0), (-486.0, -122.0)], BETON, 0.12)
pod([(-499.6, -133.0), (-492.4, -135.6), (-488.0, -121.5), (-495.8, -119.6)], BETON, 0.13)
pod([(-472.0, -148.8), (-455.0, -154.8), (-453.8, -151.8), (-470.5, -145.8)], BETON, 0.11)      # prolaz uz sjevernu stranu
pod([(-398.5, -170.0), (-392.5, -153.5), (-401.5, -150.5), (-408.0, -167.5)], ASFALT, 0.12)     # parking pred istočnim ulazom
for j in range(4):                                                                              # crte parkinga
    a, b = B((-482.0 + j * 2.8, -147.4 + j * 0.15)), B((-480.4 + j * 2.8, -142.6 + j * 0.15))
    greda(m, (a.x, a.y, zt(a.x, a.y) + 0.15), (b.x, b.y, zt(b.x, b.y) + 0.15), 0.1, CRTA)


def zivica(a, b, h=1.7, sir=0.9):
    a, b = B(a), B(b); d = b - a; L = d.length; ang = math.atan2(d.y, d.x)
    br_ = int(L / 0.9) + 1
    for j in range(br_):
        c = a + d * ((j + 0.5) / br_)
        ocisti_zelenilo(lambda t, c=c: (t - c).length < 1.0)
        m.kutija(c.x, c.y, zt(c.x, c.y), L / br_ * 1.06, sir + rnd.uniform(-0.15, 0.1), h + rnd.uniform(-0.15, 0.2), ang,
                 ZIVICA if rnd.random() < 0.7 else ZIVICA_2)


zivica((-492.0, -148.6), (-474.5, -150.6))
zivica((-474.5, -150.6), (-456.0, -156.8), 1.6)

# bijeli kamion sandučar pred ulazom i parkirana auta uz vrbu
c = T.p(-4.2, 7.0); zc = zt(c.x, c.y) + 0.12
m.kutija(c.x, c.y, zc + 0.75, 4.0, 2.2, 2.3, T.ang, boja('#f1f0ec'))
k2 = T.p(-6.9, 7.0); m.kutija(k2.x, k2.y, zc + 0.5, 1.5, 2.1, 1.7, T.ang, boja('#e4e3df'))
for du in (-6.9, -3.2):
    q = T.p(du, 7.0); m.kutija(q.x, q.y, zc, 0.8, 2.3, 0.75, T.ang, boja('#262628'))
for j, rgb in enumerate((AUTA[0], AUTA[3], AUTA[5])):
    c = B((-483.6 + j * 3.0, -125.6 - j * 0.6)); auto(m, c, math.radians(78), zt(c.x, c.y) + 0.13, rgb)
for x, z, ang, rgb in ((-495.6, -123.5, 0.35, AUTA[1]), (-398.5, -160.0, 1.9, AUTA[3])):
    c = B((x, z)); auto(m, c, ang, zt(c.x, c.y) + 0.13, rgb)

listopadna = [c for c in D.collections if c.name.startswith('Proto · listopadno')]
br_stabala = [0]


def stablo(x, z, vel):
    if not listopadna: return
    i = br_stabala[0]; br_stabala[0] += 1
    e = D.objects.new('Tehnomobil · stablo %d' % i, None); e.instance_type = 'COLLECTION'
    e.instance_collection = listopadna[i % len(listopadna)]
    e.location = (x, -z, zt(x, -z) - 0.1); e.scale = (vel, vel, vel); e.rotation_euler = (0, 0, i * 2.4)
    col.objects.link(e)


for x, z, v in ((-480.5, -120.0, 1.7), (-476.8, -121.8, 1.0), (-397.5, -146.0, 0.9), (-399.5, -141.5, 0.75)):
    stablo(x, z, v)

for j, (x, z) in enumerate(((-486.5, -146.0), (-473.0, -127.5), (-495.0, -134.0), (-397.0, -166.0))):
    p = B((x, z)); zz = zt(p.x, p.y)
    greda(m, (p.x, p.y, zz), (p.x, p.y, zz + 6.0), 0.14, boja('#8d9092'))
    tanjiri.kutija(p.x, p.y, zz + 6.0, 0.8, 0.4, 0.2, T.ang, BIJELO)
    oznaka(col, 'Svjetiljka Tehnomobil %d' % (j + 1), (p.x, p.y, zz + 5.9))

m.objekat(col, kit.mat_atribut('Tehnomobil · boje', 0.7))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir Tehnomobil', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('Tehnomobil: %d poligona' % len(m.f))
