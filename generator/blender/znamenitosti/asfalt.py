# Faza znamenitosti (generator), zadnji korak: sav kolovoz iste boje i hrapavosti, da se ne vidi gdje
# prestaje cesta, a počinje most ili gradska ulica iz Centar.blend (uključujući ploču Gradskog mosta).
import bpy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import log
import kit

D = bpy.data
ASFALT = kit.boja('asfalt'); KOLOVOZ_GM = (0.319, 0.323, 0.305)    # boja ploče Gradskog mosta u Centar.blend

def obojaj(m):
    b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
    if not b: return False
    for veza in list(b.inputs['Base Color'].links): m.node_tree.links.remove(veza)
    b.inputs['Base Color'].default_value = (*ASFALT, 1); b.inputs['Roughness'].default_value = 0.85
    m.diffuse_color = (*ASFALT, 1); return True

broj = sum(obojaj(m) for m in D.materials if m.name.startswith('Asfalt ·'))
most = D.objects.get('Gradski most')
for ob in (most.children_recursive if most else []):
    if ob.type != 'MESH': continue
    for m in ob.data.materials:
        b = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
        if b and all(abs(b.inputs['Base Color'].default_value[i] - KOLOVOZ_GM[i]) < 0.01 for i in range(3)):
            broj += obojaj(m)
log('izjednačeno materijala kolovoza', broj)
