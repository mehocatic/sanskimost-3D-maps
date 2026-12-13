# Faza znamenitosti (generator): stambeni blokovi na Frontu (naselje 17. VKB) po Google satelitu i
# Street Viewu. Svaki tip bloka izgleda kao u stvarnosti: obični krem blokovi na istoku, krem blokovi
# s tamnim drvenim roletama i balkonima, dugi blok s narandžastim trakama, bijeli blok s bordo
# stubovima, blok sa zaobljenim balkonima, blok s lokalima, nizovi kuća na kat i šareni niz radnji.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['front_blokovi']; col = kolekcija('Front · blokovi')
rnd = random.Random(1717)
m = kit.Mreza('Front · blokovi')

STAKLO = boja('#4d6072'); BIJELO = boja('#e9e7e0'); TAMNO = boja('#3a332e'); LIM = boja('#a9adb0')
SOKL = boja('#99978f'); PLOCA = boja('#c9c5ba'); DIM = boja('#a8a49b'); KAPA = boja('#4a4846')
DRVO = boja('#6e3d2a'); DRVO2 = boja('#87503a'); DRVO_T = boja('#46302a'); OGRADA_T = boja('#43302a')
KREM = boja('#dcd6c4'); KREM_I = boja('#d8cdb0'); SIVOKREM = boja('#cfcdc4')
KROV_SIVI = boja('#56585c'); KROV_TAMNI = boja('#474b53'); KROV_CRVENI = boja('#8e4a36'); CRIJEP = boja('#9a4c34')
KROV_SMEDI = boja('#5a3a2e'); STREHA = boja('#3f3a36'); PANEL = boja('#232b3e'); PANEL_R = boja('#8d95a6')
NARANDZA = boja('#c47b3c'); OKER = boja('#c99152'); BORDO = boja('#7c2630'); PLAVA = boja('#2b3a5e')
KAT = 2.82
CRIJEP_DUGI = boja('#72453a'); CRIJEP_DUGI_S = boja('#40332f')   # dugi redovi: smeđi crijep, sjeverna voda u sjeni (Apple/Google satelit, bez solarnih panela)

# --- osnovni dijelovi -----------------------------------------------------------------------------
def prozor(ploha, s, z, sir, vis, van=0.0, okvir_=BIJELO, krila=True):
    ploha(s - sir / 2 - 0.08, s + sir / 2 + 0.08, z - 0.08, z + vis + 0.08, okvir_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)
    if krila and sir > 0.9: ploha(s - 0.035, s + 0.035, z, z + vis, okvir_, van + 0.08)

def balkon(blok, ploha, s, z, sir, dub, puno, ograda, vrata=True):
    """balkon: ploča, vrata iza i ograda, puna (puno=True) ili od šipki"""
    if vrata: prozor(ploha, s, z + 0.15, min(1.6, sir - 0.5), 2.1)
    blok(s, z - 0.02, sir, dub, 0.16, PLOCA)
    if puno:
        blok(s, z + 0.14, sir, 0.08, 0.95, ograda, dub - 0.08)
        for strana in (-1, 1): blok(s + strana * (sir / 2 - 0.04), z + 0.14, 0.08, dub, 0.95, ograda)
    else:
        blok(s, z + 1.06, sir, 0.08, 0.08, ograda, dub - 0.08)
        for t in range(int(sir / 0.3) + 1):
            blok(s - sir / 2 + 0.03 + t * 0.3, z + 0.14, 0.05, 0.05, 0.92, ograda, dub - 0.07)
        for strana in (-1, 1): blok(s + strana * (sir / 2 - 0.03), z + 1.06, 0.06, dub, 0.08, ograda)

def lica(P, z0, najmanje=0.25):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (i, normala(P, i)) + r

def osnova(osm):
    P = tlocrt(osm); return P, min(zt(p.x, p.y) for p in P)

def okvir_zgrade(P):
    """(sredina, osa duž dužeg brida, okomica, pola dužine, pola širine) pravougaonog tlocrta"""
    i = max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length)
    d = (P[(i + 1) % len(P)] - P[i]).normalized(); p = Vector((-d.y, d.x))
    us = [q.dot(d) for q in P]; vs = [q.dot(p) for q in P]
    c = d * ((min(us) + max(us)) / 2) + p * ((min(vs) + max(vs)) / 2)
    return c, d, p, (max(us) - min(us)) / 2, (max(vs) - min(vs)) / 2

def tacka3(c, d, p, a, b, z): q = c + d * a + p * b; return (q.x, q.y, z)

def krov_dvije_vode(c, d, p, pd, ps, z, uspon, rgb, zabat=None, pre=0.5, kapa=0.0, rgb_sjever=None):
    """krov na dvije vode; kapa>0 daje skošene krajeve (zabat odrezan), duljine kapa; rgb_sjever: druga boja sjeverne vode"""
    a, w = pd + pre, ps + pre
    zs = z - uspon * pre / ps; zv = z + uspon
    for s in (-1, 1):
        obje_strane(m, [tacka3(c, d, p, -a, s * w, zs), tacka3(c, d, p, a, s * w, zs),
                        tacka3(c, d, p, a - kapa, 0, zv), tacka3(c, d, p, -a + kapa, 0, zv)], rgb_sjever if (rgb_sjever and s * p.y > 0) else rgb)
        obje_strane(m, [tacka3(c, d, p, -a, s * w, zs - 0.16), tacka3(c, d, p, a, s * w, zs - 0.16),
                        tacka3(c, d, p, a, s * w, zs), tacka3(c, d, p, -a, s * w, zs)], STREHA)
    for e in (-1, 1):
        if kapa > 0:
            obje_strane(m, [tacka3(c, d, p, e * a, -w, zs), tacka3(c, d, p, e * a, w, zs),
                            tacka3(c, d, p, e * (a - kapa), 0, zv)], zabat or rgb)
        else:
            obje_strane(m, [tacka3(c, d, p, e * pd, -ps, z), tacka3(c, d, p, e * pd, ps, z),
                            tacka3(c, d, p, e * pd, 0, zv - 0.08)], zabat or rgb)

def dimnjak(c, d, p, a, b, ps, z, uspon, rgb=DIM, vis=1.3):
    q = c + d * a + p * b; zk = z + uspon * (1 - abs(b) / ps)
    m.kutija(q.x, q.y, zk - 0.2, 0.62, 0.62, vis, math.atan2(d.y, d.x), rgb)
    m.kutija(q.x, q.y, zk - 0.2 + vis, 0.82, 0.82, 0.14, math.atan2(d.y, d.x), KAPA)

def solarni(c, d, p, a0, a1, strana, ps, z, uspon, redova=2):
    """polja solarnih panela na jednoj vodi, od a0 do a1 duž sljemena"""
    kol = int((a1 - a0) / 1.15)
    for r_ in range(redova):
        b0, b1 = ps * (0.12 + r_ * 0.4), ps * (0.12 + r_ * 0.4 + 0.34)
        zb0, zb1 = z + uspon * (1 - b0 / ps) + 0.14, z + uspon * (1 - b1 / ps) + 0.14
        for j in range(kol):
            u0 = a0 + j * 1.15; u1 = u0 + 1.02
            obje_strane(m, [tacka3(c, d, p, u0, strana * b0, zb0), tacka3(c, d, p, u1, strana * b0, zb0),
                            tacka3(c, d, p, u1, strana * b1, zb1), tacka3(c, d, p, u0, strana * b1, zb1)], PANEL)
        obje_strane(m, [tacka3(c, d, p, a0, strana * b0, zb0 + 0.03), tacka3(c, d, p, a0 + kol * 1.15, strana * b0, zb0 + 0.03),
                        tacka3(c, d, p, a0 + kol * 1.15, strana * (b0 + 0.07), zb0 + 0.01), tacka3(c, d, p, a0, strana * (b0 + 0.07), zb0 + 0.01)], PANEL_R)

def zabatic(L, blok, ploha, tacka, s, H, sir, vis, zid, krov):
    """mali zabat iznad strehe (krovna kućica u ravni pročelja)"""
    blok(s, H - 0.1, sir, 0.5, 1.1, zid, -0.2)
    prozor(ploha, s, H + 0.15, 0.8, 0.65, 0.3)
    a, b, v = tacka(s - sir / 2, H + 1.0, 0.31), tacka(s + sir / 2, H + 1.0, 0.31), tacka(s, H + 1.0 + vis, 0.31)
    m.poly([a, b, v], zid)
    for x0, x1 in ((s - sir / 2 - 0.25, s), (s, s + sir / 2 + 0.25)):
        z0_, z1_ = (H + 0.9, H + 1.1 + vis) if x1 == s else (H + 1.1 + vis, H + 0.9)
        obje_strane(m, [tacka(x0, z0_, 0.5), tacka(x1, z1_, 0.5), tacka(x1, z1_, -1.6), tacka(x0, z0_, -1.6)], krov)

def ulaz(blok, ploha, s, boja_vrata=TAMNO):
    ploha(s - 0.85, s + 0.85, 0.05, 2.35, boja_vrata, 0.09)
    ploha(s - 0.7, s - 0.05, 1.1, 2.15, STAKLO, 0.11); ploha(s + 0.05, s + 0.7, 1.1, 2.15, STAKLO, 0.11)
    blok(s, 2.5, 2.6, 1.25, 0.14, PLOCA); blok(s, -0.1, 2.4, 1.1, 0.25, SOKL)

def oluk(blok, s, H): blok(s, 0.1, 0.13, 0.13, H - 0.2, boja('#77787a'), 0.02)

def klima(blok, s, z): blok(s, z, 0.8, 0.28, 0.5, boja('#e4e4e0'))

# --- tip A: obični krem blokovi uz istočnu ulicu ----------------------------------------------------
def tip_istok(osm, n_):
    P, z0 = osnova(osm); H = 0.7 + 4 * KAT
    zid = (KREM_I, boja('#d6c9ad'), boja('#dbd0b6'))[n_ % 3]
    for i, n, L, u, nn, blok, ploha, tacka in lica(P, z0):
        ploha(0, L, -0.8, H, zid); ploha(0, L, -0.8, 0.7, boja('#bdb298'), 0.03)
        if L > 20:                                            # duge strane: mali prozori i uvučeni balkoni
            br = int(L / 3.1); w = L / br
            for j in range(br):
                s = w * (j + 0.5); lodja = j % 4 == 2
                for f in range(4):
                    z = 0.7 + f * KAT
                    if lodja:
                        ploha(s - 1.35, s + 1.35, z + 0.15, z + 2.6, boja('#8d7f6a'), 0.02)
                        balkon(blok, ploha, s, z + 0.1, 2.7, 0.7, rnd.random() < 0.4, boja(rnd.choice(('#7a6a58', '#9a8f7e', '#5c4a3c'))))
                    else:
                        for ds in (-0.55, 0.55): prozor(ploha, s + ds, z + 1.05, 0.78, 0.95, krila=False)
                        if rnd.random() < 0.12: klima(blok, s + 1.2, z + 0.7)
            for j in (br // 4, br * 3 // 4):
                ulaz(blok, ploha, w * (j + 0.5)); oluk(blok, w * j, H)
        else:                                                 # zabat: dva reda malih prozora u sredini
            for f in range(4):
                for ds in (-1.15, 1.15): prozor(ploha, L / 2 + ds, 0.7 + f * KAT + 1.1, 0.95, 0.8, krila=False)
            if n.x > 0.7 and n_ == 0:                         # grafit na zabatu prema ulici
                for j in range(9):
                    s = L * 0.18 + j * 0.8
                    ploha(s, s + 0.7, 0.35 + (j % 3) * 0.1, 1.5 + (j % 2) * 0.35, boja(('#26262a', '#d9d9d6', '#55565c')[j % 3]), 0.05 + j * 0.002)
            oluk(blok, 0.25, H)
    c, d, p, pd, ps = okvir_zgrade(P)
    krov_dvije_vode(c, d, p, pd, ps, z0 + H, 1.5, boja('#5d5650'), zid, 0.55)
    for a in (-pd * 0.6, -pd * 0.1, pd * 0.45): dimnjak(c, d, p, a, ps * 0.25 * (1 if a < 0 else -1), ps, z0 + H, 1.5)

# --- tip B: krem blokovi s drvenim roletama i tamnim balkonima --------------------------------------
def tip_rolete(osm, n_):
    P, z0 = osnova(osm); PRIZ = 2.5; H = PRIZ + 4 * KAT
    for i, n, L, u, nn, blok, ploha, tacka in lica(P, z0):
        ploha(0, L, -0.8, H, KREM); ploha(0, L, -0.8, PRIZ, SOKL, 0.03)
        if L > 20:
            br = 10; w = L / br
            for j in range(br):
                s = w * (j + 0.5)
                vrsta = ('prozor', 'rolete', 'balkon', 'rolete', 'prozor', 'prozor', 'rolete', 'balkon', 'rolete', 'prozor')[j]
                if vrsta == 'prozor' or (vrsta == 'balkon' and j == 7 and n_ % 2):
                    for f in range(4):
                        z = PRIZ + f * KAT
                        prozor(ploha, s, z + 0.95, 1.35, 1.25)
                        if rnd.random() < 0.14: klima(blok, s + 1.05, z + 0.5)
                elif vrsta == 'rolete':                        # okomita traka: drvo ispod prozora
                    ploha(s - 0.82, s + 0.82, PRIZ + 0.05, H - 0.15, DRVO_T, 0.02)
                    for f in range(4):
                        z = PRIZ + f * KAT; drvo = rnd.choice((DRVO, DRVO, DRVO2))
                        ploha(s - 0.74, s + 0.74, z + 0.1, z + 1.1, drvo, 0.07)
                        for t in range(1, 5): ploha(s - 0.74 + t * 0.296, s - 0.71 + t * 0.296, z + 0.1, z + 1.1, DRVO_T, 0.085)
                        prozor(ploha, s, z + 1.22, 1.35, 1.2, 0.03, BIJELO if rnd.random() < 0.5 else DRVO_T)
                        if rnd.random() < 0.35: ploha(s - 0.7, s + 0.7, z + 1.22 + rnd.choice((0.0, 0.5)), z + 2.42, drvo, 0.12)
                else:
                    for f in range(4):
                        z = PRIZ + f * KAT
                        balkon(blok, ploha, s, z + 0.05, w * 1.05, 1.05, f % 2 == 0, DRVO if f % 2 == 0 else OGRADA_T)
                        if rnd.random() < 0.25: blok(s + rnd.uniform(-0.7, 0.7), z + 0.75, 0.9, 0.06, 0.55, boja(rnd.choice(('#e8e6e0', '#5a7fae', '#b8403a'))), 1.08)
                # prizemlje: garažna vrata i ulazi
                if j in (2, 7): ulaz(blok, ploha, s, DRVO_T)
                elif j % 3 != 0:
                    ploha(s - 1.1, s + 1.1, 0.05, 2.15, DRVO_T, 0.07); ploha(s - 0.02, s + 0.02, 0.05, 2.15, TAMNO, 0.09)
                else: prozor(ploha, s, 1.15, 1.0, 0.7)
            for s in (w * 4, w * 6): oluk(blok, s, H)
        else:                                                 # zabat gotovo slijep, uska tamna traka prozora
            s = L * (0.62 if n_ % 2 else 0.38)
            ploha(s - 0.5, s + 0.5, PRIZ, H - 0.5, boja('#6c6862'), 0.02)
            for f in range(4): prozor(ploha, s, PRIZ + f * KAT + 1.0, 0.75, 1.05, 0.03, krila=False)
            oluk(blok, 0.3, H)
    c, d, p, pd, ps = okvir_zgrade(P)
    krov_dvije_vode(c, d, p, pd, ps, z0 + H, 1.7, KROV_SIVI, KREM, 0.6)
    for j, a in enumerate((-0.72, -0.4, -0.12, 0.2, 0.5, 0.78)):
        dimnjak(c, d, p, pd * a, ps * (0.28 if j % 2 else -0.22), ps, z0 + H, 1.7)
    for a in (-pd * 0.55, pd * 0.35):
        q = c + d * a; m.kutija(q.x, q.y, z0 + H + 1.6, 0.05, 0.05, 1.6, 0.0, KAPA); m.kutija(q.x, q.y, z0 + H + 3.0, 0.9, 0.04, 0.04, 0.5, KAPA)

# --- tip C i D: dugi blokovi sa solarnim panelima i crvenim skošenim krajevima -----------------------
def pročelje_traka(L, blok, ploha, tacka, H, zid, traka, sirina_trake, korak_polja, zabati, krov):
    br = max(2, round(L / korak_polja)); w = L / br
    for j in range(br + 1):                                   # okomite trake između polja
        s = min(max(j * w, sirina_trake / 2), L - sirina_trake / 2)
        blok(s, 0.6, sirina_trake, 0.18, H - 0.6, traka)
    for j in range(br):
        s = w * (j + 0.5)
        for f in range(5):
            z = 0.6 + f * KAT
            if f == 0:
                if j % 3 == 1: ulaz(blok, ploha, s)
                else: prozor(ploha, s, z + 0.9, 1.2, 1.1)
                continue
            if j % 4 == 2:
                balkon(blok, ploha, s, z + 0.05, min(w - sirina_trake, 2.8), 0.95, f % 2 == 1, boja('#8f8f8c'))
            else:
                prozor(ploha, s, z + 0.9, min(w - sirina_trake - 0.3, 2.0), 1.35)
                ploha(s - 1.0, s + 1.0, z + 0.18, z + 0.78, boja('#bdbbb4'), 0.04)
                if rnd.random() < 0.1: klima(blok, s + 0.9, z + 0.35)
        if zabati and j % 3 == 1: zabatic(L, blok, ploha, tacka, s, H, min(w, 2.6), 0.8, zid, krov)

def tip_trake(osm, zid, traka, krov_kraj, dijelovi_krova, sirina_trake, korak_polja):
    P, z0 = osnova(osm); H = 0.6 + 5 * KAT
    for i, n, L, u, nn, blok, ploha, tacka in lica(P, z0):
        ploha(0, L, -0.8, H, zid); ploha(0, L, -0.8, 0.6, SOKL, 0.03)
        if L > 9: pročelje_traka(L, blok, ploha, tacka, H, zid, traka, sirina_trake, korak_polja, L > 14, krov_kraj)
        elif L > 3:
            for f in range(5): prozor(ploha, L / 2, 0.6 + f * KAT + 0.95, 1.0, 1.2)
            blok(0.25, 0.6, 0.5, 0.12, H - 0.6, traka)
    for tl in dijelovi_krova:
        Q = tlocrt(tl)
        c, d, p, pd, ps = okvir_zgrade(Q)
        krov_dvije_vode(c, d, p, pd, ps, z0 + H, 2.0, CRIJEP_DUGI, krov_kraj, 0.55, kapa=min(3.2, pd * 0.3), rgb_sjever=CRIJEP_DUGI_S)
        br = max(2, int(pd / 4))
        for j in range(br):
            a = -pd + 3.5 + (2 * pd - 7) * j / max(1, br - 1)
            dimnjak(c, d, p, a, ps * 0.08 * (1 if j % 2 else -1), ps, z0 + H, 2.0, boja('#b9b4aa'), 1.2)

# --- tip E1: blok sa zaobljenim balkonima i tamnoplavim ogradama -------------------------------------
def zaobljen_balkon(blok, ploha, tacka, s, z, sir, dub):
    prozor(ploha, s, z + 0.15, 1.5, 2.1, 0.55)
    luk = [(s - sir / 2, 0.5), (s - sir * 0.4, 0.5 + dub * 0.65), (s - sir * 0.18, 0.5 + dub), (s + sir * 0.18, 0.5 + dub),
           (s + sir * 0.4, 0.5 + dub * 0.65), (s + sir / 2, 0.5)]
    for dz, r in ((0.0, PLOCA), (0.14, PLOCA)): m.poly([tacka(a, z + dz, b) for a, b in luk], r)
    for (a, b), (c_, e) in zip(luk, luk[1:]):
        obje_strane(m, [tacka(a, z, b), tacka(c_, z, e), tacka(c_, z + 0.18, e), tacka(a, z + 0.18, b)], PLOCA)
        obje_strane(m, [tacka(a, z + 0.45, b), tacka(c_, z + 0.45, e), tacka(c_, z + 1.0, e), tacka(a, z + 1.0, b)], PLAVA)
        obje_strane(m, [tacka(a, z + 1.1, b), tacka(c_, z + 1.1, e), tacka(c_, z + 1.18, e), tacka(a, z + 1.18, b)], PLAVA)

def tip_obli(osm):
    P, z0 = osnova(osm); H = 0.6 + 5 * KAT
    zid = boja('#dad4c3'); zabat = boja('#c3c0b7')
    for i, n, L, u, nn, blok, ploha, tacka in lica(P, z0):
        kratka = L < 20
        ploha(0, L, -0.8, H, zabat if kratka else zid); ploha(0, L, -0.8, 0.6, SOKL, 0.03)
        if kratka:
            for f in range(5): prozor(ploha, L * 0.42, 0.6 + f * KAT + 0.95, 1.15, 1.2)
            oluk(blok, L - 0.4, H); continue
        br = 7; w = L / br
        for j in range(br):
            s = w * (j + 0.5); izbacen = j in (1, 3, 5)
            if izbacen: blok(s, 0.6, w * 0.92, 0.55, H - 0.6, boja('#d3cbb6'))
            for f in range(5):
                z = 0.6 + f * KAT
                if f == 0:
                    if j in (2, 4): ulaz(blok, ploha, s)
                    else: prozor(ploha, s, z + 0.9, 1.3, 1.1, 0.55 if izbacen else 0.0)
                elif izbacen: zaobljen_balkon(blok, ploha, tacka, s, z, w * 0.9, 0.95)
                else:
                    prozor(ploha, s, z + 0.9, 1.5, 1.35)
                    if rnd.random() < 0.2: klima(blok, s + 1.15, z + 0.4)
            if izbacen and n.x > -2: zabatic(L, blok, ploha, tacka, s, H, w * 0.75, 0.9, zid, KROV_CRVENI)
    c, d, p, pd, ps = okvir_zgrade(P)
    krov_dvije_vode(c, d, p, pd, ps, z0 + H, 1.8, KROV_CRVENI, zabat, 0.6)
    for strana in (-1, 1):                                     # narandžasto polje na krovu
        b0, b1 = ps * 0.15, ps * 0.9
        obje_strane(m, [tacka3(c, d, p, 2.0, strana * b0, z0 + H + 1.8 * (1 - b0 / ps) + 0.07), tacka3(c, d, p, 7.5, strana * b0, z0 + H + 1.8 * (1 - b0 / ps) + 0.07),
                        tacka3(c, d, p, 7.5, strana * b1, z0 + H + 1.8 * (1 - b1 / ps) + 0.07), tacka3(c, d, p, 2.0, strana * b1, z0 + H + 1.8 * (1 - b1 / ps) + 0.07)], boja('#bd6a3c'))
    for a in (-pd * 0.65, -pd * 0.15, pd * 0.55): dimnjak(c, d, p, a, ps * 0.2, ps, z0 + H, 1.8)

# --- tip E2: bijelo-narandžasti blok s lokalima u prizemlju ------------------------------------------
def tip_lokali(osm):
    P, z0 = osnova(osm); PRIZ = 3.3; H = PRIZ + 4 * KAT
    zid = boja('#e2ded3')
    for i, n, L, u, nn, blok, ploha, tacka in lica(P, z0):
        ploha(0, L, -0.8, H, zid)
        br = max(3, round(L / 3.4)); w = L / br
        for j in range(br):
            s = w * (j + 0.5); oker = j % 3 == 0
            if oker: blok(s, PRIZ, w * 0.96, 0.45, H - PRIZ - 0.2, OKER)
            van = 0.45 if oker else 0.0
            for f in range(4):
                z = PRIZ + f * KAT
                if j % 3 == 1 and L > 20 and f < 3: balkon(blok, ploha, s, z + 0.05, w * 0.95, 0.9, True, zid)
                else: prozor(ploha, s, z + 0.9, 1.4 if not oker else 1.1, 1.35, van)
            ploha(s - w / 2 + 0.22, s + w / 2 - 0.22, 0.25, 2.45, STAKLO, 0.07)           # izlog
            for t in (-w / 2 + 0.22, 0.0, w / 2 - 0.22): ploha(s + t - 0.05, s + t + 0.05, 0.25, 2.45, TAMNO, 0.09)
            if L > 20 and j % 2: ploha(s - w / 2 + 0.2, s + w / 2 - 0.2, 2.55, 3.0, boja(rnd.choice(('#2f7a5a', '#b8403a', '#2b4f86', '#d9d9d4'))), 0.1)
            if oker and L > 20: zabatic(L, blok, ploha, tacka, s, H, w * 0.85, 0.85, OKER, KROV_SMEDI)
        blok(L / 2, PRIZ - 0.18, L, 0.5, 0.16, boja('#b9b4a8'))
    c, d, p, pd, ps = okvir_zgrade(P)
    krov_dvije_vode(c, d, p, pd, ps, z0 + H, 1.8, KROV_SMEDI, zid, 0.6)
    for a in (-pd * 0.6, 0.0, pd * 0.6): dimnjak(c, d, p, a, ps * 0.2, ps, z0 + H, 1.8)

# --- tip F: nizovi kuća na kat s crvenim crijepom ----------------------------------------------------
def tip_niz(osm, n_):
    P, z0 = osnova(osm)
    ys = [q.y for q in P]; y0, y1 = min(ys), max(ys)
    br = K.get('niz_br', {}).get(osm) or max(3, round((y1 - y0) / 9.0)); korak = (y1 - y0) / br
    def presjek(y):
        xs = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            if (a.y > y) != (b.y > y): xs.append(a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y))
        return min(xs), max(xs)
    fasade = ['#e6e3da', '#cbc8bf', '#e3d3b4', '#e8e6e0', '#d9b98a', '#d7d3ca']
    balkoni = ['#c4766a', '#d79a3c', '#b8544a', '#cdbfae', '#a86a4a']
    for j in range(br):
        ya, yb = y0 + j * korak, y0 + (j + 1) * korak
        xa, xb = presjek((ya + yb) / 2)
        Q = smjer_ccw([Vector((xa, ya)), Vector((xb, ya)), Vector((xb, yb)), Vector((xa, yb))])
        zid = boja(fasade[(j + n_ * 2) % len(fasade)]); bal = boja(balkoni[(j * 2 + n_) % len(balkoni)])
        H = 5.7 + (j % 2) * 0.35
        for i, n, L, u, nn, blok, ploha, tacka in lica(Q, z0):
            ploha(0, L, -0.8, H, zid)
            if abs(n.x) < 0.7: continue
            ploha(0, L, -0.8, 0.5, SOKL, 0.03)
            prozor(ploha, L * 0.22, 1.0, 1.1, 1.2); prozor(ploha, L * 0.8, 3.75, 1.0, 1.2); prozor(ploha, L * 0.8, 1.0, 1.0, 1.2)
            ploha(L * 0.46, L * 0.46 + 1.05, 0.05, 2.3, DRVO_T, 0.06); blok(L * 0.46 + 0.52, 2.45, 1.7, 0.8, 0.1, bal)
            balkon(blok, ploha, L * 0.35, 2.85, L * 0.46, 0.95, True, bal)
        c = Vector(((xa + xb) / 2, (ya + yb) / 2)); d = Vector((0, 1)); p = Vector((-1, 0))
        ps = (xb - xa) / 2
        sivi = K.get('niz_krov', {}).get(osm)
        if sivi: krov_dvije_vode(c, d, p, korak / 2, ps, z0 + H, 2.1, boja(sivi), boja(sivi), 0.35, kapa=0.0 if osm in K.get('niz_stitovi', []) else min(3.4, korak / 2 * 0.45))
        else: krov_dvije_vode(c, d, p, korak / 2, ps, z0 + H, 2.1, CRIJEP if j % 3 else boja('#8a432f'), zid, 0.35)
        dimnjak(c, d, p, korak * 0.2, ps * 0.3 * (1 if j % 2 else -1), ps, z0 + H, 2.1, boja('#b06a50'), 1.0)

# --- tip E: jedna veća zgrada od žute fasadne cigle s više ulaza i stanova (zapadno od 17. VKB) ----------
CIGLA = boja('#cfb582'); CIGLA_T = boja('#b8a070'); TRAKA = boja('#e4ddcb'); CRVENO = boja('#9b3b35'); LIM_PL = boja('#4c5663')
def tip_ciglen(C):
    P, z0 = osnova(C['osm']); S = C['sekcije']          # sekcije: [Ya, Yb, etaže, uspon krova]
    def sek(y):
        for a, b, e, u in S:
            if a - 0.01 <= y <= b + 0.01: return e
        return S[0][2]
    for i, n, L, u, nn, blok, ploha, tacka in lica(P, z0):
        ym = (P[i].y + P[(i + 1) % len(P)].y) / 2; et = sek(ym); H = 0.9 + et * KAT
        ploha(0, L, -0.8, H, CIGLA); ploha(0, L, -0.8, 0.9, CRVENO if n.x < -0.7 else SOKL, 0.03)
        for f in range(1, et + 1): ploha(0, L, 0.9 + f * KAT - 0.12, 0.9 + f * KAT + 0.05, TRAKA, 0.04)
        ploha(0, L, H - 0.3, H, TRAKA, 0.04)
        if L < 4: continue
        br = max(1, int(L / 3.0)); w = L / br
        zapad = n.x < -0.7; istok = n.x > 0.7
        for j in range(br):
            sj = w * (j + 0.5)
            ulazno = zapad and L > 12 and j in (br // 4, (br * 3) // 4)
            for f in range(et):
                z = 0.9 + f * KAT
                if ulazno and f == 0: continue
                if istok and f == 0 and L >= 10:             # prizemlje uz ulicu: lokali (kafić MAK, frizerski salon), izlozi i vrata s nadstrešnicom
                    if j % 3 == 1:
                        ulaz(blok, ploha, sj, TAMNO)
                    else:
                        ploha(sj - 1.05, sj + 1.05, 0.35, 2.55, TAMNO, 0.05); ploha(sj - 0.93, sj + 0.93, 0.45, 2.45, STAKLO, 0.08)
                        if j % 3 == 2: ploha(sj - 0.5, sj + 0.5, 0.45, 1.6, boja('#d8b0a8'), 0.1)       # plakat u izlogu
                    continue
                if (istok or zapad) and j % 3 == 1:          # lođa/balkon s tamnosmeđom ogradom
                    balkon(blok, ploha, sj, z + 0.1, w * 0.9, 1.1, f % 2 == 0, boja('#5b3a2c'))
                else:
                    prozor(ploha, sj, z + 0.85, 1.25, 1.35, 0.0, BIJELO)
                    ploha(sj - 0.62, sj + 0.62, z + 0.7, z + 0.85, boja('#7a4a38'), 0.05)    # roletna kutija
                    if rnd.random() < 0.12: klima(blok, sj + 1.0, z + 0.6)
            if ulazno:
                ulaz(blok, ploha, sj, DRVO_T)
                for st in range(3): blok(sj, -0.35 - st * 0.3, 2.2, 0.5, 0.3 * (3 - st) + 0.05, CRVENO)    # crvene stepenice
        if istok: oluk(blok, w * 0.5, H)
        if istok and L >= 10: blok(L / 2, 2.85, L * 0.9, 1.4, 0.22, boja('#3b3d40')); blok(L / 2, 3.1, L * 0.9, 0.12, 0.7, boja('#2f3133'), 1.35)   # tamna streha nad lokalima, natpis
    # krovovi: po sekciji dvije vode (sljeme sjever–jug), tamnosivi lim kao na Street Viewu
    ys = [q.y for q in P]
    for a, b, e, up in S:
        ym = (a + b) / 2; xs = []
        for q in range(len(P)):
            A_, B_ = P[q - 1], P[q]
            if (A_.y > ym) != (B_.y > ym): xs.append(A_.x + (B_.x - A_.x) * (ym - A_.y) / (B_.y - A_.y))
        xa, xb = min(xs), max(xs); H = 0.9 + e * KAT
        if C.get('ravno'):                                   # jedno ravno sljeme paralelno s dužim stranama (zakošeno kao ulica)
            c, d, p, pd, ps = okvir_zgrade(P)
            if d.y < 0: d = -d; p = -p
            krov_dvije_vode(c, d, p, pd, ps, z0 + H, up, LIM_PL, CIGLA, 0.4)
            dimnjak(c, d, p, pd * 0.15, ps * 0.12, ps, z0 + H, up, boja('#a8a49b'), 1.0)
            continue
        c = Vector(((xa + xb) / 2, (a + b) / 2)); d = Vector((0, 1)); p = Vector((-1, 0))
        krov_dvije_vode(c, d, p, (b - a) / 2, (xb - xa) / 2, z0 + H, up, LIM_PL, CIGLA, 0.4)
        dimnjak(c, d, p, (b - a) * 0.15, (xb - xa) * 0.12, (xb - xa) / 2, z0 + H, up, boja('#a8a49b'), 1.0)
    # natkrivena terasa kafića MAK uz istočno pročelje sjeverne sekcije
    ak = C.get('terasa')
    if ak:
        c = B(ak[:2]); blok_ = m.kutija; blok_(c.x, c.y, zt(c.x, c.y) + 2.7, ak[2], ak[3], 0.25, 0.0, boja('#3b3d40'))

# --- niz radnji uz ulicu 17. VKB ---------------------------------------------------------------------
def luk_prozor(ploha, tacka, s, z, sir, vis, okvir_=TAMNO, vrata=False):
    """izlog ili prozor s lučnim vrhom"""
    def obris(pr, van):
        r = sir / 2 + pr; zl = z + vis - sir / 2 * (1.0 if sir < 1.6 else 0.55)
        h = z + vis - zl + pr
        pts = [tacka(s - r, z - pr, van), tacka(s + r, z - pr, van)]
        for t in range(9):
            a = math.pi * t / 8
            pts.append(tacka(s + r * math.cos(a), zl + h * math.sin(a), van))
        return pts
    m.poly(obris(0.09, 0.03), okvir_)
    m.poly(obris(0.0, 0.06), STAKLO)
    ploha(s - 0.03, s + 0.03, z, z + vis - 0.1, okvir_, 0.08)
    if vrata: ploha(s - 0.45, s + 0.45, 0.05, z + vis - 0.55, okvir_, 0.09); ploha(s - 0.3, s + 0.3, 1.1, 2.0, STAKLO, 0.11)

def trokut_prozor(tacka, s0, s1, z0_, z1_):
    m.poly([tacka(s0 - 0.1, z0_ - 0.08, 0.03), tacka(s0 + (s1 - s0) * 0.3, z0_ - 0.08, 0.03), tacka(s1 + 0.12, z1_ + 0.08, 0.03), tacka(s0 - 0.1, z1_ + 0.08, 0.03)], TAMNO)
    m.poly([tacka(s0, z0_, 0.06), tacka(s0 + (s1 - s0) * 0.28, z0_, 0.06), tacka(s1, z1_, 0.06), tacka(s0, z1_, 0.06)], STAKLO)

def niz_radnji():
    R = K['radnje']
    a, b = B(R['zapad']), B(R['istok'])                       # sredina niza: zapadni i istočni kraj
    L = (b - a).length; d = (b - a) / L; sj = Vector((-d.y, d.x)); ps = R['dubina'] / 2
    ang = math.atan2(d.y, d.x); x0 = 0.0
    for sir, vrsta in R['dijelovi']:
        sir_ = sir * L / sum(s for s, _ in R['dijelovi'])
        c = a + d * (x0 + sir_ / 2)
        uvuceno = 0.9 if vrsta in ('crvena_niska', 'mala') else 0.0
        z0 = min(zt(c.x, c.y), zt((c + sj * ps).x, (c + sj * ps).y))
        H = {'mala': 3.2, 'crvena_niska': 3.1, 'crvena_luk': 5.0, 'okrugla': 6.4, 'trokut': 6.3, 'balkon': 5.9}.get(vrsta, 5.6)
        zid = boja({'mala': '#e5e1d8', 'bijela': '#e4e0d8', 'roza_luk': '#e2b3ae', 'tamnoroza_luk': '#d4646a', 'crvena_luk': '#c93545',
                    'crvena_niska': '#c93545', 'trokut': '#e6b4bc', 'balkon': '#e4d9bd', 'roza': '#dc8f9a', 'okrugla': '#d6322c'}[vrsta])
        Q = [c - d * (sir_ / 2) - sj * ps, c + d * (sir_ / 2) - sj * ps, c + d * (sir_ / 2) + sj * (ps - uvuceno), c - d * (sir_ / 2) + sj * (ps - uvuceno)]
        Q = smjer_ccw(Q)
        for i, n, Ls, u, nn, blok, ploha, tacka in lica(Q, z0):
            ploha(0, Ls, -0.8, H, zid)
            ulicno = n.dot(sj) > 0.7
            if abs(n.dot(sj)) < 0.7: continue
            if not ulicno:                                    # dvorišna strana: obični prozori i vrata
                for j in range(max(1, int(Ls / 3))):
                    s = Ls * (j + 0.5) / max(1, int(Ls / 3))
                    prozor(ploha, s, 1.0, 1.0, 1.1)
                    if H > 4.5: prozor(ploha, s, 3.6, 1.0, 1.1)
                continue
            blok(Ls / 2, -0.15, Ls, 0.5, 0.22, boja('#a9a49a'))
            if vrsta in ('mala', 'crvena_niska', 'crvena_luk'):
                luk_prozor(ploha, tacka, Ls / 2, 0.55, min(3.6, Ls - 1.0), 2.1, vrata=True)
                if vrsta == 'crvena_luk': ploha(Ls * 0.1, Ls * 0.75, 3.4, 3.85, boja('#dca7a6'), 0.04)
            elif vrsta in ('roza_luk', 'tamnoroza_luk', 'bijela'):
                br = max(2, int(Ls / 3.2))
                for j in range(br):
                    s = Ls * (j + 0.5) / br
                    luk_prozor(ploha, tacka, s, 0.35, 1.2, 2.3); luk_prozor(ploha, tacka, s, 3.7, 1.0, 1.25)
                oluk(blok, 0.2, H)
            elif vrsta == 'trokut':
                trokut_prozor(tacka, 0.8, Ls - 1.0, 3.45, 5.5); trokut_prozor(tacka, 0.6, Ls - 0.8, 0.6, 2.4)
                oluk(blok, Ls - 0.2, H)
            elif vrsta == 'balkon':
                ploha(0, Ls, 0.0, 2.9, boja('#e6cfa4'), 0.02)
                for s in (Ls * 0.2, Ls * 0.72):
                    for t in range(4): prozor(ploha, s - 0.9 + t * 0.6, 0.4, 0.5, 2.0, 0.02, TAMNO, krila=False)
                    balkon(blok, ploha, s, 2.95, 4.0, 0.9, False, TAMNO)
                blok(Ls * 0.72, 2.95, 2.0, 1.15, 0.18, PLOCA)
                prozor(ploha, Ls * 0.46, 0.05, 1.1, 2.2, 0.03, TAMNO)
                for t in range(4): blok(Ls * 0.46 + 1.2, t * 0.14, 1.4 - t * 0.2, 0.9 - t * 0.2, 0.14, SOKL)
            elif vrsta == 'roza':
                br = max(2, int(Ls / 3.5))
                for j in range(br):
                    s = Ls * (j + 0.5) / br
                    prozor(ploha, s, 0.5, 1.8, 1.9, 0.0, TAMNO); prozor(ploha, s, 3.6, 1.4, 1.3, 0.0, TAMNO)
            else:                                             # crveni ugao sa zaobljenim bijelim dijelom
                trokut_prozor(tacka, Ls * 0.08, Ls * 0.55, 0.5, 2.7)
                prozor(ploha, Ls * 0.32, 3.9, 0.9, 1.7, 0.0, TAMNO)
                ploha(Ls * 0.6, Ls * 0.66, 3.2, 4.4, boja('#7a1f22'), 0.12)
        if vrsta == 'okrugla':                                # zaobljeni bijeli erker na uglu
            o_ = c + d * (sir_ / 2 - 2.2) + sj * (ps - 0.2); r = 2.5; seg = 10
            krug = [o_ + d * (r * math.cos(math.pi * t / seg)) + sj * (r * 0.75 * math.sin(math.pi * t / seg)) for t in range(seg + 1)]
            for p0, p1 in zip(krug, krug[1:]):
                for za, zb, rgb in ((-0.5, 1.0, boja('#d8d3c4')), (1.0, 2.7, STAKLO), (2.7, 3.9, boja('#d8d3c4')), (3.9, 5.7, STAKLO), (5.7, H, boja('#d8d3c4'))):
                    obje_strane(m, [(p0.x, p0.y, z0 + za), (p1.x, p1.y, z0 + za), (p1.x, p1.y, z0 + zb), (p0.x, p0.y, z0 + zb)], rgb)
                m.kutija(p0.x, p0.y, z0 + 1.0, 0.09, 0.09, 1.7, ang, TAMNO); m.kutija(p0.x, p0.y, z0 + 3.9, 0.09, 0.09, 1.8, ang, TAMNO)
            vrh = [o_ + (q - o_) * 1.18 for q in krug]
            for za in (H, H + 0.3): m.poly([(q.x, q.y, z0 + za) for q in vrh], STREHA)
        if vrsta in ('okrugla',):
            m.kutija(c.x, c.y, z0 + H, sir_ + 0.5, R['dubina'] + 0.7, 0.3, ang, STREHA)
        else:
            uspon = 1.1 if H < 4 else 1.7
            cc = c - sj * (uvuceno / 2)
            krov_dvije_vode(cc, d, sj, sir_ / 2, ps - uvuceno / 2, z0 + H, uspon, KROV_SMEDI if vrsta in ('trokut', 'balkon') else boja('#6d3a2c'), zid, 0.45)
            if H > 5: dimnjak(cc, d, sj, sir_ * 0.2, -ps * 0.35, ps, z0 + H, uspon, boja('#c9c4ba'), 1.0)
        x0 += sir_

# --- garaže, šupe, kontejneri ------------------------------------------------------------------------
def garaze(x, z, sir, dub, vrsta):
    c = B((x, z)); z0 = zt(c.x, c.y)
    uzduz = sir >= dub; duz = max(sir, dub); ud = min(sir, dub)
    br = max(1, round(duz / 3.0)); korak = duz / br
    zid = boja('#d9d6cc' if vrsta == 'bijele' else '#8c8f92')
    MJ = ('#8c8f92', '#d9d6cc', '#7a6250', '#a5a8a6')
    osa = Vector((1, 0)) if uzduz else Vector((0, 1)); pop = Vector((-osa.y, osa.x)); ang = math.atan2(osa.y, osa.x)
    for j in range(br):
        q = c + osa * (-duz / 2 + korak * (j + 0.5))
        h = 2.3 + (j * 7 % 3) * 0.08
        m.kutija(q.x, q.y, z0 - 0.3, korak - 0.06, ud, h + 0.3, ang, boja(MJ[(j * 5 + 1) % 4]) if vrsta == 'mjesovite' else zid)
        krov = boja(('#d6d8d6', '#c3c7c9', '#e4e3de', '#aeb2b4')[(j * 3) % 4] if vrsta != 'mjesovite' else ('#9a9ea1', '#7d756c', '#b4b7b8', '#6f6a64', '#d2d3d0')[(j * 3) % 5])
        m.kutija(q.x, q.y, z0 + h, korak - 0.02, ud + 0.35, 0.12, ang, krov)
        for t in (-0.3, 0.0, 0.3):                            # rebra limenog krova
            r = q + osa * (t * korak)
            m.kutija(r.x, r.y, z0 + h + 0.12, 0.08, ud + 0.35, 0.05, ang, LIM)
        for s in (-1, 1):
            r = q + pop * (s * (ud / 2 + 0.02))
            m.kutija(r.x, r.y, z0, korak - 0.6, 0.05, 2.0, ang, boja(('#7a7f84', '#8d6b4a', '#5c5f66', '#9aa0a2')[(j + s) % 4]))

def supa(x, z, sir, dub):
    """ograđena nadstrešnica za kontejnere: crvenkasti stubovi, mreža i limeni krov"""
    c = B((x, z)); z0 = zt(c.x, c.y); ram = boja('#8a4234')
    for i in range(int(sir / 1.2) + 1):
        for s in (-1, 1): m.kutija(c.x - sir / 2 + i * sir / max(1, int(sir / 1.2)), c.y + s * dub / 2, z0, 0.1, 0.1, 2.2, 0.0, ram)
    for s in (-1, 1):
        for h in (0.5, 1.2, 1.9): m.kutija(c.x, c.y + s * dub / 2, z0 + h, sir, 0.05, 0.06, 0.0, ram)
    m.kutija(c.x, c.y, z0 + 2.2, sir + 0.5, dub + 0.5, 0.1, 0.0, boja('#8f8a80'))
    kontejneri(x, z, max(1, int(sir / 1.7)), 0.0)

def kontejneri(x, z, broj, ugao):
    c = B((x, z)); a = math.radians(ugao); d = Vector((math.cos(a), math.sin(a)))
    for j in range(broj):
        q = c + d * ((j - (broj - 1) / 2) * 1.55); z0 = zt(q.x, q.y)
        m.kutija(q.x, q.y, z0 + 0.2, 1.35, 1.05, 0.9, a, boja('#858b90'))
        m.kutija(q.x, q.y, z0 + 1.1, 1.42, 1.12, 0.16, a, boja('#5d6368'))
        for s in (-0.5, 0.5):
            r = q + d * s; m.kutija(r.x, r.y, z0, 0.18, 0.95, 0.22, a, boja('#222325'))

# --- podloge: trava, šljunak, asfalt, beton, kamene ploče; rubnjaci ----------------------------------
mt = kit.Mreza('Front · tlo')
BOJE = {'asfalt': '#8d8f8b', 'sljunak': '#bdb5a2', 'beton': '#b4b1a8', 'ploce': '#a19b8e', 'suha_trava': '#b6bd7e',
        'trava': '#8fb468', 'pijesak': '#cbb995', 'zemlja': '#a8977a'}
VISINE = {'trava': 0.022, 'suha_trava': 0.026, 'zemlja': 0.028, 'pijesak': 0.03, 'sljunak': 0.032, 'asfalt': 0.036, 'beton': 0.04, 'ploce': 0.046}

def podloga(P, vrsta, dz=0.0):
    h = VISINE[vrsta] + dz
    ploha_po_terenu(mt, P, lambda t: zt(t.x, t.y) + h, boja(BOJE[vrsta]), 2.2)

def pravougaonik(x0, z0_, x1, z1_): return smjer_ccw([B((x0, z0_)), B((x1, z0_)), B((x1, z1_)), B((x0, z1_))])

def rubnjak(P, sirina=0.2, visina=0.14, rgb='#c7c4bb'):
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; L = (b - a).length
        br = max(1, int(L / 1.5)); u = (b - a) / L
        for j in range(br):
            c = a + u * (L * (j + 0.5) / br)
            mt.kutija(c.x, c.y, zt(c.x, c.y) - 0.05, L / br - 0.03, sirina, visina + 0.05, math.atan2(u.y, u.x), boja(rgb))

def elipsa(x, z, rx, rz, n=20):
    return smjer_ccw([B((x + rx * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n))) for i in range(n)])

for vrsta, *r in K['podloge']: podloga(pravougaonik(*r), vrsta)
for osm in K['istok'] + K['rolete'] + [K['dugi_narandzasti']['osm'], K['obli_balkoni'], K['s_lokalima']]:
    podloga(uvuci(tlocrt(osm), -1.4), 'beton')                       # betonski trotoar uz zgradu
for q in K['dugi_bordo']['krovovi']: podloga(uvuci(tlocrt(q), -1.4), 'beton')
for x0, z0_, x1, z1_ in K['otoci']:                                  # travnati otoci s kamenim rubnjakom
    P = pravougaonik(x0, z0_, x1, z1_); r = min(2.5, (x1 - x0) / 3, (z1_ - z0_) / 3)
    P = smjer_ccw([B(q) for q in ((x0 + r, z0_), (x1 - r, z0_), (x1, z0_ + r), (x1, z1_ - r), (x1 - r, z1_), (x0 + r, z1_), (x0, z1_ - r), (x0, z0_ + r))])
    podloga(P, 'suha_trava', 0.012); rubnjak(P)
x, z, rx, rz = K['kruzni_otok']
podloga(elipsa(x, z, rx, rz), 'suha_trava', 0.02); rubnjak(elipsa(x, z, rx, rz), 0.28, 0.2)
for j in range(40):                                                  # opalo lišće i gola zemlja na otoku
    a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 0.85)
    q = B((x + rx * r * math.cos(a), z + rz * r * math.sin(a)))
    mt.kutija(q.x, q.y, zt(q.x, q.y) + 0.04, 0.5, 0.35, 0.02, a, boja(rnd.choice(('#a8854e', '#8f7446', '#b09a63'))))

# pločnik ispred radnji: beton do ulice, uz zapadne radnje ispucale kamene ploče
R = K['radnje']; a, b = B(R['zapad']), B(R['istok']); L = (b - a).length; d = (b - a) / L; sj = Vector((-d.y, d.x)); pol = R['dubina'] / 2
def traka_(s0, s1, v0, v1): return smjer_ccw([a + d * s0 + sj * v0, a + d * s1 + sj * v0, a + d * s1 + sj * v1, a + d * s0 + sj * v1])
podloga(traka_(-1.0, L + 1.0, pol - 0.9, pol + 4.0), 'beton')
for i in range(int(48 / 0.9)):
    for j in range(2):
        s = i * 0.9 + (j % 2) * 0.45
        podloga(traka_(s, s + 0.82, pol + j * 0.62, pol + j * 0.62 + 0.55), 'ploce', 0.004 * ((i + j) % 2))
rubnjak(traka_(-1.0, L + 1.0, pol + 4.0, pol + 4.15)[:], 0.16, 0.12)

# --- park s dječijim igralištem (sjever) -------------------------------------------------------------
ig = K['park']; x0, z0_, x1, z1_ = ig['povrsina']
podloga(pravougaonik(x0, z0_, x1, z1_), 'trava')
def staza_(p0, p1, sir=1.7):
    p0, p1 = B(p0), B(p1); u = (p1 - p0).normalized(); n = Vector((-u.y, u.x)) * sir / 2
    podloga(smjer_ccw([p0 - n, p1 - n, p1 + n, p0 + n]), 'sljunak', 0.006)
for p0, p1 in ig['staze']: staza_(p0, p1)

def klupa(x, z, ugao):
    c = B((x, z)); h = zt(c.x, c.y); a_ = math.radians(ugao); n = Vector((-math.sin(a_), math.cos(a_)))
    m.kutija(c.x, c.y, h + 0.42, 1.8, 0.5, 0.1, a_, boja('#8a5a36'))
    q = c + n * 0.25; m.kutija(q.x, q.y, h + 0.62, 1.8, 0.09, 0.38, a_, boja('#8a5a36'))
    for s in (-0.7, 0.7):
        q = c + Vector((math.cos(a_), math.sin(a_))) * s; m.kutija(q.x, q.y, h, 0.1, 0.45, 0.42, a_, TAMNO)
for s in K['klupe']: klupa(*s)

def ljuljaska(x, z):
    c = B((x, z)); h = zt(c.x, c.y); r = boja('#b8403a')
    for sx in (-1.9, 1.9):
        for sy in (-0.7, 0.7): greda(m, (c.x + sx, c.y + sy, h), (c.x + sx, c.y, h + 2.4), 0.1, r)
    greda(m, (c.x - 1.9, c.y, h + 2.4), (c.x + 1.9, c.y, h + 2.4), 0.11, r)
    for sx in (-0.8, 0.8):
        for t in (-0.22, 0.22): greda(m, (c.x + sx + t, c.y, h + 2.4), (c.x + sx + t, c.y, h + 0.55), 0.03, TAMNO)
        m.kutija(c.x + sx, c.y, h + 0.5, 0.55, 0.28, 0.07, 0.0, boja('#2f6db0'))

def tobogan(x, z):
    c = B((x, z)); h = zt(c.x, c.y)
    for sx in (-0.45, 0.45):
        for sy in (-0.45, 0.45): m.kutija(c.x + sx, c.y + sy, h, 0.09, 0.09, 2.3, 0.0, boja('#2f6db0'))
    m.kutija(c.x, c.y, h + 1.4, 1.1, 1.1, 0.1, 0.0, boja('#d8a23a'))
    krov_dvije_vode(c, Vector((1, 0)), Vector((0, 1)), 0.6, 0.6, h + 2.3, 0.45, boja('#b8403a'), None, 0.12)
    obje_strane(m, [(c.x + 0.5, c.y - 0.35, h + 1.45), (c.x + 0.5, c.y + 0.35, h + 1.45), (c.x + 3.2, c.y + 0.35, h + 0.2), (c.x + 3.2, c.y - 0.35, h + 0.2)], boja('#e0b23c'))
    for t in range(5): m.kutija(c.x - 0.65 - t * 0.16, c.y, h + 1.15 - t * 0.27, 0.16, 0.7, 0.07, 0.0, boja('#8a5a36'))

for q in ig['ljuljaske']: podloga(elipsa(q[0], q[1], 3.4, 2.6), 'pijesak', 0.01); ljuljaska(*q)
for q in ig['tobogani']: podloga(elipsa(q[0] + 1.2, q[1], 3.2, 2.4), 'pijesak', 0.01); tobogan(*q)
for q in ig['pjescanici']:
    podloga(pravougaonik(q[0] - 1.5, q[1] - 1.5, q[0] + 1.5, q[1] + 1.5), 'pijesak', 0.012)
    rubnjak(pravougaonik(q[0] - 1.6, q[1] - 1.6, q[0] + 1.6, q[1] + 1.6), 0.18, 0.24, '#9a6a42')

# --- živice i vrtovi ispred kuća u nizu ---------------------------------------------------------------
for x0, z0_, x1, z1_ in K['zivice']:
    sir, dub = x1 - x0, z1_ - z0_; br = max(1, int(max(sir, dub) / 1.2))
    for j in range(br):
        t = (j + 0.5) / br
        c = B((x0 + sir * t, (z0_ + z1_) / 2) if sir >= dub else ((x0 + x1) / 2, z0_ + dub * t))
        h = 0.95 + rnd.uniform(-0.12, 0.15)
        m.kutija(c.x, c.y, zt(c.x, c.y), (sir / br + 0.15) if sir >= dub else sir, dub if sir >= dub else (dub / br + 0.15), h, 0.0, boja(rnd.choice(('#4f7a3a', '#5b8643', '#476f36'))))

# --- auta i ulične svjetiljke s okruglim šeširom ------------------------------------------------------
for j, (x, z, ugao) in enumerate(K['auta']):
    c = B((x, z)); auto(m, c, math.radians(ugao), zt(c.x, c.y) + 0.04, AUTA[j % len(AUTA)])
# kosi parking uz ulicu (paralelno s cestom): asfalt, auta okomito prema zgradi
if 'kosi' in K:
    Q = K['kosi']; jug = B(Q['jug']); sj_ = B(Q['sjever']); u_ = (sj_ - jug).normalized(); v_ = Vector((u_.y, -u_.x))
    def okv(t0, t1, s0, s1): return smjer_ccw([jug + u_ * s0 + v_ * t0, jug + u_ * s0 + v_ * t1, jug + u_ * s1 + v_ * t1, jug + u_ * s1 + v_ * t0])
    for t0, t1, s0, s1 in Q['asfalt']: podloga(okv(t0, t1, s0, s1), 'asfalt')
    for t0, t1, s0, s1 in Q.get('beton', []): podloga(okv(t0, t1, s0, s1), 'beton', 0.02)         # pločnik i prilazi uz istočno pročelje
    A = Q['auta']; ang = math.atan2(v_.y, v_.x); j = 0; i = 0
    while A['s0'] + A['korak'] * i <= A['s1']:
        if i not in A.get('preskoci', []):
            c = jug + u_ * (A['s0'] + A['korak'] * i) + v_ * A['t']; auto(m, c, ang, zt(c.x, c.y) + 0.04, AUTA[j % len(AUTA)]); j += 1
        i += 1
proto = D.collections.get('Proto · svjetiljka')
for j, (x, z) in enumerate(K['svjetiljke']):
    c = B((x, z)); e = D.objects.new('Svjetiljka Front %d' % j, None)
    e.instance_type = 'COLLECTION'; e.instance_collection = proto; e.location = (c.x, c.y, zt(c.x, c.y)); col.objects.link(e)

mt.objekat(col, kit.mat_atribut('Front · tlo', 0.92))

# --- gradnja ----------------------------------------------------------------------------------------
for j, osm in enumerate(K['istok']): tip_istok(osm, j)
for j, osm in enumerate(K['rolete']): tip_rolete(osm, j)
T = K['dugi_narandzasti']
tip_trake(T['osm'], boja('#cdccc5'), NARANDZA, KROV_CRVENI, [T['osm']], 0.55, 4.4)
T = K['dugi_bordo']
tip_trake(T['osm'], boja('#e6e3dc'), BORDO, KROV_CRVENI, T['krovovi'], 0.85, 3.9)
tip_obli(K['obli_balkoni'])
tip_lokali(K['s_lokalima'])
for j, osm in enumerate(K['nizovi']): tip_niz(osm, j)
if 'ciglen' in K: tip_ciglen(K['ciglen'])
niz_radnji()
for g in K['garaze']: garaze(*g)
for s in K['supe']: supa(*s)
for s in K['kontejneri']: kontejneri(*s)

m.objekat(col, kit.mat_atribut('Front · boje', 0.8))
log('Front: blokova %d, nizova %d, garažnih redova %d' % (len(K['istok']) + len(K['rolete']) + 4, len(K['nizovi']), len(K['garaze'])))
