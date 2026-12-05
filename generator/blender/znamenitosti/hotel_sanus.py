# Faza znamenitosti (generator). Preneseno iz scripts/blender-popravke/trg-ljiljana-hotel-sanus.py;
# radi na sceni koju gradi generator/blender/scena.py (teren je objekat "Teren").
# Hotel Sanus (OSM w225587198) prema Street Viewu s Trga ljiljana i Gradskog mosta (avgust 2024):
# - južno krilo uz most ima 2 nivoa: donja etaža u nivou parka (roza fasada, lučni prozori
#   prema Sani), a na nivou mosta stakleni paviljon s lososovim vijencem i natpisom "HOTEL Sanus"
# - ulaz je s juga: široke stepenice s trotoara, zapadno od njih terasa na bijelom potpornom zidu
#   s kamenim vazama, metalnom ogradom i kuglastim svjetiljkama
# - sjeverni dio je roza toranj sa 6 etaža i pojedinačnim prozorima
# - istočno od stepenica dva kioska pored trotoara (ne na cesti)
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data
COLN = 'Hotel Sanus'
col = D.collections.get(COLN)
if col:
    for o in list(col.objects): D.objects.remove(o, do_unlink=True)
else:
    col = D.collections.new(COLN); bpy.context.scene.collection.children.link(col)

def bvh(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)
TB = bvh([D.objects['Teren']])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))); return h[0].z if h[0] else None
def mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1); return m
M_TORANJ = mat('Sanus · roza fasada', (0.74, 0.39, 0.33))
M_LOSOS = mat('Sanus · tamnija roza', (0.64, 0.28, 0.22))
M_BIJELO = mat('Sanus · bijelo', (0.93, 0.93, 0.91))
M_STAKLO = mat('Sanus · staklo', (0.16, 0.22, 0.26), 0.12, 0.3)
M_PROZOR = mat('Sanus · prozor', (0.13, 0.16, 0.19), 0.2, 0.2)
M_NARANDZ = mat('Sanus · lososovi vijenac', (0.66, 0.15, 0.08))
M_NATPIS = mat('Sanus · natpis', (0.98, 0.96, 0.90), 0.5, 0.0, 0.3)
M_KROV = mat('Sanus · ravni krov', (0.30, 0.30, 0.31))
M_KAMEN = mat('Sanus · kamen', (0.74, 0.72, 0.67))
M_OGRADA = mat('Sanus · ograda', (0.80, 0.81, 0.82), 0.4, 0.6)
M_KIOSK_P = mat('Kiosk · plavi', (0.10, 0.30, 0.70))
M_KIOSK_B = mat('Kiosk · bijeli', (0.92, 0.92, 0.92))
M_KIOSK_C = mat('Kiosk · crveni', (0.60, 0.04, 0.03))
M_KIOSK_Z = mat('Kiosk · žuti', (0.95, 0.75, 0.15))
M_KUGLA = mat('Sanus · kugla svjetiljke', (0.92, 0.90, 0.82), 0.3, 0.0, 1.5)

def box(name, x0, x1, y0, y1, z0, z1, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o

class Batch:   # mnogo malih kutija u jednom objektu
    def __init__(s, name, m): s.bm = bmesh.new(); s.name = name; s.m = m
    def add(s, x0, x1, y0, y1, z0, z1):
        g = bmesh.ops.create_cube(s.bm, size=1.0)
        bmesh.ops.scale(s.bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=g['verts'])
        bmesh.ops.translate(s.bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=g['verts'])
    def done(s):
        me = D.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(s.m)
        o = D.objects.new(s.name, me); col.objects.link(o); return o

def windows(b, x0, x1, y0, y1, z0, floors, fh, ww=1.3, wh=1.45, step=2.6, sill=0.9, e=0.05, faces='NSEW'):
    for f in range(floors):
        zb = z0 + f * fh + sill
        for face in faces:
            if face in 'NS':
                y = y1 if face == 'N' else y0
                n = int((x1 - x0 - 1.0) // step)
                off = (x1 - x0 - n * step) / 2 + step / 2
                for i in range(n):
                    cx = x0 + off + i * step
                    b.add(cx - ww / 2, cx + ww / 2, y - e, y + e, zb, zb + wh)
            else:
                x = x1 if face == 'E' else x0
                n = int((y1 - y0 - 1.0) // step)
                off = (y1 - y0 - n * step) / 2 + step / 2
                for i in range(n):
                    cy = y0 + off + i * step
                    b.add(x - e, x + e, cy - ww / 2, cy + ww / 2, zb, zb + wh)

MOST_Z = 2.6
# --- toranj ------------------------------------------------------------------------------
TX0, TX1, TY0, TY1 = -41.6, -26.3, -134.2, -99.8
g = min(z for z in (zt(TX0, TY0), zt(TX1, TY0), zt(TX0, TY1), zt(TX1, TY1), zt((TX0 + TX1) / 2, (TY0 + TY1) / 2)) if z is not None) - 0.2
FH = 3.1; NF = 6
top = g + 0.4 + NF * FH
box('Hotel Sanus · toranj', TX0, TX1, TY0, TY1, g, top, M_TORANJ)
b = Batch('Hotel Sanus · toranj prozori', M_PROZOR)
windows(b, TX0, TX1, TY0, TY1, g + 0.4, NF, FH)
b.done()
box('Hotel Sanus · toranj atika', TX0 - 0.15, TX1 + 0.15, TY0 - 0.15, TY1 + 0.15, top, top + 0.6, M_BIJELO)
box('Hotel Sanus · toranj krov', TX0 + 0.2, TX1 - 0.2, TY0 + 0.2, TY1 - 0.2, top + 0.05, top + 0.3, M_KROV)
box('Hotel Sanus · strojarnica', -37.0, -31.0, -120.0, -112.0, top + 0.3, top + 2.8, M_TORANJ)
box('Hotel Sanus · reklama na krovu', -34.3, -33.7, -131.0, -129.0, top + 0.3, top + 4.2, M_NARANDZ)

# --- južno krilo: donja etaža (park) + paviljon na nivou mosta ----------------------------
WX0, WX1, WY0, WY1 = -48.2, -25.6, -171.0, -134.2
wg = min(z for z in (zt(WX0 + 1, WY0 + 1), zt(WX1 - 1, WY0 + 1), zt(WX0 + 1, WY1 - 1), zt(WX1 - 1, WY1 - 1)) if z is not None) - 0.2
box('Hotel Sanus · donja etaža', WX0, WX1, WY0, WY1, wg, MOST_Z - 0.05, M_LOSOS)
# lučni prozori prema Sani (zapad) i parku (istok)
b = Batch('Hotel Sanus · lučni prozori', M_PROZOR); bw = Batch('Hotel Sanus · lukovi', M_BIJELO)
for x, s in ((WX0, -1), (WX1, 1)):
    n = 11
    for i in range(n):
        cy = WY0 + 2.0 + i * (WY1 - WY0 - 4.0) / (n - 1)
        b.add(x - 0.05, x + 0.05, cy - 0.8, cy + 0.8, wg + 0.6, MOST_Z - 0.9)
        bw.add(x - 0.08, x + 0.08, cy - 0.95, cy + 0.95, MOST_Z - 0.9, MOST_Z - 0.6)
b.done(); bw.done()
# ploča terase / krov donje etaže
box('Hotel Sanus · terasa', WX0 - 0.2, WX1 + 0.2, WY0 - 0.2, WY1 + 0.2, MOST_Z - 0.05, MOST_Z + 0.12, M_KAMEN)
# terasa se nastavlja do trotoara (sjeverni rub trotoara je z = 173,3): bijeli potporni zid
TY_S = -173.2
ST_X0, ST_X1 = -34.5, -28.5                                    # stepenice s trotoara
box('Hotel Sanus · prilaz terasi', WX0 - 0.2, ST_X0, TY_S, WY0 - 0.2, wg, MOST_Z + 0.05, M_BIJELO)
box('Hotel Sanus · pod terase', WX0 - 0.2, ST_X0, TY_S + 0.05, WY0 - 0.2, MOST_Z + 0.05, MOST_Z + 0.12, M_KAMEN)
# paviljon (sjeverni dio krila), terasa ispred njega (jug)
PX0, PX1, PY0, PY1 = WX0 + 0.8, WX1 - 0.8, -160.5, WY1 + 0.8
pz0 = MOST_Z + 0.12
box('Hotel Sanus · paviljon parapet', PX0, PX1, PY0, PY1, pz0, pz0 + 0.5, M_BIJELO)
box('Hotel Sanus · paviljon staklo', PX0 + 0.05, PX1 - 0.05, PY0 + 0.05, PY1 - 0.05, pz0 + 0.5, pz0 + 3.0, M_STAKLO)
b = Batch('Hotel Sanus · paviljon stubići', M_BIJELO)
for x in [PX0 + i * (PX1 - PX0) / 12 for i in range(13)]:
    b.add(x - 0.07, x + 0.07, PY0 - 0.03, PY0 + 0.05, pz0 + 0.5, pz0 + 3.0)
for y in [PY0 + i * (PY1 - PY0) / 10 for i in range(11)]:
    for x in (PX0, PX1): b.add(x - 0.05, x + 0.05, y - 0.07, y + 0.07, pz0 + 0.5, pz0 + 3.0)
b.done()
box('Hotel Sanus · narandžasti vijenac', PX0 - 0.6, PX1 + 0.6, PY0 - 0.6, PY1 + 0.6, pz0 + 3.0, pz0 + 3.75, M_NARANDZ)
box('Hotel Sanus · krov paviljona', PX0 - 0.5, PX1 + 0.5, PY0 - 0.5, PY1 + 0.5, pz0 + 3.75, pz0 + 3.95, M_KROV)
cu = D.curves.new('Hotel Sanus · natpis', 'FONT'); cu.body = 'HOTEL Sanus'; cu.size = 0.85
cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.05; cu.offset = 0.015; cu.materials.append(M_NATPIS)
ob = D.objects.new('Hotel Sanus · natpis HOTEL Sanus', cu); col.objects.link(ob)
ob.location = (-33.5, PY0 - 0.66, pz0 + 3.38); ob.rotation_euler = (math.pi / 2, 0, 0)
# ograda terase, kamene vaze i kuglaste svjetiljke
b = Batch('Hotel Sanus · ograda terase', M_OGRADA)
b.add(WX0 - 0.2, WX0 - 0.1, TY_S, PY0, pz0 + 0.95, pz0 + 1.0)
b.add(WX0 - 0.2, ST_X0, TY_S, TY_S + 0.08, pz0 + 0.95, pz0 + 1.0)
for x in [WX0 + i * 1.2 for i in range(int((ST_X0 - WX0) / 1.2) + 1)]:
    b.add(x - 0.03, x + 0.03, TY_S + 0.01, TY_S + 0.07, pz0, pz0 + 1.0)
for y in [TY_S + i * 1.5 for i in range(int((PY0 - TY_S) / 1.5) + 1)]:
    b.add(WX0 - 0.18, WX0 - 0.12, y, y + 0.06, pz0, pz0 + 1.0)
for x, y in ((-45.5, TY_S + 0.5), (-36.0, TY_S + 0.5), (-45.5, -165.0)):
    b.add(x - 0.06, x + 0.06, y - 0.06, y + 0.06, pz0, pz0 + 3.0)
b.done()
def kugla(x, y, z, r):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    bmesh.ops.translate(bm, vec=(x, y, z), verts=bm.verts)
    me = D.meshes.new('Hotel Sanus · kugla'); bm.to_mesh(me); bm.free(); me.materials.append(M_KUGLA)
    col.objects.link(D.objects.new('Hotel Sanus · kugla', me))
for x, y in ((-45.5, TY_S + 0.5), (-36.0, TY_S + 0.5), (-45.5, -165.0)): kugla(x, y, pz0 + 3.2, 0.32)
b = Batch('Hotel Sanus · kamene vaze', M_KAMEN)
for x in (-43.5, -41.3, -39.1, -36.9):
    b.add(x - 0.18, x + 0.18, TY_S + 0.9, TY_S + 1.26, pz0, pz0 + 0.45)
    b.add(x - 0.42, x + 0.42, TY_S + 0.66, TY_S + 1.5, pz0 + 0.45, pz0 + 0.8)
b.done()

# --- široke stepenice s trotoara prema ulazu ----------------------------------------------
ztop = pz0
zbot = min(zt((ST_X0 + ST_X1) / 2, TY_S - 0.2) or 1.4, ztop - 0.5)
n = max(4, int(round((ztop - zbot) / 0.16))); rise = (ztop - zbot) / n; run = 0.34
b = Batch('Hotel Sanus · stepenice s trotoara', M_KAMEN)
for i in range(n):
    b.add(ST_X0, ST_X1, TY_S + i * run, TY_S + (i + 1) * run, zbot - 0.4, zbot + (i + 1) * rise)
b.add(ST_X0, ST_X1, TY_S + n * run, WY0 - 0.2, zbot - 0.4, ztop)
b.done()
b = Batch('Hotel Sanus · rukohvati', M_OGRADA)
for x in (ST_X0 + 0.1, (ST_X0 + ST_X1) / 2, ST_X1 - 0.1):
    for i in range(n + 1):
        zz = zbot + i * rise
        b.add(x - 0.03, x + 0.03, TY_S + i * run, TY_S + (i + 1) * run, zz + 0.9, zz + 0.96)
        if i % 3 == 0: b.add(x - 0.03, x + 0.03, TY_S + i * run, TY_S + i * run + 0.06, zz, zz + 0.96)
b.done()
# roza zid prizemlja istočno od stepenica (ispod paviljona)
box('Hotel Sanus · prizemlje istočno', ST_X1, WX1 + 0.2, WY0 - 1.0, WY0 - 0.2, wg, MOST_Z + 0.12, M_LOSOS)
SX1 = WX1 + 0.2

# --- kiosci pored trotoara, istočno od stepenica ------------------------------------------
def kiosk(name, cx, cy, mw, mroof, tenda=None):
    z = (zt(cx, cy) or 0.5) + 0.1
    box(name + ' · postolje', cx - 1.7, cx + 1.7, cy - 1.0, cy + 1.0, z - 0.5, z, M_KAMEN)
    box(name + ' · tijelo', cx - 1.5, cx + 1.5, cy - 0.85, cy + 0.85, z, z + 2.5, mw)
    box(name + ' · krov', cx - 1.65, cx + 1.65, cy - 1.0, cy + 1.0, z + 2.5, z + 2.75, mroof)
    box(name + ' · izlog', cx - 1.25, cx + 1.25, cy - 0.89, cy - 0.85, z + 0.9, z + 2.05, M_STAKLO)
    if tenda: box(name + ' · tenda', cx - 1.65, cx + 1.65, cy - 1.7, cy - 0.85, z + 2.15, z + 2.3, tenda)
kiosk('Kiosk 1', -23.8, -171.9, M_KIOSK_C, M_BIJELO)
kiosk('Kiosk 2', -19.6, -171.9, M_BIJELO, M_BIJELO, M_KIOSK_P)

# --- ukloni generička stabla/rasvjetu unutar hotela i stepenica ---------------------------
def inside(x, y):
    return (TX0 - 0.5 <= x <= TX1 + 0.5 and TY0 <= y <= TY1 + 0.5) or (WX0 - 0.5 <= x <= SX1 + 0.5 and TY_S - 0.5 <= y <= WY1)
rm = 0
for gname in ('Vegetacija', 'Rasvjeta'):
    p = D.objects.get(gname)
    if not p: continue
    for o in list(p.children):
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(v.x for v in pts) / 8; cy = sum(v.y for v in pts) / 8
        if inside(cx, cy):
            for c in list(o.children_recursive): D.objects.remove(c, do_unlink=True)
            D.objects.remove(o, do_unlink=True); rm += 1
print('toranj', round(g, 2), round(top, 2), 'krilo', round(wg, 2), 'uklonjeno', rm)
print('SAVED')
