"""Detaljno ostrvo: Bobijaško oko (kraški izvor-ponor u podnožju brda Bobija).

blender -b --python-exit-code 1 --python generator/opcina/oko.py
Prema fotografijama i opisima: gotovo kružno tirkizno oko, s tri strane okomite stijene s vodoravnim slojevima
i policama, na četvrtoj otvor kroz koji (rijetko) izlazi potok Jezernica; korito puno gromada, okolo šuma.
Obris, potok i staza su iz OSM-a; dubina i dimenzije stijena su procjena.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni

o = Ostrvo('bobijasko-oko')
R = o.R; X, Z = o.X, o.Z

# stijene s tri strane (od istočne strane otvora, preko juga, do zapadne strane otvora)
ZID = [(-16092, 7224), (-16078, 7221), (-16067, 7231), (-16063, 7244), (-16072, 7255), (-16087, 7259), (-16101, 7254), (-16111, 7245), (-16119, 7232)]
OBRIS = ZID                                              # zatvoren poligonom preko otvora
CENTAR = (-16083.0, 7240.0); R_VODE = 13.5
potok = next(w['t'] for w in o.pod['vode'] if any(abs(x + 16105) < 3 and abs(z - 7226) < 3 for x, z in w['t']))
potok = [(-16094.0, 7236.0)] + [tuple(p) for p in potok if o.u_okviru(*p)]

i0, j0 = o.indeks(-16108, 7216)
DNO = float(o.H0[i0, j0]) - 6.0                          # dno udubljenja kod otvora
VODA = DNO - 1.2

# --- reljef ----------------------------------------------------------------------------------
unutra = np.zeros((o.ny, o.nx), bool)
blizu = np.hypot(X - CENTAR[0], Z - CENTAR[1]) < 120
for i, j in zip(*np.nonzero(blizu)):
    unutra[i, j] = u_poligonu(X[i, j], Z[i, j], OBRIS)
d_zid = udaljenost(X, Z, ZID)
d_potok = udaljenost(X, Z, potok)
d_c = np.hypot(X - CENTAR[0], Z - CENTAR[1])
vani = np.where(unutra, -d_zid, d_zid)
rim = DNO + 21.0
prirodno = np.where(d_c < 60, np.maximum(o.H0, rim - np.clip(d_zid - 14, 0, None) * 0.55), o.H0)
# na sjevernoj strani (otvor) teren ostaje nizak, brdo je samo južno od oka
sjever = glatko((7236 - Z) / 22.0)
prirodno = prirodno * (1 - sjever) + np.minimum(prirodno, o.H0) * sjever
pr = np.clip((vani - 3.2) / 3.0, 0, 1)                   # nisko ispod ljuske litice, pa uspon do ruba
H = np.where(vani <= 0, DNO, DNO + (np.maximum(prirodno, DNO) - DNO) * pr)
H = np.where(vani > 14, o.H0 + (H - o.H0) * glatko((60 - d_c) / 30.0), H)
# korito potoka: usječeno od oka do doline
dolina = DNO - np.clip(d_potok - 0, 0, None) * 0.0 - np.clip(np.hypot(X + 16105, Z - 7226), 0, None) * 0.02 + np.clip(d_potok - 5, 0, None) * 0.6
H = np.where((d_potok < 22) & ((vani > 2.0) == (Z < 7234)) | ((d_potok < 5) & unutra), np.minimum(H, dolina), H)
H = np.where((d_c < R_VODE + 2) & unutra, np.minimum(H, VODA - 3.0 * np.clip(1 - d_c / (R_VODE + 2), 0, 1) - 0.2), H)
H = np.where(d_potok < 2.5, H - 0.5, H)
o.H = H

# --- boje tla --------------------------------------------------------------------------------
col = o.osnovne_boje()
okolo = d_c < 130
n1 = o.sum_polje(okolo, 0.11) + 0.5 * o.sum_polje(okolo, 0.37, 3.0)
korito = (d_potok < 6) | (unutra & (d_c >= R_VODE - 1))
col[korito, :3] = (np.array((0.24, 0.21, 0.15)) + n1[..., None] * 0.09)[korito]
col[(vani > -1) & (vani < 5.5) & (d_potok > 6), :3] = (0.16, 0.15, 0.09)
col[(d_c < R_VODE) & unutra, :3] = (0.03, 0.16, 0.14)
o.teren(col)

# --- stijene: slojeviti zid s policama i potkopanim dnom ---------------------------------------
mat_stijena = kit.mat_atribut('Oko · stijena', 0.95)
linija = zgusni(ZID, 0.55)
NV = 52; verts, boje, police = [], [], []
cx = sum(p[0] for p in ZID) / len(ZID); cz = sum(p[1] for p in ZID) / len(ZID)
for ik, (x, z) in enumerate(linija):
    a = linija[max(ik - 5, 0)]; b = linija[min(ik + 5, len(linija) - 1)]
    nx_, nz_ = b[1] - a[1], -(b[0] - a[0]); L = math.hypot(nx_, nz_) or 1
    nx_ /= L; nz_ /= L
    if nx_ * (x - cx) + nz_ * (z - cz) < 0: nx_, nz_ = -nx_, -nz_          # normala prema stijeni
    e = float(glatko(min(ik, len(linija) - 1 - ik) / 22.0))               # krajevi uz otvor se spuštaju
    vrh = o.h_at(x + nx_ * 6.8, z + nz_ * 6.8) + o.ZR + 0.3
    dno = VODA - 2.5
    vrh = dno + max(vrh - dno, 2.0) * (0.15 + 0.85 * e)
    for iv in range(NV + 1):
        v = iv / NV; h = dno + (vrh - dno) * v
        sloj = h / 2.5 + 1.1 * noise.noise(Vector((x * 0.055, z * 0.055, 0))) + 0.55 * noise.noise(Vector((x * 0.02, z * 0.02, h * 0.21)))
        polica = 1.0 if sloj % 1.0 < 0.38 else 0.0                       # tvrđi sloj strši
        van = 5.4 * v ** 2.4 - 1.1 * polica + 1.5 * noise.noise(Vector((x * 0.12, z * 0.12, h * 0.1)))
        van += 0.8 * noise.noise(Vector((x * 0.4, z * 0.4, h * 0.3))) + 2.6 * max(0.0, 1 - v / 0.28) * e
        van += (2.6 * noise.noise(Vector((x * 0.075 + 5, z * 0.075, h * 0.03))) + 1.4 * max(0.0, noise.noise(Vector((x * 0.19, z * 0.19, h * 0.12 + 3))) - 0.15) * 3) * (1 - v * v)
        p = o.P(x + nx_ * van, z + nz_ * van, h)
        verts.append(p)
        c = mijesaj((0.16, 0.12, 0.07), (0.46, 0.36, 0.20), 0.5 + 1.2 * noise.noise(Vector((math.floor(sloj) * 1.7, x * 0.05, z * 0.05))))
        c = mijesaj(c, (0.34, 0.33, 0.29), (noise.noise(Vector((x * 0.1, z * 0.1, h * 0.12)) + Vector((9, 2, 4)))) * 2.0)
        if not polica: c = mijesaj(c, (0.06, 0.05, 0.035), 0.55)
        elif sloj % 1.0 > 0.24: c = mijesaj(c, (0.60, 0.52, 0.34), 0.45)
        c = mijesaj(c, (0.07, 0.16, 0.03), (noise.noise(Vector(p) * 0.16) - 0.18) * 3.0 + (v - 0.86) * 4.0)
        if v < 0.2: c = mijesaj(c, (0.025, 0.03, 0.02), 1 - v / 0.2)           # tamni potkapina uz vodu
        boje.append(c)
        if ik % 5 == 2 and iv % 6 == 3 and 0.35 < v < 0.95: police.append(o.P(x + nx_ * (van - 0.5), z + nz_ * (van - 0.5), h))
faces = [(i * (NV + 1) + iv, i * (NV + 1) + iv + 1, (i + 1) * (NV + 1) + iv + 1, (i + 1) * (NV + 1) + iv)
         for i in range(len(linija) - 1) for iv in range(NV)]
o.objekat_boje('Litica', verts, faces, boje, mat_stijena, 'Litica')

# --- voda: tirkizno oko, postepeno tamnije prema dubini uz južni zid --------------------------------
NR, NS = 14, 72
verts, boje = [o.P(CENTAR[0], CENTAR[1], VODA)], [(0.01, 0.18, 0.20)]
for ir in range(1, NR + 1):
    for i in range(NS):
        u = math.tau * i / NS
        rr = R_VODE * ir / NR * (1 + 0.09 * math.sin(3 * u + 1.0) + 0.06 * math.sin(7 * u) + 0.05 * math.sin(11 * u + 2))
        x, z = CENTAR[0] + rr * math.cos(u), CENTAR[1] + rr * math.sin(u)
        verts.append(o.P(x, z, VODA))
        dubina = 1 - math.hypot(x - CENTAR[0] - 3, z - CENTAR[1] - 5) / (R_VODE * 1.15) + 0.22 * noise.noise(Vector((x * 0.14, z * 0.14, 2)))
        c = mijesaj((0.07, 0.46, 0.37), (0.025, 0.33, 0.33), dubina * 2.4)
        c = mijesaj(c, (0.006, 0.11, 0.15), (dubina - 0.42) * 2.1)
        boje.append(mijesaj(c, (0.18, 0.40, 0.26), (ir / NR - 0.86) * 5))      # plićak uz obalu
faces = [(0, 1 + (i + 1) % NS, 1 + i)[::-1] for i in range(NS)]
for ir in range(NR - 1):
    a0, a1 = 1 + ir * NS, 1 + (ir + 1) * NS
    faces += [(a0 + i, a1 + i, a1 + (i + 1) % NS, a0 + (i + 1) % NS) for i in range(NS)]
mat_voda = kit.mat_atribut('Oko · voda', 0.08)
nt = mat_voda.node_tree; bsdf = nt.nodes.get('Principled BSDF')
nt.links.new(next(n for n in nt.nodes if n.type == 'ATTRIBUTE').outputs['Color'], bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value = 0.10
o.objekat_boje('Voda', verts, faces, boje, mat_voda, 'Voda')

# potok Jezernica: pri niskom vodostaju samo tanak mlaz među kamenjem
tok = kit.Mreza('Potok')
izlazni = [p for p in zgusni(potok, 2.0) if math.hypot(p[0] - CENTAR[0], p[1] - CENTAR[1]) > 34]
kit.traka(tok, [(x, -z, o.h_at(x, z)) for x, z in izlazni], 2.2, 0.2, (0.05, 0.24, 0.22), pratiteren=True)
tok.objekat(o.kolekcija('Voda'), kit.mat_atribut('Oko · potok', 0.12))

# --- gromade u koritu i uz rub vode ---------------------------------------------------------------
kamen = [kit.mat_boja('Oko · kamen %d' % i, c, 0.95) for i, c in enumerate([(0.20, 0.19, 0.15), (0.11, 0.11, 0.09), (0.32, 0.30, 0.23), (0.09, 0.13, 0.05)])]
gust = zgusni(potok, 1.0)
for _ in range(650):
    if R.random() < 0.55:
        x, z = gust[int(abs(R.gauss(0, 30))) % len(gust)]
        x += R.gauss(0, 3.2); z += R.gauss(0, 3.2); r = R.uniform(0.35, 1.5)
    else:
        u = R.uniform(0, math.tau); rr = R.uniform(R_VODE, R_VODE + 6)
        x, z = CENTAR[0] + rr * math.cos(u), CENTAR[1] + rr * math.sin(u); r = R.uniform(0.4, 1.8)
    if math.hypot(x - CENTAR[0], z - CENTAR[1]) < R_VODE - 0.5: continue
    i, j = o.indeks(x, z)
    if not unutra[i, j] and d_potok[i, j] > 6: continue
    o.grudva((x, -z, o.h_at(x, z) + r * 0.2), r, kamen[R.choice((0, 0, 1, 1, 2, 3))], 0.7, 0.45)

# --- posjetioci i tabla "Prašuma Bobija" na kraju staze -----------------------------------------
m = kit.Mreza('Detalji')
for x, z, boja in ((-16095.5, 7234.0, (0.55, 0.04, 0.03)), (-16097.5, 7232.5, (0.03, 0.09, 0.35)), (-16101.0, 7229.0, (0.75, 0.75, 0.72))):
    o.covjek(m, x, z, o.h_at(x, z) + o.ZR + 0.6, boja)
staza = next(c['t'] for c in o.pod['ceste'] if c['v'] == 'path' and any(abs(x + 16114) < 3 and abs(z - 7226) < 3 for x, z in c['t']))
tx, tz = -16133.0, 7196.0
for dx in (-1.4, 1.4): m.kutija(tx + dx, -tz, o.h_at(tx, tz), 0.3, 0.3, 3.4, 0.0, (0.22, 0.13, 0.05))
m.kutija(tx, -tz, o.h_at(tx, tz) + 2.4, 3.2, 0.25, 0.9, 0.0, (0.62, 0.58, 0.45))
m.kutija(tx, -tz, o.h_at(tx, tz) + 1.3, 3.8, 0.25, 0.9, 0.0, (0.62, 0.58, 0.45))

# --- kuće istočno (položaji sa satelitskog snimka) ------------------------------------------------
KUCE = [(-15817, 7146, 0.3), (-15804, 7169, 1.9), (-15785, 7142, 0.2), (-15739, 7139, 1.7), (-15722, 7148, 0.4), (-15718, 7214, 1.2), (-15739, 7247, 0.1)]
for n, (x, z, ang) in enumerate(KUCE):
    o.kuca(m, x, z, 9.0 if n % 2 else 11.0, 7.0, ang, 4.6, krov=[(0.50, 0.11, 0.06), (0.28, 0.12, 0.09), (0.22, 0.22, 0.23)][n % 3])
    o.zauzmi([(x, z)], 12.0)
m.objekat(o.kolekcija('Detalji'), kit.mat_atribut('Oko · detalji', 0.85))

# --- putevi i raslinje ----------------------------------------------------------------------------
o.putevi()
silaz = kit.Mreza('Silaz')
kit.traka(silaz, [(x, -z, o.h_at(x, z)) for x, z in zgusni([(-16114, 7226), (-16108, 7229), (-16101, 7231), (-16097, 7233)], 1.5)], 1.6, 0.3, (0.50, 0.42, 0.28), pratiteren=True)
silaz.objekat(o.kolekcija('Putevi'), kit.mat_atribut('Oko · silaz', 0.9))
o.zauzmi([(tx, tz)], 6.0)
o.zauzmi(zgusni(potok[:6], 3.0), 7.0)                      # čistina duž kamenog korita pred otvorom
o.zauzmi(zgusni(potok, 3.0), 3.0)


def uslov(x, z, i, j):
    if unutra[i, j] or d_c[i, j] < R_VODE + 4: return 0
    if -1 < vani[i, j] < 6.0: return 0                     # tu je ljuska litice
    if d_c[i, j] < 70 and Z[i, j] < 7232: return 0.6        # niže drveće ispred otvora, da ne zakloni oko
    return 1.0


o.suma(4.7, uslov)
for _ in range(900):                                       # gust podrast oko oka
    x = CENTAR[0] + R.uniform(-55, 55); z = CENTAR[1] + R.uniform(-55, 55)
    i, j = o.indeks(x, z)
    if o.zauzeto[i, j] or not uslov(x, z, i, j): continue
    o.sadi('grm', x, z, R.uniform(0.6, 1.3))
for p in police:                                           # grmlje po policama
    if noise.noise(Vector(p) * 0.11) > 0.12: o.sadi('grm', p[0], -p[1], R.uniform(0.35, 0.8), p[2] + o.ZR - 0.3)
o.zavrsi()
