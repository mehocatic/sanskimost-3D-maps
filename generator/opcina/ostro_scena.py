"""Blender dio oštrog sloja: gradi samo ono što se vidi u zadanom komadu slike, renderuje ga i briše.

blender -b --python-exit-code 1 --python generator/opcina/ostro_scena.py -- posao.json
Posao zadaje generator/opcina/ostro.py. Sve što se gradi određeno je podacima i položajem, a ne komadom,
pa se susjedni komadi spajaju bez šavova.
"""
import bpy, bmesh, json, math, os, sys, time, random, types
import numpy as np
from mathutils import Vector
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
from zajedno import konfig, izlaz, citaj, log, varijanta
import kit
import zgrade as ZG
sys.path.insert(0, OVDJE)
import dzamije_sela as DS
import crkva_sasina as CS

POSAO = citaj(sys.argv[sys.argv.index('--') + 1])
k = konfig(); ZR = k['z_ref']; D = bpy.data
ob = citaj(izlaz('ostro', 'objekti.json'))
# džamije s vlastitim modelima: njihova mjesta, bez generičkih kuća pod njima
ob['bogomolje'] = DS.sredi(ob['bogomolje'])
ob['zgrade'] = [z for z in ob['zgrade'] if not DS.zauzeto(sum(p[0] for p in z['points']) / len(z['points']), sum(p[1] for p in z['points']) / len(z['points']))]
# crkva u Sasini s dvorištem: bez generičke crkve, kuća i nišana pod njom
ob['bogomolje'] = CS.sredi(ob['bogomolje'])
ob['groblja'] = CS.bez_groblja(ob['groblja'])
ob['zgrade'] = [z for z in ob['zgrade'] if not CS.zauzeto(sum(p[0] for p in z['points']) / len(z['points']), sum(p[1] for p in z['points']) / len(z['points']))]
X0, Z0, T, P = ob['x0'], ob['z0'], ob['korak'], ob['piksel']
H = np.load(izlaz('ostro', 'H.npy'), mmap_mode='r'); H0 = np.load(izlaz('ostro', 'H0.npy'), mmap_mode='r')
TLO = np.load(izlaz('ostro', 'tlo.npy'), mmap_mode='r')
st = np.load(izlaz('ostro', 'stabla.npz'))
SX, SZ, SVEL, SVRSTA, SPOC = st['x'], st['z'], st['vel'], st['vrsta'], st['poc']; SKOL = int(st['kol']); KANTA = float(st['kanta'])


def visina(M, x, z):
    fx = min(max((x - X0) / T, 0.0), M.shape[1] - 1.001); fz = min(max((z - Z0) / T, 0.0), M.shape[0] - 1.001)
    j = int(fx); i = int(fz); u = fx - j; v = fz - i
    return float(M[i, j] * (1 - u) * (1 - v) + M[i, j + 1] * u * (1 - v) + M[i + 1, j] * (1 - u) * v + M[i + 1, j + 1] * u * v)


def visine(M, x, z):
    fx = np.clip((x - X0) / T, 0, M.shape[1] - 1.001); fz = np.clip((z - Z0) / T, 0, M.shape[0] - 1.001)
    j = fx.astype(int); i = fz.astype(int); u = fx - j; v = fz - i
    return M[i, j] * (1 - u) * (1 - v) + M[i, j + 1] * u * (1 - v) + M[i + 1, j] * (1 - u) * v + M[i + 1, j + 1] * u * v


def h_at(x, z):
    return visina(H, x, z) - ZR


def na_karti(x, z):
    """preko ivice terena se ništa ne crta, inače lebdi u prazno"""
    return X0 <= x <= ob['x1'] and Z0 <= z <= ob['z1']


kit.h_at = h_at
_materijali = {}
_novi = kit.mat_atribut


def mat_atribut(ime, rough=0.8):
    """jedan materijal po imenu: kit bi pri svakom pozivu dodao nove čvorove"""
    if ime not in _materijali: _materijali[ime] = _novi(ime, rough)
    return _materijali[ime]


kit.mat_atribut = mat_atribut

# --- pripremljeni popisi s pravougaonicima ---------------------------------------------------
def okviri(lista, tacke):
    a = np.zeros((len(lista), 4))
    for n, e in enumerate(lista):
        p = tacke(e); xs = [q[0] for q in p]; zs = [q[1] for q in p]
        a[n] = (min(xs), min(zs), max(xs), max(zs))
    return a


ceste = sorted(ob['ceste'], key=lambda c: (not c['makadam'], c['s']))
OC = okviri(ceste, lambda c: c['t']); OV = okviri(ob['vode'], lambda v: v['t'])
OZ = okviri(ob['zgrade'], lambda z: z['points']); OG = okviri(ob['groblja'], lambda p: p)
OJ = okviri(ob['jezera'], lambda p: p); OI = okviri(ob['igralista'], lambda p: p)
# U području Šušnjara dva jezera imaju stalan vodostaj i obale s malo OSM tačaka.
JEZERA_SUSNJAR = {}
for n, (xa, za, xb, zb) in enumerate(OJ):
    if 1300 < xa < 1550 and 500 < za < 800 and xb < 1750 and zb < 1100:
        obala = np.asarray(ob['jezera'][n], dtype=float)
        if np.array_equal(obala[0], obala[-1]):
            obala = obala[:-1]
        for _ in range(2):
            sljedeca = np.roll(obala, -1, axis=0)
            obala = np.stack((0.85 * obala + 0.15 * sljedeca,
                              0.15 * obala + 0.85 * sljedeca), axis=1).reshape(-1, 3)
        JEZERA_SUSNJAR[n] = obala.tolist()


def dodiruje(O, bb):
    if not len(O): return []
    return np.nonzero((O[:, 2] >= bb[0]) & (O[:, 0] <= bb[2]) & (O[:, 3] >= bb[1]) & (O[:, 1] <= bb[3]))[0]


# --- scena -----------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
kit.svjetlo(sc, k['sunce'])
sunce = D.objects['Sunce']; sunce_rot = sunce.rotation_euler.copy()
if POSAO.get('uzorci'): sc.eevee.taa_render_samples = POSAO['uzorci']
protos = D.collections.new('Prototipovi'); sc.collection.children.link(protos)

# od tamne ka svijetloj: ostro_podaci.py bira po strani brda
NIJANSE = [(0.09, 0.25, 0.07), (0.13, 0.33, 0.08), (0.17, 0.41, 0.09), (0.22, 0.46, 0.11), (0.29, 0.52, 0.11), (0.37, 0.57, 0.14)]


def krosnja(ime, dijelovi, materijal):
    c = D.collections.new(ime); protos.children.link(c)
    bm = bmesh.new()
    for x, y, z, r, sz, pod in dijelovi:
        g = bmesh.ops.create_icosphere(bm, subdivisions=pod, radius=r)
        bmesh.ops.scale(bm, vec=(1, 1, sz), verts=g['verts']); bmesh.ops.translate(bm, vec=(x, y, z), verts=g['verts'])
    m = D.meshes.new(ime); bm.to_mesh(m); bm.free(); m.materials.append(materijal)
    c.objects.link(D.objects.new(ime, m))
    return c


vrste = []
for v, boja in enumerate(NIJANSE):
    r = random.Random(50 + v)
    dij = [(0, 0, 5.0 + r.uniform(-0.4, 0.6), 2.9, 0.86, 2)]
    for j in range(3):
        a = j / 3 * math.tau + r.uniform(-0.5, 0.5)
        dij.append((math.cos(a) * 1.9, math.sin(a) * 1.9, 4.0 + r.uniform(-0.5, 1.3), r.uniform(1.6, 2.1), 0.85, 1))
    vrste.append(krosnja('Krošnja %d' % v, dij, kit.mat_boja('Oštro · krošnja %d' % v, boja, 0.88)))
for v, (boja, sir) in enumerate((((0.09, 0.26, 0.13), 2.6), ((0.13, 0.31, 0.11), 3.0))):
    c = D.collections.new('Četinar %d' % v); protos.children.link(c)
    bm = bmesh.new()
    for r_, z_, hh in ((sir, 1.2, 4.2), (sir * 0.75, 3.6, 3.8), (sir * 0.5, 5.8, 3.4)): kit._cyl(bm, (0, 0, z_), r_, hh, 8, 0.1)
    kit._obj(c, 'Četinar %d' % v, bm, [kit.mat_boja('Oštro · četinar %d' % v, boja, 0.88)])
    vrste.append(c)
sc.view_layers[0].layer_collection.children['Prototipovi'].exclude = True

mat_vode = kit.mat_atribut('Voda · tok', 0.08)
_nt = mat_vode.node_tree; _bsdf = _nt.nodes.get('Principled BSDF')
# Površina rijeke prati pad doline, ali njene plohe trebaju svjetlo kao voda (ravna normala).
_nz = _nt.nodes.new('ShaderNodeCombineXYZ'); _nz.inputs['Z'].default_value = 1.0
_nt.links.new(_nz.outputs[0], _bsdf.inputs['Normal'])
# Tok: blage pruge uzduž rijeke (UV 'tok': u duž toka, v preko toka, u metrima), pa prati zavoje.
_uv = _nt.nodes.new('ShaderNodeUVMap'); _uv.uv_map = 'tok'


def _sum(mjerilo, detalj):
    sc_ = _nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'MULTIPLY'
    _nt.links.new(_uv.outputs['UV'], sc_.inputs[0]); sc_.inputs[1].default_value = mjerilo
    n_ = _nt.nodes.new('ShaderNodeTexNoise'); n_.inputs['Detail'].default_value = detalj; n_.inputs['Scale'].default_value = 1.0
    _nt.links.new(sc_.outputs[0], n_.inputs['Vector']); return n_.outputs[0]


def _mat(op, a, b_=None, c=None):
    n_ = _nt.nodes.new('ShaderNodeMath'); n_.operation = op
    for i, v in enumerate((a, b_, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n_.inputs[i].default_value = v
        else: _nt.links.new(v, n_.inputs[i])
    return n_.outputs[0]


_p1 = _mat('SUBTRACT', _sum((0.045, 0.28, 1.0), 3.0), 0.5)        # duge pruge
_p2 = _mat('SUBTRACT', _sum((0.16, 0.90, 1.0), 2.0), 0.5)         # sitnije, blagi treperenje
_f = _mat('ADD', 1.0, _mat('ADD', _mat('MULTIPLY', _p1, 0.30), _mat('MULTIPLY', _p2, 0.14)))
_at = next(n for n in _nt.nodes if n.type == 'ATTRIBUTE')
_bc = _nt.nodes.new('ShaderNodeVectorMath'); _bc.operation = 'SCALE'
_nt.links.new(_at.outputs['Color'], _bc.inputs[0]); _nt.links.new(_f, _bc.inputs['Scale'])
_nt.links.new(_bc.outputs[0], _bsdf.inputs['Base Color'])
KOMAD = None


def kol(ime):
    c = D.collections.new(ime); KOMAD.children.link(c); return c


def ocisti():
    global KOMAD
    if KOMAD is not None:
        for c in list(KOMAD.children):
            for o_ in list(c.objects): D.objects.remove(o_, do_unlink=True)
            D.collections.remove(c)
        D.collections.remove(KOMAD)
    for m in list(D.meshes):
        if not m.users: D.meshes.remove(m)
    for g in list(D.node_groups):
        if not g.users: D.node_groups.remove(g)
    for i in list(D.images):
        if i.name.startswith('tlo-komad'): D.images.remove(i)
    for m in list(D.materials):
        if m.name.startswith(('Oštro · tlo', 'Noć · ')): D.materials.remove(m)
    KOMAD = D.collections.new('Komad'); sc.collection.children.link(KOMAD)


# --- projekcija ------------------------------------------------------------------------------
class Pogled:
    def __init__(s, p):
        s.az = p['azimut']; s.res = p['m_po_pikselu']; s.C = np.array(p['centar']); s.desno = np.array(p['desno']); s.gore = np.array(p['gore'])
        s.u0 = p['u0']; s.v1 = p['v1']
        s.naprijed = np.cross(s.gore, s.desno)          # smjer gledanja

    def piksel(s, x, z, h):
        """x, z lokalno, h u Blender visini"""
        dx = x - s.C[0]; dy = -z - s.C[1]; dz = h - s.C[2]
        u = dx * s.desno[0] + dy * s.desno[1] + dz * s.desno[2]
        v = dx * s.gore[0] + dy * s.gore[1] + dz * s.gore[2]
        return (u - s.u0) / s.res, (s.v1 - v) / s.res

    def tlo_okvir(s, rect, hmin, hmax):
        """pravougaonik (x0, z0, x1, z1) tla koje može upasti u pravougaonik slike"""
        gh = np.array((s.gore[0], s.gore[1])); sinel = float(np.linalg.norm(gh)); gh = gh / sinel
        pts = []
        for px in (rect[0], rect[2]):
            for py in (rect[1], rect[3]):
                for h in (hmin, hmax):
                    u = s.u0 + px * s.res; v = s.v1 - py * s.res
                    b = (v - (h - s.C[2]) * s.gore[2]) / sinel
                    q = s.C[:2] + s.desno[:2] * u + gh * b
                    pts.append((q[0], -q[1]))
        a = np.array(pts)
        return (a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max())


HMIN = float(H0.min()) - ZR - 5; HMAX = float(H0.max()) - ZR + 30


def teren(V, rect, bb):
    """mreža terena unutar pravougaonika slike, sa slikom tla"""
    j0 = max(0, int((bb[0] - X0) / T)); j1 = min(H.shape[1] - 1, int((bb[2] - X0) / T) + 1)
    i0 = max(0, int((bb[1] - Z0) / T)); i1 = min(H.shape[0] - 1, int((bb[3] - Z0) / T) + 1)
    if j1 - j0 < 2 or i1 - i0 < 2: return None
    h = np.asarray(H[i0:i1 + 1, j0:j1 + 1], np.float64) - ZR
    xs = X0 + np.arange(j0, j1 + 1) * T; zs = Z0 + np.arange(i0, i1 + 1) * T
    X, Z = np.meshgrid(xs, zs)
    jezera = [n for n in dodiruje(OJ, bb) if n in JEZERA_SUSNJAR]
    if jezera:
        korak = T / 2
        xs = np.arange(j0 * 2, j1 * 2 + 1) * korak + X0
        zs = np.arange(i0 * 2, i1 * 2 + 1) * korak + Z0
        X, Z = np.meshgrid(xs, zs)
        h = visine(H, X, Z) - ZR
        for n in jezera:
            xa, za, xb, zb = OJ[n]
            blizu = (X >= xa - T) & (X <= xb + T) & (Z >= za - T) & (Z <= zb + T)
            x, z = X[blizu], Z[blizu]
            obala = JEZERA_SUSNJAR[n]
            unutra = np.zeros(len(x), bool)
            for (ax, az, _), (bx, bz, _) in zip(obala, obala[1:] + obala[:1]):
                if az != bz:
                    unutra ^= ((az > z) != (bz > z)) & (x < ax + (bx - ax) * (z - az) / (bz - az))
            razina = obala[0][2] - ZR
            # Pod vodenom plohom tlo pada cijelim rubom, bez zubaca rastera od 6 m.
            udaljenost = kit.voda_do_obale(x, z, obala)
            obalna_traka = np.clip((udaljenost - 1.5) / (T + 1.5), 0, 1)
            obalna_traka[unutra] = 0
            pod = np.minimum(h[blizu], razina - 0.45)
            h[blizu] = pod * (1 - obalna_traka) + h[blizu] * obalna_traka
    px, py = V.piksel(X, Z, h)
    unutra = (px >= rect[0]) & (px <= rect[2]) & (py >= rect[1]) & (py <= rect[3])
    q = unutra[:-1, :-1] | unutra[1:, :-1] | unutra[:-1, 1:] | unutra[1:, 1:]
    if not q.any(): return None
    ii, jj = np.nonzero(q)
    idx = np.arange(h.size).reshape(h.shape)
    petlje = np.stack([idx[ii, jj], idx[ii + 1, jj], idx[ii + 1, jj + 1], idx[ii, jj + 1]], 1).ravel()
    koristeni, petlje = np.unique(petlje, return_inverse=True)
    co = np.stack([X.ravel()[koristeni], -Z.ravel()[koristeni], h.ravel()[koristeni]], 1).astype(np.float32)
    me = D.meshes.new('Teren'); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel())
    n = len(ii)
    me.loops.add(n * 4); me.loops.foreach_set('vertex_index', petlje.astype(np.int32))
    me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(n, bool))
    tb = (co[:, 0].min(), -co[:, 1].max(), co[:, 0].max(), -co[:, 1].min())          # x0, z0, x1, z1 mreže
    a = max(0, int((tb[0] - X0) / P) - 2); b = min(TLO.shape[1], int((tb[2] - X0) / P) + 3)
    c = max(0, int((tb[1] - Z0) / P) - 2); d = min(TLO.shape[0], int((tb[3] - Z0) / P) + 3)
    rgb = CS.zatravi(np.asarray(TLO[c:d, a:b]), TLO, X0, Z0, P, a, c)
    slika = np.ones((d - c, b - a, 4), np.float32); slika[..., :3] = rgb[::-1] / np.float32(255)
    img = D.images.new('tlo-komad', b - a, d - c, alpha=True); img.pixels.foreach_set(slika.ravel()); img.update()
    uv = me.uv_layers.new(name='uv')
    lv = petlje
    uvs = np.empty((len(lv), 2), np.float32)
    uvs[:, 0] = (co[lv, 0] - (X0 + a * P)) / ((b - a) * P)
    uvs[:, 1] = 1.0 - (-co[lv, 1] - (Z0 + c * P)) / ((d - c) * P)
    uv.data.foreach_set('uv', uvs.ravel())
    m = D.materials.new('Oštro · tlo'); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF'); bsdf.inputs['Roughness'].default_value = 0.95
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.extension = 'EXTEND'
    nt.links.new(kit.sare_trave(nt, tex.outputs['Color']), bsdf.inputs['Base Color'])
    me.materials.append(m)
    kol('Teren').objects.link(D.objects.new('Teren', me))
    return h


def zgusni(p, korak):
    out = [tuple(p[0][:2])]
    for a, b in zip(p[:-1], p[1:]):
        n = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / korak)))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def normale(g):
    out = []
    for i, (x, z) in enumerate(g):
        ax, az = g[max(0, i - 1)]; bx, bz = g[min(len(g) - 1, i + 1)]
        d = math.hypot(bx - ax, bz - az) or 1.0
        out.append((-(bz - az) / d, (bx - ax) / d))
    return out


def unutar(x, z, bb, rub=0.0):
    return bb[0] - rub <= x <= bb[2] + rub and bb[1] - rub <= z <= bb[3] + rub


def gradi_ceste(bb):
    kolo = kit.Mreza('Ceste'); oznake = kit.Mreza('Oznake'); mostovi = kit.Mreza('Mostovi')
    for n in dodiruje(OC, bb):
        c = ceste[n]
        g = zgusni(c['t'], 5.0); N = normale(g); w = c['s'] / 2
        boja = kit.boja('staza') if c['v'] in ('footway', 'path', 'steps', 'bridleway') else kit.boja('makadam') if c['makadam'] else kit.boja('asfalt')
        sloj = 0.22 + 0.012 * min(c['s'], 8) + (0.0 if c['makadam'] else 0.03)
        L, R, most = [], [], []
        for (x, z), (nx, nz) in zip(g, N):
            lx, lz = x + nx * w, z + nz * w; rx, rz = x - nx * w, z - nz * w
            h = max(visina(H0, x, z), visina(H0, lx, lz), visina(H0, rx, rz)) - ZR + sloj
            L.append((lx, -lz, h)); R.append((rx, -rz, h))
            most.append(visina(H0, x, z) - visina(H, x, z) > 0.7)
        for i in range(len(g) - 1):
            if not (unutar(*g[i], bb) or unutar(*g[i + 1], bb)): continue
            if not (na_karti(*g[i]) and na_karti(*g[i + 1])): continue
            q = [R[i], R[i + 1], L[i + 1], L[i]]
            a, b, d_ = np.array(q[0]), np.array(q[1]), np.array(q[3])
            if np.cross(b - a, d_ - a)[2] < 0: q = q[::-1]
            kolo.poly(q, boja)
            if most[i] or most[i + 1]:
                for S in (L, R):
                    a, b = S[i], S[i + 1]
                    for s_ in (1, -1):
                        qq = [(a[0], a[1], a[2] - 0.9), (b[0], b[1], b[2] - 0.9), (b[0], b[1], b[2] + 0.05), (a[0], a[1], a[2] + 0.05)]
                        mostovi.poly(qq[::s_], kit.boja('beton'))
                    if c['s'] > 2:
                        ang = math.atan2(b[1] - a[1], b[0] - a[0]); d = math.hypot(b[0] - a[0], b[1] - a[1])
                        mostovi.kutija((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.9, d, 0.18, 0.18, ang, kit.boja('ograda'))
                        mostovi.kutija(a[0], a[1], a[2], 0.2, 0.2, 1.0, ang, kit.boja('ograda'))
        if c['v'] in ('trunk', 'primary', 'secondary', 'tertiary') and not c['makadam']:
            pts = [((l[0] + r[0]) / 2, (l[1] + r[1]) / 2, l[2]) for l, r in zip(L, R)]
            niz = []
            for q, tacka in zip(pts + [None], list(g) + [None]):
                if q is not None and na_karti(*tacka): niz.append(q); continue
                if len(niz) > 1: kit.isprekidana(oznake, niz, 0.02, sir=0.3)
                niz = []
    C = kol('Ceste')
    for m in (kolo, oznake, mostovi): m.objekat(C, kit.mat_atribut('Oštro · ' + m.ime, 0.85))


def odsijeci(p):
    """poligon (x, z, h) sveden na okvir karte"""
    for os_, granica, znak in ((0, X0, 1), (0, ob['x1'], -1), (1, Z0, 1), (1, ob['z1'], -1)):
        out = []
        for a, b in zip(p[-1:] + p[:-1], p):
            da, db = znak * (a[os_] - granica), znak * (b[os_] - granica)
            if (da >= 0) != (db >= 0): out.append([a[i] + (b[i] - a[i]) * da / (da - db) for i in range(3)])
            if db >= 0: out.append(b)
        p = out
        if not p: break
    return p


def u_poligonu_vode(x, z, poli):
    unutra = False
    for a, b in zip(poli, poli[1:] + poli[:1]):
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]:
            unutra = not unutra
    return unutra


USCE = next((p for p in ob['jezera'] if u_poligonu_vode(4775.49, 8443.22, p)), None)
JBB = [(min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)) for p in ob['jezera']]


def u_poligonu_korita(x, z):
    """da li je tačka unutar nekog vodenog poligona (korita, jezera): tamo rijeku crta poligon, a ne traka"""
    return any(b[0] <= x <= b[2] and b[1] <= z <= b[3] and u_poligonu_vode(x, z, p) for p, b in zip(ob['jezera'], JBB))


def tok_uv(vs, lica):
    """(u, v) u metrima za vrhove vode: u = put duž najbliže rijeke, v = bočni pomak; daleko od rijeka izotropno (x, z)"""
    korist = np.unique(np.array([i for f in lica for i in f], int))      # samo vrhovi koji se crtaju (rijeka u cijelosti ima desetke hiljada)
    Pf = np.array([(x, -y) for x, y, _ in vs], float)
    out_f = Pf * 0.9
    P = Pf[korist]
    out = out_f[korist]
    pmin, pmax = P.min(0), P.max(0)
    best = np.full(len(P), 150.0)
    for v_ in ob['vode']:
        if v_['s'] <= 6: continue
        t = np.asarray(v_['t'], float)[:, :2]
        if len(t) < 2: continue
        # samo dijelovi toka blizu vrhova (inače je za dugu Sanu 11 000 segmenata po vrhu)
        bl = (t[:, 0] >= pmin[0] - 160) & (t[:, 0] <= pmax[0] + 160) & (t[:, 1] >= pmin[1] - 160) & (t[:, 1] <= pmax[1] + 160)
        if not bl.any(): continue
        od = max(int(np.argmax(bl)) - 1, 0); do_ = min(len(bl) - int(np.argmax(bl[::-1])) + 1, len(t))
        cum0 = float(np.hypot(*np.diff(t[:od + 1], axis=0).T).sum()) if od > 0 else 0.0
        t = t[od:do_]
        if len(t) < 2: continue
        lo, hi = t.min(0) - 150, t.max(0) + 150
        m = (P[:, 0] >= lo[0]) & (P[:, 0] <= hi[0]) & (P[:, 1] >= lo[1]) & (P[:, 1] <= hi[1])
        if not m.any(): continue
        idx = np.where(m)[0]
        A = t[:-1]; Bv = t[1:]; AB = Bv - A; L = np.hypot(AB[:, 0], AB[:, 1]); L2 = np.maximum(L * L, 1e-9)
        cum = cum0 + np.concatenate(([0.0], np.cumsum(L)))[:-1]
        for i0 in range(0, len(idx), 1024):
            ii = idx[i0:i0 + 1024]; q = P[ii]
            tt = np.clip(((q[:, None, 0] - A[:, 0]) * AB[:, 0] + (q[:, None, 1] - A[:, 1]) * AB[:, 1]) / L2, 0, 1)
            dx = q[:, None, 0] - (A[:, 0] + tt * AB[:, 0]); dz = q[:, None, 1] - (A[:, 1] + tt * AB[:, 1])
            d = np.hypot(dx, dz); j = d.argmin(1); r = np.arange(len(ii)); dm = d[r, j]
            bolje = dm < best[ii]
            if not bolje.any(): continue
            side = np.sign(AB[j, 0] * dz[r, j] - AB[j, 1] * dx[r, j]); side[side == 0] = 1
            u = cum[j] + tt[r, j] * L[j]; vv = side * dm
            sel = ii[bolje]; out[sel, 0] = u[bolje]; out[sel, 1] = vv[bolje]; best[sel] = dm[bolje]
    out_f[korist] = out
    return out_f.tolist()


def gradi_vode(bb):
    """rijeke kao trake (obala, matica, obala) i vodeni poligoni s bojom po udaljenosti od obale (kit.voda_boja)"""
    verts, faces, boje = [], [], []
    for n in dodiruje(OV, bb):
        v = ob['vode'][n]; t = v['t']; w = v['s'] / 2
        N = normale([(p[0], p[1]) for p in t])
        dig = 0.0 if v['s'] > 6 else 0.12
        baza = len(verts)
        for (x, z, h), (nx, nz) in zip(t, N):
            zz = h - ZR + dig + w * 1e-4
            verts += [(x + nx * w, -(z + nz * w), zz), (x, -z, zz), (x - nx * w, -(z - nz * w), zz)]
            boje += [kit.voda_boja(0.0), kit.voda_boja(w), kit.voda_boja(0.0)]
        for i in range(len(t) - 1):
            if not (na_karti(*t[i][:2]) and na_karti(*t[i + 1][:2])): continue
            mx, mz = (t[i][0] + t[i + 1][0]) / 2, (t[i][1] + t[i + 1][1]) / 2
            # traku preskoči samo gdje su i matica i obje obale unutar poligona korita (inače dvije vodene plohe leže jedna preko druge)
            dx, dz = t[i + 1][0] - t[i][0], t[i + 1][1] - t[i][1]; dl = math.hypot(dx, dz) or 1.0
            nx_, nz_ = -dz / dl, dx / dl
            if all(u_poligonu_korita(mx + k * nx_ * w * 1.15, mz + k * nz_ * w * 1.15) for k in (-1, 0, 1)):
                continue
            if unutar(t[i][0], t[i][1], bb, w) or unutar(t[i + 1][0], t[i + 1][1], bb, w):
                a = baza + 3 * i
                faces += [(a, a + 1, a + 4), (a, a + 4, a + 3), (a + 1, a + 2, a + 5), (a + 1, a + 5, a + 4)]
    m = 10.0
    okvir = (max(bb[0] - m, X0), max(bb[1] - m, Z0), min(bb[2] + m, ob['x1']), min(bb[3] + m, ob['z1']))
    for n in dodiruje(OJ, bb):
        obala = JEZERA_SUSNJAR.get(n, ob['jezera'][n])
        vj, fj, bj = kit.voda_poligon(obala, okvir, korak=2.0 if n in JEZERA_SUSNJAR else kit.VODA_KORAK)
        baza = len(verts)
        verts += [(x, -z, h - ZR) for x, z, h in vj]; boje += bj
        faces += [tuple(baza + i for i in f) for f in fj]
    if faces:
        kit.voda_objekat('Vode', verts, faces, boje, kol('Vode'), mat_vode, None if os.environ.get('TOK_UV') == '0' else tok_uv(verts, faces))


def gradi_bogomolju(m, b):
    x, z = b['x'], b['z']; h = h_at(x, z) - 0.3
    r = random.Random(int(abs(x) * 31 + abs(z)))
    bijela = (0.90, 0.88, 0.82); crijep = (0.55, 0.20, 0.12)
    if b.get('vjera') == 'christian':
        ang = math.radians(r.uniform(-12, 12)); ca, sa = math.cos(ang), math.sin(ang)

        def p(u, v, hh): return (x + u * ca - v * sa, -z + u * sa + v * ca, h + hh)
        m.kutija(x, -z, h, 15, 8.5, 6.5, ang, bijela, dno=False)
        for s in (-1, 1):
            q = [p(-7.9, s * 4.8, 6.4), p(7.9, s * 4.8, 6.4), p(7.9, 0, 10.0), p(-7.9, 0, 10.0)]
            m.poly(q if s < 0 else q[::-1], crijep)
        for e in (-7.5, 7.5): m.poly([p(e, -4.25, 6.5), p(e, 4.25, 6.5), p(e, 0, 10.0)][::1 if e > 0 else -1], bijela)
        tx, ty = p(-9.0, 0, 0)[:2]
        m.kutija(tx, ty, h, 4.2, 4.2, 14.0, ang, bijela, dno=False)
        vrh = (tx, ty, h + 20.0)
        u = [p(-11.4, -2.4, 14.0), p(-6.6, -2.4, 14.0), p(-6.6, 2.4, 14.0), p(-11.4, 2.4, 14.0)]
        for i in range(4): m.poly([u[i], u[(i + 1) % 4], vrh], (0.22, 0.23, 0.25))
        m.kutija(tx, ty, h + 19.8, 0.2, 0.2, 1.8, ang, (0.75, 0.62, 0.20)); m.kutija(tx, ty, h + 21.0, 1.0, 0.2, 0.2, ang, (0.75, 0.62, 0.20))
        return
    ang = math.radians(45 + r.uniform(-6, 6)); ca, sa = math.cos(ang), math.sin(ang)      # prema Kibli

    def p(u, v, hh): return (x + u * ca - v * sa, -z + u * sa + v * ca, h + hh)
    m.kutija(x, -z, h, 11.0, 11.0, 6.2, ang, bijela, dno=False)
    ug = [p(-6.1, -6.1, 6.1), p(6.1, -6.1, 6.1), p(6.1, 6.1, 6.1), p(-6.1, 6.1, 6.1)]
    vrh = p(0, 0, 9.8)
    for i in range(4): m.poly([ug[i], ug[(i + 1) % 4], vrh], crijep)
    for u_ in (-2.8, 0.0, 2.8):
        for v_ in (-5.55, 5.55):
            m.kutija(*p(u_, v_, 0)[:2], h + 1.6, 1.1, 0.12, 2.4, ang, (0.10, 0.18, 0.22))
            m.kutija(*p(v_, u_, 0)[:2], h + 1.6, 0.12, 1.1, 2.4, ang, (0.10, 0.18, 0.22))
    mx, my = p(6.9, -5.0, 0)[:2]

    def valjak(r0, r1, z0, z1, boja, n=10):
        for i in range(n):
            a0, a1 = i / n * math.tau, (i + 1) / n * math.tau
            q = [(mx + math.cos(a0) * r0, my + math.sin(a0) * r0, h + z0), (mx + math.cos(a1) * r0, my + math.sin(a1) * r0, h + z0),
                 (mx + math.cos(a1) * r1, my + math.sin(a1) * r1, h + z1), (mx + math.cos(a0) * r1, my + math.sin(a0) * r1, h + z1)]
            m.poly(q if r1 > 0.01 else q[:3], boja)
    visok = r.uniform(17.0, 22.0)
    valjak(1.15, 1.0, 0, visok, bijela)
    valjak(1.1, 1.7, visok - 0.5, visok, bijela); valjak(1.7, 1.7, visok, visok + 1.0, bijela); valjak(1.7, 0.8, visok + 1.0, visok + 1.0, bijela)
    valjak(0.85, 0.85, visok + 1.0, visok + 4.2, bijela)
    valjak(1.1, 0.0, visok + 4.2, visok + 9.0, (0.16, 0.34, 0.28))


def gradi_zgrade(V, rect, bb):
    lista = []
    for n in dodiruje(OZ, bb):
        z_ = ob['zgrade'][n]; x, z = z_['points'][0]
        if not all(na_karti(*q) for q in z_['points']): continue
        px, py = V.piksel(x, z, visina(H, x, z) - ZR)
        if rect[0] <= px <= rect[2] and rect[1] <= py <= rect[3]: lista.append(z_)
    C = kol('Zgrade')
    if lista:
        glavne = []
        for n in dodiruje(OC, bb):
            c = ceste[n]
            if c['v'] not in ('primary', 'secondary', 'tertiary'): continue
            for a, b in zip(c['t'][:-1], c['t'][1:]):
                if unutar(a[0], a[1], bb) or unutar(b[0], b[1], bb): glavne.append([a, b])
        ZG.izgradi(lista, C, h_at, glavne, {'centar': [0, 0], 'radijus': 1}, set(), {})
    m = kit.Mreza('Posebno')
    for b in ob['bogomolje']:
        if unutar(b['x'], b['z'], bb) and not DS.gradi(m, b, h_at): gradi_bogomolju(m, b)
    if unutar(*CS.CENTAR, bb, 110.0): CS.gradi(m, h_at)
    for n in dodiruje(OG, bb):                          # mezarja i groblja: sitni bijeli nišani
        p = ob['groblja'][n]; r = random.Random(int(abs(p[0][0]) * 17 + abs(p[0][1])))
        xs = [a for a, _ in p]; zs = [b for _, b in p]
        for z in np.arange(min(zs) + 1.5, max(zs), 3.4):
            for x in np.arange(min(xs) + 1.5, max(xs), 2.8):
                ux, uz = x + r.uniform(-0.8, 0.8), z + r.uniform(-0.8, 0.8)
                u = False
                for (ax, az), (bx, bz) in zip(p, p[1:] + p[:1]):
                    if (az > uz) != (bz > uz) and ux < ax + (bx - ax) * (uz - az) / (bz - az): u = not u
                if u and r.random() < 0.7:
                    m.kutija(ux, -uz, h_at(ux, uz) - 0.1, 0.42, 0.28, r.uniform(0.7, 1.3), r.uniform(-0.2, 0.2) + 0.78, (0.92, 0.91, 0.87), dno=False)
    for n in dodiruje(OI, bb):                          # igrališta: bijele linije i golovi
        p = ob['igralista'][n]
        for a, b in zip(p, p[1:] + p[:1]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); d = max(1, int(L / 5))
            for i in range(d):
                x0_, z0_ = a[0] + (b[0] - a[0]) * (i + 0.04) / d, a[1] + (b[1] - a[1]) * (i + 0.04) / d
                x1_, z1_ = a[0] + (b[0] - a[0]) * (i + 0.96) / d, a[1] + (b[1] - a[1]) * (i + 0.96) / d
                mx_, mz_ = (x0_ + x1_) / 2, (z0_ + z1_) / 2
                m.kutija(mx_, -mz_, h_at(mx_, mz_) + 0.12, math.hypot(x1_ - x0_, z1_ - z0_) + 0.3, 0.35, 0.1, math.atan2(-(z1_ - z0_), x1_ - x0_), (0.9, 0.9, 0.86), dno=False)
    m.objekat(C, kit.mat_atribut('Oštro · posebno', 0.85))


def gradi_stabla(V, rect, bb):
    kol_, red_ = SKOL, (len(SPOC) - 1) // SKOL
    j0 = max(0, int((bb[0] - X0) // KANTA)); j1 = min(kol_ - 1, int((bb[2] - X0) // KANTA))
    i0 = max(0, int((bb[1] - Z0) // KANTA)); i1 = min(red_ - 1, int((bb[3] - Z0) // KANTA))
    dij = [np.arange(SPOC[i * kol_ + j0], SPOC[i * kol_ + j1 + 1]) for i in range(i0, i1 + 1) if j1 >= j0]
    if not dij: return 0
    n = np.concatenate(dij)
    x = SX[n].astype(np.float64); z = SZ[n].astype(np.float64)
    h = visine(H, x, z) - ZR
    px, py = V.piksel(x, z, h + 5)
    m = (px >= rect[0]) & (px <= rect[2]) & (py >= rect[1]) & (py <= rect[3])
    for zx, zz, zr in DS.ZONE + CS.ZONE: m &= (x - zx) ** 2 + (z - zz) ** 2 > zr * zr          # bez drveća kroz džamije
    n, x, z, h = n[m], x[m], z[m], h[m]
    if not len(n): return 0
    vel = SVEL[n] / 100.0; vrsta = SVRSTA[n]; rot = np.mod(x * 12.9898 + z * 78.233, math.tau)
    C = kol('Stabla')
    for v, proto in enumerate(vrste):
        s = vrsta == v
        if not s.any(): continue
        me = D.meshes.new('Stabla %d' % v); me.vertices.add(int(s.sum()))
        me.vertices.foreach_set('co', np.stack([x[s], -z[s], h[s] - 0.6], 1).astype(np.float32).ravel())
        for ime, vr in (('velicina', vel[s]), ('rot', rot[s])):
            a = me.attributes.new(ime, 'FLOAT', 'POINT'); a.data.foreach_set('value', vr.astype(np.float32))
        o_ = D.objects.new('Stabla %d' % v, me); C.objects.link(o_)
        mod = o_.modifiers.new('Instance', 'NODES'); mod.node_group = grupa(v, proto)
    return len(n)


_grupe = {}


def grupa(v, proto):
    """jedna Geometry Nodes grupa po vrsti stabla, ista za sve komade"""
    g = D.node_groups.get('Instance %d' % v)
    if g: return g
    kit.instance_na_tackama(protos, 'Instance %d' % v, [(0, 0, 0, 1, 0)], proto)
    o_ = D.objects['Instance %d' % v]; g = o_.modifiers['Instance'].node_group
    D.objects.remove(o_, do_unlink=True); g.use_fake_user = True
    return g


# --- noć i zima ------------------------------------------------------------------------------
NOC, ZIMA = 'noc' in varijanta(), 'zima' in varijanta()
if ZIMA:
    import zima
    zima.svjetlo(sc)
if NOC:
    import noc
    noc.mjesecina(sc)
    LAMPE = np.array(noc.uz_ceste(citaj(izlaz('opcina', 'podaci.json')), k['noc']['razmak_ulica']) or [(0.0, 0.0)])


def nocni_komad(bb):
    """upaljeni prozori i ulična svjetla komada"""
    noc.upali_prozore(); noc.materijali()
    m = (LAMPE[:, 0] > bb[0]) & (LAMPE[:, 0] < bb[2]) & (LAMPE[:, 1] > bb[1]) & (LAMPE[:, 1] < bb[3])
    if not m.any(): return
    cilj = types.SimpleNamespace(collection=kol('Noć'))
    tlo = lambda x, y: h_at(x, -y) + 0.45
    noc.mrlje(cilj, 'Noć · krug svjetla', (1.0, 0.58, 0.2), 0.38, [(x, -z, tlo, 7.0, 7.0) for x, z in LAMPE[m]])
    noc.kuglice(cilj, 'Noć · glava', [(x, -z, h_at(x, z) + 5.5) for x, z in LAMPE[m]], (1.0, 0.72, 0.36), 7.0, 0.45)


# --- kamera i render -------------------------------------------------------------------------
cam = D.cameras.new('Karta'); cam.type = 'ORTHO'; cam.clip_end = 90000
co = D.objects.new('Kamera karta', cam); sc.collection.objects.link(co); sc.camera = co
TS = POSAO['plocica']; R = TS + 2              # jedan piksel preklopa sa svake strane (za DZI)
sc.render.resolution_x = R; sc.render.resolution_y = R; sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.compression = 15

for komad in POSAO['komadi']:
    t0 = time.time()
    V = Pogled(POSAO['pogledi'][str(komad['az'])])
    sunce.rotation_euler = sunce_rot; sunce.rotation_euler.z -= math.radians(V.az - k['karta']['azimuti'][0])
    co.rotation_euler = Vector(V.naprijed).to_track_quat('-Z', 'Y').to_euler()
    cam.ortho_scale = V.res * R
    xs = [c for c, r in komad['plocice']]; ys = [r for c, r in komad['plocice']]
    rect = (min(xs) * TS, min(ys) * TS, (max(xs) + 1) * TS, (max(ys) + 1) * TS)
    prosiri = lambda m: (rect[0] - m / V.res, rect[1] - m / V.res, rect[2] + m / V.res, rect[3] + m / V.res)
    ocisti()
    rt = prosiri(110.0); ro = prosiri(35.0)
    bb = V.tlo_okvir(rt, HMIN, HMAX)
    h = teren(V, rt, bb)
    if h is None:
        log('prazan komad', komad)
        continue
    bbo = V.tlo_okvir(ro, float(h.min()) - 5, float(h.max()) + 30)
    gradi_vode(bbo); gradi_ceste(bbo); gradi_zgrade(V, ro, bbo)
    n_st = gradi_stabla(V, ro, bbo)
    if ZIMA: zima.materijali()
    if NOC: nocni_komad(bbo)
    t1 = time.time()
    for c, r in komad['plocice']:
        u = V.u0 + (c + 0.5) * TS * V.res; v = V.v1 - (r + 0.5) * TS * V.res
        mjesto = Vector(V.C) + Vector(V.desno) * u + Vector(V.gore) * v - Vector(V.naprijed) * 30000.0
        co.location = mjesto
        sc.render.filepath = os.path.join(POSAO['izlaz'], 'a%03d_r%04d_k%04d.png' % (V.az, r, c))
        bpy.ops.render.render(write_still=True)
    log('komad az%d' % V.az, komad['k'], '| stabala', n_st, '| gradnja %.1f s' % (t1 - t0), '| render %d x %.2f s' % (len(komad['plocice']), (time.time() - t1) / len(komad['plocice'])))
