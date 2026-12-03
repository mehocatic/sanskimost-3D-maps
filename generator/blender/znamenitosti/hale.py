# Faza znamenitosti (generator): hale industrijske zone Zdena od modela Warehouse 11 (modeli/WSE_11.blend,
# nije u gitu). Model se ponavlja duž svakog OSM tlocrta (sljeme po dužoj stranici) i boji jednobojno,
# kao ostatak karte. Bez fajla te zgrade crta generator zgrada kao obične hale (stil 'hala').
import bpy, os, sys, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, putanja, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); K = k['hale']
model = putanja(K['model'])
if os.path.exists(model):
    zgrade = {b['id']: b for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
    with D.libraries.load(model, link=False) as (izvor, cilj):
        cilj.objects = [K['objekat']]
    ob = cilj.objects[0]
    bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    osnova = ob.data.copy(); osnova.transform(ob.matrix_world); D.objects.remove(ob)
    v = [p.co for p in osnova.vertices]
    lo = Vector([min(c[i] for c in v) for i in range(3)]); hi = Vector([max(c[i] for c in v) for i in range(3)])
    osnova.transform(Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    SIR, DUZ, VIS = hi.x - lo.x, hi.y - lo.y, hi.z - lo.z
    imena = [m.name.split('.')[0] if m else '' for m in osnova.materials]
    BOJE = {'Corrugated_PVC_Grey': None, 'Corrugated Plates': 'krov', 'Brick': (0.52, 0.52, 0.50),
            'Metal Tiles': (0.68, 0.70, 0.71), 'Glass': (0.14, 0.21, 0.28), 'Eevee Glass': (0.14, 0.21, 0.28),
            'Black Garage Wndow Frame': (0.10, 0.11, 0.12), 'Black Box': (0.12, 0.12, 0.13),
            'Garage_Pole': (0.80, 0.62, 0.08), 'Fire Exit Sign': (0.40, 0.42, 0.44), 'Vent Blue': (0.40, 0.42, 0.44)}
    mreze = {}
    def mreza(zid, krov):
        """kopija modela u zadanim bojama (dijele je svi dijelovi iste boje)"""
        if (zid, krov) not in mreze:
            me = osnova.copy()
            for i, ime in enumerate(imena):
                b = BOJE.get(ime, (0.80, 0.80, 0.78))
                b = zid if b is None else (krov if b == 'krov' else b)
                me.materials[i] = kit.mat_boja('Hala · %02d %02d %02d' % tuple(int(c * 99) for c in b), b, 0.7)
            mreze[(zid, krov)] = me
        return mreze[(zid, krov)]

    col = D.collections.new('Industrijska zona Zdena'); bpy.context.scene.collection.children.link(col)
    ter = D.objects['Teren']
    TB = BVHTree.FromPolygons([ter.matrix_world @ p.co for p in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
    def zt(x, y):
        h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
    n_dijelova = 0
    for e in K['zgrade']:
        b = zgrade.get(e['id'])
        if not b: log('nema OSM zgrade', e['id']); continue
        P = [Vector((x, -z)) for x, z in b['points']]
        a_, b_ = max(((P[i - 1], P[i]) for i in range(len(P))), key=lambda s: (s[1] - s[0]).length)
        u = (b_ - a_).normalized(); n = Vector((u.y, -u.x))
        al = [p.dot(u) for p in P]; ac = [p.dot(n) for p in P]
        L, S = max(al) - min(al), max(ac) - min(ac)
        if S > L: u, n, al, ac, L, S = n, -u, ac, [-x for x in al], S, L
        n = Vector((u.y, -u.x)); al = [p.dot(u) for p in P]; ac = [p.dot(n) for p in P]
        sred = u * (min(al) + max(al)) / 2 + n * (min(ac) + max(ac)) / 2
        z0 = min(zt(*(sred + u * s + n * t)) for s in (-L / 2, 0, L / 2) for t in (-S / 2, S / 2))
        dijelova = max(1, round(L / (DUZ * min(1.4, S / SIR))))
        visina = e.get('visina') or (9.5 if S > 30 else 7.0)
        me = mreza(tuple(e.get('zid', K['zid'])), tuple(e.get('krov', K['krov'])))
        for i in range(dijelova):
            p = sred + u * (-L / 2 + L / dijelova * (i + 0.5))
            h = D.objects.new('Hala %s %d' % (e.get('ime', e['id']), i), me); col.objects.link(h)
            h.location = (p.x, p.y, z0 - 0.1); h.rotation_euler = (0, 0, math.atan2(u.y, u.x) - math.pi / 2)
            h.scale = (S / SIR, L / dijelova / DUZ, visina / VIS)
        n_dijelova += dijelova
    log('hala', len(K['zgrade']), '| dijelova modela', n_dijelova)
else:
    log('nema modela hale:', K['model'])
