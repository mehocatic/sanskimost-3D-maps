"""Detaljna ostrva dviju seoskih škola: područna škola Usorci i osnovna škola "Josif Pančić".

blender -b --python-exit-code 1 --python generator/opcina/skole.py -- usorci|pancic
Tlocrt škole je iz OSM-a, igralište prema satelitskom snimku. Fotografije pročelja nisu nađene:
visina, boje, prozori, ulaz, ograda i jarbol su PROCJENA.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, kit, mijesaj
import pecina as pe
import selo

IME = sys.argv[sys.argv.index('--') + 1]
o = Ostrvo(IME, 53)
CX, CZ = (o.xs[0] + o.xs[-1]) / 2, (o.zs[0] + o.zs[-1]) / 2


def rel(*p):
    return [(CX + a, CZ + b) for a, b in p]


PODACI = {
    'usorci': dict(zgrada=rel((6, -2), (-13, 5), (-14, 4), (-22, 7), (-26, -3), (2, -13)),
                   igraliste=rel((-8, 6), (10, 3), (21, 46), (2, 50)), pijesak=rel((24, 19), (38, 14), (42, 71), (27, 73)),
                   ulaz=(0.35, 1.0)),
    'pancic': dict(zgrada=rel((2, 9), (-1, 1), (1, 1), (-1, -6), (11, -10), (13, -3), (17, -4), (20, 4)),
                   igraliste=rel((-62, 55), (-38, 60), (-46, 92), (-70, 85)), pijesak=None,
                   ulaz=(-0.3, -1.0)),
}[IME]

zx, zz, du, dv, ang = selo.pravougaonik(PODACI['zgrada'])
TLO = selo.ravnaj(o, zx, zz, du * 0.8, du * 0.8 + 14)
igr = PODACI['igraliste']
ix, iz = sum(p[0] for p in igr) / 4, sum(p[1] for p in igr) / 4
HI = selo.ravnaj(o, ix, iz, 24, 38)
import voda_ostrva; voda_ostrva.izdubi_rijeke(o)                       # 16.12.2026.: korito Sane uz ostrvo prije terena
o.teren(o.osnovne_boje())
import voda_ostrva; voda_ostrva.rijeke_ostrog(o)                   # 16.12.2026.: Sana uz ostrvo (do sada samo boja terena), isti izgled kao oštri sloj

# --- zgrada škole -------------------------------------------------------------------------------------
m = kit.Mreza('Škola')
ca, sa = math.cos(ang), math.sin(ang)
fx, fz = PODACI['ulaz']
# strana prema ulazu: +v ili -v u koordinatama zgrade
lice = 1 if (-sa * fx - ca * fz) > 0 else -1


def tacka(u, v, h):
    return (zx + u * ca - v * sa, -zz + u * sa + v * ca, h - o.ZR)


ZID, SOKL, STOLARIJA, STAKLO, KROV = (0.86, 0.80, 0.62), (0.42, 0.36, 0.30), (0.88, 0.88, 0.86), (0.05, 0.09, 0.13), (0.40, 0.11, 0.06)
H, VIS, SLJEME = TLO + 0.1, 4.4, 3.0
m.kutija(zx, -zz, H - o.ZR - 0.4, du + 0.2, dv + 0.2, 1.0, ang, SOKL)
m.kutija(zx, -zz, H - o.ZR + 0.6, du, dv, VIS - 0.6, ang, ZID, dno=False)
# četverovodni krov
pu, pv, s = du / 2 + 0.6, dv / 2 + 0.6, max(du / 2 - dv / 2, 1.0)
a, b, c, d = tacka(-pu, -pv, H + VIS), tacka(pu, -pv, H + VIS), tacka(pu, pv, H + VIS), tacka(-pu, pv, H + VIS)
l, r = tacka(-s, 0, H + VIS + SLJEME), tacka(s, 0, H + VIS + SLJEME)
m.poly([a, b, r, l], KROV); m.poly([c, d, l, r], mijesaj(KROV, (0, 0, 0), 0.12))
m.poly([b, c, r], mijesaj(KROV, (0, 0, 0), 0.06)); m.poly([d, a, l], mijesaj(KROV, (0, 0, 0), 0.06))
for e in (-s * 0.6, s * 0.6):
    m.kutija(*tacka(e, 0, 0)[:2], H - o.ZR + VIS + SLJEME - 0.9, 0.6, 0.6, 1.6, ang, (0.55, 0.22, 0.14))


def prozor(u, v, duzina_u, debljina_v, h):
    m.kutija(*tacka(u, v, 0)[:2], H - o.ZR + h - 0.1, duzina_u + 0.2, debljina_v, 1.9, ang, STOLARIJA)
    m.kutija(*tacka(u, v, 0)[:2], H - o.ZR + h, duzina_u, debljina_v + 0.04, 1.7, ang, STAKLO)
    m.kutija(*tacka(u, v, 0)[:2], H - o.ZR + h, 0.08, debljina_v + 0.08, 1.7, ang, STOLARIJA)


for strana in (-1, 1):
    for u in np.arange(-du / 2 + 2.0, du / 2 - 1.2, 2.7):
        if strana == lice and abs(u) < 2.4: continue
        prozor(u, strana * dv / 2, 1.7, 0.12, 1.5)
for kraj in (-du / 2, du / 2):
    for v in (-dv / 4, dv / 4):
        m.kutija(*tacka(kraj, v, 0)[:2], H - o.ZR + 1.5, 0.12, 1.5, 1.7, ang, STAKLO)
# ulaz s nadstrešnicom i stepenicom
m.kutija(*tacka(0, lice * dv / 2, 0)[:2], H - o.ZR + 0.3, 2.2, 0.2, 2.6, ang, (0.24, 0.12, 0.07))
m.kutija(*tacka(0, lice * (dv / 2 + 1.1), 0)[:2], H - o.ZR + 3.0, 4.0, 2.2, 0.18, ang, STOLARIJA)
for e in (-1.8, 1.8):
    m.kutija(*tacka(e, lice * (dv / 2 + 2.0), 0)[:2], H - o.ZR, 0.18, 0.18, 3.0, ang, STOLARIJA)
for k in range(3):
    m.kutija(*tacka(0, lice * (dv / 2 + 0.7 + 0.4 * k), 0)[:2], H - o.ZR - 0.1, 3.4, 0.8, 0.42 - 0.13 * k, ang, (0.55, 0.54, 0.50))
jx, jy, _ = tacka(du / 2 - 2, lice * (dv / 2 + 6), 0)
selo.zastava(o, m, jx, -jy, o.h_at(jx, -jy) + o.ZR)

# --- dvorište, igralište --------------------------------------------------------------------------------
dv_ = [tacka(u, lice * v, 0)[:2] for u, v in ((-du / 2 - 2, dv / 2 + 0.5), (du / 2 + 2, dv / 2 + 0.5), (du / 2 + 2, dv / 2 + 9), (-du / 2 - 2, dv / 2 + 9))]
DVORISTE = [(x, -y) for x, y in dv_]
pe.plato(o, m, DVORISTE, (0.50, 0.48, 0.43), 0.12, 10)
pe.plato(o, m, igr, (0.24, 0.25, 0.27), 0.12, 24)
if PODACI['pijesak']: pe.plato(o, m, PODACI['pijesak'], (0.52, 0.40, 0.24), 0.10, 24)


def crta(p, q, sirina=0.14):
    kit.traka(m, [(x, -z, o.h_at(x, z)) for x, z in (p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q)], sirina, 0.17, (0.85, 0.85, 0.82), pratiteren=False)


def uv(u, v):
    """tačka igrališta: u po kraćoj strani 0..1, v po dužoj 0..1"""
    a_ = [igr[0][i] + (igr[1][i] - igr[0][i]) * u for i in (0, 1)]
    b_ = [igr[3][i] + (igr[2][i] - igr[3][i]) * u for i in (0, 1)]
    return tuple(a_[i] + (b_[i] - a_[i]) * v for i in (0, 1))


for p, q in (((0.05, 0.04), (0.95, 0.04)), ((0.95, 0.04), (0.95, 0.96)), ((0.95, 0.96), (0.05, 0.96)), ((0.05, 0.96), (0.05, 0.04)), ((0.05, 0.5), (0.95, 0.5))):
    crta(uv(*p), uv(*q))
for v in (0.04, 0.96):
    for u in (0.38, 0.62):
        x, z = uv(u, v); m.kutija(x, -z, o.h_at(x, z), 0.12, 0.12, 2.1, 0.0, STOLARIJA)
    greda_a, greda_b = uv(0.38, v), uv(0.62, v)
    pe.greda(m, (greda_a[0], -greda_a[1], o.h_at(*greda_a) + 2.0), (greda_b[0], -greda_b[1], o.h_at(*greda_b) + 2.0), 0.12, 0.12, STOLARIJA)
m.objekat(o.kolekcija('Škola'), kit.mat_atribut(o.ime + ' · škola', 0.8))

o.putevi()
selo.kuce(o, [(zx, zz, du * 0.75)])
slobodno = [DVORISTE, igr] + ([PODACI['pijesak']] if PODACI['pijesak'] else [])
o.zauzmi([(zx + a, zz + b) for a in range(-12, 13, 2) for b in range(-12, 13, 2)], 1.5)
selo.zelenilo(o, slobodno)
o.zavrsi()
