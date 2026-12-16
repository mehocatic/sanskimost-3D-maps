"""Komplet dijelova za Blender scenu: materijali, paleta, trake (ceste), most, prototipovi
stabala i rasvjete, svjetlo. Stil: niskopoligonalno, ravne boje, kao karta Sarajeva."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
D = bpy.data
h_at = None   # postavlja scena.py

PALETA = {
    'asfalt': (0.085, 0.087, 0.092), 'trotoar': (0.52, 0.48, 0.41), 'staza': (0.80, 0.76, 0.66),
    'makadam': (0.66, 0.60, 0.48), 'oznaka': (0.83, 0.81, 0.71), 'beton': (0.74, 0.73, 0.70),
    'ograda': (0.80, 0.81, 0.82),
}
def boja(ime): return PALETA[ime]

def mat_atribut(ime, rough=0.8):
    """materijal koji boju uzima iz atributa 'Boja' (jedan materijal za mnogo boja)"""
    m = D.materials.get(ime) or D.materials.new(ime); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Boja'
    nt.links.new(at.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if ime in TRAVNATI:
        nt.links.new(sare_trave(nt, at.outputs['Color']), b.inputs['Base Color'])
    return m

# materijali tla na kojima zelene plohe dobivaju šare trave (zidovi u zelenoj boji nisu na popisu)
TRAVNATI = {'Teren · pokrivač', 'Front · tlo', 'Zdena · park', 'Zdena · uređenje', 'Gimnazija · dvorište', 'Škola · dvorište'}

def sare_trave(nt, boja):
    """trava kao na karti Sarajeva: tamnija, s krpama bujne i suhe trave i sitnim busenovima.
    Šare su u metrima svijeta; zelene boje se prepoznaju po tome koliko G nadmašuje R i B."""
    def cvor(vrsta, **osobine):
        c = nt.nodes.new(vrsta)
        for k, v in osobine.items(): setattr(c, k, v)
        return c
    def ulaz(c, i, v):
        if isinstance(v, (int, float, tuple)): c.inputs[i].default_value = v
        else: nt.links.new(v, c.inputs[i])
    def racun(op, a, b_):
        c = cvor('ShaderNodeMath', operation=op); ulaz(c, 0, a); ulaz(c, 1, b_); return c.outputs[0]
    def vektor(op, a, b_):
        c = cvor('ShaderNodeVectorMath', operation=op); ulaz(c, 0, a); ulaz(c, 1, b_); return c.outputs[0]
    def raspon(v, od, do, u0=0.0, u1=1.0):
        c = cvor('ShaderNodeMapRange')
        for i, x in enumerate((v, od, do, u0, u1)): ulaz(c, i, x)
        return c.outputs[0]
    def skaliraj(a, f):
        c = cvor('ShaderNodeVectorMath', operation='SCALE'); ulaz(c, 0, a); ulaz(c, 'Scale', f); return c.outputs[0]
    def pretopi(a, b_, f):
        return vektor('ADD', a, skaliraj(vektor('SUBTRACT', b_, a), f))
    mjesto = cvor('ShaderNodeNewGeometry').outputs['Position']
    def sum_(mjerilo, detalj, pomak):
        c = cvor('ShaderNodeTexNoise')
        ulaz(c, 'Vector', vektor('ADD', mjesto, (pomak, pomak * 1.7, 0.0)))
        ulaz(c, 'Scale', mjerilo); ulaz(c, 'Detail', detalj)
        return c.outputs[0]
    rgb = cvor('ShaderNodeSeparateColor'); ulaz(rgb, 0, boja)
    R, G, B_ = rgb.outputs[0], rgb.outputs[1], rgb.outputs[2]
    zeleno = raspon(racun('SUBTRACT', G, racun('MAXIMUM', R, B_)), 0.015, 0.08)
    t = vektor('MULTIPLY', boja, (0.66, 0.68, 0.46))                               # tamnija, toplija osnova
    t = pretopi(t, vektor('MULTIPLY', t, (0.66, 0.80, 0.70)), raspon(sum_(0.040, 3.0, 11.0), 0.46, 0.60))   # bujne krpe
    t = pretopi(t, vektor('MULTIPLY', t, (1.55, 1.16, 0.80)), raspon(sum_(0.016, 3.0, 47.0), 0.52, 0.66))   # suha, maslinasta
    sitno = sum_(0.24, 3.0, 5.0)
    t = skaliraj(t, raspon(sitno, 0.32, 0.68, 0.84, 1.17))
    t = pretopi(t, skaliraj(t, 0.68), raspon(sum_(0.85, 2.0, 23.0), 0.58, 0.68))   # busenovi
    ostalo = skaliraj(boja, raspon(sitno, 0.32, 0.68, 0.93, 1.07))                 # zemlja i polja: samo blago
    return pretopi(ostalo, t, zeleno)

def mat_boja(ime, rgb, rough=0.8, metal=0.0, emit=0.0):
    m = D.materials.get(ime) or D.materials.new(ime); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1); return m

# --- voda: jedna paleta za sve slojeve (grad, podloga općine, oštri sloj, ostrva) -----------------
# Boja zavisi samo od udaljenosti do obale: uz obalu plitko, zelenkasto-smeđe dno, prema matici tamnija
# zelena. Oštri sloj i ostrva računaju je iz istih poligona, pa je na istom mjestu ista i nema šava.
VODA_PLITKO = (0.28, 0.53, 0.53)      # svijetlo plava, pliće uz obalu svjetlije (16.12.2026.)
VODA_DUBOKO = (0.15, 0.38, 0.45)
VODA_DUBINA = 7.0                      # m od obale do pune dubine boje
VODA_PODIZANJE = 1.0
VODA_KORAK = 4.0                       # m, mreža tačaka u vodenim poligonima


def voda_boja(d):
    """boja vode d metara od obale"""
    t = min(max(d / VODA_DUBINA, 0.0), 1.0); t = t * t * (3 - 2 * t)
    return tuple(a + (b - a) * t for a, b in zip(VODA_PLITKO, VODA_DUBOKO))


VODA = voda_boja(VODA_DUBINA * 0.6)    # jedna boja tamo gdje dubine nema (podloga, uski potoci u gradu)


def mat_voda():
    return mat_boja('Voda · Sana', VODA, 0.8)


def mat_voda_dubina():
    """voda s bojom po vrhu iz atributa 'Boja' (voda_boja po udaljenosti od obale)"""
    return D.materials.get('Voda · dubina') or mat_atribut('Voda · dubina', 0.08)


def _odsijeci_pravougaonik(p, bb):
    for os_, granica, znak in ((0, bb[0], 1), (0, bb[2], -1), (1, bb[1], 1), (1, bb[3], -1)):
        out = []
        for a, b in zip(p[-1:] + p[:-1], p):
            da, db = znak * (a[os_] - granica), znak * (b[os_] - granica)
            if (da >= 0) != (db >= 0): out.append([a[i] + (b[i] - a[i]) * da / (da - db) for i in range(3)])
            if db >= 0: out.append(list(b))
        p = out
        if not p: break
    return p


def voda_do_obale(px, pz, poli, rub=None):
    """udaljenost tačaka (px, pz) do obale poligona poli [(x, z, ...)] (samo segmenti blizu tačaka)"""
    import numpy as np
    P = np.asarray([q[:2] for q in poli], float); A = P; B = np.roll(P, -1, 0)
    if rub is not None:
        x0, z0, x1, z1 = rub
        m = (np.maximum(A[:, 0], B[:, 0]) >= x0) & (np.minimum(A[:, 0], B[:, 0]) <= x1) & (np.maximum(A[:, 1], B[:, 1]) >= z0) & (np.minimum(A[:, 1], B[:, 1]) <= z1)
        A, B = A[m], B[m]
    out = np.full(len(px), VODA_DUBINA * 4.0)
    if not len(A): return out
    AB = B - A; L2 = np.maximum((AB ** 2).sum(1), 1e-9)
    for i in range(0, len(px), 2048):
        x = px[i:i + 2048, None]; z = pz[i:i + 2048, None]
        t = np.clip(((x - A[:, 0]) * AB[:, 0] + (z - A[:, 1]) * AB[:, 1]) / L2, 0, 1)
        dx = x - (A[:, 0] + t * AB[:, 0]); dz = z - (A[:, 1] + t * AB[:, 1])
        out[i:i + 2048] = np.sqrt(dx * dx + dz * dz).min(1)
    return out


def voda_poligon(poli, bb, korak=VODA_KORAK):
    """vodeni poligon [(x, z, h)] u koordinatama karte, odsječen na bb = (x0, z0, x1, z1), kao trouglovi
    s bojom po udaljenosti od obale CIJELOG poligona. Vraća (vrhovi [(x, z, h)], lica, boje)."""
    import numpy as np
    from mathutils import geometry
    p = _odsijeci_pravougaonik([list(q) for q in poli], bb)
    if len(p) < 3: return [], [], []
    C = np.array(p, float); k = korak
    xs = np.arange(math.ceil(C[:, 0].min() / k) * k, C[:, 0].max(), k)
    zs = np.arange(math.ceil(C[:, 1].min() / k) * k, C[:, 1].max(), k)
    gx, gz = [a.ravel() for a in np.meshgrid(xs, zs)]
    unutra = np.zeros(len(gx), bool)
    for (ax, az, _), (bx, bz, _) in zip(p, p[1:] + p[:1]):
        if az == bz: continue
        unutra ^= ((az > gz) != (bz > gz)) & (gx < ax + (bx - ax) * (gz - az) / (bz - az))
    gx, gz = gx[unutra], gz[unutra]
    if len(gx):
        dalje = voda_do_obale(gx, gz, p) > k * 0.35          # ne pretijesno uz rub (i uz rub odsijecanja)
        gx, gz = gx[dalje], gz[dalje]
    n = len(p)
    v2 = [Vector((q[0], q[1])) for q in p] + [Vector((x, z)) for x, z in zip(gx, gz)]
    rez = geometry.delaunay_2d_cdt(v2, [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-6)
    vco, lica = rez[0], rez[2]
    if not lica: return [], [], []
    VX = np.array([v.x for v in vco]); VZ = np.array([v.y for v in vco])
    m = 30.0
    d = voda_do_obale(VX, VZ, poli, (VX.min() - VODA_DUBINA * 2 - m, VZ.min() - VODA_DUBINA * 2 - m, VX.max() + VODA_DUBINA * 2 + m, VZ.max() + VODA_DUBINA * 2 + m))
    # Interpoliraj visinu duž najbližeg dijela cijele obale. Najbliži vrh
    # odsječenog poligona stvarao je nagle stepenice i razlike među komadima.
    H = np.zeros(len(VX))
    najblize = np.full(len(VX), np.inf)
    for a, b in zip(poli, poli[1:] + poli[:1]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        duzina2 = dx * dx + dz * dz
        if duzina2 == 0:
            continue
        t = np.clip(((VX - a[0]) * dx + (VZ - a[1]) * dz) / duzina2, 0, 1)
        udaljenost2 = (VX - a[0] - t * dx) ** 2 + (VZ - a[1] - t * dz) ** 2
        blize = udaljenost2 < najblize
        H[blize] = a[2] + t[blize] * (b[2] - a[2])
        najblize[blize] = udaljenost2[blize]
    verts = list(zip(VX.tolist(), VZ.tolist(), (H + VODA_PODIZANJE).tolist()))
    return verts, [tuple(f) for f in lica], [voda_boja(float(x)) for x in d]


def voda_objekat(ime, verts, lica, boje, kol, mat=None, uv=None):
    """mreža vode u koordinatama Blendera s bojom po vrhu (atribut 'Boja')"""
    def gore(f):                                              # lica prema gore
        (ax, ay, _), (bx, by, _), (cx, cy, _) = verts[f[0]], verts[f[1]], verts[f[2]]
        return f if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) >= 0 else tuple(reversed(f))
    me = D.meshes.new(ime); me.from_pydata(verts, [], [gore(f) for f in lica]); me.update()
    a = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', [x for c in boje for x in (*c, 1.0)])
    if uv is not None:                                        # (u, v) po vrhu: u duž toka, v preko toka, u metrima (pruge toka u materijalu)
        sloj = me.uv_layers.new(name='tok'); vi = [0] * len(me.loops); me.loops.foreach_get('vertex_index', vi)
        sloj.data.foreach_set('uv', [c for i in vi for c in uv[i]])
    me.materials.append(mat or mat_voda_dubina())
    o = D.objects.new(ime, me); kol.objects.link(o); return o

class Mreza:
    """skuplja poligone s bojom po poligonu; na kraju jedan objekat"""
    def __init__(s, ime): s.ime = ime; s.v = []; s.f = []; s.c = []
    def poly(s, pts, rgb):
        i = len(s.v); s.v.extend(pts); s.f.append(tuple(range(i, i + len(pts)))); s.c.append(rgb)
    def kutija(s, cx, cy, z0, sx, sy, h, ang, rgb, dno=True):
        ca, sa = math.cos(ang), math.sin(ang)
        def p(u, v, z): return (cx + u * ca - v * sa, cy + u * sa + v * ca, z)
        u, v = sx / 2, sy / 2
        b = [p(-u, -v, z0), p(u, -v, z0), p(u, v, z0), p(-u, v, z0)]
        t = [p(-u, -v, z0 + h), p(u, -v, z0 + h), p(u, v, z0 + h), p(-u, v, z0 + h)]
        s.poly(t, rgb)
        for i in range(4): s.poly([b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i]], rgb)
        if dno: s.poly(b[::-1], rgb)
    def objekat(s, kol, mat):
        if not s.f: return None
        me = D.meshes.new(s.ime); me.from_pydata(s.v, [], s.f); me.update()
        ca = me.color_attributes.new('Boja', 'FLOAT_COLOR', 'CORNER')
        cols = []
        for p, rgb in zip(me.polygons, s.c): cols.extend([(*rgb, 1.0)] * p.loop_total)
        ca.data.foreach_set('color', [x for c in cols for x in c])
        me.materials.append(mat)
        o = D.objects.new(s.ime, me); kol.objects.link(o); return o

def _normale(pts):
    n = []
    for i in range(len(pts)):
        a = Vector(pts[max(0, i - 1)][:2]); b = Vector(pts[min(len(pts) - 1, i + 1)][:2])
        d = (b - a); d = d.normalized() if d.length > 1e-6 else Vector((1, 0))
        nn = Vector((-d.y, d.x))
        if 0 < i < len(pts) - 1:   # ugao: mitre, ograničen
            d1 = (Vector(pts[i][:2]) - Vector(pts[i - 1][:2])).normalized()
            n1 = Vector((-d1.y, d1.x)); dot = max(0.45, nn.dot(n1)); nn = nn / dot
        n.append(nn)
    return n

def traka(m, pts, sirina, eps, rgb, pomak=0.0, debljina=0.0, pratiteren=False):
    """traka duž polilinije pts [(X, Y, Z)]: kolovoz, trotoar, staza"""
    if len(pts) < 2: return
    N = _normale(pts); w = sirina / 2
    L = []; R = []
    for p, n in zip(pts, N):
        c = Vector(p[:2]) + n * pomak
        z = (h_at(c.x, -c.y) if pratiteren else p[2]) + eps
        L.append((*(c + n * w), z)); R.append((*(c - n * w), z))
    for i in range(len(pts) - 1):
        m.poly([R[i], R[i + 1], L[i + 1], L[i]], rgb)
        if debljina > 0:
            for A, B in ((L, -1), (R, 1)):
                a0 = A[i]; a1 = A[i + 1]
                q = [(a0[0], a0[1], a0[2] - debljina), (a1[0], a1[1], a1[2] - debljina), a1, a0]
                m.poly(q if B > 0 else q[::-1], rgb)

def isprekidana(m, pts, eps, crta=3.0, razmak=6.0, sir=0.13):
    seg = []
    for a, b in zip(pts[:-1], pts[1:]):
        seg.append((Vector(a), Vector(b)))
    s = 0.0; nxt = 2.0
    for a, b in seg:
        d = b - a; L = Vector(d[:2]).length
        while nxt + crta <= s + L:
            t0 = (nxt - s) / L; t1 = (nxt + crta - s) / L
            p0 = a + d * t0; p1 = a + d * t1; dd = Vector((p1 - p0)[:2]).normalized(); n = Vector((-dd.y, dd.x)) * sir / 2
            m.poly([(p0.x - n.x, p0.y - n.y, p0.z + eps), (p1.x - n.x, p1.y - n.y, p1.z + eps),
                    (p1.x + n.x, p1.y + n.y, p1.z + eps), (p0.x + n.x, p0.y + n.y, p0.z + eps)], boja('oznaka'))
            nxt += crta + razmak
        s += L

def most(kol, pts, sirina, wz):
    """ploča mosta, pješačke staze, ograda i stubovi u rijeci"""
    m = Mreza('Gradski most · konstrukcija'); og = Mreza('Gradski most · ograda')
    traka(m, pts, sirina + 3.0, -0.05, boja('beton'), debljina=1.1)
    for s in (-1, 1):
        traka(m, pts, 1.6, 0.20, boja('trotoar'), pomak=s * (sirina / 2 + 0.6), debljina=0.25)
    N = _normale(pts); P = [Vector(p) for p in pts]
    L = sum((P[i + 1] - P[i]).length for i in range(len(P) - 1))
    for s in (-1, 1):
        # stubići ograde svakih 2 m i rukohvat
        acc = 0.0
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; d = b - a; l = d.length; n = (N[i] + N[i + 1]) / 2
            ang = math.atan2(d.y, d.x); off = n * s * (sirina / 2 + 1.35)
            c = (a + b) / 2 + Vector((off.x, off.y, 0))
            og.kutija(c.x, c.y, c.z + 1.05, l, 0.07, 0.07, ang, boja('ograda'))
            og.kutija(c.x, c.y, c.z + 0.55, l, 0.04, 0.04, ang, boja('ograda'))
            t = 0.0
            while t < l:
                q = a + d * (t / l) + Vector((off.x, off.y, 0))
                og.kutija(q.x, q.y, q.z + 0.2, 0.06, 0.06, 0.9, ang, boja('ograda'))
                t += 2.0
    # stubovi u rijeci
    acc = 0.0; sljedeci = 22.0
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; d = b - a; l = d.length
        while sljedeci <= acc + l and sljedeci < L - 10:
            q = a + d * ((sljedeci - acc) / l)
            m.kutija(q.x, q.y, wz - 2.5, 1.4, sirina - 1.0, q.z - 1.1 - (wz - 2.5), math.atan2(d.y, d.x), boja('beton'))
            sljedeci += 24.0
        acc += l
    m.objekat(kol, mat_atribut('Most · beton', 0.8)); og.objekat(kol, mat_atribut('Most · ograda', 0.4))

def _ico(bm, c, r, sz=0.9, sub=1):
    g = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=(1, 1, sz), verts=g['verts']); bmesh.ops.translate(bm, vec=c, verts=g['verts']); return g

def _cyl(bm, c, r, h, seg=7, r2=None):
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, vec=(c[0], c[1], c[2] + h / 2), verts=g['verts']); return g

def _obj(kol, ime, bm, mats, mi_faces=None):
    me = D.meshes.new(ime); bm.to_mesh(me); bm.free()
    for m_ in mats: me.materials.append(m_)
    if mi_faces:
        for p, mi in zip(me.polygons, mi_faces): p.material_index = mi
    o = D.objects.new(ime, me); kol.objects.link(o); return o

def prototipovi(kol):
    """jedan model stabla / svjetiljke, crtan na stotinama mjesta kao instanca"""
    import random as _r
    out = {'listopadno': [], 'cetinar': [], 'grm': []}
    deb = mat_boja('Stablo · deblo', (0.33, 0.23, 0.15))
    # okrugle pune krošnje u više nijansi (po uzoru na sarajevo.mapa.ba)
    NIJANSE = [(0.25, 0.50, 0.10), (0.17, 0.41, 0.09), (0.34, 0.58, 0.13), (0.11, 0.30, 0.08),
               (0.14, 0.43, 0.17), (0.28, 0.43, 0.10), (0.42, 0.62, 0.16), (0.19, 0.46, 0.12)]
    zel = [mat_boja('Stablo · krošnja %d' % i, c, 0.85) for i, c in enumerate(NIJANSE)]
    def krosnja(ime, v, deblo, blobovi, boje):
        """blobovi: (x, y, z, poluprečnik, spljoštenost, indeks boje u 'boje')"""
        c = D.collections.new(ime); kol.children.link(c)
        bm = bmesh.new(); mi = []
        if deblo:
            _cyl(bm, (0, 0, 0), deblo[0], deblo[1]); mi += [0] * (len(bm.faces) - len(mi))
        for x, y, z, r, sz, bi in blobovi:
            _ico(bm, (x, y, z), r, sz, 2); mi += [bi + 1] * (len(bm.faces) - len(mi))
        _obj(c, ime, bm, [deb] + boje, mi)
        return c
    # (poluprečnik, visina debla, broj grudvi, širina rasporeda, spljoštenost)
    OBLICI = [(2.3, 2.4, 6, 1.5, 0.82), (2.7, 2.8, 5, 1.7, 0.78), (1.9, 2.2, 7, 1.3, 0.86), (2.2, 3.4, 5, 0.9, 1.0),
              (3.0, 2.6, 6, 2.1, 0.72), (1.7, 2.0, 4, 1.0, 0.9), (2.0, 3.6, 6, 0.8, 1.15), (2.5, 2.2, 7, 1.9, 0.76)]
    for v, (r, h, n, sir, sz) in enumerate(OBLICI):
        rr = _r.Random(100 + v)
        svijetla = zel[(v + 2) % len(zel)] if v % 3 else zel[6]
        blobovi = [(0, 0, h + r * 0.75, r, sz, 0)]
        for j in range(n):
            u = j / n * math.tau + rr.uniform(-0.4, 0.4)
            blobovi.append((math.cos(u) * sir, math.sin(u) * sir, h + r * 0.45 + rr.uniform(-0.4, 0.9),
                            r * rr.uniform(0.52, 0.7), sz, 1 if j % 3 == 0 else 0))
        blobovi.append((rr.uniform(-0.5, 0.5), rr.uniform(-0.5, 0.5), h + r * 1.35, r * 0.62, sz, 1))
        out['listopadno'].append(krosnja('Proto · listopadno %d' % v, v, (0.22, h + 1.0), blobovi, [zel[v], svijetla]))
    # četinari: vitka smrča i širi bor
    tamne = [mat_boja('Stablo · četinar %d' % i, c, 0.85) for i, c in enumerate([(0.09, 0.26, 0.13), (0.14, 0.31, 0.11)])]
    for v, slojevi in enumerate([[(2.2, 1.2, 3.4), (1.75, 3.0, 3.0), (1.2, 4.8, 2.8)], [(2.6, 1.8, 2.6), (2.1, 3.2, 2.4), (1.4, 4.4, 2.2)]]):
        c = D.collections.new('Proto · četinar %d' % v); kol.children.link(c)
        bm = bmesh.new(); _cyl(bm, (0, 0, 0), 0.2, 1.6); nf = len(bm.faces)
        for r, z, hh in slojevi: _cyl(bm, (0, 0, z), r, hh, 9, 0.15)
        _obj(c, 'Proto · četinar %d' % v, bm, [deb, tamne[v]], [0] * nf + [1] * (len(bm.faces) - nf))
        out['cetinar'].append(c)
    # grmlje: niske grudve bez debla
    for v in range(3):
        rr = _r.Random(300 + v)
        blobovi = [(rr.uniform(-1.3, 1.3), rr.uniform(-1.3, 1.3), rr.uniform(0.35, 0.7), rr.uniform(0.65, 1.15), 0.75, 0)
                   for _ in range(3 + v)]
        out['grm'].append(krosnja('Proto · grm %d' % v, v, None, blobovi, [zel[(v * 3 + 1) % len(zel)]]))
    c = D.collections.new('Proto · svjetiljka'); kol.children.link(c)
    bm = bmesh.new(); _cyl(bm, (0, 0, 0), 0.09, 6.0, 8, 0.06)
    g = bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(1.4, 0.08, 0.08), verts=g['verts']); bmesh.ops.translate(bm, vec=(0.65, 0, 5.9), verts=g['verts'])
    nf = len(bm.faces)
    _cyl(bm, (1.3, 0, 5.7), 0.32, 0.18, 12, 0.18)
    _obj(c, 'Proto · svjetiljka', bm, [mat_boja('Rasvjeta · stub', (0.45, 0.47, 0.49), 0.4, 0.6), mat_boja('Rasvjeta · glava', (0.95, 0.92, 0.82), 0.3, 0, 1.5)],
         [0] * nf + [1] * (len(bm.faces) - nf))
    out['svjetiljka'] = c
    return out

def svjetlo(sc, sunce):
    s = D.lights.new('Sunce', 'SUN'); s.energy = sunce.get('jacina', 4.2); s.angle = math.radians(1.5)
    s.color = tuple(sunce.get('boja', (1.0, 0.95, 0.86)))          # toplo kasno-popodnevno sunce
    o = D.objects.new('Sunce', s); sc.collection.objects.link(o)
    el = math.radians(sunce['elevacija']); az = math.radians(sunce['azimut'])
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))   # azimut od sjevera (+Y)
    o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    w = D.worlds.new('Nebo'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (0.60, 0.70, 0.85, 1); bg.inputs['Strength'].default_value = sunce.get('nebo', 0.55)
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except Exception:
        pass
    # 'Standard' čuva boje palete (AgX ih ispere); malo kontrasta kao karta Sarajeva
    for attr, val in (('view_transform', 'Standard'), ('look', 'Medium High Contrast'), ('exposure', -0.2)):
        try: setattr(sc.view_settings, attr, val)
        except Exception: pass
    for attr, val in (('use_gtao', True), ('gtao_distance', 2.0), ('use_shadows', True), ('shadow_ray_count', 2),
                      ('shadow_step_count', 8), ('use_raytracing', True)):
        try: setattr(sc.eevee, attr, val)
        except Exception: pass

def instance_na_tackama(kol, ime, tacke, proto):
    """mnogo kopija jednog prototipa preko Geometry Nodes (tačke s atributima velicina i rot);
    za stabla izvan zone detalja, gdje bi hiljade zasebnih objekata usporile Blender"""
    if not tacke: return None
    me = D.meshes.new(ime); me.from_pydata([(x, y, z) for x, y, z, s, r in tacke], [], []); me.update()
    for n, i in (('velicina', 3), ('rot', 4)):
        a = me.attributes.new(n, 'FLOAT', 'POINT'); a.data.foreach_set('value', [t[i] for t in tacke])
    ng = D.node_groups.new(ime, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    ul = N.new('NodeGroupInput'); iz = N.new('NodeGroupOutput')
    iop = N.new('GeometryNodeInstanceOnPoints')
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = proto
    vel = N.new('GeometryNodeInputNamedAttribute'); vel.data_type = 'FLOAT'; vel.inputs['Name'].default_value = 'velicina'
    rot = N.new('GeometryNodeInputNamedAttribute'); rot.data_type = 'FLOAT'; rot.inputs['Name'].default_value = 'rot'
    xyz = N.new('ShaderNodeCombineXYZ')
    L.new(ul.outputs['Geometry'], iop.inputs['Points']); L.new(ci.outputs[0], iop.inputs['Instance'])
    L.new(vel.outputs['Attribute'], iop.inputs['Scale']); L.new(rot.outputs['Attribute'], xyz.inputs['Z'])
    L.new(xyz.outputs['Vector'], iop.inputs['Rotation']); L.new(iop.outputs['Instances'], iz.inputs['Geometry'])
    o = D.objects.new(ime, me); kol.objects.link(o)
    m = o.modifiers.new('Instance', 'NODES'); m.node_group = ng
    return o
