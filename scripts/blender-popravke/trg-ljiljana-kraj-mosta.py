# Kraj Gradskog mosta (istok): asfalt, zebra i središnja linija leže tačno na ploči mosta,
# pa se preklapaju (z-fighting). Postavljamo ih malo iznad ploče mosta.
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = bpy.data
def bvh(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
most = [o for o in D.objects['Gradski most'].children_recursive if o.type == 'MESH']
MB = bvh(most)
def axis_y(x): return -(200 + (183 - 200) * (x + 138) / 85) if x < -53 else -181.5
def deck(x, y, zref):
    o = Vector((x, y, zref + 1.2))
    for _ in range(4):
        h = MB.ray_cast(o, Vector((0, 0, -1)))
        if not h[0]: return None
        if h[0].z < zref + 0.6: return h[0].z
        o = h[0] - Vector((0, 0, 0.01))
    return None
OFF = {'Kolovoz · glavni pravci': 0.03, 'Kolovoz · lokalne ulice': 0.03,
       'Isprekidana središnja linija': 0.05, 'Pješački prijelazi · zebra': 0.06}
for n, off in OFF.items():
    o = D.objects[n]; mw = o.matrix_world; inv = mw.inverted(); c = 0
    for v in o.data.vertices:
        p = mw @ v.co
        if -60 < p.x < -38 and abs(p.y - axis_y(p.x)) < 9:
            z = deck(p.x, p.y, p.z)
            if z is not None and abs(z + off - p.z) < 1.0:
                p.z = z + off; v.co = inv @ p; c += 1
    o.data.update(); print('kraj mosta', n, c)
bpy.ops.wm.save_mainfile(); print('SAVED')
