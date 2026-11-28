"""Raskrsnica istočno od džamije (Hamzibegova) prema satelitskom snimku.
Prethodni poligon asfalta je išao do x -129 i prekrivao južni dio kuće sjeverno od raskrsnice
i zapadni dio kuće uz južni krak. Ovdje asfalt prati ravnu istočnu ivicu od sjevernog kraka
do južnog kraka, a ivičnjak i trotoar idu uz tu ivicu i ne ulaze u tlocrte kuća.
"""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = bpy.data; DOWN = Vector((0, 0, -1))


def bvh_of(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)


ROAD = bvh_of([D.objects['Kolovoz · lokalne ulice']])
UNDER = bvh_of([D.objects['Teren i ulice'], D.objects['Ulične oznake']])
# kuće uz raskrsnicu: sjeverna (Mesh_120-124), istočna (Mesh_125-128) i uz južni krak (Mesh_133-136)
HOUSES = bvh_of([D.objects['Mesh_%d' % i] for i in (120, 121, 123, 124, 125, 126, 127, 128, 133, 134, 135, 136)])


def hz(B, x, y):
    h = B.ray_cast(Vector((x, y, 80)), DOWN); return h[0].z if h[0] else None


def in_house(x, y):
    return any(hz(HOUSES, x + dx, y + dy) is not None for dx, dy in ((0, 0), (.15, 0), (-.15, 0), (0, .15), (0, -.15)))


def inpoly(x, y, P):
    h = False
    for i in range(len(P)):
        (ax, ay), (bx, by) = P[i - 1], P[i]
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay): h = not h
    return h


# nova istočna ivica kolovoza, od sjevera prema jugu
EDGE = [(-143.5, -320.0), (-143.4, -322.0), (-142.85, -326.0), (-142.7, -329.5), (-141.7, -335.5),
        (-140.4, -341.0), (-139.2, -346.0), (-138.25, -350.0), (-137.15, -353.0), (-136.7, -354.5)]
# povratak unutar postojećeg kolovoza (oko 1 m od njegove istočne ivice)
BACK = [(-138.0, -354.5), (-139.5, -350.5), (-141.0, -347.0), (-144.5, -344.0), (-147.6, -341.0),
        (-146.0, -338.0), (-144.8, -335.0), (-143.9, -332.0), (-143.7, -329.0), (-143.9, -326.0),
        (-144.6, -322.0), (-144.6, -320.0)]
JP = EDGE + BACK

# trotoar: 1,6 m od ivice prema istoku, produžen do trotoara u južnom kraku (y -355)
EV = [Vector(p) for p in EDGE] + [Vector((-136.4, -355.6))]
OUT = []
for i, p in enumerate(EV):
    a, b = EV[max(i - 1, 0)], EV[min(i + 1, len(EV) - 1)]
    d = (b - a).normalized(); n = Vector((-d.y, d.x))
    if n.x < 0: n = -n
    OUT.append(p + n * 1.6)
WP = [tuple(p) for p in EV] + [tuple(p) for p in reversed(OUT)]


def zat(x, y):
    u = max(hz(UNDER, x + dx, y + dy) or -99 for dx, dy in ((0, 0), (.25, 0), (-.25, 0), (0, .25), (0, -.25))) + 0.015
    r = hz(ROAD, x, y)
    if r is not None:
        return min(u, r - 0.006) if r > u - 0.03 else u
    # izvan starog kolovoza: nastavi nivo kolovoza s padom 3 % (teren ovdje pada prema Sani i do 15 %,
    # pa bi asfalt po terenu napravio stepenik od 6-12 cm na staroj ivici)
    s = 0.1
    while s < 10:
        r = hz(ROAD, x - s, y)
        if r is not None:
            r2 = hz(ROAD, x - s - 0.6, y)          # nastavi poprečni nagib kolovoza (2-10 %)
            g = min(0.10, max(0.02, ((r2 - r) / 0.6) if r2 is not None else 0.03))
            return max(u, r - g * s)
        s += 0.1
    return u


def edge_point(x, y):
    p = Vector((x, y)); best = None
    for a, b in zip(EV, EV[1:]):
        ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); q = a + ab * t
        if best is None or (q - p).length < (best - p).length: best = q
    return best


def zwalk(x, y):
    e = edge_point(x, y)
    return max((hz(UNDER, x, y) or -99) + 0.11, zat(e.x, e.y) + 0.12 - 0.04 * (Vector((x, y)) - e).length)


def skirt(bm):
    """Vanjski rub trotoara spušten do terena, da se ne vidi kroz pod gdje teren pada."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    for ed in [e for e in bm.edges if e.is_boundary]:
        a, b = ed.verts
        lo = [bm.verts.new((v.co.x, v.co.y, (hz(UNDER, v.co.x, v.co.y) or v.co.z - 0.3) - 0.05)) for v in (a, b)]
        if a.co.z - lo[0].co.z > 0.02 or b.co.z - lo[1].co.z > 0.02:
            bm.faces.new([a, b, lo[1], lo[0]])


def grid_fill(bm, P, zf, x0, x1, y0, y1, S, keep=lambda x, y: True):
    gx = x0
    while gx < x1:
        gy = y0
        while gy < y1:
            q = [Vector((gx, gy)), Vector((gx + S, gy)), Vector((gx + S, gy + S)), Vector((gx, gy + S))]
            c = (q[0] + q[2]) / 2
            ins = [inpoly(p.x, p.y, P) for p in q]
            if any(ins) and keep(c.x, c.y):
                out = []
                for k in range(4):
                    a, cc = q[k], q[(k + 1) % 4]
                    if ins[k]: out.append(a)
                    if ins[k] != ins[(k + 1) % 4]:
                        lo, hi = (a, cc) if ins[k] else (cc, a)
                        for _ in range(10):
                            m = (lo + hi) / 2
                            if inpoly(m.x, m.y, P): lo = m
                            else: hi = m
                        out.append(lo)
                if len(out) >= 3: bm.faces.new([bm.verts.new((p.x, p.y, zf(p.x, p.y))) for p in out])
            gy += S
        gx += S


def finish(bm, me):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    bm.to_mesh(me); bm.free()


# 1) asfalt
o = D.objects['Asfalt raskrsnice kod džamije']; bm = bmesh.new()
grid_fill(bm, JP, zat, -148.0, -136.0, -355.0, -319.5, 0.5)
finish(bm, o.data); print('ASFALT', len(o.data.polygons))

# 2) trotoar uz kuće, bez tlocrta kuća i bez novog asfalta
o = D.objects['Trotoar uz kuće kod raskrsnice']; bm = bmesh.new()
grid_fill(bm, WP, zwalk, -144.0, -133.5, -356.0, -319.5, 0.25,
          keep=lambda x, y: not in_house(x, y) and not inpoly(x, y, JP))
skirt(bm)
finish(bm, o.data); print('TROTOAR', len(o.data.polygons))

# 3) ivičnjak 0,18 m uz novu ivicu
o = D.objects['Ivičnjak raskrsnice kod džamije']; bm = bmesh.new()
for i in range(len(EV) - 1):
    a, b = EV[i], EV[i + 1]
    if a.y > -322.0: continue                      # sjeverno od y -322 već postoji trotoar
    d = (b - a).normalized(); n = Vector((-d.y, d.x))
    if n.x < 0: n = -n
    ring = [a, b, b + n * 0.18, a + n * 0.18]
    top = [bm.verts.new((p.x, p.y, zwalk(p.x, p.y) + 0.01)) for p in ring]
    bot = [bm.verts.new((p.x, p.y, zat(p.x, p.y) - 0.04)) for p in ring]
    bm.faces.new(top)
    for k in range(4):
        bm.faces.new([bot[k], bot[(k + 1) % 4], top[(k + 1) % 4], top[k]])
finish(bm, o.data); print('IVIČNJAK', len(o.data.polygons))

# 4) stari ivičnjaci i trotoari koji su ostali unutar novog asfalta (zaobljeni ugao starog kolovoza)
for n in ('Trotoari uz ulicu', 'Betonski ivičnjaci', 'Zaobljeni ivičnjaci kod džamije'):
    ob = D.objects[n]; bm = bmesh.new(); bm.from_mesh(ob.data); mw = ob.matrix_world
    kill = []
    for f in bm.faces:
        c = mw @ f.calc_center_median()
        if c.y < -322.5 and inpoly(c.x, c.y, JP): kill.append(f)
        elif -136.0 < c.x < -133.4 and -354.9 < c.y < -349.0: kill.append(f)   # zaostali komad u travi kod kuće
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(ob.data); bm.free(); print('OČIŠĆENO', n, len(kill))

# provjera: nijedno lice asfalta ne smije biti u tlocrtu kuće
me = D.objects['Asfalt raskrsnice kod džamije'].data
bad = sum(1 for p in me.polygons if in_house(*p.center.xy))
print('ASFALT U KUĆAMA', bad)
bpy.ops.wm.save_mainfile(); print('SAVED')
