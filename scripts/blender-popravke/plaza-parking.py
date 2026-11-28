import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
for n in ('Parking traka na kolovozu uz Plazu','Oznake parkinga na kolovozu uz Plazu','Ivičnjak uz šljunak Plaze'):
    if n in D.objects: me=D.objects[n].data; D.objects.remove(D.objects[n]); D.meshes.remove(me)
def bvh(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return BVHTree.FromBMesh(bm)
P=D.objects.get('Asfalt uličnog parkinga uz Plazu')
if P is None:
    src=r'C:/Users/Administrator/OneDrive - Faculty of Information Technologies/Documents/ChatGPT/3D mapa Sanskog Mosta/blender/Centar.blend'
    with D.libraries.load(src,link=False) as (fr,to): to.objects=['Asfalt uličnog parkinga uz Plazu']
    P=to.objects[0]
mw=P.matrix_world
vs=[mw@v.co for v in P.data.vertices]
R=bvh(D.objects['Kolovoz · lokalne ulice'])
DOWN=Vector((0,0,-1))
def roadz(p):
    h=R.ray_cast(Vector((p.x,p.y,60)),DOWN); return h[0].z if h[0] else None
col=D.objects['Kolovoz · lokalne ulice'].users_collection[0]
lane=bmesh.new(); paint=bmesh.new(); curb=bmesh.new()
def quad(bm,pts):
    return bm.faces.new([bm.verts.new(p) for p in pts])
def box(bm,a,b,u,n,w,z0,z1):
    # strip from point a to b (2D along), width w centred, heights at endpoints
    out=[]
    for p,zz in ((a,z0),(b,z1)):
        out.append((p+n*w/2,zz)); out.append((p-n*w/2,zz))
    return out
SIDES={'W':(lambda v:v.x<-100,115),'E':(lambda v:v.x>=-100,119)}
for side,(sel,ang) in SIDES.items():
    pts=[v for v in vs if sel(v)]
    u=Vector((math.cos(math.radians(ang)),math.sin(math.radians(ang)),0)); n=Vector((-u.y,u.x,0))
    c=sum(pts,Vector())/len(pts); c.z=0
    al=sorted((p-c).dot(u) for p in pts); ac=[(p-c).dot(n) for p in pts]
    a0,a1=min(ac),max(ac)
    # orient so that +n points to the road
    probe=c+n*(a1+1.0)
    if roadz(probe) is None: n=-n; a0,a1=-a1,-a0
    # split along-range into segments by gaps
    segs=[[al[0],al[0]]]
    for s in al[1:]:
        if s-segs[-1][1]>3: segs.append([s,s])
        else: segs[-1][1]=s
    print("SIDE",side,"segs",[(round(a,1),round(b,1)) for a,b in segs],"across",round(a0,2),round(a1,2))
    def P2(s,t): return c+u*s+n*t
    def zat(s,t):
        z=roadz(P2(s,a1+0.8))
        if z is None: z=roadz(P2(s,a1+1.5))
        return (z if z is not None else 1.3)
    for s0,s1 in segs:
        L=s1-s0; steps=max(1,int(L/2.0))
        # asphalt lane, slightly under the road surface and tucked under it
        for k in range(steps):
            sa=s0+L*k/steps; sb=s0+L*(k+1)/steps
            za,zb=zat(sa,0)-0.004,zat(sb,0)-0.004
            pa,pb=P2(sa,a0),P2(sb,a0); qa,qb=P2(sa,a1+0.35),P2(sb,a1+0.35)
            quad(lane,[(pa.x,pa.y,za),(pb.x,pb.y,zb),(qb.x,qb.y,zb),(qa.x,qa.y,za)])
        # kerb between gravel and the lane
        for k in range(steps):
            sa=s0+L*k/steps; sb=s0+L*(k+1)/steps
            za,zb=zat(sa,0),zat(sb,0)
            q=[P2(sa,a0-0.06),P2(sb,a0-0.06),P2(sb,a0+0.12),P2(sa,a0+0.12)]
            zz=[za,zb,zb,za]
            top=[curb.verts.new((p.x,p.y,z+0.12)) for p,z in zip(q,zz)]; bot=[curb.verts.new((p.x,p.y,z-0.02)) for p,z in zip(q,zz)]
            curb.faces.new(top)
            for i in range(4): curb.faces.new((bot[i],bot[(i+1)%4],top[(i+1)%4],top[i]))
        # bay ticks every 5.5 m and dashed lane edge
        lane_in=a0+0.12; lane_out=min(a1,lane_in+2.2)
        nb=max(1,round((L-0.5)/5.5)); bay=(L-0.5)/nb
        for i in range(nb+1):
            s=s0+0.25+i*bay; z=zat(s,0)+0.012
            p=[P2(s-0.06,lane_in),P2(s+0.06,lane_in),P2(s+0.06,lane_out),P2(s-0.06,lane_out)]
            quad(paint,[(q.x,q.y,z) for q in p])
        s=s0+0.25
        while s<s1-0.25:
            e=min(s+1.0,s1-0.25); z0,z1=zat(s,0)+0.012,zat(e,0)+0.012
            p=[P2(s,lane_out-0.06),P2(e,lane_out-0.06),P2(e,lane_out+0.06),P2(s,lane_out+0.06)]
            quad(paint,[(p[0].x,p[0].y,z0),(p[1].x,p[1].y,z1),(p[2].x,p[2].y,z1),(p[3].x,p[3].y,z0)])
            s+=2.0
        # disabled bay pictogram on Mahala: northern bay of the southern segment, next to the green entrance
        if side=='W' and s0<0<s1 or (side=='W' and s0==segs[0][0] and len(segs)==1):
            sc=s1-0.25-bay*0.5; tc=(lane_in+lane_out)/2; z=zat(sc,0)+0.013
            def ring(cs,ct,r,w,seg=20):
                for k in range(seg):
                    a=2*math.pi*k/seg; b=2*math.pi*(k+1)/seg
                    pts=[P2(cs+ (r-w)*math.cos(a),ct+(r-w)*math.sin(a)),P2(cs+r*math.cos(a),ct+r*math.sin(a)),P2(cs+r*math.cos(b),ct+r*math.sin(b)),P2(cs+(r-w)*math.cos(b),ct+(r-w)*math.sin(b))]
                    quad(paint,[(q.x,q.y,z) for q in pts])
            def bar(sa,ta,sb,tb,w=0.1):
                d=Vector((sb-sa,tb-ta)); d.normalize(); o=Vector((-d.y,d.x))*w/2
                pts=[P2(sa+o.x,ta+o.y),P2(sb+o.x,tb+o.y),P2(sb-o.x,tb-o.y),P2(sa-o.x,ta-o.y)]
                quad(paint,[(q.x,q.y,z) for q in pts])
            ring(sc-0.15,tc-0.15,0.42,0.09)          # wheel
            bar(sc-0.05,tc+0.55,sc-0.05,tc-0.05)      # back
            bar(sc-0.05,tc-0.05,sc+0.45,tc-0.05)      # seat
            bar(sc+0.45,tc-0.05,sc+0.5,tc-0.55)       # leg
            ring(sc-0.05,tc+0.78,0.13,0.13,10)        # head
def obj(name,bm,mat):
    me=D.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:
        if f.normal.z<0 and abs(f.normal.z)>0.9: f.normal_flip()
    bm.to_mesh(me); bm.free(); me.materials.append(D.materials[mat])
    o=D.objects.new(name,me); col.objects.link(o); return o
obj('Parking traka na kolovozu uz Plazu',lane,'Asfalt · lokalne ulice')
obj('Oznake parkinga na kolovozu uz Plazu',paint,'Oznake · bijela prometna boja')
obj('Ivičnjak uz šljunak Plaze',curb,'Trotoar · ivičnjak')
for n in ('Asfalt uličnog parkinga uz Plazu','Bijele linije parkinga uz Plazu'):
    o=D.objects.get(n)
    if o: D.objects.remove(o,do_unlink=True); print("REMOVED",n)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(); print("SAVED")
