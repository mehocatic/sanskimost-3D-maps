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
dalje = [B(p) for p in K.get('osa_dalje', [])]     # Prijedorska iznad kružnog toka: samo za okretanje pročelja
def na_osi(s):
    """tačka i smjer na udaljenosti s od početka ose"""
    s = max(0.0, min(S[-1] - 0.01, s))
    for i in range(len(osa) - 1):
        if S[i] <= s <= S[i + 1]:
            d = (osa[i + 1] - osa[i]).normalized(); return osa[i] + d * (s - S[i]), d
    return osa[-1], (osa[-1] - osa[-2]).normalized()
def najbliza_na_osi(p):
    naj = None
    for a, b in list(zip(osa, osa[1:])) + list(zip(dalje, dalje[1:])):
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

def nedovrsena(P, st, ime):
    """kuća u izgradnji: betonske ploče i stubovi, cigla do pola, prazni otvori"""
    z0 = min(zt(p.x, p.y) for p in P); kat = 3.0; n_ = st['katova'] + 1
    m = kit.Mreza('Korzo · ' + ime); cigla = boja(st['zid']); beton = boja('#b9b6ae'); otvor = boja('#3a3330')
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        br = max(1, int(L / 3.2)); w = L / br
        ploha(0, L, -0.8, n_ * kat, cigla)
        for f in range(n_):
            for j in range(br):
                s_ = w * (j + 0.5); ploha(s_ - w * 0.28, s_ + w * 0.28, f * kat + 0.8, f * kat + 2.5, otvor, 0.04)
            blok(L / 2, (f + 1) * kat - 0.2, L + 0.1, 0.12, 0.25, beton)
        for j in range(br + 1): blok(min(L - 0.15, max(0.15, w * j)), 0.0, 0.3, 0.1, n_ * kat, beton)
    if st['krov'] == 'ravan':
        ravan_krov(m, P, z0 + n_ * kat + 0.02, beton)
        for p in P: m.kutija(p.x, p.y, z0 + n_ * kat, 0.3, 0.3, 1.1, 0.0, beton)
    else:
        c, u, L, W, _ = obuhvat(P); v = Vector((-u.y, u.x)); H = n_ * kat
        def T(a_, b_, h): p = c + u * a_ + v * b_; return (p.x, p.y, z0 + H + h)
        e = [T(-L / 2 - .4, -W / 2 - .4, 0), T(L / 2 + .4, -W / 2 - .4, 0), T(L / 2 + .4, W / 2 + .4, 0), T(-L / 2 - .4, W / 2 + .4, 0)]
        s_ = max(0.0, L / 2 - W / 2); r0, r1 = T(-s_, 0, W * 0.28), T(s_, 0, W * 0.28); krov = boja(st['krov_boja'])
        for q in ([e[0], e[1], r1, r0], [e[2], e[3], r0, r1], [e[1], e[2], r1], [e[3], e[0], r0]): m.poly(q, krov)
    m.objekat(col, kit.mat_atribut('Korzo · fasade', 0.7))

def dodaci(m, P, st, ime, rnd, fi, z0, H, vrh):
    """posebnosti pojedinih kuća: barokni zabat, krovni prozori, nedovršen sprat, bašta kafića,
    veliki bilbord i okvir na pročelju"""
    L, u, n, blok, ploha, tacka = lice(P, m, fi, z0)
    if st.get('zabat_barok'):                  # zaobljeni zabat iznad pročelja
        zid = boja(st['zid']); sir = min(L * 0.7, 7.0); br = 12
        for j in range(br):
            x = -1 + (j + 0.5) * 2 / br
            h = 2.7 * (0.35 + 0.65 * math.cos(x * math.pi / 2) ** 2)
            blok(L / 2 + x * sir / 2, H - 0.1, sir / br + 0.02, 0.35, h, zid, -0.15)
            blok(L / 2 + x * sir / 2, H - 0.1 + h, sir / br + 0.06, 0.5, 0.16, boja(st['okvir']), -0.22)
        blok(L / 2, H + 0.5, 0.9, 0.06, 1.1, STAKLO, 0.22)
    for j in range(st.get('mansarde', 0)):     # zabatni krovni prozori
        s = L * (j + 1) / (st['mansarde'] + 1)
        blok(s, H + 0.2, 1.4, 1.2, 1.25, boja(st['zid']), -1.5)
        blok(s, H + 0.45, 0.8, 0.05, 0.8, STAKLO, -0.28)
        q = [tacka(s - 0.9, H + 1.4, -0.15), tacka(s, H + 2.15, -0.15), tacka(s, H + 2.15, -1.9), tacka(s - 0.9, H + 1.4, -1.9)]
        r = [tacka(s + 0.9, H + 1.4, -0.15), tacka(s, H + 2.15, -0.15), tacka(s, H + 2.15, -1.9), tacka(s + 0.9, H + 1.4, -1.9)]
        for f_ in (q, r): m.poly(f_, boja(st['krov_boja'])); m.poly(f_[::-1], boja(st['krov_boja']))
        t3 = [tacka(s - 0.7, H + 1.45, -0.29), tacka(s + 0.7, H + 1.45, -0.29), tacka(s, H + 2.05, -0.29)]
        m.poly(t3, boja(st['zid'])); m.poly(t3[::-1], boja(st['zid']))
    if st.get('skelet'):                       # otvoreni betonski skelet na spratu pročelja
        zk = st['prizemlje_h']; beton = boja('#b9b6ae')
        ploha(0.15, L - 0.15, zk + 0.2, H - 0.3, boja('#4a4640'), 0.12)
        br = max(2, int(L / 3.2))
        for j in range(br + 1): blok(0.2 + j * (L - 0.4) / br, zk, 0.32, 0.5, H - zk, beton, 0.1)
        z = zk
        while z <= H:
            blok(L / 2, z - 0.15, L, 0.7, 0.28, beton, 0.05); z += st['kat']
    if st.get('okvir_veliki'):
        rgb = boja(st['okvir_veliki'])
        for s in (0.3, L - 0.3): blok(s, 0.0, 0.5, 0.45, H, rgb)
        blok(L / 2, H - 0.5, L, 0.45, 0.6, rgb); blok(L / 2, st['prizemlje_h'] - 0.3, L, 0.45, 0.35, rgb)
    if st.get('reklama'):                      # bilbord: [boja, boja natpisa, tekst, pomak, visina od tla]
        rgb, slova, red, pomak, z = st['reklama']
        sir = min(L - 1.0, 5.0)
        blok(L / 2 + pomak, z, sir, 0.14, 2.6, boja('#f2f1ec'), 0.18)
        blok(L / 2 + pomak, z + 0.15, sir - 0.3, 0.06, 2.3, boja(rgb), 0.32)
        tekst(ime + ' · reklama', red, tacka(L / 2 + pomak, z + 1.3, 0.43), n, 0.8, sir - 0.6, boja(slova))
    if st.get('terasa'):                       # bašta kafića: [boja suncobrana ili null, boja stolica]
        suncobran, stolica = st['terasa']
        s = 1.4
        while s < L - 1.0:
            blok(s, 0.1, 0.8, 0.8, 0.72, boja('#8d6a4a'), 1.0)
            for ds in (-0.7, 0.7): blok(s + ds, 0.1, 0.42, 0.42, 0.55, boja(stolica), 1.2)
            if suncobran:
                blok(s, 0.0, 0.08, 0.08, 2.3, METAL, 1.36)
                vr = tacka(s, 2.75, 1.4)
                rub = [tacka(s - 1.1, 2.25, 0.35), tacka(s + 1.1, 2.25, 0.35), tacka(s + 1.1, 2.25, 2.45), tacka(s - 1.1, 2.25, 2.45)]
                for i in range(4):
                    f_ = [rub[i], rub[(i + 1) % 4], vr]; m.poly(f_, boja(suncobran)); m.poly(f_[::-1], boja(suncobran))
            s += 2.4

def zgrada(Z):
    P = tlocrt(Z)
    if not P: log('nema tlocrta', Z.get('ime')); return
    st = dict(K['stil']); st.update(Z)
    if st.get('nedovrsena'): return nedovrsena(P, st, st.get('ime', st.get('osm')))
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
    dodaci(m, P, st, ime, rnd, fi, z0, H, vrh)
    m.objekat(col, kit.mat_atribut('Korzo · fasade', 0.7))
    return fc, fu, fn, z0, vrh

# --- Hotel Centar (dovršen, u radu): teget fasada, zlatni okviri oko dijela prozora, zlatni panel s logom
# na sjeverozapadnoj strani, bijela slova na vrhu i zlatni znak na krovu ---
def lice(P, m, i, z0):
    a, b = P[i], P[(i + 1) % len(P)]; L = (b - a).length
    u = (b - a) / L; n = Vector((u.y, -u.x)); ang = math.atan2(u.y, u.x)
    def blok(s, z, sir, dub, vis, rgb, van=0.0):
        p = a + u * s + n * (van + dub / 2); m.kutija(p.x, p.y, z0 + z, sir, dub, vis, ang, rgb)
    def ploha(s0, s1, za, zb, rgb, van=0.0):
        p, q = a + u * s0 + n * van, a + u * s1 + n * van
        m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
    def tacka(s, z, van=0.0):
        p = a + u * s + n * van; return (p.x, p.y, z0 + z)
    return L, u, n, blok, ploha, tacka

def najblize_smjeru(P, smjer):
    def ocjena(i):
        d = P[(i + 1) % len(P)] - P[i]
        return d.length * max(0.0, Vector((d.y, -d.x)).normalized().dot(smjer)) ** 3
    return max(range(len(P)), key=ocjena)

def ravan_krov(m, P, z, rgb):
    for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
        q = [P[i] for i in tri]
        if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
        m.poly([(p.x, p.y, z) for p in q], rgb)

def hotel(H_):
    P = tlocrt(H_)
    m = kit.Mreza('Korzo · Hotel Centar')
    zlato = boja('#d9a441'); zlato2 = boja('#9d7526'); tamno = boja('#1f2a47'); sivi = boja('#d9a441')
    staklo = boja('#56707f'); bijelo = boja('#f2f2ee'); svjetlo = boja('#fff1c2')
    sred = sum(P, Vector((0, 0))) / len(P); sm = (najbliza_na_osi(sred) - sred).normalized()
    z0 = min(zt(p.x, p.y) for p in P)
    G, KAT, N = 4.2, 3.2, 4; H = G + KAT * N + 0.8
    fi = najblize_smjeru(P, sm); bocna = (fi - 1) % len(P)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        ploha(0, L, -0.8, H, tamno)
        def trake(s0, s1, za, zb, korak=1.15, sir=0.62, van=0.05):
            br = max(1, int((s1 - s0) / korak)); w = (s1 - s0) / br
            for j in range(br):
                s = s0 + w * (j + 0.5); ploha(s - sir / 2, s + sir / 2, za, zb, staklo, van)
        def okvir_kvadrat(s0, s1, za, zb, rgb, deb=0.45, dub=0.7, unutra=True):
            blok((s0 + s1) / 2, za, s1 - s0, dub, deb, rgb); blok((s0 + s1) / 2, zb - deb, s1 - s0, dub, deb, rgb)
            for s in (s0 + deb / 2, s1 - deb / 2): blok(s, za, deb, dub, zb - za, rgb)
            if unutra:                                          # okomite lamele u okviru
                br = int((s1 - s0 - 2 * deb) / 0.28)
                for j in range(br):
                    s = s0 + deb + (j + 0.5) * (s1 - s0 - 2 * deb) / br
                    ploha(s - 0.07, s + 0.07, za + deb, zb - deb, boja('#c8973a'), 0.12)
            for s in (s0 + deb / 2, s1 - deb / 2):               # bijele tačke svjetla
                z = za + 0.5
                while z < zb - 0.3: blok(s, z, 0.1, 0.06, 0.1, svjetlo, dub); z += 1.5
        if i == fi:
            for j in range(int((L - 0.6) / 1.6) + 1):            # stakleno prizemlje
                s = 0.3 + j * (L - 0.6) / (int((L - 0.6) / 1.6) + 1)
                ploha(s + 0.08, s + (L - 0.6) / (int((L - 0.6) / 1.6) + 1) - 0.08, 0.15, G - 0.55, staklo, 0.05)
            for f in range(N):
                trake(L * 0.35, L * 0.97, G + f * KAT + 0.3, G + f * KAT + 2.85)
            # veliki zlatni okvir na lijevom uglu, preko tri sprata
            za, zb = G - 0.45, H - 0.15; s1 = L * 0.34
            for f in range(N):
                trake(0.75, s1 - 0.55, G + f * KAT + 0.25, G + f * KAT + 2.95, 1.05, 0.9)
                ploha(0.6, s1 - 0.5, G + f * KAT, G + f * KAT + 0.18, tamno, 0.09)
            okvir_kvadrat(0.0, s1, za, zb, zlato, 0.6, 0.85, False)
            # mali zlatni okvir u sredini i dva siva desno
            okvir_kvadrat(L * 0.45, L * 0.66, G + KAT * 1.15, G + KAT * 2.55, zlato, 0.5, 0.75)
            okvir_kvadrat(L * 0.74, L * 0.95, G + KAT * 2.55, H - 0.25, sivi, 0.42, 0.7)
            okvir_kvadrat(L * 0.74, L * 0.95, G + 0.15, G + KAT * 1.6, sivi, 0.42, 0.7)
            blok(L * 0.54, H - 0.2, L * 0.42, 0.18, 1.45, tamno, 0.85)
            p = tacka(L * 0.54, H + 0.52, 1.08)
            tekst('Hotel Centar · natpis', 'HOTEL CENTAR', p, n, 1.2, L * 0.38, boja('#ffffff'), 1.0)
            for s in (L * 0.34, L * 0.745): blok(s, H + 0.5, L * 0.035, 0.08, 0.09, bijelo, 1.0)
        elif i == bocna:
            # zlatni panel s logom uz prednji ugao, sivi okvir gore pozadi i dio velikog zlatnog okvira
            s0, s1 = L - 4.8, L - 2.4
            blok((s0 + s1) / 2, G, s1 - s0, 0.3, H - G - 0.5, zlato2)
            z = G + 0.35; red = 0
            while z < H - 5.0:
                for j in range(3):
                    blok(s0 + 0.45 + j * 0.72 + (red % 2) * 0.3, z, 0.34, 0.05, 0.34, zlato, 0.3)
                z += 0.62; red += 1
            c = tacka((s0 + s1) / 2, H - 2.2, 0.36)
            for t in range(24):
                a_ = 2 * math.pi * t / 24
                blok((s0 + s1) / 2 + 0.68 * math.cos(a_), H - 2.2 + 0.68 * math.sin(a_), 0.2, 0.08, 0.2, bijelo, 0.32)
            tekst('Hotel Centar · logo', 'C', c, n, 0.9, 1.0, boja('#ffffff'), 0.6)
            tekst('Hotel Centar · logo ime', 'CENTAR', tacka((s0 + s1) / 2, H - 3.6, 0.36), n, 0.55, s1 - s0 - 0.2, boja('#ffffff'), 0.6)
            okvir_kvadrat(0.3, 3.0, G + KAT * 1.7, H - 0.5, sivi, 0.42, 0.65)
            for f in range(N): trake(L - 1.5, L - 0.1, G + f * KAT + 0.5, G + f * KAT + 2.5, 0.65, 0.45)
            blok(L - 0.85, G - 0.45, 1.7, 0.75, 0.6, zlato); blok(L - 0.85, H - 0.75, 1.7, 0.75, 0.6, zlato)
            blok(L - 1.6, G - 0.45, 0.35, 0.75, H - G + 0.3, zlato)
            for f in range(2): trake(0.6, 2.8, G + f * KAT + 0.4, G + f * KAT + 2.4)
        else:
            for f in range(N):
                trake(0.8, L - 0.8, G + f * KAT + 0.5, G + f * KAT + 2.5, 2.2, 1.0)
        blok(L / 2, H - 0.12, L + 0.25, 0.3, 0.35, tamno)
        blok(L / 2, H + 0.06, L + 0.3, 0.34, 0.07, bijelo)
    ravan_krov(m, P, z0 + H + 0.02, boja('#b9bcbb'))
    c, u, L, W, _ = obuhvat(P)
    for j, (du, sx, sy, h) in enumerate(((-5.0, 2.2, 1.4, 0.9), (-1.0, 1.2, 1.2, 0.6), (3.5, 3.0, 1.6, 0.7), (7.0, 1.0, 1.0, 1.1))):
        p = c + u * du; m.kutija(p.x, p.y, z0 + H, sx, sy, h, math.atan2(u.y, u.x), boja('#e3e4e1'))
    # zlatni znak u obliku oznake na karti, na lijevom uglu krova
    L, u, n, blok, ploha, tacka = lice(P, m, fi, z0)
    blok(1.4, H, 0.18, 0.18, 0.9, METAL, -0.1)
    krug = [(1.4 + 1.0 * math.cos(math.radians(a_)), H + 2.35 + 1.0 * math.sin(math.radians(a_))) for a_ in range(-45, 226, 18)]
    obris = [tacka(1.4, H + 0.75, 0.05)] + [tacka(s_, z_, 0.05) for s_, z_ in krug]
    m.poly(obris, zlato); m.poly(obris[::-1], zlato)
    tekst('Hotel Centar · znak', 'C', tacka(1.4, H + 2.35, 0.14), n, 1.2, 1.3, boja('#1f2a47'), 0.4)
    m.objekat(col, kit.mat_atribut('Korzo · hotel', 0.55))

def picerija(Q):
    """bašta picerije Centar pred hotelom: dva reda stolova pod četvrtastim teget suncobranima i žardinjere"""
    P = tlocrt(Q); m = kit.Mreza('Korzo · picerija Centar')
    sred = sum(P, Vector((0, 0))) / len(P); sm = (najbliza_na_osi(sred) - sred).normalized()
    z0 = min(zt(p.x, p.y) for p in P)
    L, u, n, blok, ploha, tacka = lice(P, m, najblize_smjeru(P, sm), z0)
    zelena = boja('#1f5b3a'); drvo = boja('#7a5636'); D_ = 4.6
    s0, s1 = 0.4, L - 0.4
    br = int((s1 - s0) / 1.3); w = (s1 - s0) / br
    for j in range(br):                                        # tenda od traka
        a_, b_ = s0 + j * w, s0 + (j + 1) * w
        q = [tacka(a_, 3.55, 0.8), tacka(b_, 3.55, 0.8), tacka(b_, 2.8, D_), tacka(a_, 2.8, D_)]
        rgb = zelena if j % 2 else boja('#276b45'); m.poly(q, rgb); m.poly(q[::-1], rgb)
    blok((s0 + s1) / 2, 2.45, s1 - s0, 0.1, 0.42, zelena, D_ - 0.05)
    tekst('Picerija Centar', 'Pizzeria Centar', tacka((s0 + s1) / 2, 2.67, D_ + 0.09), n, 0.4, 5.0, boja('#ffffff'), 0.7)
    for j in range(5):
        s = s0 + j * (s1 - s0) / 4; blok(s, 0.0, 0.1, 0.1, 2.8, METAL, D_ - 0.1)
    s = s0 + 0.3
    while s < s1:                                              # lampice na rubu tende
        blok(s, 2.35, 0.09, 0.09, 0.09, boja('#ffe39a'), D_ - 0.02); s += 0.55
    s = s0 + 0.9
    while s < s1 - 0.5:                                        # stolovi, stolice i saksije
        if abs(s - L / 2) > 1.3:
            blok(s, 0.1, 0.8, 0.8, 0.7, drvo, 1.9)
            for ds in (-0.75, 0.75): blok(s + ds, 0.1, 0.42, 0.42, 0.55, boja('#2b2b2e'), 2.1)
            blok(s, 0.0, 0.7, 0.55, 0.55, boja('#5b5753'), D_ + 0.1)
            blok(s, 0.55, 0.65, 0.5, 0.6, ZELENILO, D_ + 0.12)
        s += 2.4
    for s in (s0 - 0.2, s1 + 0.2):                             # svjetiljke na uglovima terase
        blok(s, 0.0, 0.14, 0.14, 3.6, METAL, D_ + 0.5); blok(s, 3.6, 0.4, 0.4, 0.45, boja('#fff0c0'), D_ + 0.37)
    m.objekat(col, kit.mat_atribut('Korzo · picerija', 0.5))

def kino(Q):
    """dvorana Kina Sana iza hotela: bijeli zidovi, blagi dvovodni krov, a pozadi (sjeveroistok) ulaz pod
    dugom tamnom nadstrešnicom, bijela dvokrilna vrata, zlatna ploča, dimnjak i rampa s ogradom"""
    P = tlocrt(Q); m = kit.Mreza('Korzo · Kino Sana')
    zid = boja('#e9e8e3'); siva = boja('#63666b'); tamna = boja('#3b3434'); vrata = boja('#f6f6f3')
    z0 = min(zt(p.x, p.y) for p in P); H = 9.0
    zadnja = najblize_smjeru(P, Vector((0.76, 0.65)))
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        ploha(0, L, -0.8, H, zid); ploha(0, L, -0.8, 0.55, siva, 0.04)
        blok(L / 2, H - 0.25, L + 0.5, 0.3, 0.4, tamna)
        if i != zadnja:
            if L > 15:
                for j in range(6): ploha(L * (j + 0.4) / 6, L * (j + 0.4) / 6 + 0.9, 6.0, 6.9, STAKLO, 0.05)
            continue
        d = L * 0.48
        ploha(0, L * 0.16, 5.6, 6.5, siva, 0.05); ploha(L * 0.58, L * 0.96, 1.5, 2.5, siva, 0.05)
        for j in range(5):
            s = L * 0.62 + j * L * 0.07; ploha(s, s + 1.2, 1.65, 2.35, STAKLO, 0.08)
        ploha(L * 0.7, L * 0.7 + 1.0, 5.9, 6.9, siva, 0.05); ploha(L * 0.7 + 0.12, L * 0.7 + 0.88, 6.02, 6.78, STAKLO, 0.08)
        # duga nadstrešnica od tamnog crijepa
        s0, s1 = L * 0.08, L - 0.2
        q = [tacka(s0, 4.35, 0.02), tacka(s1, 4.35, 0.02), tacka(s1, 3.35, 1.9), tacka(s0, 3.35, 1.9)]
        m.poly(q, tamna); m.poly(q[::-1], tamna)
        blok((s0 + s1) / 2, 3.18, s1 - s0, 0.12, 0.2, boja('#2a2626'), 1.82)
        s = s0 + 0.6
        while s < s1:
            q = [tacka(s - 0.04, 4.38, 0.04), tacka(s + 0.04, 4.38, 0.04), tacka(s + 0.04, 3.38, 1.92), tacka(s - 0.04, 3.38, 1.92)]
            m.poly(q, boja('#4c4443')); s += 0.9
        # vrata, ploča sa zastavama, dimnjak, natpis
        ploha(d - 1.25, d + 1.25, 0.15, 2.85, siva, 0.05); ploha(d - 1.1, d + 1.1, 0.15, 2.72, vrata, 0.09)
        ploha(d - 0.03, d + 0.03, 0.15, 2.72, siva, 0.11)
        for ds in (-0.16, 0.16): blok(d + ds, 1.2, 0.06, 0.08, 0.25, METAL, 0.1)
        ploha(d - 3.6, d - 1.8, 1.7, 2.65, boja('#c79a3c'), 0.07)
        for k_, h in enumerate(('#1f3f8f', '#c4262e')):
            ploha(d - 3.45 + k_ * 0.45, d - 3.1 + k_ * 0.45, 2.25, 2.5, boja(h), 0.1)
        blok(d - 5.2, 3.3, 0.36, 0.36, H - 1.4, boja('#c4c8cc'), 0.1)
        blok(d - 5.2, H + 1.9, 0.55, 0.55, 0.18, boja('#9a9ea3'))
        blok(d, 4.75, 6.4, 0.08, 1.15, tamna, 0.02)
        tekst('Kino Sana · natpis', 'KINO SANA', tacka(d, 5.33, 0.14), n, 0.9, 6.0, boja('#f0c66a'), 0.5)
        # rampa s metalnom ogradom pred vratima
        blok(d + 0.8, 0.0, 5.0, 1.7, 0.18, boja('#a6a39c'), 0.0)
        for van in (1.0, 1.75):
            blok(d + 1.2, 1.05, 4.2, 0.07, 0.07, boja('#8d9196'), van)
            blok(d + 1.2, 0.6, 4.2, 0.05, 0.05, boja('#8d9196'), van)
            for j in range(5): blok(d - 0.9 + j * 1.05, 0.1, 0.07, 0.07, 1.0, boja('#8d9196'), van)
        for j, h in enumerate(('#23262b', '#d8d9db', '#6b7078')):          # parkirana auta
            s = L * 0.66 + j * 3.1
            blok(s, 0.35, 1.8, 3.9, 0.7, boja(h), 2.2); blok(s, 1.05, 1.65, 2.0, 0.55, STAKLO, 3.0)
    c, u, L, W, _ = obuhvat(P); v = Vector((-u.y, u.x))
    def T(a_, b_, h): p = c + u * a_ + v * b_; return (p.x, p.y, z0 + H + h)
    pre, vis = 0.35, 1.5
    e = [T(-L / 2 - pre, -W / 2 - pre, 0.1), T(L / 2 + pre, -W / 2 - pre, 0.1), T(L / 2 + pre, W / 2 + pre, 0.1), T(-L / 2 - pre, W / 2 + pre, 0.1)]
    r0, r1 = T(-L / 2 - pre, 0, vis), T(L / 2 + pre, 0, vis)
    krov = boja('#c6c8c6')
    m.poly([e[0], e[1], r1, r0], krov); m.poly([e[2], e[3], r0, r1], krov)
    for s in (-1, 1): m.poly([T(s * L / 2, -s * W / 2, 0), T(s * L / 2, s * W / 2, 0), T(s * L / 2, 0, vis - 0.05)], zid)
    for j in range(-6, 7):                                      # falcovi lima
        for b_ in (-1, 1):
            q = [T(j * L / 13 - 0.05, 0, vis + 0.02), T(j * L / 13 + 0.05, 0, vis + 0.02), T(j * L / 13 + 0.05, b_ * (W / 2 + pre), 0.12), T(j * L / 13 - 0.05, b_ * (W / 2 + pre), 0.12)]
            m.poly(q if b_ < 0 else q[::-1], boja('#aeb0ae'))
    m.objekat(col, kit.mat_atribut('Korzo · Kino Sana', 0.7))

for Z in K['zgrade']: zgrada(Z)
hotel(K['hotel'])
picerija(K['picerija'])
kino(K['kino'])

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
# na mostu preko Zdene pločnik i oprema stoje na ploči mosta, a ne na dnu korita
_mc = k['zdena']['most_ceste']; _a, _b = B(_mc['od']), B(_mc['do'])
def _kota(p):
    return min((t for c in ceste if c['vrsta'] == 'tertiary' for t in c['tacke']), key=lambda t: (t[0] - p[0]) ** 2 + (t[1] - p[1]) ** 2)[2] - ZR
_za, _zb = _kota(_mc['od']), _kota(_mc['do'])
def na_mostu(t):
    d = _b - _a; u_ = (t - _a).dot(d) / d.length_squared
    return u_ if 0 <= u_ <= 1 and (t - _a - d * u_).length < _mc['pola'] + 1.5 else None
def zk(x, y):
    u_ = na_mostu(Vector((x, y))); return zt(x, y) if u_ is None else _za + (_zb - _za) * u_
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
            if na_kolovozu(sr, 0.1) or (j >= 2 and na_mostu(sr) is not None): continue    # most je uži od pločnika
            pts = [(t.x, t.y, zk(t.x, t.y) + 0.2) for t in q]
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
            tm.poly([(t.x, t.y, zk(t.x, t.y) + 0.19) for t in q], rnd.choice(OPEKA))
def strana_tacka(s, v):
    p, d = na_osi(s); return p + Vector((-d.y, d.x)) * v, math.atan2(d.y, d.x)
# svjetiljke Korza: tamni stub s kosim četvrtastim okvirom na vrhu
def sipka(a_, b_, deb, rgb):                      # tanka greda između dvije tačke (x, y, z)
    a_, b_ = Vector(a_), Vector(b_); d = (b_ - a_).normalized()
    p = d.orthogonal().normalized() * deb / 2; q = d.cross(p)
    rub = [p + q, -p + q, -p - q, p - q]
    for i in range(4):
        r0, r1 = rub[i], rub[(i + 1) % 4]
        op.poly([tuple(a_ + r0), tuple(a_ + r1), tuple(b_ + r1), tuple(b_ + r0)], rgb)
        op.poly([tuple(b_ + r0), tuple(b_ + r1), tuple(a_ + r1), tuple(a_ + r0)], rgb)
s = K['plocnik_od'] + 8; i = 0
while s < S[-1] - 5:
    strana = 1 if i % 2 else -1
    p, ang = strana_tacka(s, (POLA + 0.5) * strana); i += 1; s += K['svjetiljke_razmak']
    if na_kolovozu(p, 0.2): continue
    z = zk(p.x, p.y); tamna = boja('#33363b')
    u = Vector((math.cos(ang), math.sin(ang))); v = Vector((-u.y, u.x)) * -strana      # v gleda prema kolovozu
    op.kutija(p.x, p.y, z, 0.45, 0.45, 0.35, ang, boja('#cfcdc6'))
    op.kutija(p.x, p.y, z + 0.3, 0.22, 0.22, 5.1, ang, tamna)
    def T(du, dv, h): q = p + u * du + v * dv; return (q.x, q.y, z + h)
    for du in (-0.42, 0.42):
        sipka(T(0, 0, 5.3), T(du, 0.1, 5.75), 0.11, tamna)
        sipka(T(du, 0.1, 5.75), T(du, 1.55, 6.35), 0.11, tamna)
    for dv, h in ((0.1, 5.75), (1.55, 6.35)): sipka(T(-0.42, dv, h), T(0.42, dv, h), 0.11, tamna)
    sipka(T(0, 0.85, 6.0), T(0, 1.4, 6.22), 0.34, boja('#e9e7dd'))
# veliko drveće uz pločnik
listopadno = [c_ for c_ in D.collections if c_.name.startswith('Proto · listopadno')]
for j, (s_, strana, vel) in enumerate(K.get('stabla', [])):
    p, _ = strana_tacka(s_, (POLA + 2.4) * strana)
    e = D.objects.new('Korzo · stablo %d' % j, None); e.instance_type = 'COLLECTION'
    e.instance_collection = listopadno[j % len(listopadno)]
    e.location = (p.x, p.y, zt(p.x, p.y) - 0.1); e.scale = (vel, vel, vel); e.rotation_euler = (0, 0, j * 2.4)
    col.objects.link(e)
# žardinjere i parkirana auta uz rub
for s0, s1, strana in K['zardinjere']:
    s = s0
    while s < s1:
        p, ang = strana_tacka(s, (POLA + 0.9) * strana); s += 3.2
        if na_kolovozu(p, 0.2): continue
        z = zk(p.x, p.y)
        op.kutija(p.x, p.y, z, 2.0, 0.8, 0.45, ang, boja('#b6b2a8'))
        op.kutija(p.x, p.y, z + 0.45, 1.75, 0.65, 0.4, ang, ZELENILO)
        if rnd.random() < 0.4: op.kutija(p.x, p.y, z + 0.85, 0.9, 0.4, 0.15, ang, CVIJET)
for s0, s1, strana in K['auta']:
    s = s0
    while s < s1:
        p, ang = strana_tacka(s, (POLA + 1.15) * strana); s += 6.0
        if na_kolovozu(p, 0.3) or rnd.random() < 0.3: continue
        z = zk(p.x, p.y) + 0.2; b = rnd.choice(AUTA)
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
        op.kutija(q.x, q.y, zk(q.x, q.y) + 0.12, 3.0, 0.45, 0.012, ang, boja('#dedbd0'))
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
# kiosci u parku pred školom: dva okrugla paviljona s tamnom kupolom i tamni kiosk pekare
for x, z_, vrsta in K.get('kiosci', []):
    c = B((x, z_)); zc = zt(c.x, c.y); tamna = boja('#2b2a2c')
    if vrsta == 'pekara':
        op.kutija(c.x, c.y, zc, 5.2, 3.2, 2.9, 0.11, boja('#34363b'))
        op.kutija(c.x, c.y, zc + 2.9, 5.6, 3.6, 0.25, 0.11, tamna)
        tekst('Pekara Bubo', 'PEKARA BUBO', (c.x + 0.2, c.y - 1.7, zc + 2.55), Vector((0.11, -1.0)).normalized(), 0.5, 4.6, boja('#f0d9a0'), 0.4)
        continue
    kr = lambda r, h: [(c.x + r * math.cos(math.pi * i / 4), c.y + r * math.sin(math.pi * i / 4), zc + h) for i in range(8)]
    prsteni = [(1.7, 0.0), (1.7, 0.9), (1.55, 0.9), (1.55, 2.5), (2.1, 2.55), (1.8, 3.1), (1.1, 3.55), (0.15, 3.8)]
    boje = [boja('#8a8378'), tamna, STAKLO, tamna, tamna, tamna, tamna]
    for (r0, h0), (r1, h1), rgb in zip(prsteni, prsteni[1:], boje):
        a_, b_ = kr(r0, h0), kr(r1, h1)
        for i in range(8): op.poly([a_[i], a_[(i + 1) % 8], b_[(i + 1) % 8], b_[i]], rgb)
    op.kutija(c.x, c.y, zc + 3.75, 0.12, 0.12, 0.6, 0.0, tamna)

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
log('Korzo: zgrada %d, dužina %.0f m' % (len(K['zgrade']) + 3, S[-1]))
