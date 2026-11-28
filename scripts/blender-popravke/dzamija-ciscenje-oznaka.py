import bpy, bmesh
POLY=[(-213,-280),(-180,-275),(-163,-271),(-157,-280),(-153,-300),(-149,-320),(-146,-336),(-152,-344),(-176,-346),(-183,-340),(-193,-320),(-203,-300)]
def inpoly(x,y,P=POLY):
    h=False
    for i in range(len(P)):
        (ax,ay),(bx,by)=P[i-1],P[i]
        if (ay>y)!=(by>y) and x<ax+(bx-ax)*(y-ay)/(by-ay): h=not h
    return h
for n in ('Bočna parking mjesta','Iscrtane granice parkinga'):
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); mw=o.matrix_world
    kill=[f for f in bm.faces if inpoly(*(mw@f.calc_center_median()).xy)]
    bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data); bm.free(); print("CLEAN",n,len(kill))
bpy.ops.wm.save_mainfile(); print("SAVED")
