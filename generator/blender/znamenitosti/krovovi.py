# Pomoćni dijelovi za module znamenitosti: kosi krov nad pravougaonikom i prozori na pročelju.
import math
from mathutils import Vector
from dijelovi import B

def krov_nad(m, sredina, kut, duz, sir, z, vis, rgb, zabat=None, pre=0.5):
    """krov nad pravougaonikom: sredina (x, z), kut duže ose u stepenima (od istoka prema sjeveru),
    duz x sir u metrima. Bez 'zabat' je četverovodni, inače na dvije vode sa zabatima te boje."""
    c = B(sredina); t = math.radians(kut)
    u = Vector((math.cos(t), math.sin(t))); v = Vector((-u.y, u.x))
    a, b = duz / 2 + (pre if zabat is None else 0.15), sir / 2 + pre
    uvl = min(b, a) if zabat is None else 0.0
    def T(s, w, h): p = c + u * s + v * w; return (p.x, p.y, z + h)
    s0, s1 = T(-a + uvl, 0, vis), T(a - uvl, 0, vis)
    m.poly([T(-a, -b, 0), T(a, -b, 0), s1, s0], rgb)
    m.poly([T(a, b, 0), T(-a, b, 0), s0, s1], rgb)
    if zabat is None:
        m.poly([T(a, -b, 0), T(a, b, 0), s1], rgb)
        m.poly([T(-a, b, 0), T(-a, -b, 0), s0], rgb)
    else:
        e = duz / 2
        m.poly([T(e, -sir / 2, 0), T(e, sir / 2, 0), T(e, 0, vis - 0.12)], zabat)
        m.poly([T(-e, sir / 2, 0), T(-e, -sir / 2, 0), T(-e, 0, vis - 0.12)], zabat)
    m.poly([T(-a, b, -0.02), T(a, b, -0.02), T(a, -b, -0.02), T(-a, -b, -0.02)], rgb)

def prozori(ploha, od, do, razmak, sir, za, zb, okvir, staklo, van=0.0):
    """niz prozora s okvirom i srednjom prečkom između od i do (metri duž stranice)"""
    br = int((do - od) // razmak)
    for j in range(br):
        s = od + (do - od) * (j + 0.5) / br
        ploha(s - sir / 2 - 0.1, s + sir / 2 + 0.1, za - 0.1, zb + 0.1, okvir, van + 0.05)
        ploha(s - sir / 2, s + sir / 2, za, zb, staklo, van + 0.08)
        ploha(s - 0.035, s + 0.035, za, zb, okvir, van + 0.1)

def luk(m, tacka, s, sir, za, zp, rgb, van):
    """lučni otvor na pročelju: prav do visine zp, iznad polukrug (tacka je iz lice())"""
    r = sir / 2
    pts = [tacka(s - r, za, van), tacka(s + r, za, van)]
    pts += [tacka(s + r * math.cos(i * math.pi / 8), zp + r * math.sin(i * math.pi / 8), van) for i in range(9)]
    m.poly(pts, rgb)

def klupa(m, p, kut, z, drvo, noga):
    """klupa s naslonom, duža strana u smjeru kuta (radijani)"""
    u = Vector((math.cos(kut), math.sin(kut))); v = Vector((-u.y, u.x))
    m.kutija(p.x, p.y, z + 0.42, 2.0, 0.55, 0.1, kut, drvo)
    q = p + v * 0.28; m.kutija(q.x, q.y, z + 0.55, 2.0, 0.1, 0.5, kut, drvo)
    for st in (-0.8, 0.8):
        q = p + u * st; m.kutija(q.x, q.y, z, 0.12, 0.5, 0.45, kut, noga)
