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
        w = max(0.9, min(sir, d - 0.25)); unutarnji.append(w)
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
    s = 0.0
    while s <= s_[-1]:
        c, z, _ = tacka(s, 0.0)
        ogr.kutija(c.x, c.y, z, 0.07, 0.07, vis + 0.04, 0.0, zel)
        s += 1.8
    for i in range(len(linija) - 1):
        a, b = linija[i], linija[i + 1]; d = (b - a); L = d.length; ang = math.atan2(d.y, d.x)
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
    # staza ne smije stajati u stablima
    ocisti_zelenilo(lambda p: any((p - q).length < 1.6 for q in linija[::2]))
    log('Prijedorska: šetalište %.0f m, %d tačaka' % (s_[-1], len(linija)))

setaliste()
