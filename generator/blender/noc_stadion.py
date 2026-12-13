# Noćni reflektori stadiona Rudara (samo u memoriji, scena.blend se ne mijenja): žarišta na četiri stuba,
# jaki sjaj lampi, svijetli zraci prema igralištu, meki bazeni svjetla na travi i halo oko lampi.
# Poziva ga noc.pripremi za okvir 'stadion-rudara'. Lampe su oznake 'Reflektor lampa' koje pravi opcina/stadion.py.
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

D = bpy.data
BIJELO = (1.0, 0.95, 0.84)             # hladno-topla bijela metalhalogena lampa
SNAGA = 30000.0                        # W po stubu (žarište), obrazac tačkastog svjetla: E = P / (4 pi^2 d^2)


def lampe():
    return [o for o in D.objects if o.name.startswith('Reflektor lampa')]


def stubovi(ls):
    """lampe grupisane po stubu: {(x, y): [lampe]}"""
    g = {}
    for o in ls: g.setdefault(tuple(round(v, 1) for v in o['stub']), []).append(o)
    return g


def tlo_fn():
    ter = D.objects['Teren']
    TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
    def zt(x, y, z):
        h = TB.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))[0]; return h.z if h else z
    return zt


def blend_mat(ime, rgb, jacina, facing=0.0, atribut=None, faktor=1.0):
    """aditivni providni materijal: sjaj * (atribut 'Jacina') * (|N.I|^facing); rub providan"""
    m = D.materials.new(ime); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*rgb, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); zb = nt.nodes.new('ShaderNodeAddShader'); izl = nt.nodes.new('ShaderNodeOutputMaterial')
    snaga = nt.nodes.new('ShaderNodeValue'); snaga.outputs[0].default_value = jacina * faktor
    cur = snaga.outputs[0]
    if atribut:
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = atribut
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        nt.links.new(cur, mu.inputs[0]); nt.links.new(at.outputs['Fac'], mu.inputs[1]); cur = mu.outputs[0]
    if facing:
        g = nt.nodes.new('ShaderNodeNewGeometry')
        dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
        nt.links.new(g.outputs['Normal'], dp.inputs[0]); nt.links.new(g.outputs['Incoming'], dp.inputs[1])
        ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(dp.outputs['Value'], ab.inputs[0])
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = facing
        nt.links.new(ab.outputs[0], pw.inputs[0])
        mu2 = nt.nodes.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'
        nt.links.new(cur, mu2.inputs[0]); nt.links.new(pw.outputs[0], mu2.inputs[1]); cur = mu2.outputs[0]
    nt.links.new(cur, em.inputs['Strength'])
    nt.links.new(tr.outputs[0], zb.inputs[0]); nt.links.new(em.outputs[0], zb.inputs[1]); nt.links.new(zb.outputs[0], izl.inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    try: m.use_backface_culling = False
    except Exception: pass
    return m


def predmet(ime, V, F, mat, atr=None):
    me = D.meshes.new(ime); me.from_pydata(V, [], F); me.update()
    if atr:
        a = me.attributes.new('Jacina', 'FLOAT', 'POINT'); a.data.foreach_set('value', atr)
    me.materials.append(mat)
    o = D.objects.new(ime, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    return o


def paneli(ls):
    """užarene lice lampi: jarko bijelo"""
    V, F = [], []
    for o in ls:
        p = o.location; n = Vector((o['n'][0], o['n'][1], 0)); e = Vector((o['e'][0], o['e'][1], 0)); i = len(V)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(p + n * 0.02 + e * 0.30 * a + Vector((0, 0, 0.24 * b)))
        F.append((i, i + 1, i + 2, i + 3)); F.append((i + 3, i + 2, i + 1, i))
    m = D.materials.new('Noć · reflektor lice'); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Color'].default_value = (*BIJELO, 1); b.inputs['Emission Strength'].default_value = 40.0
    me = D.meshes.new('Noć · reflektor lice'); me.from_pydata(V, [], F); me.update(); me.materials.append(m)
    o = D.objects.new('Noć · reflektor lice', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False


def halo(grupe):
    """kugle čija prozirnost zavisi od ugla gledanja: isti sjaj iz svakog pogleda (kamera se okreće po azimutu)"""
    V, F, A = [], [], []
    def kugla(c, r, jac, B=16, L=32):
        i0 = len(V)
        for a in range(B + 1):
            t = math.pi * a / B
            for b in range(L):
                s = 2 * math.pi * b / L
                V.append((c.x + r * math.sin(t) * math.cos(s), c.y + r * math.sin(t) * math.sin(s), c.z + r * math.cos(t))); A.append(jac)
        for a in range(B):
            for b in range(L):
                F.append((i0 + a * L + b, i0 + a * L + (b + 1) % L, i0 + (a + 1) * L + (b + 1) % L, i0 + (a + 1) * L + b))
    for stub, ls in grupe.items():
        c = sum((o.location for o in ls), Vector()) / len(ls) + Vector((ls[0]['n'][0], ls[0]['n'][1], 0)) * 0.6
        kugla(c, 0.65, 1.0); kugla(c, 3.8, 0.5)
    # jedan materijal: kugle se razlikuju samo po polumjeru, pa jače jezgro i blag široki sjaj daju dvije kugle jednakog sjaja i različitog facing-a
    o = predmet('Noć · halo', V, F, blend_mat('Noć · halo', BIJELO, 2.6, facing=2.2, atribut='Jacina'), A)


def zraci(grupe, zt):
    """svjetlosni stožac od svakog stuba do tla: zrak se vidi tamo gdje je 'zrak' gušći pri izvoru, a blijedi prema tlu"""
    V, F, A = [], [], []
    N, M = 28, 14
    DUZINA = 80.0
    for stub, ls in grupe.items():
        c = sum((o.location for o in ls), Vector()) / len(ls)
        cilj = Vector(ls[0]['cilj']); cilj.z = zt(cilj.x, cilj.y, cilj.z) + 0.2
        osa = (cilj - c).normalized()
        a1 = osa.cross(Vector((0, 0, 1))).normalized(); a2 = osa.cross(a1).normalized()
        pol = math.radians(16.0)
        tlo = cilj.z
        i0 = len(V)
        for j in range(M + 1):
            s = j / M
            for k in range(N):
                th = 2 * math.pi * k / N
                d = (osa * math.cos(pol) + (a1 * math.cos(th) + a2 * math.sin(th)) * math.sin(pol)).normalized()
                t = min(DUZINA, (tlo - c.z) / d.z) if d.z < -0.02 else DUZINA
                V.append(c + d * t * s); A.append(max(0.0, (1 - s) ** 1.2) * min(1.0, s * 12))
        for j in range(M):
            for k in range(N):
                F.append((i0 + j * N + k, i0 + j * N + (k + 1) % N, i0 + (j + 1) * N + (k + 1) % N, i0 + (j + 1) * N + k))
    predmet('Noć · zraci', V, F, blend_mat('Noć · zraci', BIJELO, 0.5, facing=1.6, atribut='Jacina'), A)


def bazeni(grupe, zt):
    """mekani bazeni svjetla na igralištu i oko njega (aditivno), po jedan po stubu i jedan zajednički na sredini"""
    V, F, A = [], [], []
    N = 20
    def elipsa(c, rx, ry, ang, jac):
        i0 = len(V); ca, sa = math.cos(ang), math.sin(ang)
        def tacka(u, v):
            x, y = c.x + u * ca - v * sa, c.y + u * sa + v * ca
            V.append((x, y, zt(x, y, c.z) + 0.3))
        tacka(0, 0); A.append(jac)
        for prsten, v in ((0.45, 0.75), (0.8, 0.28), (1.0, 0.0)):
            for k in range(N):
                th = 2 * math.pi * k / N; tacka(rx * prsten * math.cos(th), ry * prsten * math.sin(th)); A.append(jac * v)
        for k in range(N):
            j = (k + 1) % N
            F.append((i0, i0 + 1 + k, i0 + 1 + j))
            for r in range(2): F.append((i0 + 1 + r * N + k, i0 + 1 + (r + 1) * N + k, i0 + 1 + (r + 1) * N + j, i0 + 1 + r * N + j))
    sx = sy = 0.0
    for stub, ls in grupe.items():
        cilj = Vector(ls[0]['cilj']); sx += cilj.x; sy += cilj.y
        elipsa(cilj, 30.0, 22.0, math.atan2(ls[0]['n'][1], ls[0]['n'][0]), 1.0)
    n = len(grupe)
    elipsa(Vector((sx / n, sy / n, Vector(ls[0]['cilj']).z)), 62.0, 40.0, math.atan2(*reversed(ls[0]['e'])) + 0.0, 0.9)
    predmet('Noć · bazeni', V, F, blend_mat('Noć · bazeni', (1.0, 0.93, 0.78), 0.08, atribut='Jacina'), A)


def zarista(grupe):
    for br, (stub, ls) in enumerate(grupe.items()):
        c = sum((o.location for o in ls), Vector()) / len(ls)
        cilj = Vector(ls[0]['cilj'])
        l = D.lights.new('Reflektor stadion %d' % br, 'SPOT'); l.energy = SNAGA; l.color = BIJELO
        l.spot_size = math.radians(78); l.spot_blend = 0.85; l.shadow_soft_size = 1.8
        o = D.objects.new('Reflektor stadion %d' % br, l); bpy.context.scene.collection.objects.link(o)
        o.location = c + Vector((ls[0]['n'][0], ls[0]['n'][1], 0)) * 0.6
        o.rotation_euler = (cilj - o.location).to_track_quat('-Z', 'Y').to_euler()


def pripremi(sc):
    ls = lampe()
    if not ls: print('[noc] stadion: nema lampi'); return
    g = stubovi(ls); zt = tlo_fn()
    zarista(g); paneli(ls); halo(g); zraci(g, zt); bazeni(g, zt)
    print('[noc] reflektori stadiona: %d stubova, %d lampi' % (len(g), len(ls)), flush=True)
