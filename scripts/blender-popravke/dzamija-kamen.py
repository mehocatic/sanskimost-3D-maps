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
    return h
X0,X1,Y0,Y1=-216,-140,-350,-266
def touches(o):
    if o.type!='MESH' or not o.data.polygons: return False
    cs=[o.matrix_world@Vector(c) for c in o.bound_box]
    return not (max(c.x for c in cs)<X0 or min(c.x for c in cs)>X1 or max(c.y for c in cs)<Y0 or min(c.y for c in cs)>Y1)
def under(o,names):
    p=o.parent
    while p:
        if p.name in names: return True
        p=p.parent
    return False
def bvh_of(objs):
    bm=bmesh.new()
    for o in objs:
        t=bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me=D.meshes.new('_tmp'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
objs=[o for o in D.objects if touches(o)]
road=[o for o in objs if o.name.startswith(('Kolovoz','Asfalt do','Pješački prijelazi'))]
terr=[D.objects['Teren i ulice']]
yard=[D.objects['Kamena podloga dvorišta']]
skip_prefix=('Teren','Kolovoz','Asfalt','Pješački','Ulične oznake','Isprekidana','Trotoari uz ulicu','Betonski ivičnjaci','Zaobljeni','Kamene kocke','Kamena podloga','Iscrtane','Bočna parking','Strelice','Sana','Natkriveni pod','Cvijeće','Ulične žardinjere')
cover=[o for o in objs if not o.name.startswith(skip_prefix) and not under(o,{'Vegetacija','Rasvjeta'})]
print("SETS",len(road),len(cover))
RB,TB,YB,CB=bvh_of(road),bvh_of(terr),bvh_of(yard),bvh_of(cover)
DOWN=Vector((0,0,-1))
def tz(x,y):
    h=TB.ray_cast(Vector((x,y,80)),DOWN); return h[0].z if h[0] else 3.7
def excluded(x,y):
    if not inpoly(x,y): return True
    if RB.ray_cast(Vector((x,y,80)),DOWN)[0]: return True
    if YB.ray_cast(Vector((x,y,80)),DOWN)[0]: return True
    return False
def covered(x,y):
    h=CB.ray_cast(Vector((x,y,80)),DOWN)
    return bool(h[0]) and h[0].z>tz(x,y)+2.5
# grid aligned with courtyard pavers
O=Vector((-187.635,-314.849)); U=Vector((0.843,0.537)).normalized(); V=Vector((-U.y,U.x))
PU,PV,TU,TV=0.49,0.345,0.472,0.328
def world(i,j,a,b): # a,b local offsets within cell
    off=0.5*PU if j%2 else 0
    return O+U*(i*PU+off+a)+V*(j*PV+b)
# index range covering bbox
corners=[Vector((X0,Y0)),Vector((X1,Y0)),Vector((X0,Y1)),Vector((X1,Y1))]
us=[(c-O).dot(U) for c in corners]; vs=[(c-O).dot(V) for c in corners]
I0,I1=int(min(us)/PU)-2,int(max(us)/PU)+2; J0,J1=int(min(vs)/PV)-2,int(max(vs)/PV)+2
cov={}
cells=[]
for j in range(J0,J1):
    for i in range(I0,I1):
        c=world(i,j,PU/2,PV/2)
        if not (X0<c.x<X1 and Y0<c.y<Y1) or not inpoly(c.x,c.y): continue
        cov[(i,j)]=covered(c.x,c.y); cells.append((i,j))
def deep(i,j,r=10):
    for dj in range(-r,r+1):
        for di in range(-r-1,r+2):
            if not cov.get((i+di,j+dj),True): return False
    return True
def clip(poly):
    out=[]
    n=len(poly)
    for k in range(n):
        a,b=poly[k],poly[(k+1)%n]
        ea,eb=excluded(a.x,a.y),excluded(b.x,b.y)
        if not ea: out.append(a)
        if ea!=eb:
            lo,hi=(a,b) if not ea else (b,a)
            for _ in range(12):
                m=(lo+hi)/2
                if excluded(m.x,m.y): hi=m
                else: lo=m
            out.append(lo)
    return out
tiles=[];bases=[]
for (i,j) in cells:
    if cov[(i,j)] and deep(i,j): continue
    g=(PU-TU)/2; h=(PV-TV)/2
    t=[world(i,j,g,h),world(i,j,PU-g,h),world(i,j,PU-g,PV-h),world(i,j,g,PV-h)]
    b=[world(i,j,0,0),world(i,j,PU,0),world(i,j,PU,PV),world(i,j,0,PV)]
    t=clip(t); b=clip(b)
    if len(t)>=3: tiles.append(t)
    if len(b)>=3: bases.append(b)
print("TILES",len(tiles),"BASES",len(bases),"CELLS",len(cells))
def build(name,polys,mats,top,bottom,sides):
    me=D.meshes.new(name); bm=bmesh.new()
    for p in polys:
        zs=[tz(v.x,v.y) for v in p]
        tv=[bm.verts.new((v.x,v.y,z+top)) for v,z in zip(p,zs)]
        f=bm.faces.new(tv); mi=random.randrange(len(mats)); f.material_index=mi
        if sides:
            bv=[bm.verts.new((v.x,v.y,z+bottom)) for v,z in zip(p,zs)]
            n=len(p)
            for k in range(n):
                s=bm.faces.new((bv[k],bv[(k+1)%n],tv[(k+1)%n],tv[k])); s.material_index=mi
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(D.materials[m])
    for p in me.polygons: p.use_smooth=False
    ob=D.objects.new(name,me)
    col=D.objects['Kamene kocke dvorišta'].users_collection[0]; col.objects.link(ob)
    return ob
build('Kamene kocke oko džamije',tiles,['Džamija · dvorišne kocke %d'%k for k in range(6)],0.16,0.10,True)
build('Podloga kamenih kocki oko džamije',bases,['Džamija · podloga između kocaka'],0.10,0,False)
# 3) drop generic sidewalk faces that now sit under the new paving
for name in ('Trotoari uz ulicu',):
    o=D.objects[name]; bm=bmesh.new(); bm.from_mesh(o.data); mw=o.matrix_world
    kill=[f for f in bm.faces if (lambda c:inpoly(c.x,c.y) and not RB.ray_cast(Vector((c.x,c.y,80)),DOWN)[0])(mw@f.calc_center_median())]
    bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data); bm.free(); print("SIDEWALK FACES REMOVED",len(kill))
bpy.ops.wm.save_mainfile()
print("SAVED")
