"""Detaljno ostrvo: Izletište Vrše uz potok Suhaču (Donji Kamengrad, 44.80947, 16.56641).

blender -b --python-exit-code 1 --python generator/opcina/izletiste_vrse.py
POTVRĐENO (Google satelit 2026, fotografije posjetilaca na Google Mapsu, Esri satelit): čistina u uskoj šumovitoj dolini uz makadam (OSM),
sjeverno od puta zemljano tlo s nadstrešnicama i kućicama, južno od puta duga mahnita livada s većom kućom, goli zemljani
oval (30 x 10 m), potok Suhača u šumi uz južni rub livade.
IZ FOTOGRAFIJA: nadstrešnice sa stolovima i klupama (jedna s plavo-ljubičastim krovom i kamenim stubovima, ostale s
drvenim stubovima i smeđim krovom), kućica s piramidalnim crveno-smeđim krovom i zelenim zidovima, drveni mostić s ogradom
preko potoka, ognjište/peć, stup rasvjete, široka livada ispred šume.
PROCJENA: visine, boje zidova, tačan raspored stolova, mjesto mostića (nema Street Viewa unutar čistine), tok potoka
(po natpisima Suhače na Googleu; OSM ga vodi drugdje). TEREN ZA IGRU S GOLOVIMA I TRIBINAMA NIJE POTVRĐEN i ne modelira se.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni
import pecina as pe

o = Ostrvo('izletiste-vrse', 53)
R = o.R; X, Z = o.X, o.Z
ZR = o.ZR
M = 0.131                                                 # m po pikselu na krupnim Google snimcima (visina kamere 81 m)


def A(px, py):                                            # snimak A: nadstrešnice sjeverno od puta (centar 44.80962, 16.56662)
    return (-7924.6 + (px - 428) * M, -4776.5 + (py - 300) * M)


def B(px, py):                                            # snimak B: južna livada (centar 44.80912, 16.56560)
    return (-8005.2 + (px - 428) * M, -4724.8 + (py - 300) * M)


# --- put (OSM, makadam) i potok (po natpisima Google Mapsa) ------------------------------------------------
PUT = [(x, z) for c in o.pod['ceste'] if c['v'] == 'unclassified' for x, z in c['t'] if o.u_okviru(x, z, 0)]
PUT = zgusni(PUT, 3.0)
SUHACA = [(-8250, -4738), (-8217, -4712), (-8176, -4705), (-8132, -4703), (-8070, -4702), (-8018, -4701), (-7982, -4707),
          (-7900, -4713), (-7830, -4712), (-7747, -4706), (-7690, -4692)]
SUHACA = zgusni(SUHACA, 2.0)

# --- obrisi tla ----------------------------------------------------------------------------------------------
SJEVER = [A(*p) for p in ((60, 440), (180, 330), (320, 300), (480, 285), (680, 285), (800, 320), (800, 480), (560, 478), (90, 490))]
LIVADA = [B(*p) for p in ((60, 175), (200, 150), (420, 148), (800, 130), (800, 395), (560, 412), (330, 398), (120, 392), (60, 340))]


def W(px, py):                                            # široki snimak zapad (centar 44.8094, 16.5630; 0,263 m/px)
    return (-8210.6 + (px - 428) * 0.263, -4753.0 + (py - 300) * 0.263)


KOSANICE = [[W(*p) for p in poly] for poly in (((320, 362), (520, 352), (545, 500), (455, 526), (310, 458)),
                                                ((552, 362), (790, 382), (796, 462), (600, 432)),
                                                ((565, 452), (700, 488), (722, 520), (545, 520)))]
PIJESAK = [B(615 + 115 * math.cos(t) * math.cos(-0.18) - 38 * math.sin(t) * math.sin(-0.18),
             300 + 115 * math.cos(t) * math.sin(-0.18) + 38 * math.sin(t) * math.cos(-0.18)) for t in np.linspace(0, math.tau, 24, endpoint=False)]


def maska(poli, rub=0.0):
    m = np.zeros((o.ny, o.nx), bool)
    xs, zs = zip(*poli)
    for i, j in zip(*np.nonzero((X >= min(xs) - rub) & (X <= max(xs) + rub) & (Z >= min(zs) - rub) & (Z <= max(zs) + rub))):
        m[i, j] = u_poligonu(X[i, j], Z[i, j], poli)
    return m


# --- reljef: dolinsko dno ravno, potok ureza ----------------------------------------------------------------
d_put = udaljenost(X, Z, PUT)
d_pot = udaljenost(X, Z, SUHACA)
pod = (X > -8130) & (X < -7790)
f_pl = np.maximum(pe.meko(X, Z, SJEVER, 7.0), pe.meko(X, Z, LIVADA, 7.0))
f_pl = np.maximum(f_pl, glatko((16.0 - d_put) / 9.0) * ((X > -8200) & (X < -7760)))
# visina dna doline: DEM uz put, zaglađen po x
xs_p = np.array([p[0] for p in PUT]); hs_p = np.array([o.H[o.indeks(*p)] for p in PUT])
red = np.argsort(xs_p); xs_p, hs_p = xs_p[red], hs_p[red]
hs_g = np.convolve(np.pad(hs_p, 10, mode='edge'), np.ones(21) / 21, mode='valid')
dno = np.interp(X, xs_p, hs_g) + 0.2
o.H = o.H * (1 - f_pl) + dno * f_pl
korito = glatko((2.4 - d_pot) / 1.6) * 0.75                 # korito potoka ~ 0,75 m ispod livade
o.H = o.H - korito * (f_pl > 0.3)

# --- boje tla --------------------------------------------------------------------------------------------------
col = o.osnovne_boje()
s1 = o.sum_polje(np.ones((o.ny, o.nx), bool), 0.09); s2 = o.sum_polje(np.ones((o.ny, o.nx), bool), 0.5, 3.0)
trava = np.array((0.40, 0.58, 0.22)) + s2[..., None] * 0.05
zemlja = np.array((0.50, 0.41, 0.27)) + s2[..., None] * 0.06
pe.oboji(col, pe.meko(X, Z, LIVADA, 1.2), trava)
pe.oboji(col, pe.meko(X, Z, SJEVER, 1.5) * (0.35 + 0.65 * glatko(s1 + 0.7)), zemlja)
for kos in KOSANICE:
    pe.oboji(col, pe.meko(X, Z, kos, 1.3), np.array((0.52, 0.44, 0.27)) + s2[..., None] * 0.05)
pe.oboji(col, pe.meko(X, Z, PIJESAK, 1.4) * 0.92, np.array((0.64, 0.57, 0.42)) + s2[..., None] * 0.05)
pe.oboji(col, glatko((4.0 - d_put) / 1.5) * 0.85, np.array((0.60, 0.55, 0.44)) + s2[..., None] * 0.04)    # makadam
pe.oboji(col, glatko((2.6 - d_pot) / 1.4) * (f_pl > 0.3), (0.30, 0.34, 0.20))                              # obala potoka
o.teren(col)

# --- predmeti -------------------------------------------------------------------------------------------------
m = kit.Mreza('Izletište')
DRVO, DRVO2 = (0.45, 0.30, 0.17), (0.33, 0.22, 0.13)
KROV_SM, KROV_PL, KROV_SIV = (0.42, 0.17, 0.10), (0.20, 0.20, 0.38), (0.30, 0.31, 0.33)
KAMEN = (0.58, 0.56, 0.52)


def tlo(x, z): return o.h_at(x, z)


def kutija(x, z, sx, sz, h0, h, ang, boja, dno=False):
    m.kutija(x, -z, tlo(x, z) + h0, sx, sz, h, ang, boja, dno=dno)


def dv(p, boja):
    m.poly(p, boja); m.poly(p[::-1], boja)


def sto(x, z, ang, duzina=2.2):
    """stol s dvije klupe, ugao ang oko sredine"""
    ca, sa = math.cos(ang), math.sin(ang)
    for u, v, sx, sy, h0, h in ((0, 0, duzina, 0.8, 0.72, 0.06), (0, 0.78, duzina, 0.28, 0.42, 0.05), (0, -0.78, duzina, 0.28, 0.42, 0.05)):
        kutija(x + u * ca - v * sa, z + u * sa + v * ca, sx, sy, h0, h, ang, DRVO)
    for e in (-duzina / 2 + 0.2, duzina / 2 - 0.2):
        for v in (-0.78, 0.0, 0.78):
            kutija(x + e * ca - v * sa, z + e * sa + v * ca, 0.08, 0.08, 0, 0.42 if v else 0.72, ang, DRVO2)


def nadstresnica(x, z, sx, sz, ang, krov, stubovi=KAMEN, visina=2.7, sljeme=1.3, stolova=1):
    """otvorena nadstrešnica sa dvovodnim krovom; ang oko sredine, sx duža osa"""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(u, v, h): return (x + u * ca - v * sa, -(z + u * sa + v * ca), tlo(x, z) + h)
    for u in (-sx / 2 + 0.25, sx / 2 - 0.25):
        for v in (-sz / 2 + 0.25, sz / 2 - 0.25):
            kutija(x + u * ca - v * sa, z + u * sa + v * ca, 0.34, 0.34, 0, visina, ang, stubovi)
    pl = sx / 2 + 0.7; pz = sz / 2 + 0.7
    dv([P(-pl, -pz, visina), P(pl, -pz, visina), P(pl, 0, visina + sljeme), P(-pl, 0, visina + sljeme)], krov)
    dv([P(pl, pz, visina), P(-pl, pz, visina), P(-pl, 0, visina + sljeme), P(pl, 0, visina + sljeme)], krov)
    for e in (-pl, pl):
        dv([P(e, -pz, visina), P(e, pz, visina), P(e, 0, visina + sljeme)], mijesaj(krov, (0, 0, 0), 0.2))
    dv([P(-sx / 2 + .2, -sz / 2 + .2, 0.1), P(sx / 2 - .2, -sz / 2 + .2, 0.1), P(sx / 2 - .2, sz / 2 - .2, 0.1), P(-sx / 2 + .2, sz / 2 - .2, 0.1)], (0.62, 0.60, 0.55))
    n = max(1, stolova)
    for k in range(n):
        u = (k - (n - 1) / 2) * 3.0
        sto(x + u * ca, z + u * sa, ang, min(2.4, sx - 1.2 if n == 1 else 2.2))


def piramida(x, z, sx, sz, ang, zid, krov, visina=2.4, vrh=1.8, stub=False):
    """kućica s četverovodnim krovom"""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(u, v, h): return (x + u * ca - v * sa, -(z + u * sa + v * ca), tlo(x, z) + h)
    if stub:
        for u in (-sx / 2 + .2, sx / 2 - .2):
            for v in (-sz / 2 + .2, sz / 2 - .2):
                kutija(x + u * ca - v * sa, z + u * sa + v * ca, 0.28, 0.28, 0, visina, ang, DRVO2)
    else:
        kutija(x, z, sx, sz, 0, visina, ang, zid)
        for u in (-sx / 4, sx / 4):
            kutija(x + u * ca - (-sz / 2) * sa, z + u * sa + (-sz / 2) * ca, 0.9, 0.12, 0.7, 0.9, ang, (0.06, 0.10, 0.12))
    u, v = sx / 2 + 0.5, sz / 2 + 0.5
    top = P(0, 0, visina + vrh)
    for a, b in (((-u, -v), (u, -v)), ((u, -v), (u, v)), ((u, v), (-u, v)), ((-u, v), (-u, -v))):
        dv([P(*a, visina), P(*b, visina), top], krov)


def kuca(x, z, sx, sz, ang, zid, krov, visina=3.0, sljeme=2.2, vrata=True):
    o.kuca(m, x, z, sx, sz, ang, visina, zid, krov, sljeme)
    if vrata:
        ca, sa = math.cos(ang), math.sin(ang)
        kutija(x - (-sz / 2 - 0.05) * sa, z + (-sz / 2 - 0.05) * ca, 1.1, 0.12, 0, 2.1, ang, (0.07, 0.12, 0.09))


# sjeverna strana puta (snimak A): ugao u Blenderu je atan2(-dz, dx); u lokalnim (x, z) koordinatama radim s ang = kut osi
zA = lambda px, py: A(px, py)
# dom s crveno-smeđim krovom (greben sjever-jug), 6,2 x 12,4 m
x_, z_ = zA(248, 392); kuca(x_, z_, 12.4, 6.2, -math.pi / 2, (0.80, 0.74, 0.62), (0.48, 0.20, 0.12), 3.2, 2.0)
# duga nadstrešnica tamno-sivog krova, 11 x 5,8 m
x_, z_ = zA(378, 330); nadstresnica(x_, z_, 11.0, 5.4, 0.04, KROV_SIV, stubovi=DRVO2, stolova=2)
# nadstrešnica s plavo-ljubičastim krovom i kamenim stubovima, 8,5 x 4,7 m
x_, z_ = zA(503, 350); nadstresnica(x_, z_, 8.2, 4.4, 0.03, KROV_PL, stolova=2)
# mala drvena nadstrešnica smeđeg krova
x_, z_ = zA(427, 386); piramida(x_, z_, 4.2, 3.4, 0.0, DRVO, KROV_SM, 2.3, 1.2, stub=True); sto(x_, z_, 0.0, 2.0)
# kućica s piramidalnim krovom i zelenim zidovima (6,5 x 5,5 m)
x_, z_ = zA(625, 380); piramida(x_, z_, 6.0, 5.0, 0.0, (0.52, 0.64, 0.50), (0.34, 0.15, 0.10), 2.6, 1.9)
# ognjište (peć od opeke) i balirano sijeno
x_, z_ = zA(722, 335)
kutija(x_, z_, 1.6, 1.6, 0, 1.3, 0.3, (0.55, 0.28, 0.20)); kutija(x_, z_, 0.8, 0.8, 1.3, 1.1, 0.3, (0.45, 0.22, 0.16))
# južna livada (snimak B): velika kuća, mala kućica, klupe uz put
x_, z_ = B(326, 292); kuca(x_, z_, 11.8, 6.6, -math.pi / 2, (0.80, 0.78, 0.68), (0.24, 0.12, 0.09), 3.3, 2.3)
x_, z_ = B(272, 390); piramida(x_, z_, 4.4, 4.4, 0.0, (0.55, 0.46, 0.34), (0.30, 0.14, 0.10), 2.2, 1.4)
for px in (430, 540, 650):                                    # klupe uz livadu (po fotografijama: drvene, bez naslona)
    x_, z_ = B(px, 250); kutija(x_, z_, 2.0, 0.45, 0.44, 0.07, 0.0, DRVO); kutija(x_, z_, 1.8, 0.1, 0.0, 0.44, 0.0, DRVO2)
# stupovi rasvjete uz put
for px, py in ((470, 505), (700, 540)):
    x_, z_ = A(px, py); kutija(x_, z_, 0.16, 0.16, 0, 6.5, 0.0, (0.35, 0.28, 0.20)); kutija(x_ + 0.5, z_, 1.1, 0.2, 6.3, 0.18, 0.0, (0.28, 0.28, 0.30))
# stube/pristup i staza od puta do nadstrešnica (sabijena zemlja)
for a, b in ((A(330, 470), A(280, 440)), (A(450, 470), A(450, 400)), (A(560, 468), A(560, 380))):
    kit.traka(m, [(a[0], -a[1], tlo(*a)), (b[0], -b[1], tlo(*b))], 1.6, 0.09, (0.45, 0.38, 0.26), pratiteren=True)

# --- potok Suhača s mostićem ------------------------------------------------------------------------------------
import voda_ostrva                                                         # 16.12.2026.: potok kao u oštrom sloju (svijetlo plav, pruge toka)
voda_ostrva.traka(o.kolekcija('Voda'), 'Suhača', [[(x, z) for x, z in SUHACA if -8240 < x < -7700]], 4.2, 0.08)
# mostić: drveni, preko potoka, s ogradom
mx, mz = B(470, 432)
i = min(range(len(SUHACA)), key=lambda k: math.hypot(SUHACA[k][0] - mx, SUHACA[k][1] - mz))
t0 = SUHACA[max(0, i - 1)]; t1 = SUHACA[min(len(SUHACA) - 1, i + 1)]
tx, tz = t1[0] - t0[0], t1[1] - t0[1]; L_ = math.hypot(tx, tz); tx, tz = tx / L_, tz / L_
nx_, nz_ = -tz, tx                                            # okomito na tok, prema livadi
a_ = (SUHACA[i][0] - nx_ * 3.6, SUHACA[i][1] - nz_ * 3.6); b_ = (SUHACA[i][0] + nx_ * 3.6, SUHACA[i][1] + nz_ * 3.6)
ha, hb = o.h_at(*a_) + 0.0, o.h_at(*b_) + 0.0
h_most = max(ha, hb) + 0.2
pe.most(o, m, a_, b_, h_most + ZR, sirina=1.6, luk=0.0)
# vjerni stolovi pod drvećem uz livadu
for px, py in ((360, 150), (520, 160)):
    x_, z_ = B(px, py); sto(x_, z_, 0.1)

m.objekat(o.kolekcija('Izletište'), kit.mat_atribut('Izletište Vrše', 0.85))

# --- drveće i šuma -------------------------------------------------------------------------------------------------
slobodno = maska(SJEVER, 2.0) | maska(LIVADA, 2.0) | np.any([maska(k_, 2.0) for k_ in KOSANICE], axis=0) | (d_put < 3.5) | ((d_pot < 4.5) & (X > -8200) & (X < -7760))
o.zauzmi([(x, z) for x, z in zip(X[slobodno], Z[slobodno])][::2], 1.2)
STABLA = [A(225, 478), A(410, 425), A(390, 352), A(330, 380), A(590, 420), A(640, 440), A(700, 420), A(620, 450), A(540, 430),
          B(150, 215), B(125, 260), B(185, 262), B(235, 205), B(235, 265), B(290, 232), B(140, 335), B(225, 358), B(355, 165), B(410, 165)]
for x, z in STABLA:
    o.sadi('listopadno', x, z, R.uniform(0.9, 1.25))
for x, z in ((A(560, 430)), A(600, 440), A(680, 412), A(715, 455), B(100, 235), B(190, 310)):
    o.sadi('grm', x, z, R.uniform(0.7, 1.0))
o.suma(3.8, lambda x, z, i, j: 1.0, cetinari=0.05)
for _ in range(260):                                          # grmlje i obalno raslinje uz potok i rub šume
    x = R.uniform(o.xs[0] + 5, o.xs[-1] - 5); z = R.uniform(o.zs[0] + 5, o.zs[-1] - 5)
    i, j = o.indeks(x, z)
    if not o.zauzeto[i, j] and (d_pot[i, j] < 5 or d_put[i, j] < 8) and R.random() < 0.7:
        o.sadi('grm', x, z, R.uniform(0.4, 0.9))
o.zavrsi()
