"""Detaljno ostrvo: vodopad Blihe (Bliha "Skok").

blender -b --python-exit-code 1 --python generator/opcina/blihe.py
Reljef s tačkom na 30 m ne vidi liticu, pa se amfiteatar, virovi i mlazovi grade ručno.
Izgled prema fotografijama (zemlja i zrak): potkovica vapnenačkih stijena s oker mrljama, dva mlaza koja se
spajaju, mahovinasta niša, taman vir i kameniti potok. Gledano prema vodopadu: lijevi zid je obrastao šumom,
desno su travnata padina, drvena šetnica s vidikovcem i šiljata stijena.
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


SC = 32.0                                      # središte i poluprečnik potkovice
RAD = SC - USNA
KRAJ_L, KRAJ_D = 92.0, 66.0                    # dokle sežu gole stijene lijevo i desno
pola = np.clip(RAD / 1.08 - np.clip(sA - SC, 0, None) * 0.32, 13.0, None)        # pola širine dna
unutra = np.where(sA < SC, np.hypot(sA - SC, tA * 1.08) - RAD, np.abs(tA) - pola)   # < 0 unutar klisure
pod_klisure = DNO - np.clip(sA - 36, 0, None) * 0.11
rim = VRH + 15 - np.clip(sA - 20, 0, None) * 0.22 - np.clip(np.abs(tA) - 55, 0, None) * 0.7 - np.clip(-sA - 10, 0, None) * 0.5
prirodno = np.maximum(H0, rim)
# pogled odozgo: rubovi uz slap se malo spuštaju (najviše lijevi), inače brdo i šuma zaklone vodu
granica = np.where(tA > 0, VRH - 1 + np.clip(tA - 42, 0, None) * 0.95 + np.clip(12 - sA, 0, None) * 0.9 - np.clip(sA - 34, 0, None) * 0.20,
                   VRH + 13 + np.clip(-tA - 55, 0, None) * 0.8 + np.clip(12 - sA, 0, None) * 0.5 - np.clip(sA - 20, 0, None) * 0.24)
prozor = glatko((sA + 55) / 40.0) * glatko((230 - sA) / 100.0)
prirodno = prirodno - np.clip(prirodno - granica, 0, None) * prozor
prirodno = np.maximum(prirodno, pod_klisure)
sirina_zida = 7.0 + np.clip(sA, 0, None) * 0.10
# kod stijena teren ostaje nizak ispod ljuske litice (gradi se zasebno) i tek pri njenom vrhu se popne;
# nizvodno se isti uspon postepeno razvlači u padinu (lijevo strma šuma, desno blaža travnata)
prelaz = glatko((sA - (np.where(tA > 0, KRAJ_L, KRAJ_D) - 12)) / 40.0)
sirina_padine = np.clip((prirodno - pod_klisure) / np.where(tA > 0, 1.15, 0.65), 12.0, 75.0)
pocetak = 0.7 * sirina_zida * (1 - prelaz)
duzina = 0.35 * sirina_zida * (1 - prelaz) + sirina_padine * prelaz
pr = np.clip((unutra - pocetak) / duzina, 0, 1)
H = pod_klisure + (prirodno - pod_klisure) * pr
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
stijena = ((unutra > -2) & (unutra < sirina_zida) & (sA < np.where(tA > 0, KRAJ_L, KRAJ_D) - 10) & ~((sA < USNA) & (np.abs(tA) < 22))) | ((nagib > 2.2) & (sA < 60))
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
kamen_tlo = SLOJEVI[1] + (SLOJEVI[0] - SLOJEVI[1]) * np.clip(sum_ + 0.5, 0, 1)[..., None]
raslo = np.clip(sum_ * 2.2 + 0.45, 0, 1)[..., None]
col[stijena, :3] = (kamen_tlo * (1 - raslo) + np.array((0.10, 0.22, 0.05)) * raslo)[stijena]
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

# --- litica: gusta mreža s rebrima, policama i mrljama boje po tjemenima -------------------------
def W(s, q, z):
    x, zz = iz_toka(s, q); return (x, -zz, z - ZR)


def W_(p):  # (x, y, z) -> (s, q)
    return u_tok(p[0], -p[1])


def mijesaj(a, b, f):
    f = min(max(f, 0.0), 1.0)
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def boja_stijene(p, visina, lijevo):
    """boja vapnenca u tački p; visina 0 (dno) .. 1 (vrh)"""
    v = Vector(p)
    c = mijesaj((0.25, 0.25, 0.22), (0.53, 0.48, 0.36), 0.55 + 1.1 * noise.noise(v * 0.07) + 0.5 * noise.noise(v * 0.22))
    oker = noise.noise(Vector((v.x * 0.055, v.y * 0.055, v.z * 0.030)) + Vector((17, 5, 2)))
    c = mijesaj(c, (0.55, 0.31, 0.09), (oker - 0.02) * 3.2 * min(1.0, visina * 1.8))
    pruga = noise.noise(Vector((v.x * 0.42, v.y * 0.42, v.z * 0.030)))
    c = mijesaj(c, (0.11, 0.12, 0.11), (pruga - 0.14) * 3.0)
    if visina < 0.42 and math.sin(v.z * 1.55 + 3.5 * noise.noise(v * 0.05)) > 0.35:      # vodoravni slojevi pri dnu
        c = mijesaj(c, (0.13, 0.13, 0.11), 0.55)
    zelen = noise.noise(v * 0.095 + Vector((3, 31, 7))) + (0.22 if lijevo else -0.12) + (0.45 - visina) * 0.35
    return mijesaj(c, (0.07, 0.16, 0.03), (zelen - 0.16) * 3.0)


def rub_potkovice():
    """tačke ruba klisure (s, q) i normala prema stijeni: desni zid, polukrug iza slapa, lijevi zid"""
    out = []
    for s_ in np.arange(KRAJ_D, SC, -1.1): out.append((s_, -float(np.clip(RAD / 1.08 - (s_ - SC) * 0.32, 13, None)), 0.0, -1.0))
    for u in np.linspace(-math.pi / 2, -3 * math.pi / 2, 112):
        cs, sn = math.cos(u), math.sin(u)
        out.append((SC + RAD * cs, RAD * sn / 1.08, cs, sn))
    for s_ in np.arange(SC + 1.1, KRAJ_L, 1.1): out.append((s_, float(np.clip(RAD / 1.08 - (s_ - SC) * 0.32, 13, None)), 0.0, 1.0))
    return out


def objekat_boje(ime, verts, faces, boje, mat, kol):
    m = D.meshes.new(ime); m.from_pydata(verts, [], faces); m.update()
    a = m.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [x for c in boje for x in (*c, 1.0)])
    m.materials.append(mat); o_ = D.objects.new(ime, m); kol.objects.link(o_); return o_


C_LIT = kolekcija('Litica'); mat_litica = kit.mat_atribut('Blihe · litica', 0.95)
rub_k = rub_potkovice(); NV = 66
verts, boje, police = [], [], []
for ik, (s_, q, ns, nt) in enumerate(rub_k):
    w = 7.0 + max(s_, 0) * 0.10
    vx, vz = iz_toka(s_ + ns * (w + 2.5), q + nt * (w + 2.5))
    dno = DNO - max(0, s_ - 36) * 0.11 - 2.0
    kraj = KRAJ_D if q < 0 else KRAJ_L
    e = float(glatko((kraj + 4 - s_) / 18.0)) if s_ > SC else 1.0
    vrh = h_at(vx, vz) + ZR + 0.3 + 2.4 * noise.noise(Vector((s_ * 0.12, q * 0.12, 5.0))) * e
    vrh = dno + max(vrh - dno, 3.0) * (0.10 + 0.90 * e)
    if s_ < 2 and abs(q) < 14: vrh = min(vrh, VRH - 1.6 + max(0.0, abs(q) - 5) * 2.4)      # zasjek kroz koji voda prelazi
    for iv in range(NV + 1):
        v = iv / NV; z = dno + (vrh - dno) * v
        a_ = Vector((s_ * 0.09 + q * 0.05, q * 0.09, z * 0.055))
        rebro = noise.noise(Vector((s_ * 0.17, q * 0.17, z * 0.018)))
        polica = noise.noise(Vector((z * 0.23, s_ * 0.02, q * 0.02)))
        pukotina = max(0.0, 1 - abs(noise.noise(Vector((s_ * 0.23, q * 0.23, z * 0.025 + 7)))) / 0.07)
        van = w * (v ** 2.6) + 2.2 * noise.noise(a_) + 1.5 * noise.noise(a_ * 3.1) + 2.0 * polica + 4.2 * rebro * (1 - 0.5 * v) + 1.8 * pukotina
        nisa = 0.0
        if s_ < 10 and abs(q) < 13:                          # svod mahovinaste niše pri dnu slapa
            svod = DNO + 22 * math.sqrt(max(0.0, 1 - (q / 13.0) ** 2))
            nisa = min(1.0, max(0.0, (svod - z) / 5.0))
            van = van * (1 - 0.6 * nisa) + 5.0 * nisa
        if abs(q) < 9 and s_ < 6 and nisa == 0: van = max(van * 0.4, w * v * 0.2 + 0.8) if v < 0.97 else w * v
        p = W(s_ + ns * van, q + nt * van, z + 0.6 * noise.noise(a_ * 4.0))
        verts.append(p)
        c = mijesaj(boja_stijene(p, v, q > 0 and s_ > 8), (0.07, 0.075, 0.07), pukotina * 0.8)
        if nisa > 0:
            mah = mijesaj((0.016, 0.045, 0.018), (0.09, 0.19, 0.035), 0.4 + 1.6 * noise.noise(Vector(p) * 0.23))
            c = mijesaj(c, mah, nisa * 1.3)
        boje.append(c)
        if ik % 3 == 1 and iv % 4 == 2 and 2 < iv < NV - 1 and nisa == 0 and e > 0.2:
            police.append((W(s_ + ns * (van - 1.0), q + nt * (van - 1.0), z), s_, q, v))
faces = []
for i in range(len(rub_k) - 1):
    for iv in range(NV):
        a_ = i * (NV + 1) + iv; b_ = a_ + NV + 1
        faces.append((a_, a_ + 1, b_ + 1, b_))
objekat_boje('Litica', verts, faces, boje, mat_litica, C_LIT)

# nazubljeni stjenoviti greben na desnoj strani, nizvodno od slapa
PS, PQ = 74.0, -37.0
bx, bz = iz_toka(PS, PQ)
for ds, dq, a_, b_, vis_, sjeme in ((0, 0, 8.0, 5.0, 38.0, 1.0), (9, 3, 7.0, 4.0, 27.0, 4.0), (-9, -2, 6.0, 4.5, 24.0, 9.0), (17, 5, 5.0, 3.0, 16.0, 13.0)):
    cx_, cz_ = iz_toka(PS + ds, PQ + dq); pz = h_at(cx_, cz_) - 5
    verts, boje, NR, NL = [], [], 22, 22
    for il in range(NL + 1):
        v = il / NL
        for ir in range(NR):
            u = math.tau * ir / NR
            f = (1 - v ** 2.0) * 0.82 + 0.20
            f *= 1 + 0.65 * noise.noise(Vector((math.cos(u) * 1.9 + sjeme, math.sin(u) * 1.9, v * 4.5))) + 0.25 * noise.noise(Vector((u * 3, v * 13, sjeme)))
            zub = 1 + 0.28 * noise.noise(Vector((u * 2.2, sjeme, 0.5))) * v
            p = (cx_ + math.cos(u) * a_ * f + 3 * v, -cz_ + math.sin(u) * b_ * f, pz + vis_ * v * zub)
            verts.append(p); boje.append(boja_stijene(p, v, v < 0.5))
            if il % 3 == 1 and ir % 2 == 0 and noise.noise(Vector(p) * 0.13) > -0.05: police.append((p, PS, PQ, v))
    faces = [(il * NR + ir, il * NR + (ir + 1) % NR, (il + 1) * NR + (ir + 1) % NR, (il + 1) * NR + ir) for il in range(NL) for ir in range(NR)]
    faces.append(tuple(NL * NR + ir for ir in range(NR)))
    objekat_boje('Greben', verts, faces, boje, mat_litica, C_LIT)
R.shuffle(police)


vodene = kit.Mreza('Tokovi'); vodeni_put = []

# --- voda: vir, potok, rijeka iznad slapa --------------------------------------------------------
C_VOD = kolekcija('Voda')
mat_vir = kit.mat_boja('Blihe · vir', (0.025, 0.17, 0.19), 0.08)
mat_pjena = kit.mat_boja('Blihe · pjena', (0.90, 0.95, 0.96), 0.55, 0, 0.35)
mat_mlaz = kit.mat_boja('Blihe · mlaz', (0.80, 0.90, 0.94), 0.35, 0, 0.45)


def objekat(ime, verts, faces, mat, kol=C_VOD):
    m = D.meshes.new(ime); m.from_pydata(verts, [], faces); m.update(); m.materials.append(mat)
    o_ = D.objects.new(ime, m); kol.objects.link(o_); return o_


def rub_vira(u):
    f = math.sqrt(1 + 0.16 * math.sin(3 * u + 0.7) + 0.09 * math.sin(5 * u)) * 1.02
    return W(15 + 22 * math.cos(u) * f, 15 * math.sin(u) * f, DNO - 0.6)


rub = [rub_vira(u) for u in np.linspace(0, math.tau, 72, endpoint=False)]
objekat('Vir', rub, [tuple(range(len(rub)))], mat_vir)


def traka_vode(tacke, sirina, ime, mat):
    v, f = [], []
    for s, t_, z in tacke:
        v += [W(s, t_ - sirina / 2, z), W(s, t_ + sirina / 2, z)]
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(tacke) - 1)]
    objekat(ime, v, f, mat)


def tlo(s, q):
    return h_at(*iz_toka(s, q)) + ZR


mat_plicak = kit.mat_boja('Blihe · plićak', (0.08, 0.24, 0.22), 0.12)
traka_vode([(s_, float(meandar(s_)), tlo(s_, float(meandar(s_))) + 0.55) for s_ in np.arange(33, 380, 2.5)], 4.6, 'Potok', mat_plicak)
traka_vode([(s_, 0.0, VRH - 1.0 + (USNA - s_) * 0.02) for s_ in list(np.arange(-260, USNA - 6.0, 4.0)) + [USNA - 6.0]], 8.0, 'Bliha', mat_vir)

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
            s, t_ = u_tok(x, z); vani = not (-260 < s < 380 and abs(t_) < 90)
        if vani: dio.append((x, z)); continue
        if len(dio) > 1:
            kit.traka(vodene, [(x_, -z_, h_at(x_, z_)) for x_, z_ in dio], 9.0 if w['v'] == 'river' else 5.0, 0.5, (0.05, 0.36, 0.40), pratiteren=True)
            vodeni_put.extend(dio)
        dio = []
vodene.objekat(C_VOD, kit.mat_atribut('Blihe · tok', 0.12))

# --- slap: dva glavna mlaza koja se pri dnu spajaju, bočni curci, pjena i vodena prašina ----------
def mlaz(q0, q1, sir0, sir1, domet, mat, pomak=0.0, od=0.0):
    v, N = [], 34
    for i in range(N + 1):
        u = od + (1 - od) * i / N
        s_ = USNA - 6.0 + (domet + 4.0) * u ** 0.32 + pomak
        z = VRH - 0.8 - (PAD - 0.2) * u
        w = (sir0 + (sir1 - sir0) * u ** 1.5) * (1 + 0.55 * noise.noise(Vector((u * 13, q0, pomak))))
        tt = q0 + (q1 - q0) * u * u + 0.7 * noise.noise(Vector((u * 5, q0 * 3, 1)))
        v += [W(s_, tt - w / 2, z), W(s_ + 0.5, tt, z + 0.1), W(s_, tt + w / 2, z)]
    f = []
    for i in range(N):
        q = 3 * i
        f += [(q, q + 3, q + 4, q + 1), (q + 1, q + 4, q + 5, q + 2)]
    objekat('Mlaz', v, f, mat)


mat_veo = kit.mat_boja('Blihe · veo', (0.55, 0.72, 0.80), 0.40, 0, 0.12)
mlaz(-3.6, -1.6, 2.4, 6.2, 10.0, mat_mlaz)
mlaz(3.2, 1.4, 1.5, 4.4, 9.0, mat_mlaz)
mlaz(0.0, -0.4, 1.2, 8.0, 8.0, mat_veo, -0.9, 0.50)
mlaz(-6.4, -7.0, 0.5, 1.8, 7.0, mat_veo)
mlaz(5.8, 4.8, 0.4, 1.3, 11.0, mat_mlaz, 0.0, 0.05)


def grudva(centar, r, mat, spljosti=0.7, hrapavo=0.25, kol=C_VOD, ime='Grudva', podjela=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=podjela, radius=r)
    for v in bm.verts:
        v.co *= 1 + hrapavo * noise.noise(v.co * 0.7 + Vector(centar) * 0.13) * 2
        v.co.z *= spljosti
        v.co += Vector(centar)
    m = D.meshes.new(ime); bm.to_mesh(m); bm.free(); m.materials.append(mat)
    kol.objects.link(D.objects.new(ime, m))


for _ in range(170):                             # pjena u podnožju
    sp = abs(R.gauss(0, 4.0))
    grudva(W(5 + sp * R.uniform(0.3, 1.4), R.gauss(-0.8, 2.6 + sp * 0.4), DNO - 0.6), R.uniform(0.3, 0.9) * max(0.35, 1 - sp / 14), mat_pjena, 0.45, 0.3)
mat_prasina = kit.mat_boja('Blihe · prašina', (0.80, 0.88, 0.92), 1.0, 0, 0.25)
mat_prasina.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = 0.16
mat_prasina.surface_render_method = 'BLENDED'
for _ in range(16):
    grudva(W(R.uniform(3, 11), R.gauss(-1, 3.5), DNO + R.uniform(0.5, 6)), R.uniform(2.0, 4.2), mat_prasina, 0.8, 0.3, C_VOD, 'Prasina', 3)

# --- kamenje po sprudu i uz vir -----------------------------------------------------------------
C_STI = kolekcija('Stijene')
kamen = [kit.mat_boja('Blihe · kamen %d' % i, c, 0.95) for i, c in enumerate([(0.34, 0.33, 0.28), (0.24, 0.24, 0.21), (0.45, 0.43, 0.36), (0.14, 0.17, 0.11)])]
for _ in range(420):
    if R.random() < 0.72:                         # korito
        s_ = R.uniform(30, 175); q = float(meandar(s_)) + R.choice((-1, 1)) * R.uniform(2.0, 6.0); r = R.uniform(0.35, 1.1)
    else:                                         # obala vira
        u = R.uniform(-math.pi * 0.85, math.pi * 0.85)
        s_ = 15 + 24 * math.cos(u) + R.uniform(-1, 2); q = 17 * math.sin(u) + R.uniform(-1.5, 1.5); r = R.uniform(0.5, 1.7)
    if s_ < 55 and -17 < q < -9: continue         # mjesto za šetnicu i vidikovac
    x, z = iz_toka(s_, q)
    grudva((x, -z, h_at(x, z) + r * 0.15), r, kamen[R.choice((0, 0, 1, 2, 3))], 0.65, 0.45, C_STI, 'Kamen', 1)
x, z = iz_toka(37, -4)
grudva((x, -z, h_at(x, z) + 1.0), 3.0, kamen[2], 0.65, 0.35, C_STI, 'Gromada', 2)      # velika svijetla gromada na ušću vira

# --- drvena šetnica desno od potoka, vidikovac i stepenice na gornju platformu --------------------------
sm = kit.Mreza('Staza')
DASKE = [(0.64, 0.49, 0.27), (0.55, 0.41, 0.22), (0.72, 0.56, 0.32)]
OGRADA, GREDA = (0.62, 0.44, 0.20), (0.24, 0.15, 0.07)
staza_tacke = []


def na_tlu(s_, q, iznad):
    x, z = iz_toka(s_, q); return (x, -z, h_at(x, z) + iznad)


def stub(x, y, vrh):
    dole = h_at(x, -y) - 0.6
    if vrh > dole: sm.kutija(x, y, dole, 0.28, 0.28, vrh - dole, 0.0, GREDA)


def ograda(a, b):
    """stubići, rukohvat i srednja letva duž ivice od a do b"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); m_ = max(1, round(L / 2.2)); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for i in range(m_ + 1):
        f = i / m_; sm.kutija(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, 0.22, 0.22, 1.25, ang, OGRADA)
    for i in range(m_):
        f0, f1 = i / m_, (i + 1) / m_
        p0 = [a[k_] + (b[k_] - a[k_]) * f0 for k_ in range(3)]; p1 = [a[k_] + (b[k_] - a[k_]) * f1 for k_ in range(3)]
        for h_, deb in ((1.20, 0.22), (0.65, 0.14)):
            sm.kutija((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 + h_, L / m_ + 0.1, deb, 0.16, ang, OGRADA)


def dionica(a, b, sirina=3.4):
    """ravna dionica šetnice: poprečne daske, grede, stubovi i obje ograde"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.atan2(b[1] - a[1], b[0] - a[0]); m_ = max(1, int(L / 0.7))
    ox, oy = -math.sin(ang), math.cos(ang)
    for i in range(m_):
        f = (i + 0.5) / m_
        sm.kutija(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f - 0.22, L / m_ + 0.03, sirina, 0.22, ang, DASKE[R.randrange(3)])
    for strana in (-sirina / 2, sirina / 2):
        a_ = (a[0] + ox * strana, a[1] + oy * strana, a[2]); b_ = (b[0] + ox * strana, b[1] + oy * strana, b[2])
        ograda(a_, b_)
        for i in range(int(L / 3.0) + 1):
            f = i * 3.0 / max(L, 3.0); stub(a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f, a_[2] + (b_[2] - a_[2]) * f - 0.2)


trasa = [(156, -7.0), (126, -8.0), (98, -9.0), (72, -10.5), (54, -12.0), (44, -12.5)]
vis = [na_tlu(s_, q, 1.1) for s_, q in trasa]
for a_, b_ in zip(vis[:-1], vis[1:]):
    dionica(a_, b_)
for (s0, q0), (s1, q1) in zip(trasa[:-1], trasa[1:]):
    staza_tacke += [iz_toka(s0 + (s1 - s0) * f, q0 + (q1 - q0) * f) for f in np.linspace(0, 1, 12)]
Z1 = vis[-1][2]


def platforma(s_, q, z, ds, dq, otvori=()):
    uglovi = [(s_ - ds, q - dq), (s_ + ds, q - dq), (s_ + ds, q + dq), (s_ - ds, q + dq)]
    pts = [(*na_tlu(a_, b_, 0)[:2], z) for a_, b_ in uglovi]
    sm.poly(pts, DASKE[0])
    for i in range(4):
        a_, b_ = pts[i], pts[(i + 1) % 4]
        sm.poly([(a_[0], a_[1], z - 0.35), (b_[0], b_[1], z - 0.35), b_, a_], GREDA)
        if i not in otvori: ograda(a_, b_)
        stub(a_[0], a_[1], z - 0.2)
    staza_tacke.extend(iz_toka(s_ + i_, q + j_) for i_ in (-ds, 0, ds) for j_ in (-dq, 0, dq))


platforma(41.0, -12.5, Z1, 3.0, 3.0, otvori=(0, 1))          # donji vidikovac uz vir
# stepenice udesno uz padinu pa gornja platforma
x0_, y0_ = na_tlu(40.0, -15.5, 0)[:2]; x1_, y1_ = na_tlu(35.0, -22.0, 0)[:2]
Z2 = max(Z1 + 3.6, na_tlu(34.0, -23.0, 1.0)[2])
ang = math.atan2(y1_ - y0_, x1_ - x0_); L = math.hypot(x1_ - x0_, y1_ - y0_); NS = 12
for i in range(NS):
    f = (i + 0.5) / NS
    sm.kutija(x0_ + (x1_ - x0_) * f, y0_ + (y1_ - y0_) * f, Z1 + (Z2 - Z1) * (i + 1) / NS - 0.2, L / NS + 0.08, 2.4, 0.2, ang, DASKE[i % 3])
for strana in (-1.2, 1.2):
    ox, oy = -math.sin(ang) * strana, math.cos(ang) * strana
    ograda((x0_ + ox, y0_ + oy, Z1), (x1_ + ox, y1_ + oy, Z2))
    for f in (0.35, 0.7): stub(x0_ + (x1_ - x0_) * f + ox, y0_ + (y1_ - y0_) * f + oy, Z1 + (Z2 - Z1) * f - 0.2)
platforma(33.0, -22.5, Z2, 3.2, 2.2, otvori=(2,))

# šetnica se nastavlja uzbrdo sve do parkinga (po OSM stazi); na nagibu daske postaju stepenice
RUTA = [(-10684, -2648), (-10684, -2645), (-10675, -2636), (-10682, -2631), (-10697, -2624), (-10718, -2615),
        (-10767, -2598), (-10814, -2573), (-10845, -2550), (-10862, -2536), (-10880, -2522), (-10907, -2511),
        (-10951, -2502), (-10988, -2496), (-11019, -2490), (-11061, -2477)]
put = RUTA + [iz_toka(*trasa[0])]
gusto_put = []
for (ax, az), (bx_, bz_) in zip(put[:-1], put[1:]):
    m_ = max(1, int(math.ceil(math.hypot(bx_ - ax, bz_ - az) / 4.5)))
    gusto_put += [(ax + (bx_ - ax) * i / m_, az + (bz_ - az) * i / m_) for i in range(m_)]
gusto_put.append(put[-1])
visine = [(x, -z, h_at(x, z) + 0.7) for x, z in gusto_put[:-1]] + [vis[0]]
for a_, b_ in zip(visine[:-1], visine[1:]):
    dionica(a_, b_, 3.0)

# parking: asfaltno proširenje na krivini pristupnog puta (položaj i oblik prema satelitskom snimku)
PARKING = [(-10760.5, -2648.1), (-10752.4, -2655.6), (-10746.9, -2663.0), (-10738.0, -2665.0), (-10729.0, -2661.0),
           (-10718.7, -2657.9), (-10727.4, -2651.5), (-10742.0, -2650.0), (-10751.7, -2646.5)]


def u_poligonu(x, z, poli):
    unutra_ = False
    for (ax, az), (bx_, bz_) in zip(poli, poli[1:] + poli[:1]):
        if (az > z) != (bz_ > z) and x < ax + (bx_ - ax) * (z - az) / (bz_ - az): unutra_ = not unutra_
    return unutra_


def ploha(poli, boja, iznad, korak=1.0):
    for x in np.arange(min(p_[0] for p_ in poli), max(p_[0] for p_ in poli), korak):
        for z in np.arange(min(p_[1] for p_ in poli), max(p_[1] for p_ in poli), korak):
            if u_poligonu(x + korak / 2, z + korak / 2, poli):
                sm.poly([(a_, -b_, h_at(a_, b_) + iznad) for a_, b_ in ((x, z), (x, z + korak), (x + korak, z + korak), (x + korak, z))], boja)


ploha(PARKING, (0.23, 0.23, 0.22), 0.35)
AUTA = [(0.55, 0.04, 0.03), (0.03, 0.09, 0.28), (0.72, 0.72, 0.70), (0.05, 0.05, 0.06), (0.35, 0.37, 0.40), (0.80, 0.80, 0.78)]


def auto(x, z, ang, boja):
    h = h_at(x, z) + 0.4
    ca_, sa_ = math.cos(ang), math.sin(ang)

    def k_(u, v, z0, du, dv, visina, c): sm.kutija(x + u * ca_ - v * sa_, -z + u * sa_ + v * ca_, h + z0, du, dv, visina, ang, c)
    k_(0, 0, 0.35, 4.6, 2.1, 0.8, boja)
    k_(-0.3, 0, 1.15, 2.5, 1.9, 0.75, boja)
    k_(-0.3, 0, 1.30, 2.55, 1.95, 0.4, (0.04, 0.07, 0.10))
    for u in (-1.5, 1.5):
        for v in (-1.0, 1.0): k_(u, v, 0, 0.8, 0.35, 0.7, (0.02, 0.02, 0.02))


for i, (x, z, ang) in enumerate(((-10752, -2650.5, 1.35), (-10748.5, -2651.5, 1.40), (-10745, -2652.5, 1.45), (-10737, -2661.5, 1.65), (-10733.5, -2660.5, 1.75))):
    auto(x, z, ang, AUTA[(i + 2) % len(AUTA)])
for i, x in enumerate((-10676.0, -10670.0, -10664.0)):          # auta uz put kod bistroa
    auto(x, -2655.0, 0.0, AUTA[i])


def kuca(x, z, sx, sy, ang, visina, zid, krov, sljeme=2.2):
    z0_ = h_at(x, z) - 0.4; ca_, sa_ = math.cos(ang), math.sin(ang)

    def p_(u, v, h): return (x + u * ca_ - v * sa_, -z + u * sa_ + v * ca_, z0_ + h)
    sm.kutija(x, -z, z0_, sx, sy, visina, ang, zid)
    u, v = sx / 2 + 0.7, sy / 2 + 0.7
    sm.poly([p_(-u, -v, visina), p_(u, -v, visina), p_(u, 0, visina + sljeme), p_(-u, 0, visina + sljeme)], krov)
    sm.poly([p_(u, v, visina), p_(-u, v, visina), p_(-u, 0, visina + sljeme), p_(u, 0, visina + sljeme)], krov)
    for e_ in (-sx / 2, sx / 2):
        sm.poly([p_(e_, -sy / 2, visina), p_(e_, sy / 2, visina), p_(e_, 0, visina + sljeme)], zid)
    for e_ in np.arange(-sx / 2 + 1.5, sx / 2 - 0.8, 2.4):         # prozori
        for v_ in (-sy / 2, sy / 2):
            sm.kutija(*p_(e_, v_, 0)[:2], z0_ + visina - 2.0, 1.1, 0.16, 1.2, ang, (0.05, 0.09, 0.12))


# bistro "Vodopad Blihe" s dvorištem i vodenica na Blihi
ploha([(-10668, -2674), (-10650, -2672), (-10644, -2657), (-10666, -2656)], (0.42, 0.37, 0.28), 0.25)
kuca(-10659.0, -2667.0, 9.0, 7.5, -0.25, 4.2, (0.74, 0.66, 0.48), (0.45, 0.07, 0.04))
kuca(-10649.5, -2659.5, 6.0, 5.0, -0.25, 3.2, (0.40, 0.24, 0.11), (0.38, 0.06, 0.04), 1.6)
kuca(-10698.0, -2563.0, 8.0, 6.0, 0.15, 4.6, (0.30, 0.17, 0.07), (0.32, 0.33, 0.34), 2.0)
x, z = RUTA[0][0] - 3.5, RUTA[0][1] - 1.0                  # info tabla na početku staze
for ox in (-1.2, 1.2): sm.kutija(x + ox, -z, h_at(x, z), 0.25, 0.25, 2.6, 0.0, GREDA)
sm.kutija(x, -z, h_at(x, z) + 1.3, 3.0, 0.2, 1.5, 0.0, (0.20, 0.30, 0.12))

# posjetioci, za osjećaj veličine
ODJECA = [(0.55, 0.05, 0.04), (0.03, 0.10, 0.35), (0.20, 0.45, 0.06), (0.03, 0.03, 0.04), (0.70, 0.22, 0.02), (0.75, 0.75, 0.72)]
ljudi = [(*na_tlu(s_, q, 0)[:2], z) for s_, q, z in ((41, -11, Z1), (39.5, -12.5, Z1), (42, -13.5, Z1), (33, -22, Z2), (31.5, -23, Z2))]
for i in (0, 1, 2, 3):
    a_, b_ = vis[i], vis[i + 1]; f = R.uniform(0.2, 0.8)
    ljudi.append((a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f + R.uniform(-0.6, 0.6), a_[2] + (b_[2] - a_[2]) * f))
for x, y, z in ljudi:
    sm.kutija(x, y, z, 0.55, 0.40, 1.35, R.uniform(0, 3.1), ODJECA[R.randrange(len(ODJECA))])
    sm.kutija(x, y, z + 1.4, 0.34, 0.34, 0.34, 0.0, (0.55, 0.32, 0.20))
mat_drvo = kit.mat_atribut('Blihe · drvo', 0.8)      # blagi sjaj: šetnica ostaje čitljiva i u sjeni klisure
nt_ = mat_drvo.node_tree; bsdf = nt_.nodes.get('Principled BSDF')
nt_.links.new(next(n_ for n_ in nt_.nodes if n_.type == 'ATTRIBUTE').outputs['Color'], bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value = 0.16
sm.objekat(kolekcija('Staza'), mat_drvo)
cm = kit.Mreza('Putevi'); putevi = []
for c in pod['ceste']:
    if c['v'] == 'path' and np.median([min(math.hypot(x - a_, z - b_) for a_, b_ in gusto_put) for x, z in c['t']]) < 6: continue
    p = [(x, z) for x, z in c['t'] if xs[0] < x < xs[-1] and zs[0] < z < zs[-1]]
    p = [(x, z) for x, z in p if not (u_tok(x, z)[0] < 160 and abs(u_tok(x, z)[1]) < 45 and u_tok(x, z)[0] > 0)]   # tu je šetnica
    if len(p) < 2: continue
    gusto = []
    for (ax, az), (bx, bz) in zip(p[:-1], p[1:]):
        m_ = max(1, int(math.hypot(bx - ax, bz - az) / 3))
        gusto += [(ax + (bx - ax) * i / m_, az + (bz - az) * i / m_) for i in range(m_)]
    gusto.append(p[-1]); putevi += gusto
    asfalt = c['v'] in ('service', 'secondary')           # prilaz parkingu je asfaltiran (bez linija)
    kit.traka(cm, [(x, -z, h_at(x, z)) for x, z in gusto], 4.6 if asfalt else 3.2, 0.25,
              (0.23, 0.23, 0.22) if asfalt else (0.62, 0.52, 0.36), pratiteren=True)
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
for x, z in putevi + vodeni_put + kuce + staza_tacke:
    i = int((z - z0) / S); j = int((x - x0) / S)
    zauzeto[max(0, i - 1):i + 3, max(0, j - 1):j + 3] = True
for x, z in gusto_put:
    i = int((z - z0) / S); j = int((x - x0) / S)
    zauzeto[max(0, i - 3):i + 5, max(0, j - 3):j + 5] = True
for xa, xb, za, zb in ((-10765, -10715, -2669, -2643), (-10680, -10642, -2678, -2652), (-10707, -10690, -2572, -2552)):   # parking, bistro, vodenica
    zauzeto[int((za - z0) / S):int((zb - z0) / S), int((xa - x0) / S):int((xb - x0) / S)] = True
grupe = {}


def sadi(vrsta, x, y, z, vel):
    v = R.randrange(len(protos[vrsta]))
    grupe.setdefault((vrsta, v), []).append((x, y, z, vel, R.uniform(0, 6.28)))


KORAK = 4.9
for zz in np.arange(zs[0] + 2, zs[-1] - 2, KORAK):
    for xx in np.arange(xs[0] + 2, xs[-1] - 2, KORAK):
        x = xx + R.uniform(-2, 2); z = zz + R.uniform(-2, 2)
        i = int((z - z0) / S + 0.5); j = int((x - x0) / S + 0.5)
        s_, q = u_tok(x, z)
        if zauzeto[i, j] or vir[i, j] < 1.25: continue
        if 30 <= s_ < 380 and abs(q - meandar(s_)) < (6.5 if s_ < 190 else 4.0): continue
        if -260 < s_ < USNA and abs(q) < 7: continue
        kraj = KRAJ_L if q > 0 else KRAJ_D
        if -2 < unutra[i, j] < sirina_zida[i, j] * 0.92 and s_ < kraj - 16 and not (s_ < USNA and abs(q) < 22): continue   # tu je ljuska litice
        if stijena[i, j] and R.random() > 0.55: continue
        if np.hypot(bx - x, bz - z) < 11: continue                       # šiljata stijena
        livada = 28 < s_ < 175 and q < 0 and unutra[i, j] < 11 + 7 * noise.noise(Vector((x * 0.05, z * 0.05, 0)))
        if livada or (unutra[i, j] <= 0 and s_ < 45):
            if R.random() < (0.16 if livada else 0.45): sadi('grm', x, -z, h_at(x, z) - 0.3, R.uniform(0.5, 1.1))
            continue
        if C[i, j] in (30, 40) and np.hypot(s_, q) > 130 and R.random() < 0.85: continue
        if C[i, j] in (50, 80) and R.random() < 0.8: continue
        vrsta = 'cetinar' if R.random() < 0.05 else 'listopadno'
        guste = noise.noise(Vector((x * 0.028, z * 0.028, 1.0)))
        vel = max(0.6, 1.02 + 0.55 * guste + R.uniform(-0.2, 0.2))
        if -10 < s_ < 150 and 0 < q < 70: vel *= 0.62                   # niska šuma na rubu, da ne zakloni slap
        elif unutra[i, j] < sirina_zida[i, j] + 8 and -30 < s_ < 90: vel *= 0.75
        sadi(vrsta, x, -z, h_at(x, z) - 0.2, vel)

for _ in range(2600):                              # gušća niska šuma na lijevom rubu klisure
    s_ = R.uniform(-10, 150); q = R.uniform(14, 72)
    x, z = iz_toka(s_, q); i = int((z - z0) / S + 0.5); j = int((x - x0) / S + 0.5)
    if zauzeto[i, j] or unutra[i, j] < sirina_zida[i, j] + 1: continue
    sadi('listopadno', x, -z, h_at(x, z) - 0.2, R.uniform(0.5, 0.78))

for _ in range(1500):                              # visoka trava i zeljaste biljke na padini uz šetnicu
    s_ = R.uniform(30, 165); q = -R.uniform(5.0, 30.0)
    x, z = iz_toka(s_, q)
    if zauzeto[int((z - z0) / S), int((x - x0) / S)] or abs(q - meandar(s_)) < 6.5: continue
    sadi('grm', x, -z, h_at(x, z) - 0.15, R.uniform(0.18, 0.42))

for p, s_, q, v in police:                         # drveće i grmlje po policama litice (lijevi zid je obrastao)
    sum1 = noise.noise(Vector(p) * 0.06)
    if abs(q) < 13 and s_ < 14: continue
    if q > 0 and s_ > 6:
        if sum1 + (0.55 - v) * 0.55 < -0.04: continue
        if v < 0.76: sadi('listopadno', p[0], p[1], p[2] - 2.4, R.uniform(0.42, 0.74))
        else: sadi('grm', p[0], p[1], p[2] - 0.7, R.uniform(0.7, 1.3))
    elif noise.noise(Vector(p) * 0.095 + Vector((7, 1, 3))) > 0.24:
        sadi('grm', p[0], p[1], p[2] - 0.6, R.uniform(0.6, 1.3))
for (vrsta, v), lista in grupe.items():
    kit.instance_na_tackama(C_VEG, '%s %d' % (vrsta, v), lista, protos[vrsta][v])
log('stabala i grmova', sum(len(l) for l in grupe.values()))

kit.svjetlo(sc, k['sunce'])
bpy.ops.wm.save_as_mainfile(filepath=izlaz('blihe', 'scena.blend'))
log('spremljeno')
