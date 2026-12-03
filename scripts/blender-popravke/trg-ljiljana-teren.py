# Trg Ljiljana: teren od kraja Gradskog mosta do kružnog toka, parka i Titove.
# Visine su iz nadmorskih visina panorama Street Viewa (reference/trg-ljiljana/README.md):
# most 164 m cijelom dužinom, zapadni ulaz u kružni tok 162, južna strana 161,
# Titova / Muse Ćazima Ćatića / Općina 160. U Blenderu: most = 2,6 m, pa 1 m n. v. = 1 m.
# Prije: ploča mosta se spuštala s 2,6 na -1,5 m, cesta je propadala na -3,4 m pa se penjala
# na +3,1 m, a park je bio iznad kružnog toka.
# Poslije: most je ravan (2,6 m), cesta silazi ~7 % do kružnog toka (0,6 m), grad oko trga je
# na -0,4 do -1,4 m, a parking uz rijeku je ~2 m ispod ceste, iza potpornog zida.
# Koordinate: Blender X = istok, Y = -Z iz city.json (sjever je +Y).
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data

def bvh(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    tree = BVHTree.FromBMesh(bm); bm.free(); return tree

def ss(a, b, x):
    if b == a: return 1.0 if x >= b else 0.0
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def P(pts):  # city.json (x,z) -> Blender (x,y)
    return [(x, -z) for x, z in pts]

def inpoly(x, y, poly):
    h = False
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i - 1], poly[i]
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay): h = not h
    return h

def dseg(x, y, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L))
    return math.hypot(x - ax - t * dx, y - ay - t * dy)

def dline(x, y, pts):
    return min(dseg(x, y, pts[i], pts[i + 1]) for i in range(len(pts) - 1))

def dpoly(x, y, poly):
    if inpoly(x, y, poly): return 0.0
    return min(dseg(x, y, poly[i - 1], poly[i]) for i in range(len(poly)))

# --- OSM oblici -----------------------------------------------------------
PARK = P([(46.6,127.4),(40.3,123.9),(25.6,122.1),(15.0,121.4),(-18.8,119.2),(-18.9,123.3),(-19.4,163.1),(-19.5,173.7),(13.1,173.0),(34.0,172.6),(40.9,169.6),(45.4,164.7),(49.8,131.6)])
SANUS_POJAS = P([(-62,98),(-19,98),(-19,174),(-62,174)])        # hotel + obala do parka
PARKING = P([(-47.1,188.1),(-35.0,186.9),(-25.4,191.6),(-13.4,203.0),(-12.5,205.0),(-47.1,218.7)])
ROADS = [P(r) for r in [
    [(-53,183),(-44,182),(-39,181)],
    [(-39,181),(-24,189),(-18,193),(-13,196),(-10,199)],
    [(-4,179),(-23,179),(-31,179),(-39,181)],
    [(26,208),(30,208),(35,207),(40,204),(44,200),(46,195),(47,192),(45,189),(43,185),(39,181),(32,178),(28,178)],
    [(-10,199),(-8,199),(25.7,208.4),(26,208)],
    [(28,178),(-4,179)],
    [(60,218),(54,211),(51,207),(49,204),(48,200),(46,195)],
    [(46.7,192.4),(48.5,182.9),(50.1,163.4)],
    [(50.1,163.4),(47.9,166.2),(44.3,170.4),(38.7,174.5),(31.9,178.1)],
    [(-8,199),(-6,205),(7,232)],
    [(26,208),(60,218)],
    [(60,218),(64,220),(128,241)],
    [(7,232),(7,219),(10,213),(18,207)],
]]
MOST_Z = 2.6
# kontrolne tačke (city x, z, visina u Blenderu) iz Street Viewa i fotografija
CP = [(-52, 182.5, 2.6), (-44, 181.8, 2.6), (-36, 182.0, 1.6), (-36, 186.5, 1.6), (-28, 179.5, 1.2),
      (-28, 186.5, 1.1), (-19, 193.0, 0.6), (-12, 179.0, 0.7), (-8, 197.5, 0.4), (-4, 186.0, 0.4),
      (18, 194.0, 0.0), (28, 178.0, -0.3), (45, 195.0, -0.8), (26, 208.0, -0.3), (20, 215.0, -0.4),
      (8, 240.0, -0.4), (-6, 220.0, -0.3), (-25, 228.0, -0.3), (60, 218.0, -1.0), (100, 228.0, -1.4),
      (47, 160.0, -1.3), (53, 115.0, -1.4), (30, 95.0, -1.4), (15, 145.0, -1.2), (-8, 130.0, -1.2),
      (-30, 140.0, -1.2), (-35, 110.0, -1.3), (-36, 168.0, -1.1), (75, 175.0, -1.3), (80, 140.0, -1.4),
      (-45, 245.0, -0.6), (40, 260.0, -0.6)]
CPB = [(x, -z, h) for x, z, h in CP]
PARK_Z = -0.2      # parking uz rijeku, ispod ceste na izlazu s mosta
CORE = (-62, 110, -255, -88)   # x0,x1,y0,y1 jezgra (puni utjecaj)
FADE = 90.0

def idw(x, y):
    sw = 0.0; sz = 0.0
    for px, py, h in CPB:
        d2 = (x - px) ** 2 + (y - py) ** 2
        if d2 < 0.01: return h
        w = 1.0 / d2 ** 1.3; sw += w; sz += w * h
    return sz / sw

def target(x, y):
    t = idw(x, y)
    # parking: ravan, ~2 m ispod ceste; uska ivica = potporni zid
    dpk = dpoly(x, y, PARKING)
    k = 1.0 - ss(0.0, 0.8, dpk)
    return t + (PARK_Z - t) * k

WB = None
def across_river(x, y):
    # tačka je s druge strane Sane ako između nje i x=-40 ima vode
    global WB
    if WB is None: WB = bvh([D.objects['Sana']])
    if x >= -40: return False
    xx = x
    while xx < -40:
        h = WB.ray_cast(Vector((xx, y, 50)), Vector((0, 0, -1)))
        if h[0]: return True
        xx += 3.0
    return False

def weight(x, y, zt, strip):
    x0, x1, y0, y1 = CORE
    dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
    w = 1.0 - ss(0.0, FADE, math.hypot(dx, dy))
    if w > 0 and not strip and across_river(x, y): return 0.0   # zapadna obala ostaje
    if not strip:                     # obala i dno rijeke ostaju
        w *= ss(-4.8, -2.6, zt)
    return w

def in_strip(x, y):  # nasip prilaza mostu
    return -57 <= x <= -36 and dline(x, y, ROADS[0] + [(-30, -180)]) < 10

TER = D.objects['Teren i ulice']
TB = bvh([TER])
def zter(x, y):
    # na samom rubu scene zraka zna promašiti: probaj i malo unutra
    for dx, dy in ((0, 0), (0, -0.6), (0, 0.6), (0.6, 0), (-0.6, 0)):
        h = TB.ray_cast(Vector((x + dx, y + dy, 200)), Vector((0, 0, -1)))
        if h[0]: return h[0].z
    return None

cache = {}
def delta(x, y):
    k = (round(x * 2) / 2, round(y * 2) / 2)
    if k in cache: return cache[k]
    zt = zter(*k)
    if zt is None: cache[k] = 0.0; return 0.0
    s = in_strip(*k)
    w = weight(k[0], k[1], zt, s)
    d = 0.0 if w <= 1e-4 else w * (target(*k) - zt)
    cache[k] = d; return d

# --- Most ------------------------------------------------------------------
MOST = D.objects['Gradski most']
mparts = [o for o in MOST.children_recursive if o.type == 'MESH']
MB = bvh(mparts)
def zmost(x):
    y = -(200 + (183 - 200) * (x + 138) / 85)
    h = MB.ray_cast(Vector((x, y, 50)), Vector((0, 0, -1)))
    return h[0].z if h[0] else None
prof = {}
for xi in range(-140, -37):
    z = zmost(xi)
    if z is not None: prof[xi] = z
X0, X1 = -130, max(prof)               # od -130 most mijenjamo
Z0, Z1 = prof[X0], MOST_Z              # most je ravan (Street View: 164 m cijelom dužinom)
def pz(x):  # linearna interpolacija profila ploče
    x = min(max(x, X0), X1); a = int(math.floor(x))
    while a not in prof and a > X0: a -= 1
    b = a + 1
    while b not in prof and b < X1: b += 1
    if b not in prof or b == a: return prof[a]
    t = (x - a) / (b - a); return prof[a] + (prof[b] - prof[a]) * t
def most_delta(x):
    if x <= X0: return 0.0
    tgt = Z0 + (Z1 - Z0) * min(1.0, (x - X0) / (X1 - X0))
    return tgt - pz(x)
for o in mparts:
    mw = o.matrix_world; inv = mw.inverted()
    for v in o.data.vertices:
        p = mw @ v.co
        f = min(1.0, max(0.0, (p.z + 5.5) / 3.0))     # stubovi u vodi ostaju
        p.z += most_delta(p.x) * f
        v.co = inv @ p
    o.data.update()
print('most: kraj', X1, 'prije', round(prof[X1], 2), 'poslije', Z1)

def on_bridge(x, y):
    return x < -53 and abs(y + (200 + (183 - 200) * (x + 138) / 85)) < 9

# --- Tlo, ceste, trotoari, ivičnjaci, oznake ------------------------------
GROUND = ['Teren i ulice', 'Kolovoz · glavni pravci', 'Kolovoz · lokalne ulice', 'Trotoari uz ulicu',
          'Betonski ivičnjaci', 'Isprekidana središnja linija', 'Pješački prijelazi · zebra']
for n in GROUND:
    o = D.objects[n]; mw = o.matrix_world; inv = mw.inverted(); me = o.data; cnt = 0
    x0, x1, y0, y1 = CORE
    for v in me.vertices:
        p = mw @ v.co
        if p.x < x0 - FADE or p.x > x1 + FADE or p.y < y0 - FADE or p.y > y1 + FADE: continue
        if on_bridge(p.x, p.y) and n != 'Teren i ulice': d = most_delta(p.x)
        else: d = delta(p.x, p.y)
        if abs(d) > 1e-4:
            p.z += d; v.co = inv @ p; cnt += 1
    me.update(); print('tlo', n, cnt)

# --- Zgrade, drveće, rasvjeta, krovni detalji -----------------------------
def wbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts))
def lift(ob, d):
    ob.matrix_world = Matrix.Translation((0, 0, d)) @ ob.matrix_world

moved = 0
x0, x1, y0, y1 = CORE
zgrade = [o for o in D.objects if o.type == 'EMPTY' and o.name.startswith('Zgrada ')]
zbox = {}
for z in zgrade:
    ch = [c for c in z.children_recursive if c.type == 'MESH']
    if not ch: continue
    bx = wbox(ch); zbox[z.name] = bx
    cx, cy = (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2
    if cx < x0 - FADE or cx > x1 + FADE or cy < y0 - FADE or cy > y1 + FADE: continue
    d = delta(cx, cy)
    if abs(d) > 1e-3: lift(z, d); moved += 1
print('zgrade pomjerene', moved)

for grp in ['Vegetacija', 'Rasvjeta', 'Krovni detalji']:
    g = D.objects.get(grp)
    if not g: continue
    m = 0
    for o in g.children:
        objs = [o] + [c for c in o.children_recursive]
        objs = [c for c in objs if c.type == 'MESH'] or [o]
        bx = wbox(objs); cx, cy = (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2
        if cx < x0 - FADE or cx > x1 + FADE or cy < y0 - FADE or cy > y1 + FADE: continue
        if grp == 'Krovni detalji':   # dimnjak ide sa svojom zgradom
            d = None
            for zn, b in zbox.items():
                if b[0] <= cx <= b[1] and b[2] <= cy <= b[3]:
                    zc = ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2); d = delta(*zc); break
            if d is None: d = delta(cx, cy)
        elif on_bridge(cx, cy): d = most_delta(cx)
        else: d = delta(cx, cy)
        if abs(d) > 1e-3: lift(o, d); m += 1
    print(grp, 'pomjereno', m)

bpy.ops.wm.save_mainfile()
print('SAVED')
