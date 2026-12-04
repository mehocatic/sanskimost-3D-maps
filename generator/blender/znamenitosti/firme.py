# Faza znamenitosti (generator): firme u poslovnoj zoni Šejkovača (oko CNC LAB-a), po Google satelitu
# i Street Viewu. Svaka se gradi na svom pravom OSM tlocrtu prema zapisu u konfiguraciji (firme.popis):
# boje zidova i krova, pojasevi, prozori, ulaz s nadstrešnicom, natpis okrenut cesti, a uz halu
# zastave, pilon, auta, palete, mašine, ograda s transparentima, silosi, pumpe i antena.
import bpy, os, sys, math, random
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); K = k['firme']
tlocrti = {b['id']: b['points'] for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
STAKLO = (0.10, 0.16, 0.23); BIJELO = (0.86, 0.87, 0.86); METAL = (0.62, 0.64, 0.66); GUMA = (0.04, 0.04, 0.045)
AUTA = [(0.05, 0.06, 0.08), (0.75, 0.76, 0.78), (0.52, 0.05, 0.05), (0.06, 0.14, 0.35), (0.22, 0.24, 0.27)]

col = D.collections.new('Firme · Šejkovača'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0

def tekst(ime, red, mjesto, normala, visina, sirina, boja):
    """natpis na zidu s vanjskom normalom; sužava se da stane u zadanu širinu"""
    c = D.curves.new(ime, 'FONT'); c.body = red; c.size = visina
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.04; c.offset = visina * 0.018
    ob = D.objects.new(ime, c); col.objects.link(ob)
    ob.location = mjesto; ob.rotation_euler = (math.pi / 2, 0, math.atan2(normala.x, -normala.y))
    bpy.context.view_layer.update()
    if ob.dimensions.x > sirina: s = sirina / ob.dimensions.x; ob.scale = (s, s, 1)
    c.materials.append(kit.mat_boja('Natpis · %.2f %.2f %.2f' % boja, boja, 0.5))

def obuhvat(P):
    """najmanji opisani pravougaonik: (centar, osa duž dulje strane, duljina, širina, udio tlocrta)"""
    A = abs(sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P)))) / 2
    naj = None
    for i in range(len(P)):
        d = P[i] - P[i - 1]
        if d.length < 0.5: continue
        u = d.normalized(); v = Vector((-u.y, u.x))
        a = [p.dot(u) for p in P]; b = [p.dot(v) for p in P]
        pov = (max(a) - min(a)) * (max(b) - min(b))
        if naj is None or pov < naj[0]:
            c = u * ((max(a) + min(a)) / 2) + v * ((max(b) + min(b)) / 2)
            La, Lb = max(a) - min(a), max(b) - min(b)
            naj = (pov, c, u, La, Lb) if La >= Lb else (pov, c, v, Lb, La)
    pov, c, u, L, W = naj
    return c, u, L, W, A / pov

def firma(f):
    pts = f.get('tlocrt') or tlocrti.get(f['osm'])
    if not pts: log('nema tlocrta', f['ime']); return
    P = [Vector((x, -z)) for x, z in pts]
    if (P[0] - P[-1]).length < 0.1: P.pop()
    if sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P))) < 0: P.reverse()
    z0 = min(zt(p.x, p.y) for p in P); H = f['visina']
    zid = f.get('zid', BIJELO); krov = f.get('krov', METAL)
    m = kit.Mreza('Firma · ' + f['ime'])
    def ploha(a, b, za, zb, rgb, van=0.0):
        d = (b - a).normalized(); n = Vector((d.y, -d.x)) * van; p, q = a + n, b + n
        m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
    # pročelje: najdulji zid okrenut prema cesti
    cilj = Vector((f['prema'][0], -f['prema'][1])); sred = sum(P, Vector((0, 0))) / len(P)
    sm = (cilj - sred).normalized()
    def ocjena(i):
        d = P[(i + 1) % len(P)] - P[i]
        return d.length * max(0.0, Vector((d.y, -d.x)).normalized().dot(sm)) ** 2
    fi = max(range(len(P)), key=ocjena)
    fa, fb = P[fi], P[(fi + 1) % len(P)]; fu = (fb - fa).normalized(); fn = Vector((fu.y, -fu.x)); fL = (fb - fa).length
    fc = (fa + fb) / 2; fang = math.atan2(fu.y, fu.x)
    def uv(u, v):                      # lokalno uz pročelje: u duž zida, v prema cesti
        p = fc + fu * u + fn * v; return p.x, p.y
    # zidovi, sokl, pojasevi i prozori
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; L = (b - a).length
        if L < 0.3: continue
        ploha(a, b, -0.6, H, zid)
        ploha(a, b, -0.6, f.get('sokl', 0.5), f.get('sokl_boja', (0.30, 0.31, 0.33)), 0.04)
        for za, zb, rgb in f.get('pojasevi', []): ploha(a, b, za, zb, rgb, 0.07)
        ud = (b - a) / L
        for za, zb, razmak, sir in f.get('prozori', []):
            n = int(L / razmak)
            for j in range(n):
                c = a + ud * (L * (j + 0.5) / n)
                ploha(c - ud * sir / 2, c + ud * sir / 2, za, zb, STAKLO, 0.12)
    # krov: ravan s atikom, na dvije vode ili lučni (preko opisanog pravougaonika)
    c, u, L, W, udio = obuhvat(P); v = Vector((-u.y, u.x))
    oblik = f.get('krov_oblik', 'ravan')
    if oblik != 'ravan' and udio > 0.8:
        vis = f.get('krov_visina', 1.8)
        profil = [(-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)] if oblik == 'dvije_vode' else \
                 [(math.cos(math.pi * (1 - i / 8)), math.sin(math.pi * i / 8)) for i in range(9)]
        def T(t, s, h, pre=0.0):
            p = c + u * (s * (L / 2 + pre)) + v * (t * (W / 2 + pre)); return (p.x, p.y, z0 + h)
        for (t0, h0), (t1, h1) in zip(profil[:-1], profil[1:]):
            m.poly([T(t0, -1, H + h0 * vis, 0.35), T(t0, 1, H + h0 * vis, 0.35), T(t1, 1, H + h1 * vis, 0.35), T(t1, -1, H + h1 * vis, 0.35)], krov)
        for s in (-1, 1):
            zab = [T(t, s, H + h * vis) for t, h in profil]
            m.poly(zab if s > 0 else zab[::-1], zid)
            if f.get('rub_krova'):
                for (t0, h0), (t1, h1) in zip(profil[:-1], profil[1:]):
                    q = [T(t0, s, H + h0 * vis - 0.35, 0.37), T(t1, s, H + h1 * vis - 0.35, 0.37), T(t1, s, H + h1 * vis + 0.1, 0.37), T(t0, s, H + h0 * vis + 0.1, 0.37)]
                    m.poly(q if s > 0 else q[::-1], f['rub_krova'])
    else:
        for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
            q = [P[i] for i in tri]
            if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
            m.poly([(p.x, p.y, z0 + H + 0.02) for p in q], krov)
        for i in range(len(P)):
            ploha(P[i], P[(i + 1) % len(P)], H - 0.1, H + 0.55, f.get('atika', zid), 0.1)
        rnd_k = random.Random(f['ime'])
        for _ in range(int(L * W / 260)):                 # uređaji na ravnom krovu
            p = c + u * rnd_k.uniform(-L / 4, L / 4) + v * rnd_k.uniform(-W / 5, W / 5)
            m.kutija(p.x, p.y, z0 + H, 1.8, 1.4, 0.8, math.atan2(u.y, u.x), METAL)
    # ulaz: vrata ili garažna vrata i nadstrešnica
    for u_, sir, vis, rgb in f.get('vrata', [[0.0, 3.0, 2.8, STAKLO]]):
        ploha(fc + fu * (u_ - sir / 2), fc + fu * (u_ + sir / 2), 0.0, vis, rgb, 0.16)
    if f.get('nadstresnica'):
        u_, sir, za, rgb = f['nadstresnica']
        x, y = uv(u_, 1.0); m.kutija(x, y, z0 + za, sir, 2.0, 0.45, fang, rgb)
    # natpisi na pročelju: [tekst, u, visina_od_tla, visina_slova, širina, boja_slova, boja_ploče]
    for i, (red, u_, za, vis, sir, bs, bp) in enumerate(f.get('natpisi', [])):
        sir = min(sir, fL - 0.4)
        x, y = uv(u_, 0.2); m.kutija(x, y, z0 + za - vis * 0.75, sir, 0.12, vis * 1.5, fang, bp)
        x, y = uv(u_, 0.34); tekst('%s · natpis %d' % (f['ime'], i), red, (x, y, z0 + za), fn, vis, sir * 0.9, tuple(bs))
    # plato pred pročeljem
    if f.get('plato'):
        dub = f['plato']; nx = max(1, int((fL + 6) / 3)); ny = max(1, int(dub / 3))
        for i in range(nx):
            for j in range(ny):
                q = [uv(-(fL + 6) / 2 + (fL + 6) * (i + a) / nx, 0.2 + dub * (j + b) / ny) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))]
                m.poly([(x, y, zt(x, y) + 0.09) for x, y in q][::-1], (0.50, 0.50, 0.49))
    rnd = random.Random(f['ime'])
    def mjesta(pravougaonik, korak_u, korak_v):
        ua, ub, va, vb = pravougaonik
        nu = max(1, int((ub - ua) / korak_u)); nv = max(1, int((vb - va) / korak_v))
        for i in range(nu):
            for j in range(nv):
                x, y = uv(ua + (ub - ua) * (i + 0.5) / nu, va + (vb - va) * (j + 0.5) / nv)
                if not _unutra(P, x, y): yield x, y
    for r in f.get('auta', []):
        for x, y in mjesta(r, 2.8, 5.5):
            if rnd.random() < 0.2: continue
            z = zt(x, y) + 0.1; b = rnd.choice(AUTA)
            m.kutija(x, y, z + 0.25, 1.9, 4.3, 0.75, fang, b)
            m.kutija(x, y, z + 1.0, 1.7, 2.2, 0.65, fang, STAKLO)
    for r in f.get('palete', []):
        boje = [(0.70, 0.68, 0.62), (0.55, 0.56, 0.58), (0.62, 0.45, 0.30), (0.82, 0.82, 0.80)]
        for x, y in mjesta(r, 2.2, 2.2):
            if rnd.random() < 0.25: continue
            z = zt(x, y); h = rnd.choice([0.7, 1.0, 1.5])
            m.kutija(x, y, z + 0.05, 1.3, 1.1, 0.18, fang, (0.50, 0.34, 0.18))
            m.kutija(x, y, z + 0.23, 1.2, 1.0, h, fang, rnd.choice(boje))
    for r in f.get('masine', []):
        boje = [(0.80, 0.55, 0.03), (0.62, 0.05, 0.03), (0.85, 0.30, 0.02), (0.05, 0.16, 0.45)]
        for x, y in mjesta(r, 5.0, 5.0):
            if rnd.random() < 0.3: continue
            z = zt(x, y); a = fang + rnd.uniform(-0.6, 0.6); b = rnd.choice(boje)
            m.kutija(x, y, z + 0.1, 3.4, 1.9, 0.55, a, GUMA)
            m.kutija(x, y, z + 0.65, 3.0, 1.7, 0.9, a, b)
            m.kutija(x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, z + 1.55, 1.2, 1.5, 1.1, a, STAKLO)
    # zastave: [broj, u od, u do, v, boja]
    for n, ua, ub, vv_, rgb in f.get('zastave', []):
        for i in range(n):
            x, y = uv(ua + (ub - ua) * (i + 0.5) / n, vv_); z = zt(x, y)
            m.kutija(x, y, z, 0.18, 0.18, 9.0, fang, rgb if f.get('crveni_jarboli') else METAL)
            x2, y2 = uv(ua + (ub - ua) * (i + 0.5) / n + 0.65, vv_)
            m.kutija(x2, y2, z + 4.8, 1.1, 0.1, 3.9, fang, rgb)
    # ograda s transparentima: [u od, u do, v]
    if f.get('ograda'):
        ua, ub, vv_ = f['ograda']; n = max(1, int((ub - ua) / 3.0))
        tr = f.get('transparenti'); bo = f.get('ograda_boja', (0.22, 0.23, 0.25))
        for i in range(n):
            um = ua + (ub - ua) * (i + 0.5) / n; x, y = uv(um, vv_); z = zt(x, y)
            xs, ys = uv(um - 1.45, vv_); m.kutija(xs, ys, zt(xs, ys), 0.12, 0.12, 1.7, fang, bo)
            if tr: m.kutija(x, y, z + 0.25, 2.7, 0.08, 1.25, fang, tr[i % len(tr)])
            else:
                for h in (0.5, 1.4): m.kutija(x, y, z + h, 2.9, 0.07, 0.09, fang, bo)
    if f.get('pilon'):
        u_, vv_, red, rgb = f['pilon']; x, y = uv(u_, vv_); z = zt(x, y)
        m.kutija(x, y, z, 0.8, 0.5, 5.0, fang, (0.08, 0.09, 0.10))
        m.kutija(x, y, z + 5.0, 3.2, 0.55, 2.6, fang, rgb)
        tekst(f['ime'] + ' · pilon', red, (x + fn.x * 0.36, y + fn.y * 0.36, z + 6.3), fn, 1.9, 2.8, (0.05, 0.05, 0.06))
    for x_, z_, r, h, rgb in f.get('silosi', []):
        x, y = x_, -z_; z = zt(x, y); N = 12
        krug = [(x + r * math.cos(2 * math.pi * i / N), y + r * math.sin(2 * math.pi * i / N)) for i in range(N)]
        for i in range(N):
            (ax, ay), (bx, by) = krug[i], krug[(i + 1) % N]
            m.poly([(ax, ay, z + 3), (bx, by, z + 3), (bx, by, z + h), (ax, ay, z + h)], rgb)
            m.poly([(bx, by, z + 3), (ax, ay, z + 3), (x, y, z + 1.2)], rgb)
            m.poly([(ax, ay, z + h), (bx, by, z + h), (x, y, z + h + 1.0)], rgb)
        for i in range(0, N, 3): m.kutija(krug[i][0], krug[i][1], z, 0.25, 0.25, 3.2, 0.0, METAL)
    if f.get('pumpe'):
        u_, vv_, sir, dub = f['pumpe']; x, y = uv(u_, vv_); z = zt(x, y)
        m.kutija(x, y, z + 4.6, sir, dub, 0.7, fang, f.get('pumpe_boja', (0.78, 0.10, 0.06)))
        for du in (-sir / 3, sir / 3):
            px, py = uv(u_ + du, vv_)
            m.kutija(px, py, zt(px, py), 0.45, 0.45, 4.7, fang, METAL)
            m.kutija(px, py, zt(px, py), 1.0, 2.4, 0.25, fang, METAL)
            m.kutija(px, py, zt(px, py) + 0.25, 0.7, 0.5, 1.6, fang, BIJELO)
    if f.get('antena'):                    # rešetkasti stub s antenama
        x_, z_, h = f['antena']; x, y = x_, -z_; z = zt(x, y)
        for dx in (-0.6, 0.6):
            for dy in (-0.6, 0.6): m.kutija(x + dx, y + dy, z, 0.14, 0.14, h, 0.0, METAL)
        for i in range(int(h / 1.6)):
            for dx, dy, sx, sy in ((0, -0.6, 1.2, 0.08), (0, 0.6, 1.2, 0.08), (-0.6, 0, 0.08, 1.2), (0.6, 0, 0.08, 1.2)):
                m.kutija(x + dx, y + dy, z + 1.6 * (i + 1), sx, sy, 0.08, 0.0, METAL)
    m.objekat(col, kit.mat_atribut('Firme · zidovi i oprema', 0.7))

def _unutra(P, x, y):
    h = False
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a.y > y) != (b.y > y) and x < a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y): h = not h
    return h

for f in K['popis']: firma(f)
log('firme', len(K['popis']))
