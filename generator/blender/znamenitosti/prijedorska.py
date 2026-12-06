# Faza znamenitosti (generator): Prijedorska od kružnog toka kod džamije (cvijet Srebrenice) do malog
# kružnog toka kod Prvomajske. Veći dio ulice crta modul korzo (zgrade po stilu iz konfiguracije), a
# ovaj modul dodaje ono što je u tom prolazu ostalo generičko: šetalište iza velike zelene zgrade prema
# Zdeni (betonske kocke, zelena ograda; linija je ručno ucrtana na satelitu), te detalje uz zgrade po
# Street Viewu i satelitu (konfiguracija prijedorska).
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['prijedorska']; col = kolekcija('Prijedorska')
BETON_TAMNO = boja('#6d6b66'); METAL = boja('#4b4f55')

def u_krugu(P, p, r):
    return any((q - p).length < r for q in P)

def udaljenost_do_poligona(p, P):
    naj = 1e9
    for i in range(len(P)):
        a, b = P[i - 1], P[i]; ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
        naj = min(naj, (a + ab * t - p).length)
    return naj

def zagladi(tacke, razmak=1.0):
    """Catmull-Rom kroz zadane tačke, gusto na 'razmak' metara"""
    out = []
    P = [tacke[0]] + tacke + [tacke[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(1, int((p2 - p1).length / razmak))
        for j in range(n):
            t = j / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(tacke[-1]); return out

def normale(L):
    """lijeva normala (prema istoku kad se ide od sjevera prema jugu) po tačkama polilinije"""
    N = []
    for i in range(len(L)):
        a = L[max(0, i - 1)]; b = L[min(len(L) - 1, i + 1)]
        d = (b - a).normalized(); N.append(Vector((-d.y, d.x)))
    return N

# --- šetalište iza velike zelene zgrade ---------------------------------------------------------------------
def setaliste():
    S = K['setaliste']
    zgrade = [tlocrt(W['tlocrt']) for W in k['zelena']['krila']] + [tlocrt(k['zelena']['toranj']['tlocrt'])]
    linija = zagladi([B(p) for p in S['linija']], 0.8)
    N = normale(linija); sir = S['sirina']
    # širina po tački: do zida zgrade (najviše S.sirina), a ne preko nje
    unutarnji = []
    for p, n in zip(linija, N):
        d = min(udaljenost_do_poligona(p, P) for P in zgrade)
        w = max(0.9, min(S.get('najvise', 9.0), d - 0.05)); unutarnji.append(w)      # staza ide do zidova zgrade
    # visina staze: teren uz zgradu, zaglađen (tlo uz potok je isjeckano)
    zs = [zt(*(p + n * 1.5)) for p, n in zip(linija, N)]
    h = []
    for i in range(len(zs)):
        w = zs[max(0, i - 8):i + 9]; h.append(sorted(w)[len(w) // 2])
    h = [sum(h[max(0, i - 5):i + 6]) / len(h[max(0, i - 5):i + 6]) for i in range(len(h))]
    h = [max(a, 1.2) for a in h]

    rnd = random.Random(11); cik = kit.Mreza('Prijedorska · šetalište'); ogr = kit.Mreza('Prijedorska · ograda')
    boje_k = [boja(c) for c in S['boje_kocke']]; ck = S['kocka']
    # ploče: poprečno na stazi, red za redom po dužini
    s_ = [0.0]
    for a, b in zip(linija, linija[1:]): s_.append(s_[-1] + (b - a).length)
    def na(s):
        s = max(0.0, min(s_[-1] - 1e-6, s))
        for i in range(len(linija) - 1):
            if s_[i] <= s <= s_[i + 1]:
                t = (s - s_[i]) / max(1e-9, s_[i + 1] - s_[i])
                return i, t
        return len(linija) - 2, 1.0
    def tacka(s, q):
        """tačka na stazi: duž s, poprečno q (0 = vanjski rub uz ogradu, raste prema zgradi)"""
        i, t = na(s)
        c = linija[i] * (1 - t) + linija[i + 1] * t; n = (N[i] * (1 - t) + N[i + 1] * t).normalized()
        w = unutarnji[i] * (1 - t) + unutarnji[i + 1] * t
        return c + n * (q * w), h[i] * (1 - t) + h[i + 1] * t, w
    # tamna podloga ispod kocki (fuge) i bočni ivičnjak
    for i in range(len(linija) - 1):
        a, b = linija[i], linija[i + 1]
        q = [a, b, b + N[i + 1] * unutarnji[i + 1], a + N[i] * unutarnji[i]]
        cik.poly([(v.x, v.y, h[j] + 0.03) for v, j in zip(q, (i, i + 1, i + 1, i))][::-1], BETON_TAMNO)
        cik.poly([(a.x, a.y, h[i] + 0.04), (b.x, b.y, h[i + 1] + 0.04), (b.x, b.y, h[i + 1] - 0.35), (a.x, a.y, h[i] - 0.35)][::-1], BETON_TAMNO)
    s = 0.0
    while s < s_[-1] - 0.05:
        c0, z0_, w0 = tacka(s + ck / 2, 0.5)
        nc = max(1, int(round(w0 / ck))); cw = w0 / nc
        i, t = na(s + ck / 2); d = (linija[i + 1] - linija[i]).normalized(); ang = math.atan2(d.y, d.x)
        for j in range(nc):
            c, z, w = tacka(s + ck / 2, (j + 0.5) / nc)
            cik.kutija(c.x, c.y, z + 0.03, ck - 0.03, cw - 0.03, 0.06, ang, rnd.choice(boje_k), dno=False)
        s += ck
    # zelena ograda uz rijeku (vanjski rub): stubovi, gornja i srednja šina, šipke
    zel = boja(S['ograda']); vis = S['visina_ograde']
    kraj_ograde = s_[-1] - S.get('bez_ograde_na_kraju', 0.0)
    s = 0.0
    while s <= kraj_ograde:
        c, z, _ = tacka(s, 0.0)
        ogr.kutija(c.x, c.y, z, 0.07, 0.07, vis + 0.04, 0.0, zel)
        s += 1.8
    for i in range(len(linija) - 1):
        a, b = linija[i], linija[i + 1]; d = (b - a); L = d.length; ang = math.atan2(d.y, d.x)
        if s_[i] > kraj_ograde: break
        for zz, deb in ((vis, 0.07), (vis * 0.5, 0.04), (0.12, 0.04)):
            c = (a + b) / 2; zc = (h[i] + h[i + 1]) / 2
            ogr.kutija(c.x, c.y, zc + zz - deb / 2, L + 0.03, deb, deb, ang, zel)
        k_ = max(1, int(L / 0.18))
        for j in range(k_):
            c = a + d * ((j + 0.5) / k_); zc = h[i] + (h[i + 1] - h[i]) * (j + 0.5) / k_
            ogr.kutija(c.x, c.y, zc + 0.1, 0.02, 0.02, vis - 0.12, ang, zel)
    # potporni zid kad je teren s rijeke strane niži od staze
    zid = kit.Mreza('Prijedorska · potporni zid')
    for i in range(len(linija) - 1):
        a, b = linija[i], linija[i + 1]
        def dno(p, n, hh): return min(hh - 0.3, min(zt(*(p - n * d)) for d in (0.0, 0.8, 1.6, 2.4))) - 0.35
        ta = dno(a, N[i], h[i]); tb = dno(b, N[i + 1], h[i + 1])
        if ta < h[i] - 0.4 or tb < h[i + 1] - 0.4:
            zid.poly([(a.x, a.y, h[i] + 0.03), (b.x, b.y, h[i + 1] + 0.03), (b.x, b.y, tb), (a.x, a.y, ta)], boja('#a7a59f'))
    mat = kit.mat_atribut('Prijedorska · šetalište', 0.85)
    cik.objekat(col, mat); zid.objekat(col, mat); ogr.objekat(col, kit.mat_atribut('Prijedorska · ograda', 0.5))
    # stepenice na jugozapadnom uglu zgrade: silaze s kote staze do ceste Braće Muhić
    for st in S.get('stepenice', []):
        a, b = B(st['od']), B(st['do']); d = (b - a); L = d.length; u = d.normalized(); ang = math.atan2(u.y, u.x)
        ztop = h[-1] + 0.03; zbot = zt(b.x, b.y); n = max(3, int(math.ceil((ztop - zbot) / 0.17))); tread = L / n
        beton = boja('#aeaca5'); bs = kit.Mreza('Prijedorska · stepenice')
        for i in range(n):
            c = a + u * (tread * (i + 0.5)); zi = ztop - 0.17 * i
            bs.kutija(c.x, c.y, zbot - 0.3, tread + 0.02, st['sirina'], zi - zbot + 0.3 - 0.17, ang, beton)
            bs.kutija(c.x, c.y, zi - 0.17, tread + 0.02, st['sirina'], 0.17, ang, boja('#b9b7b0'))
        nrm = Vector((-u.y, u.x))
        for side in (-1, 1):
            q0 = a + nrm * (side * st['sirina'] / 2); q1 = b + nrm * (side * st['sirina'] / 2)
            for t in range(0, int(L / 1.5) + 2):
                q = q0 + (q1 - q0) * min(1.0, t * 1.5 / L); zq = ztop - (ztop - zbot) * min(1.0, t * 1.5 / L)
                bs.kutija(q.x, q.y, zq, 0.06, 0.06, 1.0, ang, zel)
            for dz in (1.0, 0.5):
                greda(bs, (q0.x, q0.y, ztop + dz), (q1.x, q1.y, zbot + dz), 0.05, zel)
        bs.objekat(col, kit.mat_atribut('Prijedorska · stepenice', 0.85))
    # staza ne smije stajati u stablima
    ocisti_zelenilo(lambda p: any((p - q).length < 1.6 for q in linija[::2]))
    log('Prijedorska: šetalište %.0f m, %d tačaka' % (s_[-1], len(linija)))

setaliste()

# --- trotoar uz istočnu fasadu zelene zgrade (UniCredit): spaja trotoar mosta i šetalište -----------------------
def trotoar_zgrade():
    T = K.get('trotoar_zgrade')
    if not T: return
    zgrade = [tlocrt(W['tlocrt']) for W in k['zelena']['krila']] + [tlocrt(k['zelena']['toranj']['tlocrt'])]
    linija = zagladi([B(p) for p in T['linija']], 0.9)
    N = []
    for p, n in zip(linija, normale(linija)):
        d0 = min(udaljenost_do_poligona(p, P) for P in zgrade)
        d1 = min(udaljenost_do_poligona(p + n * 1.0, P) for P in zgrade)
        N.append(n if d1 >= d0 else -n)               # normala uvijek od zgrade prema cesti
    w = T['sirina']; vis = T.get('visina', 0.14)
    sl = kit.Mreza('Prijedorska · trotoar uz zgradu'); rnd = random.Random(5)
    sive = [boja(c) for c in ('#b4b1aa', '#a9a6a0', '#bbb8b1')]; ivica = boja('#c9c6bf')
    for i in range(len(linija) - 1):
        a, b = linija[i], linija[i + 1]
        q = [a, b, b + N[i + 1] * w, a + N[i] * w]
        sl.poly([(v.x, v.y, zt(v.x, v.y) + vis) for v in q][::-1], rnd.choice(sive))
        # ivičnjak prema cesti
        c0 = a + N[i] * w; c1 = b + N[i + 1] * w
        sl.poly([(c0.x, c0.y, zt(c0.x, c0.y) + vis), (c1.x, c1.y, zt(c1.x, c1.y) + vis),
                 (c1.x, c1.y, zt(c1.x, c1.y) - 0.02), (c0.x, c0.y, zt(c0.x, c0.y) - 0.02)][::-1], ivica)
    sl.objekat(col, kit.mat_atribut('Prijedorska · trotoar uz zgradu', 0.9))
    log('Prijedorska: trotoar uz zgradu %d tačaka' % len(linija))

trotoar_zgrade()

# --- ulična oprema uz Prijedorsku (Street View, avgust 2024): žive ograde, kameni cvjetnjaci, crne ograde, klupe,
# kante, crni stalci, bijele stolice pod tamnim tendama, sive kocke parkinga, ograđene prazne parcele ----------
osa = [B(p) for p in k['korzo']['osa']]
S_ = [0.0]
for a, b in zip(osa, osa[1:]): S_.append(S_[-1] + (b - a).length)

def na_osi(s):
    s = max(0.0, min(S_[-1] - 0.01, s))
    for i in range(len(osa) - 1):
        if S_[i] <= s <= S_[i + 1]:
            d = (osa[i + 1] - osa[i]).normalized(); return osa[i] + d * (s - S_[i]), d
    return osa[-1], (osa[-1] - osa[-2]).normalized()

def tacka_ulice(s, v):
    """Blender tačka i smjer ulice: s duž ose Korza (m od kružnog toka), v bočno (+ prema jugozapadnoj strani, - prema sjeveroistočnoj)"""
    p, d = na_osi(s); return p + Vector((-d.y, d.x)) * v, math.atan2(d.y, d.x)

OP = kit.Mreza('Prijedorska · oprema'); PL = kit.Mreza('Prijedorska · plohe')
ZIVICA = boja('#3f6f2e'); ZIVICA2 = boja('#55802f'); KAMEN = boja('#a59f92'); KAMEN2 = boja('#8f897d'); ZEMLJA = boja('#6b5a45')
CRNO = boja('#26282b'); SIVO_ = boja('#9c9a94'); BIJELO_ = boja('#e8e6e0'); KANTA = boja('#3d4a44'); SUHO = boja('#9a8f58')

def na_tlu(p): return zt(p.x, p.y)

def zivica(e):
    s0, s1 = e['s']; v = e['v']; sir = e.get('sirina', 0.9); vis = e.get('visina', 0.85); rnd_ = random.Random(int(s0 * 7))
    s = s0
    while s < s1:
        L = min(1.1, s1 - s); p, ang = tacka_ulice(s + L / 2, v); z = na_tlu(p) + 0.2
        OP.kutija(p.x, p.y, z, L + 0.05, sir, vis * rnd_.uniform(0.85, 1.05), ang, ZIVICA if rnd_.random() < 0.6 else ZIVICA2)
        s += L
    p, ang = tacka_ulice((s0 + s1) / 2, v); z = na_tlu(p) + 0.2
    if e.get('rub', True):          # betonski ivičnjak oko žive ograde
        for dv in (-sir / 2 - 0.08, sir / 2 + 0.08):
            q, _ = tacka_ulice((s0 + s1) / 2, v + dv); OP.kutija(q.x, q.y, z - 0.02, s1 - s0, 0.1, 0.12, ang, boja('#cfcdc5'))

def kameni_zid(e):
    """niski kameni cvjetnjak ili klupa od kamena: šetnjom po dužini, zemlja i trava gore"""
    s0, s1 = e['s']; v = e['v']; sir = e.get('sirina', 0.7); vis = e.get('visina', 0.55)
    p, ang = tacka_ulice((s0 + s1) / 2, v); z = na_tlu(p) + 0.2; L = s1 - s0
    OP.kutija(p.x, p.y, z, L, sir, vis, ang, KAMEN)
    for i in range(int(L / 0.9)):                         # sugestija pločastog kamena: tamnije fuge
        q, _ = tacka_ulice(s0 + 0.45 + i * 0.9, v); OP.kutija(q.x, q.y, z + 0.18, 0.03, sir + 0.02, 0.03, ang, KAMEN2)
        OP.kutija(q.x, q.y, z + 0.38, 0.03, sir + 0.02, 0.03, ang, KAMEN2)
    if e.get('trava', True): OP.kutija(p.x, p.y, z + vis, L - 0.1, sir - 0.12, 0.06, ang, ZIVICA2)

def ograda_crna(e):
    """metalna ograda s uspravnim šipkama između stubova: tačke [x, z]"""
    P = [B(t) for t in e['tacke']]; vis = e.get('visina', 1.1); rgb = boja(e.get('boja', '#2c2e31'))
    for a, b in zip(P, P[1:]):
        d = b - a; L = d.length; ang = math.atan2(d.y, d.x); n = max(1, int(L / 0.14)); za = na_tlu(a)
        for j in range(n + 1):
            q = a + d * (j / n); OP.kutija(q.x, q.y, na_tlu(q), 0.03, 0.03, vis - 0.05, ang, rgb)
        zc = na_tlu((a + b) / 2) + 0.02
        for zz in (vis - 0.06, 0.12):
            c = (a + b) / 2; OP.kutija(c.x, c.y, zc + zz, L, 0.05, 0.05, ang, rgb)
        for j in range(int(L / 2.5) + 2):
            q = a + d * min(1.0, j * 2.5 / L); OP.kutija(q.x, q.y, na_tlu(q), 0.09, 0.09, vis + 0.08, ang, rgb)
    if e.get('podnozje'):
        for a, b in zip(P, P[1:]):
            c = (a + b) / 2; OP.kutija(c.x, c.y, na_tlu(c), (b - a).length, 0.12, 0.28, math.atan2((b - a).y, (b - a).x), boja('#a9a69e'))

def bolardi(e):
    """crni metalni stalci s okruglom pločom (uz terase i uz ivicu pločnika)"""
    for s in e['s']:
        p, ang = tacka_ulice(s, e['v']); z = na_tlu(p) + 0.2
        OP.kutija(p.x, p.y, z, 0.1, 0.1, 1.0, ang, CRNO); OP.kutija(p.x, p.y, z + 1.0, 0.38, 0.38, 0.05, ang, CRNO)

def kanta(e):
    for s in e['s']:
        p, ang = tacka_ulice(s, e['v']); z = na_tlu(p) + 0.2
        OP.kutija(p.x, p.y, z, 0.42, 0.42, 0.85, ang, KANTA); OP.kutija(p.x, p.y, z + 0.85, 0.46, 0.46, 0.06, ang, CRNO)

def klupa(e):
    for s in e['s']:
        p, ang = tacka_ulice(s, e['v']); z = na_tlu(p) + 0.2; sm = 1 if e['v'] > 0 else -1
        a_ = ang + (math.pi if sm < 0 else 0)
        OP.kutija(p.x, p.y, z + 0.42, 1.7, 0.45, 0.06, ang, boja('#7b5a3a'))
        q, _ = tacka_ulice(s, e['v'] + 0.22 * sm); OP.kutija(q.x, q.y, z + 0.6, 1.7, 0.05, 0.4, ang, boja('#7b5a3a'))
        for ds in (-0.7, 0.7):
            q, _ = tacka_ulice(s + ds, e['v']); OP.kutija(q.x, q.y, z, 0.08, 0.4, 0.45, ang, METAL)

def bijele_stolice(e):
    """bašta: bijele plastične stolice i stolovi pod tamnom tendom na stubovima (kafić u prizemlju)"""
    s0, s1 = e['s']; v0, v1 = e['v']; rnd_ = random.Random(int(s0 * 3 + v0))
    tenda = boja(e.get('tenda', '#34363a')); h = e.get('h', 2.6)
    pa, ang = tacka_ulice(s0, v0); pb, _ = tacka_ulice(s1, v0); pc, _ = tacka_ulice(s1, v1); pd, _ = tacka_ulice(s0, v1)
    z = zt(*((pa + pc) / 2)) + 0.2
    krov = [(q.x, q.y, z + h) for q in (pa, pb, pc, pd)]; krov2 = [(q.x, q.y, z + h - 0.35) for q in (pa, pb, pc, pd)]
    OP.poly(krov, tenda); OP.poly(krov[::-1], tenda)
    for q in (pa, pb, pc, pd): OP.kutija(q.x, q.y, z, 0.07, 0.07, h, ang, METAL)
    s = s0 + 1.0
    while s < s1 - 0.6:
        v = v0 + (v1 - v0) * 0.5
        c, _ = tacka_ulice(s, v); OP.kutija(c.x, c.y, z, 0.7, 0.7, 0.72, ang, boja('#2d2d30'))
        for ds, dv in ((0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6)):
            q, _ = tacka_ulice(s + ds, v + dv); OP.kutija(q.x, q.y, z, 0.42, 0.42, 0.45, ang, BIJELO_)
            OP.kutija(q.x, q.y, z + 0.45, 0.42, 0.06, 0.38, ang, BIJELO_)
        s += 2.2

def parking_sivi(e):
    """parkirna mjesta od sivih betonskih kocki (uz pločnik od crvene opeke), s bijelim linijama"""
    s0, s1 = e['s']; v0, v1 = e['v']; p, ang = tacka_ulice((s0 + s1) / 2, (v0 + v1) / 2)
    L = s1 - s0; sir = abs(v1 - v0)
    cell = 0.45
    rnd_ = random.Random(int(s0)); nl = int(L / cell); nw = int(sir / cell)
    for i in range(nl):
        for j in range(nw):
            q, _ = tacka_ulice(s0 + (i + 0.5) * cell, min(v0, v1) + (j + 0.5) * cell)
            zq = zt(q.x, q.y) + 0.205; r = rnd_.choice((0.58, 0.62, 0.55))
            PL.kutija(q.x, q.y, zq, cell - 0.03, cell - 0.03, 0.01, ang, (r * 0.66, r * 0.65, r * 0.62))
    for i in range(int(L / 2.5) + 1):
        a_, _ = tacka_ulice(s0 + i * 2.5, min(v0, v1)); b_, _ = tacka_ulice(s0 + i * 2.5, max(v0, v1))
        c = (a_ + b_) / 2; PL.kutija(c.x, c.y, zt(c.x, c.y) + 0.215, 0.08, sir, 0.004, ang, BIJELO_)

def prazna_parcela(e):
    """prazna parcela uz ulicu: suha trava i korov u unutrašnjosti poligona [x, z], zelena auto kao u Street Viewu"""
    P = [B(t) for t in e['tacke']]; rnd_ = random.Random(5)
    xs = [p.x for p in P]; ys = [p.y for p in P]
    for _ in range(int(abs(sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P)))) / 2 * 0.55)):
        q = Vector((rnd_.uniform(min(xs), max(xs)), rnd_.uniform(min(ys), max(ys))))
        if unutra(P, q):
            OP.kutija(q.x, q.y, zt(q.x, q.y), rnd_.uniform(0.25, 0.6), rnd_.uniform(0.25, 0.6), rnd_.uniform(0.25, 0.75), rnd_.random() * 3, SUHO if rnd_.random() < 0.55 else ZIVICA2)

def betonski_cvjetnjak(e):
    """uzdignuta betonska leja uz polilinije [x, z]: siva ploča s trakama, gore žbunje i suha trava"""
    P = [B(t) for t in e['tacke']]; vis = e.get('visina', 0.55); sir = e.get('sirina', 1.1); rnd_ = random.Random(len(P) * 13)
    beton = boja('#a9a79f')
    for a, b in zip(P, P[1:]):
        d = b - a; L = d.length; ang = math.atan2(d.y, d.x); c = (a + b) / 2
        zs = [zt(*(a + d * (i / 4))) for i in range(5)]; zlo = min(zs) - 0.4; z = max(zs) - 0.2       # leja stoji na kosini
        OP.kutija(c.x, c.y, zlo, L, sir, z + vis - zlo, ang, beton)
        OP.kutija(c.x, c.y, z + vis - 0.07, L + 0.04, sir + 0.08, 0.07, ang, boja('#c4c2ba'))
        OP.kutija(c.x, c.y, z + vis, L - 0.1, sir - 0.2, 0.08, ang, ZEMLJA)
        for j in range(int(L / 0.9)):
            q = a + d * ((j + rnd_.random()) / max(1, int(L / 0.9))); zz = z + vis + 0.05
            h = rnd_.uniform(0.3, 0.75); w = rnd_.uniform(0.35, 0.7)
            OP.kutija(q.x, q.y, zz, w, w, h, rnd_.random() * 3, rnd_.choice((ZIVICA, ZIVICA2, SUHO, boja('#5a7a3a'), boja('#b08a4a'))))

def stolice(e):
    """nekoliko stolica ispred lokala: [x, z, boja]"""
    for x, z_, rgb in e['stolice']:
        c = B((x, z_)); zc = zt(c.x, c.y); ang = math.radians(e.get('ugao', 0))
        OP.kutija(c.x, c.y, zc + 0.42, 0.42, 0.42, 0.05, ang, boja(rgb)); OP.kutija(c.x, c.y, zc, 0.05, 0.05, 0.42, ang, METAL)
        OP.kutija(c.x - 0.2 * math.cos(ang), c.y - 0.2 * math.sin(ang), zc + 0.45, 0.05, 0.42, 0.4, ang, boja(rgb))

VRSTE = {'betonski_cvjetnjak': betonski_cvjetnjak, 'stolice': stolice, 'zivica': zivica, 'kameni_zid': kameni_zid, 'ograda_crna': ograda_crna, 'bolardi': bolardi, 'kanta': kanta, 'klupa': klupa,
         'bijele_stolice': bijele_stolice, 'parking_sivi': parking_sivi, 'prazna_parcela': prazna_parcela}
for e in K.get('oprema', []): VRSTE[e['vrsta']](e)
OP.objekat(col, kit.mat_atribut('Prijedorska · oprema', 0.7)); PL.objekat(col, kit.mat_atribut('Prijedorska · plohe', 0.9))
log('Prijedorska: oprema %d stavki' % len(K.get('oprema', [])))
