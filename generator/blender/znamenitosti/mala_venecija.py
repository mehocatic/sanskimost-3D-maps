# Faza znamenitosti (generator): "Mala Venecija" u Muhićima - Zdena tik uz Ulicu braće Muhić, od
# velike zelene zgrade na zapad, po Street Viewu i satelitu.
# - plitka voda oko 1,2 m ispod ulice; uz cestu ivičnjak i travnata kosina, uz kuće kameni zid
# - istočno od glavnog mosta svaka kuća ima svoju široku betonsku ploču preko potoka (neke s
#   ogradom), zapadno je potok travnat s ponekim drvenim ili betonskim mostićem
# - glavni most na odvojku Otoke sa žutom ogradom; kolski mostovi na zapadnim odvojcima
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log, osa_plitkog_potoka

col = kolekcija('Mala Venecija · mostići')
rnd = random.Random(44)
m = kit.Mreza('Mala Venecija · mostići i zidovi')
vm = kit.Mreza('Mala Venecija · voda')

KAMEN = [boja(h) for h in ('#a8a296', '#97918a', '#b6b0a2', '#8e877b')]
BETON = boja('#b4b1a8'); BETON_T = boja('#8f8c84'); BIJELO = boja('#e4e1d8'); SLJUNAK = boja('#bdb3a0')
DRVO = [boja('#8a5a32'), boja('#79492a'), boja('#996a3e')]; METAL = boja('#2f3234'); ZELENA = boja('#2e5c3a')
CIGLA = boja('#9c4c38'); RDJA = boja('#7c4a33'); TRAVA = boja('#7f9f52'); ZUTA_OGRADA = boja('#d3ae45')

podaci = citaj(izlaz(o['ime'], 'podaci.json'))
cfg = k['teren']['plitki_potoci'][0]
ZR = k['z_ref']
_t = np.load(izlaz(o['ime'], 'teren.npz'))
def voda_u(p):
    """nivo vode (Blender z) na mjestu p"""
    j = int(round((p.x - float(_t['x0'])) / float(_t['korak']))); i = int(round((-p.y - float(_t['z0'])) / float(_t['korak'])))
    return float(_t['W'][i, j]) - ZR

# osa potoka, zaglađena i usitnjena na ~2 m
osa = [B(p) for p in osa_plitkog_potoka(podaci, cfg) if cfg['x'][0] + 20 < p[0] < cfg['x'][1] - cfg['prijelaz']]
for _ in range(2):
    nova = [osa[0]]
    for a, b in zip(osa[:-1], osa[1:]): nova += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
    osa = nova + [osa[-1]]
duz = [0.0]
for a, b in zip(osa[:-1], osa[1:]): duz.append(duz[-1] + (b - a).length)
LUK = duz[-1]

def mjesto(s):
    """tačka na osi, smjer toka i normala prema cesti (jug)"""
    s = min(max(s, 0.0), LUK - 0.01)
    i = 0
    while i < len(osa) - 2 and duz[i + 1] < s: i += 1
    u = (osa[i + 1] - osa[i]).normalized(); n = Vector((-u.y, u.x))
    if n.y > 0: n = -n
    return osa[i] + u * (s - duz[i]), u, n

KORAK = 2.0
stanice = [i * KORAK for i in range(int(LUK / KORAK) + 1)]
def zagladi(v, r): return [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]
razine = zagladi([voda_u(mjesto(s)[0]) for s in stanice], 3)
tlo = []
for s_ in stanice:
    p_, _, n_ = mjesto(s_)
    tlo.append(max(zt((p_ + n_ * d).x, (p_ + n_ * d).y) for d in (-6.0, 6.0)))
tlo = zagladi(tlo, 3)
def po_stanicama(v, s):
    t = min(max(s / KORAK, 0.0), len(v) - 1.001); i = int(t)
    return v[i] + (v[i + 1] - v[i]) * (t - i)
def voda_na(s): return po_stanicama(razine, s)
def tlo_na(s): return max(po_stanicama(tlo, s), po_stanicama(razine, s) + 0.5)
def stanica_na(x): return min(stanice, key=lambda s_: abs(mjesto(s_)[0].x - x))

# zgrade u blizini
kuce = [[B(p) for p in pts] for pts in tlocrti.values() if any(-870 < p[0] < -300 and 240 < p[1] < 420 for p in pts)]
def u_kuci(t, rub=0.8):
    return any(unutra(P, t + Vector(d)) for P in kuce for d in ((0, 0), (rub, 0), (-rub, 0), (0, rub), (0, -rub)))
def do_ose(t):
    naj = 1e9
    for a, b in zip(osa[::3], osa[3::3]):
        d = b - a; k_ = max(0.0, min(1.0, (t - a).dot(d) / max(1e-6, d.length_squared)))
        naj = min(naj, (t - a - d * k_).length)
    return naj
x_od, x_do = min(p.x for p in osa), max(p.x for p in osa)
ocisti_zelenilo(lambda t: x_od - 8 < t.x < x_do + 8 and 240 < -t.y < 420 and do_ose(t) < 5.5)

# glavni most (Otoke): od-do iz konfiguracije mostova preko potoka
gm = next(m_ for m_ in k['teren']['mostovi_potoka'] if m_['opis'].startswith('glavni most'))
GA, GB = B(gm['od']), B(gm['do']); GZ = gm['kote'][0] - ZR

# trotoar, oznake i kolovoz koji bi lebdjeli nad koritom
import bmesh
for ime, sir_ in (('Trotoari', 3.3), ('Oznake', 2.6), ('Kolovoz', 2.2)):
    ob = D.objects.get(ime)
    if not ob: continue
    bm = bmesh.new(); bm.from_mesh(ob.data)
    van = []
    for f in bm.faces:
        c = f.calc_center_median().xy
        if x_od < c.x < x_do and 240 < -c.y < 420 and (c - (GA + GB) / 2).length > 10 and do_ose(c) < sir_: van.append(f)
    bmesh.ops.delete(bm, geom=van, context='FACES'); bm.to_mesh(ob.data); bm.free()

# Ulica braće Muhić: obale i spuštanje terena ne smiju zahvatiti kolovoz
cesta = [B(p) for p in next(r for r in podaci['roads'] if r['id'] == cfg['uz_cestu']['cesta'])['points']]
def do_ceste(t):
    naj = 1e9
    for a, b in zip(cesta[:-1], cesta[1:]):
        d = b - a; k_ = max(0.0, min(1.0, (t - a).dot(d) / max(1e-6, d.length_squared)))
        naj = min(naj, (t - a - d * k_).length)
    return naj
def do_ruba(s, najvise):
    """koliko se obala smije širiti prema cesti"""
    p, _, n = mjesto(s); d = 2.5
    while d < najvise and do_ceste(p + n * (d + 0.3)) > 3.0: d += 0.3
    return d

# ========================================= voda i obale ============================================
POLA = cfg['pola']
# mreža terena (2 m) bi nazubljeno virila iz vode: oko ose se spušta na dno, a rub pokrivaju obale
ter = D.objects['Teren'].data
for vrh in ter.vertices:
    t = vrh.co.xy
    if not (x_od < t.x < x_do and 240 < -t.y < 420) or do_ose(t) > 4.9 or do_ceste(t) < 3.4: continue
    s_ = min(stanice[::2], key=lambda q: (mjesto(q)[0] - t).length_squared)
    vrh.co.z = min(vrh.co.z, voda_na(s_) - 0.35)
ter.update()
def ploha_gore(pts, rgb):
    a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
    if (b - a).cross(c - a).z < 0: pts = pts[::-1]
    m.poly(pts, rgb)

def traka(s0, s1, d0, z0, d1, z1, rgb):
    """kosa traka između dva odmaka od ose (+ prema cesti); z0, z1 su funkcije stanice"""
    a, _, na = mjesto(s0); b, _, nb = mjesto(s1)
    ploha_gore([(a.x + na.x * d0, a.y + na.y * d0, z0(s0)), (b.x + nb.x * d0, b.y + nb.y * d0, z0(s1)),
                (b.x + nb.x * d1, b.y + nb.y * d1, z1(s1)), (a.x + na.x * d1, a.y + na.y * d1, z1(s0))], rgb)

voda_z = lambda s: voda_na(s) + 0.05
dno_z = lambda s: voda_na(s) - 0.35
vrh_z = lambda s: tlo_na(s) + 0.08
def uz_cestu(x): return cfg['uz_cestu']['x'][0] - 2 < x < cfg['uz_cestu']['x'][1] + 4
def blizu_ceste(s): return do_ruba(s, 7.0) < 6.6
def sa_zidom(x): return uz_cestu(x) or -602 < x < -552

for i in range(len(stanice) - 1):
    s0, s1 = stanice[i], stanice[i + 1]
    p, u, n = mjesto((s0 + s1) / 2); ang = math.atan2(u.y, u.x)
    a, _, na = mjesto(s0); b, _, nb = mjesto(s1)
    w = POLA + 0.15
    vm.poly([(a.x - na.x * w, a.y - na.y * w, voda_z(s0)), (a.x + na.x * w, a.y + na.y * w, voda_z(s0)),
             (b.x + nb.x * w, b.y + nb.y * w, voda_z(s1)), (b.x - nb.x * w, b.y - nb.y * w, voda_z(s1))][::-1], (0.24, 0.50, 0.52))
    kraj_mosta = (p - (GA + GB) / 2).length < 4.5
    # južna strana (prema cesti)
    if uz_cestu(p.x):
        traka(s0, s1, 2.55, dno_z, 3.1, vrh_z, TRAVA)
        traka(s0, s1, 3.1, lambda s: vrh_z(s) - 0.14, max(3.2, min(do_ruba(s0, 5.2), do_ruba(s1, 5.2))), lambda s: vrh_z(s) - 0.14, TRAVA)
        if not kraj_mosta:
            q = p + n * 3.28
            m.kutija(q.x, q.y, vrh_z((s0 + s1) / 2) - 0.25, KORAK + 0.05, 0.3, 0.34, ang, BIJELO if i % 2 else BETON)
    elif blizu_ceste(s0) or blizu_ceste(s1):
        d_ = max(2.7, min(do_ruba(s0, 4.8), do_ruba(s1, 4.8)))
        traka(s0, s1, 2.3, dno_z, d_, vrh_z, TRAVA)
    else:
        traka(s0, s1, 2.3, dno_z, 4.8, vrh_z, TRAVA)
        traka(s0, s1, 4.8, vrh_z, 6.6, lambda s: zt(*(mjesto(s)[0] + mjesto(s)[2] * 6.6)) + 0.04, TRAVA)
    # sjeverna strana (prema kućama): kameni zid ili travnata kosina
    q = p - n * (POLA + 0.35)
    if sa_zidom(p.x) and not kraj_mosta and not u_kuci(q, 0.2):
        z0 = dno_z((s0 + s1) / 2) - 0.3; z1 = vrh_z((s0 + s1) / 2) + 0.08
        m.kutija(q.x, q.y, z0, KORAK + 0.04, 0.45, z1 - z0, ang, KAMEN[(i // 2) % 4])
        m.kutija(q.x, q.y, z1, KORAK + 0.06, 0.58, 0.12, ang, BETON)
        traka(s0, s1, -(POLA + 0.55), lambda s: vrh_z(s) + 0.02, -(POLA + 3.6), lambda s: zt(*(mjesto(s)[0] - mjesto(s)[2] * (POLA + 3.6))) + 0.05, TRAVA)
    elif not sa_zidom(p.x):
        traka(s0, s1, -2.3, dno_z, -4.8, vrh_z, TRAVA)
        traka(s0, s1, -4.8, vrh_z, -6.6, lambda s: zt(*(mjesto(s)[0] - mjesto(s)[2] * 6.6)) + 0.04, TRAVA)

# kameni temelj pod kućama koje stoje uz samu vodu
for P in kuce:
    if min(do_ose(q) for q in P) > 4.0: continue
    Q = uvuci(P, -0.4)
    s_ = stanica_na(P[0].x)
    z0, z1 = dno_z(s_) - 0.4, tlo_na(s_) + 0.15
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        obje_strane(m, [(a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, z1), (a.x, a.y, z1)], KAMEN[i % 4])
    ploha_krova(m, Q, z1, BETON)

# ============================================== mostići =============================================
def most(a, b, za, zb, sir, tip):
    d = b - a; L = d.length; u = d / L; v = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
    luk = {3: 0.85, 4: 0.12, 5: 0.5}.get(tip, 0.0)
    br = max(4, int(L / 0.55))
    def z_na(t): return za + (zb - za) * t + luk * math.sin(math.pi * t)
    rgb_pod = {0: BETON, 1: BETON_T, 2: None, 3: CIGLA, 4: BIJELO, 5: None, 6: BETON}[tip]
    for i in range(br):
        t = (i + 0.5) / br; c = a + d * t; z = z_na(t); dl = L / br
        if tip in (2, 5):                                       # drvene daske
            m.kutija(c.x, c.y, z - 0.12, dl - 0.07, sir, 0.12, ang, DRVO[i % 3] if tip == 2 else DRVO[(i * 2) % 3])
            for st in (-1, 1):
                q = c + v * st * (sir / 2 - 0.15)
                m.kutija(q.x, q.y, z - 0.34, dl + 0.04, 0.18, 0.22, ang, DRVO[1])
        else:
            m.kutija(c.x, c.y, z - 0.3, dl + 0.04, sir, 0.3, ang, rgb_pod)
            if tip == 3: m.kutija(c.x, c.y, z, dl - 0.05, sir - 0.4, 0.03, ang, KAMEN[i % 4])
    for st in (-1, 1):
        off = v * st * (sir / 2 - 0.08)
        def T(t, h):
            c = a + d * t + off; return (c.x, c.y, z_na(t) + h)
        stub = max(2, int(L / 1.6))
        if tip in (1, 2, 5):                                    # ograda od cijevi ili drveta
            rgb = {1: METAL if rnd.random() < 0.5 else ZELENA, 2: DRVO[1], 5: RDJA}[tip]
            deb = 0.07 if tip == 1 else 0.13
            for i in range(stub + 1): greda(m, T(i / stub, -0.05), T(i / stub, 1.0), deb, rgb)
            for i in range(stub * 2):
                greda(m, T(i / (stub * 2), 1.0), T((i + 1) / (stub * 2), 1.0), deb, rgb)
                greda(m, T(i / (stub * 2), 0.55), T((i + 1) / (stub * 2), 0.55), deb * 0.6, rgb)
            if tip == 5:                                        # ukrštene letve
                for i in range(stub): greda(m, T(i / stub, 0.05), T((i + 1) / stub, 0.95), 0.07, rgb)
        elif tip == 3:                                          # puni zidani parapet
            for i in range(br):
                t = (i + 0.5) / br; c = a + d * t + off
                m.kutija(c.x, c.y, z_na(t), L / br + 0.04, 0.22, 0.55, ang, CIGLA)
                m.kutija(c.x, c.y, z_na(t) + 0.55, L / br + 0.05, 0.3, 0.1, ang, KAMEN[2])
        elif tip == 4:                                          # bijeli stubići s lancem i stubovi kapije
            for i in range(1, 4):
                c = a + d * (i / 4) + off
                m.kutija(c.x, c.y, z_na(i / 4), 0.16, 0.16, 0.65, ang, BIJELO)
            for i in range(8): greda(m, T(0.25 / 8 * 0 + i / 8, 0.55), T((i + 1) / 8, 0.55), 0.05, METAL)
            for t in (0.0, 1.0):
                c = a + d * t + off
                m.kutija(c.x, c.y, z_na(t) - 0.3, 0.45, 0.45, 1.55, ang, KAMEN[1])
                m.kutija(c.x, c.y, z_na(t) + 1.25, 0.56, 0.56, 0.12, ang, BIJELO)
        elif tip == 6:                                          # samo nizak rubnjak
            c = a + d * 0.5 + off; greda(m, T(0.0, 0.1), T(1.0, 0.1), 0.2, KAMEN[2])
    # upornjaci i stub u vodi
    for t, h in ((0.02, za), (0.98, zb)):
        c = a + d * t
        m.kutija(c.x, c.y, h - 2.2, 0.7, sir + 0.25, 1.9, ang, KAMEN[3])
    if tip != 3 and L > 8:
        c = a + d * rnd.uniform(0.42, 0.58)
        m.kutija(c.x, c.y, min(za, zb) - 3.5, 0.5, sir * 0.7, min(za, zb) - 0.3 - (min(za, zb) - 3.5), ang, BETON_T)

# istočni kraj Ulice braće Muhić je u području centra gdje je cesta samo boja na mreži terena
# (nazubljena), pa dobija pravu traku asfalta s ivicama
for a_, b_ in zip(cesta[:-1], cesta[1:]):
    d = b_ - a_; br = max(1, int(d.length / 3.0)); u = d.normalized(); v = Vector((-u.y, u.x))
    for i in range(br):
        q0, q1 = a_.lerp(b_, i / br), a_.lerp(b_, (i + 1) / br)
        if not -337 < (q0.x + q1.x) / 2 < -270: continue
        def z_(r): return zt(r.x, r.y) + 0.1
        for od_, do_, rgb, dz in ((-2.8, 2.8, boja('#55585c'), 0.02), (-3.4, -2.8, BETON, 0.05), (2.8, 3.4, BETON, 0.05)):
            ploha_gore([(r.x, r.y, z_(q) + dz) for r, q in ((q0 + v * od_, q0), (q1 + v * od_, q1), (q1 + v * do_, q1), (q0 + v * do_, q0))], rgb)

mostova = 0
def ograda(a, b, z, rgb, visina=0.95, razmak=1.4, deb=0.07):
    """ograda od cijevi između tačaka a i b (Vector 2D) na visini z"""
    br = max(1, int((b - a).length / razmak))
    for i in range(br + 1):
        q = a.lerp(b, i / br); greda(m, (q.x, q.y, z - 0.1), (q.x, q.y, z + visina), deb, rgb)
    for h in (visina, visina * 0.55):
        greda(m, (a.x, a.y, z + h), (b.x, b.y, z + h), deb, rgb)

def ploca(s, sirina, ograda_rgb):
    """široka betonska ploča preko potoka s okruglim stubom u sredini"""
    p, u, n = mjesto(s)
    a = p + n * 3.45; b = p - n * (POLA + 0.75)
    z = tlo_na(s) + 0.2; c = (a + b) / 2; ang = math.atan2((b - a).y, (b - a).x)
    m.kutija(c.x, c.y, z - 0.3, (b - a).length, sirina, 0.3, ang, BETON)
    m.kutija(c.x, c.y, z, (b - a).length - 0.1, sirina - 0.25, 0.03, ang, boja('#c2beb2'))
    m.kutija(p.x, p.y, dno_z(s) - 0.4, 0.55, 0.55, z - 0.3 - (dno_z(s) - 0.4), 0.78, BETON_T)
    if ograda_rgb:
        for st in (-1, 1):
            v = u * st * (sirina / 2 - 0.1)
            ograda(a + v, b + v, z, ograda_rgb)

# istočni dio: svaka kuća ima svoju ploču [x, širina, boja ograde]
for x, sirina, rgb in ((-346, 4.6, None), (-362, 2.8, METAL), (-381, 5.2, None), (-399, 2.0, ZELENA), (-418, 4.2, None),
                       (-437, 5.8, None), (-455, 2.4, METAL), (-470, 4.8, None), (-488, 3.4, BIJELO), (-504, 5.0, None),
                       (-521, 2.6, None)):
    s = stanica_na(x)
    p, u, n = mjesto(s)
    ploca(s, sirina, rgb); mostova += 1
    # prilaz od ploče do kuće
    q = p - n * (POLA + 0.75); t = 0.0
    while t < 5.5 and not u_kuci(q - n * (t + 1.0), 0.15):
        a_, b_ = q - n * t, q - n * (t + 1.0); t += 1.0
        v = u * (min(sirina, 3.0) / 2)
        ploha_gore([(r.x, r.y, max(zt(r.x, r.y), tlo_na(s)) + 0.09) for r in (a_ - v, b_ - v, b_ + v, a_ + v)], SLJUNAK if x % 3 else BETON)

# zapadni dio: rjeđi, travnate obale (drveni s tamnom ogradom, betonski, kameni)
for x, tip, sirina in ((-585, 5, 1.7), (-628, 0, 1.8), (-707, 2, 1.5), (-748, 1, 1.7), (-800, 6, 2.4)):
    s = stanica_na(x); p, u, n = mjesto(s)
    a = p + n * 4.7; b = p - n * 4.7
    if u_kuci(a, 0.5) or u_kuci(b, 0.5): continue
    most(a, b, tlo_na(s) + 0.14, tlo_na(s) + 0.14, sirina, tip); mostova += 1

# kolski mostovi na zapadnim odvojcima ceste
for od, do in (((-679.4, 366.0), (-686.6, 352.6)), ((-657.8, 355.8), (-666.6, 342.4))):
    a, b = B(od), B(do)
    most(a, b, zt(a.x, a.y) + 0.16, zt(b.x, b.y) + 0.16, 4.0, 6); mostova += 1

# ============================== glavni most na odvojku Otoke =======================================
d = GB - GA; L = d.length; u = d / L; v = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
c = (GA + GB) / 2
m.kutija(c.x, c.y, GZ - 0.55, L, 7.4, 0.5, ang, BETON)                      # ploča pod kolovozom
ploha_gore([(r.x, r.y, GZ + 0.07) for r in (GA - v * 2.9, GB - v * 2.9, GB + v * 2.9, GA + v * 2.9)], boja('#55585c'))
sr = min(range(len(stanice)), key=lambda i: (mjesto(stanice[i])[0] - c).length)
for st in (-1, 1):
    r = v * st * 3.3
    q = c + r
    m.kutija(q.x, q.y, GZ - 0.05, L - 1.0, 0.65, 0.3, ang, BIJELO)             # betonski vijenac
    ograda(GA + u * 1.5 + r, GB - u * 1.5 + r, GZ + 0.25, ZUTA_OGRADA, 1.05, 1.8, 0.11)
for t in (0.2, 0.8):                                                          # upornjaci
    q = GA + d * t
    m.kutija(q.x, q.y, dno_z(stanice[sr]) - 0.5, 0.9, 7.6, GZ - 0.55 - (dno_z(stanice[sr]) - 0.5), ang, KAMEN[3])
mostova += 1

# pješački mostići, svaki drugačiji
mjesta_x = [-757, -743, -729, -716, -702, -694, -673, -649, -638, -627, -614, -601, -589, -577, -564]
tipovi = [2, 1, 0, 4, 5, 3, 1, 2, 4, 0, 3, 5, 6, 1, 2]
for x, tip in zip(mjesta_x, tipovi):
    s = min(stanice, key=lambda s_: abs(mjesto(s_)[0].x - x))
    p, u, n = mjesto(s)
    kos = u * rnd.uniform(-0.7, 0.7)
    jug = 5.8
    while jug > 3.0 and do_ceste(p + n * jug + kos) < 3.5: jug -= 0.3
    a = p + n * jug + kos; b = p - n * 6.3 - kos
    if u_kuci(a, 0.5) or u_kuci(b, 0.5): continue
    za = max(zt(a.x, a.y) + 0.14, voda_na(s) + 0.75)
    zb = max(zt(b.x, b.y) + 0.14, vrh_zida(s) + 0.16)
    sir = {0: 1.5, 1: 1.7, 2: 1.4, 3: 2.2, 4: 2.4, 5: 1.6, 6: 2.6}[tip] * rnd.uniform(0.9, 1.15)
    most(a, b, za, zb, sir, tip); mostova += 1
    stazica(b, (b - a).normalized(), min(1.6, sir * 0.75))
    # cvijeće ili saksije na ulazu
    if rnd.random() < 0.5:
        for st in (-1, 1):
            q = b + u * st * (sir / 2 + 0.35)
            z = zt(q.x, q.y)
            m.kutija(q.x, q.y, z, 0.45, 0.45, 0.4, rnd.random(), CIGLA)
            m.kutija(q.x, q.y, z + 0.4, 0.55, 0.55, 0.3, rnd.random(), boja(rnd.choice(['#b8322e', '#d79a2b', '#a8468c', '#4f8a3c'])))

# vrbe i niže drveće uz vodu, između mostića
listopadno = [c_ for c_ in D.collections if c_.name.startswith('Proto · listopadno')]
for j, (x, strana, vel) in enumerate([(-750, -1, 0.8), (-723, 1, 0.6), (-709, -1, 0.7), (-668, -1, 0.9), (-643, 1, 0.55),
                                      (-632, -1, 0.75), (-608, -1, 0.95), (-595, 1, 0.6), (-583, -1, 0.7), (-570, -1, 0.85)]):
    s = min(stanice, key=lambda s_: abs(mjesto(s_)[0].x - x))
    p, u, n = mjesto(s); q = p + n * (4.2 if strana > 0 else -7.2)
    if u_kuci(q, 1.5) or do_ceste(q) < 3.8: continue
    e = D.objects.new('Mala Venecija · vrba %d' % j, None); e.instance_type = 'COLLECTION'
    e.instance_collection = listopadno[j % len(listopadno)]
    e.location = (q.x, q.y, zt(q.x, q.y) - 0.2); e.scale = (vel, vel, vel * 0.85); e.rotation_euler = (0, 0, j * 1.7)
    col.objects.link(e)

m.objekat(col, kit.mat_atribut('Mala Venecija · gradnja', 0.85))
w = vm.objekat(col, kit.mat_voda())
log('Mala Venecija: %d mostova duž %.0f m Zdene' % (mostova, LUK))
