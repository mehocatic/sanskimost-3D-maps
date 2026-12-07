"""Blender scena preglednog sloja (cijela općina), pojednostavljeno: reljef, šume, vode, ceste, kućice.

blender -b --python-exit-code 1 --python generator/opcina/scena.py
Izlaz: generator/build/opcina/scena.blend (pločice zatim pravi generator/blender/plocice.py s OKVIR=opcina)
Ceste, potoci i kuće namjerno su šire od stvarnih, da se vide na 4 m po pikselu.
Visine nisu preuveličane: sloj se mora poklopiti s već renderovanim gradom.
"""
import bpy, bmesh, math, os, sys
import numpy as np
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

k = konfig(); o = okvir(k, 'opcina'); ZR = k['z_ref']
t = np.load(izlaz('opcina', 'teren.npz')); H = t['H'].astype(float) - ZR; C = t['C']
S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0'])
pod = citaj(izlaz('opcina', 'podaci.json'))
ny, nx = H.shape
rnd = np.random.default_rng(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; D = bpy.data
def kolekcija(ime):
    c = D.collections.new(ime); sc.collection.children.link(c); return c


def h_at(x, z):
    fx = (x - x0) / S; fz = (z - z0) / S
    j = min(max(int(fx), 0), nx - 2); i = min(max(int(fz), 0), ny - 2)
    u = min(max(fx - j, 0), 1); v = min(max(fz - i, 0), 1)
    return float(H[i, j] * (1 - u) * (1 - v) + H[i, j + 1] * u * (1 - v) + H[i + 1, j] * (1 - u) * v + H[i + 1, j + 1] * u * v)
kit.h_at = h_at

# --- teren s bojama pokrivača ---------------------------------------------------------------
xs = x0 + np.arange(nx) * S; zs = z0 + np.arange(ny) * S
co = np.zeros((ny, nx, 3), np.float32)
co[..., 0] = xs[None, :]; co[..., 1] = -zs[:, None]; co[..., 2] = H
idx = np.arange(nx * ny).reshape(ny, nx)
a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c_ = idx[1:, 1:].ravel(); d_ = idx[1:, :-1].ravel()
me = D.meshes.new('Teren'); me.vertices.add(nx * ny); me.vertices.foreach_set('co', co.ravel())
nq = len(a)
me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', np.c_[a, d_, c_, b].ravel())
me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4)); me.polygons.foreach_set('loop_total', np.full(nq, 4))
me.update(calc_edges=True)
# iste boje tla kao u gradu (generator/blender/scena.py), da se slojevi ne razlikuju po tonu
BOJE = {10: (0.22, 0.40, 0.16), 20: (0.27, 0.46, 0.17), 30: (0.36, 0.55, 0.22), 40: (0.40, 0.45, 0.17),
        50: (0.45, 0.57, 0.29), 60: (0.60, 0.54, 0.42), 80: (0.24, 0.45, 0.48), 90: (0.30, 0.46, 0.28)}
POLJA = [(0.27, 0.22, 0.09), (0.43, 0.43, 0.16), (0.40, 0.52, 0.18), (0.31, 0.58, 0.16), (0.23, 0.42, 0.13)]
col = np.zeros((ny, nx, 4), np.float32); col[..., :3] = (0.36, 0.55, 0.22); col[..., 3] = 1
for kl, boja in BOJE.items(): col[C == kl, :3] = boja
# polja u više boja: blokovi od ~150 m
ton = rnd.choice(len(POLJA), (ny // 6 + 1, nx // 6 + 1), p=(0.10, 0.20, 0.30, 0.22, 0.18))
ton = np.repeat(np.repeat(ton, 6, 0), 6, 1)[:ny, :nx]
otvoreno = (C == 40) | (C == 30)
col[otvoreno, :3] = 0.45 * col[otvoreno, :3] + 0.55 * np.array(POLJA, np.float32)[ton[otvoreno]]
col[..., :3] *= (1 + rnd.normal(0, 0.035, (ny, nx)))[..., None]
ca = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col.ravel())
for p in me.polygons: p.use_smooth = True
C_TER = kolekcija('Teren')
mat_tla = kit.mat_atribut('Teren · pokrivač', 0.95)      # isti materijal trave kao u gradu
ter = D.objects.new('Teren', me); C_TER.objects.link(ter); me.materials.append(mat_tla)

# ivica makete
bm = bmesh.new(); dno = float(H.min()) - 150
rubovi = [[(x, zs[0]) for x in xs], [(xs[-1], z) for z in zs], [(x, zs[-1]) for x in xs[::-1]], [(xs[0], z) for z in zs[::-1]]]
for r in rubovi:
    for (ax, az), (bx, bz) in zip(r[:-1], r[1:]):
        bm.faces.new([bm.verts.new(v) for v in ((ax, -az, dno), (bx, -bz, dno), (bx, -bz, h_at(bx, bz)), (ax, -az, h_at(ax, az)))])
mr = D.meshes.new('Ivica'); bm.to_mesh(mr); bm.free(); mr.materials.append(kit.mat_boja('Ivica makete', (0.42, 0.33, 0.24)))
C_TER.objects.link(D.objects.new('Ivica', mr))

# --- trake koje prate teren (rijeke, ceste) -------------------------------------------------
def guste(p, korak=25.0):
    out = [tuple(p[0])]
    for (ax, az), (bx, bz) in zip(p[:-1], p[1:]):
        n = max(1, math.ceil(math.hypot(bx - ax, bz - az) / korak))
        out += [(ax + (bx - ax) * i / n, az + (bz - az) * i / n) for i in range(1, n + 1)]
    return out


def traka(m, p, sirina, dignuto, boja):
    p = guste(p); lijevo, desno = [], []
    for i, (x, z) in enumerate(p):
        ax, az = p[max(0, i - 1)]; bx, bz = p[min(len(p) - 1, i + 1)]
        dx, dz = bx - ax, bz - az; d = math.hypot(dx, dz) or 1.0
        nx_, nz_ = -dz / d * sirina / 2, dx / d * sirina / 2
        for strana, lista in ((1, lijevo), (-1, desno)):
            px, pz = x + strana * nx_, z + strana * nz_
            lista.append((px, -pz, max(h_at(px, pz), h_at(x, z)) + dignuto))
    for i in range(len(p) - 1):
        m.poly([lijevo[i], desno[i], desno[i + 1], lijevo[i + 1]][::-1], boja)


def u_okviru(x, z):
    return xs[0] <= x <= xs[-1] and zs[0] <= z <= zs[-1]


def isjeci(p):
    dij, cur = [], []
    for x, z in p:
        if u_okviru(x, z): cur.append((x, z))
        else:
            if len(cur) > 1: dij.append(cur)
            cur = []
    if len(cur) > 1: dij.append(cur)
    return dij


C_VOD = kolekcija('Voda'); vm = kit.Mreza('Vode')
for w in pod['vode']:
    sir = 48.0 if w['ime'] == 'Sana' else 22.0 if w['v'] == 'river' else 9.0
    for p in isjeci(w['t']): traka(vm, p, sir, 1.2, (0.24, 0.50, 0.52))
vo = vm.objekat(C_VOD, kit.mat_atribut('Opcina · voda', 0.12))

CESTE = {'trunk': (22, (0.20, 0.20, 0.21)), 'primary': (22, (0.20, 0.20, 0.21)), 'secondary': (18, (0.22, 0.22, 0.23)),
         'tertiary': (15, (0.26, 0.26, 0.27)), 'unclassified': (10, (0.50, 0.48, 0.43)), 'residential': (9, (0.52, 0.50, 0.45)),
         'track': (6, (0.62, 0.54, 0.38))}
C_CES = kolekcija('Ceste'); cm = kit.Mreza('Ceste')
for c in sorted(pod['ceste'], key=lambda c: CESTE.get(c['v'], (0,))[0]):
    if c['v'] not in CESTE: continue
    sir, boja = CESTE[c['v']]
    for p in isjeci(c['t']): traka(cm, p, sir, 2.0 + sir * 0.03, boja)
cm.objekat(C_CES, mat_tla)

# --- kuće: pravi položaj i smjer, malo uvećane ----------------------------------------------
C_ZG = kolekcija('Kuce'); zm = kit.Mreza('Kuce')
KROVOVI = [(0.55, 0.14, 0.08), (0.45, 0.10, 0.06), (0.62, 0.22, 0.10), (0.30, 0.16, 0.12), (0.22, 0.22, 0.24)]
for n, p in enumerate(pod['zgrade']):
    pts = np.array(p[:-1] if p[0] == p[-1] else p, float)
    cx, cz = pts.mean(0)
    if not u_okviru(cx, cz): continue
    e = np.roll(pts, -1, 0) - pts
    ex, ez = e[np.argmax((e ** 2).sum(1))]
    ang = math.atan2(-ez, ex); ca_, sa_ = math.cos(ang), math.sin(ang)
    lok = np.c_[pts[:, 0] - cx, -(pts[:, 1] - cz)] @ np.array([[ca_, -sa_], [sa_, ca_]])
    sx, sy = np.ptp(lok, axis=0)
    sx = max(sx * 1.25, 12.0); sy = max(sy * 1.25, 9.0)
    z = h_at(cx, cz)
    zm.kutija(cx, -cz, z - 2, sx, sy, 8.0, ang, (0.82, 0.78, 0.68), dno=False)
    def pt(u, v, h): return (cx + u * ca_ - v * sa_, -cz + u * sa_ + v * ca_, z + h)
    u, v = sx / 2 + 0.6, sy / 2 + 0.6; boja = KROVOVI[n % len(KROVOVI)]
    zm.poly([pt(-u, -v, 6), pt(u, -v, 6), pt(u, 0, 11), pt(-u, 0, 11)], boja)
    zm.poly([pt(u, v, 6), pt(-u, v, 6), pt(-u, 0, 11), pt(u, 0, 11)], boja)
    zm.poly([pt(u, -v, 6), pt(u, v, 6), pt(u, 0, 11)], (0.76, 0.72, 0.62))
    zm.poly([pt(-u, v, 6), pt(-u, -v, 6), pt(-u, 0, 11)], (0.76, 0.72, 0.62))
zm.objekat(C_ZG, mat_tla)

# --- šuma: jedna krošnja po ćeliji mreže, kao instance --------------------------------------
protos = kolekcija('Prototipovi')
NIJANSE = [(0.25, 0.50, 0.10), (0.17, 0.41, 0.09), (0.34, 0.58, 0.13), (0.11, 0.30, 0.08), (0.19, 0.46, 0.12)]
vrste = []
for i, boja in enumerate(NIJANSE):
    c = D.collections.new('Krosnja %d' % i); protos.children.link(c)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=(1, 1, 0.85), verts=bm.verts)
    m_ = D.meshes.new('Krosnja %d' % i); bm.to_mesh(m_); bm.free(); m_.materials.append(kit.mat_boja('Krosnja %d' % i, boja, 0.9))
    c.objects.link(D.objects.new('Krosnja %d' % i, m_)); vrste.append(c)
sc.view_layers[0].layer_collection.children['Prototipovi'].exclude = True
zauzeto = np.zeros((ny, nx), bool)
for c in pod['ceste'] + pod['vode']:
    for p in isjeci(c['t']):
        for x, z in guste(p, 12.0): zauzeto[min(ny - 1, int((z - z0) / S + 0.5)), min(nx - 1, int((x - x0) / S + 0.5))] = True
suma = ((C == 10) & ~zauzeto & (rnd.random((ny, nx)) < 0.8)) | ((C == 20) & ~zauzeto & (rnd.random((ny, nx)) < 0.25))
ii, jj = np.nonzero(suma)
px = x0 + jj * S + rnd.uniform(-9, 9, len(ii)); pz = z0 + ii * S + rnd.uniform(-9, 9, len(ii))
px = np.clip(px, xs[0], xs[-1]); pz = np.clip(pz, zs[0], zs[-1])
vel = rnd.uniform(11, 18, len(ii)); vel[C[ii, jj] == 20] *= 0.6
koja = rnd.integers(0, len(vrste), len(ii))
C_SUM = kolekcija('Suma')
for v, proto in enumerate(vrste):
    tacke = [(float(px[n]), float(-pz[n]), h_at(px[n], pz[n]) + float(vel[n]) * 0.3, float(vel[n]), float(n % 7))
             for n in np.nonzero(koja == v)[0]]
    kit.instance_na_tackama(C_SUM, 'Suma %d' % v, tacke, proto)
log('krosnje', len(ii), '| kuce', len(pod['zgrade']))

kit.svjetlo(sc, k['sunce'])
bpy.ops.wm.save_as_mainfile(filepath=izlaz('opcina', 'scena.blend'))
log('spremljeno')
