# Faza znamenitosti (generator): ušće Zdene kod Konzuma, po Street Viewu, satelitu i korisnikovoj skici:
# zgrada "Lovca" (bijela sa zelenim okvirima i strmim zabatima od crijepa do zemlje), uski zeleni
# pješački most s drvenim podom, kamena šetnica oko Konzuma uz Sanu sa zelenim pojasom i velikim
# drvećem, stepenice s Gradskog mosta i parking stanara.
import bpy, os, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); K = k['zdena']
BIJELO = (0.82, 0.83, 0.80); ZELENO = (0.07, 0.27, 0.12); CRIJEP = (0.21, 0.07, 0.05); STAKLO = (0.08, 0.17, 0.17)
SOKL = (0.36, 0.35, 0.33); DRVO = (0.40, 0.23, 0.09); KAMEN = [(0.58, 0.54, 0.46), (0.48, 0.45, 0.40), (0.66, 0.62, 0.53), (0.52, 0.47, 0.39)]
FUGA = (0.30, 0.28, 0.25); ASFALT = (0.20, 0.20, 0.21); LINIJA = (0.85, 0.85, 0.82); ZID = (0.55, 0.53, 0.49)
METAL = (0.20, 0.22, 0.23)
AUTA = [(0.05, 0.06, 0.08), (0.75, 0.76, 0.78), (0.52, 0.05, 0.05), (0.06, 0.14, 0.35), (0.22, 0.24, 0.27)]
rnd = random.Random(23)

col = D.collections.new('Zdena · Lovac i šetnica'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
def B(p): return Vector((p[0], -p[1]))

# --- zgrada Lovca ------------------------------------------------------------------------------------
tlocrti = {b['id']: b['points'] for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
pts = [B(p) for p in tlocrti[K['lovac']]]
if (pts[0] - pts[-1]).length < 0.1: pts.pop()
C = sum(pts, Vector((0, 0))) / len(pts)
duga = max(range(len(pts)), key=lambda i: (pts[(i + 1) % len(pts)] - pts[i]).length)
U = (pts[(duga + 1) % len(pts)] - pts[duga]).normalized(); N = Vector((-U.y, U.x))
L = max(p.dot(U) for p in pts) - min(p.dot(U) for p in pts)
W = max(p.dot(N) for p in pts) - min(p.dot(N) for p in pts)
z0 = zt(*(pts and (Vector((K['lovac_procelje'][0], -K['lovac_procelje'][1])) * 0.35 + C * 0.65)))   # nivo ulice, ne rijeke
m = kit.Mreza('Lovac · zgrada'); ang = math.atan2(U.y, U.x)
def P(u, n, z): p = C + U * u + N * n; return (p.x, p.y, z0 + z)
def dvostrano(q, rgb): m.poly(q, rgb); m.poly(q[::-1], rgb)
def kutija(u, n, z, su, sn, h, rgb):
    p = C + U * u + N * n; m.kutija(p.x, p.y, z0 + z, su, sn, h, ang, rgb)
H = 8.4
kutija(0, 0, -3.0, L, W, H + 3.0, BIJELO)
kutija(0, 0, -3.0, L + 0.12, W + 0.12, 3.6, SOKL)
kutija(0, 0, H, L + 0.2, W + 0.2, 0.3, ZELENO)
for s in (-1, 1):                                        # trake prozora sa zelenim okvirima
    for z in (1.0, 3.8, 6.4):
        for i in range(int(L / 2.3)):
            u = -L / 2 + (i + 0.5) * L / int(L / 2.3)
            kutija(u, s * (W / 2 + 0.04), z - 0.12, 1.75, 0.08, 1.74, ZELENO)
            kutija(u, s * (W / 2 + 0.09), z, 1.45, 0.06, 1.5, STAKLO)
for s in (-1, 1):
    for z in (1.0, 3.8, 6.4):
        for n in (-W / 4, W / 4):
            kutija(s * (L / 2 + 0.04), n, z - 0.12, 0.08, 2.1, 1.74, ZELENO)
            kutija(s * (L / 2 + 0.09), n, z, 0.06, 1.8, 1.5, STAKLO)
# tri krova uporedo (sljemena po dužini) sa staklenim zabatima na oba kraja
for i in range(3):
    n0, n1 = -W / 2 + i * W / 3, -W / 2 + (i + 1) * W / 3; nc = (n0 + n1) / 2; vrh = H + 2.5
    dvostrano([P(-L / 2 - 0.4, n0, H + 0.3), P(L / 2 + 0.4, n0, H + 0.3), P(L / 2 + 0.4, nc, vrh), P(-L / 2 - 0.4, nc, vrh)], CRIJEP)
    dvostrano([P(-L / 2 - 0.4, n1, H + 0.3), P(L / 2 + 0.4, n1, H + 0.3), P(L / 2 + 0.4, nc, vrh), P(-L / 2 - 0.4, nc, vrh)], CRIJEP)
    for s in (-1, 1):
        dvostrano([P(s * L / 2, n0 + 0.2, H + 0.3), P(s * L / 2, n1 - 0.2, H + 0.3), P(s * L / 2, nc, vrh - 0.2)], STAKLO)
# pročelje prema Korzu: dvije etaže terasa sa zelenim ogradama i veliki zeleni kosi nosači u obliku "M"
KORZO = B(K['lovac_procelje'])
S_ = 1 if (C + U * L / 2 - KORZO).length < (C - U * L / 2 - KORZO).length else -1
UF = S_ * (L / 2 + 1.55); SF = max(W, K.get('lovac_sirina_procelja', 13.0)); VRH = H + 5.4
ZEL2 = (0.16, 0.30, 0.13)
for z in (3.2, 6.1):
    kutija(S_ * (L / 2 + 0.75), 0, z, 1.6, SF - 0.6, 0.5, BIJELO)
    for h in (0.75, 1.05, 1.35): kutija(S_ * (L / 2 + 1.5), 0, z + h, 0.06, SF - 0.6, 0.07, ZEL2)
    for j in range(int(SF / 1.6) + 1):
        kutija(S_ * (L / 2 + 1.5), -SF / 2 + 0.35 + j * (SF - 0.7) / int(SF / 1.6), z + 0.5, 0.07, 0.07, 0.9, ZEL2)
kutija(S_ * (L / 2 + 0.06), 0, 0.2, 0.1, SF - 1.0, 2.5, STAKLO)
def nosac(n0, z0_, n1, z1_, sir=0.62):
    for du in (0.0, 0.28):
        dvostrano([P(UF + S_ * du, n0 - sir / 2, z0_), P(UF + S_ * du, n0 + sir / 2, z0_), P(UF + S_ * du, n1 + sir / 2, z1_), P(UF + S_ * du, n1 - sir / 2, z1_)], ZEL2)
    for dn in (-sir / 2, sir / 2):
        dvostrano([P(UF, n0 + dn, z0_), P(UF + S_ * 0.28, n0 + dn, z0_), P(UF + S_ * 0.28, n1 + dn, z1_), P(UF, n1 + dn, z1_)], ZEL2)
for s in (-1, 1):
    nosac(s * SF / 2, 0.0, 0.0, VRH)                          # velika dva kraka do srednjeg šiljka
    nosac(s * SF / 3, VRH, s * SF / 6, VRH * 0.66)            # bočni šiljci
    nosac(s * SF / 3, VRH, s * SF / 2, VRH * 0.62, 0.4)
for nc in (-SF / 3, 0.0, SF / 3):                             # staklo u šiljcima
    dvostrano([P(UF - S_ * 0.35, nc - 1.5, H + 0.6), P(UF - S_ * 0.35, nc + 1.5, H + 0.6), P(UF - S_ * 0.35, nc, VRH - 0.5)], STAKLO)
kutija(S_ * (L / 2 + 1.62), -SF * 0.17, 2.55, 0.12, 4.2, 0.85, (0.30, 0.02, 0.03))
kutija(S_ * (L / 2 + 1.62), SF * 0.05, 5.5, 0.12, 6.0, 0.55, ZELENO)
m.objekat(col, kit.mat_atribut('Lovac · fasada', 0.7))
nf = U * S_
for red, nn, zz, vis, sir in (('CIDACCO', -SF * 0.17, 2.97, 0.75, 3.8), ('RESTORAN LOVAC', SF * 0.05, 5.78, 0.45, 5.6)):
    t = D.curves.new('Lovac · natpis', 'FONT'); t.body = red; t.size = vis; t.align_x = 'CENTER'; t.align_y = 'CENTER'; t.extrude = 0.05
    ob = D.objects.new('Lovac · natpis', t); col.objects.link(ob)
    p = C + U * S_ * (L / 2 + 1.72) + N * nn; ob.location = (p.x, p.y, z0 + zz)
    ob.rotation_euler = (math.pi / 2, 0, math.atan2(nf.x, -nf.y))
    t.materials.append(kit.mat_boja('Lovac · slova', (0.85, 0.85, 0.82), 0.5, emit=0.2))

# --- pješački most: uski, zeleni, s drvenim podom ----------------------------------------------------
d = kit.Mreza('Zdena · most i šetnica')
a, b = B(K['most'][0]), B(K['most'][1]); ud = (b - a).normalized(); nd = Vector((-ud.y, ud.x)); LM = (b - a).length
ma = math.atan2(ud.y, ud.x); za, zb = zt(a.x, a.y) + 0.25, zt(b.x, b.y) + 0.25; SM = K.get('most_sirina', 2.0)
br = int(LM / 0.45)
for i in range(br):
    t = (i + 0.5) / br; p = a + ud * (LM * t); z = za + (zb - za) * t + 0.35 * math.sin(math.pi * t)
    d.kutija(p.x, p.y, z - 0.12, LM / br - 0.06, SM, 0.12, ma, DRVO if i % 2 else (0.34, 0.19, 0.07))
    for s in (-1, 1):
        q = p + nd * s * SM / 2
        d.kutija(q.x, q.y, z - 0.5, LM / br + 0.03, 0.14, 0.4, ma, ZELENO)       # nosač
        d.kutija(q.x, q.y, z + 1.0, LM / br + 0.03, 0.1, 0.1, ma, ZELENO)        # rukohvat
        d.kutija(q.x, q.y, z + 0.55, LM / br + 0.03, 0.05, 0.05, ma, ZELENO)
        if i % 3 == 0: d.kutija(q.x, q.y, z - 0.1, 0.09, 0.09, 1.15, ma, ZELENO)
for t in (0.0, 1.0):                                      # kameni upornjaci
    p = a + ud * (LM * t); z = za + (zb - za) * t
    d.kutija(p.x, p.y, z - 3.0, 1.0, SM + 0.4, 2.65, ma, ZID)

# --- kamena šetnica --------------------------------------------------------------------------------
def traka(linija, sirina):
    """ploče kamena u tri reda, svaka prati teren; ispod je tamnija podloga (fuge)"""
    P_ = [B(p) for p in linija]
    for p, q in zip(P_[:-1], P_[1:]):
        dl = (q - p).length; u = (q - p) / dl; n = Vector((-u.y, u.x)); br_ = max(1, int(dl / 1.1)); w = dl / br_
        for i in range(br_):
            def tacka(s, t, dz): r = p + u * s + n * t; return (r.x, r.y, zt(r.x, r.y) + dz)
            s0, s1 = i * w, (i + 1) * w
            d.poly([tacka(s0, -sirina / 2 - 0.18, 0.12), tacka(s1, -sirina / 2 - 0.18, 0.12),
                    tacka(s1, sirina / 2 + 0.18, 0.12), tacka(s0, sirina / 2 + 0.18, 0.12)], FUGA)
            redova = 3; sr = sirina / redova; pom = (i % 2) * 0.3
            for r in range(redova):
                t0 = -sirina / 2 + r * sr + 0.07; t1 = t0 + sr - 0.14
                x0 = s0 + 0.07 + (pom if r % 2 else 0); x1 = min(dl, s1 - 0.07 + (pom if r % 2 else 0))
                d.poly([tacka(x0, t0, 0.17), tacka(x1, t0, 0.17), tacka(x1, t1, 0.17), tacka(x0, t1, 0.17)], rnd.choice(KAMEN))
traka(K['setnica'], K['setnica_sirina'])

# --- stepenice s mosta -----------------------------------------------------------------------------
a, b = B(K['stepenice'][0]), B(K['stepenice'][1]); ud = (b - a).normalized(); nd = Vector((-ud.y, ud.x)); LS = (b - a).length
ma = math.atan2(ud.y, ud.x); gore, dolje = K['stepenice_visina'], zt(b.x, b.y) + 0.17; br = 11
for i in range(br):
    p = a + ud * (LS * (i + 0.5) / br); z = gore - (gore - dolje) * (i + 1) / (br + 1)
    d.kutija(p.x, p.y, min(zt(p.x, p.y), z) - 0.5, LS / br + 0.02, 3.2, z - min(zt(p.x, p.y), z) + 0.5, ma, KAMEN[i % 3])
    for s in (-1, 1):
        q = p + nd * s * 1.8
        d.kutija(q.x, q.y, min(zt(q.x, q.y), z) - 0.5, LS / br + 0.02, 0.35, z - min(zt(q.x, q.y), z) + 0.85, ma, ZID)
        if i % 2 == 0: d.kutija(q.x, q.y, z + 0.35, 0.08, 0.08, 0.95, ma, METAL)
        d.kutija(q.x, q.y, z + 1.3, LS / br + 0.05, 0.08, 0.08, ma, METAL)

# --- parking stanara -------------------------------------------------------------------------------
for kv in K['parking']:                                  # [centar x, z, smjer x, z, mjesta]
    c = B(kv[:2]); u = B(kv[2:4]).normalized(); n = Vector((-u.y, u.x)); br = kv[4]; an = math.atan2(u.y, u.x)
    duz = br * 2.6
    def tacka(s, t, dz): r = c + u * s + n * t; return (r.x, r.y, zt(r.x, r.y) + dz)
    for i in range(br):
        s0 = -duz / 2 + i * 2.6
        q = [tacka(s0, -2.7, 0.14), tacka(s0 + 2.6, -2.7, 0.14), tacka(s0 + 2.6, 2.7, 0.14), tacka(s0, 2.7, 0.14)]
        d.poly(q, ASFALT)
        p = c + u * s0; d.kutija(p.x, p.y, zt(p.x, p.y) + 0.15, 0.12, 4.6, 0.03, an, LINIJA)
        if rnd.random() < 0.7:
            p = c + u * (s0 + 1.3); boja = rnd.choice(AUTA)
            d.kutija(p.x, p.y, zt(p.x, p.y) + 0.4, 1.8, 4.2, 0.7, an, boja)
            d.kutija(p.x, p.y, zt(p.x, p.y) + 1.1, 1.65, 2.1, 0.6, an, STAKLO)
d.objekat(col, kit.mat_atribut('Zdena · uređenje', 0.85))

# --- zeleni cestovni most preko Zdene: ploča s kamenim upornjacima i zelena ograda sa cvijećem -----
mc = K['most_ceste']; ZR = k['z_ref']
ceste = citaj(izlaz(o['ime'], 'ceste.json'))
def kota(p):                                             # visina kolovoza najbliža tački
    naj = min((t for c in ceste if c['vrsta'] == 'tertiary' for t in c['tacke']), key=lambda t: (t[0] - p[0]) ** 2 + (t[1] - p[1]) ** 2)
    return naj[2] - ZR
ZEL3 = (0.10, 0.30, 0.09); ZUTO = (0.45, 0.42, 0.06); BETON = (0.42, 0.41, 0.38); LISCE = (0.07, 0.19, 0.04)
CVIJECE = [(0.55, 0.04, 0.22), (0.80, 0.78, 0.72), (0.45, 0.02, 0.03)]
g = kit.Mreza('Zdena · cestovni most')
a, b = B(mc['od']), B(mc['do']); za, zb = kota(mc['od']), kota(mc['do'])
ud = (b - a).normalized(); nd = Vector((-ud.y, ud.x)); LC = (b - a).length; ma = math.atan2(ud.y, ud.x); pola = mc['pola']
br = int(LC / 1.5); w = LC / br
for i in range(br):
    t = (i + 0.5) / br; p = a + ud * (LC * t); z = za + (zb - za) * t
    g.kutija(p.x, p.y, z - 0.75, w + 0.02, 2 * pola + 0.3, 0.7, ma, BETON)          # ploča pod kolovozom
    for s in (-1, 1):
        q = p + nd * s * pola
        g.kutija(q.x, q.y, z + 0.1, w + 0.02, 0.22, 0.22, ma, BETON)                 # ivični vijenac
        g.kutija(q.x, q.y, z + 1.22, w + 0.02, 0.09, 0.09, ma, ZUTO)                 # rukohvat
        g.kutija(q.x, q.y, z + 0.45, w + 0.02, 0.06, 0.07, ma, ZEL3)
        for j in range(6):                                                           # uspravne šipke
            r = q + ud * (-w / 2 + (j + 0.5) * w / 6)
            g.kutija(r.x, r.y, z + 0.3, 0.05, 0.05, 0.94, ma, ZEL3)
        r = q - ud * (w / 2); g.kutija(r.x, r.y, z + 0.1, 0.13, 0.13, 1.24, ma, ZEL3)
        if i % 3 == 1:                                                               # korita s cvijećem na ogradi
            r = q + nd * s * 0.18
            g.kutija(r.x, r.y, z + 0.95, 1.15, 0.42, 0.28, ma, (0.08, 0.06, 0.05))
            g.kutija(r.x, r.y, z + 1.23, 1.05, 0.40, 0.16, ma, LISCE)
            for j in range(5):
                c_ = r + ud * rnd.uniform(-0.45, 0.45) + nd * rnd.uniform(-0.1, 0.1)
                g.kutija(c_.x, c_.y, z + 1.36, 0.22, 0.2, 0.14, ma + j, CVIJECE[(i + j // 3) % 3])
mp = k['teren']['mostovi_potoka'][0]                                                # kolovoz preko mosta i prilaza
pa, pb = B(mp['od']), B(mp['do']); ha, hb = mp['kote'][0] - ZR, mp['kote'][1] - ZR
pu = (pb - pa).normalized(); pn = Vector((-pu.y, pu.x)); LP = (pb - pa).length
def traka_mosta(s0_, s1_, v0, v1, dz, rgb):
    p, q = pa + pu * s0_, pa + pu * s1_; h0, h1 = ha + (hb - ha) * s0_ / LP + dz, ha + (hb - ha) * s1_ / LP + dz
    g.poly([(p.x + pn.x * v0, p.y + pn.y * v0, h0), (q.x + pn.x * v0, q.y + pn.y * v0, h1),
            (q.x + pn.x * v1, q.y + pn.y * v1, h1), (p.x + pn.x * v1, p.y + pn.y * v1, h0)], rgb)
s_ = 1.0
while s_ < LP - 0.5:
    traka_mosta(s_, min(LP, s_ + 2.0), -3.3, 3.3, 0.1, (0.085, 0.087, 0.092))
    if int(s_ / 2) % 4 < 2: traka_mosta(s_, s_ + 1.7, -0.07, 0.07, 0.11, LINIJA)
    s_ += 2.0
for t in (0.22, 0.78):                                                              # kameni stubovi u koritu
    p = a + ud * (LC * t); z = za + (zb - za) * t
    g.kutija(p.x, p.y, z - 6.0, 0.9, 2 * pola - 0.4, 5.4, ma, ZID)
g.objekat(col, kit.mat_atribut('Zdena · cestovni most', 0.75))

# --- park uz Zdenu: kamena obala, popločan ulaz, staze, klupe, svjetiljke i staro drveće ------------
pk = K['park']; r_ = kit.Mreza('Zdena · park'); WZ = float(__import__('numpy').load(izlaz(o['ime'], 'teren.npz'))['nivo_vode']) - ZR
PLOCE = [(0.40, 0.27, 0.25), (0.36, 0.26, 0.25), (0.43, 0.31, 0.28)]; STAZA = [(0.46, 0.43, 0.38), (0.42, 0.40, 0.36)]
KLUPA = (0.23, 0.12, 0.05)
def unutra(P, t):
    h = False
    for i in range(len(P)):
        a_, b_ = P[i - 1], P[i]
        if (a_.y > t.y) != (b_.y > t.y) and t.x < a_.x + (b_.x - a_.x) * (t.y - a_.y) / (b_.y - a_.y): h = not h
    return h
def ploha_tla(q, dz, rgb):
    r_.poly([(t.x, t.y, zt(t.x, t.y) + dz) for t in q], rgb)
P = [B(p) for p in pk['plato']]; d = 1.2
xs = [p.x for p in P]; ys = [p.y for p in P]
for i in range(int((max(xs) - min(xs)) / d) + 1):
    for j in range(int((max(ys) - min(ys)) / d) + 1):
        c = Vector((min(xs) + (i + 0.5) * d, min(ys) + (j + 0.5) * d))
        if unutra(P, c): ploha_tla([c + Vector(v) * d / 2 for v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.14, PLOCE[(i * 3 + j) % 3])
for n_, staza in enumerate(pk['staze']):
    pts = [B(p) for p in staza]
    for p, q in zip(pts[:-1], pts[1:]):
        dl = (q - p).length; u = (q - p) / dl; n = Vector((-u.y, u.x)); br = max(1, int(dl / 1.2))
        for i in range(br):
            s0, s1 = dl * i / br - 0.1, dl * (i + 1) / br + 0.1
            ploha_tla([p + u * s0 - n * 1.15, p + u * s1 - n * 1.15, p + u * s1 + n * 1.15, p + u * s0 + n * 1.15], 0.13 + 0.004 * n_, STAZA[i % 2])
sred = B(pk['staze'][0][1])                               # okrugla gredica na spoju staza
for rad, h, rgb in ((2.4, 0.35, KAMEN[1]), (1.9, 0.45, LISCE), (0.9, 0.7, CVIJECE[2])):
    zc = zt(sred.x, sred.y)
    kr = [(sred.x + rad * math.cos(2 * math.pi * i / 20), sred.y + rad * math.sin(2 * math.pi * i / 20)) for i in range(20)]
    r_.poly([(x, y, zc + h) for x, y in kr], rgb)
    for i in range(20):
        (ax, ay), (bx, by) = kr[i], kr[(i + 1) % 20]
        r_.poly([(ax, ay, zc), (bx, by, zc), (bx, by, zc + h), (ax, ay, zc + h)], rgb)
svi = [(B(p), B(q)) for s_ in pk['staze'] for p, q in zip(s_[:-1], s_[1:])]
def uz_stazu(t):                                          # smjer najbliže staze
    def dist(par):
        a_, b_ = par; d_ = b_ - a_; u_ = max(0.0, min(1.0, (t - a_).dot(d_) / d_.length_squared)); return (t - a_ - d_ * u_).length
    a_, b_ = min(svi, key=dist); return (b_ - a_).normalized()
for i, k_ in enumerate(pk['klupe']):
    p = B(k_); u = uz_stazu(p); n = Vector((-u.y, u.x)); an = math.atan2(u.y, u.x); z = zt(p.x, p.y)
    for s in (-0.8, 0.8):
        q = p + u * s; r_.kutija(q.x, q.y, z, 0.12, 0.55, 0.45, an, METAL)
    r_.kutija(p.x, p.y, z + 0.45, 1.95, 0.55, 0.09, an, KLUPA)
    q = p + n * 0.3; r_.kutija(q.x, q.y, z + 0.6, 1.95, 0.09, 0.45, an, KLUPA)
    if i % 2 == 0:                                        # svjetiljka i korpa uz klupu
        q = p + u * 1.7
        r_.kutija(q.x, q.y, z, 0.12, 0.12, 3.4, an, METAL); r_.kutija(q.x, q.y, z + 3.4, 0.42, 0.42, 0.45, an, (0.85, 0.80, 0.60))
        r_.kutija(q.x, q.y, z + 3.85, 0.55, 0.55, 0.1, an, METAL)
    else:
        q = p - u * 1.5; r_.kutija(q.x, q.y, z, 0.45, 0.45, 0.8, an, (0.05, 0.12, 0.06))
# kameni zid obale: od svake tačke ivice se traži gdje tlo silazi u vodu
iv = [B(p) for p in pk['ivica_potoka']]; obala = []
unutar = B(pk['staze'][0][2])
for p, q in zip(iv[:-1], iv[1:]):
    dl = (q - p).length; br = max(1, int(dl / 1.3))
    for i in range(br):
        t = p + (q - p) * (i / br); n = Vector((-(q - p).y, (q - p).x)).normalized()
        if n.dot(t - unutar) < 0: n = -n                  # prema potoku
        s = -3.0
        while s < 7.0 and zt(*(t + n * (s + 0.4))) > WZ + 0.9: s += 0.4
        obala.append((t + n * s, n))
for i in range(len(obala) - 1):
    (p, n), (q, _) = obala[i], obala[i + 1]; c = (p + q) / 2; u = q - p
    if u.length < 0.05: continue
    vrh = zt(*(c - n * 1.4)) + 0.15; an = math.atan2(u.y, u.x)
    z = WZ - 0.6; red = 0
    while z < vrh - 0.1:
        r_.kutija(c.x, c.y, z, u.length + 0.12, 0.6, min(0.55, vrh - z) - 0.04, an, KAMEN[(i + red) % 4]); z += 0.55; red += 1
for x, z_ in pk['suncobrani']:                             # bašta kafića s crvenim suncobranima
    p = B((x, z_)); z = zt(p.x, p.y) + 0.15
    r_.kutija(p.x, p.y, z, 0.9, 0.9, 0.75, 0.6, KLUPA); r_.kutija(p.x, p.y, z, 0.09, 0.09, 2.6, 0.0, METAL)
    rub = [(p.x + 1.7 * math.cos(math.pi / 4 + i * math.pi / 2 + 0.6), p.y + 1.7 * math.sin(math.pi / 4 + i * math.pi / 2 + 0.6)) for i in range(4)]
    for i in range(4):
        a_, b_ = rub[i], rub[(i + 1) % 4]
        for q in ([a_, b_, (p.x, p.y)], [b_, a_, (p.x, p.y)]):
            r_.poly([(q[0][0], q[0][1], z + 2.25), (q[1][0], q[1][1], z + 2.25), (q[2][0], q[2][1], z + 2.85)], (0.50, 0.02, 0.02))
r_.objekat(col, kit.mat_atribut('Zdena · park', 0.85))

listopadno = [c for c in D.collections if c.name.startswith('Proto · listopadno')]
for i, (x, z, vel) in enumerate(K['stabla'] + pk['stabla']):
    e = D.objects.new('Zdena · stablo %d' % i, None); e.instance_type = 'COLLECTION'
    e.instance_collection = listopadno[i % len(listopadno)]
    e.location = (x, -z, zt(x, -z) - 0.1); e.scale = (vel, vel, vel); e.rotation_euler = (0, 0, i * 2.4)
    col.objects.link(e)
log('Zdena: Lovac %.0f x %.0f m, most %.0f m, stabala %d' % (L, W, LM, len(K['stabla']) + len(pk['stabla'])))
