import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
for n in ('Šljunak uz fasade Plaze','Asfalt prilaza garaži Plaze'):
    if n in D.objects: me=D.objects[n].data; D.objects.remove(D.objects[n]); D.meshes.remove(me)
def bvh(objs):
    bm=bmesh.new()
