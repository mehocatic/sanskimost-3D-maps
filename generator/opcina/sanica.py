"""Zajednički dijelovi ostrva na Sanici: korito s nivoima vode, sedrene pregrade sa slapovima, putevi i obale.

Rijeka teče na sjever (prema manjem z), pa je nivo viši južno od svake pregrade.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import kit, glatko, mijesaj, udaljenost, zgusni
import pecina as pe

MAKADAM = (0.52, 0.45, 0.31)
PJENA = (0.82, 0.90, 0.88)


def u_poligonu_mreza(X, Z, poli):
    unutra = np.zeros(X.shape, bool)
    for (ax, az), (bx, bz) in zip(poli, poli[1:] + poli[:1]):
        if az == bz: continue
        presjek = ((az > Z) != (bz > Z)) & (X < ax + (bx - ax) * (Z - az) / (bz - az))
        unutra ^= presjek
    return unutra


def _krivudaj(linija, n, korak=0.8):
    """ublaži uglove i dodaj sitno krivudanje, da sedrena pregrada ne bude izlomljena ravnalom"""
    px = [p[0] for p in linija]; pz = [p[1] for p in linija]
    xs = np.arange(px[0], px[-1] + korak, korak)
    zs = np.interp(xs, px, pz)
    zs = np.convolve(np.pad(zs, 3, mode='edge'), np.ones(7) / 7, mode='valid')
    zs += [0.9 * noise.noise(Vector((x * 0.28, n * 7.3, 0.0))) + 0.4 * noise.noise(Vector((x * 0.9, n * 3.1, 2.0))) for x in xs]
    return list(zip(xs.tolist(), zs.tolist()))


def uskladi_obale(o, zapad, istok, ime='Sanica', fade=70.0):
    """Obale ostrva se uz sjeverni i južni rub okvira pomjeraju na os i širinu rijeke iz oštrog sloja (OSM, build/ostro/objekti.json),
    pa rijeka na rubu ostrva nastavlja istu liniju (bez skoka u stranu i u širini). Unutar fade metara od ruba prijelaz je glatk."""
    from zajedno import izlaz, citaj
    put = izlaz('ostro', 'objekti.json')
    if not os.path.exists(put): return zapad, istok
    def u_okviru(q): return o.xs[0] - 5 <= q[0] <= o.xs[-1] + 5 and o.zs[0] - 5 <= q[1] <= o.zs[-1] + 5
    kand = [q for q in citaj(put)['vode'] if q.get('ime') == ime and sum(map(u_okviru, q['t'])) > 3]
    if not kand: return zapad, istok
    v = max(kand, key=lambda q: sum(map(u_okviru, q['t'])))      # krak rijeke koji najviše prolazi kroz okvir ostrva
    t = sorted(((p[1], p[0]) for p in v['t'] if o.zs[0] - 150 <= p[1] <= o.zs[-1] + 150))
    cz = np.array([a for a, _ in t]); cx = np.array([b for _, b in t]); pola_o = v['s'] / 2.0
    def sortirano(l):
        l = sorted(l, key=lambda p: p[1]); return np.array([p[1] for p in l]), np.array([p[0] for p in l])
    wz, wx = sortirano(zapad); ez, ex = sortirano(istok)
    def oblik(z):
        w = np.interp(z, wz, wx); e = np.interp(z, ez, ex); return (w + e) / 2.0, max((e - w) / 2.0, 1.0)
    def nova(l):
        out = []
        for x, z in l:
            d = max(0.0, min(z - o.zs[0], o.zs[-1] - z))
            w = float(glatko(min(max((fade - d) / fade, 0.0), 1.0)))
            c, h = oblik(z); co = float(np.interp(z, cz, cx))
            hn = h * (1 - w) + pola_o * w
            out.append((c + (x - c) * hn / h + w * (co - c), z) if w > 0 else (x, z))
        return out
    return nova(zapad), nova(istok)


class Rijeka:
    def __init__(s, o, zapad, istok, dno_nivo, pad, pregrade):
        """
        zapad, istok: obale od juga prema sjeveru; dno_nivo: nivo na sjevernom rubu okvira; pad: m po metru prema jugu.
        pregrade: [(linija [(x, z)] po rastućem x, skok u metrima)].
        """
        s.o = o
        s.poli = list(zapad) + list(istok)[::-1]
        s.dno_nivo, s.pad = dno_nivo, pad
        s.pregrade = [(_krivudaj(linija, n), skok) for n, (linija, skok) in enumerate(pregrade)]
        X, Z = o.X, o.Z
        d = udaljenost(X, Z, s.poli + [s.poli[0]])
        s.d = np.where(u_poligonu_mreza(X, Z, s.poli), d, -d)          # > 0 u vodi
        s.L = s.nivo(X, Z)

    def linija(s, i, x):
        pts = s.pregrade[i][0]
        return np.interp(x, [p[0] for p in pts], [p[1] for p in pts])

    def nivo(s, x, z):
        L = s.dno_nivo + (np.asarray(z) - s.o.o['z'][0]) * s.pad
        for i, (_, skok) in enumerate(s.pregrade):
            L = L + np.where(np.asarray(z) > s.linija(i, x), skok, 0.0)
        return L

    def usijeci(s):
        """korito i obale u terenu"""
        o = s.o; H = o.H; d, L = s.d, s.L
        dubina = 0.25 + np.clip(d * 0.22, 0, 1.8)
        for i, (_, skok) in enumerate(s.pregrade):            # plitka sedrena polica iznad svake pregrade
            iznad = o.Z - s.linija(i, o.X)
            if skok > 1.0: dubina = np.where((iznad > 0) & (iznad < 14), np.minimum(dubina, 0.22 + iznad * 0.05), dubina)
        van = -d
        obala = np.clip(H, L + 0.2 + np.clip(van, 0, 3) * 0.12, L + 0.45 + van * 0.62)
        daleko = glatko((van - 45) / 25.0)
        s.o.H = np.where(d > 0, L - dubina, obala * (1 - daleko) + H * daleko)

    def boje_obale(s, col):
        d = s.d
        pe.oboji(col, glatko((d + 3.5) / 2.5), (0.17, 0.24, 0.08))            # vlažna obala
        pe.oboji(col, glatko((d + 0.8) / 1.2), (0.26, 0.27, 0.15))            # dno uz rub

    def voda(s, boja_duboko=kit.VODA_DUBOKO, boja_plitko=kit.VODA_PLITKO):
        """vodena ploha s bojom po dubini iz zajedničke palete (kit.VODA_*), da se na rubu ostrva poklopi s oštrim slojem"""
        o = s.o; X, Z, d, L = o.X, o.Z, s.d, s.L
        skok = np.zeros(X.shape)
        for os_ in (0, 1):
            for k in (-1, 1): skok = np.maximum(skok, np.roll(L, k, os_) - L)
        ima = d > -1.4
        idx = -np.ones(X.shape, int); verts, boje = [], []
        for i, j in zip(*np.nonzero(ima)):
            x, z = X[i, j], Z[i, j]
            idx[i, j] = len(verts)
            mirno = noise.noise(Vector((x * 0.09, z * 0.09, 0.0)))
            struja = noise.noise(Vector((x * 0.22, z * 0.035, 8.0)))          # svjetlije i tamnije struje niz tok
            val = 0.03 * noise.noise(Vector((x * 0.5, z * 0.5, 2.0)))
            verts.append(o.P(x, z, L[i, j] + val))
            c = mijesaj(boja_plitko, boja_duboko, (d[i, j] - 0.5) / 6.0 + 0.4 * mirno)
            c = mijesaj(c, mijesaj(boja_duboko, boja_plitko, 0.35), (struja - 0.05) * 1.3)
            iznad = min((z - float(s.linija(n, x)) for n, (_, h) in enumerate(s.pregrade) if h > 1.0 and z > float(s.linija(n, x))), default=99.0)
            if iznad < 13:                                    # blijeda sedra providi kroz plitku vodu
                sara = noise.noise(Vector((x * 0.35, z * 0.35, 5.0)))
                c = mijesaj(c, (0.36, 0.34, 0.18), (1 - iznad / 13.0) * (0.55 + sara))
                c = mijesaj(c, PJENA, (noise.noise(Vector((x * 0.8, z * 0.25, 9.0))) - 0.28) * 2.5 * (1 - iznad / 13.0))
            if skok[i, j] > 0.15: c = mijesaj(PJENA, (0.35, 0.55, 0.50), 0.5 * noise.noise(Vector((x * 0.9, z * 0.9, 1.0))) + 0.2)
            else:
                for n, (_, h) in enumerate(s.pregrade):       # pjena nizvodno od pregrade
                    ispod = float(s.linija(n, x)) - z
                    if 0 <= ispod < 3 + h * 4:
                        c = mijesaj(c, PJENA, (1 - ispod / (3 + h * 4)) * min(1.0, h * 0.9) + 0.35 * noise.noise(Vector((x * 0.6, z * 0.6, 4.0))) - 0.15)
            rub = min(x - o.xs[0], o.xs[-1] - x, z - o.zs[0], o.zs[-1] - z)            # uz ivicu ostrva voda prelazi u boju vode oštrog sloja, pa nema šava na rijeci
            c = mijesaj(c, kit.voda_boja(float(d[i, j])), 1.0 - float(glatko(min(max(rub / 45.0, 0.0), 1.0))))
            boje.append(c)
        faces = []
        for i in range(o.ny - 1):
            for j in range(o.nx - 1):
                q = (idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1])
                if min(q) >= 0: faces.append(q)
        import voda_ostrva                                                   # 16.12.2026.: isti materijal i pruge toka kao oštri sloj
        voda_ostrva.postavi_tok(o.objekat_boje('Sanica', verts, faces, boje, kit.mat_voda_dubina(), 'Voda'))

    def slapovi(s, i, mlazova=1.0):
        """lice sedrene pregrade: tamne mahovinaste grude, bijeli mlazovi i pjena u podnožju"""
        o, R = s.o, s.o.R
        pts, skok = s.pregrade[i]
        mat_mlaz = kit.mat_boja('%s · mlaz' % o.ime, (0.80, 0.90, 0.92), 0.35, 0, 0.30)
        mat_pjena = kit.mat_boja('%s · pjena' % o.ime, (0.90, 0.95, 0.96), 0.55, 0, 0.30)
        sedre = [kit.mat_boja('%s · sedra %d' % (o.ime, n), c, 0.95) for n, c in
                 enumerate([(0.045, 0.085, 0.025), (0.09, 0.13, 0.03), (0.11, 0.095, 0.045), (0.24, 0.19, 0.09)])]
        g = zgusni(pts, 0.9)
        verts, boje = [], []                    # puna mahovinasta sedra ispod mlazova, da se skok čita
        zid = [(x, z) for x, z in g if float(s.d[o.indeks(x, z)]) > -0.3]
        for x, z in zid:
            gore = float(s.nivo(x, z + 0.4)); dolje = float(s.nivo(x, z - 0.4))
            izboj = 0.55 * noise.noise(Vector((x * 0.7, z * 0.7, 3.0)))
            for k, (u, van) in enumerate(((0.0, -0.7), (0.0, 0.25), (0.45, 0.25 + 0.6 * skok * 0.4), (1.0, 0.35 + 0.6 * skok * 0.5))):
                h = gore + (0.02 if k < 2 else 0.0) - (gore - dolje + 0.5) * u
                verts.append(o.P(x, z - van - izboj * (k > 0), h))
                c = mijesaj((0.035, 0.075, 0.018), (0.15, 0.17, 0.035), 0.5 + 1.4 * noise.noise(Vector((x * 0.9, h * 1.3, 1.0))))
                boje.append(mijesaj(c, (0.30, 0.22, 0.09), (noise.noise(Vector((x * 0.45, h, 7.0))) - 0.1) * 2.5 + (0.35 if k < 2 else 0.0)))
        o.objekat_boje('Sedra', verts, [(4 * n + k, 4 * n + k + 1, 4 * n + k + 5, 4 * n + k + 4) for n in range(len(zid) - 1) for k in range(3)],
                       boje, kit.mat_atribut(o.ime + ' · sedrena stijena', 0.9), 'Sedra')
        for n, (x, z) in enumerate(g):
            if float(s.d[o.indeks(x, z)]) < 0.2: continue
            gore = float(s.nivo(x, z + 0.4)); dolje = float(s.nivo(x, z - 0.4))
            tece = noise.noise(Vector((x * 0.42, z * 0.42, float(i)))) * 1.6 + (mlazova - 1.0)
            if tece < 0.12:
                for _ in range(2):
                    r = R.uniform(0.45, 0.95) * min(1.0, 0.35 + skok * 0.35)
                    o.grudva((x + R.uniform(-0.5, 0.5), -(z - R.uniform(0.0, 1.0)), dolje - o.ZR + R.uniform(0.0, max(0.1, skok - 0.5))),
                             r * 1.2, sedre[R.randrange(4)], 0.75, 0.55, 'Sedra')
                continue
            verts = []
            w = 0.25 + min(0.6, tece * 0.8)
            for k in range(7):
                u = k / 6.0
                zz = z + 0.3 - (0.9 + skok * 0.85) * u ** 0.55 + 0.25 * noise.noise(Vector((x, u * 3, 0.0)))
                h = gore + 0.07 - (gore - dolje - 0.04) * u ** 1.7
                ww = w * (0.55 + 0.75 * u)
                verts += [o.P(x - ww / 2, zz, h), o.P(x + ww / 2, zz, h)]
            o.objekat('Mlaz', verts, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(6)], mat_mlaz, 'Voda')
            for _ in range(int(1 + skok * 1.4)):
                o.grudva((x + R.uniform(-0.8, 0.8), -(z - 0.8 - skok * 0.6 - abs(R.gauss(0, 0.7))), dolje - o.ZR - 0.05),
                         R.uniform(0.18, 0.45) * min(1.0, 0.4 + skok * 0.4), mat_pjena, 0.45, 0.3, 'Voda')

    def travke(s, tacke, r=0.9):
        """zeleni busenovi i grmlje na sedri usred vode"""
        o, R = s.o, s.o.R
        for x, z, br in tacke:
            for _ in range(br):
                xx, zz = x + R.gauss(0, r), z + R.gauss(0, r)
                o.sadi('grm', xx, zz, R.uniform(0.3, 0.7), float(s.nivo(xx, zz)) - 0.35)


def put(o, m, tacke, sirina, boja, iznad=0.22, zauzmi=True):
    g = zgusni(tacke, 1.5)
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in g], sirina, iznad, boja, pratiteren=True)
    if zauzmi: o.zauzmi(g, sirina * 0.5 + 2.0)


def zasijek(o, tacke, visine, pola=3.2, prijelaz=7.0):
    """ravan pojas puta usječen u padinu; visine = nadmorska visina u svakoj tački linije"""
    g, h = [], []
    for (a, ha), (b, hb) in zip(zip(tacke[:-1], visine[:-1]), zip(tacke[1:], visine[1:])):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.0))
        for k in range(n):
            f = k / n
            g.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); h.append(ha + (hb - ha) * f)
    g.append(tacke[-1]); h.append(visine[-1])
    naj = np.full(o.X.shape, 1e9); cilj = np.zeros(o.X.shape)
    for (x, z), v in zip(g, h):
        d = np.hypot(o.X - x, o.Z - z)
        blize = d < naj
        naj = np.where(blize, d, naj); cilj = np.where(blize, v, cilj)
    w = glatko(1 - (naj - pola) / prijelaz)
    o.H = o.H + (cilj - o.H) * w


def kuce_iz_tlocrta(o, m, tlocrti, krovovi=((0.55, 0.12, 0.06), (0.30, 0.15, 0.11), (0.45, 0.09, 0.05))):
    for n, pts in enumerate(tlocrti):
        pts = np.array(pts[:-1] if list(pts[0]) == list(pts[-1]) else pts, float)
        cx, cz = pts.mean(0)
        if not o.u_okviru(cx, cz, 10): continue
        e = np.roll(pts, -1, 0) - pts; ex, ez = e[np.argmax((e ** 2).sum(1))]
        ang = math.atan2(-ez, ex); ca, sa = math.cos(ang), math.sin(ang)
        lok = np.c_[pts[:, 0] - cx, -(pts[:, 1] - cz)] @ np.array([[ca, -sa], [sa, ca]])
        sx, sy = np.maximum(np.ptp(lok, axis=0), (6.0, 5.0))
        o.kuca(m, float(cx), float(cz), float(sx), float(sy), ang, 4.4, zid=(0.80, 0.75, 0.63), krov=krovovi[n % len(krovovi)], sljeme=2.4)
        o.zauzmi([(cx, cz)], max(sx, sy) * 0.8 + 3.0)


def obalno_raslinje(o, rijeka, razmak=1.7, izuzmi=None):
    """grmlje i vrbe uz samu vodu, da obala ne bude ravna crta"""
    R = o.R
    for x, z in zgusni(rijeka.poli + [rijeka.poli[0]], razmak):
        for _ in range(2):
            xx, zz = x + R.uniform(-3.0, 3.0), z + R.uniform(-3.0, 3.0)
            if not o.u_okviru(xx, zz): continue
            i, j = o.indeks(xx, zz)
            if o.zauzeto[i, j] or not -4.0 < rijeka.d[i, j] < 0.3: continue
            if izuzmi and izuzmi(xx, zz): continue
            if R.random() < 0.8: o.sadi('grm', xx, zz, R.uniform(0.5, 1.2))
            else: o.sadi('listopadno', xx, zz, R.uniform(0.45, 0.75))
