"""Faza 5 - Blender scena iz pripremljenih podataka (pokreće se bez prozora).

blender -b --python-exit-code 1 --python pipeline/blender/scena.py

Čita pipeline/build/<okvir>/{podaci,ceste,okolina}.json i teren.npz, gradi:
teren (s bojama pokrivača i ivicom makete), vodu, ceste, trotoare, staze, oznake, most,
zgrade (iz kompleta dijelova, zgrade.py), stabla i rasvjetu kao instance, sunce, nebo i kamere.
Izlaz: pipeline/build/<okvir>/scena.blend
"""
import bpy, bmesh, math, os, sys, json, random, hashlib
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zajedno import konfig, okvir, izlaz, citaj, log
import zgrade as ZG
import kit

k = konfig(); o = okvir(k); ZR = k['z_ref']
pod = citaj(izlaz(o['ime'], 'podaci.json')); ceste = citaj(izlaz(o['ime'], 'ceste.json'))
ok = citaj(izlaz(o['ime'], 'okolina.json'))
t = np.load(izlaz(o['ime'], 'teren.npz')); H = t['H'].astype(float) - ZR; C = t['C']
S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0']); KL = json.loads(str(t['klase']))
WZ = float(t['nivo_vode']) - ZR

# --- prazna scena ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.name = 'Sanski Most'
D = bpy.data
def kolekcija(ime, roditelj=None):
    c = D.collections.new(ime); (roditelj or sc.collection).children.link(c); return c

def h_at(x, z):
    """visina terena (Blender Z) u lokalnim koordinatama, bilinearno"""
    fx = (x - x0) / S; fz = (z - z0) / S
    j = min(max(int(fx), 0), H.shape[1] - 2); i = min(max(int(fz), 0), H.shape[0] - 2)
    u = min(max(fx - j, 0), 1); v = min(max(fz - i, 0), 1)
    return (H[i, j] * (1 - u) * (1 - v) + H[i, j + 1] * u * (1 - v) + H[i + 1, j] * (1 - u) * v + H[i + 1, j + 1] * u * v)
kit.h_at = h_at

# --- teren --------------------------------------------------------------------------------------
BOJE_TLA = {'trava': (0.50, 0.63, 0.32), 'voda': (0.30, 0.38, 0.33), 'park': (0.44, 0.63, 0.29),
            'suma': (0.31, 0.47, 0.22), 'asfalt': (0.45, 0.45, 0.45), 'njiva': (0.68, 0.67, 0.40),
            'groblje': (0.55, 0.62, 0.44), 'igraliste': (0.40, 0.60, 0.33), 'cesta': (0.42, 0.42, 0.42),
            'zgrada': (0.58, 0.57, 0.52), 'naselje': (0.56, 0.64, 0.38), 'pijesak': (0.82, 0.77, 0.60)}
inv = {v: kk for kk, v in KL.items()}
ny, nx = H.shape
rnd = np.random.default_rng(5)
xs = x0 + np.arange(nx) * S; zs = z0 + np.arange(ny) * S
co = np.zeros((ny, nx, 3), np.float32)
co[..., 0] = xs[None, :]; co[..., 1] = -zs[:, None]; co[..., 2] = H
quad = []
idx = np.arange(nx * ny).reshape(ny, nx)
a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c_ = idx[1:, 1:].ravel(); d_ = idx[1:, :-1].ravel()
me = D.meshes.new('Teren')
me.vertices.add(nx * ny); me.vertices.foreach_set('co', co.ravel())
nq = len(a)
# Y = -z, pa je red i+1 južnije: redoslijed a, d, c, b daje normalu prema gore
loops = np.c_[a, d_, c_, b].ravel()
me.loops.add(nq * 4); me.loops.foreach_set('vertex_index', loops)
me.polygons.add(nq); me.polygons.foreach_set('loop_start', np.arange(0, nq * 4, 4)); me.polygons.foreach_set('loop_total', np.full(nq, 4))
me.update(calc_edges=True)
col_v = np.zeros((ny, nx, 4), np.float32); col_v[..., 3] = 1
for kl, ime in inv.items():
    m = C == kl
    col_v[m, :3] = BOJE_TLA.get(ime, (0.5, 0.6, 0.35))
col_v[..., :3] *= (1 + rnd.normal(0, 0.035, (ny, nx)))[..., None]
ca = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col_v.ravel())
for p in me.polygons: p.use_smooth = True
C_TER = kolekcija('Teren')
ter = D.objects.new('Teren', me); C_TER.objects.link(ter); ter.data.materials.append(kit.mat_atribut('Teren · pokrivač', 0.95))
# ivica makete
bm = bmesh.new(); dno = float(H.min()) - 6
rubovi = [[(x, z0) for x in xs], [(x1, z) for x1 in [xs[-1]] for z in zs], [(x, zs[-1]) for x in xs[::-1]], [(xs[0], z) for z in zs[::-1]]]
for r in rubovi:
    for (ax, az), (bx, bz) in zip(r[:-1], r[1:]):
        v = [bm.verts.new((ax, -az, dno)), bm.verts.new((bx, -bz, dno)), bm.verts.new((bx, -bz, h_at(bx, bz))), bm.verts.new((ax, -az, h_at(ax, az)))]
        bm.faces.new(v)
mr = D.meshes.new('Ivica makete'); bm.to_mesh(mr); bm.free(); mr.materials.append(kit.mat_boja('Ivica makete', (0.42, 0.33, 0.24)))
o_iv = D.objects.new('Ivica makete', mr); C_TER.objects.link(o_iv)

# --- voda ---------------------------------------------------------------------------------------
vm = (C == KL['voda'])
for _ in range(2):   # proširi masku za 2 ćelije (voda ide malo pod obalu)
    g = vm.copy(); g[1:] |= vm[:-1]; g[:-1] |= vm[1:]; g[:, 1:] |= vm[:, :-1]; g[:, :-1] |= vm[:, 1:]; vm = g
bm = bmesh.new(); vid = {}
def vv(i, j):
    if (i, j) not in vid: vid[(i, j)] = bm.verts.new((x0 + j * S, -(z0 + i * S), WZ))
    return vid[(i, j)]
for i, j in zip(*np.nonzero(vm[:-1, :-1])):
    bm.faces.new((vv(i, j), vv(i + 1, j), vv(i + 1, j + 1), vv(i, j + 1)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    if f.normal.z < 0: f.normal_flip()
mv = D.meshes.new('Sana'); bm.to_mesh(mv); bm.free(); mv.materials.append(kit.mat_voda())
C_VOD = kolekcija('Voda'); C_VOD.objects.link(D.objects.new('Sana', mv))

