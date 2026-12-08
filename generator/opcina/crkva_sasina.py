"""Katolička crkva Rođenja Blažene Djevice Marije u Sasini, sa župnim dvorištem i grobljem.

Po fotografijama sa sasina.info i Google satelitu: bijela crkva s oker vijencima, zvonik sa satom i tamnom
šiljastom kapom na pročelju, drveni trijem s crvenim crijepom, sjenica, župni dom, parking, ograda i groblje.
Procjena su mjere, apsida i strane župnog doma koje se na snimcima ne vide.
"""
import math, os, random, sys
import numpy as np
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
sys.path.insert(0, OVDJE)
from dzamija_kit import Dzamija, boja, DRVO, KAMEN
from dzamije_sela import lok, ploce, ograda

CENTAR = lok(44.798837, 16.738469)          # sredina lađe
OSA = 60.0                                  # od ulaza prema oltaru (kompas)
GROBLJE_OKO = lok(44.79882, 16.73751)
GROBLJE = [(CENTAR[0] + a, CENTAR[1] + b) for a, b in ((-58, 7), (-87, 23), (-95, 8), (-66, -7))]
# krugovi bez generičkih kuća i drveća
ZONE = [(CENTAR[0], CENTAR[1], 24.0), (CENTAR[0] - 24, CENTAR[1] + 10, 18.0), (CENTAR[0] - 36, CENTAR[1] - 1, 18.0),
        (GROBLJE_OKO[0], GROBLJE_OKO[1], 17.0),
        (CENTAR[0] + 2, CENTAR[1] + 20, 15.0), (CENTAR[0] + 21, CENTAR[1] - 8, 15.0), (CENTAR[0] - 14, CENTAR[1] + 30, 11.0)]
# svijetli krug koji slika tla ima oko OSM oznake bogomolje: tu je u stvarnosti trava
KRUG_TLA = (CENTAR[0] - 0.4, CENTAR[1] - 1.0, 14.5)
UZORAK = (-26.0, -24.0)                    # pomak do livade s koje se trava prepisuje

BIJELA = boja('#efede6'); OKER = boja('#c8a35c'); VIJENAC = boja('#4c3b34'); KROV = boja('#7d5549')
KAPA = boja('#33363c'); OKVIR = boja('#b98a45'); STAKLO = boja('#5a4332'); CRIJEP = boja('#a9462f')
CRIJEP_T = boja('#7e3426'); PLOCE = boja('#a9a59c'); SLJUNAK = boja('#bdb6a8'); SOKL = boja('#8d877c')
STEPENICE = boja('#8e4a3c'); LIM = boja('#6f757c'); GRANIT = boja('#3d3f44'); MERMER = boja('#d8d6cf')
ZELENILO = boja('#2f5a2e')


def zauzeto(x, z):
    return any(math.hypot(x - a, z - b) < r for a, b, r in ZONE)


def sredi(bogomolje):
    """OSM oznaka crkve bi nacrtala generičku crkvu preko naše"""
    return [b for b in bogomolje if math.hypot(b['x'] - CENTAR[0], b['z'] - CENTAR[1]) > 60]


def bez_groblja(groblja):
    """katoličko groblje crta ovaj modul, s krstovima umjesto nišana"""
    return [p for p in groblja if math.hypot(sum(a for a, _ in p) / len(p) - GROBLJE_OKO[0],
                                             sum(b for _, b in p) / len(p) - GROBLJE_OKO[1]) > 30]


def zatravi(rgb, TLO, x0, z0, P, kol0, red0):
    """u isječku slike tla (od kolone kol0 i reda red0) prepiše svijetli krug travom s livade"""
    cx, cz, r = KRUG_TLA
    visina, sirina = rgb.shape[:2]
    j = np.arange(kol0, kol0 + sirina); i = np.arange(red0, red0 + visina)
    d2 = (x0 + (j + 0.5) * P - cx) ** 2 + (z0 + (i[:, None] + 0.5) * P - cz) ** 2
    ii, jj = np.nonzero(d2 < r * r)
    if not len(ii): return rgb
    rgb = np.array(rgb)
    rgb[ii, jj] = TLO[i[ii] + int(round(UZORAK[1] / P)), j[jj] + int(round(UZORAK[0] / P))]
    return rgb


def tlo(d, h_at, u, v):
    p = d.p(u, v, 0)
    return h_at(p[0], -p[1])


def krst(d, u, v, h, vis, rgb=KAPA, debljina=0.1):
    """krst okrenut pročelju: poprečna prečka ide po širini crkve"""
    d.kvadar(u, v, h, debljina, debljina, vis, rgb)
    d.kvadar(u, v, h + vis * 0.62, debljina, vis * 0.6, debljina, rgb)


def dvovodni(d, u0, u1, cv, pola, h, uspon, rgb, rub=VIJENAC):
    """krov sa sljemenom po osi u"""
    for s in (-1, 1):
        d.poly([(u0, cv + s * pola, h), (u1, cv + s * pola, h), (u1, cv, h + uspon), (u0, cv, h + uspon)][::s * -1], rgb)
        d.kvadar((u0 + u1) / 2, cv + s * pola, h - 0.18, u1 - u0, 0.14, 0.2, rub)
    d.kvadar((u0 + u1) / 2, cv, h + uspon - 0.05, u1 - u0, 0.22, 0.14, rub)


def crkva(d):
    A, B, H = 8.0, 5.2, 7.0                                     # pola dužine, pola širine, visina zida
    # lađa
    d.tijelo(A, B, -1.4, 0.9, SOKL)
    d.tijelo(A, B, 0.9, H, BIJELA)
    for strana in ('lijevo', 'desno'):
        f = d.lice(strana, A, B)
        f.ploha(-A, A, 2.35, 2.55, VIJENAC, 0.04)
        f.blok(0.0, H - 0.45, 2 * A, 0.18, 0.28, OKER)
        for s in (-5.4, -1.8, 1.8, 5.4):
            f.prozor(s, 2.9, 0.9, 2.5, OKVIR, STAKLO, rub=0.14)
        for s in (-A + 0.2, A - 0.2):                           # tamni oluci na uglovima
            f.blok(s, 0.0, 0.18, 0.16, H, VIJENAC)
    dvovodni(d, -A + 0.35, A + 0.2, 0.0, B + 0.4, H, 2.9, KROV)
    d.poly([(A, -B, H), (A, B, H), (A, 0, H + 2.75)], BIJELA)    # zadnji zabat
    krst(d, A, 0.0, H + 2.8, 1.1)

    # apsida: zaobljena, niža od lađe
    R = 3.7; n = 7
    luk = [(A + math.sin(math.pi * i / n) * R * 0.9, -math.cos(math.pi * i / n) * R) for i in range(n + 1)]
    for i in range(n):
        (au, av), (bu, bv) = luk[i], luk[i + 1]
        d.poly([(au, av, -1.4), (bu, bv, -1.4), (bu, bv, 0.9), (au, av, 0.9)], SOKL)
        d.poly([(au, av, 0.9), (bu, bv, 0.9), (bu, bv, 5.8), (au, av, 5.8)], BIJELA)
        d.poly([(au * 1.0, av * 1.08, 5.7), (bu * 1.0, bv * 1.08, 5.7), (A, 0, 8.4)], KROV)
        if i in (1, 5):                                          # dva lučna prozora oltara
            mu, mv = (au + bu) / 2, (av + bv) / 2
            nu, nv = bv - av, au - bu; L = math.hypot(nu, nv); nu, nv = nu / L, nv / L
            for pola, h0, h1, rgb, van in ((0.55, 2.7, 4.7, OKVIR, 0.04), (0.4, 2.85, 4.6, STAKLO, 0.07)):
                d.poly([(mu + nu * van + nv * s, mv + nv * van - nu * s, h) for s, h in
                        ((-pola, h0), (pola, h0), (pola, h1), (pola * 0.7, h1 + pola * 0.7), (0, h1 + pola),
                         (-pola * 0.7, h1 + pola * 0.7), (-pola, h1))], rgb)

    # pročelje: zabat s kosim vijencima uz zvonik
    f = d.lice('ulaz', A, B)
    for s in (-1, 1):
        d.poly([(-A - 0.02, s * B, H), (-A - 0.02, s * 1.9, H), (-A - 0.02, s * 1.9, 9.5), (-A - 0.02, s * B, 7.45)], BIJELA)
        d.poly([(-A + 0.35, s * B, H), (-A + 0.35, s * 1.9, H), (-A + 0.35, s * 1.9, 9.5), (-A + 0.35, s * B, 7.45)], BIJELA)
        d.poly([(-A - 0.2, s * (B + 0.15), 7.4), (-A - 0.2, s * 1.9, 9.5), (-A - 0.2, s * 1.9, 9.8), (-A - 0.2, s * (B + 0.15), 7.7)], OKER)
        d.poly([(-A - 0.2, s * (B + 0.15), 7.7), (-A - 0.2, s * 1.9, 9.8), (-A + 0.4, s * 1.9, 9.8), (-A + 0.4, s * (B + 0.15), 7.7)], VIJENAC)
        d.kvadar(-A + 0.1, s * (B - 0.25), 7.5, 0.55, 0.55, 0.45, BIJELA)
        krst(d, -A + 0.1, s * (B - 0.25), 7.95, 0.85)
        d.kvadar(-A - 0.05, s * (B - 0.7), 6.55, 0.3, 1.45, 0.28, OKER)
    for s in (-3.55, 3.55):
        f.prozor(s, 5.0, 0.85, 1.25, OKVIR, STAKLO, rub=0.16)
        f.prozor(s, 2.75, 0.95, 1.35, OKVIR, STAKLO, rub=0.16)
        f.blok(s, 2.2, 2.9, 0.14, 0.22, VIJENAC)

    # zvonik: blago izbačen iz pročelja, tri vijenca, sat, prozori i šiljasta kapa
    cu, p = -A + 1.35, 1.9
    d.tijelo(p, p, -1.4, 0.9, SOKL, cu)
    d.tijelo(p, p, 0.9, 18.0, BIJELA, cu)
    for h in (11.2, 14.4):
        d.vijenac(p, p, h, 0.18, VIJENAC, 0.22, cu)
        d.vijenac(p, p, h - 0.2, 0.2, OKER, 0.1, cu)
    d.vijenac(p, p, 17.85, 0.25, VIJENAC, 0.28, cu)
    lica = [d.lice(s, p, p, cu) for s in ('ulaz', 'iza', 'lijevo', 'desno')]
    for i, f in enumerate(lica):
        for s in (-0.7, 0.7):
            f.prozor(s, 15.2, 0.65, 1.55, OKVIR, STAKLO, rub=0.14)
        f.prozor(0.0, 12.0, 0.7, 1.45, OKVIR, STAKLO, rub=0.14)
        if i != 1:                                               # sat na tri strane koje se vide
            for r, rgb, van in ((0.85, VIJENAC, 0.04), (0.72, BIJELA, 0.07)):
                f.dz.poly([f.tacka(math.cos(j * math.tau / 16) * r, 9.9 + math.sin(j * math.tau / 16) * r, van) for j in range(16)], rgb)
            f.ploha(-0.045, 0.045, 9.9, 10.45, VIJENAC, 0.1)
            f.ploha(-0.36, 0.0, 9.86, 9.94, VIJENAC, 0.1)
    kapa = [(cu - 2.15, -2.15), (cu + 2.15, -2.15), (cu + 2.15, 2.15), (cu - 2.15, 2.15)]
    sred = [(cu - 1.5, -1.5), (cu + 1.5, -1.5), (cu + 1.5, 1.5), (cu - 1.5, 1.5)]
    for i in range(4):
        (au, av), (bu, bv) = kapa[i], kapa[(i + 1) % 4]
        (eu, ev), (gu, gv) = sred[i], sred[(i + 1) % 4]
        d.poly([(au, av, 18.1), (bu, bv, 18.1), (gu, gv, 19.0), (eu, ev, 19.0)], KAPA)
        d.poly([(eu, ev, 19.0), (gu, gv, 19.0), (cu, 0, 23.6)], KAPA)
    d.kvadar(cu, 0, 23.4, 0.3, 0.3, 0.4, KAPA)
    krst(d, cu, 0.0, 23.7, 1.7, KAPA, 0.14)

    # srednji lučni prozor iznad trijema i lučna vrata
    f = d.lice('ulaz', p, p, cu)
    f.prozor(0.0, 5.6, 1.6, 0.75, OKVIR, STAKLO, rub=0.18)
    f.blok(0.0, 5.2, 3.9, 0.14, 0.2, VIJENAC)
    f.prozor(0.0, 0.9, 1.7, 2.15, OKVIR, DRVO, rub=0.2)
    d.lice('ulaz', A, B).blok(-3.55, 1.15, 1.9, 0.08, 0.95, KAMEN)    # spomen ploča desno od vrata


def trijem(d):
    """drveni trijem pred ulazom: stubovi, grede, dvovodni krov od crijepa, natpis i stepenice"""
    zid = -8.55; kraj = -12.4; pola = 2.7
    for i in range(5):
        d.kvadar(zid - 0.5 - i * 0.34 - (1.9 if i else 0) / 2, 0.0, -0.3, (1.9 if i == 0 else 0.36), 4.2 + i * 0.1, 1.2 - i * 0.18, STEPENICE)
    for v in (-pola + 0.25, pola - 0.25):
        for u in (kraj + 0.35, -10.5, zid - 0.1):
            d.kvadar(u, v, -0.2, 0.22, 0.22, 3.7, DRVO)
        d.kvadar((zid + kraj) / 2, v, 3.45, zid - kraj, 0.2, 0.22, DRVO)
    d.kvadar(kraj + 0.35, 0.0, 3.45, 0.2, 2 * pola - 0.3, 0.22, DRVO)
    d.kvadar(kraj + 0.35, 0.0, 3.65, 0.16, 0.16, 1.35, DRVO)
    dvovodni(d, kraj - 0.3, zid + 0.1, 0.0, pola + 0.3, 3.55, 1.65, CRIJEP, DRVO)
    d.kvadar(kraj + 0.15, 0.0, 3.0, 0.08, 3.9, 0.62, BIJELA)          # "Otvorite vrata Kristu"
    for h, sir in ((3.38, 3.1), (3.13, 2.5)):
        d.kvadar(kraj + 0.1, 0.0, h, 0.02, sir, 0.1, VIJENAC)


def sjenica(d, h_at, u, v):
    z = tlo(d, h_at, u, v) - d.z0
    ug = [(u + 2.5 * math.cos(i * math.tau / 6), v + 2.5 * math.sin(i * math.tau / 6)) for i in range(6)]
    for i in range(6):
        au, av = ug[i]; bu, bv = ug[(i + 1) % 6]
        d.kvadar(u + (au - u) * 0.82, v + (av - v) * 0.82, z - 0.3, 0.16, 0.16, 2.8, DRVO)
        d.poly([(au, av, z + 2.4), (bu, bv, z + 2.4), (u, v, z + 3.9)], CRIJEP if i % 2 else CRIJEP_T)
    d.kvadar(u, v, z + 3.7, 0.9, 0.9, 0.35, CRIJEP_T)
    d.kvadar(u, v, z - 0.2, 1.2, 1.2, 1.0, DRVO)


def zupni_dom(d, h_at):
    """velika kuća zapadno od crkve: dva sprata, crveni crijep, dogradnja s limenim krovom"""
    cu, cv, a, b = -30.0, 19.0, 11.5, 5.8
    z = min(tlo(d, h_at, cu + s * a, cv + t * b) for s in (-1, 1) for t in (-1, 1)) - d.z0
    d.tijelo(a, b, z - 1.0, z + 0.7, SOKL, cu, cv)
    d.tijelo(a, b, z + 0.7, z + 6.0, boja('#e8e2d4'), cu, cv)
    for strana in ('ulaz', 'iza', 'lijevo', 'desno'):
        f = d.lice(strana, a, b, cu, cv); n = max(2, int(f.sirina // 3.2))
        for i in range(n):
            s = (i - (n - 1) / 2) * (f.sirina - 2.0) / n
            f.prozor(s, z + 1.5, 1.0, 1.35, DRVO, boja('#46596b'), luk=False)
            f.prozor(s, z + 3.9, 1.0, 1.25, DRVO, boja('#46596b'), luk=False)
    d.lice('desno', a, b, cu, cv).vrata(1.2, 1.3, 2.4, DRVO, BIJELA, False)
    dvovodni(d, cu - a - 0.5, cu + a + 0.5, cv, b + 0.6, z + 6.0, 3.1, CRIJEP)
    for s in (-1, 1):
        d.poly([(cu + s * a, cv - b, z + 6.0), (cu + s * a, cv + b, z + 6.0), (cu + s * a, cv, z + 8.9)][::s], boja('#e8e2d4'))
    for u, v in ((cu - 5.0, cv + 1.8), (cu + 4.0, cv - 1.8)):
        d.kvadar(u, v, z + 7.4, 0.6, 0.6, 2.0, boja('#a4533c'))
    d.tijelo(2.2, 4.2, z - 0.8, z + 3.1, boja('#e8e2d4'), cu + a + 2.2, cv - 0.8, vrh=LIM)
    d.kvadar(cu + a + 2.2, cv - 0.8, z + 3.1, 4.9, 8.9, 0.25, LIM)


def dvoriste(d, h_at):
    ploce(d, h_at, -15.0, -8.0, -6.5, 6.5, PLOCE, 1.2)
    ploce(d, h_at, -8.0, 9.0, -6.8, -5.2, PLOCE, 1.6)
    ploce(d, h_at, -34.0, -15.0, -5.0, 9.0, SLJUNAK, 1.5)
    ploce(d, h_at, -22.0, -12.0, 9.0, 13.0, SLJUNAK, 1.5)
    for u, v in ((-14.6, -5.6), (-14.6, -3.0), (-14.6, 3.0), (-14.6, 5.6), (-11.5, -6.2), (-8.8, -6.2)):
        z = tlo(d, h_at, u, v) - d.z0
        d.valjak(u, v, 0.25, 0.42, z + 0.15, z + 0.85, MERMER, 8)
        d.valjak(u, v, 0.5, 0.12, z + 0.8, z + 1.3, boja('#c4562f') if v < 0 else boja('#d9b32c'), 8)
    # parkirani automobili uz južni rub parkinga
    for u, rgb in ((-27.0, '#d9d9d6'), (-23.5, '#2f3a52'), (-20.0, '#8c1f1f')):
        z = tlo(d, h_at, u, -3.2) - d.z0
        d.kvadar(u, -3.2, z + 0.45, 1.8, 4.2, 0.7, boja(rgb))
        d.kvadar(u, -3.0, z + 1.15, 1.65, 2.2, 0.6, boja('#27313c'))
        d.kvadar(u, -3.0, z + 1.72, 1.7, 2.0, 0.1, boja(rgb))
        for s in (-1.35, 1.35):
            d.kvadar(u, -3.2 + s, z + 0.2, 1.9, 0.65, 0.55, boja('#1d1e20'))
    # pomoćne šupe iza crkve
    for u, v, a, b, rgb in ((19.5, 15.0, 2.6, 2.0, CRIJEP_T), (26.0, 7.5, 2.4, 1.8, LIM)):
        z = tlo(d, h_at, u, v) - d.z0
        d.tijelo(a, b, z - 0.6, z + 2.3, boja('#8a6b4a'), u, v)
        d.cetverovodni(a, b, z + 2.3, 1.0, rgb, 0.35, None, u, v)
    ograda(d, h_at, [(-11.0, 14.0), (-10.5, 25.5), (25.0, 26.0), (36.0, -10.0), (14.0, -22.0), (-9.0, -23.0), (-24.0, -16.0)], 'mreza')
    # četinari uz ogradu, prema cesti i groblju
    r = random.Random(7)
    for u, v in ((-25.0, -14.5), (-18.0, -19.0), (-7.0, -21.0), (3.0, -20.5), (31.0, -9.0), (30.0, 20.0), (-44.0, 8.0), (-46.0, 18.0), (-45.0, 28.0)):
        z = tlo(d, h_at, u, v) - d.z0; k = r.uniform(0.85, 1.25)
        d.kvadar(u, v, z - 0.3, 0.35, 0.35, 2.0 * k, DRVO)
        for polu, h0, h1 in ((2.1, 1.4, 5.0), (1.6, 3.6, 7.0), (1.1, 5.6, 9.0)):
            d.valjak(u, v, polu * k, 0.08, z + h0 * k, z + h1 * k, ZELENILO, 9)


def groblje(m, h_at):
    """redovi nadgrobnih ploča s krstovima, staze i ograda"""
    r = random.Random(1918)
    a, b, c, dd = GROBLJE
    ux, uz = b[0] - a[0], b[1] - a[1]; vx, vz = dd[0] - a[0], dd[1] - a[1]
    ang = math.atan2(-uz, ux)

    def p(s, t):
        return (a[0] + ux * s + vx * t, a[1] + uz * s + vz * t)

    for i in range(11):
        for j in range(5):
            if r.random() < 0.2: continue
            x, z = p((i + 0.6) / 11.6 + r.uniform(-0.01, 0.01), (j + 0.6) / 5.4)
            h = h_at(x, z)
            rgb = GRANIT if r.random() < 0.65 else MERMER
            m.kutija(x, -z, h - 0.1, 1.9, 0.95, 0.38, ang, boja('#a29e95') if r.random() < 0.6 else GRANIT, dno=False)
            gx, gz = x + math.cos(ang) * 1.05, z - math.sin(ang) * 1.05
            if r.random() < 0.55:
                m.kutija(gx, -gz, h - 0.1, 0.22, 0.85, r.uniform(0.9, 1.25), ang, rgb, dno=False)
                m.kutija(gx, -gz, h + 1.1, 0.09, 0.09, 0.5, ang, rgb)
                m.kutija(gx, -gz, h + 1.36, 0.09, 0.36, 0.09, ang, rgb)
            else:
                m.kutija(gx, -gz, h - 0.1, 0.16, 0.16, 1.7, ang, rgb, dno=False)
                m.kutija(gx, -gz, h + 1.05, 0.14, 0.75, 0.15, ang, rgb)
            if r.random() < 0.35:
                m.kutija(x, -z, h + 0.28, 0.35, 0.35, 0.25, ang, boja(r.choice(('#c4562f', '#d9b32c', '#b7446e'))))
    d = Dzamija(m, a[0], -a[1], 0.0, 90.0)
    tacke = [(x, -z, h_at(x, z)) for x, z in (a, b, c, dd, a)]
    d.ograda(tacke, 'mreza', 2.8, [(a[0], -a[1] - 0.0, 3.0)])


def gradi(m, h_at):
    x, z = CENTAR
    ca, sa = math.cos(math.radians(90 - OSA)), math.sin(math.radians(90 - OSA))
    # pod crkve: srednja visina tla pod lađom, sokl ide dublje
    uzorci = [h_at(x + u * ca - v * sa, z - (u * sa + v * ca)) for u in (-9, 0, 9) for v in (-5, 0, 5)]
    d = Dzamija(m, x, -z, sorted(uzorci)[4], OSA)
    crkva(d)
    trijem(d)
    sjenica(d, h_at, -12.5, 8.5)
    zupni_dom(d, h_at)
    dvoriste(d, h_at)
    groblje(m, h_at)
