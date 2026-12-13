# Noćno osvjetljenje izgrađene scene (samo u memoriji, scena.blend se ne mijenja): mjesečina i tamno
# nebo, upaljeni prozori i izlozi (dio njih, uvijek isti), svijetle svjetiljke i natpisi, topli krugovi
# svjetla na tlu ispod svjetiljki i reflektori na važnim zgradama.
# Poziva ga plocice.py kad je postavljena varijabla okruženja NOC=1, i oštri sloj općine.
import bpy, math, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

D = bpy.data
TOPLO = [(1.0, 0.62, 0.22), (1.0, 0.72, 0.36), (1.0, 0.50, 0.16), (0.72, 0.82, 1.0)]

def slucaj(*v):
    """isti broj 0..1 za isto mjesto, da svi pogledi imaju iste upaljene prozore"""
    h = hashlib.md5(('%.1f %.1f %.1f' % v).encode()).digest()
    return h[0] / 255.0, h[1]

def staklo(c):
    r, g, b = c[0], c[1], c[2]
    if r < 0.07 and g > 0.18 and b > 0.18: return True                 # tirkizno staklo
    return r >= 0.025 and 1.35 * r < b < 3.0 * r and g >= 0.6 * b and b < 0.45

def dzamije():
    """(x, y, polumjer) džamija: u njima svijetle svi prozori"""
    return [(o.matrix_world.translation.x, o.matrix_world.translation.y, o['r']) for o in D.objects
            if o.name.startswith('Džamija svjetlo')]

def upali_prozore():
    broj = 0
    bogomolje = dzamije()
    for me in D.meshes:
        boja = me.color_attributes.get('Boja')
        if not boja or boja.domain != 'CORNER' or not me.polygons: continue
        svj = [0.0] * (len(me.loops) * 4)
        for p in me.polygons:
            if abs(p.normal.z) > 0.25 or not 0.25 < p.area < 14.0: continue
            vz = [me.vertices[i].co.z for i in p.vertices]
            if max(vz) - min(vz) < 0.7: continue
            c = boja.data[p.loop_start].color
            if not staklo(c): continue
            s, t = slucaj(p.center.x, p.center.y, p.center.z)
            izlog = p.center.z - min(vz) < 3 and p.area > 2.5 and t % 3 == 0
            unutra = any((p.center.x - x) ** 2 + (p.center.y - y) ** 2 < r * r for x, y, r in bogomolje)
            if not unutra and s > (0.8 if izlog else 0.5): continue
            rgb = TOPLO[t % len(TOPLO)]; j = 0.65 + (t % 7) * 0.08
            if unutra: rgb, j = TOPLO[1], 1.6
            for li in p.loop_indices: svj[li * 4:li * 4 + 4] = (rgb[0] * j, rgb[1] * j, rgb[2] * j, 1.0)
            broj += 1
        a = me.color_attributes.get('Svjetlo') or me.color_attributes.new('Svjetlo', 'FLOAT_COLOR', 'CORNER')
        if len(a.data) * 4 != len(svj):
            print('[noc] preskočeno', me.name, len(a.data), len(me.loops)); continue
        a.data.foreach_set('color', svj)
    return broj

def materijali():
    for m in D.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b or m.get('noc'): continue
        m['noc'] = 1                                   # oštri sloj ovo zove za svaki komad
        if any(n.type == 'ATTRIBUTE' and n.attribute_name == 'Boja' for n in nt.nodes):
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Svjetlo'
            nt.links.new(at.outputs['Color'], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = 1.35
            continue
        if m.name.startswith('Rotacija'):
            e = tuple(b.inputs['Base Color'].default_value)
            b.inputs['Emission Color'].default_value = e; b.inputs['Emission Strength'].default_value = 9.0
            continue
        ime = m.name.lower(); osnovna = tuple(b.inputs['Base Color'].default_value)
        def sjaj(rgb, jacina):
            for l in list(b.inputs['Emission Color'].links): nt.links.remove(l)
            b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = jacina
        if ime.startswith('rasvjeta') and any(x in ime for x in ('glava', 'svjetlo', 'tanjir')): sjaj((1.0, 0.76, 0.42), 9.0)
        elif ime.startswith('natpis'): sjaj(osnovna[:3], 1.6)
        elif 'staklo' in ime and 'auto' not in ime or 'prozor' in ime or 'izlog' in ime:
            sjaj((1.0, 0.62, 0.24), 0.5)

def ulicne(sc, k):
    """svjetiljke uz gradske ulice (samo gdje ima kuća), da se noću vidi mreža ulica"""
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
    from zajedno import okvir, izlaz, citaj
    o = okvir(k); ime = o['ime']; razmak = k['noc']['razmak_ulica']
    if ime != 'grad':                                  # detaljna ostrva: ceste i kuće iz podataka općine
        (xa, xb), (za, zb) = o['x'], o['z']
        return [(x, -z) for x, z in uz_ceste(citaj(izlaz('opcina', 'podaci.json')), razmak) if xa < x < xb and za < z < zb]
    kuce = {}
    for b in citaj(izlaz(ime, 'podaci.json'))['buildings']:
        x, z = b['points'][0][:2]; kuce.setdefault((int(x // 40), int(z // 40)), 1)
    zauzeto = set(); mjesta = []
    for r in citaj(izlaz(ime, 'ceste.json')):
        if r['vrsta'] not in k['noc']['vrste_ulica']: continue
        ostatak = razmak / 2
        for a, b in zip(r['tacke'], r['tacke'][1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            while ostatak < d:
                x = a[0] + (b[0] - a[0]) * ostatak / d; z = a[1] + (b[1] - a[1]) * ostatak / d
                ostatak += razmak
                i, j = int(x // 40), int(z // 40)
                if not any((i + u, j + v) in kuce for u in (-1, 0, 1) for v in (-1, 0, 1)): continue
                c = (int(x // 18), int(z // 18))
                if c in zauzeto: continue
                zauzeto.add(c); mjesta.append((x, -z))
            ostatak -= d
    return mjesta

SVIJETLE = ('trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential')

def uz_ceste(pod, razmak):
    """(x, z) svjetiljki uz ceste općine, samo gdje ima kuća"""
    kuce = {(int(p[0][0] // 40), int(p[0][1] // 40)) for p in pod['zgrade']}
    zauzeto = set(); mjesta = []
    for c in pod['ceste']:
        if c['v'] not in SVIJETLE: continue
        ostatak = razmak / 2
        for a, b in zip(c['t'], c['t'][1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            while ostatak < d:
                x = a[0] + (b[0] - a[0]) * ostatak / d; z = a[1] + (b[1] - a[1]) * ostatak / d
                ostatak += razmak
                i, j = int(x // 40), int(z // 40)
                if not any((i + u, j + v) in kuce for u in (-1, 0, 1) for v in (-1, 0, 1)): continue
                g = (int(x // 18), int(z // 18))
                if g in zauzeto: continue
                zauzeto.add(g); mjesta.append((x, z))
            ostatak -= d
    return mjesta

def tackice(sc, mjesta):
    """male svijetle glave svjetiljki (osmostrani dijamanti) na 5,5 m"""
    V, F = [], []
    for x, y, z in mjesta:
        i = len(V); r = 0.45
        V += [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]
        for a in range(4):
            b = (a + 1) % 4; F += [(i + a, i + b, i + 4), (i + b, i + a, i + 5)]
    me = D.meshes.new('Noć · tačke'); me.from_pydata(V, [], F); me.update()
    m = D.materials.new('Noć · glava'); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Emission Color'].default_value = (1.0, 0.72, 0.36, 1); b.inputs['Emission Strength'].default_value = 7.0
    me.materials.append(m)
    o = D.objects.new('Noć · tačke', me); sc.collection.objects.link(o); o.visible_shadow = False

def krugovi(sc, k):
    """aditivni krugovi svjetla na tlu: sredina svijetla, rub potpuno providan"""
    ter = D.objects['Teren']
    TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
    def zt(x, y, z):
        h = TB.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))[0]; return h.z if h else z
    mjesta = []
    for o in D.objects:
        if o.name.startswith('Svjetiljka'):
            p = o.matrix_world.translation; mjesta.append((p.x, p.y, p.z, 8.5))
    glave = []
    postojece = {(int(m[0] // 18), int(m[1] // 18)) for m in mjesta}
    for x, y in ulicne(sc, k):
        if (int(x // 18), int(y // 18)) in postojece: continue
        z = zt(x, y, 0.0); mjesta.append((x, y, z, 6.0)); glave.append((x, y, z + 5.5))
    tackice(sc, glave)
    V, F, A = [], [], []
    N = 12
    for x, y, z, r in mjesta:
        i0 = len(V); z0 = zt(x, y, z)
        V.append((x, y, z0 + 0.45)); A.append(1.0)
        for prsten, jacina in ((0.5, 0.45), (1.0, 0.0)):
            for k in range(N):
                a = 2 * math.pi * k / N
                px, py = x + r * prsten * math.cos(a), y + r * prsten * math.sin(a)
                V.append((px, py, zt(px, py, z) + 0.45)); A.append(jacina)
        for k in range(N):
            j = (k + 1) % N
            F.append((i0, i0 + 1 + k, i0 + 1 + j))
            F.append((i0 + 1 + k, i0 + 1 + N + k, i0 + 1 + N + j, i0 + 1 + j))
    me = D.meshes.new('Noć · krugovi'); me.from_pydata(V, [], F); me.update()
    a = me.attributes.new('Jacina', 'FLOAT', 'POINT'); a.data.foreach_set('value', A)
    m = D.materials.new('Noć · krug svjetla'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Jacina'
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MULTIPLY'; mn.inputs[1].default_value = 0.38
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.58, 0.2, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); zb = nt.nodes.new('ShaderNodeAddShader'); izl = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(at.outputs['Fac'], mn.inputs[0]); nt.links.new(mn.outputs[0], em.inputs['Strength'])
    nt.links.new(tr.outputs[0], zb.inputs[0]); nt.links.new(em.outputs[0], zb.inputs[1]); nt.links.new(zb.outputs[0], izl.inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    me.materials.append(m)
    o = D.objects.new('Noć · krugovi', me); sc.collection.objects.link(o)
    o.visible_shadow = False
    return len(mjesta)

def sjaj_materijal(ime, rgb, jacina):
    m = D.materials.new(ime); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = jacina
    return m

def kuglice(sc, ime, mjesta, rgb, jacina, r):
    """mnogo malih svijetlećih osmostranih dijamanata u jednoj mreži"""
    V, F = [], []
    for x, y, z in mjesta:
        i = len(V)
        V += [(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]
        for a in range(4):
            b = (a + 1) % 4; F += [(i + a, i + b, i + 4), (i + b, i + a, i + 5)]
    if not V: return
    me = D.meshes.new(ime); me.from_pydata(V, [], F); me.update()
    me.materials.append(sjaj_materijal(ime, rgb, jacina))
    o = D.objects.new(ime, me); sc.collection.objects.link(o); o.visible_shadow = False

def mrlje(sc, ime, rgb, jacina, elipse):
    """aditivne obojene mrlje svjetla: (x, y, visina(x, y), polumjer po x, polumjer po y)"""
    V, F, A = [], [], []
    N = 16
    for x, y, zf, rx, ry in elipse:
        i0 = len(V); V.append((x, y, zf(x, y))); A.append(1.0)
        for prsten, v in ((0.5, 0.5), (1.0, 0.0)):
            for n in range(N):
                a = 2 * math.pi * n / N
                px, py = x + rx * prsten * math.cos(a), y + ry * prsten * math.sin(a)
                V.append((px, py, zf(px, py))); A.append(v)
        for n in range(N):
            j = (n + 1) % N
            F.append((i0, i0 + 1 + n, i0 + 1 + j)); F.append((i0 + 1 + n, i0 + 1 + N + n, i0 + 1 + N + j, i0 + 1 + j))
    if not V: return
    me = D.meshes.new(ime); me.from_pydata(V, [], F); me.update()
    a = me.attributes.new('Jacina', 'FLOAT', 'POINT'); a.data.foreach_set('value', A)
    m = D.materials.new(ime); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Jacina'
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MULTIPLY'; mn.inputs[1].default_value = jacina
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*rgb, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); zb = nt.nodes.new('ShaderNodeAddShader'); izl = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(at.outputs['Fac'], mn.inputs[0]); nt.links.new(mn.outputs[0], em.inputs['Strength'])
    nt.links.new(tr.outputs[0], zb.inputs[0]); nt.links.new(em.outputs[0], zb.inputs[1]); nt.links.new(zb.outputs[0], izl.inputs['Surface'])
    m.surface_render_method = 'BLENDED'
    me.materials.append(m)
    o = D.objects.new(ime, me); sc.collection.objects.link(o); o.visible_shadow = False

def posebna(sc):
    """odsjaj rotacija na tlu, kandilji na munarama, lampe Gradskog mosta i njihov odraz na Sani"""
    ter = D.objects['Teren']
    TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
    def na_tlu(d):
        def zf(x, y):
            h = TB.ray_cast(Vector((x, y, 900)), Vector((0, 0, -1)))[0]; return (h.z if h else 0.0) + d
        return zf
    def ravno(z):
        return lambda x, y: z
    treptaji = {'plava': [], 'crvena': []}
    for o in D.objects:
        if o.name.startswith('Treptaj '):
            p = o.matrix_world.translation
            x, y = p.x + o.get('sx', 0.0) * 3.0, p.y + o.get('sy', 0.0) * 3.0     # svaka boja na svoju stranu
            treptaji[o.name.split()[1].split('.')[0]].append((x, y, na_tlu(0.5), 4.2, 4.2))
    mrlje(sc, 'Noć · odsjaj plavi', (0.03, 0.2, 1.0), 0.38, treptaji['plava'])
    mrlje(sc, 'Noć · odsjaj crveni', (1.0, 0.04, 0.02), 0.34, treptaji['crvena'])

    kandilji, vijenci = [], []
    for o in D.objects:
        if not o.name.startswith('Kandilj'): continue
        p = o.matrix_world.translation; r = o['r']; n = max(10, int(2 * math.pi * r / 0.7))
        for i in range(n):
            a = 2 * math.pi * i / n
            kandilji.append((p.x + (r + 0.15) * math.cos(a), p.y + (r + 0.15) * math.sin(a), p.z))
            if i % 2 == 0:                                     # kratki niz koji visi ispod šerefe
                vijenci.append((p.x + r * 0.95 * math.cos(a), p.y + r * 0.95 * math.sin(a), p.z - 0.55))
    kuglice(sc, 'Noć · kandilji', kandilji, (1.0, 0.86, 0.5), 14.0, 0.3)
    kuglice(sc, 'Noć · kandilji donji', vijenci, (1.0, 0.7, 0.28), 10.0, 0.2)
    mrlje(sc, 'Noć · odsjaj džamija', (1.0, 0.72, 0.34), 0.22, [(x, y, na_tlu(0.55), r * 1.35, r * 1.35) for x, y, r in dzamije()])

    glave, ploca, odraz = [], [], []
    for o in D.objects:
        if not o.name.startswith('Most lampa'): continue
        p = o.matrix_world.translation
        glave.append((p.x, p.y, p.z + 0.1))
        ploca.append((p.x, p.y, ravno(o['tlo'] + 0.45), 7.5, 7.5))
        for strana in (-1, 1):                                 # dugi odsjaji na vodi s obje strane mosta
            for dalje, rx, ry in ((8.5, 1.5, 3.6), (14.0, 1.1, 2.8), (18.5, 0.8, 2.0)):
                odraz.append((p.x - strana * dalje * 0.2, p.y + strana * dalje, ravno(o['voda'] + 0.12), rx, ry))
    kuglice(sc, 'Noć · lampe mosta', glave, (1.0, 0.8, 0.45), 16.0, 0.6)
    mrlje(sc, 'Noć · svjetlo mosta', (1.0, 0.66, 0.25), 0.55, ploca)
    mrlje(sc, 'Noć · odraz mosta', (1.0, 0.62, 0.2), 0.42, odraz)
    return sum(map(len, treptaji.values())), len(kandilji), len(glave)

def reflektori(sc, tacke):
    for i, (x, z, visina, snaga) in enumerate(tacke):
        l = D.lights.new('Reflektor %d' % i, 'POINT'); l.energy = snaga; l.color = (1.0, 0.70, 0.38)
        l.shadow_soft_size = 1.5; l.use_shadow = False
        o = D.objects.new('Reflektor %d' % i, l); sc.collection.objects.link(o)
        h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, -z, 900)), Vector((0, 0, -1)))
        o.location = (x, -z, (h[1].z if h[0] else 0.0) + visina)

def pregled(sc, k):
    """karta cijele općine iz daljine: kuće nemaju prozore, pa svaka druga dobije svjetlo"""
    from zajedno import izlaz, citaj
    ter = D.objects['Teren']
    TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
    mjesta = []
    for p in citaj(izlaz('opcina', 'podaci.json'))['zgrade']:
        x, z = p[0][:2]
        if slucaj(x, z, 0.0)[0] > 0.55: continue
        h = TB.ray_cast(Vector((x, -z, 900)), Vector((0, 0, -1)))[0]
        if h: mjesta.append((x, -z, h.z + 14.0))
    kuglice(sc, 'Noć · naselja', mjesta, (1.0, 0.66, 0.28), 4.0, 4.5)
    return len(mjesta)

def mjesecina(sc):
    s = D.objects['Sunce'].data
    s.energy = 0.55; s.color = (0.42, 0.55, 1.0)                       # mjesečina
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.07, 0.11, 0.25, 1); bg.inputs['Strength'].default_value = 0.75
    sc.view_settings.exposure = 0.0

def pripremi(sc, k):
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
    from zajedno import okvir
    ime = okvir(k)['ime']
    mjesecina(sc)
    if ime == 'opcina':
        print('[noc] naselja %d' % pregled(sc, k), flush=True); return
    if ime == 'grad': reflektori(sc, k['noc']['reflektori'])
    if ime == 'stadion-rudara':                  # reflektori stadiona: žarišta, zraci, halo i bazeni svjetla
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import noc_stadion; noc_stadion.pripremi(sc)
    n = upali_prozore(); materijali(); m = krugovi(sc, k)
    for mat in D.materials:                      # prozori Gradske džamije: svjetlo iznutra
        if mat.name.split('.')[0] in ('Material_46', 'Material_49') and mat.use_nodes:
            b = mat.node_tree.nodes.get('Principled BSDF')
            b.inputs['Emission Color'].default_value = (1.0, 0.66, 0.26, 1); b.inputs['Emission Strength'].default_value = 2.2
    print('[noc] rotacija %d | kandilja %d | lampi mosta %d' % posebna(sc), flush=True)
    print('[noc] prozora %d | svjetiljki %d' % (n, m), flush=True)
