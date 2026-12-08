"""Dijelovi džamija: tijelo u vlastitom koordinatnom sistemu, prozori, krovovi, kupole, munare i ograde.

Koriste ih modul grada (znamenitosti/dzamije.py) i sloj općine (opcina/dzamije_sela.py), pa ovdje
nema čitanja scene ni terena: sve se crta u zadanu mrežu (kit.Mreza) na zadanoj visini tla.
Lokalne ose džamije: u prema kibli (mihrab), v lijevo od nje, h visina iznad tla.
"""
import math


def boja(h):
    """sRGB heks -> linearna boja"""
    def lin(c): c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16)) for i in (1, 3, 5))


STAKLO = boja('#46596b'); BIJELO = boja('#eeece5'); SOKL = boja('#8f8c84'); TAMNO = boja('#35373b')
ZLATO = boja('#c9a332'); KAMEN = boja('#a49a8a'); DRVO = boja('#6b4a30')

# kompasni smjer kible iz Sanskog Mosta
KIBLA = 137.0


class Dzamija:
    def __init__(s, m, x, y, z0, kibla=KIBLA):
        """x, y u Blender koordinatama (y = -z karte), z0 visina tla"""
        s.m = m; s.x = x; s.y = y; s.z0 = z0
        s.ang = math.radians(90 - kibla)
        s.ca, s.sa = math.cos(s.ang), math.sin(s.ang)

    # --- koordinate --------------------------------------------------------------------------
    def p(s, u, v, h):
        return (s.x + u * s.ca - v * s.sa, s.y + u * s.sa + v * s.ca, s.z0 + h)

    def poly(s, tacke, rgb):
        s.m.poly([s.p(*t) for t in tacke], rgb)

    def kvadar(s, u, v, h, du, dv, dh, rgb):
        """kutija sa sredinom (u, v), od visine h"""
        q = s.p(u, v, h); s.m.kutija(q[0], q[1], q[2], du, dv, dh, s.ang, rgb)

    # --- lice tijela: n vanjska normala, s udesno (gledano izvana) ------------------------------
    def lice(s, strana, a, b, cu=0.0, cv=0.0):
        """strana: 'iza' (kibla), 'ulaz', 'lijevo', 'desno' pravougaonog tijela poluširina a x b"""
        n = {'iza': (1, 0), 'ulaz': (-1, 0), 'lijevo': (0, 1), 'desno': (0, -1)}[strana]
        return Lice(s, n, (cu + n[0] * a, cv + n[1] * b), 2 * (b if n[0] else a))

    def tijelo(s, a, b, h0, h1, rgb, cu=0.0, cv=0.0, vrh=None):
        """zidovi pravougaonog tijela; vrh = boja ravne ploče ako ga ne pokriva krov"""
        ug = [(cu - a, cv - b), (cu + a, cv - b), (cu + a, cv + b), (cu - a, cv + b)]
        for i in range(4):
            (au, av), (bu, bv) = ug[i], ug[(i + 1) % 4]
            s.poly([(au, av, h0), (bu, bv, h0), (bu, bv, h1), (au, av, h1)], rgb)
        if vrh is not None: s.poly([(u, v, h1) for u, v in ug], vrh)

    def vijenac(s, a, b, h, dh, rgb, van=0.2, cu=0.0, cv=0.0):
        s.tijelo(a + van, b + van, h, h + dh, rgb, cu, cv, vrh=rgb)

    def cetverovodni(s, a, b, h, uspon, rgb, prepust=0.55, rub=None, cu=0.0, cv=0.0):
        """četverovodni krov sa sljemenom po dužoj osi i vidljivim rubom strehe"""
        A, B = a + prepust, b + prepust
        s.tijelo(A, B, h - 0.1, h + 0.15, rub or rgb, cu, cv)
        s.poly([(cu - A, cv - B, h - 0.1), (cu - A, cv + B, h - 0.1), (cu + A, cv + B, h - 0.1), (cu + A, cv - B, h - 0.1)], rub or rgb)
        z = h + 0.15
        k = [(cu - A, cv - B), (cu + A, cv - B), (cu + A, cv + B), (cu - A, cv + B)]
        du, dv = max(0.0, A - B), max(0.0, B - A)
        r0, r1 = (cu - du, cv - dv), (cu + du, cv + dv)
        if A >= B:
            plohe = [(k[0], k[1], r1, r0), (k[1], k[2], r1), (k[2], k[3], r0, r1), (k[3], k[0], r0)]
        else:
            plohe = [(k[0], k[1], r0), (k[1], k[2], r1, r0), (k[2], k[3], r1), (k[3], k[0], r0, r1)]
        for pl in plohe:
            s.poly([(t[0], t[1], z + (uspon if t in (r0, r1) else 0.0)) for t in pl], rgb)

    # --- okrugli dijelovi ------------------------------------------------------------------------
    def prsten(s, u, v, r, h, n, faza=0.0):
        return [(u + r * math.cos(faza + i * math.tau / n), v + r * math.sin(faza + i * math.tau / n), h) for i in range(n)]

    def valjak(s, u, v, r0, r1, h0, h1, rgb, n=12, vrh=None, faza=None):
        f = math.pi / n if faza is None else faza
        a, b = s.prsten(u, v, r0, h0, n, f), s.prsten(u, v, r1, h1, n, f)
        for i in range(n):
            s.poly([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], rgb[i % len(rgb)] if isinstance(rgb, list) else rgb)
        if vrh is not None: s.poly(b, vrh)

    def kupola(s, u, v, r, h, rgb, k=0.85, n=18, rebra=None, alem=True):
        """kupola poluprečnika r s dnom na h; k = visina/poluprečnik; rebra = druga boja za uzdužne trake"""
        nivoi = [(math.cos(t), math.sin(t)) for t in (0, 0.3, 0.6, 0.9, 1.15, 1.36, 1.52)]
        boje = [rgb if i % 2 else rebra for i in range(n)] if rebra else rgb
        for (c0, s0), (c1, s1) in zip(nivoi[:-1], nivoi[1:]):
            s.valjak(u, v, r * c0, r * c1, h + r * k * s0, h + r * k * s1, boje, n)
        c, si = nivoi[-1]
        s.poly(s.prsten(u, v, r * c, h + r * k * si, n, math.pi / n), rgb)
        if alem: s.alem(u, v, h + r * k, max(0.5, r * 0.4))

    def alem(s, u, v, h, vis=1.2, rgb=ZLATO):
        """zlatni šiljak s jabukama na vrhu kupole ili munare"""
        s.kvadar(u, v, h - 0.05, 0.1, 0.1, vis, rgb)
        for d, r in ((0.3, 0.17), (0.62, 0.12)):
            s.valjak(u, v, 0.03, r * vis, h + vis * d - r * vis, h + vis * d, rgb, 8)
            s.valjak(u, v, r * vis, 0.03, h + vis * d, h + vis * d + r * vis, rgb, 8)

    def munara(s, u, v, visina, r, serefe, vrh, zid=BIJELO, ograda=None, siljak=TAMNO, baza=None, baza_h=7.0,
               n=12, pruge=None):
        """visina = do početka šiljastog krova; serefe = visine balkona; pruge = druga boja tijela (žljebovi)"""
        tijelo_boja = [zid if i % 2 else pruge for i in range(n)] if pruge else zid
        s.valjak(u, v, r * 1.35, r * 1.3, -0.8, baza_h, baza or zid, 8)
        s.valjak(u, v, r * 1.3, r, baza_h, baza_h + 1.0, baza or zid, n)
        dno = baza_h + 1.0
        for i, h in enumerate(serefe):
            rr = r * (1.0 - 0.1 * i)
            s.valjak(u, v, rr, rr * 0.97, dno, h - 0.8, tijelo_boja, n)
            s.valjak(u, v, rr, rr * 1.9, h - 0.8, h, ograda or zid, n)
            s.poly(s.prsten(u, v, rr * 1.9, h, n, math.pi / n), ograda or zid)
            s.valjak(u, v, rr * 1.85, rr * 1.85, h, h + 0.95, ograda or zid, n)
            s.valjak(u, v, rr * 1.92, rr * 1.92, h + 0.95, h + 1.1, zid, n, vrh=zid)
            for j in range(n):                                  # otvori u ogradi šerefe
                a = j * math.tau / n
                s.kvadar(u + math.cos(a) * rr * 1.87, v + math.sin(a) * rr * 1.87, h + 0.2, 0.16, 0.16, 0.55, TAMNO)
            dno = h
        zadnji = r * (1.0 - 0.1 * len(serefe))
        s.valjak(u, v, zadnji, zadnji * 0.95, dno, visina, tijelo_boja, n)
        s.kvadar(u - zadnji, v, serefe[-1] + 0.05 if serefe else dno, 0.12, 0.6, 1.7, TAMNO)      # vrata na šerefu
        s.valjak(u, v, zadnji * 1.12, zadnji * 1.12, visina - 0.25, visina, ograda or zid, n)
        s.valjak(u, v, zadnji * 1.15, 0.05, visina, visina + vrh, siljak, n)
        s.alem(u, v, visina + vrh, 1.1)

    # --- ograde: tačke su već u Blender koordinatama (x, y, z tla) ------------------------------
    def ograda(s, tacke, vrsta='mreza', razmak=2.5, rupe=()):
        """vrsta: 'mreza' (betonski stubovi i žica), 'bijela' (bijeli stubovi s lučnim letvicama),
        'zid' (niski kameni zid sa željeznom ogradom), 'cigla' (stubovi i zid od cigle s metalnim poljima);
        rupe = [(x, y, poluprečnik)] za kapije i prilaze"""
        stub, sir, vis, polje = {'mreza': (boja('#a8a59d'), 0.32, 1.35, boja('#8f969a')),
                                 'bijela': (boja('#e9e7e0'), 0.45, 1.45, boja('#e9e7e0')),
                                 'zid': (KAMEN, 0.4, 1.5, boja('#3b3d42')),
                                 'cigla': (boja('#a4533c'), 0.45, 1.5, boja('#c9cbcc'))}[vrsta]
        m = s.m
        for a, b in zip(tacke[:-1], tacke[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.3: continue
            ang = math.atan2(b[1] - a[1], b[0] - a[0]); n = max(1, round(L / razmak))
            for i in range(n):
                p = [a[j] + (b[j] - a[j]) * i / n for j in range(3)]
                q = [a[j] + (b[j] - a[j]) * (i + 1) / n for j in range(3)]
                sx, sy, sz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, min(p[2], q[2])
                if any(math.hypot(sx - rx, sy - ry) < rr for rx, ry, rr in rupe): continue
                d = L / n
                m.kutija(p[0], p[1], p[2] - 0.3, sir, sir, vis + 0.3, ang, stub)
                m.kutija(p[0], p[1], p[2] + vis, sir + 0.12, sir + 0.12, 0.12, ang, stub)
                if vrsta in ('zid', 'cigla'):
                    m.kutija(sx, sy, sz - 0.3, d, 0.3, 0.85 if vrsta == 'cigla' else 1.0, ang, stub)
                    donja, gornja = 0.65 if vrsta == 'cigla' else 0.75, vis - 0.1
                elif vrsta == 'mreza':
                    m.kutija(sx, sy, sz - 0.3, d, 0.24, 0.55, ang, stub)
                    donja, gornja = 0.35, vis - 0.1
                else:
                    donja, gornja = 0.3, vis - 0.15
                    m.kutija(sx, sy, sz - 0.3, d, 0.22, 0.6, ang, stub)
                k = max(2, int(d / 0.28))
                for j in range(1, k):
                    t = j / k
                    # lučne letvice: najniže na sredini polja
                    g = gornja - (0.45 * math.sin(math.pi * t) if vrsta == 'bijela' else 0.0)
                    m.kutija(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, sz + donja,
                             0.07 if vrsta == 'bijela' else 0.04, 0.05, g - donja, ang, polje)
                m.kutija(sx, sy, sz + donja + 0.1, d, 0.05, 0.07, ang, polje)
                if vrsta != 'bijela': m.kutija(sx, sy, sz + gornja - 0.07, d, 0.05, 0.07, ang, polje)
            m.kutija(b[0], b[1], b[2] - 0.3, sir, sir, vis + 0.3, ang, stub)


class Lice:
    def __init__(f, dz, n, centar, sirina):
        f.dz = dz; f.n = n; f.t = (-n[1], n[0]); f.c = centar; f.sirina = sirina

    def tacka(f, s, h, van=0.0):
        return (f.c[0] + f.t[0] * s + f.n[0] * van, f.c[1] + f.t[1] * s + f.n[1] * van, h)

    def ploha(f, s0, s1, h0, h1, rgb, van=0.03):
        f.dz.poly([f.tacka(s0, h0, van), f.tacka(s1, h0, van), f.tacka(s1, h1, van), f.tacka(s0, h1, van)], rgb)

    def blok(f, s, h, sir, dub, vis, rgb, van=0.0):
        """kutija uz zid, dubine dub prema van"""
        u, v, _ = f.tacka(s, 0, van + dub / 2)
        du, dv = (dub, sir) if f.n[0] else (sir, dub)
        f.dz.kvadar(u, v, h, du, dv, vis, rgb)

    def luk(f, s, h, sir, rgb, van=0.03, siljat=0.0, n=8):
        """luk iznad visine h: polukrug, ili šiljasti ako je siljat > 0 (udio dodatne visine)"""
        r = sir / 2; tacke = []
        for i in range(n + 1):
            a = math.pi * i / n
            x, y = math.cos(a) * r, math.sin(a) * r
            if siljat: y += r * siljat * max(0.0, 1 - abs(x) / r) ** 0.8
            tacke.append(f.tacka(s + x, h + y, van))
        f.dz.poly(tacke, rgb)

    def prozor(f, s, h, sir, vis, okvir=BIJELO, staklo=STAKLO, luk=True, siljat=0.0, rub=0.12, van=0.0):
        """prozor s okvirom; luk = zaobljen ili šiljast vrh (vis je visina ravnog dijela)"""
        f.ploha(s - sir / 2 - rub, s + sir / 2 + rub, h - rub, h + vis + (0 if luk else rub), okvir, van + 0.03)
        if luk: f.luk(s, h + vis, sir + 2 * rub, okvir, van + 0.03, siljat)
        f.ploha(s - sir / 2, s + sir / 2, h, h + vis, staklo, van + 0.06)
        if luk: f.luk(s, h + vis, sir, staklo, van + 0.06, siljat)
        f.ploha(s - 0.035, s + 0.035, h, h + vis, okvir, van + 0.08)

    def vrata(f, s, sir, vis, rgb=DRVO, okvir=BIJELO, luk=True):
        f.prozor(s, 0.15, sir, vis, okvir, rgb, luk, 0.0, 0.16)
