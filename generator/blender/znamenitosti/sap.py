# Faza znamenitosti (generator): PVC-ALU stolarija SAP na Bulevaru 5. korpusa, po fotografiji sa
# Street Viewa i satelitskom snimku: stakleni poslovni dio prema cesti, iza njega hala s bijelim
# krovom na dvije vode, plato s autima naprijed i dvorište sa strane. Tlocrt je iz OSM-a.
# sap.varijanta: "po_slici" (pročelje modelirano po fotografiji) ili "mini_office" (preuzeti model).
import bpy, os, sys, math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, putanja, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); K = k['sap']
STAKLO = (0.10, 0.19, 0.28); OKVIR_ = (0.07, 0.08, 0.10); TAMNO = (0.045, 0.055, 0.075); PLAVA = (0.03, 0.42, 0.75)
BAKAR = (0.66, 0.30, 0.15); BIJELO = (0.90, 0.90, 0.87); ZID = (0.80, 0.81, 0.80); KROV = (0.88, 0.89, 0.87)
SLJUNAK = (0.60, 0.57, 0.50); SIVA = (0.42, 0.43, 0.45)

zgrada = next((b for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings'] if b['id'] == K['hala']), None)
if zgrada:
    P = [Vector((x, -z)) for x, z in zgrada['points']]
    # smjer duže stranice = dubina zgrade; pročelje je kraj bliži tački "ulaz" (uz cestu)
    a, b = max(((P[i - 1], P[i]) for i in range(len(P))), key=lambda e: (e[1] - e[0]).length)
    u = (b - a).normalized()
    ulaz = Vector((K['ulaz'][0], -K['ulaz'][1]))
    sred = sum(P, Vector((0, 0))) / len(P)
    if (ulaz - sred).dot(u) > 0: u = -u
    x_os = Vector((u.y, -u.x))
    al = [p.dot(u) for p in P]; ac = [p.dot(x_os) for p in P]
    DUB = max(al) - min(al); SIR = max(ac) - min(ac)
    F = u * min(al) + x_os * (min(ac) + max(ac)) / 2           # sredina pročelja
    ter = D.objects['Teren']
    TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
    def zt(x, y):
        h = TB.ray_cast(Vector((x, y, 100)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
    def W(x, y): p = F + x_os * x + u * y; return p.x, p.y
    z0 = min(zt(*W(x, y)) for x in (-SIR / 2, 0, SIR / 2) for y in (0, DUB / 2, DUB))
    ANG = math.atan2(x_os.y, x_os.x)
    col = D.collections.new('Stolarija SAP'); bpy.context.scene.collection.children.link(col)
    m = kit.Mreza('SAP · zgrada')
    def poly(pts, rgb): m.poly([(*W(x, y), z0 + z) for x, y, z in pts], rgb)
    def kutija(x, y, z, sx, sy, h, rgb): m.kutija(*W(x, y), z0 + z, sx, sy, h, ANG, rgb, dno=False)

    DP = 12.0; HP = 11.0; w = SIR / 2                            # dubina i visina poslovnog dijela
    model = putanja(K['model'])
    if K['varijanta'] == 'mini_office' and os.path.exists(model):
        BOJE = {'_Glass': STAKLO, '_Black': TAMNO, '_StoneTile5': (0.10, 0.11, 0.13), '_StoneTile2': (0.76, 0.77, 0.77),
                '_StoneTile1': (0.55, 0.55, 0.55), '_Metal': (0.22, 0.24, 0.27), '_Roof': KROV, '_White': BIJELO}
        with D.libraries.load(model, link=False) as (izvor, cilj):
            cilj.objects = [n_ for n_ in izvor.objects if n_.startswith('Mini Office')]
        obj = [ob for ob in cilj.objects if ob and ob.type == 'MESH']
        for ob in obj: bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        mreze = []
        for ob in obj:
            me = ob.data.copy(); me.transform(ob.matrix_world); mreze.append(me)
        for ob in obj: D.objects.remove(ob)
        v = [c.co for me in mreze for c in me.vertices]
        lo = Vector([min(c[i] for c in v) for i in range(3)]); hi = Vector([max(c[i] for c in v) for i in range(3)])
        S = Matrix.Diagonal((SIR / (hi.x - lo.x), DP / (hi.y - lo.y), HP / (hi.z - lo.z), 1))
        for i, me in enumerate(mreze):
            me.transform(S @ Matrix.Translation((-(lo.x + hi.x) / 2, -lo.y, -lo.z)))
            for j, mat in enumerate(me.materials):
                ime = mat.name.split('.')[0] if mat else '_Metal'
                me.materials[j] = kit.mat_boja('SAP · ' + ime, BOJE.get(ime, ZID), 0.3 if ime == '_Glass' else 0.8)
            ob = D.objects.new('SAP · mini office %d' % i, me); col.objects.link(ob)
            ob.location = (F.x, F.y, z0); ob.rotation_euler = (0, 0, ANG)
        kutija(0, -0.12, HP * 0.47, SIR, 0.2, 0.55, PLAVA)
        kutija(0, 0.1, HP * 0.84, SIR * 0.62, 0.5, 2.3, TAMNO)
        natpis_z, natpis_x, natpis_y = HP * 0.84 + 0.55, 0.0, -0.2
    else:
        # zidovi poslovnog dijela
        for x in (-w, w):
            q = [(x, 0, -0.5), (x, DP, -0.5), (x, DP, HP), (x, 0, HP)]; poly(q if x > 0 else q[::-1], ZID)
        poly([(w, DP, -0.5), (-w, DP, -0.5), (-w, DP, HP), (w, DP, HP)], ZID)
        poly([(-w, 0, HP), (w, 0, HP), (w, DP, HP), (-w, DP, HP)], (0.30, 0.31, 0.33))
        poly([(-w, 0, -0.5), (w, 0, -0.5), (w, 0, 8.8), (-w, 0, 8.8)], STAKLO)
        poly([(-w, 0, 8.8), (w, 0, 8.8), (w, 0, HP), (-w, 0, HP)], TAMNO)
        br = int(SIR / 2.2)
        for i in range(br + 1):
            kutija(-w + SIR * i / br, -0.06, 0.0, 0.16, 0.12, 8.8, OKVIR_)
        for z, h, boja in ((2.9, 0.28, PLAVA), (5.85, 0.6, PLAVA), (8.75, 0.22, BIJELO), (0.0, 0.4, SIVA)):
            kutija(0, -0.14, z, SIR + 0.1, 0.28, h, boja)
        kutija(w - 1.0, -0.2, 0.0, 2.0, 0.5, 8.8, BIJELO)          # bijeli ugao desno
        # kosi plavi i bakreni potez u gornjem pojasu, desna strana
        for z_a, z_b, boja, x_a in ((10.0, 10.65, PLAVA, w * 0.08), (9.25, 9.85, BAKAR, w * 0.30)):
            poly([(x_a, -0.05, z_a - 0.55), (w, -0.05, z_a), (w, -0.05, z_b), (x_a + 1.6, -0.05, z_b - 0.55)], boja)
        natpis_z, natpis_x, natpis_y = 9.35, -w * 0.45, -0.12

    # hala: zidovi sa zabatima i krov na dvije vode
    EV = 7.0; SLJ = 9.4; y0, y1 = DP, DUB
    for x in (-w, w):
        q = [(x, y0, -0.5), (x, y1, -0.5), (x, y1, EV), (x, y0, EV)]; poly(q if x > 0 else q[::-1], ZID)
    for y, okreni in ((y1, True), (y0, False)):
        q = [(-w, y, -0.5), (w, y, -0.5), (w, y, EV), (0, y, SLJ), (-w, y, EV)]; poly(q[::-1] if okreni else q, ZID)
    poly([(-w - 0.3, y0, EV), (0, y0, SLJ), (0, y1 + 0.3, SLJ), (-w - 0.3, y1 + 0.3, EV)], KROV)
    poly([(0, y0, SLJ), (w + 0.3, y0, EV), (w + 0.3, y1 + 0.3, EV), (0, y1 + 0.3, SLJ)], (0.82, 0.83, 0.82))
    kutija(0, (y0 + y1) / 2, SLJ - 0.05, 0.7, y1 - y0, 0.18, SIVA)
    y = y0 + 6
    while y < y1 - 5:
        kutija(-w - 0.05, y, 0.0, 0.15, 3.6, 4.0, SIVA)             # kamionska vrata prema dvorištu
        kutija(-w - 0.05, y + 5.5, 3.6, 0.15, 3.0, 1.2, STAKLO)
        y += 14

    # plato ispred i dvorište lijevo (položeni po terenu)
    def plato(xa, xb, ya, yb, rgb):
        nx = max(1, int((xb - xa) / 3)); ny = max(1, int((yb - ya) / 3))
        for i in range(nx):
            for j in range(ny):
                q = [(xa + (xb - xa) * (i + di) / nx, ya + (yb - ya) * (j + dj) / ny) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
                pts = [(*W(x, y), zt(*W(x, y)) + 0.09) for x, y in q]
                m.poly(pts, rgb)
    plato(-w - 12, w + 4, -K['plato'], 0.0, SLJUNAK)
    plato(-w - 12, -w, 0.0, DUB, SLJUNAK)
    rnd = random.Random(7)
    def auto(x, y, rgb):
        z = zt(*W(x, y)) - z0 + 0.1
        kutija(x, y, z + 0.25, 1.9, 4.4, 0.8, rgb); kutija(x, y - 0.2, z + 1.05, 1.75, 2.3, 0.65, STAKLO)
        kutija(x, y - 0.2, z + 1.7, 1.75, 2.0, 0.08, rgb)
    for i in range(7):
        auto(-w + 2 + i * 3.2, -K['plato'] + 4.0, rnd.choice([(0.05, 0.09, 0.25), (0.75, 0.76, 0.78), (0.55, 0.06, 0.05), (0.12, 0.13, 0.14)]))
    for i in range(14):                                            # složeni materijal u dvorištu
        x = -w - 3 - rnd.random() * 7; y = 8 + i * (DUB - 14) / 14
        kutija(x, y, zt(*W(x, y)) - z0, rnd.uniform(1.2, 3), rnd.uniform(1.5, 4), rnd.uniform(0.5, 1.6), rnd.choice([BIJELO, SIVA, (0.55, 0.45, 0.30)]))
    x, y = -w - 8.0, -K['plato'] + 2.0                              # reklamni stub uz cestu
    zs = zt(*W(x, y)) - z0
    kutija(x, y, zs, 2.6, 0.5, 8.0, TAMNO); kutija(x, y - 0.3, zs + 6.0, 1.8, 0.1, 1.5, PLAVA)
    m.objekat(col, kit.mat_atribut('SAP · zgrada', 0.6))

    # natpis
    t = D.curves.new('SAP · natpis', 'FONT'); t.body = 'SAP Stolarija'; t.size = 1.75; t.extrude = 0.06
    t.align_x = 'CENTER'; t.offset = 0.025
    tob = D.objects.new('SAP · natpis', t); col.objects.link(tob)
    tob.location = (*W(natpis_x, natpis_y), z0 + natpis_z)
    tob.rotation_euler = (math.pi / 2, 0, ANG)
    t.materials.append(kit.mat_boja('SAP · slova', (0.95, 0.96, 0.97), 0.5, emit=0.3))
    log('SAP', K['varijanta'], 'širina %.1f dubina %.1f' % (SIR, DUB), '| pročelje (%.0f, %.0f)' % (F.x, -F.y), '| tlo %.2f' % z0)
else:
    log('nema OSM zgrade', K['hala'])
