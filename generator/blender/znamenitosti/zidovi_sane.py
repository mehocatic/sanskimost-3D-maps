# Faza znamenitosti (generator): kameni zidovi za odbranu od poplava uz Sanu (faze/zidovi.py ->
# build/<okvir>/zidovi.json). Mora biti prvi modul: u mrežu terena vraća ravno tlo iza zida, pa ga
# ostali moduli vide kad mjere visinu. Sam zid je od kamenih blokova u redovima, s kamenom kapom;
# 'stari' je siv i neravan (sjeverno od Gradskog mosta i u centru), 'novi' svijetao (Jezernice).
import bpy, bmesh, os, sys, math, random
from mathutils import Vector, kdtree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); ZR = k['z_ref']; CFG = k['zidovi_sane']
zidovi = citaj(izlaz(o['ime'], 'zidovi.json'))
VIS, DEB = CFG['visina'], CFG['debljina']
STIL = {
    'stari': {'kamen': [(0.27, 0.26, 0.23), (0.35, 0.33, 0.28), (0.20, 0.19, 0.17), (0.41, 0.39, 0.33), (0.30, 0.30, 0.27)],
              'fuga': (0.13, 0.12, 0.10), 'kapa': [(0.44, 0.42, 0.36), (0.36, 0.35, 0.30)], 'neravno': 1.0},
    'novi': {'kamen': [(0.55, 0.51, 0.43), (0.64, 0.60, 0.51), (0.47, 0.44, 0.38), (0.59, 0.56, 0.49)],
             'fuga': (0.30, 0.28, 0.24), 'kapa': [(0.72, 0.70, 0.64)], 'neravno': 0.25},
}
RED = 0.46                                      # visina jednog reda kamena

def uvezi_traku():
    """ravno tlo iza zida, u istoj mreži i materijalu kao teren (boja najbliže tačke terena)"""
    me = D.objects['Teren'].data
    boje = me.color_attributes['Boja'].data
    stablo = kdtree.KDTree(len(me.vertices))
    for i, v in enumerate(me.vertices): stablo.insert((v.co.x, v.co.y, 0.0), i)
    stablo.balance()
    nove_v, nove_f, nove_b = [], [], []
    for z in zidovi:
        redovi = []
        for t in z['tacke']:
            p, n = Vector(t['p']), Vector(t['n']); br = len(t['h'])
            red = []
            for j, h in enumerate(t['h']):
                q = p - n * (z['traka'] * j / (br - 1))
                red.append(len(me.vertices) + len(nove_v))
                nove_v.append((q.x, -q.y, h - ZR - 0.025))
                nove_b.append(tuple(boje[stablo.find((q.x, -q.y, 0.0))[1]].color))
            redovi.append(red)
        for a, b in zip(redovi[:-1], redovi[1:]):
            for j in range(len(a) - 1): nove_f.append((a[j], a[j + 1], b[j + 1], b[j]))
    stare = [tuple(c.color) for c in boje]
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    verts = list(bm.verts) + [bm.verts.new(v) for v in nove_v]
    for f in nove_f:
        try: ploha = bm.faces.new([verts[i] for i in f])
        except ValueError: continue
        ploha.smooth = True
        ploha.normal_update()
        if ploha.normal.z < 0: ploha.normal_flip()
    bm.to_mesh(me); bm.free()
    me.color_attributes['Boja'].data.foreach_set('color', [x for c in stare + nove_b for x in c])
    me.update()

uvezi_traku()

col = D.collections.new('Zidovi uz Sanu'); bpy.context.scene.collection.children.link(col)
duzina = 0.0
for z in zidovi:
    s_ = STIL[z['stil']]; rnd = random.Random(z['ime'])
    m = kit.Mreza('Zid uz Sanu · ' + z['ime'])
    T = z['tacke']
    for i, (a, b) in enumerate(zip(T[:-1], T[1:])):
        if a['kuca'] or b['kuca']: continue
        p = Vector((a['p'][0], -a['p'][1])); q = Vector((b['p'][0], -b['p'][1]))
        d = q - p; L = d.length
        if L < 0.05: continue
        u = d / L; c = (p + q) / 2; ang = math.atan2(u.y, u.x); duzina += L
        tlo = (a['tlo'] + b['tlo']) / 2 - ZR; dno = min(a['dno'], b['dno']) - ZR - 0.5
        otvor = a['otvor'] or b['otvor']
        vrh = tlo - 0.02 if otvor else tlo + VIS
        # jezgro (tamne fuge), pa redovi blokova naizmjenično pomaknuti za pola kamena
        m.kutija(c.x, c.y, dno, L + 0.06, DEB - 0.14, max(0.1, vrh - dno - 0.05), ang, s_['fuga'], dno=False)
        zr = vrh - RED; red = 0
        while zr > dno - RED:
            z0 = max(zr, dno); h = zr + RED - z0 - 0.05
            if h > 0.06:
                if red % 2:                      # dva pola kamena
                    for st in (-1, 1):
                        pc = c + u * st * L / 4
                        deb = DEB + rnd.uniform(-0.05, 0.07) * s_['neravno']
                        m.kutija(pc.x, pc.y, z0, L / 2 - 0.05, deb, h, ang, rnd.choice(s_['kamen']), dno=False)
                else:
                    deb = DEB + rnd.uniform(-0.05, 0.07) * s_['neravno']
                    m.kutija(c.x, c.y, z0, L - 0.06, deb, h, ang, rnd.choice(s_['kamen']), dno=False)
            zr -= RED; red += 1
        if not otvor:
            visina = 0.16 + rnd.uniform(-0.03, 0.06) * s_['neravno']
            m.kutija(c.x, c.y, vrh - 0.03, L - 0.02, DEB + 0.2, visina, ang, rnd.choice(s_['kapa']))
        # stubić na rubu otvora
        for t, st, susjed in ((p, a, i - 1), (q, b, i + 2)):
            if not otvor and 0 <= susjed < len(T) and T[susjed]['otvor']:
                m.kutija(t.x, t.y, tlo - 0.1, 0.7, DEB + 0.28, VIS + 0.38, ang, s_['kapa'][0])
    # krajevi zida
    for t, susjed in ((T[0], T[1]), (T[-1], T[-2])):
        if t['kuca'] or t['otvor']: continue
        p = Vector((t['p'][0], -t['p'][1])); u = Vector((susjed['p'][0], -susjed['p'][1])) - p
        m.kutija(p.x, p.y, t['dno'] - ZR - 0.5, 0.75, DEB + 0.28, t['tlo'] - t['dno'] + VIS + 0.78,
                 math.atan2(u.y, u.x), s_['kapa'][0])
    m.objekat(col, kit.mat_atribut('Zidovi uz Sanu', 0.9))
log('zidovi uz Sanu', len(zidovi), '| %.0f m' % duzina)
