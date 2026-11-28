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
    h=B.ray_cast(Vector((x,y,80)),DOWN); return h[0].z if h[0] else None
JP=[(-142.8,-322.0),(-129.0,-322.0),(-130.4,-333.0),(-136.0,-350.5),(-136.6,-353.8),(-139.6,-352.0),(-146.5,-341.0)]
def inpoly(x,y,P):
    h=False
    for i in range(len(P)):
        (ax,ay),(bx,by)=P[i-1],P[i]
        if (ay>y)!=(by>y) and x<ax+(bx-ax)*(y-ay)/(by-ay): h=not h
    return h
o=D.objects['Asfalt raskrsnice kod džamije']; me=o.data
bm=bmesh.new()
S=0.5
def zat(x,y):
    u=max(hz(UNDER,x+dx,y+dy) or -99 for dx,dy in ((0,0),(.25,0),(-.25,0),(0,.25),(0,-.25)))+0.015
    r=hz(ROAD,x,y)
    return min(u, r-0.006) if r is not None and r>u-0.03 else max(u, (r or -99)+0.0)
gx=-147.0
while gx<-128:
    gy=-355.0
    while gy<-321:
        q=[Vector((gx,gy)),Vector((gx+S,gy)),Vector((gx+S,gy+S)),Vector((gx,gy+S))]
        ins=[inpoly(p.x,p.y,JP) for p in q]
        if any(ins):
            out=[]
            for k in range(4):
                a,c=q[k],q[(k+1)%4]
                if ins[k]: out.append(a)
                if ins[k]!=ins[(k+1)%4]:
                    lo,hi=(a,c) if ins[k] else (c,a)
                    for _ in range(10):
                        m=(lo+hi)/2
                        if inpoly(m.x,m.y,JP): lo=m
                        else: hi=m
                    out.append(lo)
            if len(out)>=3: bm.faces.new([bm.verts.new((p.x,p.y,zat(p.x,p.y))) for p in out])
        gy+=S
    gx+=S
bm.normal_update()
for f in bm.faces:
    if f.normal.z<0: f.normal_flip()
bm.to_mesh(me); bm.free(); print("JUNCTION faces",len(me.polygons))
bpy.ops.wm.save_mainfile(); print("SAVED")
