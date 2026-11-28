import bpy, bmesh, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
random.seed(7)
D=bpy.data
# 1) remove tables and chairs under arcades, and the plain entrance slabs
removed=[]
for n in ("Kamene kocke oko džamije","Podloga kamenih kocki oko džamije"):
