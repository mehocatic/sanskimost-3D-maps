import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; DOWN=Vector((0,0,-1))
def bvh_of(objs):
    bm=bmesh.new()
    for o in objs:
        t=bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world); me=D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
ROAD=bvh_of([D.objects['Kolovoz · lokalne ulice']]); UNDER=bvh_of([D.objects['Teren i ulice'],D.objects['Ulične oznake']])
def hz(B,x,y):
