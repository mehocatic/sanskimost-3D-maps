# Faza znamenitosti (generator): ručno rađene znamenitosti iz blender/Centar.blend.
# Džamija s dvorištem, Mahala (kuće u džematu, pekara, ugaone zgrade), Konzum, banke, stara
# pijaca, Plaza, Cvijet Srebrenice, parkinzi kod Konzuma, Šehidsko spomen-obilježje i
# Gradski most. Popis pravi faza centar (centar_znamenitosti.json); generator zgrada preskače
# njihove OSM id-ove. Na zapadnoj obali teren je isti kao stari, pa je pomak ~0; gdje se
# teren razlikuje, svaki objekat se pomjeri za razliku terena ispod njega.
# Gradski most: ploča se poravna na 2,6 m (Street View: 164 m cijelom dužinom).
import bpy, bmesh, os, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'faze'))
from zajedno import konfig, okvir, izlaz, putanja, log

D = bpy.data; sc = bpy.context.scene
k = konfig(); o = okvir(k); ZR = k['z_ref']
zn = json.load(open(izlaz(o['ime'], 'centar_znamenitosti.json'), encoding='utf-8'))
t = np.load(izlaz(o['ime'], 'teren.npz')); H = t['H'] - ZR; S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0'])
ct = np.load(izlaz(o['ime'], 'centar_teren.npz')); Hc = ct['Hc']
def razlika(x, y):
    """novi teren - stari teren ispod tačke (Blender x, y)"""
    i = int(round((-y - z0) / S)); j = int(round((x - x0) / S))
    if not (0 <= i < H.shape[0] and 0 <= j < H.shape[1]) or not np.isfinite(Hc[i, j]): return 0.0
    return float(H[i, j] - Hc[i, j])

# --- koja imena treba prenijeti --------------------------------------------------------------
x_a, x_b = o['x']; z_a, z_b = o['z']
def u_okviru(bx):
    return bx[0] < x_b and bx[1] > x_a and -bx[3] < z_b and -bx[2] > z_a
preskoci = set(k['znamenitosti'].get('preskoci_centar', [])) | {'Mahala i Hamzibegova'}     # zamijenjeno novim modulima
izbor = [e for e in zn if u_okviru(e['obuhvat']) and e['ime'] not in preskoci]
centar = putanja(k['izvori']['centar'])
korijeni = [e['ime'] for e in izbor if e['vrsta'] in ('korijen', 'zgrada')]
kolekcije = [e['ime'] for e in izbor if e['vrsta'] == 'kolekcija']
# 1. pročitaj hijerarhiju (roditelji, skriveni stari modeli) preko privremene veze na fajl
with bpy.data.libraries.load(centar, link=True) as (src, dst):
    dst.objects = list(src.objects)
veze = {ob.name: (ob.parent.name if ob.parent else None) for ob in D.objects if ob.library}
skriveni = {ob.name for ob in D.objects if ob.library and ob.hide_render}
for ob in [ob for ob in D.objects if ob.library]: D.objects.remove(ob)
for l in list(D.libraries): D.libraries.remove(l)
djeca = {}
for n, p in veze.items(): djeca.setdefault(p, []).append(n)
def sve_ispod(n):
    out = [n]
    for c in djeca.get(n, []):
        if c not in skriveni: out += sve_ispod(c)
    return out
imena = []
for n in korijeni: imena += sve_ispod(n)
# 2. učitaj (append) samo te objekte i kolekcije popravki
with bpy.data.libraries.load(centar, link=False) as (src, dst):
    dst.objects = imena; dst.collections = kolekcije
log('učitano objekata', len(imena), 'iz', len(korijeni), 'korijena i', len(kolekcije), 'kolekcije')

# --- smjesti u kolekcije i poravnaj visinu ---------------------------------------------------
KOL = D.collections.new('Iz Centar.blend'); sc.collection.children.link(KOL)
def obuhvat(objs):
    pts = [ob.matrix_world @ Vector(c) for ob in objs if ob.type == 'MESH' for c in ob.bound_box]
    if not pts: return None
    return (min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts))
def pomak_grupe(objs):
    bx = obuhvat(objs)
    if not bx: return 0.0
    v = [razlika(x, y) for x in np.linspace(bx[0], bx[1], 5) for y in np.linspace(bx[2], bx[3], 5)]
    return float(np.median(v))
pomaci = {}
for n in korijeni:
    if n not in D.objects: continue
    r = D.objects[n]; grupa = [D.objects[m] for m in sve_ispod(n) if m in D.objects]
    c = D.collections.new(n); KOL.children.link(c)
    for ob in grupa:
        for uc in list(ob.users_collection): uc.objects.unlink(ob)
        c.objects.link(ob)
    if n == 'Gradski most': continue
    d = pomak_grupe(grupa); pomaci[n] = round(d, 2)
    if abs(d) > 0.02: r.matrix_world = Matrix.Translation((0, 0, d)) @ r.matrix_world
for cn in [e['ime'] for e in izbor if e['vrsta'] == 'kolekcija']:
    c = D.collections.get(cn)
    if not c: continue
    if c.name not in [x.name for x in KOL.children]: KOL.children.link(c)
    for ob in c.objects:
        if ob.parent: continue
        d = pomak_grupe([ob])
        if abs(d) > 0.02: ob.matrix_world = Matrix.Translation((0, 0, d)) @ ob.matrix_world
# stare mreže cesta (cijeli grad u jednom objektu): zadrži samo dio na zapadnoj obali, gdje su
# usklađene s parkinzima i oznakama; ostatak karte ima ceste iz generatora
STARE_CESTE = ('Kolovoz · glavni pravci', 'Trotoari uz ulicu', 'Betonski ivičnjaci', 'Kolovoz · lokalne ulice',
               'Isprekidana središnja linija', 'Pješački prijelazi · zebra')
POD = [(x, -z) for x, z in k['teren']['iz_centra']['podrucje']]
def unutra(x, y):
    h = False
    for i in range(len(POD)):
        (ax, ay), (bx, by) = POD[i - 1], POD[i]
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay): h = not h
    return h
for n in STARE_CESTE:
    ob = D.objects.get(n)
    if not ob: continue
    bm_ = bmesh.new(); bm_.from_mesh(ob.data); mw = ob.matrix_world
    van = [f for f in bm_.faces if not unutra(*(mw @ f.calc_center_median()).xy)]
    bmesh.ops.delete(bm_, geom=van, context='FACES'); bm_.to_mesh(ob.data); bm_.free()
    ob.name = n + ' (zapadna obala)'
log('pomaci (m)', {k_[:24]: v for k_, v in pomaci.items() if abs(v) > 0.05} or 'svi ~0')

# --- Gradski most: ravna ploča na koti mosta -------------------------------------------------
most = D.objects.get('Gradski most')
if most:
    dijelovi = [ob for ob in most.children_recursive if ob.type == 'MESH']
    bm = bmesh.new()
    for ob in dijelovi:
        tb = bmesh.new(); tb.from_mesh(ob.data); tb.transform(ob.matrix_world)
        me = D.meshes.new('_t'); tb.to_mesh(me); tb.free(); bm.from_mesh(me); D.meshes.remove(me)
    MB = BVHTree.FromBMesh(bm)
    def os_y(x): return -(200 + (183 - 200) * (x + 138) / 85)
    prof = {}
    for xi in range(-215, -37):
        h = MB.ray_cast(Vector((xi, os_y(xi), 50)), Vector((0, 0, -1)))
        if h[0]: prof[xi] = h[0].z
    KOTA = k['most']['kota'] - ZR; X0 = -130; X1 = max(prof)
    def pz(x):
        x = min(max(x, min(prof)), X1); a = int(math.floor(x))
        while a not in prof and a > min(prof): a -= 1
        b = a + 1
        while b not in prof and b < X1: b += 1
        if b not in prof or b == a: return prof[a]
        return prof[a] + (prof[b] - prof[a]) * (x - a) / (b - a)
    Z0 = prof.get(X0, KOTA)
    def delta(x):
        if x <= X0: return 0.0
        return Z0 + (KOTA - Z0) * min(1.0, (x - X0) / (X1 - X0)) - pz(x)
    for ob in dijelovi:
        mw = ob.matrix_world; inv = mw.inverted()
        for v in ob.data.vertices:
            p = mw @ v.co; f = min(1.0, max(0.0, (p.z + 5.5) / 3.0)); p.z += delta(p.x) * f; v.co = inv @ p
        ob.data.update()
    log('Gradski most: ploča od', round(Z0, 2), 'do', round(KOTA, 2), '(istočni kraj prije', round(prof[X1], 2), ')')
print('SAVED')
