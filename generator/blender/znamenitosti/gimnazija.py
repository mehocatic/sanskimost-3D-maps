# Faza znamenitosti (generator): Srednja mješovita škola i Gimnazija s dvorištem i parkingom, po
# satelitu, Street Viewu i fotografiji: crvena fasada s bijelim trakama prozora, četverovodni krovovi
# od tamnog crijepa po krilima, natpis uz ulaz, ograda uz Prijedorsku, popločano dvorište, drveće, a
# iza škole (prema 17. VKB) parking s redovima auta i zelenim ostrvom s drvoredom.
import bpy, os, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, log
import kit

D = bpy.data; k = konfig(); K = k['gimnazija']
CRVENA = (0.46, 0.07, 0.05); BIJELA = (0.86, 0.85, 0.82); CRIJEP = (0.23, 0.08, 0.055); STAKLO = (0.10, 0.15, 0.21)
ZELENA = (0.10, 0.25, 0.13); SOKL = (0.30, 0.28, 0.27); ASFALT = (0.20, 0.20, 0.21); LINIJA = (0.85, 0.85, 0.82)
TRAVA = (0.24, 0.45, 0.12); PLOCE = (0.55, 0.47, 0.40); OGRADA = (0.05, 0.055, 0.06); IVICA = (0.62, 0.61, 0.58)
AUTA = [(0.05, 0.06, 0.08), (0.75, 0.76, 0.78), (0.52, 0.05, 0.05), (0.06, 0.14, 0.35), (0.22, 0.24, 0.27), (0.03, 0.18, 0.09)]
rnd = random.Random(17)

col = D.collections.new('Gimnazija'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0

# --- zgrada: krila su pravougaonici u vlastitim osama (u duž škole, v prema Prijedorskoj) ------------
ox, oz = K['ishodiste']; a = math.radians(K['ugao'])
U = Vector((math.cos(a), -math.sin(a))); V = Vector((-math.sin(a), -math.cos(a)))   # Blender (x, y)
O = Vector((ox, -oz))
def T(u, v): return O + U * u + V * v
z0 = min(zt(*T(u, v)) for w in K['krila'] for u in w[0] for v in w[1])
m = kit.Mreza('Gimnazija · zgrada')
def poly(pts, rgb): m.poly(pts, rgb)
def P(u, v, z): p = T(u, v); return (p.x, p.y, z0 + z)
H = 7.8

def unutar(u, v, osim):
    return any(i != osim and w[0][0] + 0.05 < u < w[0][1] - 0.05 and w[1][0] + 0.05 < v < w[1][1] - 0.05 for i, w in enumerate(K['krila']))

def zid(i, a_, b_):
    """fasada jednog zida krila, složena po poljima; polja koja padaju unutar drugog krila se preskaču"""
    d = Vector((b_[0] - a_[0], b_[1] - a_[1])); L = d.length; ud = d / L
    van = Vector((ud.y, -ud.x))
    br = max(1, int(round(L / 2.6))); w = L / br
    def traka(s0, s1, za, zb, rgb, istak=0.0):
        p = Vector(a_) + ud * s0 + van * istak; q = Vector(a_) + ud * s1 + van * istak
        A, B_, C, E = P(p.x, p.y, za), P(q.x, q.y, za), P(q.x, q.y, zb), P(p.x, p.y, zb)
        poly([A, B_, C, E], rgb); poly([E, C, B_, A], rgb)
    for j in range(br):
        s0, s1 = j * w, (j + 1) * w
        sred = Vector(a_) + ud * (s0 + s1) / 2 + van * 0.3
        if unutar(sred.x, sred.y, i): continue
        traka(s0, s1, -0.6, H, CRVENA)
        traka(s0, s1, -0.6, 0.55, SOKL, 0.05)
        for za, zb in ((1.35, 3.45), (4.85, 6.95)):
            traka(s0, s1, za - 0.15, zb + 0.15, BIJELA, 0.07)
            for t0, t1 in ((0.10, 0.47), (0.53, 0.90)): traka(s0 + w * t0, s0 + w * t1, za, zb, STAKLO, 0.11)
        traka(s0, s0 + 0.16, 0.55, H, BIJELA, 0.13)
        traka(s0, s1, H - 0.3, H + 0.05, BIJELA, 0.14)

for i, ((u0, u1), (v0, v1)) in enumerate(K['krila']):
    ug = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for j in range(4):
        a_, b_ = ug[j], ug[(j + 1) % 4]
        zid(i, a_, b_)
    # četverovodni krov sa strehom; sljeme duž dulje strane
    e = 0.6; u0, u1, v0, v1 = u0 - e, u1 + e, v0 - e, v1 + e
    du, dv = u1 - u0, v1 - v0; uz_u = du >= dv
    kraca = min(du, dv); rise = min(3.4, kraca * 0.24) + i * 0.03; ze = H + 0.02 + i * 0.012
    if uz_u: r0, r1 = (u0 + kraca / 2, (v0 + v1) / 2), (u1 - kraca / 2, (v0 + v1) / 2)
    else: r0, r1 = ((u0 + u1) / 2, v0 + kraca / 2), ((u0 + u1) / 2, v1 - kraca / 2)
    c = [P(u0, v0, ze), P(u1, v0, ze), P(u1, v1, ze), P(u0, v1, ze)]
    R0, R1 = P(*r0, ze + rise), P(*r1, ze + rise)
    plohe = [[c[0], c[1], R1, R0], [c[1], c[2], R1], [c[2], c[3], R0, R1], [c[3], c[0], R0]] if uz_u else \
            [[c[0], c[1], R0], [c[1], c[2], R1, R0], [c[2], c[3], R1], [c[3], c[0], R0, R1]]
    for f in plohe:
        n = (Vector(f[1]) - Vector(f[0])).cross(Vector(f[2]) - Vector(f[0]))
        poly(f if n.z > 0 else f[::-1], CRIJEP)

# zeleni donji dio na krajnjim zabatima, ulaz s nadstrešnicom i svjetlarnici na krovu
ang = math.atan2(U.y, U.x)
def kutija(u, v, z, su, sv, h, rgb):
    p = T(u, v); m.kutija(p.x, p.y, z0 + z, su, sv, h, ang, rgb)
(wa, wb), (ya, yb) = K['krila'][0]; kutija(wa - 0.1, (ya + yb) / 2, 0.0, 0.12, yb - ya - 0.4, 3.9, ZELENA)
(wa, wb), (ya, yb) = K['krila'][2]; kutija(wb + 0.1, (ya + yb) / 2, 0.0, 0.12, yb - ya - 0.4, 3.9, ZELENA)
ue, ve = K['ulaz']
kutija(ue, ve + 1.4, 3.55, 9.0, 2.8, 0.3, BIJELA)
for s in (-4.0, 4.0): kutija(ue + s, ve + 2.5, 0.0, 0.3, 0.3, 3.55, BIJELA)
kutija(ue, ve + 0.12, 0.0, 4.2, 0.1, 2.8, STAKLO)
for i in range(4): kutija(ue, ve + 3.0 + i * 0.45, 0.0, 7.0, 0.45, 0.6 - i * 0.14, IVICA)
for u in range(-38, -10, 4): kutija(u, -3.2, H + 2.05, 2.2, 2.6, 0.25, (0.30, 0.36, 0.42))
m.objekat(col, kit.mat_atribut('Gimnazija · fasada', 0.7))

# natpis uz ulaz, okrenut Prijedorskoj
t = D.curves.new('Gimnazija · natpis', 'FONT'); t.body = 'MJEŠOVITA SREDNJA ŠKOLA'; t.size = 0.62
t.align_x = 'CENTER'; t.align_y = 'CENTER'; t.extrude = 0.03
ob = D.objects.new('Gimnazija · natpis', t); col.objects.link(ob)
p = T(ue, ve + 2.84); ob.location = (p.x, p.y, z0 + 3.72)
ob.rotation_euler = (math.pi / 2, 0, math.atan2(V.x, -V.y))
t.materials.append(kit.mat_boja('Gimnazija · slova', (0.45, 0.03, 0.03), 0.5))

# --- dvorište: plato, parking, ostrvo, ograda, drveće ------------------------------------------------
d = kit.Mreza('Gimnazija · dvorište')
def pod(x0, y0, x1, y1, rgb, dz):
    nx = max(1, int((x1 - x0) / 3)); ny = max(1, int((y1 - y0) / 3))
    for i in range(nx):
        for j in range(ny):
            q = []
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                x = x0 + (x1 - x0) * (i + di) / nx; y = y0 + (y1 - y0) * (j + dj) / ny
                q.append((x, y, zt(x, y) + dz))
            d.poly(q, rgb)
def k_(x, y, z, sx, sy, h, rgb, a=0.0): d.kutija(x, y, zt(x, y) + z, sx, sy, h, a, rgb)
def traka_uv(ua, ub, va, vb, rgb, dz):
    nu = max(1, int((ub - ua) / 3)); nv = max(1, int((vb - va) / 3))
    for i in range(nu):
        for j in range(nv):
            q = []
            for di, dj in ((0, 0), (0, 1), (1, 1), (1, 0)):
                p = T(ua + (ub - ua) * (i + di) / nu, va + (vb - va) * (j + dj) / nv); q.append((p.x, p.y, zt(p.x, p.y) + dz))
            if (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[0])).z < 0: q.reverse()
            d.poly(q, rgb)
for ua, ub, va, vb in K['staze_uv']: traka_uv(ua, ub, va, vb, PLOCE, 0.10)

(xa, xb), (za, zb) = K['parking']['x'], K['parking']['z']
y0, y1 = -zb, -za
pod(xa, y0, xb, y1, ASFALT, 0.21)
for x, y, w, h in ((xa, (y0 + y1) / 2, 0.3, y1 - y0), (xb, (y0 + y1) / 2, 0.3, y1 - y0)):
    for i in range(int(h / 3)): k_(x, y0 + 3 * i + 1.5, 0.18, w, 3.0, 0.22, IVICA)
(oa, ob_) = K['parking']['ostrvo']
pod(oa, y0 + 4, ob_, y1 - 4, TRAVA, 0.30)
redovi = K['parking']['redovi']                          # [x reda, strana na koju gleda auto]
for x, s in redovi:
    y = y0 + 3.0
    while y < y1 - 3.0:
        k_(x, y, 0.23, 4.8, 0.12, 0.03, LINIJA)
        if y + 1.3 < y1 - 3.0 and rnd.random() < 0.66:
            c = rnd.choice(AUTA); yy = y + 1.3
            k_(x, yy, 0.45, 4.2, 1.8, 0.7, c); k_(x + s * 0.3, yy, 1.15, 2.1, 1.65, 0.6, STAKLO)
        y += 2.6

def ograda(a_, b_):
    L = (b_ - a_).length; n = max(1, int(L / 2.4)); an = math.atan2((b_ - a_).y, (b_ - a_).x)
    for i in range(n + 1):
        p = a_ + (b_ - a_) * (i / n); k_(p.x, p.y, 0.0, 0.18, 0.18, 1.45, OGRADA, an)
    for i in range(n):
        p = a_ + (b_ - a_) * ((i + 0.5) / n)
        for z in (0.35, 1.2): k_(p.x, p.y, z, L / n, 0.07, 0.09, OGRADA, an)
        for j in range(1, 6):
            q = a_ + (b_ - a_) * ((i + j / 6) / n); k_(q.x, q.y, 0.1, 0.05, 0.05, 1.3, OGRADA, an)
for linija in K['ograda']:
    for p, q in zip(linija[:-1], linija[1:]): ograda(Vector((p[0], -p[1])), Vector((q[0], -q[1])))
d.objekat(col, kit.mat_atribut('Gimnazija · dvorište', 0.85))

listopadno = [c for c in D.collections if c.name.startswith('Proto · listopadno')]
cetinar = D.collections.get('Proto · četinar')
for i, (x, z, vrsta, vel) in enumerate(K['stabla']):
    e = D.objects.new('Gimnazija · stablo %d' % i, None); e.instance_type = 'COLLECTION'
    e.instance_collection = cetinar if vrsta == 'c' else listopadno[i % len(listopadno)]
    e.location = (x, -z, zt(x, -z) - 0.1); e.scale = (vel, vel, vel); e.rotation_euler = (0, 0, i * 2.4)
    col.objects.link(e)
log('Gimnazija: krila %d, stabala %d | tlo %.2f' % (len(K['krila']), len(K['stabla']), z0))
