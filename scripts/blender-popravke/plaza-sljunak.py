import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
for n in ('Šljunak uz fasade Plaze','Asfalt prilaza garaži Plaze'):
    if n in D.objects: me=D.objects[n].data; D.objects.remove(D.objects[n]); D.meshes.remove(me)
def bvh(objs):
    bm=bmesh.new()
    for o in objs:
        t=bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world); me=D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
R=bvh([D.objects['Kolovoz · lokalne ulice'],D.objects['Parking traka na kolovozu uz Plazu']])
