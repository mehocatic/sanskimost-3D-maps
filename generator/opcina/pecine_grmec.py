"""Detaljna ostrva manjih pećina (Kerkezova, Dvogrla, Čelić) i izvora Japre.

blender -b --python-exit-code 1 --python generator/opcina/pecine_grmec.py -- kerkezova|dvogrla|celic|japra-izvor
Položaji su iz OSM-a. Poznato iz izvora: Kerkezova pećina je na strani vrtače, ulaz oko 10 m od puta
(bs.wikipedia); Dvogrla se grana u dva smjera, pa ima dva otvora (reprezent.ba); Japra izvire ispod Grmeča.
Fotografije ulaza nisu nađene: oblik stijene i otvora, vrtača i vrelo su PROCJENA.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, glatko, mijesaj, udaljenost, zgusni
from zajedno import u_lokalno
import pecina as pe

IME = sys.argv[sys.argv.index('--') + 1]
o = Ostrvo(IME, 83)
R = o.R
# geografski položaj, smjer u koji stijena gleda (x istok, z jug), visina i širina stijene, otvori (u, pola, visina)
PODACI = {
    'kerkezova': ((44.74844, 16.40885), (1.0, -0.35), 9.0, 26.0, ((0.0, 2.6, 4.2),), 7.0),
    'dvogrla': ((44.64999, 16.59853), None, 11.0, 32.0, ((-6.0, 2.0, 4.6), (6.5, 1.8, 3.8)), 3.0),
    'celic': ((44.66088, 16.59271), None, 9.5, 24.0, ((0.0, 1.9, 3.4),), 3.0),
    'japra-izvor': ((44.77738, 16.40246), (-0.74, 0.67), 8.0, 28.0, ((0.0, 2.8, 2.2),), 0.0),
}
(LAT, LON), SMJER, VIS, SIR, OTVORI, VRTACA = PODACI[IME]
CX, CZ = u_lokalno(o.k, LAT, LON)
if SMJER is None:                                          # stijena gleda niz padinu
    i, j = o.indeks(CX, CZ)
    n = int(20 / o.S)
    gz = (o.H[i + n, j] - o.H[i - n, j]); gx = (o.H[i, j + n] - o.H[i, j - n])
    L_ = math.hypot(gx, gz) or 1.0
    SMJER = (-gx / L_, -gz / L_)
F = pe.Okvir(CX, CZ, *SMJER)
U = ((o.X - CX) * F.r[0] + (o.Z - CZ) * F.r[1])
D = -((o.X - CX) * F.f[0] + (o.Z - CZ) * F.f[1])
POD = float(o.H[o.indeks(*F.xz(0, -6))]) - VRTACA

# teren: ravno predvorje (kod Kerkezove dno vrtače), iza lica brijeg do vrha stijene
predvorje = glatko((1.5 - D) / 3.0) * glatko((SIR * 0.6 - np.abs(U)) / 8.0)
pad = np.clip(D + 16, 0, None)                               # prema van se dno blago diže na prirodni teren
cilj = POD + np.clip(-D - 8, 0, None) * (0.55 if VRTACA else 0.0)
tezina = predvorje * glatko((D + 28) / 14.0)
o.H = o.H * (1 - tezina) + np.minimum(o.H, cilj) * tezina
ploha = glatko((1.0 - D) / 2.0) * glatko((SIR / 2 - np.abs(U)) / 3.0) * glatko((D + 12) / 6.0)
o.H = o.H * (1 - ploha) + POD * ploha
iza = glatko((D - 1.0) / 4.0) * glatko((SIR * 0.75 - np.abs(U)) / 9.0) * glatko((34 - D) / 16.0)
o.H = o.H * (1 - iza) + np.maximum(o.H, POD + VIS - 0.4) * iza
# usjek tunela da teren ne zatvori otvor
for u, pola, vis in OTVORI:
    rupa = (np.abs(U - u) < pola + 1.2) & (D > -1.0) & (D < 13.0)
    o.H[rupa] = np.minimum(o.H[rupa], POD - 0.3)

col = o.osnovne_boje()
s = o.sum_polje((np.abs(U) < 40) & (np.abs(D) < 40), 0.18)
tlo = glatko((SIR * 0.55 - np.abs(U) + s * 9) / 7.0) * glatko((3 - D) / 3.0) * glatko((D + 15 + s * 9) / 8.0)    # zemlja mekih, nepravilnih rubova
pe.oboji(col, tlo, np.array((0.24, 0.20, 0.12)) + s[..., None] * 0.12)
if IME == 'japra-izvor':
    potok = zgusni([F.xz(0, 1)] + [(CX + a, CZ + b) for a, b in ((-12, 11), (-31, 28), (-58, 48), (-103, 66), (-137, 75))], 2.0)
    d_p = udaljenost(o.X, o.Z, potok)
    korito = glatko((6.0 - d_p) / 3.5) * glatko((2.0 - D) / 2.0)
    razina = np.minimum(o.H, POD) - 1.1
    o.H = o.H * (1 - korito) + razina * korito
    col[d_p < 7.0, :3] = (0.22, 0.22, 0.14)
    col[d_p < 4.0, :3] = (0.12, 0.17, 0.10)
o.teren(col)

# stijena s otvorima
police = []
granice = [-SIR / 2] + [(a[0] + b[0]) / 2 for a, b in zip(OTVORI[:-1], OTVORI[1:])] + [SIR / 2]
for k, (u, pola, vis) in enumerate(OTVORI):
    def vrh(w, u=u):
        rub = max(0.0, 1 - (abs(w) / (SIR / 2)) ** 3)
        return POD + 2.0 + (VIS - 2.0) * rub + 1.2 * noise.noise(Vector((w * 0.16, 5.0, 1.0)))

    def dubina(w, h):
        return 0.12 * (h - POD) + 0.02 * w * w * 0.2

    def sirina_otvora(h, pola=pola, vis=vis):
        t = min(max((h - POD) / vis, 0.0), 1.0)
        return pola * math.sqrt(max(0.0, 1 - t ** 2.2)) * (1 + 0.18 * noise.noise(Vector((h * 0.9, pola, 3.0))))

    police += pe.litica(o, F, POD, granice[k], granice[k + 1], vrh, dubina,
                        otvor=(sirina_otvora, lambda h, u=u: u + 0.12 * (h - POD), vis), tunel=11.0, kapa=15.0, ime='Stijena %d' % k)

pe.kamenje(o, [(*F.xz(R.uniform(-SIR / 2, SIR / 2), -R.uniform(0.3, 5.0)), POD) for _ in range(90)], 0.18, 0.9)
pe.kamenje(o, [(*F.xz(u + R.uniform(-pola, pola), R.uniform(-1.5, 1.0)), POD) for u, pola, _ in OTVORI for _ in range(10)], 0.12, 0.35)

if IME == 'japra-izvor':
    w = kit.Mreza('Vrelo')
    niz = [(x, z, o.h_at(x, z) + o.ZR + 0.55) for x, z in potok if o.u_okviru(x, z, 2)]
    for k in range(1, len(niz)):                             # voda samo teče nizvodno
        niz[k] = (niz[k][0], niz[k][1], min(niz[k][2], niz[k - 1][2]))
    kit.traka(w, [(x, -z, h - o.ZR) for x, z, h in niz], 4.6, 0.0, (0.04, 0.24, 0.22), pratiteren=False)
    jezerce = [F.xz(5.0 * math.cos(math.tau * i / 28), -3.5 + 4.2 * math.sin(math.tau * i / 28)) for i in range(28)]
    h_j = niz[0][2] + 0.03
    w.poly([(x, -z, h_j - o.ZR) for x, z in jezerce], (0.05, 0.28, 0.25))
    w.poly([(x, -z, h_j - o.ZR) for x, z in jezerce][::-1], (0.05, 0.28, 0.25))
    for x, z, h in niz[3::2]:
        for _ in range(3):
            w.kutija(x + R.uniform(-1.6, 1.6), -(z + R.uniform(-1.6, 1.6)), h - o.ZR + 0.02, R.uniform(0.3, 0.9), 0.12, 0.03, R.uniform(0, 3), (0.62, 0.74, 0.72))
    w.objekat(o.kolekcija('Voda'), pe.mat_vode(o, 'vrelo', 0.14))
    pe.kamenje(o, [(x + R.choice((-1, 1)) * R.uniform(2.0, 3.4), z + R.uniform(-2, 2), h - 0.3) for x, z, h in niz[::2]], 0.25, 0.8)
else:
    staza = None
    ceste = [p for c in o.pod['ceste'] for p in c['t'] if math.dist(p, (CX, CZ)) < 90]
    if ceste:                                                # utabana staza od puta do ulaza
        cilj_ = min(ceste, key=lambda p: math.dist(p, (CX, CZ)))
        staza = zgusni([tuple(cilj_), F.xz(2.0, -10.0), F.xz(OTVORI[0][0], -2.0)], 1.5)
        m = kit.Mreza('Staza')
        kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in staza], 1.4, 0.2, (0.46, 0.36, 0.22), pratiteren=True)
        m.objekat(o.kolekcija('Putevi'), kit.mat_atribut(IME + ' · staza', 0.95))
        o.zauzmi(staza, 1.5)
o.putevi()

# raslinje: gusta šuma, čist samo prostor pred otvorom
o.zauzeto |= (np.abs(U) < SIR / 2 + 1) & (D > -13) & (D < 7)
o.zauzmi([(x, z) for x, z in (potok if IME == 'japra-izvor' else []) if o.u_okviru(x, z, 1)], 4.0)


def uslov(x, z, i, j):
    d = D[i, j]; u = abs(U[i, j])
    if d < 0 and d > -48 and u < 22: return 0.0 if d > -26 else 0.5     # pogled na ulaz
    if o.C[i, j] != 10 and math.dist((x, z), (CX, CZ)) > 60: return 0.7
    return 0.55 if math.dist((x, z), (CX, CZ)) < 30 else 1.0


o.suma(3.9, uslov, cetinari=0.06)
for x, z, h, v in police:
    if R.random() < (0.75 if v >= 1 else 0.28): o.sadi('grm', x, z, R.uniform(0.45, 1.1), h - 0.4)
for _ in range(700):
    u = R.uniform(-30, 30); d = R.uniform(-45, 6)
    if abs(u) < SIR / 2 - 1 and -9 < d < 4: continue
    x, z = F.xz(u, d)
    i, j = o.indeks(x, z)
    if o.u_okviru(x, z, 4) and not (IME == 'japra-izvor' and d_p[i, j] < 4): o.sadi('grm', x, z, R.uniform(0.25, 0.8))
for u, pola, vis in OTVORI:
    pe.ocisti(o, F, u - pola - 1.0, u + pola + 1.0, -7.0, 9.0)
o.zavrsi()
log_az = math.degrees(math.atan2(SMJER[0], -SMJER[1])) % 360
print('STIJENA GLEDA', IME, round(log_az))
