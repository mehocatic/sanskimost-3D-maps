import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
POLY=[(-213,-280),(-180,-275),(-163,-271),(-157,-280),(-153,-300),(-149,-320),(-146,-336),(-152,-344),(-176,-346),(-183,-340),(-193,-320),(-203,-300)]
def inpoly(x,y,P=POLY):
    h=False
    for i in range(len(P)):
        (ax,ay),(bx,by)=P[i-1],P[i]
        if (ay>y)!=(by>y) and x<ax+(bx-ax)*(y-ay)/(by-ay): h=not h
    return h
r=bpy.data.objects['Kolovoz · lokalne ulice']; bm=bmesh.new(); bm.from_mesh(r.data); bm.transform(r.matrix_world); R=BVHTree.FromBMesh(bm)
def near_road(c):
