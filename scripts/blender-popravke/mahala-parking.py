"""Parking u Mahali od džamije do Plaze, prema satelitskom snimku (nov 2026).
Auta se parkiraju paralelno uz istočnu ivicu (strana pijace), u nastavku postojeće
parking trake uz Plazu (počinje kod y -458). Oznake su iste kao u Hamzibegovoj uz pijacu:
poprečna crta na granici mjesta i T-glava 2 m od ivice.
"""
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = bpy.data; DOWN = Vector((0, 0, -1))
NAME = 'Parking u Mahali od džamije do Plaze'
o = D.objects.get(NAME)
if o: me = o.data; D.objects.remove(o, do_unlink=True); D.meshes.remove(me)


def bvh_of(objs):
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = D.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); D.meshes.remove(me)
    return BVHTree.FromBMesh(bm)


ROAD = bvh_of([D.objects['Kolovoz · lokalne ulice']])
UNDER = bvh_of([D.objects['Teren i ulice'], D.objects['Ulične oznake']])
ZEBRA = bvh_of([D.objects['Pješački prijelazi · zebra']])


def hz(B, x, y):
    h = B.ray_cast(Vector((x, y, 80)), DOWN); return h[0].z if h[0] else None


# osovina Mahale iz OSM-a (public/data/city.json), od džamije prema Plazi
CL = [(-176.66, -346.98), (-176.52, -352.92), (-175.99, -364.06), (-174.19, -384.98), (-171.26, -399.31),
      (-166.9, -411.77), (-157.05, -433.26), (-144.71, -460.17)]
Y_START, Y_END = -354.5, -455.0     # iza ulaza Hamzibegove kod džamije / do trake uz Plazu
samples = []
for (ax, ay), (bx, by) in zip(CL, CL[1:]):
    a, b = Vector((ax, ay)), Vector((bx, by)); L = (b - a).length; d = (b - a) / L
    n = Vector((-d.y, d.x))
    if n.x < 0: n = -n                     # istočna strana
    k = 0.0
    while k < L:
        p = a + d * k
        if Y_END < p.y < Y_START:
            t = 0.0
            while t < 9 and hz(ROAD, *(p + n * t)) is not None: t += 0.05
            samples.append((p + n * (t - 0.05), -n, d, t))   # rub, normala prema osovini, smjer, udaljenost ruba
        k += 0.5

# odbaci mjesta gdje se kolovoz širi na istok (ulazi, bočne ulice) ili gdje je zebra
widths = sorted(w for *_, w in samples); med = widths[len(widths) // 2]


def ok(s):
    e, n, d, w = s
    if abs(w - med) > 1.2: return False
    return all(hz(ZEBRA, *(e + n * t + d * u)) is None for t in (0.3, 1.2, 2.2) for u in (-3, 0, 3))


runs, cur = [], []
for s in samples:
    if ok(s): cur.append(s)
    elif cur: runs.append(cur); cur = []
if cur: runs.append(cur)

pb = bmesh.new()


def quad(pts):                          # kolovoz ima poprečni nagib: visina po svakoj tački
    pb.faces.new([pb.verts.new((p.x, p.y, zat(p))) for p in pts])


def zat(p):
    r = hz(ROAD, p.x, p.y); return (r if r is not None else (hz(UNDER, p.x, p.y) or 2)) + 0.012


BAY = 5.5; total_bays = 0
for seg in runs:
    acc = [0.0]
    for s0, s1 in zip(seg, seg[1:]): acc.append(acc[-1] + (s1[0] - s0[0]).length)
    nb = int(acc[-1] // BAY)
    if nb < 1: continue

    def at(dist):
        for i in range(len(acc) - 1):
            if acc[i] <= dist <= acc[i + 1]:
                t = (dist - acc[i]) / ((acc[i + 1] - acc[i]) or 1)
                return seg[i][0].lerp(seg[i + 1][0], t), seg[i][1], seg[i][2]
        return seg[-1][:3]
    start = (acc[-1] - nb * BAY) / 2
    for i in range(nb + 1):
        e, n, d = at(start + i * BAY)
        a = e + n * 0.15; b = e + n * 2.15
        quad([a - d * 0.05, a + d * 0.05, b + d * 0.05, b - d * 0.05])
        quad([b - n * 0.05 - d * 0.35, b - n * 0.05 + d * 0.35, b + n * 0.05 + d * 0.35, b + n * 0.05 - d * 0.35])
    total_bays += nb
pb.normal_update()
for f in pb.faces:
    if f.normal.z < 0: f.normal_flip()
me = D.meshes.new(NAME); pb.to_mesh(me); pb.free(); me.materials.append(D.materials['Oznake · bijela prometna boja'])
col = D.objects['Parking uz pijacu u Hamzibegovoj'].users_collection[0]
o = D.objects.new(NAME, me); col.objects.link(o)
print('MAHALA rub od osovine', round(med, 2), 'dionice', [round(len(r) * 0.5, 1) for r in runs], 'mjesta', total_bays)
bpy.ops.wm.save_mainfile(); print('SAVED')
