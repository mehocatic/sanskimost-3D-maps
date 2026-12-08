# Zajednički dijelovi za module ručno modeliranih zgrada: boje (sRGB heks), tlo, tlocrti,
# pročelja po stranicama tlocrta, uvlačenje poligona, krovovi i natpisi.
import bpy, os, sys, math
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, citaj
import kit

D = bpy.data; k = konfig(); o = okvir(k)
tlocrti = {b['id']: b['points'] for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
_ter = D.objects['Teren']
TB = BVHTree.FromPolygons([_ter.matrix_world @ v.co for v in _ter.data.vertices], [list(p.vertices) for p in _ter.data.polygons])

def boja(h):
    def lin(c): c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16)) for i in (1, 3, 5))

def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0

def B(p): return Vector((p[0], -p[1]))                      # lokalno (x, z) -> Blender (x, y)

def kolekcija(ime):
    c = D.collections.new(ime); bpy.context.scene.collection.children.link(c); return c

def smjer_ccw(pts):
    if sum(pts[i - 1].x * pts[i].y - pts[i].x * pts[i - 1].y for i in range(len(pts))) < 0: pts.reverse()
    return pts

def tlocrt(izvor):
    """OSM id ili popis tačaka [x, z] -> Blender tačke, suprotno od kazaljke"""
    pts = [B(p) for p in (tlocrti[izvor] if isinstance(izvor, str) else izvor)]
    if (pts[0] - pts[-1]).length < 0.1: pts.pop()
    return smjer_ccw(pts)

def lice(P, m, i, z0):
    """alati za i-tu stranicu tlocrta: dužina, smjer, normala, kutija uz zid, ploha na zidu, tačka"""
    a, b = P[i], P[(i + 1) % len(P)]; L = (b - a).length
    u = (b - a) / L; n = Vector((u.y, -u.x)); ang = math.atan2(u.y, u.x)
    def blok(s, z, sir, dub, vis, rgb, van=0.0):
        p = a + u * s + n * (van + dub / 2); m.kutija(p.x, p.y, z0 + z, sir, dub, vis, ang, rgb)
    def ploha(s0, s1, za, zb, rgb, van=0.0):
        p, q = a + u * s0 + n * van, a + u * s1 + n * van
        m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
    def tacka(s, z, van=0.0):
        p = a + u * s + n * van; return (p.x, p.y, z0 + z)
    return L, u, n, blok, ploha, tacka

def normala(P, i):
    d = P[(i + 1) % len(P)] - P[i]; return Vector((d.y, -d.x)).normalized()

def uvuci(P, d):
    """poligon uvučen za d metara (za gornji rub mansardnog krova)"""
    out = []
    for i in range(len(P)):
        n0, n1 = normala(P, i - 1), normala(P, i)
        s = n0 + n1; c = 1.0 + n0.dot(n1)
        out.append(P[i] - s * (d / max(0.35, c)))
    return out

def ploha_krova(m, P, z, rgb):
    for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
        q = [P[i] for i in tri]
        if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
        m.poly([(p.x, p.y, z) for p in q], rgb)

def ploha_po_terenu(m, P, zf, rgb, najvise=2.5):
    """poligon pun tačaka (stranice do 'najvise' m), svaka na visini zf(tačka): ravni rubovi, prati teren"""
    def dijeli(a, b, c):
        d = [(b - a).length, (c - b).length, (a - c).length]; i = d.index(max(d))
        if d[i] <= najvise:
            if (b - a).cross(c - a) < 0: b, c = c, b
            m.poly([(t.x, t.y, zf(t)) for t in (a, b, c)], rgb); return
        t = [a, b, c]; p, q, r = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; s = (p + q) / 2
        dijeli(p, s, r); dijeli(s, q, r)
    for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
        dijeli(*[P[i] for i in tri])

def mansarda(m, P, z, vis, uvlaka, pre, rgb, vrh=None):
    """strehа s prepustom pre, kose strane uvučene za uvlaka i ravan vrh"""
    dno, gore = uvuci(P, -pre), uvuci(P, uvlaka)
    for i in range(len(P)):
        j = (i + 1) % len(P)
        m.poly([(dno[i].x, dno[i].y, z), (dno[j].x, dno[j].y, z), (gore[j].x, gore[j].y, z + vis), (gore[i].x, gore[i].y, z + vis)], rgb)
    ploha_krova(m, gore, z + vis, vrh or rgb)
    ploha_krova(m, dno, z - 0.02, rgb)

def obje_strane(m, pts, rgb):
    m.poly(pts, rgb); m.poly(pts[::-1], rgb)

def greda(m, a, b, deb, rgb):
    """kvadratna greda između dvije tačke (x, y, z)"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized()
    p = d.orthogonal().normalized() * deb / 2; q = d.cross(p).normalized() * deb / 2
    rub = [p + q, -p + q, -p - q, p - q]
    for i in range(4):
        r0, r1 = rub[i], rub[(i + 1) % 4]
        obje_strane(m, [tuple(a + r0), tuple(a + r1), tuple(b + r1), tuple(b + r0)], rgb)

def tekst(col, ime, red, mjesto, n, visina, sirina, rgb, sjaj=0.0):
    c = D.curves.new(ime, 'FONT'); c.body = red; c.size = visina
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.04; c.offset = visina * 0.02
    ob = D.objects.new(ime, c); col.objects.link(ob); ob.location = mjesto
    ob.rotation_euler = (math.pi / 2, 0, math.atan2(n.x, -n.y))
    bpy.context.view_layer.update()
    if ob.dimensions.x > sirina: s = sirina / ob.dimensions.x; ob.scale = (s, s, 1)
    c.materials.append(kit.mat_boja('Natpis %.2f %.2f %.2f' % tuple(rgb), rgb, 0.5, emit=sjaj))

def unutra(P, t):
    h = False
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a.y > t.y) != (b.y > t.y) and t.x < a.x + (b.x - a.x) * (t.y - a.y) / (b.y - a.y): h = not h
    return h

def auto(m, p, ang, z, rgb):
    """parkirano auto, dužina u smjeru ang"""
    ca, sa = math.cos(ang), math.sin(ang)
    m.kutija(p.x, p.y, z + 0.25, 4.2, 1.8, 0.65, ang, rgb)
    m.kutija(p.x - ca * 0.3, p.y - sa * 0.3, z + 0.9, 2.2, 1.65, 0.55, ang, boja('#566a7c'))
    m.kutija(p.x - ca * 0.3, p.y - sa * 0.3, z + 1.45, 1.9, 1.6, 0.1, ang, rgb)
    for du in (-1.35, 1.35):
        m.kutija(p.x + ca * du, p.y + sa * du, z, 0.7, 1.9, 0.5, ang, boja('#262628'))

AUTA = [boja(h) for h in ('#23262b', '#d8d9db', '#9c1f1f', '#2a4676', '#6b7078', '#c9ccd1')]

def ocisti_zelenilo(uslov):
    """ukloni generička stabla (instance i tačke) i svjetiljke gdje uslov(tačka u Blender XY) vrijedi"""
    import bmesh
    for korijen in ('Vegetacija', 'Rasvjeta'):
        r = D.objects.get(korijen)
        for ob in list(r.children) if r else []:
            t = ob.matrix_world.translation
            if uslov(Vector((t.x, t.y))):
                for ch in list(ob.children_recursive): D.objects.remove(ch, do_unlink=True)
                D.objects.remove(ob, do_unlink=True)
    for ob in D.objects:
        if ob.type != 'MESH' or not ob.name.startswith('Stabla · '): continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        van = [v for v in bm.verts if uslov(Vector((v.co.x, v.co.y)))]
        if van:
            bmesh.ops.delete(bm, geom=van, context='VERTS'); bm.to_mesh(ob.data)
        bm.free()

# --- svjetla: oznake (prazni objekti) koje čitaju noćni render (noc.py) i stranica /mapa -------------
def oznaka(col, ime, mjesto, **osobine):
    e = D.objects.new(ime, None); e.location = mjesto; col.objects.link(e)
    for kljuc, v in osobine.items(): e[kljuc] = v
    return e

ROTACIJA = {'plava': '#2f6bff', 'crvena': '#ff2a1f'}

def rotacija(col, p, ang, z, razmak=0.45, boje=('plava', 'crvena'), trepce=True):
    """rotaciono svjetlo na krovu vozila: dvije kutije poprijeko; kad trepce, i oznaka za treptanje"""
    v = Vector((-math.sin(ang), math.cos(ang)))
    for strana, ime in zip((1, -1), boje):
        q = p + v * (razmak * strana)
        mr = kit.Mreza('Rotacija ' + ime); mr.kutija(q.x, q.y, z, 0.42, 0.6, 0.26, ang, boja(ROTACIJA[ime]))
        mr.objekat(col, kit.mat_boja('Rotacija ' + ime, boja(ROTACIJA[ime]), 0.35))
        if not trepce: continue
        oznaka(col, 'Treptaj ' + ime, (q.x, q.y, z + 0.3), faza=0 if strana > 0 else 1,
               sx=v.x * strana, sy=v.y * strana)                  # na koju stranu vozila pada odsjaj

def policijski_auto(col, m, p, ang, z):
    """bijelo-plavi policijski automobil; parkiranim je rotacija ugašena (vozi se samo onaj na karti)"""
    auto(m, p, ang, z, boja('#eeece5'))
    plava = boja('#1f4a9c'); ca, sa = math.cos(ang), math.sin(ang)
    m.kutija(p.x, p.y, z + 0.5, 4.22, 1.84, 0.22, ang, plava)
    m.kutija(p.x + ca * 1.45, p.y + sa * 1.45, z + 0.9, 1.1, 1.7, 0.05, ang, plava)
    m.kutija(p.x - ca * 0.3, p.y - sa * 0.3, z + 1.55, 0.35, 1.3, 0.08, ang, boja('#2b2d31'))
    rotacija(col, Vector((p.x - ca * 0.3, p.y - sa * 0.3)), ang, z + 1.6, 0.36, trepce=False)

def hitna_pomoc(col, m, p, ang, z):
    """bijelo ambulantno kombi vozilo s crvenom trakom; rotacija je ugašena"""
    bijela, crvena, staklo_ = boja('#f4f3ef'), boja('#d0322a'), boja('#566a7c')
    u = Vector((math.cos(ang), math.sin(ang)))
    q = p - u * 0.6; m.kutija(q.x, q.y, z + 0.4, 3.9, 2.1, 2.0, ang, bijela)
    m.kutija(q.x, q.y, z + 1.15, 3.94, 2.14, 0.28, ang, crvena)
    m.kutija(q.x, q.y, z + 1.55, 0.3, 2.16, 0.75, ang, crvena)
    m.kutija(q.x, q.y, z + 1.8, 0.9, 2.17, 0.26, ang, crvena)
    m.kutija(q.x, q.y, z + 2.4, 1.2, 0.34, 0.03, ang, crvena); m.kutija(q.x, q.y, z + 2.4, 0.34, 1.2, 0.035, ang, crvena)
    q = p + u * 2.0; m.kutija(q.x, q.y, z + 0.4, 1.3, 2.05, 0.85, ang, bijela)
    q = p + u * 1.8; m.kutija(q.x, q.y, z + 1.25, 0.9, 1.98, 0.7, ang, staklo_); m.kutija(q.x, q.y, z + 1.95, 0.95, 2.02, 0.14, ang, bijela)
    for du in (-1.8, 1.7):
        r = p + u * du; m.kutija(r.x, r.y, z, 0.78, 2.18, 0.62, ang, boja('#262628'))
    rotacija(col, p + u * 1.15, ang, z + 2.4, 0.55, ('plava', 'plava'), trepce=False)

def podloga(m, pts, rgb, dz=0.07, ocisti=True):
    """ploha po terenu iz lokalnih tačaka (x, z); po potrebi ukloni generičko zelenilo ispod"""
    P = smjer_ccw([B(p) for p in pts])
    if ocisti: ocisti_zelenilo(lambda t: unutra(P, t))
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, 2.0)
    return P

def drvo(col, p, velicina=0.8, rnd=None):
    """listopadno stablo (isti prototip kao ostatak karte) na lokalnoj tački (x, z)"""
    vrste = [c for c in D.collections if c.name.startswith('Proto · listopadno')]
    if not vrste: return None
    q = B(p); e = D.objects.new('Ručno stablo', None); e.instance_type = 'COLLECTION'
    e.instance_collection = vrste[rnd.randrange(len(vrste)) if rnd else 0]
    e.location = (q.x, q.y, zt(q.x, q.y) - 0.2); e.scale = (velicina,) * 3
    e.rotation_euler = (0, 0, rnd.uniform(0, math.tau) if rnd else 0.0); col.objects.link(e)
    return e

def ograda(m, tacke, visina, rgb, stub=2.5, precke=(1.0,), deb=0.08):
    """ograda od stubova i prečki po terenu kroz lokalne tačke (x, z); precke su dijelovi visine"""
    for a, b in zip(tacke, tacke[1:]):
        a, b = B(a), B(b); br = max(1, round((b - a).length / stub))
        for i in range(br + 1):
            p = a.lerp(b, i / br); z = zt(p.x, p.y)
            greda(m, (p.x, p.y, z), (p.x, p.y, z + visina), deb * 1.4, rgb)
            if i == br: break
            q = a.lerp(b, (i + 1) / br); zq = zt(q.x, q.y)
            for h in precke: greda(m, (p.x, p.y, z + visina * h), (q.x, q.y, zq + visina * h), deb, rgb)

def zid(m, tacke, visina, debljina, rgb, kapa=None):
    """puni zid po terenu kroz lokalne tačke (x, z), u komadima od oko 2 m"""
    for a, b in zip(tacke, tacke[1:]):
        a, b = B(a), B(b); br = max(1, round((b - a).length / 2.0)); u = (b - a).normalized()
        for i in range(br):
            p, q = a.lerp(b, i / br), a.lerp(b, (i + 1) / br); c = (p + q) / 2
            z = min(zt(p.x, p.y), zt(q.x, q.y)); ang = math.atan2(u.y, u.x)
            m.kutija(c.x, c.y, z - 0.2, (q - p).length + 0.02, debljina, visina + 0.2, ang, rgb)
            if kapa: m.kutija(c.x, c.y, z + visina, (q - p).length + 0.02, debljina + 0.1, 0.1, ang, kapa)

def dvovodni(m, P, z, vis, pre, rgb, zabat):
    """krov na dvije vode nad četverougaonim tlocrtom P; sljeme ide po dužoj strani, zabati u boji zida"""
    if (P[1] - P[0]).length < (P[2] - P[1]).length: P = P[1:] + P[:1]
    Q = uvuci(P, -pre)
    r0, r1 = (Q[3] + Q[0]) / 2, (Q[1] + Q[2]) / 2
    def t(p, h): return (p.x, p.y, h)
    m.poly([t(Q[0], z), t(Q[1], z), t(r1, z + vis), t(r0, z + vis)], rgb)
    m.poly([t(Q[2], z), t(Q[3], z), t(r0, z + vis), t(r1, z + vis)], rgb)
    for a, b in ((P[1], P[2]), (P[3], P[0])):
        m.poly([t(a, z), t(b, z), t((a + b) / 2, z + vis * 0.96)], zabat)
    ploha_krova(m, Q, z - 0.02, rgb)

def valjak(m, p, r, z0, h, rgb, seg=14, vrh=0.0):
    """uspravan valjak na Blender tački p; vrh > 0 dodaje kupasti poklopac te visine"""
    K = [(p.x + r * math.cos(math.tau * i / seg), p.y + r * math.sin(math.tau * i / seg)) for i in range(seg)]
    for i in range(seg):
        a, b = K[i], K[(i + 1) % seg]
        m.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z0 + h), (a[0], a[1], z0 + h)], rgb)
        m.poly([(a[0], a[1], z0 + h), (b[0], b[1], z0 + h), (p.x, p.y, z0 + h + vrh)], rgb)
