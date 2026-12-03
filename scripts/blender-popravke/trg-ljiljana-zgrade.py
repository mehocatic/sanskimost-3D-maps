# Zgrade oko Trga Ljiljana prema Street Viewu (avgust 2024) i fotografijama 04, 08, 10:
# - BH Pošta (w207968016): bijela modernistička zgrada na 3 etaže s trakastim tamnim prozorima,
#   blok od žute fasadne opeke i na njemu veliki rešetkasti telekomunikacijski stub
# - blok uz parking (w1080811905): 5 etaža, staklene radnje u prizemlju, sivo-bež fasada s oker
#   panelima balkona, veliki sivi murali (vodopad) na oba zabatna zida, antene na krovu
# - ZiraatBank / Apoteka (w1080811874, ugao Ključke): žuta rotonda sa zlatnom staklenom kupolom
# - zapadno od Ključke (w1080811906): bež stambena zgrada na 5 etaža
# - zgrade uz južnu stranu kružnog toka: tamnosivi krovovi, krem/žute fasade; lososova zgrada istočno
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = bpy.data
random.seed(3)
COLN = 'Trg Ljiljana · zgrade'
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
TB = bvh([D.objects['Teren i ulice']])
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
M_BIJELA = mat('Pošta · bijela fasada', (0.90, 0.89, 0.85))
M_OPEKA = mat('Pošta · žuta opeka', (0.80, 0.64, 0.42))
M_STAKLO = mat('Trg zgrade · staklo', (0.12, 0.16, 0.19), 0.15, 0.3)
M_KROV = mat('Trg zgrade · ravni krov', (0.48, 0.48, 0.47))
M_CELIK = mat('Pošta · čelični stub', (0.70, 0.70, 0.72), 0.4, 0.7)
M_ANT = mat('Pošta · antene', (0.92, 0.92, 0.92), 0.5)
M_ZUTO = mat('Pošta · znak', (0.95, 0.78, 0.10))
M_BLOK = mat('Blok · sivo-bež fasada', (0.74, 0.71, 0.65))
M_OKER = mat('Blok · oker paneli', (0.84, 0.63, 0.24))
M_ROT_Z = mat('ZiraatBank · žuta', (0.95, 0.78, 0.12))
M_ROT_K = mat('ZiraatBank · zlatna kupola', (0.80, 0.62, 0.25), 0.25, 0.8)
M_ROT_C = mat('ZiraatBank · crveni pojas', (0.80, 0.10, 0.10))

def P(pts): return [(x, -z) for x, z in pts]
def prism(name, poly, z0, z1, m):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in poly])
    if f.normal.z < 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o
def offset(poly, d):
    n = len(poly); out = []
    area = sum(poly[i-1][0]*poly[i][1] - poly[i][0]*poly[i-1][1] for i in range(n)) / 2
    s = 1 if area > 0 else -1
    for i in range(n):
        a = Vector(poly[i-1]); b = Vector(poly[i]); c = Vector(poly[(i+1) % n])
        n1 = Vector(((b - a).y, -(b - a).x)).normalized() * s
        n2 = Vector(((c - b).y, -(c - b).x)).normalized() * s
        m_ = n1 + n2; m_ = m_.normalized() if m_.length > 1e-6 else n1
        out.append(tuple(b + m_ * d / max(0.3, m_.dot(n1))))
    return out
def ground(poly):
    zs = [zt(x, y) for x, y in poly]; zs = [z for z in zs if z is not None]
    return min(zs) - 0.3
def remove_building(zname):
    z = D.objects.get(zname)
    if not z: return
    pts = [c.matrix_world @ Vector(v) for c in z.children_recursive if c.type == 'MESH' for v in c.bound_box]
    bx = (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts))
    for c in list(z.children_recursive): D.objects.remove(c, do_unlink=True)
    D.objects.remove(z, do_unlink=True)
    kd = D.objects.get('Krovni detalji')
    if kd:
        for o in list(kd.children):
            pts = [o.matrix_world @ Vector(v) for v in o.bound_box]
            cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
            if bx[0] <= cx <= bx[1] and bx[2] <= cy <= bx[3]: D.objects.remove(o, do_unlink=True)

# ================= BH Pošta =================================================================
remove_building('Zgrada w207968016')
PO = P([(63.6,126.4),(79.3,128.2),(77.7,142.8),(75.9,159.4),(70.9,158.8),(60.1,157.6)])
pz = ground(PO); FH = 3.4
prism('Pošta · prizemlje', offset(PO, -0.25), pz, pz + 3.6, M_STAKLO)
prism('Pošta · fasada', PO, pz + 3.6, pz + 3.6 + 2 * FH + 0.6, M_BIJELA)
for f in range(2):
    zb = pz + 3.6 + f * FH
    prism('Pošta · trakasti prozori %d' % f, offset(PO, 0.05), zb + 0.9, zb + 2.3, M_STAKLO)
ptop = pz + 3.6 + 2 * FH + 0.6
prism('Pošta · krov', offset(PO, -0.2), ptop, ptop + 0.2, M_KROV)
prism('Pošta · ograda krova', offset(PO, 0.05), ptop, ptop + 0.9, M_CELIK)
prism('Pošta · ograda krova unutra', offset(PO, -0.03), ptop, ptop + 0.9, M_KROV)
# blok od žute opeke (jugozapadni dio, prema parku) i na njemu stub
BL = P([(60.8,146.0),(70.6,147.1),(69.6,158.6),(60.2,157.5)])
btop = ptop + 3.2
prism('Pošta · blok od opeke', BL, pz + 3.6, btop, M_OPEKA)
prism('Pošta · prozori bloka', offset(BL, 0.05), ptop - 2.6, ptop - 1.3, M_STAKLO)
prism('Pošta · ograda bloka', offset(BL, 0.05), btop, btop + 1.0, M_CELIK)
prism('Pošta · krov bloka', offset(BL, -0.2), btop, btop + 0.2, M_KROV)
prism('Pošta · znak BH Pošta', P([(60.2,152.0),(60.25,155.5),(59.95,155.5),(59.9,152.0)]), pz + 3.8, pz + 4.8, M_ZUTO)
# rešetkasti stub ~20 m s antenama
cx = sum(p[0] for p in BL) / 4; cy = sum(p[1] for p in BL) / 4
H = 20.0; B0 = 2.0; B1 = 0.55
bm = bmesh.new()
def strut(p, q, r=0.06):
    p = Vector(p); q = Vector(q); d = q - p; L = d.length
    m_ = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r, depth=L)
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((p + q) / 2) @ rot, verts=m_['verts'])
def leg(t, sx, sy):
    w = B0 + (B1 - B0) * t; return (cx + sx * w, cy + sy * w, btop + t * H)
C4 = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
for sx, sy in C4: strut(leg(0, sx, sy), leg(1, sx, sy), 0.10)
NS = 9
for k in range(NS + 1):
    t = k / NS
    for i in range(4):
        a = leg(t, *C4[i]); b2 = leg(t, *C4[(i + 1) % 4]); strut(a, b2, 0.045)
        if k < NS: strut(a, leg((k + 1) / NS, *C4[(i + 1) % 4]), 0.04)
strut((cx, cy, btop + H), (cx, cy, btop + H + 3.5), 0.06)
me = D.meshes.new('Pošta · telekomunikacijski stub'); bm.to_mesh(me); bm.free(); me.materials.append(M_CELIK)
o = D.objects.new('Pošta · telekomunikacijski stub', me); col.objects.link(o)
bm = bmesh.new()
ants = [(0.97, a, 'p') for a in (0, 90, 180, 270)] + [(0.88, a, 'p') for a in (45, 135, 225, 315)] + \
       [(0.72, 20, 'b'), (0.62, 200, 'b'), (0.55, 110, 'd'), (0.48, 300, 'd'), (0.80, 150, 'd'), (0.38, 60, 'd')]
for t, ang, kind in ants:
    w = B0 + (B1 - B0) * t; a = math.radians(ang)
    r = w + (0.9 if kind == 'b' else 0.35)
    px, py, pzz = cx + math.cos(a) * r, cy + math.sin(a) * r, btop + t * H
    if kind == 'p':
        g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.15, 0.4, 1.7), verts=g['verts'])
    else:
        R = 1.15 if kind == 'b' else 0.6       # veliki bubnjasti tanjiri (fotografija 04)
        g = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=R, radius2=R, depth=0.55 if kind == 'b' else 0.25)
        bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(a, 3, 'Z'))
    bmesh.ops.translate(bm, verts=g['verts'], vec=(px, py, pzz))
me = D.meshes.new('Pošta · antene'); bm.to_mesh(me); bm.free(); me.materials.append(M_ANT)
o = D.objects.new('Pošta · antene', me); col.objects.link(o)
print('pošta', round(pz, 2), 'krov', round(ptop, 2), 'stub vrh', round(btop + H + 3.5, 2))

# ================= blok uz parking s muralima ==============================================
remove_building('Zgrada w1080811905')
B = P([(-35.4,233.6),(-39.8,224.5),(-11.7,210.8),(-7.3,219.9)])
z0 = ground(B); FH = 2.9
prism('Blok uz parking · prizemlje', offset(B, -0.3), z0, z0 + 3.8, M_STAKLO)
prism('Blok uz parking · fasada', B, z0 + 3.8, z0 + 3.8 + 4 * FH + 0.5, M_BLOK)
# duga lica: (-39.8,224.5)->(-11.7,210.8) sjever i (-7.3,219.9)->(-35.4,233.6) jug
def face_boxes(a, b, nrm, z_lo, z_hi, seg, gap, m, name, depth=0.12, alt=None):
    a = Vector(a); b = Vector(b); d = (b - a); L = d.length; d.normalize()
    bm = bmesh.new(); n = int(L // seg)
    for i in range(n):
        if alt and i % alt[0] not in alt[1]: continue
        c = a + d * (seg * (i + 0.5) + (L - n * seg) / 2) + nrm * (depth / 2)
        g = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(seg - gap, depth, z_hi - z_lo), verts=g['verts'])
        bmesh.ops.rotate(bm, verts=g['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.atan2(d.y, d.x), 3, 'Z'))
        bmesh.ops.translate(bm, verts=g['verts'], vec=(c.x, c.y, (z_lo + z_hi) / 2))
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = D.objects.new(name, me); col.objects.link(o); return o
for (a, b), nsign in ((((-39.8, -224.5), (-11.7, -210.8)), 1), (((-7.3, -219.9), (-35.4, -233.6)), 1)):
    av = Vector(a); bv = Vector(b); dd = (bv - av).normalized(); nrm = Vector((dd.y, -dd.x))
    if (Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) + nrm - Vector((-23.5, -222.2))).length < \
       (Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) - Vector((-23.5, -222.2))).length: nrm = -nrm
    for f in range(4):
        zb = z0 + 3.8 + f * FH
        face_boxes(a, b, nrm, zb + 0.8, zb + 2.2, 2.8, 0.7, M_STAKLO, 'Blok uz parking · prozori %d' % f)
        face_boxes(a, b, nrm, zb + 0.05, zb + 0.85, 2.8, 0.0, M_OKER, 'Blok uz parking · paneli %d' % f, 0.18, alt=(3, (0, 1)))
top = z0 + 3.8 + 4 * FH + 0.5
prism('Blok uz parking · krov', offset(B, -0.2), top, top + 0.25, M_KROV)
bm = bmesh.new()
for k in range(5):
    x = -33 + k * 5.5 + random.uniform(-1, 1); y = -229 + k * 2.7 + random.uniform(-1, 1)
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.03, radius2=0.03, depth=2.5)
    bmesh.ops.translate(bm, verts=g['verts'], vec=(x, y, top + 1.25))
me = D.meshes.new('Blok uz parking · antene'); bm.to_mesh(me); bm.free(); me.materials.append(M_CELIK)
o = D.objects.new('Blok uz parking · antene', me); col.objects.link(o)

# murali (vodopad u sivim tonovima) na zabatnim zidovima - proceduralna slika
def mural_image(name, w=96, h=128):
    img = D.images.get(name) or D.images.new(name, w, h)
    px = [0.0] * (w * h * 4)
    streams = [random.uniform(0.15, 0.85) for _ in range(5)]
    for j in range(h):
        for i in range(w):
            u = i / w; v = j / h
            g = 0.45 + 0.12 * math.sin(u * 9 + v * 3)                  # stijene
            for s in streams:                                          # mlazovi vode
                dx = abs(u - s - 0.04 * math.sin(v * 12))
                if dx < 0.05: g = max(g, 0.92 - dx * 6)
            if v < 0.22: g = 0.62 + 0.25 * math.sin(u * 30) * (0.22 - v)  # pjena na dnu
            if v > 0.85: g = 0.80                                       # nebo
            g = min(1, max(0, g + random.uniform(-0.04, 0.04)))
            k = (j * w + i) * 4; px[k:k + 4] = [g, g, g * 1.02, 1.0]
    img.pixels = px; img.pack(); return img
MURAL = D.images.get('Mural vodopad') or mural_image('Mural vodopad')
M_MURAL = D.materials.get('Blok · mural') or D.materials.new('Blok · mural')
M_MURAL.use_nodes = True
nt = M_MURAL.node_tree; bsdf = nt.nodes.get('Principled BSDF')
tex = nt.nodes.get('Mural tex') or nt.nodes.new('ShaderNodeTexImage'); tex.name = 'Mural tex'; tex.image = MURAL
nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
for (a, b) in (((-39.8, -224.5), (-35.4, -233.6)), ((-11.7, -210.8), (-7.3, -219.9))):
    av = Vector(a); bv = Vector(b); d = bv - av; nrm = Vector((d.y, -d.x)).normalized()
    ctr = (av + bv) / 2
    if (ctr + nrm - Vector((-23.5, -222.2))).length < (ctr - Vector((-23.5, -222.2))).length: nrm = -nrm
    off = nrm * 0.06
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    zz0 = z0 + 3.8; zz1 = top - 0.2
    vs = [bm.verts.new((av.x + off.x, av.y + off.y, zz0)), bm.verts.new((bv.x + off.x, bv.y + off.y, zz0)),
          bm.verts.new((bv.x + off.x, bv.y + off.y, zz1)), bm.verts.new((av.x + off.x, av.y + off.y, zz1))]
    f = bm.faces.new(vs)
    for l, (uu, vv) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = (uu, vv)
    me = D.meshes.new('Blok uz parking · mural'); bm.to_mesh(me); bm.free(); me.materials.append(M_MURAL)
    o = D.objects.new('Blok uz parking · mural', me); col.objects.link(o)

# ================= ZiraatBank / Apoteka: žuta rotonda (w1080811874) ==========================
# Street View iz Ključke: ugaona zgrada istočno od Ključke, zakošeni ugao prema kružnom toku;
# žute trake s trakastim prozorima, zlatna staklena kupola nad rotondom, crveni pojas ZiraatBank.
remove_building('Zgrada w1080811874')
RP = P([(28.3,228.0),(18.7,231.8),(15.5,223.8),(15.8,221.1),(21.1,215.6),(23.9,216.7),(25.5,215.6),(30.8,216.8)])
RC = Vector((20.6, -221.4)); RR = 5.4
DRUM = [(RC.x + RR * math.cos(2 * math.pi * k / 28), RC.y + RR * math.sin(2 * math.pi * k / 28)) for k in range(28)]
rz = ground(RP + DRUM)
for nm, poly, ztop in (('zgrada', RP, 3.4 + 2 * 2.8), ('rotonda', DRUM, 3.4 + 2 * 2.8 + 0.6)):
    prism('ZiraatBank · %s prizemlje' % nm, offset(poly, -0.25), rz, rz + 3.4, M_STAKLO)
    prism('ZiraatBank · %s crveni pojas' % nm, offset(poly, 0.06), rz + 2.6, rz + 3.3, M_ROT_C)
    for k in range(2):
        zb = rz + 3.4 + k * 2.8
        prism('ZiraatBank · %s žuti pojas %d' % (nm, k), offset(poly, 0.04), zb, zb + 0.8, M_ROT_Z)
        prism('ZiraatBank · %s trakasti prozori %d' % (nm, k), poly, zb + 0.8, zb + 2.8, M_STAKLO)
    prism('ZiraatBank · %s vijenac' % nm, offset(poly, 0.15), rz + ztop, rz + ztop + 0.4, M_ROT_Z)
rt = rz + 3.4 + 2 * 2.8
prism('ZiraatBank · ravni krov', offset(RP, -0.2), rt + 0.05, rt + 0.3, M_KROV)
bm = bmesh.new()
g = bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=RR + 0.2, radius2=0.7, depth=3.4)
bmesh.ops.translate(bm, verts=g['verts'], vec=(RC.x, RC.y, rt + 1.0 + 1.7))
me = D.meshes.new('ZiraatBank · zlatna kupola'); bm.to_mesh(me); bm.free(); me.materials.append(M_ROT_K)
o = D.objects.new('ZiraatBank · zlatna kupola', me); col.objects.link(o)

# ================= bež stambena zgrada zapadno od Ključke (w1080811906) =====================
remove_building('Zgrada w1080811906')
M_BEZ = mat('Ključka · bež fasada', (0.80, 0.68, 0.52))
KP = P([(2.8,234.4),(-6.2,239.4),(-13.1,226.7),(-4.1,221.7)])
kz = ground(KP); FHk = 2.9
prism('Ključka 6 · prizemlje', offset(KP, -0.3), kz, kz + 3.6, M_STAKLO)
prism('Ključka 6 · fasada', KP, kz + 3.6, kz + 3.6 + 4 * FHk + 0.4, M_BEZ)
for i in range(4):
    a_, b_ = KP[i], KP[(i + 1) % 4]
    av = Vector(a_); bv = Vector(b_); dd = (bv - av).normalized(); nrm = Vector((dd.y, -dd.x))
    cc = Vector((sum(p[0] for p in KP) / 4, sum(p[1] for p in KP) / 4))
    if ((av + bv) / 2 + nrm - cc).length < ((av + bv) / 2 - cc).length: nrm = -nrm
    for f in range(4):
        zb = kz + 3.6 + f * FHk
        face_boxes(a_, b_, nrm, zb + 0.85, zb + 2.25, 2.6, 1.2, M_STAKLO, 'Ključka 6 · prozori %d' % f)
kt = kz + 3.6 + 4 * FHk + 0.4
prism('Ključka 6 · krov', offset(KP, 0.4), kt, kt + 0.35, M_KROV)

# ================= boje okolnih zgrada (vertex boje postojećih modela) =====================
def tint(zname, wall=None, roof=None):
    z = D.objects.get(zname)
    if not z: print('nema', zname); return
    for c in z.children:
        if c.type != 'MESH' or not c.data.materials: continue
        ca = c.data.color_attributes.get('Color')
        if not ca: continue
        mn = c.data.materials[0].name
        col_ = wall if mn == 'Material_0.001' else roof if mn == 'Material_1.001' else None
        if col_ is None: continue
        for d in ca.data: d.color = (*col_, 1.0)
        c.data.update()
SIVI_KROV = (0.30, 0.31, 0.33)
tint('Zgrada w1080811875', wall=(0.95, 0.82, 0.40), roof=SIVI_KROV)     # Square, žuta
tint('Zgrada w1080811873', wall=(0.90, 0.86, 0.78), roof=SIVI_KROV)
tint('Zgrada w1080811882', wall=(0.92, 0.89, 0.80), roof=SIVI_KROV)
tint('Zgrada w1080814779', wall=(0.92, 0.90, 0.84), roof=SIVI_KROV)
tint('Zgrada w226968683', wall=(0.92, 0.60, 0.50), roof=(0.55, 0.55, 0.55))   # lososova, istok
bpy.ops.wm.save_mainfile(); print('SAVED')
