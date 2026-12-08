"""Zajednički dijelovi seoskih ostrva: okolne kuće iz OSM-a i Microsoftovih tlocrta, zelenilo i zastave."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import kit, u_poligonu, zgusni

KORIJEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ZIDOVI = ((0.82, 0.78, 0.68), (0.88, 0.86, 0.80), (0.74, 0.58, 0.40), (0.80, 0.68, 0.52), (0.62, 0.30, 0.20))
KROVOVI = ((0.50, 0.11, 0.06), (0.42, 0.10, 0.06), (0.30, 0.09, 0.06), (0.16, 0.14, 0.14))


def pravougaonik(poli):
    """najmanji opisani pravougaonik: (x, z, duža strana, kraća, ugao u Blenderu)"""
    p = np.array(poli, float)
    najbolji = None
    for a, b in zip(poli, poli[1:] + poli[:1]):
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.5: continue
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        c, s = math.cos(t), math.sin(t)
        u = p[:, 0] * c + p[:, 1] * s; v = -p[:, 0] * s + p[:, 1] * c
        A = (u.max() - u.min()) * (v.max() - v.min())
        if najbolji is None or A < najbolji[0]:
            um, vm = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
            najbolji = (A, um * c - vm * s, um * s + vm * c, u.max() - u.min(), v.max() - v.min(), t)
    _, x, z, du, dv, t = najbolji
    if dv > du: du, dv, t = dv, du, t + math.pi / 2
    return x, z, du, dv, -t


def tlocrti(o):
    ms = os.path.join(KORIJEN, 'data', 'opcina', 'ms-%s.json' % o.ime)
    dodatni = [k['points'] for k in json.load(open(ms, encoding='utf-8'))] if os.path.exists(ms) else []
    return [p[:-1] if p[0] == p[-1] else p for p in o.pod['zgrade'] if all(o.u_okviru(x, z, 6) for x, z in p)] + dodatni


def kuce(o, preskoci=()):
    """okolne kuće; preskoci = [(x, z, r)] krugovi u kojima se crta poseban objekat"""
    m = kit.Mreza('Kuće')
    for poli in tlocrti(o):
        x, z, du, dv, ang = pravougaonik([tuple(p) for p in poli])
        if du < 3 or any(math.hypot(x - a, z - b) < r for a, b, r in preskoci): continue
        o.kuca(m, x, z, du, dv, ang, visina=o.R.uniform(3.2, 3.8) if du * dv < 70 else o.R.uniform(4.8, 5.8),
               zid=o.R.choice(ZIDOVI), krov=o.R.choice(KROVOVI), sljeme=min(2.8, 0.22 * dv + 0.7))
        o.zauzmi([(x + math.cos(ang) * a - math.sin(ang) * b, z - math.sin(ang) * a - math.cos(ang) * b)
                  for a in np.arange(-du / 2, du / 2 + 1, 1.5) for b in np.arange(-dv / 2, dv / 2 + 1, 1.5)], 1.5)
    m.objekat(o.kolekcija('Kuće'), kit.mat_atribut(o.ime + ' · kuće', 0.85))


def zelenilo(o, slobodno=(), korak=4.6, vocnjaci=260):
    """šuma po pokrivaču, a u naselju rijetka stabla i grmovi; slobodno = poligoni bez raslinja"""
    for poli in slobodno:
        xs = [p[0] for p in poli]; zs = [p[1] for p in poli]
        o.zauzmi([(x, z) for x in np.arange(min(xs) - 3, max(xs) + 3, 1.5) for z in np.arange(min(zs) - 3, max(zs) + 3, 1.5)
                  if u_poligonu(x, z, list(poli)) or min(math.hypot(x - a, z - b) for a, b in zgusni(list(poli) + [poli[0]], 1.5)) < 3], 1.0)
    o.suma(korak, lambda x, z, i, j: 1.0 if o.C[i, j] == 10 else 0.7, cetinari=0.05)
    for _ in range(vocnjaci):
        x = o.R.uniform(o.xs[0] + 5, o.xs[-1] - 5); z = o.R.uniform(o.zs[0] + 5, o.zs[-1] - 5)
        i, j = o.indeks(x, z)
        if not o.zauzeto[i, j] and o.C[i, j] != 80:
            o.sadi('grm' if o.R.random() < 0.65 else 'listopadno', x, z, o.R.uniform(0.35, 0.7))


def ravnaj(o, cx, cz, r0, r1):
    """zaravni teren oko objekta: ravno do r0, blagi prelaz do r1; vraća nadmorsku visinu zaravni"""
    from ostrvo import glatko
    d = np.hypot(o.X - cx, o.Z - cz)
    h = float(np.median(o.H[d < r0]))
    f = glatko((r1 - d) / (r1 - r0))
    o.H = o.H * (1 - f) + h * f
    return h


def zastava(o, m, x, z, h, visina=7.0, boje=((0.03, 0.08, 0.35), (0.80, 0.62, 0.05))):
    """jarbol sa zastavom (bez grba i natpisa); h = nadmorska visina podnožja"""
    m.kutija(x, -z, h - o.ZR, 0.12, 0.12, visina, 0.0, (0.65, 0.66, 0.68))
    for i, c in enumerate(boje):
        m.kutija(x + 0.75, -z, h - o.ZR + visina - 0.5 - 0.45 * i, 1.35, 0.05, 0.45, 0.0, c)
