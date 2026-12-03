# Faza znamenitosti (generator): nova stambena zgrada preko puta škole u ulici 17. VKB, po Google
# satelitu (tlocrt u obliku slova L) i Street Viewu: bijela fasada na sivom soklu, balkoni sa
# staklenom ogradom, zeleni i plavi kosi detalji, plavi rubni pojas i solarni paneli na krovu.
# OSM je nema, pa tlocrt dolazi iz konfiguracije (dodane_zgrade).
import bpy, os, sys, math, random
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, log
import kit

D = bpy.data; k = konfig(); K = k['novogradnja_17vkb']
BIJELO = (0.86, 0.87, 0.86); SOKL = (0.36, 0.40, 0.48); PLAVO = (0.03, 0.16, 0.62); ZELENO = (0.28, 0.50, 0.16)
STAKLO = (0.11, 0.16, 0.22); OGRADA = (0.55, 0.66, 0.70); KROV = (0.66, 0.67, 0.66); PANEL = (0.05, 0.07, 0.14)

tlocrt = next(z for z in k['dodane_zgrade']['zgrade'] if z['id'] == K['zgrada'])['tlocrt']
P = [Vector((x, -z)) for x, z in tlocrt]
if sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P))) < 0: P.reverse()   # prsten CCW
col = D.collections.new('Novogradnja 17. VKB'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(p):
    h = TB.ray_cast(Vector((p.x, p.y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0
z0 = min(zt(p) for p in P)
ETAZA, BROJ = 3.0, K['etaze']; SOK = 1.4; VRH = SOK + ETAZA * BROJ
m = kit.Mreza('Novogradnja · zgrada')
def zid(a, b, za, zb, rgb, van=0.0):
    d = (b - a).normalized(); out = Vector((d.y, -d.x)) * van
    p, q = a + out, b + out
    m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
for i in range(len(P)):
    a, b = P[i], P[(i + 1) % len(P)]; d = b - a; L = d.length
    if L < 0.5: continue
    ud = d / L; out = Vector((ud.y, -ud.x)); ang = math.atan2(ud.y, ud.x)
    zid(a, b, -0.6, SOK, SOKL); zid(a, b, SOK, VRH, BIJELO); zid(a, b, VRH - 0.1, VRH + 0.75, PLAVO, 0.12)
    br = max(1, int(L / 3.4)); korak = L / br
    for j in range(br):
        c = a + ud * (korak * (j + 0.5))
        balkon = br > 4 and j % 4 == 1
        for f in range(BROJ):
            z = SOK + f * ETAZA
            if balkon and f >= 1:
                q = c + out * 0.5
                m.kutija(q.x, q.y, z0 + z, 3.0, 1.0, 0.18, ang, BIJELO)
                q = c + out * 0.98
                m.kutija(q.x, q.y, z0 + z + 0.18, 3.0, 0.06, 0.95, ang, OGRADA)
            s = 0.75
            zid(c - ud * s, c + ud * s, z + 0.8, z + 2.35, STAKLO, 0.05)
    if L > 40:                                          # kosi zeleni i plavi detalji na dugoj fasadi
        for udio, boja in ((0.28, ZELENO), (0.36, ZELENO), (0.66, PLAVO)):
            p0 = a + d * udio + out * 0.1; p1 = p0 + ud * 1.2; p2 = p0 + ud * 3.0; p3 = p0 + ud * 1.8
            m.poly([(p0.x, p0.y, z0 + SOK + 4.0), (p1.x, p1.y, z0 + SOK + 4.0), (p2.x, p2.y, z0 + VRH - 0.2), (p3.x, p3.y, z0 + VRH - 0.2)], boja)
for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]]):
    pts = [P[i] for i in tri]
    if (pts[1] - pts[0]).cross(pts[2] - pts[0]) < 0: pts.reverse()
    m.poly([(p.x, p.y, z0 + VRH + 0.05) for p in pts], KROV)
# solarni paneli na sjevernom dijelu krova
(a, b) = (Vector((K['paneli'][0][0], -K['paneli'][0][1])), Vector((K['paneli'][1][0], -K['paneli'][1][1])))
d = b - a; ang = math.atan2(d.y, d.x); br = int(d.length / 2.4)
for i in range(br):
    if i % 9 == 8: continue
    p = a + d * ((i + 0.5) / br)
    m.kutija(p.x, p.y, z0 + VRH + 0.12, 2.0, 5.5, 0.16, ang, PANEL)
# ulaz
c = Vector((K['ulaz'][0], -K['ulaz'][1]))
m.kutija(c.x, c.y, z0, 3.2, 0.5, 2.8, math.atan2((P[1] - P[0]).y, (P[1] - P[0]).x), STAKLO)
# parking u dvorištu između krila
(xa, xb), (za, zb) = K['parking']['x'], K['parking']['z']
def tlo_(x, y): return (x, y, zt(Vector((x, y))) + 0.08)
nx = max(1, int((xb - xa) / 3)); ny = max(1, int((zb - za) / 3))
for i in range(nx):
    for j in range(ny):
        q = [tlo_(xa + (xb - xa) * (i + di) / nx, -zb + (zb - za) * (j + dj) / ny) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
        m.poly(q, (0.40, 0.40, 0.41))
rnd = random.Random(23)
for red, x in enumerate((xa + 4, xb - 4)):
    for j in range(7):
        y = -zb + 4 + j * 4.6
        if rnd.random() < 0.25: continue
        boja = rnd.choice([(0.05, 0.07, 0.22), (0.72, 0.73, 0.75), (0.50, 0.05, 0.05), (0.14, 0.15, 0.17)])
        z = zt(Vector((x, y))) + 0.1
        m.kutija(x, y, z + 0.25, 4.3, 1.9, 0.75, 0.0, boja)
        m.kutija(x + (0.3 if red else -0.3), y, z + 1.0, 2.2, 1.7, 0.65, 0.0, STAKLO)
m.objekat(col, kit.mat_atribut('Novogradnja · zgrada', 0.7))
log('novogradnja', K['zgrada'], '| etaža', BROJ, '| tlo %.2f' % z0)
