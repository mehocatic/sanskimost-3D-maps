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
T=bvh([D.objects['Teren i ulice']])
DOWN=Vector((0,0,-1))
def hz(B,p):
    h=B.ray_cast(Vector((p.x,p.y,60)),DOWN); return h[0].z if h[0] else None
A=Vector((-143.38,-451.96,0));B=Vector((-110.07,-435.12,0));C=Vector((-63.12,-527.94,0));Dp=Vector((-96.44,-544.8,0))
gravel=bmesh.new(); asph=bmesh.new()
for (p0,p1) in ((Dp,A),(B,C)):
    u=(p1-p0).normalized(); out=Vector((u.y,-u.x,0))
    mid=(p0+p1)/2
    if (mid+out*3-(A+C)/2).length<(mid-out*3-(A+C)/2).length: out=-out
    L=(p1-p0).length; n=int(L/2)+1
    rows=[]
    for k in range(n+1):
        s=L*k/n; base=p0+u*s
        t=0.0
        while t<15 and hz(R,base+out*t) is None: t+=0.1
        rows.append((base,min(t,15)+0.3))
    for k in range(n):
        (b0,t0),(b1,t1)=rows[k],rows[k+1]
        def V(bm,b,t):
            p=b+out*t; z=hz(T,p) or 1.3; r=hz(R,p)
            z=z+0.01 if r is None else min(z+0.01,r-0.01)
            return bm.verts.new((p.x,p.y,z))
        gravel.faces.new([V(gravel,b0,0),V(gravel,b1,0),V(gravel,b1,t1),V(gravel,b0,t0)])
        asph.faces.new([V(asph,b0,-4.15),V(asph,b1,-4.15),V(asph,b1,0),V(asph,b0,0)])
col=D.objects['Kolovoz · lokalne ulice'].users_collection[0]
for name,bm,mat in (('Šljunak uz fasade Plaze',gravel,'Plaza · sitni bijeli kamen'),('Asfalt prilaza garaži Plaze',asph,'Asfalt · lokalne ulice')):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:
        if f.normal.z<0: f.normal_flip()
    me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(D.materials[mat]); o=D.objects.new(name,me); col.objects.link(o)
bpy.ops.wm.save_mainfile(); print("SAVED")
