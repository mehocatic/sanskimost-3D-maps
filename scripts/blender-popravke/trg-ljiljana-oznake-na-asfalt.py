# Poslije spuštanja terena oko Trga Ljiljana zebre i središnje linije su mjestimično ispod
# asfalta (kolovoz ima rijetka tjemena, oznake gusta). Svako tjeme oznake u izmijenjenoj zoni
# postavljamo na površinu kolovoza + mali odmak.
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = bpy.data
def bvh(names):
    bm = bmesh.new()
    for n in names:
        o = D.objects[n]; t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
R = bvh(['Kolovoz · glavni pravci', 'Kolovoz · lokalne ulice'])
X0, X1, Y0, Y1 = -132, 132, -306, -60          # jezgra + prelaz iz trg-ljiljana-teren.py
for n, off in (('Pješački prijelazi · zebra', 0.025), ('Isprekidana središnja linija', 0.02)):
    o = D.objects[n]; mw = o.matrix_world; inv = mw.inverted(); c = 0
    for v in o.data.vertices:
        p = mw @ v.co
        if not (X0 < p.x < X1 and Y0 < p.y < Y1): continue
        if p.x < -53 and -215 < p.y < -175: continue   # most: oznake već leže na ploči mosta
        h = R.ray_cast(Vector((p.x, p.y, p.z + 0.6)), Vector((0, 0, -1)), 1.4)
        if h[0] is not None:
            z = h[0].z + off
            if abs(z - p.z) > 0.003:
                p.z = z; v.co = inv @ p; c += 1
    o.data.update(); print('oznake', n, c)
bpy.ops.wm.save_mainfile(); print('SAVED')
