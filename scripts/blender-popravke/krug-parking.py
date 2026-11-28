"""Parking along the loop mosque -> Mahala -> Plaza -> Hamzibegova, after Street View (Nov 2026).
- remove the recessed side bays on the loop (they do not exist)
- Hamzibegova north of the Plaza: parallel bays painted on the asphalt along the old market (west) side
- south facade of the Plaza: asphalt lot with a narrow white gravel strip along the wall
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = bpy.data; DOWN = Vector((0, 0, -1))
for n in ('Parking uz pijacu u Hamzibegovoj', 'Asfaltni parking uz južnu fasadu Plaze', 'Šljunak uz južnu fasadu Plaze'):
    o = D.objects.get(n)
    if o: me = o.data; D.objects.remove(o, do_unlink=True); D.meshes.remove(me)
def bvh_of(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world); me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
ROAD = bvh_of([D.objects['Kolovoz · lokalne ulice']])
UNDER = bvh_of([D.objects['Teren i ulice'], D.objects['Ulične oznake']])
def hz(B, x, y):
    h = B.ray_cast(Vector((x, y, 80)), DOWN); return h[0].z if h[0] else None
col = D.objects['Kolovoz · lokalne ulice'].users_collection[0]

# 1) recessed side bays on the loop
for n in ('Bočna parking mjesta', 'Iscrtane granice parkinga'):
    o = D.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
    faces = list(bm.faces); cl = []
    for f in faces:
        c = mw @ f.calc_center_median()
        for g in cl:
            if (g[0][1] - c).length < 9: g.append((f, c)); break
        else: cl.append([(f, c)])
    kill = []
    for g in cl:
        cx = sum(c.x for _, c in g) / len(g); cy = sum(c.y for _, c in g) / len(g)
        if -160 < cx < -25 and cy > -575: kill += [f for f, _ in g]
    bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES'); bm.to_mesh(o.data); bm.free(); print('REMOVED', n, len(set(kill)))

# 2) Hamzibegova: painted parallel bays along the west (market) edge
CL = [(-139.62, -354.06), (-134.99, -372.86), (-129.19, -392.06), (-126.59, -399.66), (-122.53, -406.75), (-103.17, -441.4)]
samples = []
for (ax, ay), (bx, by) in zip(CL, CL[1:]):
    a, b = Vector((ax, ay)), Vector((bx, by)); L = (b - a).length; d = (b - a) / L
    n = Vector((-d.y, d.x))
    if n.x > 0: n = -n                      # west side
    k = 0.0
    while k < L:
        p = a + d * k; t = 0.0
        while t < 8 and hz(ROAD, *(p + n * t)) is not None: t += 0.05
        samples.append((p + n * (t - 0.05), -n, d))  # edge point, inward normal, direction (south)
        k += 0.5
# keep between y -360 and -428 (old market wall), measure arc length
seg = [s for s in samples if -428 < s[0].y < -360]
pb = bmesh.new()
def quad(pts, z):
    pb.faces.new([pb.verts.new((p.x, p.y, z)) for p in pts])
def zat(p):
    r = hz(ROAD, p.x, p.y); return (r if r is not None else (hz(UNDER, p.x, p.y) or 2)) + 0.012
acc = [0.0]
for s0, s1 in zip(seg, seg[1:]): acc.append(acc[-1] + (s1[0] - s0[0]).length)
total = acc[-1]; bay = 5.5; nb = int(total // bay)
def at(dist):
    for i in range(len(acc) - 1):
        if acc[i] <= dist <= acc[i + 1]:
            t = (dist - acc[i]) / ((acc[i + 1] - acc[i]) or 1)
            e = seg[i][0].lerp(seg[i + 1][0], t); return e, seg[i][1], seg[i][2]
    return seg[-1]
start = (total - nb * bay) / 2
for i in range(nb + 1):
    e, n, d = at(start + i * bay); z = zat(e + n * 1)
    a = e + n * 0.15; b = e + n * 2.15
    quad([a - d * 0.05, a + d * 0.05, b + d * 0.05, b - d * 0.05], z)               # tick across the bay boundary
    quad([b - n * 0.05 - d * 0.35, b - n * 0.05 + d * 0.35, b + n * 0.05 + d * 0.35, b + n * 0.05 - d * 0.35], z)  # T head
pb.normal_update()
for f in pb.faces:
    if f.normal.z < 0: f.normal_flip()
me = D.meshes.new('Parking uz pijacu u Hamzibegovoj'); pb.to_mesh(me); pb.free(); me.materials.append(D.materials['Oznake · bijela prometna boja'])
o = D.objects.new(me.name, me); col.objects.link(o); print('HAMZIBEGOVA bays', nb, 'over', round(total, 1), 'm')

# 3) south facade of the Plaza: gravel strip + asphalt lot down to the road
for o in [o for o in D.objects if o.name.startswith('Bijeli šljunak kraj južne fasade')]:
    D.objects.remove(o, do_unlink=True)
Dp, C = Vector((-96.44, -544.8)), Vector((-63.12, -527.94))
u = (C - Dp).normalized(); out = Vector((u.y, -u.x))
if out.y > 0: out = -out
Dp, C = Dp - out * 8.0, C - out * 8.0   # the modelled south facade stands 8 m inside the OSM outline (market.ts: front = l/2 - 8)
L = (C - Dp).length; ab = bmesh.new(); gb = bmesh.new()
def zground(p):
    r = hz(ROAD, p.x, p.y); g = (hz(UNDER, p.x, p.y) or 1.3) + 0.02
    return g if r is None or r < g + 0.004 else r - 0.006
rows = []
k = -0.6
while k <= L + 5.6:
    base = Dp + u * k; t = 0.0
    while t < 25 and hz(ROAD, *(base + out * t)) is None: t += 0.1
    rows.append((base, min(t, 25) + 0.3)); k += 1.0
for (b0, t0), (b1, t1) in zip(rows, rows[1:]):
    for bm, w0a, w0b, w1a, w1b in ((gb, 0.0, 0.0, 1.2, 1.2), (ab, 1.2, 1.2, t0, t1)):
        q = [b0 + out * w0a, b1 + out * w0b, b1 + out * w1b, b0 + out * w1a]
        bm.faces.new([bm.verts.new((p.x, p.y, zground(p) + (0.03 if bm is gb else 0))) for p in q])
for name, bm, mat in (('Asfaltni parking uz južnu fasadu Plaze', ab, 'Asfalt · lokalne ulice'), ('Šljunak uz južnu fasadu Plaze', gb, 'Plaza · sitni bijeli kamen')):
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(D.materials[mat]); o = D.objects.new(name, me); col.objects.link(o)
print('SOUTH lot depth', [round(t, 1) for _, t in rows])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(); print('SAVED')
