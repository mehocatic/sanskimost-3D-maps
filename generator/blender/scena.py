"""Faza 5 - Blender scena iz pripremljenih podataka (pokreće se bez prozora).

blender -b --python-exit-code 1 --python generator/blender/scena.py

Čita generator/build/<okvir>/{podaci,ceste,okolina}.json i teren.npz, gradi:
teren (s bojama pokrivača i ivicom makete), vodu, ceste, trotoare, staze, oznake, most,
zgrade (iz kompleta dijelova, zgrade.py), stabla i rasvjetu kao instance, sunce, nebo i kamere.
Izlaz: generator/build/<okvir>/scena.blend
"""
import bpy, bmesh, math, os, sys, json, random, hashlib
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zajedno import konfig, okvir, izlaz, citaj, log, putanja
import zgrade as ZG
import kit

k = konfig(); o = okvir(k); ZR = k['z_ref']
pod = citaj(izlaz(o['ime'], 'podaci.json')); ceste = citaj(izlaz(o['ime'], 'ceste.json'))
ok = citaj(izlaz(o['ime'], 'okolina.json'))
t = np.load(izlaz(o['ime'], 'teren.npz')); H = t['H'].astype(float) - ZR; C = t['C']
S = float(t['korak']); x0 = float(t['x0']); z0 = float(t['z0']); KL = json.loads(str(t['klase']))
WZ = float(t['nivo_vode']) - ZR
HV = t['Hv'].astype(float) - ZR if 'Hv' in t.files else H      # tlo kakvo se vidi (iza zidova uz Sanu)
WG = (t['W'] - ZR) if 'W' in t.files else np.full(H.shape, WZ)   # nivo vode po ćeliji (pad rijeke)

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
    return (HV[i, j] * (1 - u) * (1 - v) + HV[i, j + 1] * u * (1 - v) + HV[i + 1, j] * (1 - u) * v + HV[i + 1, j + 1] * u * v)
kit.h_at = h_at

# --- teren --------------------------------------------------------------------------------------
BOJE_TLA = {'trava': (0.36, 0.55, 0.22), 'voda': (0.26, 0.34, 0.30), 'park': (0.30, 0.52, 0.19),
            'suma': (0.22, 0.40, 0.16), 'asfalt': (0.40, 0.40, 0.40), 'njiva': (0.40, 0.45, 0.17),
            'groblje': (0.42, 0.54, 0.32), 'igraliste': (0.30, 0.55, 0.25), 'cesta': (0.13, 0.13, 0.135),
            'zgrada': (0.52, 0.50, 0.45), 'naselje': (0.45, 0.57, 0.29), 'pijesak': (0.80, 0.74, 0.55), 'makadam': (0.60, 0.54, 0.42)}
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
# polja u više boja (smeđe, žute i zelene njive) i tamno tlo ispod krošnji (okolina.py -> tlo.npz)
tlo_ = np.load(izlaz(o['ime'], 'tlo.npz'))
POLJA = {1: (0.27, 0.22, 0.09), 2: (0.43, 0.43, 0.16), 3: (0.40, 0.52, 0.18), 4: (0.31, 0.58, 0.16), 5: (0.23, 0.42, 0.13)}
otvoreno = (C == KL['trava']) | (C == KL['njiva'])
polja = col_v[..., :3].copy()
for t_, boja_ in POLJA.items():
    m = otvoreno & (tlo_['ton'] == t_)
    polja[m] = 0.35 * polja[m] + 0.65 * np.array(boja_, np.float32)
for _ in range(2):                      # blago zaglađene međe, bez stepenica mreže
    p_ = polja.copy()
    p_[1:] += polja[:-1]; p_[:-1] += polja[1:]; p_[:, 1:] += polja[:, :-1]; p_[:, :-1] += polja[:, 1:]
    broj = np.full((ny, nx, 1), 5.0, np.float32); broj[0] -= 1; broj[-1] -= 1; broj[:, 0] -= 1; broj[:, -1] -= 1
    polja = p_ / broj
col_v[..., :3] = np.where(otvoreno[..., None], polja, col_v[..., :3])
zelene = otvoreno | (C == KL['suma']) | (C == KL['park']) | (C == KL['naselje'])
u_ = np.where(zelene, np.clip(tlo_['sjena'] * 1.3, 0, 1) * 0.8, 0)[..., None]
col_v[..., :3] = col_v[..., :3] * (1 - u_) + np.array((0.09, 0.22, 0.07), np.float32) * u_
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
def glatka_voda(bm, F, nivo, razina=0.5):
    """površina vode kao izolinija polja F (marching squares): rub je glatki luk, a ne stepenice ćelija"""
    g = F.astype(np.float64) - razina; vid = {}
    def tacka(i, j):
        if (i, j) not in vid: vid[(i, j)] = bm.verts.new((x0 + j * S, -(z0 + i * S), float(nivo[i, j])))
        return vid[(i, j)]
    def rub(p, q):
        key = (p, q) if p < q else (q, p)
        if key not in vid:
            gp, gq = g[p], g[q]; t = gp / (gp - gq)
            vid[key] = bm.verts.new((x0 + (p[1] + t * (q[1] - p[1])) * S, -(z0 + (p[0] + t * (q[0] - p[0])) * S),
                                     float(nivo[p] + t * (nivo[q] - nivo[p]))))
        return vid[key]
    neg = g < 0
    n = neg[:-1, :-1].astype(np.int8) + neg[1:, :-1] + neg[:-1, 1:] + neg[1:, 1:]
    for i, j in zip(*np.nonzero(n == 4)):
        bm.faces.new((tacka(i, j), tacka(i + 1, j), tacka(i + 1, j + 1), tacka(i, j + 1)))
    for i, j in zip(*np.nonzero((n > 0) & (n < 4))):
        ugao = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; poly = []
        for a_, b_ in zip(ugao, ugao[1:] + ugao[:1]):
            if neg[a_]: poly.append(tacka(*a_))
            if neg[a_] != neg[b_]: poly.append(rub(a_, b_))
        if len(poly) >= 3:
            try: bm.faces.new(poly)
            except ValueError: pass
bm = bmesh.new()
if 'F' in t.files:
    glatka_voda(bm, t['F'], np.broadcast_to(WG, H.shape) + 0.42, 0.2)   # lice vode tik iznad obale: rub = tačno izolinija
else:
    vm = (C == KL['voda'])
    for _ in range(2):   # proširi masku za 2 ćelije (voda ide malo pod obalu)
        g = vm.copy(); g[1:] |= vm[:-1]; g[:-1] |= vm[1:]; g[:, 1:] |= vm[:, :-1]; g[:, :-1] |= vm[:, 1:]; vm = g
    vid = {}
    def vv(i, j):
        if (i, j) not in vid: vid[(i, j)] = bm.verts.new((x0 + j * S, -(z0 + i * S), float(WG[min(i, WG.shape[0] - 1), min(j, WG.shape[1] - 1)])))
        return vid[(i, j)]
    for i, j in zip(*np.nonzero(vm[:-1, :-1])):
        bm.faces.new((vv(i, j), vv(i + 1, j), vv(i + 1, j + 1), vv(i, j + 1)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces:
    if f.normal.z < 0: f.normal_flip()
mv = D.meshes.new('Sana'); bm.to_mesh(mv); bm.free()
# Boja se računa prema udaljenosti do obale, kao u oštrom sloju.
broj_lica = [0] * len(mv.edges)
for poligon in mv.polygons:
    for petlja in poligon.loop_indices:
        broj_lica[mv.loops[petlja].edge_index] += 1
obala = {v for brid, broj in zip(mv.edges, broj_lica) if broj == 1 for v in brid.vertices}
if obala:
    stablo = KDTree(len(obala))
    for i, v in enumerate(obala):
        stablo.insert(mv.vertices[v].co, i)
    stablo.balance()
    boje = mv.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT')
    for v in mv.vertices:
        _, _, udaljenost = stablo.find(v.co)
        boje.data[v.index].color = (*kit.voda_boja(udaljenost), 1.0)
    mv.materials.append(kit.mat_voda_dubina())
else:
    mv.materials.append(kit.mat_voda())
C_VOD = kolekcija('Voda'); C_VOD.objects.link(D.objects.new('Sana', mv))

# --- ceste ---------------------------------------------------------------------------------------
C_CES = kolekcija('Ceste')
GLAVNE = ('primary', 'secondary', 'tertiary', 'primary_link', 'tertiary_link')
REDOSLIJED = {'primary': 7, 'secondary': 6, 'tertiary': 5, 'primary_link': 4, 'tertiary_link': 4, 'residential': 3,
              'living_street': 3, 'service': 2, 'track': 1, 'footway': 0, 'path': 0}
IZC = k['teren'].get('iz_centra') if 'iz_centra' in k.get('znamenitosti', {}).get('moduli', []) else None
POD = [(x, -z) for x, z in IZC['podrucje']] if IZC else []
def u_podrucju(x, y):
    h = False
    for i in range(len(POD)):
        (ax, ay), (bx, by) = POD[i - 1], POD[i]
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay): h = not h
    return h
def van_podrucja(pts):
    """dijelovi polilinije izvan područja zapadne obale (tamo su ceste iz Centar.blend)"""
    if not POD: return [pts]
    dij, cur = [], []
    for i, p in enumerate(pts):
        if u_podrucju(p[0], p[1]):
            if cur: cur.append(p); dij.append(cur); cur = []
        else:
            if not cur and i > 0: cur.append(pts[i - 1])
            cur.append(p)
    if cur: dij.append(cur)
    return [d for d in dij if len(d) > 1]
cm = kit.Mreza('Kolovoz'); tm = kit.Mreza('Trotoari'); sm = kit.Mreza('Staze'); om = kit.Mreza('Oznake')
for n_, c in enumerate(sorted(ceste, key=lambda c: REDOSLIJED.get(c['vrsta'], 1))):
    for pts in van_podrucja([(p[0], -p[1], p[2] - ZR) for p in c['tacke']]):
        if c['vrsta'] in ('footway', 'path'):
            kit.traka(sm, pts, c['sirina'], 0.05, kit.boja('staza'), pratiteren=True); continue
        if c.get('makadam'):                                   # makadam: svijetli šljunak, bez linija i trotoara
            kit.traka(cm, pts, c['sirina'], 0.045, kit.boja('makadam')); continue
        eps = 0.06 + REDOSLIJED.get(c['vrsta'], 1) * 0.004
        if c['most']:
            if k['most'].get('iz_centra') and c['id'] == k['most']['osm']: continue   # samo Gradski most (Centar.blend) ima svoj kolovoz
            eps = 0.06
        kit.traka(cm, pts, c['sirina'], eps, kit.boja('asfalt'))
        if c['trotoar'] > 0:                                   # trotoari se nastavljaju i preko mosta
            sitne = [pts[0]]                                   # sitni komadi, da se preklop s kolovozom odsiječe tačno
            for a_, b_ in zip(pts[:-1], pts[1:]):
                n_k = max(1, math.ceil(math.hypot(b_[0] - a_[0], b_[1] - a_[1])))
                sitne += [tuple(a_[j] + (b_[j] - a_[j]) * i / n_k for j in range(3)) for i in range(1, n_k + 1)]
            for s in (-1, 1):
                kit.traka(tm, sitne, c['trotoar'], 0.17, kit.boja('trotoar'), pomak=s * (c['sirina'] + c['trotoar']) / 2, debljina=0.3)
        if (c['vrsta'] in GLAVNE or c['most']) and len(pts) > 1:   # srednja linija samo na glavnim cestama i mostovima
            kit.isprekidana(om, pts, eps + 0.012)
# trotoar jedne ceste ne smije prelaziti preko kolovoza druge: na raskrsnicama asfalt ostaje cjelina
kolovozi = {}
for c in ceste:
    if c['vrsta'] in ('footway', 'path') or c.get('makadam'): continue
    for p, q in zip(c['tacke'][:-1], c['tacke'][1:]):
        a_ = Vector((p[0], -p[1])); b_ = Vector((q[0], -q[1])); pola = c['sirina'] / 2
        for gx in range(int((min(a_.x, b_.x) - pola) // 20), int((max(a_.x, b_.x) + pola) // 20) + 1):
            for gy in range(int((min(a_.y, b_.y) - pola) // 20), int((max(a_.y, b_.y) + pola) // 20) + 1):
                kolovozi.setdefault((gx, gy), []).append((a_, b_, pola))
def na_kolovozu(t):
    for a_, b_, pola in kolovozi.get((int(t.x // 20), int(t.y // 20)), []):
        d = b_ - a_; L2 = d.length_squared
        u_ = 0 if L2 == 0 else max(0.0, min(1.0, (t - a_).dot(d) / L2))
        if (t - a_ - d * u_).length < pola - 0.15: return True
    return False
def smeta(f):                                                  # sredina ili dva ugla plohe leže na kolovozu
    if na_kolovozu(Vector((sum(tm.v[j][0] for j in f) / len(f), sum(tm.v[j][1] for j in f) / len(f)))): return True
    return sum(na_kolovozu(Vector((tm.v[j][0], tm.v[j][1]))) for j in f) >= 2
zadrzi = [i for i, f in enumerate(tm.f) if not smeta(f)]
log('trotoari: uklonjeno ploha preko kolovoza', len(tm.f) - len(zadrzi))
tm.f = [tm.f[i] for i in zadrzi]; tm.c = [tm.c[i] for i in zadrzi]
for m_ in (cm, tm, sm, om):
    m_.objekat(C_CES, kit.mat_atribut('Ceste · ' + m_.ime, 0.85))

# --- most ---------------------------------------------------------------------------------------
C_MOS = kolekcija('Gradski most')
mb = [c for c in ceste if c['most']]
if mb and not k['most'].get('iz_centra'):   # inače detaljni most dolazi iz Centar.blend (znamenitosti)
    kit.most(C_MOS, [(p[0], -p[1], k['most']['kota'] - ZR) for p in mb[0]['tacke']], k['most']['sirina'], WZ)

# --- zgrade -------------------------------------------------------------------------------------
C_ZGR = kolekcija('Zgrade')
glavne = [np.array(c['tacke'])[:, :2] for c in ceste if c['vrsta'] in ('primary', 'secondary', 'tertiary')]
zd = o['zona_detalja']
zn = k.get('znamenitosti', {})
preskoci = set(zn.get('zamjenjuju_osm', {}))
pc = izlaz(o['ime'], 'centar_znamenitosti.json')
if 'iz_centra' in zn.get('moduli', []) and os.path.exists(pc):   # zgrade ručno rađene u Centar.blend
    preskoci |= {e['osm'] for e in citaj(pc) if e.get('osm')}
hl = k.get('hale')
if hl and 'hale' in zn.get('moduli', []) and os.path.exists(putanja(hl['model'])):   # hale od modela
    preskoci |= {e['id'] for e in hl['zgrade']}
stat = ZG.izgradi(pod['buildings'], C_ZGR, h_at, glavne, zd, preskoci, zn.get('boje', {}))
log('zgrade', stat)

# --- stabla i rasvjeta (instance) ----------------------------------------------------------------
C_PROTO = kolekcija('Prototipovi'); C_PROTO.hide_render = True; C_PROTO.hide_viewport = True
proto = kit.prototipovi(C_PROTO)
C_STA = kolekcija('Stabla'); C_RAS = kolekcija('Rasvjeta')
# roditelji kao u starom modelu, da skripte znamenitosti mogu ukloniti generičke objekte na svom mjestu
R_VEG = D.objects.new('Vegetacija', None); C_STA.objects.link(R_VEG)
R_RAS = D.objects.new('Rasvjeta', None); C_RAS.objects.link(R_RAS)
zc_ = Vector((zd['centar'][0], -zd['centar'][1])); grupe = {}
for i, (x, z, vrsta, vel, var) in enumerate(ok['stabla']):
    skup = proto[vrsta]; pc = skup[var % len(skup)]
    rz = (i * 2.399) % 6.283
    if (Vector((x, -z)) - zc_).length > zd['radijus']:      # izvan zone detalja: Geometry Nodes instance
        grupe.setdefault(pc.name, (pc, []))[1].append((x, -z, h_at(x, z) - 0.1, vel, rz)); continue
    e = D.objects.new('Stablo %d' % i, None); e.instance_type = 'COLLECTION'; e.instance_collection = pc
    e.location = (x, -z, h_at(x, z) - 0.1); e.scale = (vel, vel, vel); e.rotation_euler = (0, 0, rz)
    C_STA.objects.link(e); e.parent = R_VEG
for ime_g, (pc, tacke) in grupe.items():
    kit.instance_na_tackama(C_STA, 'Stabla · ' + ime_g.replace('Proto · ', ''), tacke, pc)
for i, (x, z) in enumerate(ok['rasvjeta']):
    e = D.objects.new('Svjetiljka %d' % i, None); e.instance_type = 'COLLECTION'; e.instance_collection = proto['svjetiljka']
    e.location = (x, -z, h_at(x, z)); C_RAS.objects.link(e); e.parent = R_RAS

# --- svjetlo, nebo, kamere ------------------------------------------------------------------------
kit.svjetlo(sc, k['sunce'])
C_KAM = kolekcija('Kamere')
for ime, kc in k['kamere'].items():
    cam = D.cameras.new(ime); co_ = D.objects.new('Kamera ' + ime, cam); C_KAM.objects.link(co_)
    co_.location = kc['lokacija']; d = Vector(kc['cilj']) - Vector(kc['lokacija'])
    co_.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if 'orto' in kc: cam.type = 'ORTHO'; cam.ortho_scale = kc['orto']
    else: cam.lens = kc['objektiv']
    cam.clip_end = 5000
sc.camera = D.objects['Kamera ' + next(iter(k['kamere']))]
sc['okvir'] = o['ime']
put = izlaz(o['ime'], 'scena.blend')
bpy.ops.wm.save_as_mainfile(filepath=put, compress=True)
log('spremljeno', put, '| stabala', len(ok['stabla']), '| svjetiljki', len(ok['rasvjeta']))
