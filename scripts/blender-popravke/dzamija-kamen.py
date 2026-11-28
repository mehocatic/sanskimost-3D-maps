import bpy, bmesh, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
random.seed(7)
D=bpy.data
# 1) remove tables and chairs under arcades, and the plain entrance slabs
removed=[]
for n in ("Kamene kocke oko džamije","Podloga kamenih kocki oko džamije"):
    if n in D.objects: me=D.objects[n].data; D.objects.remove(D.objects[n]); D.meshes.remove(me)
for o in list(D.objects):
    if o.name.startswith(('Stolovi pod arkadama','Stolice pod arkadama','Pločnik pred trgovinama i ulazom','Prilaz kapiji od trotoara','Kameni prag ulaza','Trotoar iza zaobljenog ugla')):
        removed.append(o.name); D.objects.remove(o,do_unlink=True)
print("REMOVED",removed)
POLY=[(-213,-280),(-180,-275),(-163,-271),(-157,-280),(-153,-300),(-149,-320),(-146,-336),(-152,-344),(-176,-346),(-183,-340),(-193,-320),(-203,-300)]
def inpoly(x,y,P=POLY):
    h=False
    for i in range(len(P)):
        (ax,ay),(bx,by)=P[i-1],P[i]
        if (ay>y)!=(by>y) and x<ax+(bx-ax)*(y-ay)/(by-ay): h=not h
