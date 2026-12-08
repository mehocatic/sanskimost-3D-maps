"""Zajednički dijelovi ručno modeliranih seoskih škola: pročelja, prozori, dvovodni krov i natpis.

Zgrada je pravougaonik: sredina (x, z), dužina du, širina dv i ugao u stepenima duže ose prema istoku
(pozitivan u smjeru juga). Strane: 'sjever', 'jug', 'istok', 'zapad' u osama same zgrade.
"""
import math
import bpy
from ostrvo import kit

BIJELO_OKVIR = (0.80, 0.80, 0.78)
STAKLO = (0.05, 0.09, 0.13)


class Zgrada:
    def __init__(s, o, m, x, z, du, dv, ugao, tlo=None):
        s.o, s.m, s.x, s.z, s.du, s.dv = o, m, x, z, du, dv
        a = math.radians(ugao)
        s.u = (math.cos(a), math.sin(a)); s.v = (-math.sin(a), math.cos(a))
        s.tlo = o.h_at(x, z) if tlo is None else tlo

    def tacka(s, u, v, h):
        """(u uz dužinu, v prema jugu, visina nad tlom) -> Blender tačka"""
        return (s.x + s.u[0] * u + s.v[0] * v, -(s.z + s.u[1] * u + s.v[1] * v), s.tlo + h)

    def poly(s, tacke, boja):
        p = [s.tacka(*t) for t in tacke]
        s.m.poly(p, boja); s.m.poly(p[::-1], boja)

    def kutija(s, u, v, h, du, dv, vis, boja):
        c = s.tacka(u, v, h)
        s.m.kutija(c[0], c[1], c[2], du, dv, vis, math.atan2(-s.u[1], s.u[0]), boja)

    def strana(s, ime):
        """vraća (dužina, ploha, blok); s ide slijeva nadesno gledano izvana"""
        hu, hv = s.du / 2, s.dv / 2
        L, o_, d, n = {'jug': (s.du, (-hu, hv), (1, 0), (0, 1)), 'sjever': (s.du, (hu, -hv), (-1, 0), (0, -1)),
                       'istok': (s.dv, (hu, hv), (0, -1), (1, 0)), 'zapad': (s.dv, (-hu, -hv), (0, 1), (-1, 0))}[ime]

        def uv(t, van): return (o_[0] + d[0] * t + n[0] * van, o_[1] + d[1] * t + n[1] * van)

        def ploha(t0, t1, h0, h1, boja, van=0.0):
            a, b = uv(t0, van), uv(t1, van)
            s.poly([(*a, h0), (*b, h0), (*b, h1), (*a, h1)], boja)

        def blok(t, h, sir, dub, vis, boja, van=0.0):
            c = uv(t, van + dub / 2)
            du_, dv_ = (sir, dub) if d[0] else (dub, sir)
            s.kutija(c[0], c[1], h, du_, dv_, vis, boja)
        return L, ploha, blok


def prozor(ploha, t, h, sir, vis, polja=2, okvir=BIJELO_OKVIR, van=0.0):
    ploha(t - sir / 2 - 0.12, t + sir / 2 + 0.12, h - 0.12, h + vis + 0.12, okvir, van + 0.05)
    ploha(t - sir / 2, t + sir / 2, h, h + vis, STAKLO, van + 0.1)
    for i in range(1, polja):
        a = t - sir / 2 + sir * i / polja
        ploha(a - 0.05, a + 0.05, h, h + vis, okvir, van + 0.13)
    ploha(t - sir / 2, t + sir / 2, h + vis * 0.7, h + vis * 0.7 + 0.07, okvir, van + 0.13)


def krov(z, h_sjever, h_jug, h_sljeme, sljeme_v, boja, rub, zid, pre=0.6, zabati=True):
    """dvovodni krov po dužoj osi; sljeme_v je položaj sljemena (od -dv/2 do dv/2)"""
    hu, hv = z.du / 2 + pre, z.dv / 2
    ps = h_sljeme - h_sjever; pj = h_sljeme - h_jug
    hs = h_sjever - ps * pre / (sljeme_v + hv); hj = h_jug - pj * pre / (hv - sljeme_v)
    z.poly([(-hu, -hv - pre, hs), (hu, -hv - pre, hs), (hu, sljeme_v, h_sljeme), (-hu, sljeme_v, h_sljeme)], boja)
    z.poly([(-hu, sljeme_v, h_sljeme), (hu, sljeme_v, h_sljeme), (hu, hv + pre, hj), (-hu, hv + pre, hj)],
           tuple(c * 0.9 for c in boja))
    for v, h in ((-hv - pre, hs), (hv + pre, hj)):
        z.poly([(-hu, v, h - 0.25), (hu, v, h - 0.25), (hu, v, h), (-hu, v, h)], rub)
    if zabati:
        for u in (-z.du / 2, z.du / 2):
            z.poly([(u, -hv, h_sjever), (u, sljeme_v, h_sljeme - 0.05), (u, hv, h_jug)], zid)


def natpis(kolekcija, z, strana, t, h, redovi, visina, boja=(0.02, 0.02, 0.03)):
    """natpis na pročelju; redovi = [(tekst, množilac veličine)]"""
    L, _, _ = z.strana(strana)
    hu, hv = z.du / 2, z.dv / 2
    o_, d, n = {'jug': ((-hu, hv), (1, 0), (0, 1)), 'sjever': ((hu, -hv), (-1, 0), (0, -1)),
                'istok': ((hu, hv), (0, -1), (1, 0)), 'zapad': ((-hu, -hv), (0, 1), (-1, 0))}[strana]
    p = (o_[0] + d[0] * t + n[0] * 0.15, o_[1] + d[1] * t + n[1] * 0.15)
    nx = z.u[0] * n[0] + z.v[0] * n[1]; nz = z.u[1] * n[0] + z.v[1] * n[1]
    for tekst, mnozilac in redovi:
        c = bpy.data.curves.new(tekst, 'FONT'); c.body = tekst; c.size = visina * mnozilac
        c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.04; c.offset = visina * mnozilac * 0.025
        ob = bpy.data.objects.new(tekst, c); kolekcija.objects.link(ob)
        ob.location = z.tacka(p[0], p[1], h)
        ob.rotation_euler = (math.pi / 2, 0, math.atan2(nx, nz))
        c.materials.append(kit.mat_boja('Natpis škole', boja, 0.6, 0, 0))
        h -= visina * mnozilac * 1.25
