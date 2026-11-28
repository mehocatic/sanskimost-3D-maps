"""Continuous sidewalk on the east side of Hamzibegova where the removed side bays left gaps."""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; DOWN=Vector((0,0,-1))
n='Trotoar istočno u Hamzibegovoj'
if n in D.objects: me=D.objects[n].data; D.objects.remove(D.objects[n]); D.meshes.remove(me)
def bvh_of(objs):
    bm=bmesh.new()
    for o in objs:
        t=bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world); me=D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
ROAD=bvh_of([D.objects['Kolovoz · lokalne ulice']]); UNDER=bvh_of([D.objects['Teren i ulice'],D.objects['Ulične oznake']]); WALK=bvh_of([D.objects['Trotoari uz ulicu']])
def hz(B,p):
    h=B.ray_cast(Vector((p.x,p.y,80)),DOWN); return h[0].z if h[0] else None
SEGS=[[(-139.62,-354.06),(-134.99,-372.86),(-129.19,-392.06),(-126.59,-399.66),(-122.53,-406.75),(-103.17,-441.4)],
      [(-49.76,-536.39),(-28.82,-606.39)]]
YR=[(-436,-356),(-578,-540)]
bm=bmesh.new(); rows=[]
for seg,(y0,y1) in zip(SEGS,YR):
    run=[]
    for (ax,ay),(bx,by) in zip(seg,seg[1:]):
        a,b=Vector((ax,ay)),Vector((bx,by)); L=(b-a).length; d=(b-a)/L; nrm=Vector((-d.y,d.x))
        if nrm.x<0: nrm=-nrm
        k=0.0
        while k<L:
            p=a+d*k
            if y0<p.y<y1:
                t=0.0
                while t<8 and hz(ROAD,p+nrm*t) is not None: t+=0.05
                e=p+nrm*(t-0.1)
                zs=[hz(WALK,e+nrm*s) for s in (0.5,0.9,1.3)]; zs=[z for z in zs if z is not None]
                z=max(zs) if zs else (hz(UNDER,e+nrm*0.8) or 1.5)+0.12
                run.append((e,nrm,z))
            k+=1.0
    rows.append(run)
for run in rows:
    for (e0,n0,z0),(e1,n1,z1) in zip(run,run[1:]):
        q=[(e0,z0),(e1,z1),(e1+n1*1.6,z1),(e0+n0*1.6,z0)]
        top=[bm.verts.new((p.x,p.y,z+0.003)) for p,z in q]; bot=[bm.verts.new((p.x,p.y,z-0.2)) for p,z in q]
        bm.faces.new(top); bm.faces.new((bot[0],bot[1],top[1],top[0]))
bm.normal_update()
for f in bm.faces:
    if f.normal.z<-0.5: f.normal_flip()
me=D.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(D.materials['Kamen · neutralne ploče'])
o=D.objects.new(n,me); D.objects['Kolovoz · lokalne ulice'].users_collection[0].objects.link(o)
print("WALK rows",[len(r) for r in rows]); bpy.ops.wm.save_mainfile(); print("SAVED")
# remove the old, set-back sidewalk pieces that sat behind the removed bays
quads=[]
for run in rows:
    for (e0,n0,_),(e1,n1,_) in zip(run,run[1:]):
        quads.append([(e0+n0*0.2).xy,(e1+n1*0.2).xy,(e1+n1*5.5).xy,(e0+n0*5.5).xy])
def inq(p,q):
    h=False
    for i in range(4):
        (ax,ay),(bx,by)=q[i-1],q[i]
        if (ay>p.y)!=(by>p.y) and p.x<ax+(bx-ax)*(p.y-ay)/(by-ay): h=not h
    return h
o=D.objects['Trotoari uz ulicu']; bmw=bmesh.new(); bmw.from_mesh(o.data); mw=o.matrix_world
kill=[f for f in bmw.faces if (lambda c: any(inq(c,q) for q in quads))((mw@f.calc_center_median()).xy)]
bmesh.ops.delete(bmw,geom=kill,context='FACES'); bmw.to_mesh(o.data); bmw.free(); print("OLD WALK removed",len(kill))
bpy.ops.wm.save_mainfile(); print("SAVED2")
