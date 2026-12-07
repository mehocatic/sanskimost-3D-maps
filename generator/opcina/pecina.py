"""Zajednički dijelovi ostrva s pećinama: stijena s otvorom i tunelom, voda, drvenina, table.

Okvir stijene: u = udesno za posmatrača okrenutog prema stijeni, d = u dubinu stijene, h = nadmorska visina.
"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import kit, glatko, mijesaj, zgusni

DRVO = [(0.34, 0.22, 0.10), (0.28, 0.18, 0.08), (0.40, 0.27, 0.13)]
GREDA = (0.17, 0.10, 0.045)
MAHOVINA = (0.07, 0.15, 0.025)


class Okvir:
    def __init__(s, ox, oz, fx, fz):
        """O = sredina podnožja; (fx, fz) = smjer u koji stijena gleda"""
        L = math.hypot(fx, fz); s.ox, s.oz = ox, oz
        s.f = (fx / L, fz / L); s.r = (s.f[1], -s.f[0])

    def xz(s, u, d):
        return s.ox + s.r[0] * u - s.f[0] * d, s.oz + s.r[1] * u - s.f[1] * d

    def ud(s, x, z):
        return (x - s.ox) * s.r[0] + (z - s.oz) * s.r[1], -((x - s.ox) * s.f[0] + (z - s.oz) * s.f[1])


def boja_vapnenca(p, v, sloj=None):
    """siv vapnenac s tamnim okomitim prugama, oker mrljama i mahovinom; v = 0 (dno) .. 1 (vrh)"""
    q = Vector(p)
    c = mijesaj((0.17, 0.17, 0.15), (0.47, 0.45, 0.38), 0.5 + 1.2 * noise.noise(q * 0.09) + 0.5 * noise.noise(q * 0.31))
    c = mijesaj(c, (0.42, 0.28, 0.12), (noise.noise(Vector((q.x * 0.07, q.y * 0.07, q.z * 0.05)) + Vector((11, 3, 5))) - 0.12) * 2.6)
    c = mijesaj(c, (0.055, 0.06, 0.055), (noise.noise(Vector((q.x * 0.45, q.y * 0.45, q.z * 0.045))) - 0.08) * 2.8)
    if sloj is not None:
        c = mijesaj(c, (0.07, 0.07, 0.06), 0.55) if sloj % 1.0 > 0.72 else mijesaj(c, (0.55, 0.53, 0.46), 0.35 * (sloj % 1.0 < 0.2))
    zelen = noise.noise(q * 0.12 + Vector((3, 17, 9))) + (0.22 - v) * 0.35 + max(0.0, v - 0.84) * 3.0
    return mijesaj(c, MAHOVINA, (zelen - 0.2) * 3.2)


def litica(o, okv, pod, u0, u1, vrh, dubina, otvor=None, tunel=12.0, boja=boja_vapnenca, kapa=18.0, hrapavo=1.0, ime='Litica'):
    """
    Stijena od u0 do u1: vrh(u) nadmorska visina ruba, dubina(u, h) položaj lica (m u dubinu).
    otvor = (pola_fn(h), sredina_fn(h), visina): otvor u stijeni od poda do pod + visina, sužava se prema vrhu.
    Vraća tačke po licu (za grmlje na policama).
    """
    KORAK = 0.55
    if otvor:
        pola, sred, vis = otvor
        Hh = pod + vis; uc = sred(Hh)
    else:
        Hh = pod + 0.5 * (min(vrh(u0), vrh(u1)) - pod); uc = (u0 + u1) / 2; vis = Hh - pod
    N1 = max(2, int((uc - u0) / KORAK)); N2 = max(2, int((u1 - uc) / KORAK))
    dno = pod - 2.0

    def rubovi(h):
        if not otvor or h >= Hh - 1e-6: return (sred(Hh), sred(Hh)) if otvor else (uc, uc)
        w = max(pola(max(h, pod)), 0.0); c = sred(max(h, pod))
        return c - w, c + w

    def tacka_lica(u, h, v):
        mirno = 1.0
        if otvor:
            a, b = rubovi(min(h, Hh))
            rub = min(abs(u - a), abs(u - b)) if h < Hh else math.hypot(u - uc, h - Hh)
            mirno = min(1.0, rub / 2.5)
        x, z = okv.xz(u, 0)
        n = 1.5 * noise.noise(Vector((x * 0.11, z * 0.11, h * 0.07))) + 0.7 * noise.noise(Vector((x * 0.37, z * 0.37, h * 0.27)))
        n += 1.8 * noise.noise(Vector((x * 0.16, z * 0.16, h * 0.015 + 4))) + 0.8 * max(0.0, 1 - abs(noise.noise(Vector((x * 0.14, z * 0.14, h * 0.05 + 9)))) / 0.22)
        sloj = h / 2.7 + 0.9 * noise.noise(Vector((x * 0.05, z * 0.05, 0)))          # police: tvrđi slojevi strše
        n -= 0.75 * min(1.0, max(0.0, (0.45 - sloj % 1.0) * 5.0)) * min(1.0, (sloj % 1.0) * 8.0)
        d = dubina(u, h) + n * hrapavo * mirno
        x, z = okv.xz(u, d)
        return o.P(x, z, h + 0.5 * noise.noise(Vector((u * 0.6, h * 0.6, 2.0))) * mirno), d

    redovi, visine = [], []
    NL = max(8, int((Hh - dno) / KORAK))
    for i in range(NL + 1):
        h = dno + (Hh - dno) * i / NL
        a, b = rubovi(h)
        redovi.append(list(np.linspace(u0, a, N1 + 1)) + list(np.linspace(b, u1, N2 + 1)))
        visine.append([h] * (N1 + N2 + 2))
    NG = max(6, int((max(vrh(u) for u in np.linspace(u0, u1, 30)) - Hh) / KORAK))
    kolone = redovi[-1]
    for i in range(1, NG + 1):
        redovi.append(kolone)
        visine.append([Hh + (max(vrh(u), Hh + 0.6) - Hh) * i / NG for u in kolone])

    verts, boje, police = [], [], []
    M = N1 + N2 + 2
    for ir, (red, hs) in enumerate(zip(redovi, visine)):
        for ik, (u, h) in enumerate(zip(red, hs)):
            top = max(vrh(u), Hh + 0.6)
            v = min(max((h - pod) / (top - pod), 0), 1)
            p, d = tacka_lica(u, h, v)
            verts.append(p); boje.append(boja(p, v))
            if ir % 7 == 4 and ik % 5 == 2 and v > 0.3:
                x, z = okv.xz(u, d - 0.4); police.append((x, z, h, v))
    faces = []
    for ir in range(len(redovi) - 1):
        for ik in range(M - 1):
            if ik == N1: continue        # preko otvora se ne spaja (iznad njega su dvije kolone na istom mjestu)
            a = ir * M + ik
            faces.append((a, a + 1, a + M + 1, a + M))
    mat = kit.mat_atribut(o.ime + ' · stijena', 0.95)
    o.objekat_boje(ime, verts, faces, boje, mat, 'Litica')

    # kapa: od ruba stijene unazad do prirodnog terena, obrasla
    NK = 9
    verts, boje = [], []
    for ik, u in enumerate(kolone):
        top = visine[-1][ik]
        p0, d0 = tacka_lica(u, top, 1.0)
        db = max(kapa, d0 + 4.0)
        xb, zb = okv.xz(u, db)
        hb = o.h_at(xb, zb) + o.ZR - 0.6
        for j in range(NK + 1):
            t = j / NK
            d = d0 + (db - d0) * t
            x, z = okv.xz(u, d)
            h = top + (hb - top) * t + 1.4 * noise.noise(Vector((x * 0.15, z * 0.15, 7))) * math.sin(math.pi * t)
            p = p0 if j == 0 else o.P(x, z, h)
            verts.append(p)
            c = mijesaj((0.09, 0.19, 0.04), (0.15, 0.30, 0.07), 0.5 + noise.noise(Vector((x * 0.2, z * 0.2, 1))))
            boje.append(mijesaj(c, boja(p, 1.0), (noise.noise(Vector((x * 0.13, z * 0.13, 3))) - 0.1) * 2.5 + (0.25 - t) * 2.0))
            if j >= 1 and ik % 3 == j % 3:
                police.append((x, z, h, 1.0 + t))
    faces = [(i * (NK + 1) + j, i * (NK + 1) + j + 1, (i + 1) * (NK + 1) + j + 1, (i + 1) * (NK + 1) + j)
             for i in range(len(kolone) - 1) for j in range(NK) if kolone[i + 1] - kolone[i] > 1e-6]
    o.objekat_boje(ime + ' · kapa', verts, faces, boje, mat, 'Litica')
    # bočne strane, da se ne vidi unutrašnjost ljuske
    for kraj, u, van in ((0, u0, -2.5), (M - 1, u1, 2.5)):
        lice = [tacka_lica(u, visine[ir][kraj], 0) for ir in range(len(redovi))]
        verts, boje = [], []
        for ir, (p, d) in enumerate(lice):
            h = visine[ir][kraj]
            x, z = okv.xz(u + van, max(kapa, d + 4.0))
            nazad = o.P(x, z, min(h, o.h_at(x, z) + o.ZR - 0.4))      # kraj stijene se spušta u teren
            verts += [p, nazad]
            boje += [boja(p, 0.5), boja(nazad, 0.9)]
        o.objekat_boje(ime + ' · bok', verts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(lice) - 1)], boje, mat, 'Litica')

    if otvor:
        _tunel(o, okv, pod, otvor, dubina, tunel, rubovi, boja, ime)
    return police


def _tunel(o, okv, pod, otvor, dubina, duzina, rubovi, boja, ime):
    pola, sred, vis = otvor
    Hh = pod + vis
    NL = max(8, int((Hh - pod + 2) / 0.55))
    hs = [pod - 2.0 + (Hh - pod + 2.0) * i / NL for i in range(NL + 1)]
    obris = [(rubovi(h)[0], h) for h in hs] + [(rubovi(h)[1], h) for h in reversed(hs[:-1])]
    uc = sred(pod)
    K = 14
    verts, boje = [], []
    for k_ in range(K + 1):
        t = k_ / K
        s = 1 - 0.38 * t
        for u, h in obris:
            n = noise.noise(Vector((u * 0.25, h * 0.25, t * 4))) * 2.2 * min(1.0, t * 3)
            uu = uc + (u - uc) * s + n
            hh = pod + (h - pod) * s + n * 0.6 if h > pod else h
            d = dubina(u, h) + duzina * t
            x, z = okv.xz(uu, d)
            p = o.P(x, z, hh)
            verts.append(p)
            boje.append(mijesaj(mijesaj(boja(p, 0.35), (0.04, 0.035, 0.025), 0.35), (0.002, 0.002, 0.002), min(1.0, 0.25 + t * 2.8) ** 0.8))
    M = len(obris)
    faces = [(k_ * M + i, (k_ + 1) * M + i, (k_ + 1) * M + i + 1, k_ * M + i + 1) for k_ in range(K) for i in range(M - 1)]
    faces.append(tuple(K * M + i for i in range(M)))
    o.objekat_boje(ime + ' · tunel', verts, faces, boje, kit.mat_atribut(o.ime + ' · tunel', 1.0), 'Litica')
    # pod pećine: šljunak i zemlja, sve tamniji
    verts, boje = [], []
    for k_ in range(K + 1):
        t = k_ / K
        s = 1 - 0.30 * t
        a, b = rubovi(pod)
        for j in range(9):
            u = uc + (a + (b - a) * j / 8 - uc) * s
            x, z = okv.xz(u, dubina(u, pod) + duzina * t - (1.5 if k_ == 0 else 0))
            verts.append(o.P(x, z, pod + 0.05 + 0.25 * noise.noise(Vector((x * 0.3, z * 0.3, 0)))))
            c = mijesaj((0.20, 0.14, 0.08), (0.30, 0.23, 0.14), 0.5 + noise.noise(Vector((x * 0.4, z * 0.4, 2))))
            boje.append(mijesaj(c, (0.008, 0.007, 0.005), min(1.0, t * 1.7)))
    faces = [(k_ * 9 + j, k_ * 9 + j + 1, (k_ + 1) * 9 + j + 1, (k_ + 1) * 9 + j) for k_ in range(K) for j in range(8)]
    o.objekat_boje(ime + ' · pod', verts, faces, boje, kit.mat_atribut(o.ime + ' · pod pećine', 1.0), 'Litica')


def mat_vode(o, ime, sjaj=0.08):
    mat = kit.mat_atribut(o.ime + ' · ' + ime, 0.08)
    nt = mat.node_tree; bsdf = nt.nodes.get('Principled BSDF')
    nt.links.new(next(n for n in nt.nodes if n.type == 'ATTRIBUTE').outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = sjaj
    return mat


def kamenje(o, tacke, rmin, rmax, boje=((0.30, 0.29, 0.23), (0.19, 0.19, 0.16), (0.40, 0.38, 0.30), (0.09, 0.15, 0.04)), uronjeno=0.2):
    mats = [kit.mat_boja('%s · kamen %.2f %.2f' % (o.ime, c[0], c[1]), c, 0.95) for c in boje]
    for x, z, h in tacke:
        r = o.R.uniform(rmin, rmax)
        o.grudva((x, -z, h - o.ZR + r * uronjeno), r, mats[o.R.randrange(len(mats))], 0.65, 0.45)


# --- drvenina ---------------------------------------------------------------------------------
def greda(m, a, b, sirina, visina, boja):
    """kosa greda između dvije tačke u Blender koordinatama (donja strana ide od a do b)"""
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-3
    ox, oy = -dy / L * sirina / 2, dx / L * sirina / 2
    q = [(a[0] - ox, a[1] - oy, a[2]), (b[0] - ox, b[1] - oy, b[2]), (b[0] + ox, b[1] + oy, b[2]), (a[0] + ox, a[1] + oy, a[2])]
    t = [(x, y, z + visina) for x, y, z in q]
    m.poly(t, boja); m.poly(q[::-1], boja)
    for i in range(4): m.poly([q[i], q[(i + 1) % 4], t[(i + 1) % 4], t[i]], boja)


def ograda(o, m, tacke, visina=1.1, razmak=2.0, boja=DRVO[1]):
    """drvena ograda (stubići, rukohvat, srednja letva); tacke = [(x, z, h nadmorska)]"""
    for (ax, az, ah), (bx, bz, bh) in zip(tacke[:-1], tacke[1:]):
        n = max(1, round(math.hypot(bx - ax, bz - az) / razmak))
        for i in range(n + 1):
            f = i / n; x, z, h = ax + (bx - ax) * f, az + (bz - az) * f, ah + (bh - ah) * f
            m.kutija(x, -z, h - o.ZR - 0.2, 0.18, 0.18, visina + 0.3, math.atan2(-(bz - az), bx - ax), GREDA)
        for dh in (visina, visina * 0.55):
            greda(m, (ax, -az, ah - o.ZR + dh), (bx, -bz, bh - o.ZR + dh), 0.13, 0.12, boja)


def most(o, m, a, b, h, sirina=2.0, luk=0.35):
    """drveni mostić s daskama i ogradom od a=(x,z) do b na visini h"""
    ax, az = a; bx, bz = b; L = math.hypot(bx - ax, bz - az); n = int(L / 0.45)
    ang = math.atan2(-(bz - az), bx - ax)
    nx_, nz_ = -(bz - az) / L, (bx - ax) / L

    def visina(f): return h + luk * math.sin(math.pi * f)
    for i in range(n):
        f = (i + 0.5) / n
        m.kutija(ax + (bx - ax) * f, -(az + (bz - az) * f), visina(f) - o.ZR - 0.12, L / n * 0.9, sirina, 0.12, ang,
                 mijesaj(DRVO[o.R.randrange(3)], MAHOVINA, o.R.uniform(-0.2, 0.5)))
    for s in (-1, 1):
        rub = [(ax + (bx - ax) * i / 6 + nx_ * s * sirina / 2, az + (bz - az) * i / 6 + nz_ * s * sirina / 2, visina(i / 6)) for i in range(7)]
        ograda(o, m, rub, 1.05, 2.4)
        for p0, p1 in zip(rub[:-1], rub[1:]):
            greda(m, (p0[0], -p0[1], p0[2] - o.ZR - 0.36), (p1[0], -p1[1], p1[2] - o.ZR - 0.36), 0.22, 0.24, GREDA)


def stepenice(o, m, a, b, ha, hb, sirina=1.8, ograde=(-1, 1)):
    """drvene stepenice od a (niže) do b"""
    ax, az = a; bx, bz = b; L = math.hypot(bx - ax, bz - az)
    n = max(3, int(abs(hb - ha) / 0.18)); ang = math.atan2(-(bz - az), bx - ax)
    nx_, nz_ = -(bz - az) / L, (bx - ax) / L
    for i in range(n):
        f = (i + 0.5) / n
        x, z = ax + (bx - ax) * f, az + (bz - az) * f
        h = ha + (hb - ha) * (i + 1) / n
        m.kutija(x, -z, h - o.ZR - 0.35, L / n + 0.06, sirina, 0.35, ang, DRVO[i % 3])
    for s in ograde:
        ograda(o, m, [(ax + (bx - ax) * i / 4 + nx_ * s * sirina / 2, az + (bz - az) * i / 4 + nz_ * s * sirina / 2, ha + (hb - ha) * i / 4) for i in range(5)])


def natpis(o, red, x, z, h, smjer, velicina, sirina, rgb):
    """slova na uspravnoj plohi koja gleda u smjer (fx, fz)"""
    c = bpy.data.curves.new('Natpis ' + red, 'FONT'); c.body = red; c.size = velicina
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.03; c.offset = velicina * 0.02
    ob = bpy.data.objects.new('Natpis ' + red, c); o.kolekcija('Table').objects.link(ob)
    ob.location = (x, -z, h - o.ZR); ob.rotation_euler = (math.pi / 2, 0, math.atan2(smjer[0], smjer[1]))
    bpy.context.view_layer.update()
    if ob.dimensions.x > sirina: s = sirina / ob.dimensions.x; ob.scale = (s, s, 1)
    c.materials.append(kit.mat_boja('Natpis %.2f %.2f %.2f' % tuple(rgb), rgb, 0.5, emit=0.15))


def tabla(o, m, x, z, smjer, redovi, sirina=3.2, ploca=(0.60, 0.52, 0.36), slova=(0.05, 0.10, 0.03), krov=False, visina=1.2):
    """tabla na dva stuba okrenuta prema smjeru (fx, fz); redovi = lista natpisa"""
    L = math.hypot(*smjer); fx, fz = smjer[0] / L, smjer[1] / L
    rx, rz = fz, -fx
    h0 = o.h_at(x, z) + o.ZR; ang = math.atan2(-rz, rx)
    vp = 0.55 * len(redovi) + 0.35
    for s in (-1, 1):
        m.kutija(x + rx * s * sirina / 2, -(z + rz * s * sirina / 2), h0 - o.ZR - 0.3, 0.22, 0.22, visina + vp + 0.45, ang, GREDA)
    m.kutija(x, -z, h0 - o.ZR + visina, sirina, 0.14, vp, ang, ploca)
    for i, red in enumerate(redovi):
        natpis(o, red, x + fx * 0.11, z + fz * 0.11, h0 + visina + vp - 0.45 - 0.55 * i, (fx, fz), 0.5 if i == 0 else 0.38, sirina - 0.3, slova)
        natpis(o, red, x - fx * 0.11, z - fz * 0.11, h0 + visina + vp - 0.45 - 0.55 * i, (-fx, -fz), 0.5 if i == 0 else 0.38, sirina - 0.3, slova)
    if krov:
        for s in (-1, 1):
            q = [(x + rx * a * (sirina / 2 + 0.4) + fx * s * b, -(z + rz * a * (sirina / 2 + 0.4) + fz * s * b), h0 - o.ZR + visina + vp + 0.65 - c)
                 for a, b, c in ((-1, 0, 0), (1, 0, 0), (1, 0.75, 0.35), (-1, 0.75, 0.35))]
            m.poly(q, (0.24, 0.12, 0.06))


def zaklanja(o, x, z, vrh_stabla, mete, azimuti, el=38.0, pola=9.0):
    """da li bi stablo vrha vrh_stabla (nadm.) zaklonilo neku metu (x, z, h) u pogledu s tih azimuta"""
    t = math.tan(math.radians(el))
    for mx, mz, mh in mete:
        for az in azimuti:
            kx, kz = math.sin(math.radians(az)), -math.cos(math.radians(az))
            s = (x - mx) * kx + (z - mz) * kz
            bok = abs((x - mx) * kz - (z - mz) * kx)
            if s > -2 and bok < pola and vrh_stabla > mh + max(s, 0) * t: return True
    return False


def meko(X, Z, poli, rub=1.6):
    """0..1 unutar poligona s mekim rubom, da njive i platoi nemaju nazubljene ivice"""
    from ostrvo import u_poligonu, udaljenost
    xs_ = [p[0] for p in poli]; zs_ = [p[1] for p in poli]
    m = (X >= min(xs_) - rub) & (X <= max(xs_) + rub) & (Z >= min(zs_) - rub) & (Z <= max(zs_) + rub)
    d = udaljenost(X, Z, list(poli) + [poli[0]])
    f = np.zeros(X.shape)
    for i, j in zip(*np.nonzero(m)):
        s = d[i, j] if u_poligonu(X[i, j], Z[i, j], poli) else -d[i, j]
        f[i, j] = min(max(0.5 + s / (2 * rub), 0.0), 1.0)
    return f


def oboji(col, f, boja):
    """pretapa boju tla u mjeri f; boja može biti trojka ili polje (ny, nx, 3)"""
    col[..., :3] = col[..., :3] * (1 - f[..., None]) + np.asarray(boja) * f[..., None]


def ocisti(o, okv, u0, u1, d0, d1):
    """ukloni posađeno raslinje iz zadanog dijela okvira stijene (otvor pećine ostaje čist)"""
    def unutra(t):
        u, d = okv.ud(t[0], -t[1]); return u0 < u < u1 and d0 < d < d1
    for kljuc in o.grupe: o.grupe[kljuc] = [t for t in o.grupe[kljuc] if not unutra(t)]


def plato(o, m, poli, boja, iznad=0.18, prstenova=24):
    """makadamski plato glatkih rubova (o.ploha ih pravi nazubljene): prstenovi od težišta do ruba poligona"""
    rub = []
    for a, b in zip(poli, poli[1:] + poli[:1]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.2))
        rub += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    cx, cz = sum(p[0] for p in poli) / len(poli), sum(p[1] for p in poli) / len(poli)

    def t(p, k):
        x, z = cx + (p[0] - cx) * k / prstenova, cz + (p[1] - cz) * k / prstenova
        return (x, -z, o.h_at(x, z) + iznad)
    for a, b in zip(rub, rub[1:] + rub[:1]):
        for k in range(prstenova):
            c = [t(a, k), t(b, k), t(b, k + 1), t(a, k + 1)] if k else [t(a, 0), t(b, 1), t(a, 1)]
            gore = (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) > 0
            m.poly(c if gore else c[::-1], boja)
