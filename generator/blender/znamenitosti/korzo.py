# Faza znamenitosti (generator): Korzo (Prijedorska) od Trga oslobodilaca do malog kružnog toka kod
# Prvomajske, po Street Viewu (avgust 2024), satelitu i fotografijama. Svaka zgrada stoji na svom
# OSM tlocrtu i ima svoj stil iz konfiguracije (korzo.zgrade): boje, katovi, oblik i boja krova,
# pravougaoni ili lučni prozori, balkoni, izlozi, tende i natpisi. Uz to popločani trotoari od
# crvenkaste opeke, svjetiljke s dva kraka, žardinjere, auta, pješački prelazi i bašte lokala.
# Boje u konfiguraciji su sRGB heks zapisi (kako se vide na fotografijama).
import bpy, os, sys, math, random
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); K = k['korzo']; ZR = k['z_ref']
tlocrti = {b['id']: b['points'] for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
ceste = citaj(izlaz(o['ime'], 'ceste.json'))

def boja(h):
    def lin(c): c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16)) for i in (1, 3, 5))

STAKLO = boja('#566a7c'); IZLOG = boja('#37424c'); BIJELA = boja('#ecebe6'); METAL = boja('#4b4f55')
GUMA = boja('#262628'); ZELENILO = boja('#4f7a35'); CVIJET = boja('#b9342f')
AUTA = [boja(h) for h in ('#23262b', '#d8d9db', '#9c1f1f', '#2a4676', '#6b7078')]

col = D.collections.new('Korzo'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
def B(p): return Vector((p[0], -p[1]))                      # lokalno (x, z) -> Blender (x, y)

# osa Korza (Blender x, y, kota ceste), od trga prema sjeverozapadu
osa = []
for t in K['osa']:
    osa.append(B(t))
S = [0.0]
for a, b in zip(osa, osa[1:]): S.append(S[-1] + (b - a).length)
def na_osi(s):
    """tačka i smjer na udaljenosti s od početka ose"""
    s = max(0.0, min(S[-1] - 0.01, s))
    for i in range(len(osa) - 1):
        if S[i] <= s <= S[i + 1]:
            d = (osa[i + 1] - osa[i]).normalized(); return osa[i] + d * (s - S[i]), d
    return osa[-1], (osa[-1] - osa[-2]).normalized()
def najbliza_na_osi(p):
    naj = None
    for a, b in zip(osa, osa[1:]):
        d = b - a; t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared)); q = a + d * t
        if naj is None or (p - q).length < (p - naj).length: naj = q
    return naj

def tekst(ime, red, mjesto, normala, visina, sirina, rgb, sjaj=0.0):
    c = D.curves.new(ime, 'FONT'); c.body = red; c.size = visina
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.04; c.offset = visina * 0.02
    ob = D.objects.new(ime, c); col.objects.link(ob); ob.location = mjesto
    ob.rotation_euler = (math.pi / 2, 0, math.atan2(normala.x, -normala.y))
    bpy.context.view_layer.update()
    if ob.dimensions.x > sirina: s = sirina / ob.dimensions.x; ob.scale = (s, s, 1)
    c.materials.append(kit.mat_boja('Korzo · slova %.2f %.2f %.2f' % rgb, rgb, 0.5, emit=sjaj))

def obuhvat(P):
    A = abs(sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P)))) / 2
    naj = None
    for i in range(len(P)):
        d = P[i] - P[i - 1]
        if d.length < 0.5: continue
        u = d.normalized(); v = Vector((-u.y, u.x))
        a = [p.dot(u) for p in P]; b = [p.dot(v) for p in P]
        La, Lb = max(a) - min(a), max(b) - min(b)
        if naj is None or La * Lb < naj[0]:
            c = u * ((max(a) + min(a)) / 2) + v * ((max(b) + min(b)) / 2)
            naj = (La * Lb, c, u, La, Lb) if La >= Lb else (La * Lb, c, v, Lb, La)
    pov, c, u, L, W = naj
    return c, u, L, W, A / pov

def tlocrt(Z):
    pts = [B(p) for p in (Z.get('tlocrt') or tlocrti.get(Z.get('osm')) or [])]
    if not pts: return None
    if (pts[0] - pts[-1]).length < 0.1: pts.pop()
    if sum(pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y for i in range(len(pts))) < 0: pts.reverse()
    return pts

def zgrada(Z):
    P = tlocrt(Z)
    if not P: log('nema tlocrta', Z.get('ime')); return
    st = dict(K['stil']); st.update(Z)
    ime = st.get('ime', st.get('osm')); rnd = random.Random(ime)
    z0 = min(zt(p.x, p.y) for p in P)
    prizemlje, kat, katova = st['prizemlje_h'], st['kat'], st['katova']
    H = prizemlje + kat * katova + st.get('atika_h', 0.4)
    zid = boja(st['zid']); okvir_ = boja(st['okvir']); sokl = boja(st['sokl'])
    donji = boja(st['prizemlje_boja']) if st.get('prizemlje_boja') else zid
    m = kit.Mreza('Korzo · ' + ime)

    # pročelje: zid najviše okrenut prema Korzu
    sred = sum(P, Vector((0, 0))) / len(P)
    sm = (najbliza_na_osi(sred) - sred).normalized()
    def ocjena(i):
        d = P[(i + 1) % len(P)] - P[i]
        return d.length * max(0.0, Vector((d.y, -d.x)).normalized().dot(sm)) ** 3
    fi = max(range(len(P)), key=ocjena)

    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; L = (b - a).length
        if L < 0.25: continue
        u = (b - a) / L; n = Vector((u.y, -u.x)); ang = math.atan2(u.y, u.x)
        def ploha(s0, s1, za, zb, rgb, van=0.0, a=a, u=u, n=n):
            p, q = a + u * s0 + n * van, a + u * s1 + n * van
            m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
        def blok(s, z, sir, dub, vis, rgb, van=0.0, a=a, u=u, n=n, ang=ang):
            p = a + u * s + n * (van + dub / 2); m.kutija(p.x, p.y, z0 + z, sir, dub, vis, ang, rgb)
        procelje = i == fi
        ploha(0, L, -0.8, H, zid)
        if donji != zid: ploha(0, L, -0.8, prizemlje, donji, 0.03)
        ploha(0, L, -0.8, 0.45, sokl, 0.05)
        # vijenci i pojasevi
        if st.get('vijenac'):
            blok(L / 2, prizemlje - 0.12, L, 0.18, 0.24, boja(st['vijenac']))
            blok(L / 2, H - 0.3, L + 0.1, 0.28, 0.3, boja(st['vijenac']))
        for za, zb, h in st.get('pojasevi', []): ploha(0, L, za, zb, boja(h), 0.06)
        if st.get('ugaoni'):                      # kvadri na uglovima
            z = 0.5
            while z < H - 0.5:
                for s in (0.28, L - 0.28): blok(s, z, 0.55, 0.09, 0.32, boja(st['ugaoni']))
                z += 0.5
        # prozori po katovima
        sir, vis, razmak = st['prozor']
        n_pr = int((L - 0.5) / razmak)
        for j in range(n_pr):
            s = L * (j + 0.5) / n_pr
            for f in range(katova):
                zd = prizemlje + f * kat + (kat - vis) / 2 + 0.1
                if st.get('luk'):
                    r = sir / 2; zv = zd + vis - r
                    def luk(rr, rgb, van):
                        pts = [(s - rr, zd - (rr - r))] + [(s - rr * math.cos(math.pi * t / 8), zv + rr * math.sin(math.pi * t / 8)) for t in range(9)] + [(s + rr, zd - (rr - r))]
                        q = []
                        for ss, zz in pts:
                            p = a + u * ss + n * van; q.append((p.x, p.y, z0 + zz))
                        m.poly(q[::-1], rgb)
                    luk(r + 0.16, okvir_, 0.07); luk(r, STAKLO, 0.1)
                    ploha(s - 0.04, s + 0.04, zd, zv + r, okvir_, 0.12)
                else:
                    ploha(s - sir / 2 - 0.1, s + sir / 2 + 0.1, zd - 0.1, zd + vis + 0.1, okvir_, 0.07)
                    ploha(s - sir / 2, s + sir / 2, zd, zd + vis, STAKLO, 0.1)
                    ploha(s - 0.04, s + 0.04, zd, zd + vis, okvir_, 0.12)
                    if st.get('rolete') and rnd.random() < 0.6:
                        ploha(s - sir / 2, s + sir / 2, zd + vis * rnd.choice([0.0, 0.35, 0.6]), zd + vis, boja(st['rolete']), 0.13)
                blok(s, zd - 0.2, sir + 0.3, 0.14, 0.1, okvir_)
                if st.get('cvijece') and procelje:
                    blok(s, zd - 0.1, sir, 0.28, 0.2, ZELENILO, 0.12); blok(s, zd + 0.1, sir * 0.8, 0.2, 0.1, CVIJET, 0.14)
        # balkoni na pročelju: [svaki koji prozor, širina, boja ploče, boja ograde]
        bk = st.get('balkoni')
        if bk and (procelje or st.get('balkoni_svuda')) and L > 6:
            svaki, bsir, ploca, ograda = bk
            for j in range(n_pr):
                if j % svaki: continue
                s = L * (j + 0.5) / n_pr
                for f in range(katova):
                    z = prizemlje + f * kat + 0.02
                    blok(s, z, bsir, 1.0, 0.18, boja(ploca))
                    blok(s, z + 0.3, bsir, 0.05, 0.65, boja(ograda), 0.95)
                    blok(s, z + 1.05, bsir, 0.09, 0.07, METAL, 0.93)
                    for rub in (-bsir / 2, bsir / 2): blok(s + rub, z + 0.18, 0.05, 1.0, 0.9, boja(ograda))
        # prizemlje: izlozi i ulazi na pročelju, obični prozori i vrata drugdje
        if procelje and st.get('izlog', True):
            br = max(1, int((L - 0.4) / 2.6)); w = (L - 0.4) / br
            for j in range(br):
                s = 0.2 + w * (j + 0.5)
                ploha(s - w * 0.42, s + w * 0.42, 0.12, prizemlje - 0.75, boja(st.get('izlog_okvir', '#e8e6e0')), 0.08)
                ploha(s - w * 0.37, s + w * 0.37, 0.22, prizemlje - 0.85, IZLOG, 0.11)
                ploha(s - 0.035, s + 0.035, 0.22, prizemlje - 0.85, boja(st.get('izlog_okvir', '#e8e6e0')), 0.13)
            if st.get('ploca'):                    # natpisna traka iznad izloga
                blok(L / 2, prizemlje - 0.72, L - 0.3, 0.14, 0.62, boja(st['ploca']))
            for red, pomak, h in st.get('natpisi', []):
                p = a + u * (L / 2 + pomak) + n * 0.2
                tekst('%s · %s' % (ime, red), red, (p.x, p.y, z0 + prizemlje - 0.41), n, 0.48, min(L - 0.6, 7.0), boja(h))
            if st.get('tenda'):
                t0, t1 = a + u * 0.4, a + u * (L - 0.4)
                q = [(t0.x, t0.y, z0 + prizemlje - 0.75), (t1.x, t1.y, z0 + prizemlje - 0.75),
                     ((t1 + n * 1.5).x, (t1 + n * 1.5).y, z0 + prizemlje - 1.25), ((t0 + n * 1.5).x, (t0 + n * 1.5).y, z0 + prizemlje - 1.25)]
                m.poly(q, boja(st['tenda'])); m.poly(q[::-1], boja(st['tenda']))
        else:
            for j in range(int((L - 0.5) / razmak)):
                s = L * (j + 0.5) / int((L - 0.5) / razmak)
                ploha(s - 0.65, s + 0.65, 0.95, prizemlje - 0.75, okvir_, 0.07)
                ploha(s - 0.55, s + 0.55, 1.05, prizemlje - 0.85, STAKLO, 0.1)

    # krov
    c, u, L, W, udio = obuhvat(P); v = Vector((-u.y, u.x))
    oblik = st['krov']; krov = boja(st['krov_boja'])
    if oblik != 'ravan' and udio > 0.7:
        vis = st.get('krov_h', min(3.0, W * 0.28)); pre = 0.45
        sljeme = L / 2 - W / 2 if oblik == 'cetvero' else L / 2 + pre
        def T(a_, b_, h): p = c + u * a_ + v * b_; return (p.x, p.y, z0 + H + h)
        e = [T(-L / 2 - pre, -W / 2 - pre, -0.05), T(L / 2 + pre, -W / 2 - pre, -0.05), T(L / 2 + pre, W / 2 + pre, -0.05), T(-L / 2 - pre, W / 2 + pre, -0.05)]
        r0, r1 = T(-sljeme, 0, vis), T(sljeme, 0, vis)
        m.poly([e[0], e[1], r1, r0], krov); m.poly([e[2], e[3], r0, r1], krov)
        if oblik == 'cetvero':
            m.poly([e[1], e[2], r1], krov); m.poly([e[3], e[0], r0], krov)
        else:
            m.poly([T(L / 2, -W / 2, 0), T(L / 2, W / 2, 0), T(L / 2, 0, vis)], zid)
            m.poly([T(-L / 2, W / 2, 0), T(-L / 2, -W / 2, 0), T(-L / 2, 0, vis)], zid)
        m.poly([e[3], e[2], e[1], e[0]], BIJELA)                       # donja strana strehe
        for _ in range(st.get('dimnjaci', 2)):
            a_ = rnd.uniform(-sljeme * 0.8, sljeme * 0.8) if sljeme > 0.5 else 0.0
            p = c + u * a_ + v * rnd.uniform(-W * 0.2, W * 0.2)
            m.kutija(p.x, p.y, z0 + H, 0.55, 0.45, vis + 0.5, math.atan2(u.y, u.x), boja('#8e4a3a'))
        vrh = H + vis
    else:
        for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
            q = [P[i] for i in tri]
            if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
            m.poly([(p.x, p.y, z0 + H + 0.02) for p in q], krov)
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; d = b - a
            if d.length < 0.25: continue
            md = (a + b) / 2
            m.kutija(md.x, md.y, z0 + H - 0.1, d.length + 0.2, 0.3, 0.6, math.atan2(d.y, d.x), boja(st.get('atika', st['okvir'])))
        for _ in range(int(L * W / 90)):
            p = c + u * rnd.uniform(-L / 3.5, L / 3.5) + v * rnd.uniform(-W / 4, W / 4)
            m.kutija(p.x, p.y, z0 + H, rnd.uniform(0.9, 2.0), 1.1, 0.7, math.atan2(u.y, u.x), boja('#a9adb2'))
        vrh = H
    # zabatni toranj / atika s lučnim prozorom na pročelju (stare austrougarske zgrade)
    a, b = P[fi], P[(fi + 1) % len(P)]; fu = (b - a).normalized(); fn = Vector((fu.y, -fu.x)); fc = (a + b) / 2
    fang = math.atan2(fu.y, fu.x)
    if st.get('toranj'):
        p = fc - fn * 0.9 + fu * st['toranj']
        m.kutija(p.x, p.y, z0 + H - 0.2, 3.4, 2.0, 2.6, fang, zid)
        m.kutija(p.x, p.y, z0 + H + 2.4, 3.8, 2.4, 0.3, fang, okvir_)
        m.kutija(p.x, p.y, z0 + H + 2.7, 2.4, 1.6, 0.5, fang, krov)
        q = p + fn * 1.03; m.kutija(q.x, q.y, z0 + H + 0.5, 1.0, 0.08, 1.4, fang, STAKLO)
    for red, z, vis_, h, ploca in st.get('krovni_natpis', []):
        p = fc + fn * 0.3
        if ploca: m.kutija(p.x, p.y, z0 + z - vis_ * 0.75, min((b - a).length - 0.5, vis_ * len(red) * 0.75), 0.15, vis_ * 1.5, fang, boja(ploca))
        q = fc + fn * 0.42
        tekst(ime + ' · ' + red, red, (q.x, q.y, z0 + z), fn, vis_, (b - a).length - 0.8, boja(h), 0.2)
    # okomite reklame uz pročelje
    for red, pomak, z, h, ploca in st.get('okomiti', []):
        p = fc + fu * pomak + fn * 0.45
        m.kutija(p.x, p.y, z0 + z, 0.7, 0.2, 0.55 * len(red) + 0.4, fang, boja(ploca))
        for i, slovo in enumerate(red):
            q = fc + fu * pomak + fn * 0.57
            tekst(ime + ' · okomito', slovo, (q.x, q.y, z0 + z + 0.55 * (len(red) - i) - 0.1), fn, 0.45, 0.6, boja(h))
    m.objekat(col, kit.mat_atribut('Korzo · fasade', 0.7))
    return fc, fu, fn, z0, vrh

# --- Hotel Centar: tamna moderna fasada, zlatni okviri i svjetleća traka, natpis, staklena picerija ---
def hotel(H_):
    P = tlocrt(H_)
    m = kit.Mreza('Korzo · Hotel Centar'); zlato = boja('#d9a441'); tamno = boja('#2f2a2a'); smedje = boja('#4a362c')
    sred = sum(P, Vector((0, 0))) / len(P); sm = (najbliza_na_osi(sred) - sred).normalized()
    z0 = min(zt(p.x, p.y) for p in P)
    G, KAT, N = 4.2, 3.2, 4; H = G + KAT * N + 0.8
    def ocjena(i):
        d = P[(i + 1) % len(P)] - P[i]
        return d.length * max(0.0, Vector((d.y, -d.x)).normalized().dot(sm)) ** 3
    fi = max(range(len(P)), key=ocjena)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; L = (b - a).length
        if L < 0.25: continue
        u = (b - a) / L; n = Vector((u.y, -u.x)); ang = math.atan2(u.y, u.x)
        def blok(s, z, sir, dub, vis, rgb, van=0.0):
            p = a + u * s + n * (van + dub / 2); m.kutija(p.x, p.y, z0 + z, sir, dub, vis, ang, rgb)
        def ploha(s0, s1, za, zb, rgb, van=0.0):
            p, q = a + u * s0 + n * van, a + u * s1 + n * van
            m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
        ploha(0, L, -0.8, H, tamno)
        br = max(1, int(L / 2.7)); w = L / br
        for j in range(br):
            s = w * (j + 0.5)
            ploha(s - w * 0.4, s + w * 0.4, 0.3, G - 0.6, IZLOG, 0.06)
            for t in (-0.4, 0.0, 0.4): ploha(s + w * t - 0.05, s + w * t + 0.05, 0.3, G - 0.6, METAL, 0.09)
            for f in range(N):
                z = G + f * KAT + 0.45
                if j % 3 == 1:                       # istaknuti drveni okvir preko dva prozora
                    blok(s, z - 0.3, w * 0.86, 0.35, KAT - 0.25, smedje)
                    ploha(s - w * 0.3, s + w * 0.3, z, z + 2.2, STAKLO, 0.37)
                    ploha(s - 0.04, s + 0.04, z, z + 2.2, tamno, 0.39)
                else:
                    ploha(s - 0.55, s + 0.55, z - 0.1, z + 2.35, smedje, 0.06)
                    ploha(s - 0.45, s + 0.45, z, z + 2.25, STAKLO, 0.09)
                blok(s - w * 0.47, z + 0.7, 0.12, 0.06, 0.12, boja('#fff3c4'))
        blok(L / 2, G - 0.35, L + 0.2, 0.45, 0.3, smedje)
        blok(L / 2, H - 0.35, L + 0.3, 0.35, 0.35, tamno); blok(L / 2, H - 0.5, L + 0.35, 0.36, 0.14, zlato)
        if i == fi:
            blok(1.4, G, 1.9, 0.4, H - G - 0.6, zlato)               # zlatni svjetleći stub s logom
            blok(1.4, G + 0.2, 1.4, 0.45, H - G - 1.0, boja('#a9741f'))
            p = a + u * 1.4 + n * 0.5
            tekst('Hotel Centar · logo', 'O', (p.x, p.y, z0 + H - 2.4), n, 1.6, 1.5, boja('#ffffff'), 0.6)
            p = a + u * (L / 2 + 1.0) + n * 0.55
            m.kutija(p.x - n.x * 0.1, p.y - n.y * 0.1, z0 + H + 0.1, min(L - 1.5, 11.0), 0.2, 1.7, ang, tamno)
            tekst('Hotel Centar · natpis', 'HOTEL CENTAR', (p.x, p.y, z0 + H + 0.95), n, 1.3, min(L - 2.0, 10.4), boja('#ffffff'), 1.0)
    for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
        q = [P[i] for i in tri]
        if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
        m.poly([(p.x, p.y, z0 + H + 0.02) for p in q], boja('#c9cbca'))
    c, u, L, W, _ = obuhvat(P); v = Vector((-u.y, u.x))
    for j in range(-3, 4):
        p = c + u * j * L / 8; m.kutija(p.x, p.y, z0 + H, 0.25, W * 0.7, 0.25, math.atan2(u.y, u.x), boja('#aeb1b0'))
    m.objekat(col, kit.mat_atribut('Korzo · hotel', 0.55))

def picerija(Q):
    """stakleni paviljon picerije Centar ispred hotela, s natpisom"""
    P = tlocrt(Q); m = kit.Mreza('Korzo · picerija Centar')
    sred = sum(P, Vector((0, 0))) / len(P); sm = (najbliza_na_osi(sred) - sred).normalized()
    z0 = min(zt(p.x, p.y) for p in P); H = 4.0
    c, u, L, W, _ = obuhvat(P); v = Vector((-u.y, u.x))
    if v.dot(sm) < 0: v = -v
    ang = math.atan2(u.y, u.x)
    def kut(a_, b_, z, sx, sy, h, rgb):
        p = c + u * a_ + v * b_; m.kutija(p.x, p.y, z0 + z, sx, sy, h, ang, rgb)
    kut(0, 0, -0.6, L - 0.6, W - 0.6, H + 0.2, boja('#6c5a47'))
    kut(0, 0, H - 0.4, L + 0.5, W + 0.5, 0.45, boja('#33292a'))
    for s in (-1, 1):
        br = max(2, int(L / 1.8))
        for j in range(br):
            kut(-L / 2 + (j + 0.5) * L / br, s * (W / 2 - 0.27), 0.25, L / br - 0.25, 0.08, 2.75, boja('#c8a25a') if j % 3 == 0 else IZLOG)
    p = c + v * (W / 2 + 0.3)
    tekst('Picerija Centar', 'Pizzeria Centar', (p.x, p.y, z0 + H + 0.45), v, 0.85, L * 0.8, boja('#ffffff'), 0.8)
    m.objekat(col, kit.mat_atribut('Korzo · picerija', 0.5))

for Z in K['zgrade']: zgrada(Z)
hotel(K['hotel'])
picerija(K['picerija'])

# --- trotoari od opeke, svjetiljke, žardinjere, auta, prelazi, bašte ----------------------------------
tm = kit.Mreza('Korzo · pločnik'); op = kit.Mreza('Korzo · oprema'); rnd = random.Random(5)
kolovozi = []
for c in ceste:
    if c['vrsta'] in ('footway', 'path'): continue
    for p, q in zip(c['tacke'][:-1], c['tacke'][1:]):
        a_, b_ = Vector((p[0], -p[1])), Vector((q[0], -q[1]))
        if min(a_.x, b_.x) < -150 and max(a_.x, b_.x) > -720: kolovozi.append((a_, b_, c['sirina'] / 2))
def na_kolovozu(t, rezerva=0.0):
    for a_, b_, pola in kolovozi:
        d = b_ - a_; L2 = d.length_squared
        u_ = 0 if L2 == 0 else max(0.0, min(1.0, (t - a_).dot(d) / L2))
        if (t - a_ - d * u_).length < pola + rezerva: return True
    return False
OPEKA = [boja(h) for h in ('#a4766a', '#98695e', '#ac8174', '#9d7468')]
POLA = 3.25
korak = 1.5; s = K['plocnik_od']
while s < S[-1] - korak:
    p0, d0 = na_osi(s); p1, d1 = na_osi(s + korak)
    for strana in (-1, 1):
        n0 = Vector((-d0.y, d0.x)) * strana; n1 = Vector((-d1.y, d1.x)) * strana
        for j in range(3 if s < K['plocnik_usko_do'] else 5):     # dalje od trga pločnik ide do pročelja
            va, vb = POLA + j * 1.35, POLA + (j + 1) * 1.35
            q = [p0 + n0 * va, p1 + n1 * va, p1 + n1 * vb, p0 + n0 * vb]
            sr = sum(q, Vector((0, 0))) / 4
            if na_kolovozu(sr, 0.1): continue
            pts = [(t.x, t.y, zt(t.x, t.y) + 0.2) for t in q]
            if strana < 0: pts.reverse()
            tm.poly(pts, rnd.choice(OPEKA))
    s += korak
# popločani prostori (pred hotelom i lokalima): poligoni [x, z] prekriveni kockama opeke
def unutra(P, t):
    h = False
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a.y > t.y) != (b.y > t.y) and t.x < a.x + (b.x - a.x) * (t.y - a.y) / (b.y - a.y): h = not h
    return h
for pl in K['ploce']:
    P = [B(p) for p in pl]; d = 1.4
    xs = [p.x for p in P]; ys = [p.y for p in P]
    for i in range(int((max(xs) - min(xs)) / d) + 1):
        for j in range(int((max(ys) - min(ys)) / d) + 1):
            c = Vector((min(xs) + (i + 0.5) * d, min(ys) + (j + 0.5) * d))
            if not unutra(P, c) or na_kolovozu(c, 0.1): continue
            q = [c + Vector(v) * d / 2 for v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            tm.poly([(t.x, t.y, zt(t.x, t.y) + 0.19) for t in q], rnd.choice(OPEKA))
def strana_tacka(s, v):
    p, d = na_osi(s); return p + Vector((-d.y, d.x)) * v, math.atan2(d.y, d.x)
# svjetiljke s dva kraka
s = K['plocnik_od'] + 8; i = 0
while s < S[-1] - 5:
    p, ang = strana_tacka(s, (POLA + 0.5) * (1 if i % 2 else -1)); i += 1; s += K['svjetiljke_razmak']
    if na_kolovozu(p, 0.2): continue
    z = zt(p.x, p.y)
    op.kutija(p.x, p.y, z, 0.45, 0.45, 0.35, ang, boja('#cfcdc6'))
    op.kutija(p.x, p.y, z + 0.3, 0.2, 0.2, 5.4, ang, METAL)
    op.kutija(p.x, p.y, z + 5.6, 0.14, 2.0, 0.14, ang, METAL)
    for k_ in (-1, 1):
        d = Vector((-math.sin(ang), math.cos(ang))) * k_ * 0.95
        op.kutija(p.x + d.x, p.y + d.y, z + 5.5, 0.8, 0.35, 0.18, ang, boja('#e9e7dd'))
# žardinjere i parkirana auta uz rub
for s0, s1, strana in K['zardinjere']:
    s = s0
    while s < s1:
        p, ang = strana_tacka(s, (POLA + 0.9) * strana); s += 3.2
        if na_kolovozu(p, 0.2): continue
        z = zt(p.x, p.y)
        op.kutija(p.x, p.y, z, 2.0, 0.8, 0.45, ang, boja('#b6b2a8'))
        op.kutija(p.x, p.y, z + 0.45, 1.75, 0.65, 0.4, ang, ZELENILO)
        if rnd.random() < 0.4: op.kutija(p.x, p.y, z + 0.85, 0.9, 0.4, 0.15, ang, CVIJET)
for s0, s1, strana in K['auta']:
    s = s0
    while s < s1:
        p, ang = strana_tacka(s, (POLA + 1.15) * strana); s += 6.0
        if na_kolovozu(p, 0.3) or rnd.random() < 0.3: continue
        z = zt(p.x, p.y) + 0.2; b = rnd.choice(AUTA)
        op.kutija(p.x, p.y, z + 0.25, 4.2, 1.8, 0.65, ang, b)
        op.kutija(p.x - math.cos(ang) * 0.3, p.y - math.sin(ang) * 0.3, z + 0.9, 2.2, 1.65, 0.55, ang, STAKLO)
        op.kutija(p.x - math.cos(ang) * 0.3, p.y - math.sin(ang) * 0.3, z + 1.45, 1.9, 1.6, 0.1, ang, b)
        for du in (-1.35, 1.35):
            op.kutija(p.x + math.cos(ang) * du, p.y + math.sin(ang) * du, z, 0.7, 1.9, 0.5, ang, GUMA)
# pješački prelazi
for s in K['prelazi']:
    p, d = na_osi(s); n = Vector((-d.y, d.x)); ang = math.atan2(d.y, d.x)
    v = -POLA + 0.45
    while v < POLA - 0.2:
        q = p + n * v
        op.kutija(q.x, q.y, zt(q.x, q.y) + 0.12, 3.0, 0.45, 0.012, ang, boja('#dedbd0'))
        v += 0.95
# bašte lokala: [x, z, stolova uz u, stolova uz v, boja suncobrana, ugao]
for x, z_, nu, nv, h, ugao in K['baste']:
    c = B((x, z_)); a = math.radians(ugao); u = Vector((math.cos(a), math.sin(a))); v = Vector((-u.y, u.x))
    for i in range(nu):
        for j in range(nv):
            p = c + u * (i - (nu - 1) / 2) * 3.1 + v * (j - (nv - 1) / 2) * 3.1; z = zt(p.x, p.y) + 0.2
            op.kutija(p.x, p.y, z, 0.9, 0.9, 0.75, a, boja('#8a6a48'))
            for du, dv in ((0.85, 0), (-0.85, 0), (0, 0.85), (0, -0.85)):
                q = p + u * du + v * dv; op.kutija(q.x, q.y, z, 0.42, 0.42, 0.55, a, boja('#e6e3da'))
            op.kutija(p.x, p.y, z, 0.08, 0.08, 2.5, a, METAL)
            r = 1.35
            rub = [p + u * du * r + v * dv * r for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for t in range(4):
                m_, n_ = rub[t], rub[(t + 1) % 4]
                op.poly([(m_.x, m_.y, z + 2.2), (n_.x, n_.y, z + 2.2), (p.x, p.y, z + 2.75)], boja(h))
                op.poly([(n_.x, n_.y, z + 2.2), (m_.x, m_.y, z + 2.2), (p.x, p.y, z + 2.75)], boja(h))
# mali kružni tok kod Prvomajske: ostrvo s ivičnjakom, travom, vijencem cvijeća i zvijezdom od kocki
x, z_, r = K['kruzni_tok']; c = B((x, z_)); zc = zt(c.x, c.y)
def disk(rad, h, rgb, N=28):
    kr = [(c.x + rad * math.cos(2 * math.pi * i / N), c.y + rad * math.sin(2 * math.pi * i / N)) for i in range(N)]
    op.poly([(a, b, zc + h) for a, b in kr], rgb)
    for i in range(N):
        (ax, ay), (bx, by) = kr[i], kr[(i + 1) % N]
        op.poly([(ax, ay, zc), (bx, by, zc), (bx, by, zc + h), (ax, ay, zc + h)], rgb)
disk(r, 0.28, boja('#d7d4cb')); disk(r - 0.45, 0.34, boja('#6f9a4a')); disk(r * 0.45, 0.4, boja('#c9736a'))
disk(r * 0.32, 0.44, boja('#d9d5ca'))
for i in range(8):
    a = i * math.pi / 4
    op.kutija(c.x + math.cos(a) * r * 0.62, c.y + math.sin(a) * r * 0.62, zc + 0.34, r * 0.55, 0.4, 0.1, a, boja('#e3dfd3'))
disk(0.6, 1.3, ZELENILO, 10)

tm.objekat(col, kit.mat_atribut('Korzo · opeka', 0.85))
op.objekat(col, kit.mat_atribut('Korzo · oprema', 0.6))
log('Korzo: zgrada %d, dužina %.0f m' % (len(K['zgrade']) + 2, S[-1]))
