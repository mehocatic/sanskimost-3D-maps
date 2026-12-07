"""Detaljno ostrvo: vodopad Blihe (Bliha "Skok").

blender -b --python-exit-code 1 --python generator/opcina/blihe.py
Reljef s tačkom na 30 m ne vidi liticu, pa se amfiteatar, virovi i mlazovi grade ručno.
Izgled prema fotografijama sa sanskimost.pages.dev: svijetla stijena u obliku potkovice, dva-tri tanka mlaza,
mahovinom obrasla niša pri dnu, tirkizni vir, šumovite strane i drvena staza nizvodno.
Visina slapa je oko 56 m; širine i položaji detalja su procjena.
"""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, noise
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

k = konfig(); o = okvir(k, 'blihe'); ZR = k['z_ref']
t = np.load(izlaz('blihe', 'teren.npz')); H0 = t['H'].astype(float); C = t['C']
S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0'])
pod = citaj(izlaz('opcina', 'podaci.json'))
ny, nx = H0.shape
rnd = np.random.default_rng(4); R = random.Random(4)

SLAP = (-11229.4, -2478.3)                      # OSM waterway=waterfall
d = np.array((0.968, 0.250)); d /= np.linalg.norm(d)   # smjer toka (nizvodno), (x, z)
n = np.array((-d[1], d[0]))
VRH, PAD = 366.0, 56.0
DNO = VRH - PAD
USNA = -5.0                                     # ivica preko koje voda pada (m duž toka od OSM tačke)


# osa klisure prati OSM tok Blihe: nizvodno krivuda udesno (gledano prema vodopadu)
OSA_S = (-420.0, -168.0, -27.0, 0.0, 30.0, 86.0, 188.0, 263.0, 305.0, 420.0)
OSA_T = (-30.0, -16.0, -1.0, 0.0, -1.0, -5.0, -41.0, -82.0, -99.0, -150.0)


def u_tok(x, z):
    """lokalne koordinate -> (s duž toka, q poprijeko od ose); q > 0 lijevo, q < 0 desno kad se gleda vodopad"""
    s = (x - SLAP[0]) * d[0] + (z - SLAP[1]) * d[1]
    return s, (x - SLAP[0]) * n[0] + (z - SLAP[1]) * n[1] - np.interp(s, OSA_S, OSA_T)


def iz_toka(s, q):
    t_ = q + float(np.interp(s, OSA_S, OSA_T))
    return SLAP[0] + d[0] * s + n[0] * t_, SLAP[1] + d[1] * s + n[1] * t_


xs = x0 + np.arange(nx) * S; zs = z0 + np.arange(ny) * S
X, Z = np.meshgrid(xs, zs)
sA, tA = u_tok(X, Z)

# --- oblikovanje: potkovica sa stijenama, nizvodno šumovita strana lijevo i travnata padina desno --------
def glatko(v): v = np.clip(v, 0, 1); return v * v * (3 - 2 * v)


SC = 28.0                                      # središte i poluprečnik potkovice
RAD = SC - USNA
KRAJ_L, KRAJ_D = 92.0, 66.0                    # dokle sežu gole stijene lijevo i desno
pola = np.clip(RAD / 1.08 - np.clip(sA - SC, 0, None) * 0.32, 13.0, None)        # pola širine dna
unutra = np.where(sA < SC, np.hypot(sA - SC, tA * 1.08) - RAD, np.abs(tA) - pola)   # < 0 unutar klisure
pod_klisure = DNO - np.clip(sA - 36, 0, None) * 0.11
rim = VRH + 15 - np.clip(sA - 20, 0, None) * 0.22 - np.clip(np.abs(tA) - 55, 0, None) * 0.7 - np.clip(-sA - 10, 0, None) * 0.5
prirodno = np.maximum(np.maximum(H0, rim), pod_klisure)
sirina_zida = 7.0 + np.clip(sA, 0, None) * 0.10
# kod stijena teren ostaje nizak ispod ljuske litice (gradi se zasebno) i tek pri njenom vrhu se popne
pr = np.clip((unutra - 0.7 * sirina_zida) / (0.35 * sirina_zida), 0, 1)
stjenovito = pod_klisure + (prirodno - pod_klisure) * pr
nagib_strane = np.where(tA > 0, 1.15, 0.62)          # lijevo strma šuma, desno blaža travnata padina
padina = np.minimum(prirodno, pod_klisure + np.clip(unutra, 0, None) * nagib_strane)
prelaz = glatko((sA - (np.where(tA > 0, KRAJ_L, KRAJ_D) - 24)) / 24.0)
H = np.where(unutra <= 0, pod_klisure, stjenovito * (1 - prelaz) + padina * prelaz)
tezina = glatko((340 - sA) / 150.0)                 # nizvodno se klisura postepeno vraća na stvarni reljef
H = H * tezina + H0 * (1 - tezina)
# uzvodno: šumovita dolina u obliku slova V (bez okomitih zidova)
dolina = VRH - 2.0 + np.clip(np.abs(tA) - 5, 0, None) * 0.78 + np.clip(USNA - sA, 0, None) * 0.02
uzv = glatko((-sA - 260) / 80.0)
H = np.where(sA < USNA - 1, np.minimum(H, dolina) * (1 - uzv) + H0 * uzv, H)
# vir, korito s kamenitim sprudom i potok
kut = np.arctan2(tA / 15.0, (sA - 15) / 22.0)
vir = (((sA - 15) / 22.0) ** 2 + (tA / 15.0) ** 2) / (1 + 0.16 * np.sin(3 * kut + 0.7) + 0.09 * np.sin(5 * kut))
H = np.where(vir < 1, np.minimum(H, DNO - 3.5 * (1 - vir)), H)


def meandar(s): return 1.8 + 3.2 * np.sin(s / 17.0) + 1.4 * np.sin(s / 6.5)


sprud = (sA >= 30) & (sA < 190) & (tA > meandar(sA) - 6) & (tA < meandar(sA) + 5) & (vir > 1)
potok = (sA >= 32) & (sA < 380) & (np.abs(tA - meandar(sA)) < 3.0) & (vir > 0.8)
H = np.where(potok, H - 1.1, H)

# stijena: hrapavost samo uz litice
gz, gx = np.gradient(H, S)
nagib = np.hypot(gx, gz)
stijena = ((unutra > -2) & (unutra < sirina_zida + 2) & (sA < np.where(tA > 0, KRAJ_L, KRAJ_D) - 8) & ~((sA < USNA) & (np.abs(tA) < 22))) | ((nagib > 2.2) & (sA < 60))
Xr, Zr, Hr = X.copy(), Z.copy(), H.copy()
for i, j in zip(*np.nonzero(stijena)):
    p = Vector((X[i, j] * 0.11, Z[i, j] * 0.11, H[i, j] * 0.09))
    b = noise.noise(p * 2.7 + Vector((9.1, 3.3, 1.7)))
    Xr[i, j] += (noise.noise(p) * 2.0 + b * 0.8); Zr[i, j] += (noise.noise(p + Vector((4.2, 0, 8.8))) * 2.0 + b * 0.8)
    Hr[i, j] += b * 1.6
Hv = Hr - ZR


def h_at(x, z):
    fx = (x - x0) / S; fz = (z - z0) / S
    j = min(max(int(fx), 0), nx - 2); i = min(max(int(fz), 0), ny - 2)
    u = min(max(fx - j, 0), 1); v = min(max(fz - i, 0), 1)
    return float(Hv[i, j] * (1 - u) * (1 - v) + Hv[i, j + 1] * u * (1 - v) + Hv[i + 1, j] * (1 - u) * v + Hv[i + 1, j + 1] * u * v)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; D = bpy.data
kit.h_at = h_at
def kolekcija(ime):
    c = D.collections.new(ime); sc.collection.children.link(c); return c

# --- mreža terena s bojama --------------------------------------------------------------------
co = np.zeros((ny, nx, 3), np.float32); co[..., 0] = Xr; co[..., 1] = -Zr; co[..., 2] = Hv
idx = np.arange(nx * ny).reshape(ny, nx)
a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c_ = idx[1:, 1:].ravel(); d_ = idx[1:, :-1].ravel()
me = D.meshes.new('Teren'); me.vertices.add(nx * ny); me.vertices.foreach_set('co', co.ravel())
nq = len(a)
me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', np.c_[a, d_, c_, b].ravel())
me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4)); me.polygons.foreach_set('loop_total', np.full(nq, 4))
me.update(calc_edges=True)
col = np.ones((ny, nx, 4), np.float32); col[..., :3] = (0.34, 0.54, 0.20)
col[C == 10, :3] = (0.19, 0.37, 0.13); col[C == 40, :3] = (0.45, 0.50, 0.20)
SLOJEVI = np.array([(0.42, 0.39, 0.32), (0.30, 0.29, 0.25), (0.52, 0.47, 0.37), (0.44, 0.31, 0.17), (0.22, 0.22, 0.19)], np.float32)
sum_ = np.zeros((ny, nx), np.float32)
for i, j in zip(*np.nonzero((np.abs(tA) < 120) & (sA > -60) & (sA < 220))):
    sum_[i, j] = noise.noise(Vector((X[i, j] * 0.07, Z[i, j] * 0.07, 0.0))) + 0.5 * noise.noise(Vector((X[i, j] * 0.23, Z[i, j] * 0.23, 3.0)))
col[stijena, :3] = (SLOJEVI[0] + (SLOJEVI[2] - SLOJEVI[0]) * np.clip(sum_ + 0.5, 0, 1)[..., None])[stijena]
# dno klisure i travnata padina desno od staze
dno_trava = (unutra <= 12) & (sA > 30) & (sA < 180) & (tA < 0) & ~stijena
col[dno_trava, :3] = (np.array((0.17, 0.40, 0.08)) + np.clip(sum_ + 0.4, 0, 1)[..., None] * np.array((0.14, 0.10, 0.02)))[dno_trava]
podnozje = (unutra <= 2) & (sA < 40) & (vir > 1)
col[podnozje, :3] = (np.array((0.12, 0.20, 0.09)) + np.clip(sum_, 0, 1)[..., None] * np.array((0.18, 0.12, 0.10)))[podnozje]
col[sprud, :3] = (np.array((0.36, 0.34, 0.28)) + sum_[..., None] * 0.10)[sprud]
col[(vir < 1.12) & (vir >= 1) & (sA > 14), :3] = (0.36, 0.34, 0.28)
col[(vir < 1) | potok, :3] = (0.07, 0.14, 0.12)
ca = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col.ravel())
me.materials.append(kit.mat_atribut('Teren · pokrivač', 0.95))
C_TER = kolekcija('Teren'); C_TER.objects.link(D.objects.new('Teren', me))

# --- ljuska litice: gusta mreža s policama i vodoravnim slojevima ------------------------------
def W(s, t_, z):
    x, zz = iz_toka(s, t_); return (x, -zz, z - ZR)


def rub_potkovice():
    """tačke ruba klisure (s, t) i normala prema stijeni: lijevi zid, polukrug iza slapa, desni zid"""
    out = []
    for s in np.arange(105, SC, -1.6): out.append((s, -(RAD / 1.08 + (s - SC) * 0.12), 0.0, -1.0))
    for u in np.linspace(-math.pi / 2, -3 * math.pi / 2, 90):
        cs, sn = math.cos(u), math.sin(u)
        out.append((SC + RAD * cs, RAD * sn / 1.08, cs, sn))
    for s in np.arange(SC, 105, 1.6): out.append((s, RAD / 1.08 + (s - SC) * 0.12, 0.0, 1.0))
    return out


C_LIT = kolekcija('Litica'); lm = kit.Mreza('Litica')
BOJE_L = [(0.64, 0.60, 0.51), (0.50, 0.47, 0.41), (0.72, 0.68, 0.58), (0.52, 0.38, 0.25), (0.34, 0.33, 0.30), (0.60, 0.56, 0.47)]
rub_k = rub_potkovice(); NV = 40; mreza = []
for s, t_, ns, nt in rub_k:
    w = 7.0 + max(s, 0) * 0.16
    vx, vz = iz_toka(s + ns * (w + 2.5), t_ + nt * (w + 2.5))
    vrh = h_at(vx, vz) + ZR + 0.3
    if abs(t_) < 7 and s < 0: vrh = VRH - 1.6                # zasjek kroz koji voda prelazi
    dno = DNO - max(0, s - 55) * 0.13 - 2.0
    kolona = []
    for iv in range(NV + 1):
        v = iv / NV; z = dno + (vrh - dno) * v
        q = Vector((s * 0.09 + t_ * 0.05, t_ * 0.09, z * 0.055))
        polica = noise.noise(Vector((z * 0.23, s * 0.02, t_ * 0.02)))
        van = w * (v ** 2.2) + 2.8 * noise.noise(q) + 1.4 * noise.noise(q * 3.1) + 1.8 * polica
        if abs(t_) < 8 and s < 6: van = max(van, w * v * 0.2) if v < 0.97 else w * v
        kolona.append(W(s + ns * van, t_ + nt * van, z + 0.7 * noise.noise(q * 4.0)))
    mreza.append(kolona)
for i in range(len(mreza) - 1):
    for iv in range(NV):
        quad = [mreza[i][iv], mreza[i][iv + 1], mreza[i + 1][iv + 1], mreza[i + 1][iv]]
        cz = sum(p[2] for p in quad) / 4; cx = sum(p[0] for p in quad) / 4; cy = sum(p[1] for p in quad) / 4
        sl = noise.noise(Vector((cx * 0.018, cy * 0.018, cz * 0.19)))
        mrlja = noise.noise(Vector((cx * 0.11, cy * 0.11, cz * 0.025)))
        bi = int(abs(sl * 9.0 + mrlja * 2.2)) % len(BOJE_L)
        f = 1 + R.uniform(-0.09, 0.09)
        lm.poly(quad, tuple(c * f for c in BOJE_L[bi]))
lm.objekat(C_LIT, kit.mat_atribut('Blihe · litica', 0.95))
police = [mreza[i][iv] for i in range(2, len(mreza) - 2) for iv in range(5, NV - 2) if noise.noise(Vector(mreza[i][iv]) * 0.075) > 0.28]
R.shuffle(police)


def W_(p):  # (x, y, z) -> (s, t)
    return u_tok(p[0], -p[1])


vodene = kit.Mreza('Tokovi'); vodeni_put = []

# --- voda: vir, potok, rijeka iznad slapa --------------------------------------------------------
C_VOD = kolekcija('Voda')
mat_vir = kit.mat_boja('Blihe · vir', (0.05, 0.36, 0.40), 0.10)
mat_pjena = kit.mat_boja('Blihe · pjena', (0.90, 0.95, 0.96), 0.55, 0, 0.35)
mat_mlaz = kit.mat_boja('Blihe · mlaz', (0.80, 0.90, 0.94), 0.35, 0, 0.45)


def objekat(ime, verts, faces, mat, kol=C_VOD):
    m = D.meshes.new(ime); m.from_pydata(verts, [], faces); m.update(); m.materials.append(mat)
    o_ = D.objects.new(ime, m); kol.objects.link(o_); return o_


rub = [W(26 + 35.5 * math.cos(u), 22.5 * math.sin(u), DNO - 0.7) for u in np.linspace(0, math.tau, 48, endpoint=False)]
objekat('Vir', rub, [tuple(range(len(rub)))], mat_vir)


def traka_vode(tacke, sirina, ime, mat):
    v, f = [], []
    for s, t_, z in tacke:
        v += [W(s, t_ - sirina / 2, z), W(s, t_ + sirina / 2, z)]
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(tacke) - 1)]
    objekat(ime, v, f, mat)


traka_vode([(s, 4 * math.sin(s / 23.0), DNO - max(0, s - 55) * 0.13 - 0.8) for s in np.arange(55, 300, 4.0)], 9.0, 'Potok', mat_vir)
traka_vode([(s, 0.0, VRH - 1.0 + (USNA - s) * 0.02) for s in list(np.arange(-190, USNA - 6.0, 4.0)) + [USNA - 6.0]], 10.0, 'Bliha', mat_vir)

# dalje od slapa rijeka prati OSM tok
for w in pod['vode']:
    gusto = []
    for (ax, az), (bx, bz) in zip(w['t'][:-1], w['t'][1:]):
        m_ = max(1, int(math.hypot(bx - ax, bz - az) / 4))
        gusto += [(ax + (bx - ax) * i / m_, az + (bz - az) * i / m_) for i in range(m_)]
    dio = []
    for x, z in gusto + [(1e9, 1e9)]:
        vani = False
        if xs[0] + 4 < x < xs[-1] - 4 and zs[0] + 4 < z < zs[-1] - 4:
            s, t_ = u_tok(x, z); vani = not (-190 < s < 300 and abs(t_) < 90)
        if vani: dio.append((x, z)); continue
        if len(dio) > 1:
            kit.traka(vodene, [(x_, -z_, h_at(x_, z_)) for x_, z_ in dio], 9.0 if w['v'] == 'river' else 5.0, 0.5, (0.05, 0.36, 0.40), pratiteren=True)
            vodeni_put.extend(dio)
        dio = []
vodene.objekat(C_VOD, kit.mat_atribut('Blihe · tok', 0.12))

# --- mlazovi ------------------------------------------------------------------------------------
for t_, sir, domet in ((-5.5, 2.4, 9.0), (-1.2, 4.6, 11.0), (4.0, 1.8, 8.0), (1.8, 0.7, 13.0), (-8.0, 0.6, 7.0)):
    v, N = [], 26
    for i in range(N + 1):
        u = i / N
        s = USNA - 6.0 + (domet + 4.0) * math.sqrt(u)
        z = VRH - 0.8 - (PAD - 0.2) * u
        w = sir * (0.55 + 0.9 * u) * (1 + 0.25 * noise.noise(Vector((u * 9, t_, 0))))
        tt = t_ + 0.8 * noise.noise(Vector((u * 5, t_ * 3, 1)))
        v += [W(s, tt - w / 2, z), W(s + 0.2, tt, z + 0.1), W(s, tt + w / 2, z)]
    f = []
    for i in range(N):
        q = 3 * i
        f += [(q, q + 3, q + 4, q + 1), (q + 1, q + 4, q + 5, q + 2)]
    objekat('Mlaz', v, f, mat_mlaz)


def grudva(centar, r, mat, spljosti=0.7, hrapavo=0.25, kol=C_VOD, ime='Grudva'):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts:
        v.co *= 1 + hrapavo * noise.noise(v.co * 0.7 + Vector(centar) * 0.13) * 2
        v.co.z *= spljosti
        v.co += Vector(centar)
    m = D.meshes.new(ime); bm.to_mesh(m); bm.free(); m.materials.append(mat)
    kol.objects.link(D.objects.new(ime, m))


for _ in range(70):                              # pjena i kapljice u podnožju
    grudva(W(R.uniform(1, 11), R.gauss(-1.5, 4.5), DNO - 0.4), R.uniform(0.5, 1.8), mat_pjena, 0.55, 0.2)

# --- mahovinasta niša iza slapa -----------------------------------------------------------------
mahovine = [kit.mat_boja('Blihe · mahovina %d' % i, c, 0.95) for i, c in enumerate([(0.12, 0.26, 0.06), (0.22, 0.36, 0.08), (0.08, 0.17, 0.05)])]
C_STI = kolekcija('Stijene')
for _ in range(240):
    u = R.uniform(-1, 1); v = R.random()
    visina = 22 * math.sqrt(max(0, 1 - u * u))
    grudva(W(USNA - 1.5 + 4.5 * (1 - v) * (1 - u * u), u * 13, DNO + v * visina), R.uniform(0.9, 2.2), mahovine[R.randrange(3)], 0.8, 0.3, C_STI, 'Mahovina')
grudva(W(USNA - 0.2, -2.0, DNO + 2.5), 5.5, kit.mat_boja('Blihe · sjena', (0.035, 0.06, 0.05), 1.0), 0.9, 0.2, C_STI, 'Nisa')

# --- blokovi stijena uz vir i na rubu ----------------------------------------------------------
kamen = [kit.mat_boja('Blihe · kamen %d' % i, tuple(float(c) for c in b), 0.95) for i, b in enumerate(SLOJEVI)]
for _ in range(520):
    if R.random() < 0.6:                          # obala vira i potoka
        s = R.uniform(0, 150); strana = R.choice((-1, 1))
        t_ = strana * (R.uniform(22, 31) if s < 55 else R.uniform(7, 20)); r = R.uniform(0.6, 3.0)
    else:                                         # rub amfiteatra
        u = R.uniform(math.pi * 0.5, math.pi * 1.5)
        s = SC + (RAD + R.uniform(3, 9)) * math.cos(u); t_ = (RAD + R.uniform(3, 9)) * math.sin(u) / 1.08; r = R.uniform(1.0, 3.4)
    if abs(t_) < 9 and s < USNA + 4: continue
    x, z = iz_toka(s, t_)
    grudva((x, -z, h_at(x, z) + r * 0.15), r, kamen[R.choice((0, 0, 1, 2, 4))], 0.75, 0.35, C_STI, 'Kamen')

# --- drvena staza s ogradom i putevi iz OSM-a ----------------------------------------------------
sm = kit.Mreza('Staza'); drvo = (0.30, 0.17, 0.08)
tacke = [(s, 13 + 3 * math.sin(s / 31.0) + max(0, 80 - s) * 0.12) for s in np.arange(58, 260, 3.0)]
prethodna = None
for s, t_ in tacke:
    x, z = iz_toka(s, t_); y = -z; h = h_at(x, z) + 0.9
    if prethodna:
        px, py, ph, pk = prethodna
        ang = math.atan2(y - py, x - px); L = math.hypot(x - px, y - py)
        sm.kutija((x + px) / 2, (y + py) / 2, (h + ph) / 2 - 0.3, L + 0.4, 2.6, 0.3, ang, drvo)
        for strana in (-1.25, 1.25):
            ox, oy = -math.sin(ang) * strana, math.cos(ang) * strana
            sm.kutija(x + ox, y + oy, h, 0.2, 0.2, 1.2, ang, drvo)
            sm.kutija((x + px) / 2 + ox, (y + py) / 2 + oy, (h + ph) / 2 + 1.05, L + 0.2, 0.14, 0.14, ang, drvo)
    prethodna = (x, y, h, 0)
sm.objekat(kolekcija('Staza'), kit.mat_atribut('Blihe · drvo', 0.8))
cm = kit.Mreza('Putevi'); putevi = []
for c in pod['ceste']:
    p = [(x, z) for x, z in c['t'] if xs[0] < x < xs[-1] and zs[0] < z < zs[-1]]
    if len(p) < 2: continue
    gusto = []
    for (ax, az), (bx, bz) in zip(p[:-1], p[1:]):
        m_ = max(1, int(math.hypot(bx - ax, bz - az) / 3))
        gusto += [(ax + (bx - ax) * i / m_, az + (bz - az) * i / m_) for i in range(m_)]
    gusto.append(p[-1]); putevi += gusto
    kit.traka(cm, [(x, -z, h_at(x, z)) for x, z in gusto], 3.2, 0.25, (0.62, 0.52, 0.36), pratiteren=True)
cm.objekat(kolekcija('Putevi'), kit.mat_atribut('Blihe · put', 0.9))

# --- kuće iz OSM-a --------------------------------------------------------------------------
hm = kit.Mreza('Kuce'); kuce = []
for n_, p in enumerate(pod['zgrade']):
    pts = np.array(p[:-1] if p[0] == p[-1] else p, float)
    cx, cz = pts.mean(0)
    if not (xs[0] + 8 < cx < xs[-1] - 8 and zs[0] + 8 < cz < zs[-1] - 8): continue
    e = np.roll(pts, -1, 0) - pts; ex, ez = e[np.argmax((e ** 2).sum(1))]
    ang = math.atan2(-ez, ex); ca_, sa_ = math.cos(ang), math.sin(ang)
    lok = np.c_[pts[:, 0] - cx, -(pts[:, 1] - cz)] @ np.array([[ca_, -sa_], [sa_, ca_]])
    sx, sy = np.maximum(np.ptp(lok, axis=0), (7.0, 5.5)); z = h_at(cx, cz); kuce.append((cx, cz))
    hm.kutija(cx, -cz, z - 1, sx, sy, 5.0, ang, (0.82, 0.78, 0.68), dno=False)
    def pt(u, v, h, cx=cx, cz=cz, z=z, ca_=ca_, sa_=sa_): return (cx + u * ca_ - v * sa_, -cz + u * sa_ + v * ca_, z + h)
    u, v = sx / 2 + 0.4, sy / 2 + 0.4; boja = [(0.55, 0.14, 0.08), (0.45, 0.10, 0.06), (0.30, 0.16, 0.12)][n_ % 3]
    hm.poly([pt(-u, -v, 4), pt(u, -v, 4), pt(u, 0, 7), pt(-u, 0, 7)], boja)
    hm.poly([pt(u, v, 4), pt(-u, v, 4), pt(-u, 0, 7), pt(u, 0, 7)], boja)
    hm.poly([pt(u, -v, 4), pt(u, v, 4), pt(u, 0, 7)], (0.76, 0.72, 0.62))
    hm.poly([pt(-u, v, 4), pt(-u, -v, 4), pt(-u, 0, 7)], (0.76, 0.72, 0.62))
hm.objekat(kolekcija('Kuce'), kit.mat_atribut('Blihe · kuce', 0.9))

# --- drveće i grmlje ------------------------------------------------------------------------------
C_VEG = kolekcija('Vegetacija')
C_PRO = kolekcija('Prototipovi'); protos = kit.prototipovi(C_PRO)
sc.view_layers[0].layer_collection.children['Prototipovi'].exclude = True
zauzeto = np.zeros((ny, nx), bool)
for x, z in putevi + vodeni_put + kuce + [iz_toka(s, t_) for s, t_ in tacke]:
    i = int((z - z0) / S); j = int((x - x0) / S)
    zauzeto[max(0, i - 1):i + 3, max(0, j - 1):j + 3] = True
grupe = {}
KORAK = 5.2
for zz in np.arange(zs[0] + 2, zs[-1] - 2, KORAK):
    for xx in np.arange(xs[0] + 2, xs[-1] - 2, KORAK):
        x = xx + R.uniform(-2, 2); z = zz + R.uniform(-2, 2)
        i = int((z - z0) / S + 0.5); j = int((x - x0) / S + 0.5)
        s, t_ = u_tok(x, z)
        if zauzeto[i, j] or vir[i, j] < 1.25 or (55 <= s < 300 and abs(t_) < 9) or (-190 < s < USNA and abs(t_) < 9): continue
        strmo = stijena[i, j]
        u_klisuri = unutra[i, j] <= 0 and s < 120
        if u_klisuri and s < 60: continue
        if strmo and s < 120:
            if R.random() > 0.13: continue        # samo poneki grm na policama stijene
            vrsta, vel = 'grm', R.uniform(0.9, 1.9)
        else:
            if C[i, j] in (30, 40) and np.hypot(s, t_) > 130 and R.random() < 0.85: continue
            if C[i, j] in (50, 80) and R.random() < 0.8: continue
            vrsta = 'cetinar' if R.random() < 0.08 else 'listopadno'
            vel = R.uniform(0.8, 1.3)
        v = R.randrange(len(protos[vrsta]))
        grupe.setdefault((vrsta, v), []).append((x, -z, h_at(x, z) - 0.2, vel, R.uniform(0, 6.28)))
for p in police[:520]:                           # grmlje i trava po policama litice
    s, t_ = W_(p)
    if abs(t_) < 13 and s < 12: continue
    v = R.randrange(len(protos['grm']))
    grupe.setdefault(('grm', v), []).append((p[0], p[1], p[2] - 0.5, R.uniform(0.6, 1.4), R.uniform(0, 6.28)))
for (vrsta, v), lista in grupe.items():
    kit.instance_na_tackama(C_VEG, '%s %d' % (vrsta, v), lista, protos[vrsta][v])
log('stabala i grmova', sum(len(l) for l in grupe.values()))

kit.svjetlo(sc, k['sunce'])
bpy.ops.wm.save_as_mainfile(filepath=izlaz('blihe', 'scena.blend'))
log('spremljeno')
