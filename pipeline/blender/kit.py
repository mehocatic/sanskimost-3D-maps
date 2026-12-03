"""Komplet dijelova za Blender scenu: materijali, paleta, trake (ceste), most, prototipovi
stabala i rasvjete, svjetlo. Stil: niskopoligonalno, ravne boje, kao karta Sarajeva."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
D = bpy.data
h_at = None   # postavlja scena.py

PALETA = {
    'asfalt': (0.27, 0.27, 0.28), 'trotoar': (0.70, 0.68, 0.64), 'staza': (0.80, 0.76, 0.66),
    'makadam': (0.66, 0.60, 0.48), 'oznaka': (0.93, 0.93, 0.90), 'beton': (0.74, 0.73, 0.70),
    'ograda': (0.80, 0.81, 0.82),
}
def boja(ime): return PALETA[ime]

def mat_atribut(ime, rough=0.8):
    """materijal koji boju uzima iz atributa 'Boja' (jedan materijal za mnogo boja)"""
    m = D.materials.get(ime) or D.materials.new(ime); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Boja'
    nt.links.new(at.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    return m

def mat_boja(ime, rgb, rough=0.8, metal=0.0, emit=0.0):
    m = D.materials.get(ime) or D.materials.new(ime); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1); return m

def mat_voda():
    return mat_boja('Voda · Sana', (0.24, 0.50, 0.52), 0.08)

class Mreza:
    """skuplja poligone s bojom po poligonu; na kraju jedan objekat"""
    def __init__(s, ime): s.ime = ime; s.v = []; s.f = []; s.c = []
    def poly(s, pts, rgb):
        i = len(s.v); s.v.extend(pts); s.f.append(tuple(range(i, i + len(pts)))); s.c.append(rgb)
    def kutija(s, cx, cy, z0, sx, sy, h, ang, rgb, dno=True):
        ca, sa = math.cos(ang), math.sin(ang)
        def p(u, v, z): return (cx + u * ca - v * sa, cy + u * sa + v * ca, z)
        u, v = sx / 2, sy / 2
        b = [p(-u, -v, z0), p(u, -v, z0), p(u, v, z0), p(-u, v, z0)]
        t = [p(-u, -v, z0 + h), p(u, -v, z0 + h), p(u, v, z0 + h), p(-u, v, z0 + h)]
        s.poly(t, rgb)
        for i in range(4): s.poly([b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i]], rgb)
        if dno: s.poly(b[::-1], rgb)
    def objekat(s, kol, mat):
        if not s.f: return None
        me = D.meshes.new(s.ime); me.from_pydata(s.v, [], s.f); me.update()
        ca = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'CORNER')
        cols = []
        for p, rgb in zip(me.polygons, s.c): cols.extend([(*rgb, 1.0)] * p.loop_total)
        ca.data.foreach_set('color', [x for c in cols for x in c])
        me.materials.append(mat)
        o = D.objects.new(s.ime, me); kol.objects.link(o); return o

def _normale(pts):
    n = []
    for i in range(len(pts)):
        a = Vector(pts[max(0, i - 1)][:2]); b = Vector(pts[min(len(pts) - 1, i + 1)][:2])
        d = (b - a); d = d.normalized() if d.length > 1e-6 else Vector((1, 0))
        nn = Vector((-d.y, d.x))
        if 0 < i < len(pts) - 1:   # ugao: mitre, ograničen
            d1 = (Vector(pts[i][:2]) - Vector(pts[i - 1][:2])).normalized()
            n1 = Vector((-d1.y, d1.x)); dot = max(0.45, nn.dot(n1)); nn = nn / dot
        n.append(nn)
    return n

