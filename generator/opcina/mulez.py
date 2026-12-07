"""Detaljno ostrvo: Mulež iznad kanjona Sane, Divičke stijene s via ferratom i visećim mostom.

blender -b --python-exit-code 1 --python generator/opcina/mulez.py
Položaj stijena je sa satelitskog snimka (pojas sivih litica okrenutih na zapad, oko 44.6431 N, 16.8130 E) i modela
reljefa; staze su iz OpenStreetMap-a. Izgled prema fotografijama sa sanskimost.pages.dev: siva vapnenačka stijena s
rđastim mrljama i grmljem po policama, viseći most od poprečnih letava s dvije noseće sajle i dvije sajle za ruke.
Stijena oko 90 m i most oko 60 m su iz tekstova o ferati. Procjene: tačni krajevi mosta (u procjepu među dvije
stijenske kule), trasa ferate, oblik pojedinih stijena. Planinarski dom nije dodan jer mu položaj nije poznat.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni
import pecina as pe
import sanica as sa

o = Ostrvo('mulez', 21)
R = o.R; X, Z = o.X, o.Z


def dem(x, z):
    return float(o.H0[o.indeks(x, z)])


def sat(a, b):
    """piksel satelitskog isječka (16.804-16.819 E, 44.6385-44.6485 N, 800 x 600) -> lokalne koordinate"""
    return 10815.0 + (a - 80) * 1.853, 13143.0 + b * 1.853


# --- stijene: rub (vrh) od sjevera prema jugu; (x, z, visina stijene u m, dodatak vrhu) --------------
GLAVNA = [(11466, 13590, 6, 0), (11492, 13611, 26, 1), (11516, 13630, 52, 3), (11529, 13642, 74, 5), (11540, 13665, 90, 5),
          (11538, 13696, 92, 4), (11527, 13722, 86, 3), (11512, 13745, 72, 6),
          (11531, 13755, 52, -18), (11556, 13774, 40, -30), (11560, 13790, 40, -30), (11549, 13802, 52, -14),      # procjep
          (11539, 13810, 70, 7), (11553, 13826, 78, 5), (11552, 13852, 74, 2), (11537, 13876, 60, 1), (11533, 13893, 44, 4),
          (11511, 13914, 30, 3), (11494, 13936, 24, 2), (11502, 13952, 8, 0)]
MALA = [(11372, 13478, 4, 0), (11387, 13492, 30, 2), (11394, 13512, 34, 2), (11386, 13530, 18, 1), (11376, 13540, 4, 0)]


class Stijena:
    def __init__(s, tacke, korak=1.1):
        s.p = []                                    # (x, z, visina, vrh, nx, nz)
        sirovo = []
        for a, b in zip(tacke[:-1], tacke[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / korak))
            for k in range(n):
                f = k / n
                sirovo.append([a[i] + (b[i] - a[i]) * f for i in range(4)])
        sirovo.append(list(tacke[-1]))
        a = np.array(sirovo)
        for c in (0, 1):                            # blago zaobljene krivine
            a[:, c] = np.convolve(np.pad(a[:, c], 4, mode='edge'), np.ones(9) / 9, mode='valid')
        vrh = np.array([max(dem(x + 12, z), dem(x, z)) for x, z, _, _ in a])
        vrh = np.convolve(np.pad(vrh, 8, mode='edge'), np.ones(17) / 17, mode='valid') + a[:, 3]
        for i, (x, z, h, _) in enumerate(a):
            ax, az = a[max(i - 3, 0), 0], a[max(i - 3, 0), 1]; bx, bz = a[min(i + 3, len(a) - 1), 0], a[min(i + 3, len(a) - 1), 1]
            L = math.hypot(bx - ax, bz - az) or 1.0
            # linija ide na jug, pa je vanjska normala prema zapadu
            nx, nz = -(bz - az) / L, (bx - ax) / L
            if nx > 0 and abs(nx) > abs(nz): nx, nz = -nx, -nz
            zub = 3.2 * noise.noise(Vector((z * 0.07, x * 0.07, 3.0))) + 1.4 * noise.noise(Vector((z * 0.2, x * 0.2, 1.0)))
            s.p.append((float(x), float(z), float(h), float(vrh[i]) + zub * min(1.0, h / 30.0), nx, nz))

    def izboj(s, i, v):
        """koliko lice u visini v (0 vrh, 1 dno) strši van linije vrha"""
        x, z, h, vrh, nx, nz = s.p[i]
        y = vrh - h * v
        n = 3.6 * noise.noise(Vector((x * 0.07, z * 0.07, y * 0.025))) + 1.7 * noise.noise(Vector((x * 0.21, z * 0.21, y * 0.09)))
        rebro = 3.2 * max(0.0, 1 - abs(noise.noise(Vector((x * 0.09, z * 0.09, y * 0.012 + 9)))) / 0.2)
        polica = (y / 14.0 + 0.8 * noise.noise(Vector((x * 0.03, z * 0.03, 0)))) % 1.0
        uz = i * 1.1 + 3.0 * noise.noise(Vector((i * 0.05, y * 0.05, 6.0)))          # kameni blokovi i pukotine
        blok = 2.6 * noise.cell(Vector((uz / 7.5, y / 11.0, 1.0))) + 1.2 * noise.cell(Vector((uz / 3.2, y / 4.5, 5.0)))
        zlijeb = 4.5 * max(0.0, 1 - abs(noise.noise(Vector((i * 0.075, y * 0.012, 2.0)))) / 0.09)
        return h * 0.17 * v ** 1.4 + (n * 1.3 + rebro * 1.6 + blok - zlijeb - 3.0 * min(1.0, polica * 5) * (1 - polica)) * min(1.0, v * 6) * min(1.0, h / 25.0)

    def tacka(s, i, v, van=0.0):
        x, z, h, vrh, nx, nz = s.p[i]
        e = s.izboj(i, v) + van
        return x + nx * e, z + nz * e, vrh - h * v


# kosa stjenovita greda sjeverno od glavne stijene: nizak lomljen odsjek
KOSA = [(*sat(374, 168), 3, 0), (*sat(388, 196), 13, 1), (*sat(404, 224), 17, 1), (*sat(430, 244), 12, 1), (*sat(456, 262), 16, 1), (*sat(466, 272), 4, 0)]
glavna, mala, kosa = Stijena(GLAVNA), Stijena(MALA), Stijena(KOSA)

# --- reljef: vrh drži rub, ispod stijene teren pada na njeno podnožje i niz padinu ------------------
for st in (glavna, mala, kosa):
    naj = np.full(X.shape, 1e9); strana = np.zeros(X.shape); vrhP = np.zeros(X.shape); visP = np.zeros(X.shape)
    for x, z, h, vrh, nx, nz in st.p[::2]:
        d = np.hypot(X - x, Z - z)
        blize = d < naj
        naj = np.where(blize, d, naj); vrhP = np.where(blize, vrh, vrhP); visP = np.where(blize, h, visP)
        strana = np.where(blize, (X - x) * nx + (Z - z) * nz, strana)
    q = np.where(strana > 0, naj, -naj)              # > 0 ispred stijene (zapad)
    dno = vrhP - visP
    cilj = dno + 1.0 - np.clip(q - visP * 0.2 - 4, 0, None) * 0.55
    w = glatko(1 - (q - 150) / 80.0) * glatko(1 - (naj - np.abs(strana)) / 40.0) * glatko((visP - 4) / 30.0)   # mek prijelaz na krajevima
    ispred = (q > -2.5) & (naj < 230)
    o.H = np.where(ispred, o.H + (np.minimum(o.H, cilj) - o.H) * w, o.H)
    iza = (q <= -2.5) & (q > -45) & (visP > 5)
    rub = vrhP - 1.5 + np.clip(-q - 2.5, 0, None) * 0.15
    w2 = glatko((q + 45) / 30.0)
    o.H = np.where(iza & (naj < 45), o.H + (np.maximum(o.H, rub) - o.H) * w2, o.H)
    o.H = np.where(iza & (naj < 45), np.minimum(o.H, vrhP - 0.8 + np.clip(-q - 8, 0, None) * 0.9), o.H)   # iza ruba kosina, ne stepenica
    glatka = (iza & (q < -9)) | ((q > np.maximum(14, visP * 0.25)) & (naj < 200))
    for _ in range(14):                              # bez bridova između susjednih tačaka ruba
        sred = (np.roll(o.H, 1, 0) + np.roll(o.H, -1, 0) + np.roll(o.H, 1, 1) + np.roll(o.H, -1, 1)) / 4
        o.H = np.where(glatka, sred, o.H)

# --- boje tla ------------------------------------------------------------------------------------
col = o.osnovne_boje()
sve = np.ones(X.shape, bool)
n0 = o.sum_polje(sve, 0.03, 7.0); n1 = o.sum_polje(sve, 0.11, 2.0)
col[..., :3] = np.array((0.16, 0.31, 0.09)) + n0[..., None] * np.array((0.06, 0.06, 0.02))
# svijetli kameniti pojas: kosa greda sjeverno od glavne stijene (na snimku gola bijela stijena)
GREDA_K = [sat(*p) for p in ((358, 148), (378, 175), (386, 210), (410, 235), (440, 252), (466, 266), (446, 285), (415, 268), (392, 248), (372, 205), (352, 160))]
greda_m = pe.meko(X, Z, GREDA_K, 6.0) * glatko(0.75 + n1 * 1.8)
n2 = o.sum_polje(pe.meko(X, Z, GREDA_K, 8.0) > 0, 0.3, 4.0)
kamen_boja = np.array((0.30, 0.31, 0.23)) + (n1 * 0.20 + n2 * 0.22)[..., None]
pe.oboji(col, greda_m * glatko(0.55 + n2 * 2.0), kamen_boja)
# sipar i goli kamen pod stijenama
d_g = udaljenost(X, Z, [(x - 24, z) for x, z, h, _ in GLAVNA if h >= 40])
pe.oboji(col, glatko((20 - d_g) / 14.0) * glatko(0.4 + n1 * 2.2), np.array((0.36, 0.34, 0.27)) + n1[..., None] * 0.15)
o.teren(col)

# --- lica stijena -----------------------------------------------------------------------------------
RDJA = (0.45, 0.25, 0.09)


def boja(p, v, i=0):
    c = pe.boja_vapnenca(p, 1.0 - v * 0.75, None)
    q = Vector(p)
    uz = i * 1.1 + 3.0 * noise.noise(Vector((i * 0.05, (q.z + o.ZR) * 0.05, 6.0)))
    c = mijesaj(c, (0.50, 0.49, 0.43), 0.38)
    c = mijesaj(c, RDJA, (noise.noise(Vector((q.x * 0.035, q.y * 0.035, q.z * 0.018)) + Vector((2, 8, 4))) - 0.08) * 2.6)
    c = mijesaj(c, (0.09, 0.095, 0.09), (noise.noise(Vector((q.x * 0.28, q.y * 0.28, q.z * 0.02 + 5))) - 0.22) * 2.5)
    if (q.z / 7.0 + noise.noise(q * 0.02)) % 1.0 > 0.86: c = mijesaj(c, (0.10, 0.10, 0.08), 0.45)
    blok = noise.cell(Vector((uz / 7.5, (q.z + o.ZR) / 11.0, 1.0)))
    c = mijesaj(c, (0.64, 0.62, 0.54), (blok - 0.2) * 0.8)
    c = mijesaj(c, (0.16, 0.165, 0.15), (-blok - 0.35) * 0.9)
    zlijeb = max(0.0, 1 - abs(noise.noise(Vector((i * 0.075, (q.z + o.ZR) * 0.012, 2.0)))) / 0.09)
    c = mijesaj(c, (0.045, 0.05, 0.045), zlijeb * 0.9)
    zel = noise.noise(q * 0.07 + Vector((13, 7, 1))) + 0.35 * noise.noise(q * 0.21)
    c = mijesaj(c, (0.07, 0.15, 0.025), (zel - 0.30) * 3.5)
    rub = (0.09 - v) / 0.09 + 1.2 * noise.noise(q * 0.18)               # rub obrastao travom, da ne izgleda kao traka
    return mijesaj(c, (0.11, 0.21, 0.05), rub)


mat = pe.mat_vode(o, 'stijena', 0.15)             # blagi sjaj: zapadno lice ostaje čitljivo i u sjeni
mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value = 0.95
police = []
for st, ime in ((glavna, 'Divičke stijene'), (mala, 'Sjeverna stijena'), (kosa, 'Kosa greda')):
    NV = 90
    verts, boje = [], []
    for i in range(len(st.p)):
        x, z, h, vrh, nx, nz = st.p[i]
        # kapa: od terena iza ruba do samog ruba
        bx, bz = x - nx * 9.0, z - nz * 9.0
        zad = (bx, bz, min(o.h_at(bx, bz) + o.ZR - 0.5, vrh))
        sred = (x - nx * 4.0, z - nz * 4.0, vrh + 0.8 * noise.noise(Vector((x * 0.2, z * 0.2, 4))))
        for k, (a, b, y) in enumerate((zad, sred)):
            verts.append(o.P(a, b, y))
            c = mijesaj((0.11, 0.22, 0.05), (0.30, 0.31, 0.24), -0.45 + 1.5 * noise.noise(Vector((a * 0.17, b * 0.17, 2))) + 0.2 * k)
            boje.append(c)
        for iv in range(NV + 1):
            v = iv / NV * 1.06                      # malo ispod podnožja, da nema procjepa
            a, b, y = st.tacka(i, v)
            p = o.P(a, b, y)
            verts.append(p); boje.append(boja(p, min(v, 1.0), i))
            if i % 4 == 1 and iv % 6 == 3 and h > 15 and noise.noise(Vector((x * 0.1, z * 0.1, y * 0.07))) > -0.02:
                police.append((*st.tacka(i, v, -0.3), v))
    M = NV + 3
    faces = [(i * M + k, i * M + k + 1, (i + 1) * M + k + 1, (i + 1) * M + k) for i in range(len(st.p) - 1) for k in range(M - 1)]
    o.objekat_boje(ime, verts, faces, boje, mat, 'Litica')

# --- gromade, manje stijene po zapadnoj padini ---------------------------------------------------------
KAMENI = ((0.40, 0.39, 0.33), (0.28, 0.28, 0.24), (0.48, 0.46, 0.38), (0.36, 0.27, 0.15))
tacke = []
for x, z, h, vrh, nx, nz in glavna.p[::3]:
    if h < 25: continue
    for _ in range(3):
        e = h * 0.18 + R.uniform(1.0, 16.0)
        a, b = x + nx * e + R.uniform(-4, 4), z + nz * e + R.uniform(-4, 4)
        tacke.append((a, b, o.h_at(a, b) + o.ZR))
pe.kamenje(o, tacke, 0.8, 3.0, boje=KAMENI)
greben = []
kandidati = list(zip(*np.nonzero(greda_m > 0.45)))
for i, j in R.sample(kandidati, min(260, len(kandidati))):
    greben.append((o.xs[j] + R.uniform(-1, 1), o.zs[i] + R.uniform(-1, 1), o.H[i, j] - 0.4))
pe.kamenje(o, greben, 0.8, 2.4, boje=KAMENI[:3] + ((0.12, 0.20, 0.06),), uronjeno=0.25)
IZDANCI = [sat(*p) for p in ((262, 342), (248, 372), (268, 352), (232, 420), (240, 428), (236, 444), (230, 462), (300, 430), (318, 458), (330, 508), (210, 352))]
for cx, cz in IZDANCI:
    if not o.u_okviru(cx, cz, 15): continue
    niz = [(cx + R.gauss(0, 4), cz + k * 3.0 + R.gauss(0, 2)) for k in range(-4, 5)]
    pe.kamenje(o, [(a, b, o.h_at(a, b) + o.ZR - 0.5) for a, b in niz], 2.0, 4.2, boje=KAMENI[:3], uronjeno=0.25)
    o.zauzmi(niz, 4.0)

m = kit.Mreza('Mulež detalji')

# --- viseći most preko procjepa -----------------------------------------------------------------------
def najbliza(st, x, z):
    return min(range(len(st.p)), key=lambda i: math.hypot(st.p[i][0] - x, st.p[i][1] - z))


iA, iB = najbliza(glavna, 11517, 13749), najbliza(glavna, 11538, 13806)
v_A = 7.0 / glavna.p[iA][2]
A = glavna.tacka(iA, v_A, 0.6)
v_B = max(0.02, (glavna.p[iB][3] - (A[2] - 7.0)) / glavna.p[iB][2])
B = glavna.tacka(iB, v_B, 0.6)
duzina = math.hypot(B[0] - A[0], B[1] - A[1])
print('most', round(duzina), 'm, visine', round(A[2]), round(B[2]))


def na_mostu(f, bok=0.0, gore=0.0):
    ex, ez = (B[0] - A[0]) / duzina, (B[1] - A[1]) / duzina
    x = A[0] + (B[0] - A[0]) * f - ez * bok; z = A[1] + (B[1] - A[1]) * f + ex * bok
    h = A[2] + (B[2] - A[2]) * f - 2.8 * 4 * f * (1 - f) + gore
    return x, -z, h - o.ZR


LETVA, SAJLA = (0.80, 0.76, 0.62), (0.62, 0.64, 0.66)
ang_m = math.atan2(-(B[1] - A[1]), B[0] - A[0])
n_letvi = int(duzina / 1.15)
for k in range(n_letvi + 1):
    f = (k + 0.5) / (n_letvi + 1)
    p = na_mostu(f)
    m.kutija(p[0], p[1], p[2], 0.6, 2.7, 0.18, ang_m, LETVA)
for bok in (-1.2, 1.2):
    for k in range(40):
        pe.greda(m, na_mostu(k / 40, bok, -0.05), na_mostu((k + 1) / 40, bok, -0.05), 0.2, 0.16, SAJLA)
        pe.greda(m, na_mostu(k / 40, bok * 1.35, 1.35), na_mostu((k + 1) / 40, bok * 1.35, 1.35), 0.16, 0.14, SAJLA)
    for k in range(1, 9):
        a = na_mostu(k / 9, bok, 0.0); b = na_mostu(k / 9, bok * 1.35, 1.4)
        pe.greda(m, a, (b[0], b[1], a[2] + 1.4), 0.12, 0.12, SAJLA)
for kraj in (0.0, 1.0):                              # sidrišta: betonski blok i dva stubića
    p = na_mostu(kraj)
    m.kutija(p[0], p[1], p[2] - 1.2, 2.6, 3.4, 1.3, ang_m, (0.42, 0.41, 0.36))
    for bok in (-1.3, 1.3):
        q = na_mostu(kraj, bok)
        m.kutija(q[0], q[1], q[2], 0.35, 0.35, 1.7, ang_m, (0.15, 0.15, 0.15))


def penjac(x, z, h, boja_odjece, velicina=1.0):
    ang = R.uniform(0, 3.1)
    m.kutija(x, -z, h - o.ZR, 0.8 * velicina, 0.6 * velicina, 1.5 * velicina, ang, boja_odjece)
    m.kutija(x, -z, h - o.ZR + 1.55 * velicina, 0.55 * velicina, 0.55 * velicina, 0.45 * velicina, ang, (0.75, 0.30, 0.02))     # kaciga


for f, c in ((0.36, (0.80, 0.80, 0.78)), (0.58, (0.04, 0.12, 0.45))):
    p = na_mostu(f)
    penjac(p[0], -p[1], p[2] + o.ZR + 0.15, c)

# --- via ferrata uz glavnu stijenu: sajla, klinovi i penjači -------------------------------------------
i0, i1 = najbliza(glavna, 11534, 13718), najbliza(glavna, 11540, 13668)
RUTA = [(0.0, 0.98), (0.16, 0.84), (0.10, 0.70), (0.34, 0.60), (0.30, 0.46), (0.55, 0.40), (0.50, 0.28), (0.78, 0.18), (0.82, 0.08), (1.0, 0.0)]
trag = []
for (f0, v0), (f1, v1) in zip(RUTA[:-1], RUTA[1:]):
    for k in range(10):
        t = k / 10.0
        f, v = f0 + (f1 - f0) * t, v0 + (v1 - v0) * t
        i = int(round(i0 + (i1 - i0) * f))
        trag.append(glavna.tacka(i, v, 0.9))
for n, (a, b) in enumerate(zip(trag[:-1], trag[1:])):
    pe.greda(m, o.P(*a), o.P(*b), 0.22, 0.2, (0.80, 0.82, 0.85))
    if n % 3 == 0: m.kutija(a[0], -a[1], a[2] - o.ZR - 0.2, 0.55, 0.55, 0.22, 0.0, (0.12, 0.12, 0.13))
for n, c in ((14, (0.65, 0.03, 0.02)), (43, (0.80, 0.70, 0.03)), (66, (0.02, 0.35, 0.45))):
    x, z, h = trag[n]
    penjac(x - 0.4, z, h - 0.6, c, 1.1)

# planinari na vrhu iznad stijene (pogled na kanjon Sane)
for n, (x, z) in enumerate(((11546.0, 13668.0), (11548.0, 13671.0), (11560.0, 13838.0))):
    i = najbliza(glavna, x, z)
    px_, pz_, h, vrh, nx, nz = glavna.p[i]
    penjac(px_ - nx * 2.5 + n * 0.8, pz_ - nz * 2.5, vrh + 0.5, [(0.60, 0.04, 0.03), (0.03, 0.03, 0.05), (0.15, 0.45, 0.10)][n], 0.85)

# --- staze iz OSM-a ----------------------------------------------------------------------------------
for c in o.pod['ceste']:
    p = [(x, z) for x, z in c['t'] if o.u_okviru(x, z, 0)]
    if len(p) > 1: sa.put(o, m, p, 3.2 if c['v'] == 'track' else 2.0, (0.50, 0.40, 0.24), 0.35)
m.objekat(o.kolekcija('Detalji'), kit.mat_atribut('Mulež · detalji', 0.75))

# --- raslinje --------------------------------------------------------------------------------------
for st in (glavna, mala, kosa):                      # lica stijena i njihovo podnožje bez stabala
    for x, z, h, vrh, nx, nz in st.p[::2]:
        if h > 10: o.zauzmi([(x + nx * e, z + nz * e) for e in np.arange(-1.0, h * 0.2 + 6.0, 2.5)], 2.0)
o.zauzeto |= (greda_m > 0.5) & (n1 < 0.12)
SREDNJI = A[2] - 3.0
METE = [(*[(A[i] + (B[i] - A[i]) * f) for i in (0, 1)], A[2] + (B[2] - A[2]) * f - 2.8 * 4 * f * (1 - f)) for f in (0.02, 0.25, 0.5, 0.75, 0.98)]
METE += [(*glavna.tacka(najbliza(glavna, 11540, 13680), v, 1.0),) for v in (0.2, 0.55, 0.85)]


NAJVISA = max(A[2], B[2])


def pokriva(x, z, vel):
    if o.h_at(x, z) + o.ZR > NAJVISA + 3.0 and x > min(A[0], B[0]) + 8: return False      # tu most zaklanja samo brdo, šuma ostaje
    return pe.zaklanja(o, x, z, o.h_at(x, z) + o.ZR + 9.0 * vel, METE, (225, 315), el=36.0, pola=7.0)


# visoka tamna šuma na sjeveru, niža i svjetlija na zapadnoj padini ispod stijena (kao na snimku)
TAMNA = [sat(*p) for p in ((60, -10), (760, -10), (760, 340), (600, 330), (500, 220), (400, 185), (395, 130), (250, 125), (80, 70))]
tamna = sa.u_poligonu_mreza(X, Z, TAMNA)


def uslov(x, z, i, j):
    f = 1.1 if tamna[i, j] else (0.62 if x < 11500 else 0.8)
    f *= 1 + 0.18 * n0[i, j]
    if math.hypot(x - 11525, z - 13760) < 190 and pokriva(x, z, f):
        if not pokriva(x, z, 0.35): o.sadi('grm', x, z, R.uniform(0.6, 1.1))
        return 0
    return f


o.C = o.C.copy(); o.C[:] = 10
o.suma(4.9, uslov, cetinari=0.07)
for _ in range(5000):                                  # šikara po zapadnoj padini i grebenu
    x, z = R.uniform(11200, 11560), R.uniform(13520, 13990)
    i, j = o.indeks(x, z)
    if o.zauzeto[i, j] or pokriva(x, z, 0.2): continue
    o.sadi('grm', x, z, R.uniform(0.45, 1.0))
gz_, gx_ = np.gradient(o.H, o.S)
strmo = list(zip(*np.nonzero((np.hypot(gx_, gz_) > 1.0) & ~o.zauzeto)))        # strme zelene plohe obrasle grmljem
for i, j in R.sample(strmo, min(2600, len(strmo))):
    x, z = o.xs[j] + R.uniform(-0.8, 0.8), o.zs[i] + R.uniform(-0.8, 0.8)
    if pokriva(x, z, 0.2): continue
    o.sadi('listopadno' if R.random() < 0.35 else 'grm', x, z, R.uniform(0.55, 0.9))
for x, z, h, v in police:                              # grmlje i zakržljala stabla po policama
    if any(math.dist((x, z, h), t) < 4.0 for t in trag[::2]) or any(math.dist((x, z, h), (a, -b, c + o.ZR)) < 6.0 for a, b, c in (na_mostu(k / 20) for k in range(21))): continue
    o.sadi('grm', x, z, R.uniform(0.7, 1.9), h - 0.9)
for x, z, h, vrh, nx, nz in glavna.p + mala.p + kosa.p:        # raslinje na samom rubu, na visini kape
    zad = min(o.h_at(x - nx * 9.0, z - nz * 9.0) + o.ZR - 0.5, vrh)
    for _ in range(3):
        d, bok = R.uniform(1.0, 9.5), R.uniform(-1.2, 1.2)
        a, b = x - nx * d + nz * bok, z - nz * d - nx * bok
        if min(math.dist((a, b), t[:2]) for t in METE[:5]) < 7.0: continue
        visina = vrh + (zad - vrh) * max(0.0, d - 4.0) / 5.0
        o.sadi('listopadno' if R.random() < 0.2 and d > 4 else 'grm', a, b, R.uniform(0.6, 1.2), max(visina, o.h_at(a, b) + o.ZR) - 0.3)
o.zavrsi()
