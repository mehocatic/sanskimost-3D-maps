# Zima na izgrađenoj sceni (samo u memoriji, scena.blend se ne mijenja): snijeg leži na svemu što
# gleda prema gore (tlo, krovovi, krošnje), zelenilo je mrtvo, asfalt napola očišćen, svjetlo hladnije.
# Poziva ga plocice.py (ZIMA=1) i oštri sloj; uz noć se prvo radi zima, pa noc.pripremi.
import bpy

D = bpy.data
SNIJEG = (0.78, 0.82, 0.89)
BEZ = ('staklo', 'rotacija', 'natpis', 'rasvjeta', 'prozor', 'izlog')   # ovo ostaje kakvo jeste
GRUPA = 'Zima · snijeg'


def grupa():
    """boja površine -> boja pod snijegom, po nagibu u svijetu"""
    g = D.node_groups.get(GRUPA)
    if g: return g
    g = D.node_groups.new(GRUPA, 'ShaderNodeTree')
    g.interface.new_socket('Boja', in_out='INPUT', socket_type='NodeSocketColor')
    s = g.interface.new_socket('Pokrivenost', in_out='INPUT', socket_type='NodeSocketFloat')
    s.default_value = 1.0
    g.interface.new_socket('Boja', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = g.nodes, g.links

    def ulaz(c, i, v):
        if isinstance(v, (int, float, tuple)): c.inputs[i].default_value = v
        else: L.new(v, c.inputs[i])

    def racun(op, a, b=0.0):
        c = N.new('ShaderNodeMath'); c.operation = op; ulaz(c, 0, a); ulaz(c, 1, b); return c.outputs[0]

    def vektor(op, a, b):
        c = N.new('ShaderNodeVectorMath'); c.operation = op; ulaz(c, 0, a); ulaz(c, 1, b); return c.outputs[0]

    def skaliraj(a, f):
        c = N.new('ShaderNodeVectorMath'); c.operation = 'SCALE'; ulaz(c, 0, a); ulaz(c, 'Scale', f); return c.outputs[0]

    def pretopi(a, b, f):
        return vektor('ADD', a, skaliraj(vektor('SUBTRACT', b, a), f))

    def raspon(v, od, do, u0=0.0, u1=1.0):
        c = N.new('ShaderNodeMapRange')
        for i, x in enumerate((v, od, do, u0, u1)): ulaz(c, i, x)
        return c.outputs[0]

    ul = N.new('NodeGroupInput'); iz = N.new('NodeGroupOutput')
    boja = ul.outputs['Boja']
    rgb = N.new('ShaderNodeSeparateColor'); ulaz(rgb, 0, boja)
    R, G, B = rgb.outputs[0], rgb.outputs[1], rgb.outputs[2]
    najvise = racun('MAXIMUM', R, racun('MAXIMUM', G, B))
    najmanje = racun('MINIMUM', R, racun('MINIMUM', G, B))

    # zelenilo zimi: smeđesivo, iste svjetline
    zeleno = raspon(racun('SUBTRACT', G, racun('MAXIMUM', R, B)), 0.015, 0.08)
    svjetlina = racun('ADD', racun('MULTIPLY', R, 0.3), racun('ADD', racun('MULTIPLY', G, 0.55), racun('MULTIPLY', B, 0.15)))
    mrtvo = skaliraj((1.02, 0.94, 0.84), svjetlina)
    podloga = pretopi(boja, mrtvo, racun('MULTIPLY', zeleno, 0.85))

    geo = N.new('ShaderNodeNewGeometry')
    n = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], n.inputs[0])
    gore = raspon(n.outputs['Z'], 0.28, 0.93)                     # na kosim krovovima boja malo proviruje
    # asfalt (taman i bez boje): na njemu je snijega manje, da se ceste vide
    asfalt = racun('MULTIPLY', racun('LESS_THAN', najvise, 0.30),
                   racun('LESS_THAN', racun('SUBTRACT', najvise, najmanje), 0.025))
    sum_ = N.new('ShaderNodeTexNoise'); L.new(geo.outputs['Position'], sum_.inputs['Vector'])
    sum_.inputs['Scale'].default_value = 0.11; sum_.inputs['Detail'].default_value = 3.0
    krpe = raspon(sum_.outputs[0], 0.36, 0.60, 0.80, 1.0)

    f = racun('MULTIPLY', gore, ul.outputs['Pokrivenost'])
    f = racun('MULTIPLY', f, krpe)
    f = racun('MULTIPLY', f, racun('SUBTRACT', 1.0, racun('MULTIPLY', asfalt, 0.55)))
    L.new(pretopi(podloga, SNIJEG, f), iz.inputs['Boja'])
    return g


def materijal(m):
    if m.get('zima') or not m.use_nodes: return False
    ime = m.name.lower()
    if any(r in ime for r in BEZ): return False
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return False
    ulaz = b.inputs['Base Color']
    izvor = ulaz.links[0].from_socket if ulaz.is_linked else None
    if 'voda' in ime:                                                  # rijeka teče i zimi, samo hladnija
        c = nt.nodes.new('ShaderNodeVectorMath'); c.operation = 'MULTIPLY'; c.inputs[1].default_value = (0.62, 0.72, 0.86)
        if izvor: nt.links.new(izvor, c.inputs[0])
        else: c.inputs[0].default_value = tuple(ulaz.default_value)[:3]
        nt.links.new(c.outputs[0], ulaz)
    else:
        c = nt.nodes.new('ShaderNodeGroup'); c.node_tree = grupa()
        if izvor: nt.links.new(izvor, c.inputs['Boja'])
        else: c.inputs['Boja'].default_value = tuple(ulaz.default_value)
        nt.links.new(c.outputs['Boja'], ulaz)
    m['zima'] = 1
    return True


def materijali():
    return sum(materijal(m) for m in list(D.materials))


def svjetlo(sc):
    s = D.objects['Sunce'].data
    s.energy = 2.9; s.color = (1.0, 0.94, 0.88)                       # nisko zimsko sunce
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.66, 0.74, 0.90, 1); bg.inputs['Strength'].default_value = 0.62
    sc.view_settings.exposure = -0.32                                  # bijelo ne smije pregorjeti


def pripremi(sc):
    svjetlo(sc)
    print('[zima] materijala %d' % materijali(), flush=True)
