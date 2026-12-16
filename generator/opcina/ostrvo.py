"""Zajednički dijelovi detaljnih ostrva: teren, stijene, kamenje, kuće, putevi i raslinje.

Koordinate: lokalne (x istok, z jug), visine nadmorske; u Blenderu je tačka (x, -z, visina - z_ref).
"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, noise
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit


_OSTRO = {}


def _ostro():
    """podaci oštrog sloja, učitani jednom: tlo.npy (mmap), stabla.npz i početak/korak mreže"""
    if not _OSTRO:
        ob = citaj(izlaz('ostro', 'objekti.json'))
        _OSTRO.update(ceste=sorted(ob['ceste'], key=lambda c: (not c['makadam'], c['s'])), x0=ob['x0'], z0=ob['z0'], piksel=ob['piksel'], tlo=np.load(izlaz('ostro', 'tlo.npy'), mmap_mode='r'), stabla=(lambda z: {k: z[k] for k in z.files})(np.load(izlaz('ostro', 'stabla.npz'))))
    return _OSTRO


def glatko(v):
    v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)


def mijesaj(a, b, f):
    f = min(max(f, 0.0), 1.0)
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def u_poligonu(x, z, poli):
    unutra = False
    for (ax, az), (bx, bz) in zip(poli, poli[1:] + poli[:1]):
        if (az > z) != (bz > z) and x < ax + (bx - ax) * (z - az) / (bz - az): unutra = not unutra
    return unutra


def udaljenost(X, Z, linija):
    """udaljenost svake tačke mreže od izlomljene linije [(x, z), ...]"""
    d = np.full(X.shape, 1e9)
    for (ax, az), (bx, bz) in zip(linija[:-1], linija[1:]):
        ex, ez = bx - ax, bz - az; L2 = ex * ex + ez * ez or 1.0
        f = np.clip(((X - ax) * ex + (Z - az) * ez) / L2, 0, 1)
        d = np.minimum(d, np.hypot(X - ax - f * ex, Z - az - f * ez))
    return d


def zgusni(linija, korak):
    out = []
    for (ax, az), (bx, bz) in zip(linija[:-1], linija[1:]):
        m = max(1, int(math.ceil(math.hypot(bx - ax, bz - az) / korak)))
        out += [(ax + (bx - ax) * i / m, az + (bz - az) * i / m) for i in range(m)]
    return out + [linija[-1]]


class Ostrvo:
    def __init__(s, ime, sjeme=7):
        s.ime = ime; s.k = konfig(); s.o = okvir(s.k, ime); s.ZR = s.k['z_ref']
        t = np.load(izlaz(ime, 'teren.npz'))
        s.H0 = t['H'].astype(float); s.C = t['C']; s.S = float(t['korak']); s.x0 = float(t['x0']); s.z0 = float(t['z0'])
        s.ny, s.nx = s.H0.shape
        s.xs = s.x0 + np.arange(s.nx) * s.S; s.zs = s.z0 + np.arange(s.ny) * s.S
        s.X, s.Z = np.meshgrid(s.xs, s.zs)
        s.pod = citaj(izlaz('opcina', 'podaci.json')); s.pod_ceste0 = list(s.pod['ceste'])
        s.R = random.Random(sjeme)
        s.H = s.H0.copy()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.sc = bpy.context.scene
        s.zauzeto = np.zeros((s.ny, s.nx), bool)
        s.grupe = {}
        s._kolekcije = {}
        kit.h_at = s.h_at

    # --- osnovno -----------------------------------------------------------------------------
    def kolekcija(s, ime):
        if ime not in s._kolekcije:
            c = bpy.data.collections.new(ime); s.sc.collection.children.link(c); s._kolekcije[ime] = c
        return s._kolekcije[ime]

    def indeks(s, x, z):
        return (min(max(int((z - s.z0) / s.S + 0.5), 0), s.ny - 1), min(max(int((x - s.x0) / s.S + 0.5), 0), s.nx - 1))

    def h_at(s, x, z):
        """visina terena u Blenderu (već umanjena za z_ref)"""
        fx = (x - s.x0) / s.S; fz = (z - s.z0) / s.S
        j = min(max(int(fx), 0), s.nx - 2); i = min(max(int(fz), 0), s.ny - 2)
        u = min(max(fx - j, 0), 1); v = min(max(fz - i, 0), 1); H = s.H
        return float(H[i, j] * (1 - u) * (1 - v) + H[i, j + 1] * u * (1 - v) + H[i + 1, j] * (1 - u) * v + H[i + 1, j + 1] * u * v) - s.ZR

    def P(s, x, z, h):
        return (x, -z, h - s.ZR)

    def sum_polje(s, maska, frekv, z=0.0):
        out = np.zeros((s.ny, s.nx))
        for i, j in zip(*np.nonzero(maska)):
            out[i, j] = noise.noise(Vector((s.X[i, j] * frekv, s.Z[i, j] * frekv, z)))
        return out

    def objekat(s, ime, verts, faces, mat, kol):
        m = bpy.data.meshes.new(ime); m.from_pydata(verts, [], faces); m.update(); m.materials.append(mat)
        o = bpy.data.objects.new(ime, m); s.kolekcija(kol).objects.link(o); return o

    def objekat_boje(s, ime, verts, faces, boje, mat, kol):
        o = s.objekat(ime, verts, faces, mat, kol)
        a = o.data.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', [x for c in boje for x in (*c, 1.0)])
        return o

    # --- teren -------------------------------------------------------------------------------
    def _zaglada(s, a, r):
        """tri prolaza pokretnog prosjeka (približno Gaussovo zamućenje) radijusa r ćelija"""
        a = a.astype(np.float32)
        for _ in range(3):
            for os_ in (0, 1):
                c = np.cumsum(np.pad(a, [(r + 1, r) if i == os_ else (0, 0) for i in (0, 1)], mode='edge'), axis=os_)
                a = (np.take(c, range(2 * r + 1, c.shape[os_]), axis=os_) - np.take(c, range(0, c.shape[os_] - 2 * r - 1), axis=os_)) / (2 * r + 1)
        return a

    def osnovne_boje(s):
        """Boja tla je ona iz oštrog sloja (build/ostro/tlo.npy, 1,5 m po pikselu): na rubu ostrva tlo je isto kao izvan njega,
        pa nema pravougaonika s drugačijim njivama i livadama. Slika je u sRGB, boje tjemena su linearne."""
        O = _ostro()
        fx = (s.X - O['x0']) / O['piksel'] - 0.5; fz = (s.Z - O['z0']) / O['piksel'] - 0.5
        T = O['tlo']; h, w = T.shape[:2]
        j0 = max(0, int(np.floor(fx.min())) - 1); j1 = min(w - 1, int(np.ceil(fx.max())) + 1)
        i0 = max(0, int(np.floor(fz.min())) - 1); i1 = min(h - 1, int(np.ceil(fz.max())) + 1)
        B = np.asarray(T[i0:i1 + 1, j0:j1 + 1], np.float32) / 255.0
        a = np.clip(fx - j0, 0, B.shape[1] - 1.001); b = np.clip(fz - i0, 0, B.shape[0] - 1.001)
        jj = a.astype(int); ii = b.astype(int); u = (a - jj)[..., None]; v = (b - ii)[..., None]
        rgb = (B[ii, jj] * (1 - u) * (1 - v) + B[ii, jj + 1] * u * (1 - v) + B[ii + 1, jj] * (1 - u) * v + B[ii + 1, jj + 1] * u * v)
        lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        col = np.ones((s.ny, s.nx, 4), np.float32); col[..., :3] = lin
        if hasattr(s, 'voda_maska'): col[s.voda_maska, :3] = (0.20, 0.30, 0.27)
        return col

    def _odsijeci(s, p):
        """Sutherland-Hodgman: poligon [(x, z, h)] odsječen na pravougaonik terena (uvučen 0,5 m)"""
        for os_, gr, jeste in ((0, s.xs[0] + 0.5, lambda v: v >= 0), (0, s.xs[-1] - 0.5, lambda v: v <= 0), (1, s.zs[0] + 0.5, lambda v: v >= 0), (1, s.zs[-1] - 0.5, lambda v: v <= 0)):
            out = []
            for i in range(len(p)):
                A, B = p[i - 1], p[i]; da, db = A[os_] - gr, B[os_] - gr
                if jeste(da) != jeste(db):
                    t = da / (da - db); out.append(tuple(A[k] + (B[k] - A[k]) * t for k in range(3)))
                if jeste(db): out.append(B)
            p = out
            if not p: break
        return p

    def jezera_ostrog(s, bez=(), margina=3.0, korito=True):
        """Jezera, bare i riječni poligoni iz oštrog sloja (build/ostro/objekti.json) koji upadaju u okvir: vodena ploha iste boje i visine
        kao u oštrom sloju, bez stabala u njoj i uz nju (inače šuma ostrva prekrije vodu preko koje se pretapa) i, ako je korito=True,
        korito u terenu. Zvati prije teren(). bez = redni brojevi poligona koje ostrvo ne želi.
        Postavlja voda_maska (unutra), voda_nivo (visina vode ili nan) i voda_d (udaljenost od ruba vode, 1e9 daleko od nje)."""
        put = izlaz('ostro', 'objekti.json')
        s.voda_maska = np.zeros((s.ny, s.nx), bool); s.voda_nivo = np.full((s.ny, s.nx), np.nan); s.voda_d = np.full((s.ny, s.nx), 1e9)
        if not os.path.exists(put): return log('jezera: nema ostro/objekti.json')
        verts, faces, boje = [], [], []
        for n, a in enumerate(citaj(put)['jezera']):
            P = np.array(a, float)
            if n in bez or P[:, 0].max() < s.xs[0] or P[:, 0].min() > s.xs[-1] or P[:, 1].max() < s.zs[0] or P[:, 1].min() > s.zs[-1]: continue
            poli = [(x, z) for x, z, h in a]
            j0 = max(0, int((P[:, 0].min() - 12 - s.x0) / s.S)); j1 = min(s.nx, int((P[:, 0].max() + 12 - s.x0) / s.S) + 2)
            i0 = max(0, int((P[:, 1].min() - 12 - s.z0) / s.S)); i1 = min(s.ny, int((P[:, 1].max() + 12 - s.z0) / s.S) + 2)
            if j1 <= j0 or i1 <= i0: continue
            X = s.X[i0:i1, j0:j1]; Z = s.Z[i0:i1, j0:j1]
            unutra = np.zeros(X.shape, bool)
            for (ax, az), (bx, bz) in zip(poli, poli[1:] + poli[:1]):
                if az == bz: continue
                unutra ^= ((az > Z) != (bz > Z)) & (X < ax + (bx - ax) * (Z - az) / (bz - az))
            d = udaljenost(X, Z, zgusni(poli + poli[:1], 2.0))
            if not (unutra | (d < 6.0)).any(): continue                      # okvir polygona dodiruje okvir, sam polygon ne
            najbliza = ((X[..., None] - P[:, 0]) ** 2 + (Z[..., None] - P[:, 1]) ** 2).argmin(-1)
            niv = P[najbliza, 2]                                              # visina vode kod najbližeg vrha poligona
            if korito:
                blok = s.H[i0:i1, j0:j1]
                obala = glatko((6.0 - d) / 6.0) * ~unutra                     # blag nasip oko vode
                blok[:] = np.where(unutra, np.minimum(blok, niv - 0.9), blok * (1 - obala) + np.minimum(blok, niv + 0.4 + 0.25 * d) * obala)
            s.voda_maska[i0:i1, j0:j1] |= unutra
            s.voda_nivo[i0:i1, j0:j1] = np.where(unutra, niv, s.voda_nivo[i0:i1, j0:j1])
            s.voda_d[i0:i1, j0:j1] = np.minimum(s.voda_d[i0:i1, j0:j1], np.where(unutra, 0.0, d))
            s.zauzeto[i0:i1, j0:j1] |= unutra | (d < margina)
            # voda ne smije preko ruba terena ostrva; boja po udaljenosti od obale kao u oštrom sloju (kit.voda_poligon)
            vj, fj, bj = kit.voda_poligon(a, (s.xs[0] + 0.5, s.zs[0] + 0.5, s.xs[-1] - 0.5, s.zs[-1] - 0.5))
            baza = len(verts); verts += [(x, -z, h - s.ZR) for x, z, h in vj]; boje += bj
            faces += [tuple(baza + i for i in f) for f in fj]
        if faces:
            import voda_ostrva                                               # 16.12.2026.: isti materijal i pruge toka kao oštri sloj
            voda_ostrva.postavi_tok(kit.voda_objekat('Jezera', verts, faces, boje, s.kolekcija('Voda')))
        log('jezera iz oštrog sloja:', len(faces))

    def teren(s, col):
        ny, nx = s.ny, s.nx
        co = np.zeros((ny, nx, 3), np.float32); co[..., 0] = s.X; co[..., 1] = -s.Z; co[..., 2] = s.H - s.ZR
        idx = np.arange(nx * ny).reshape(ny, nx)
        a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
        me = bpy.data.meshes.new('Teren'); me.vertices.add(nx * ny); me.vertices.foreach_set('co', co.ravel())
        n = len(a)
        me.loops.add(n * 4); me.loops.foreach_set('vertex_index', np.c_[a, d, c, b].ravel())
        me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4)); me.polygons.foreach_set('loop_total', np.full(n, 4))
        me.update(calc_edges=True)
        ca = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col.ravel())
        me.materials.append(kit.mat_atribut('Teren · pokrivač', 0.95))
        s.kolekcija('Teren').objects.link(bpy.data.objects.new('Teren', me))

    # --- predmeti ----------------------------------------------------------------------------
    def grudva(s, centar, r, mat, spljosti=0.7, hrapavo=0.35, kol='Stijene', podjela=1):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=podjela, radius=r)
        for v in bm.verts:
            v.co *= 1 + hrapavo * noise.noise(v.co * 0.7 + Vector(centar) * 0.13) * 2
            v.co.z *= spljosti
            v.co += Vector(centar)
        m = bpy.data.meshes.new('Kamen'); bm.to_mesh(m); bm.free(); m.materials.append(mat)
        s.kolekcija(kol).objects.link(bpy.data.objects.new('Kamen', m))

    def kuca(s, m, x, z, sx, sy, ang, visina=5.0, zid=(0.80, 0.76, 0.66), krov=(0.50, 0.11, 0.06), sljeme=2.6):
        z0 = s.h_at(x, z) - 0.5; ca, sa = math.cos(ang), math.sin(ang)

        def p(u, v, h): return (x + u * ca - v * sa, -z + u * sa + v * ca, z0 + h)
        m.kutija(x, -z, z0, sx, sy, visina, ang, zid, dno=False)
        u, v = sx / 2 + 0.6, sy / 2 + 0.6
        m.poly([p(-u, -v, visina), p(u, -v, visina), p(u, 0, visina + sljeme), p(-u, 0, visina + sljeme)], krov)
        m.poly([p(u, v, visina), p(-u, v, visina), p(-u, 0, visina + sljeme), p(u, 0, visina + sljeme)], krov)
        for e in (-sx / 2, sx / 2):
            m.poly([p(e, -sy / 2, visina), p(e, sy / 2, visina), p(e, 0, visina + sljeme)], zid)
        for e in np.arange(-sx / 2 + 1.5, sx / 2 - 0.8, 2.4):
            for w in (-sy / 2, sy / 2):
                m.kutija(*p(e, w, 0)[:2], z0 + visina - 2.2, 1.1, 0.16, 1.2, ang, (0.05, 0.09, 0.12))

    def covjek(s, m, x, z, h, boja):
        m.kutija(x, -z, h - s.ZR, 0.55, 0.40, 1.35, s.R.uniform(0, 3.1), boja)
        m.kutija(x, -z, h - s.ZR + 1.4, 0.34, 0.34, 0.34, 0.0, (0.55, 0.32, 0.20))

    def ploha(s, m, poli, boja, iznad=0.3, korak=0.6):
        """popločana površina koja prati teren (parking, plato)"""
        for x in np.arange(min(p[0] for p in poli), max(p[0] for p in poli), korak):
            for z in np.arange(min(p[1] for p in poli), max(p[1] for p in poli), korak):
                if u_poligonu(x + korak / 2, z + korak / 2, poli):
                    m.poly([(a, -b, s.h_at(a, b) + iznad) for a, b in ((x, z), (x, z + korak), (x + korak, z + korak), (x + korak, z))], boja)

    def auto(s, m, x, z, ang, boja):
        h = s.h_at(x, z) + 0.4; ca, sa = math.cos(ang), math.sin(ang)

        def k(u, v, z0, du, dv, visina, c): m.kutija(x + u * ca - v * sa, -z + u * sa + v * ca, h + z0, du, dv, visina, ang, c)
        k(0, 0, 0.35, 4.6, 2.1, 0.8, boja)
        k(-0.3, 0, 1.15, 2.5, 1.9, 0.75, boja)
        k(-0.3, 0, 1.30, 2.55, 1.95, 0.4, (0.04, 0.07, 0.10))
        for u in (-1.5, 1.5):
            for v in (-1.0, 1.0): k(u, v, 0, 0.8, 0.35, 0.7, (0.02, 0.02, 0.02))

    def zauzmi(s, tacke, radijus):
        n = int(math.ceil(radijus / s.S))
        for x, z in tacke:
            i, j = s.indeks(x, z)
            s.zauzeto[max(0, i - n):i + n + 1, max(0, j - n):j + n + 1] = True

    def u_okviru(s, x, z, rub=4.0):
        return s.xs[0] + rub < x < s.xs[-1] - rub and s.zs[0] + rub < z < s.zs[-1] - rub

    def _h0(s, x, z):
        """visina izvornog terena (prije kopanja korita i poravnanja), umanjena za z_ref"""
        fx = (x - s.x0) / s.S; fz = (z - s.z0) / s.S
        j = min(max(int(fx), 0), s.nx - 2); i = min(max(int(fz), 0), s.ny - 2)
        u = min(max(fx - j, 0), 1); v = min(max(fz - i, 0), 1); H = s.H0
        return float(H[i, j] * (1 - u) * (1 - v) + H[i, j + 1] * u * (1 - v) + H[i + 1, j] * (1 - u) * v + H[i + 1, j + 1] * u * v) - s.ZR

    def putevi(s, preskoci=()):
        """Putevi su oni iz oštrog sloja (build/ostro/objekti.json), gradeni istim kodom: ista širina, boja asfalta i makadama, bijele linije
        na glavnim cestama i mostovi preko vode. Tako se cesta na rubu ostrva nastavlja bez prekida i promjene izgleda.
        Putevi koje je skripta ostrva izbacila iz s.pod['ceste'] ili ih navela u preskoci ne crtaju se ni ovdje (crta ih sama)."""
        O = _ostro(); ceste = O['ceste']
        orig = s.pod_ceste0; sad = {id(c) for c in s.pod['ceste'] if c['v'] not in preskoci}
        izbaceni = [c for c in orig if id(c) not in sad]
        kolo = kit.Mreza('Ceste'); oznake = kit.Mreza('Oznake'); mostovi = kit.Mreza('Mostovi')
        iz = [np.array(c['t']) for c in izbaceni if any(s.u_okviru(x, z, -60) for x, z in c['t'])]

        def izbacen(c):
            if not iz: return False
            P = np.array(c['t'])[::max(1, len(c['t']) // 6)]
            for L in iz:
                d = np.min(np.hypot(P[:, None, 0] - L[None, :, 0], P[:, None, 1] - L[None, :, 1]), axis=1)
                if np.mean(d < 6.0) > 0.6: return True
            return False
        n_cesta = 0
        for c in ceste:
            if not any(s.u_okviru(x, z, 0) for x, z in c['t']) and not any(s.u_okviru(*q, 0) for q in zgusni([tuple(a) for a in c['t']], 5.0)): continue
            if izbacen(c): continue
            g = zgusni([tuple(a) for a in c['t']], 5.0); w = c['s'] / 2
            N = []
            for i, (x, z) in enumerate(g):
                ax, az = g[max(0, i - 1)]; bx, bz = g[min(len(g) - 1, i + 1)]
                d = math.hypot(bx - ax, bz - az) or 1.0
                N.append((-(bz - az) / d, (bx - ax) / d))
            boja = kit.boja('staza') if c['v'] in ('footway', 'path', 'steps', 'bridleway') else kit.boja('makadam') if c['makadam'] else kit.boja('asfalt')
            sloj = 0.22 + 0.012 * min(c['s'], 8) + (0.0 if c['makadam'] else 0.03)
            L, R, most = [], [], []
            for (x, z), (nx_, nz_) in zip(g, N):
                lx, lz = x + nx_ * w, z + nz_ * w; rx, rz = x - nx_ * w, z - nz_ * w
                h = max(s._h0(x, z), s._h0(lx, lz), s._h0(rx, rz), s.h_at(x, z), s.h_at(lx, lz), s.h_at(rx, rz)) + sloj
                L.append((lx, -lz, h)); R.append((rx, -rz, h))
                most.append(s._h0(x, z) - s.h_at(x, z) > 0.7)
            nacrtano = False
            for i in range(len(g) - 1):
                if not (s.u_okviru(*g[i], 0) and s.u_okviru(*g[i + 1], 0)): continue
                q = [R[i], R[i + 1], L[i + 1], L[i]]
                a, b, d_ = np.array(q[0]), np.array(q[1]), np.array(q[3])
                if np.cross(b - a, d_ - a)[2] < 0: q = q[::-1]
                kolo.poly(q, boja); nacrtano = True
                if most[i] or most[i + 1]:
                    for S_ in (L, R):
                        a, b = S_[i], S_[i + 1]
                        for s_ in (1, -1):
                            qq = [(a[0], a[1], a[2] - 0.9), (b[0], b[1], b[2] - 0.9), (b[0], b[1], b[2] + 0.05), (a[0], a[1], a[2] + 0.05)]
                            mostovi.poly(qq[::s_], kit.boja('beton'))
                        if c['s'] > 2:
                            ang = math.atan2(b[1] - a[1], b[0] - a[0]); d = math.hypot(b[0] - a[0], b[1] - a[1])
                            mostovi.kutija((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.9, d, 0.18, 0.18, ang, kit.boja('ograda'))
                            mostovi.kutija(a[0], a[1], a[2], 0.2, 0.2, 1.0, ang, kit.boja('ograda'))
            if not nacrtano: continue
            n_cesta += 1
            s.zauzmi([q for q in g if s.u_okviru(*q, 0)], max(2.5, w))
            if c['v'] in ('trunk', 'primary', 'secondary', 'tertiary') and not c['makadam']:
                pts = [((l[0] + r[0]) / 2, (l[1] + r[1]) / 2, l[2]) for l, r in zip(L, R)]
                niz = []
                for q, tacka in zip(pts + [None], list(g) + [None]):
                    if q is not None and s.u_okviru(*tacka, 0): niz.append(q); continue
                    if len(niz) > 1: kit.isprekidana(oznake, niz, 0.02, sir=0.3)
                    niz = []
        C = s.kolekcija('Putevi')
        for m in (kolo, oznake, mostovi): m.objekat(C, kit.mat_atribut('Oštro · ' + m.ime, 0.85))
        log('puteva iz oštrog sloja', n_cesta)

    # --- raslinje ----------------------------------------------------------------------------
    def sadi(s, vrsta, x, z, vel, h=None):
        if not hasattr(s, 'protos'):
            c = s.kolekcija('Prototipovi'); s.protos = kit.prototipovi(c)
            s.sc.view_layers[0].layer_collection.children['Prototipovi'].exclude = True
        v = s.R.randrange(len(s.protos[vrsta]))
        z_ = s.h_at(x, z) - 0.2 if h is None else h - s.ZR
        s.grupe.setdefault((vrsta, v), []).append((x, -z, z_, vel, s.R.uniform(0, 6.28)))

    def _ostro_prototipi(s):
        """isti modeli krošnji i četinara kao u oštrom sloju (ostro_scena.py), da stabla na ostrvu i izvan njega izgledaju isto"""
        if hasattr(s, 'ostro_protos'): return s.ostro_protos
        if not hasattr(s, 'protos'):
            c = s.kolekcija('Prototipovi'); s.protos = kit.prototipovi(c)
            s.sc.view_layers[0].layer_collection.children['Prototipovi'].exclude = True
        D = bpy.data; protos = s.kolekcija('Prototipovi'); vrste = []
        NIJANSE = [(0.09, 0.25, 0.07), (0.13, 0.33, 0.08), (0.17, 0.41, 0.09), (0.22, 0.46, 0.11), (0.29, 0.52, 0.11), (0.37, 0.57, 0.14)]

        def krosnja(ime, dijelovi, materijal):
            c = D.collections.new(ime); protos.children.link(c)
            bm = bmesh.new()
            for x, y, z, r, sz, pod in dijelovi:
                g = bmesh.ops.create_icosphere(bm, subdivisions=pod, radius=r)
                bmesh.ops.scale(bm, vec=(1, 1, sz), verts=g['verts']); bmesh.ops.translate(bm, vec=(x, y, z), verts=g['verts'])
            m = D.meshes.new(ime); bm.to_mesh(m); bm.free(); m.materials.append(materijal)
            c.objects.link(D.objects.new(ime, m))
            return c
        for v, boja in enumerate(NIJANSE):
            r = random.Random(50 + v)
            dij = [(0, 0, 5.0 + r.uniform(-0.4, 0.6), 2.9, 0.86, 2)]
            for j in range(3):
                a = j / 3 * math.tau + r.uniform(-0.5, 0.5)
                dij.append((math.cos(a) * 1.9, math.sin(a) * 1.9, 4.0 + r.uniform(-0.5, 1.3), r.uniform(1.6, 2.1), 0.85, 1))
            vrste.append(krosnja('Krošnja %d' % v, dij, kit.mat_boja('Oštro · krošnja %d' % v, boja, 0.88)))
        for v, (boja, sir) in enumerate((((0.09, 0.26, 0.13), 2.6), ((0.13, 0.31, 0.11), 3.0))):
            c = D.collections.new('Četinar %d' % v); protos.children.link(c)
            bm = bmesh.new()
            for r_, z_, hh in ((sir, 1.2, 4.2), (sir * 0.75, 3.6, 3.8), (sir * 0.5, 5.8, 3.4)): kit._cyl(bm, (0, 0, z_), r_, hh, 8, 0.1)
            kit._obj(c, 'Četinar %d' % v, bm, [kit.mat_boja('Oštro · četinar %d' % v, boja, 0.88)])
            vrste.append(c)
        s.ostro_protos = vrste
        return vrste

    def suma(s, korak=4.9, uslov=None, cetinari=0.08):
        """Stabla su ona iz oštrog sloja (build/ostro/stabla.npz): ista mjesta, veličine i modeli kao izvan ostrva, pa se na rubu
        nastavljaju bez razlike u gustini. uslov(x, z, i, j) vraća množilac veličine ili 0 za bez stabla; korak i cetinari se ne koriste."""
        O = _ostro(); st = O['stabla']; vrste = s._ostro_prototipi()
        SX, SZ, SVEL, SVRSTA, SPOC = st['x'], st['z'], st['vel'], st['vrsta'], st['poc']; kol_ = int(st['kol']); kanta = float(st['kanta'])
        red_ = (len(SPOC) - 1) // kol_
        bb = (s.xs[0] + 2, s.zs[0] + 2, s.xs[-1] - 2, s.zs[-1] - 2)
        j0 = max(0, int((bb[0] - O['x0']) // kanta)); j1 = min(kol_ - 1, int((bb[2] - O['x0']) // kanta))
        i0 = max(0, int((bb[1] - O['z0']) // kanta)); i1 = min(red_ - 1, int((bb[3] - O['z0']) // kanta))
        dij = [np.arange(SPOC[i * kol_ + j0], SPOC[i * kol_ + j1 + 1]) for i in range(i0, i1 + 1) if j1 >= j0]
        if not dij: return
        n = np.concatenate(dij); x = SX[n].astype(np.float64); z = SZ[n].astype(np.float64)
        m = (x >= bb[0]) & (x <= bb[2]) & (z >= bb[1]) & (z <= bb[3])
        n, x, z = n[m], x[m], z[m]
        vel = SVEL[n] / 100.0; vrsta = SVRSTA[n]; grupe = {}
        for k in range(len(n)):
            i, j = s.indeks(x[k], z[k])
            if s.zauzeto[i, j]: continue
            f = uslov(x[k], z[k], i, j) if uslov else 1.0
            if not f: continue
            grupe.setdefault(int(vrsta[k]), []).append((float(x[k]), -float(z[k]), s.h_at(x[k], z[k]) - 0.6, float(vel[k]) * f, float(np.mod(x[k] * 12.9898 + z[k] * 78.233, math.tau))))
        for v, lista in grupe.items():
            kit.instance_na_tackama(s.kolekcija('Vegetacija'), 'Oštra stabla %d' % v, lista, vrste[v])
        log('stabala iz oštrog sloja', sum(len(l) for l in grupe.values()))

    def zavrsi(s):
        for (vrsta, v), lista in s.grupe.items():
            kit.instance_na_tackama(s.kolekcija('Vegetacija'), '%s %d' % (vrsta, v), lista, s.protos[vrsta][v])
        log('stabala i grmova', sum(len(l) for l in s.grupe.values()))
        kit.svjetlo(s.sc, s.k['sunce'])
        bpy.ops.wm.save_as_mainfile(filepath=izlaz(s.ime, 'scena.blend'))
        log('spremljeno')
