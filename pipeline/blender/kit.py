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

