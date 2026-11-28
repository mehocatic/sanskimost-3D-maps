import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; DOWN=Vector((0,0,-1))
def bvh_of(objs):
    bm=bmesh.new()
    for o in objs:
