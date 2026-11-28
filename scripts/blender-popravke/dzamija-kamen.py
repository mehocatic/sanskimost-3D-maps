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
