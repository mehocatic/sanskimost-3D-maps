"""Second pass on Hamzibegova džamija surroundings (run in background Blender on the new .blend).
- fence on the west and south sides moved outward (polyline keeps >=1.7 m sidewalk to the road)
- grass between fence and mosque, three old Bosnian nišani between the minarets
- sidewalk outside the fence in smaller, slightly darker pavers
- arcade floors as square tiles
- courtyard pavers regenerated around these zones
- junction south-east of the mosque: grass wedge becomes asphalt up to the houses
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
random.seed(11)
D = bpy.data
DOWN = Vector((0, 0, -1))

def drop(name):
    o = D.objects.get(name)
    if o:
        me = o.data; D.objects.remove(o, do_unlink=True)
        if me and me.users == 0: D.meshes.remove(me)
for n in ('Kamene kocke oko džamije', 'Podloga kamenih kocki oko džamije', 'Sitne kocke trotoara oko džamije',
          'Podloga sitnih kocki trotoara', 'Pločice pod arkadama', 'Trava uz džamiju', 'Ograda džamije',
          'Stari nišani', 'Asfalt raskrsnice kod džamije', 'Ivičnjak raskrsnice kod džamije', 'Trotoar uz kuće kod raskrsnice'):
    drop(n)

E = D.objects['Hamzibegova džamija']; M = E.matrix_world.copy(); Mi = M.inverted(); R3 = M.to_3x3()
def W(x, z, y=0.0): return M @ Vector((x, -z, y))
def L(p):
    q = Mi @ p; return q.x, -q.y, q.z

def bvh_of(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
ROAD = bvh_of([D.objects['Kolovoz · lokalne ulice']] + [o for o in D.objects if o.name.startswith('Asfalt do')])
TERR = bvh_of([D.objects['Teren i ulice']])
YARD = bvh_of([D.objects['Kamena podloga dvorišta']])
ARC_OBJS = [o for o in D.objects if o.name.startswith('Natkriveni pod arkada')]
ARC = bvh_of(ARC_OBJS)
def hit(B, x, y): return B.ray_cast(Vector((x, y, 80)), DOWN)[0]
def tz(x, y):
    h = hit(TERR, x, y); return h.z if h else 3.7
def is_road(x, y): return hit(ROAD, x, y) is not None

# ---------------- fence polyline ----------------
EDGE, SOUTH, XEND = -13.66, 16.38, 12.56
GATE = (-22.78, -19.98)
def road_dist(x0, z0, dx, dz, lim=20):
    t = 0.0
    while t < lim:
        p = W(x0 + dx * t, z0 + dz * t)
        if is_road(p.x, p.y): return t
        t += 0.1
    return lim
def smooth(v):
    return [ (v[max(i-1,0)] + v[i] + v[min(i+1,len(v)-1)]) / 3 for i in range(len(v)) ]
zs = [-32 + 1.5 * i for i in range(int((SOUTH + 32) / 1.5) + 1)] + [SOUTH]
offW = smooth([max(0.0, min(2.6, road_dist(EDGE, z, -1, 0) - 1.7)) for z in zs])
gz = (GATE[0] + GATE[1]) / 2
offG = min(o for z, o in zip(zs, offW) if abs(z - gz) < 2.5)
offW = [offG if GATE[0] - 1.6 < z < GATE[1] + 1.6 else o for z, o in zip(zs, offW)]
def xW(z):
    z = min(max(z, zs[0]), zs[-1])
    for i in range(len(zs) - 1):
        if zs[i] <= z <= zs[i + 1]:
            t = (z - zs[i]) / (zs[i + 1] - zs[i] or 1); return EDGE - (offW[i] + t * (offW[i + 1] - offW[i]))
    return EDGE - offW[-1]
xw_end = xW(SOUTH)
xs = [xw_end + i * 1.5 for i in range(int((XEND - xw_end) / 1.5) + 1)] + [XEND]
offS = smooth([max(0.0, min(4.0, road_dist(x, SOUTH, 0, 1) - 1.7)) for x in xs])
def zS(x):
    x = min(max(x, xs[0]), xs[-1])
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i] or 1); return SOUTH + offS[i] + t * (offS[i + 1] - offS[i])
    return SOUTH + offS[-1]
kk = max(i for i, o in enumerate(offS) if o >= 2.5)
xs, offS = xs[:kk + 1], offS[:kk + 1]
XRET = xs[-1]
corner = (xw_end, zS(xw_end))
print('FENCE offG %.2f  offW %s  offS %s' % (offG, [round(o, 1) for o in offW], [round(o, 1) for o in offS]))
west_a = [(xW(z), z) for z in zs if z <= GATE[0]] + [(xW(GATE[0]), GATE[0])]
west_b = [(xW(GATE[1]), GATE[1])] + [(xW(z), z) for z in zs if z > GATE[1] and z < SOUTH] + [corner]
south = [corner] + [(x, zS(x)) for x in xs[1:]] + [(XRET, 14.6)]

# ---------------- remove old fence, shift the gate ----------------
def tri_filter(objname, test_del, test_move, delta):
    o = D.objects[objname]; bm = bmesh.new(); bm.from_mesh(o.data)
    mw = o.matrix_world; mwi = mw.inverted(); dl = mwi.to_3x3() @ (R3 @ delta)
    kill, moved = [], set()
    for f in bm.faces:
        c = mw @ f.calc_center_median(); x, z, y = L(c)
        if test_del(x, z, y): kill.append(f)
        elif test_move(x, z, y):
            for v in f.verts:
                if v.index not in moved: v.co += dl; moved.add(v.index)
    bm.verts.index_update()
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
    return len(kill), len(moved)
def old_fence(x, z, y):
    if y > 1.95: return False
    near_gate = abs(z - GATE[0]) < 0.42 or abs(z - GATE[1]) < 0.42
    if abs(x - EDGE) < 0.33 and -32.4 < z < SOUTH + 0.35 and not near_gate: return True
    if abs(z - SOUTH) < 0.33 and EDGE - 0.35 < x < XEND + 0.35: return True
    return False
def gate(x, z, y): return abs(x - EDGE) < 0.8 and GATE[0] - 0.45 < z < GATE[1] + 0.45 and y < 3.4
if not E.get('ograda_pomjerena'):
    for n in ('Mesh_189', 'Mesh_191', 'Mesh_198'):
        print('FENCE-OLD', n, tri_filter(n, old_fence, gate, Vector((-offG, 0, 0))))
    E['ograda_pomjerena'] = round(offG, 3)
else:
    print('FENCE-OLD already moved by', E['ograda_pomjerena'])

# ---------------- helpers ----------------
def box(bm, cx, cz, y0, h, along, across, ang, mat):
    """Box in mosque-local coordinates; 'along' follows direction ang (atan2(dx,dz))."""
    ux, uz = math.sin(ang), math.cos(ang); vx, vz = uz, -ux
    pts = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((cx + ux * along / 2 * a + vx * across / 2 * b, cz + uz * along / 2 * a + vz * across / 2 * b))
    bot = [bm.verts.new(W(x, z, y0)) for x, z in pts]; top = [bm.verts.new(W(x, z, y0 + h)) for x, z in pts]
    fs = [bm.faces.new(top), bm.faces.new(bot[::-1])]
    for i in range(4): fs.append(bm.faces.new((bot[i], bot[(i + 1) % 4], top[(i + 1) % 4], top[i])))
    for f in fs: f.material_index = mat
def sphere(bm, cx, cz, y, r, mat, sy=1.0):
    res = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
    for v in res['verts']:
        v.co = W(cx + v.co.x, cz - v.co.y, y + v.co.z * sy)
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = mat
def cyl(bm, cx, cz, y0, h, r, mat, seg=12):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    for v in res['verts']:
        v.co = W(cx + v.co.x, cz - v.co.y, y0 + h / 2 + v.co.z)
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = mat
def new_obj(name, bm, mats, like='Kamene kocke dvorišta'):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(D.materials[m] if isinstance(m, str) else m)
    o = D.objects.new(name, me); D.objects[like].users_collection[0].objects.link(o); return o

# ---------------- new fence (port of createHamzaMosque fence) ----------------
fb = bmesh.new()  # mats: 0 pavers plinth, 1 ledge, 2 plaster
def fence(x1, z1, x2, z2):
    dx, dz = x2 - x1, z2 - z1; length = math.hypot(dx, dz)
    if length < 0.05: return
    ang = math.atan2(dx, dz); bays = max(1, math.ceil(length / 3)); cx, cz = (x1 + x2) / 2, (z1 + z2) / 2
    for y, h, wide, m in ((.06, .51, .38, 0), (.57, .10, .43, 1), (.71, .09, .12, 2), (1.39, .09, .12, 2)):
        box(fb, cx, cz, y, h, length, wide, ang, m)
    n = bays * 9
    for i in range(n + 1):
        t = i / n; x, z = x1 + t * dx, z1 + t * dz
        if i % 9 == 0:
            box(fb, x, z, .55, 1.02, .37, .37, ang, 2); sphere(fb, x, z, 1.67, .19, 2)
        else:
            box(fb, x, z, .66, .85, .12, .10, ang, 2)
for line in (west_a, west_b, south):
    for (x1, z1), (x2, z2) in zip(line, line[1:]): fence(x1, z1, x2, z2)
new_obj('Ograda džamije', fb, ['Material_51', 'Material_42', 'Material_44'])

# ---------------- zones ----------------
grass_poly = [(xW(z) + 0.24, z) for z in [-14.38] + [z for z in zs if -14.38 < z < SOUTH]] + \
             [(corner[0] + 0.24, corner[1] - 0.24)] + [(x, zS(x) - 0.24) for x in xs[1:-1]] + [(XRET - 0.24, zS(XRET) - 0.24),
             (XRET - 0.24, 14.38), (-9.56, 14.38), (-9.56, -14.38)]
def inpoly(x, y, P):
    h = False
    for i in range(len(P)):
        (ax, ay), (bx, by) = P[i - 1], P[i]
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay): h = not h
    return h
def zone(px, py):
    x, z, _ = L(Vector((px, py, 0)))
    if inpoly(x, z, grass_poly): return 'grass'
    if z > -33 and x < xW(z) - 0.22 and z < zS(x) + 0.22 or z > zS(x) + 0.22 and x > xw_end - 6: return 'walk'
    if z > -33 and x < xW(z) + 0.24 and z < zS(x) + 0.24 or z > zS(x) - 0.24 and x > xw_end - 6 and x < XRET + 0.3: return 'band'
    if abs(x - XRET) < 0.24 and 14.3 < z < zS(x) + 0.24: return 'band'
    if hit(ARC, px, py): return 'arcade'
    return 'yard'

# ---------------- grass ----------------
gb = bmesh.new(); vs = [gb.verts.new((0, 0, 0)) for _ in grass_poly]
f = gb.faces.new(vs)
bmesh.ops.triangulate(gb, faces=[f])
for v, (x, z) in zip(vs, grass_poly):
    p = W(x, z); v.co = (p.x, p.y, max(tz(p.x, p.y), M.translation.z) + 0.10)
bmesh.ops.subdivide_edges(gb, edges=gb.edges[:], cuts=3, use_grid_fill=True)
grass_mat = D.materials.get('Trava · uz džamiju') or D.materials.new('Trava · uz džamiju')
grass_mat.use_nodes = True
bs = grass_mat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value = (0.13, 0.27, 0.055, 1); bs.inputs['Roughness'].default_value = 0.95
new_obj('Trava uz džamiju', gb, [grass_mat])

# ---------------- pavers ----------------
POLY = [(-213,-280),(-180,-275),(-163,-271),(-157,-280),(-153,-300),(-149,-320),(-146,-336),(-152,-344),(-176,-346),(-183,-340),(-193,-320),(-203,-300)]
X0, X1, Y0, Y1 = -216, -140, -350, -266
skip_prefix = ('Teren','Kolovoz','Asfalt','Pješački','Ulične oznake','Isprekidana','Trotoari uz ulicu','Betonski ivičnjaci','Zaobljeni',
               'Kamene kocke','Kamena podloga','Iscrtane','Bočna parking','Strelice','Sana','Natkriveni pod','Cvijeće','Ulične žardinjere',
               'Ograda džamije','Trava uz džamiju','Parking traka','Oznake parkinga','Ivičnjak uz','Šljunak uz','Asfalt prilaza')
def touches(o):
    if o.type != 'MESH' or not o.data.polygons: return False
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return not (max(c.x for c in cs) < X0 or min(c.x for c in cs) > X1 or max(c.y for c in cs) < Y0 or min(c.y for c in cs) > Y1)
def under(o, names):
    p = o.parent
    while p:
        if p.name in names: return True
        p = p.parent
    return False
COVER = bvh_of([o for o in D.objects if touches(o) and not o.name.startswith(skip_prefix) and not under(o, {'Vegetacija', 'Rasvjeta'})])
def covered(x, y):
    h = hit(COVER, x, y); return h is not None and h.z > tz(x, y) + 2.5

def pave(origin, U, PU, PV, TU, TV, allowed, deep_r, mats, top, bottom, name, base_name, base_mat, pre=None):
    V = Vector((-U.y, U.x))
    def world(i, j, a, b):
        off = 0.5 * PU if j % 2 else 0
        return origin + U * (i * PU + off + a) + V * (j * PV + b)
    def excluded(p):
        if not inpoly(p.x, p.y, POLY) or is_road(p.x, p.y) or hit(YARD, p.x, p.y): return True
        return zone(p.x, p.y) not in allowed
    corners = [Vector((X0, Y0)), Vector((X1, Y0)), Vector((X0, Y1)), Vector((X1, Y1))]
    us = [(c - origin).dot(U) for c in corners]; vv = [(c - origin).dot(V) for c in corners]
    I0, I1 = int(min(us) / PU) - 2, int(max(us) / PU) + 2; J0, J1 = int(min(vv) / PV) - 2, int(max(vv) / PV) + 2
    cov, cells = {}, []
    for j in range(J0, J1):
        for i in range(I0, I1):
            c = world(i, j, PU / 2, PV / 2)
            if not (X0 < c.x < X1 and Y0 < c.y < Y1): continue
            if pre and not pre(c): continue
            if not inpoly(c.x, c.y, POLY): continue
            cells.append((i, j))
            cov[(i, j)] = covered(c.x, c.y) if deep_r else False
    def deep(i, j):
        for dj in range(-deep_r, deep_r + 1):
            for di in range(-deep_r - 1, deep_r + 2):
                if not cov.get((i + di, j + dj), True): return False
        return True
    def clip(poly):
        out = []
        for k in range(len(poly)):
            a, b = poly[k], poly[(k + 1) % len(poly)]
            ea, eb = excluded(a), excluded(b)
            if not ea: out.append(a)
            if ea != eb:
                lo, hi = (a, b) if not ea else (b, a)
                for _ in range(10):
                    m = (lo + hi) / 2
                    if excluded(m): hi = m
                    else: lo = m
                out.append(lo)
        return out
    tiles, bases = [], []
    g, h = (PU - TU) / 2, (PV - TV) / 2
    for (i, j) in cells:
        if deep_r and cov[(i, j)] and deep(i, j): continue
        c = world(i, j, PU / 2, PV / 2)
        cz = zone(c.x, c.y)
        if cz not in allowed and all(excluded(world(i, j, a, b)) for a, b in ((0, 0), (PU, 0), (PU, PV), (0, PV))): continue
        t = clip([world(i, j, g, h), world(i, j, PU - g, h), world(i, j, PU - g, PV - h), world(i, j, g, PV - h)])
        b = clip([world(i, j, 0, 0), world(i, j, PU, 0), world(i, j, PU, PV), world(i, j, 0, PV)])
        if len(t) >= 3: tiles.append(t)
        if len(b) >= 3: bases.append(b)
    def build(nm, polys, mm, tp, bt, sides):
        bm = bmesh.new()
        for p in polys:
            zz = [tz(v.x, v.y) for v in p]
            tv = [bm.verts.new((v.x, v.y, z + tp)) for v, z in zip(p, zz)]
            f = bm.faces.new(tv); mi = random.randrange(len(mm)); f.material_index = mi
            if sides:
                bv = [bm.verts.new((v.x, v.y, z + bt)) for v, z in zip(p, zz)]
                for k in range(len(p)):
                    s = bm.faces.new((bv[k], bv[(k + 1) % len(p)], tv[(k + 1) % len(p)], tv[k])); s.material_index = mi
        return new_obj(nm, bm, mm)
    build(name, tiles, mats, top, bottom, True)
    build(base_name, bases, [base_mat], bottom, 0, False)
    print('PAVE', name, len(tiles))

U = Vector((0.843, 0.537)).normalized()
pave(Vector((-187.635, -314.849)), U, 0.49, 0.345, 0.472, 0.328, {'yard'}, 10,
     ['Džamija · dvorišne kocke %d' % k for k in range(6)], 0.16, 0.10,
     'Kamene kocke oko džamije', 'Podloga kamenih kocki oko džamije', 'Džamija · podloga između kocaka')

def near_walk(c):
    x, z, _ = L(Vector((c.x, c.y, 0)))
    return z > -33.5 and (x < xW(z) + 0.6 or z > zS(x) - 0.6)
# darker, smaller sidewalk pavers
small = []
for k in range(4):
    src = D.materials['Džamija · dvorišne kocke %d' % k]
    m = D.materials.get('Džamija · sitna kocka trotoara %d' % k) or src.copy()
    m.name = 'Džamija · sitna kocka trotoara %d' % k
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked:
            c = src.node_tree.nodes[n.name].inputs['Base Color'].default_value
            n.inputs['Base Color'].default_value = (c[0] * .74, c[1] * .74, c[2] * .76, 1)
        if n.type == 'VALTORGB':
            sn = src.node_tree.nodes[n.name]
            for e, se in zip(n.color_ramp.elements, sn.color_ramp.elements):
                c = se.color; e.color = (c[0] * .74, c[1] * .74, c[2] * .76, c[3])
    small.append(m.name)
dark_grout = D.materials.get('Džamija · fuga trotoara') or D.materials['Džamija · podloga između kocaka'].copy()
dark_grout.name = 'Džamija · fuga trotoara'
pave(Vector((-187.635, -314.849)), U, 0.25, 0.165, 0.235, 0.152, {'walk'}, 0, small, 0.15, 0.10,
     'Sitne kocke trotoara oko džamije', 'Podloga sitnih kocki trotoara', dark_grout.name, pre=near_walk)

# ---------------- arcade floor tiles ----------------
tile_mats = []
for k, col in enumerate(((0.52, 0.47, 0.40), (0.58, 0.53, 0.46), (0.47, 0.43, 0.37))):
    m = D.materials.get('Džamija · pločice arkada %d' % k) or D.materials.new('Džamija · pločice arkada %d' % k)
    m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.55
    tile_mats.append(m)
tb = bmesh.new(); ntiles = 0
for o in ARC_OBJS:
    me = o.data; mw = o.matrix_world
    tops = [p for p in me.polygons if p.normal.z > 0.5]
    B1 = bvh_of([o])
    pts = [mw @ me.vertices[i].co for p in tops for i in p.vertices]
    ztop = max(p.z for p in pts)
    # orientation from the longest top edge
    best = None
    for p in tops:
        vv = [mw @ me.vertices[i].co for i in p.vertices]
        for a, b in zip(vv, vv[1:] + vv[:1]):
            d = (b - a).xy
            if best is None or d.length > best.length: best = d
    u = best.normalized(); v = Vector((-u.y, u.x)); o2 = pts[0].xy
    P, T = 0.42, 0.40
    us = [(q.xy - o2).dot(u) for q in pts]; vs2 = [(q.xy - o2).dot(v) for q in pts]
    def inside(q): return hit(B1, q.x, q.y) is not None
    for i in range(int(min(us) / P) - 1, int(max(us) / P) + 2):
        for j in range(int(min(vs2) / P) - 1, int(max(vs2) / P) + 2):
            quad = [o2 + u * (i * P + a) + v * (j * P + b) for a, b in ((0.01, 0.01), (T + .01, 0.01), (T + .01, T + .01), (0.01, T + .01))]
            if not all(inside(q) for q in quad): continue
            top = [tb.verts.new((q.x, q.y, ztop + 0.025)) for q in quad]; bot = [tb.verts.new((q.x, q.y, ztop - 0.01)) for q in quad]
            mi = random.randrange(3); fs = [tb.faces.new(top)]
            for k in range(4): fs.append(tb.faces.new((bot[k], bot[(k + 1) % 4], top[(k + 1) % 4], top[k])))
            for f in fs: f.material_index = mi
            ntiles += 1
new_obj('Pločice pod arkadama', tb, tile_mats)
print('ARCADE TILES', ntiles)

# ---------------- nišani ----------------
stone = D.materials.get('Nišan · stari kamen') or D.materials.new('Nišan · stari kamen')
stone.use_nodes = True; b = stone.node_tree.nodes.get('Principled BSDF')
b.inputs['Base Color'].default_value = (0.50, 0.48, 0.43, 1); b.inputs['Roughness'].default_value = 0.96
nb = bmesh.new()
for k, (z, hgt, lean) in enumerate(((-9.0, 1.15, 0.03), (-8.05, 1.32, -0.02), (-7.1, 1.05, 0.05))):
    x = (xW(z) + 0.24 + -9.56) / 2
    before = set(nb.verts)
    box(nb, x, z, 0.05, 0.16, 0.42, 0.62, 0.0, 0)                 # low base, long side across the row
    box(nb, x, z, 0.21, hgt, 0.30, 0.19, 0.0, 0)                  # shaft (wide face toward the fence)
    cyl(nb, x, z, 0.21 + hgt, 0.10, 0.15, 0)                      # turban band
    sphere(nb, x, z, 0.21 + hgt + 0.13, 0.17, 0, sy=0.75)         # turban
    piv = W(x, z, 0.05)
    rot = Matrix.Rotation(lean, 4, R3 @ Vector((0, 1, 0)))
    for v in set(nb.verts) - before: v.co = piv + (rot @ (v.co - piv).to_4d()).to_3d()
new_obj('Stari nišani', nb, [stone])

# ---------------- junction south-east of the mosque ----------------
JP = [(-142.8, -322.0), (-129.0, -322.0), (-130.4, -333.0), (-136.0, -350.5), (-136.6, -353.8), (-139.6, -352.0), (-146.5, -341.0)]
def jex(p): return not inpoly(p.x, p.y, JP)
jb = bmesh.new()
for gx in range(-147, -128):
    for gy in range(-355, -321):
        q = [Vector((gx, gy)), Vector((gx + 1, gy)), Vector((gx + 1, gy + 1)), Vector((gx, gy + 1))]
        ins = [not jex(p) for p in q]
        if not any(ins): continue
        out = []
        for k in range(4):
            a, c = q[k], q[(k + 1) % 4]
            if ins[k]: out.append(a)
            if ins[k] != ins[(k + 1) % 4]:
                lo, hi = (a, c) if ins[k] else (c, a)
                for _ in range(10):
                    m = (lo + hi) / 2
                    if jex(m): hi = m
                    else: lo = m
                out.append(lo)
        if len(out) < 3: continue
        vv = []
        for p in out:
            r = hit(ROAD, p.x, p.y); zt = tz(p.x, p.y) + 0.02
            vv.append(jb.verts.new((p.x, p.y, min(zt, r.z - 0.008) if r else zt)))
        jb.faces.new(vv)
jb.normal_update()
for f in jb.faces:
    if f.normal.z < 0: f.normal_flip()
me = D.meshes.new('Asfalt raskrsnice kod džamije'); jb.to_mesh(me); jb.free(); me.materials.append(D.materials['Asfalt · lokalne ulice'])
jo = D.objects.new('Asfalt raskrsnice kod džamije', me); D.objects['Kolovoz · lokalne ulice'].users_collection[0].objects.link(jo)
# kerb + narrow sidewalk along the houses (red line)
EDGEL = [(-129.0, -322.0), (-130.4, -333.0), (-136.0, -350.5), (-136.6, -353.8)]
kb = bmesh.new(); sb = bmesh.new()
for (ax, ay), (bx, by) in zip(EDGEL, EDGEL[1:]):
    a, c = Vector((ax, ay)), Vector((bx, by)); d = (c - a).normalized(); n = Vector((d.y, -d.x))  # points away from road (east)
    if n.x < 0: n = -n
    for bm, w0, w1, h in ((kb, -0.05, 0.15, 0.12), (sb, 0.15, 1.45, 0.11)):
        q = [a + n * w0, c + n * w0, c + n * w1, a + n * w1]
        zz = [tz(p.x, p.y) for p in q]
        top = [bm.verts.new((p.x, p.y, z + h)) for p, z in zip(q, zz)]
        bot = [bm.verts.new((p.x, p.y, z - 0.03)) for p, z in zip(q, zz)]
        bm.faces.new(top)
        for k in range(4): bm.faces.new((bot[k], bot[(k + 1) % 4], top[(k + 1) % 4], top[k]))
new_obj('Ivičnjak raskrsnice kod džamije', kb, ['Trotoar · ivičnjak'], like='Kolovoz · lokalne ulice')
new_obj('Trotoar uz kuće kod raskrsnice', sb, ['Kamen · neutralne ploče'], like='Kolovoz · lokalne ulice')
# old sidewalk / kerb faces inside the new asphalt
for n in ('Trotoari uz ulicu', 'Betonski ivičnjaci', 'Zaobljeni ivičnjaci kod džamije'):
    o = D.objects.get(n)
    if not o: continue
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
    kill = [f for f in bm.faces if inpoly(*(mw @ f.calc_center_median()).xy, JP)]
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free(); print('JUNCTION removed', n, len(kill))
# trees standing in the new asphalt
for o in list(D.objects):
    if o.parent and o.parent.name == 'Vegetacija' and inpoly(o.matrix_world.translation.x, o.matrix_world.translation.y, JP):
        print('JUNCTION tree removed', o.name); D.objects.remove(o, do_unlink=True)

bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile()
print('SAVED')
