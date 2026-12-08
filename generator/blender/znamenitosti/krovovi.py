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

