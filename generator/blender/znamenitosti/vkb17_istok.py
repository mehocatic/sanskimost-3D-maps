# Faza znamenitosti (generator): istočni dio ulice 17. VKB, po Street Viewu (8/2024) i satelitu:
# bijela zgrada s narandžastim i zelenim pojasevima i balkonima, bijela zgrada sa sivim trakama i
# lokalima, siva novogradnja (balkoni otvoreni), zgrada u izgradnji s kranom i okrugla zgrada od cigle.
import bpy, os, sys, math, random
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from zajedno import konfig, okvir, izlaz, citaj, log
import kit

D = bpy.data; k = konfig(); o = okvir(k); K = k['vkb17_istok']
tlocrti = {b['id']: b['points'] for b in citaj(izlaz(o['ime'], 'podaci.json'))['buildings']}
BIJELO = (0.84, 0.85, 0.83); NAR = (0.86, 0.27, 0.02); ZEL = (0.10, 0.45, 0.06); SIVO = (0.34, 0.36, 0.38)
STAKLO = (0.10, 0.15, 0.21); OGRADA = (0.56, 0.66, 0.70); BETON = (0.47, 0.46, 0.43); KROV = (0.60, 0.61, 0.62)
CIGLA = (0.50, 0.17, 0.08); TAMNO = (0.07, 0.07, 0.08); ZUTO = (0.90, 0.62, 0.02)

col = D.collections.new('17. VKB · istok'); bpy.context.scene.collection.children.link(col)
ter = D.objects['Teren']
TB = BVHTree.FromPolygons([ter.matrix_world @ v.co for v in ter.data.vertices], [list(p.vertices) for p in ter.data.polygons])
def zt(x, y):
    h = TB.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.0

class Zgrada:
    def __init__(s, ime, pts):
        P = [Vector((x, -z)) for x, z in pts]
        if (P[0] - P[-1]).length < 0.1: P.pop()
        if sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(len(P))) < 0: P.reverse()
        s.P = P; s.z0 = min(zt(p.x, p.y) for p in P); s.m = kit.Mreza('17. VKB · ' + ime)
        s.rnd = random.Random(ime)
    def zidovi(s):
        for i in range(len(s.P)):
            a, b = s.P[i], s.P[(i + 1) % len(s.P)]; L = (b - a).length
            if L >= 0.5: yield a, b, (b - a) / L, L
    def ploha(s, a, b, za, zb, rgb, van=0.0):
        d = (b - a).normalized(); n = Vector((d.y, -d.x)) * van; p, q = a + n, b + n; z0 = s.z0
        s.m.poly([(p.x, p.y, z0 + za), (q.x, q.y, z0 + za), (q.x, q.y, z0 + zb), (p.x, p.y, z0 + zb)], rgb)
    def kutija(s, c, ud, van, sir, dub, z, h, rgb):
        n = Vector((ud.y, -ud.x)); q = c + n * van
        s.m.kutija(q.x, q.y, s.z0 + z, sir, dub, h, math.atan2(ud.y, ud.x), rgb)
    def ploca(s, z, rgb, prosiri=0.0):
        c = sum(s.P, Vector((0, 0))) / len(s.P)
        for tri in geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in s.P]]):
            q = [s.P[i] + (s.P[i] - c).normalized() * prosiri for i in tri]
            if (q[1] - q[0]).cross(q[2] - q[0]) < 0: q.reverse()
            s.m.poly([(p.x, p.y, s.z0 + z) for p in q], rgb)
    def gotovo(s):
        s.m.objekat(col, kit.mat_atribut('17. VKB · fasade', 0.7))

def sarena(pts):
    """bijela s narandžastim soklom i vijencem, zelenim balkonima i pojasom na krajevima"""
    g = Zgrada('šarena zgrada', pts); E = 2.9; SOK = 3.2; VRH = SOK + 5 * E
    for a, b, ud, L in g.zidovi():
        g.ploha(a, b, -0.6, 0.9, SIVO, 0.06); g.ploha(a, b, -0.6, VRH, BIJELO)
        g.ploha(a, b, 0.9, SOK, NAR, 0.10)
        g.ploha(a, b, VRH - 0.25, VRH + 0.9, NAR, 0.45)
        br = max(1, int(L / 3.1)); w = L / br
        if L < 24:                                       # zabatni krajevi: zeleni pojas i narandžaste pločice
            g.ploha(a, b, SOK, SOK + 2.3, ZEL, 0.12)
            g.ploha(a + ud * 1.0, a + ud * 3.6, SOK + 2.3, VRH - 0.2, NAR, 0.14)
        for j in range(br):
            c = a + ud * (w * (j + 0.5))
            nar_polje = L >= 24 and br // 2 - 1 <= j <= br // 2
            if nar_polje:
                g.ploha(c - ud * w / 2, c + ud * w / 2, SOK + 2 * E, VRH - 0.2, NAR, 0.11)
            balkon = L > 14 and j % 4 in (1,) or (L > 30 and j == br - 1)
            for f in range(5):
                z = SOK + f * E
                if balkon:
                    g.kutija(c, ud, 0.6, w * 1.35, 1.2, z + 0.05, 0.95, ZEL)
                    g.kutija(c, ud, 1.18, w * 1.35, 0.07, z + 1.0, 0.45, OGRADA)
                    g.ploha(c - ud * 1.0, c + ud * 1.0, z + 1.0, z + 2.4, STAKLO, 0.15)
                else:
                    g.ploha(c - ud * 0.65, c + ud * 0.65, z + 0.9, z + 2.35, STAKLO, 0.16)
            g.ploha(c - ud * 0.65, c + ud * 0.65, 1.5, 2.9, SIVO, 0.14)
    g.ploca(VRH + 0.6, KROV)
    for a, b, ud, L in g.zidovi():                       # antena na uglu
        g.kutija(a + ud * 2.0, ud, -2.0, 0.2, 0.2, VRH + 0.6, 4.0, SIVO); break
    g.gotovo()

def trake(pts):
    """bijela zgrada sa sivim trakama prozora, lokalima u prizemlju i tamnim vijencem"""
    g = Zgrada('bijela zgrada s lokalima', pts); E = 2.85; SOK = 3.4; VRH = SOK + 5 * E
    for a, b, ud, L in g.zidovi():
        g.ploha(a, b, -0.6, VRH, BIJELO)
        g.ploha(a, b, 0.2, 2.8, STAKLO, 0.06)
        g.ploha(a, b, 2.9, 3.5, TAMNO, 0.55)
        g.ploha(a, b, VRH - 0.15, VRH + 0.7, SIVO, 0.35)
        br = max(1, int(L / 3.3)); w = L / br
        for j in range(br):
            c = a + ud * (w * (j + 0.5)); lodja = j % 3 == 1
            g.kutija(c - ud * w / 2, ud, 0.05, 0.35, 0.12, 0.0, 2.9, BIJELO)
            for f in range(5):
                z = SOK + f * E
                g.ploha(c - ud * w * 0.42, c + ud * w * 0.42, z + 0.9, z + 2.25, SIVO, 0.08)
                g.ploha(c - ud * 0.6, c + ud * 0.6, z + 1.0, z + 2.15, STAKLO, 0.11)
                if lodja: g.kutija(c, ud, 0.45, w * 0.9, 0.9, z - 0.05, 0.16, BIJELO); g.kutija(c, ud, 0.88, w * 0.9, 0.05, z + 0.1, 0.9, OGRADA)
    g.ploca(VRH + 0.4, (0.25, 0.26, 0.28))
    g.gotovo()

def siva(ime, pts, etaze, kran=None):
    """siva novogradnja: betonska fasada, bijeli okviri prozora i otvoreni balkoni; uz kran je gradilište"""
    g = Zgrada(ime, pts); E = 2.85; VRH = 1.0 + etaze * E
    for a, b, ud, L in g.zidovi():
        g.ploha(a, b, -0.6, VRH + 0.3, BETON)
        br = max(1, int(L / 3.2)); w = L / br
        for j in range(br):
            c = a + ud * (w * (j + 0.5)); balkon = j % 4 in (1, 2) and L > 14
            for f in range(etaze):
                z = 1.0 + f * E
                if balkon:
                    g.ploha(c - ud * w * 0.46, c + ud * w * 0.46, z + 0.15, z + 2.45, (0.17, 0.16, 0.15), 0.05)
                    g.kutija(c, ud, 0.35, w, 0.7, z - 0.05, 0.2, (0.62, 0.61, 0.58))
                    if not kran: g.kutija(c, ud, 0.68, w, 0.05, z + 0.15, 0.9, OGRADA)
                else:
                    g.ploha(c - ud * 0.8, c + ud * 0.8, z + 0.75, z + 2.3, BIJELO, 0.05)
                    g.ploha(c - ud * 0.62, c + ud * 0.62, z + 0.9, z + 2.15, STAKLO, 0.08)
        if kran:                                          # skela i ograda gradilišta na vrhu
            for j in range(br + 1): g.kutija(a + ud * min(L, w * j), ud, 0.1, 0.1, 0.1, VRH + 0.3, 1.2, SIVO)
    g.ploca(VRH + 0.2, KROV if not kran else BETON)
    if kran:
        x, y = kran[0], -kran[1]; z = zt(x, y); H = VRH + 14.0
        for dx in (-0.6, 0.6):
            for dy in (-0.6, 0.6): g.m.kutija(x + dx, y + dy, z, 0.18, 0.18, H, 0.0, ZUTO)
        for i in range(int(H / 1.5)):
            for dx, dy, sx, sy in ((0, -0.6, 1.2, 0.1), (0, 0.6, 1.2, 0.1), (-0.6, 0, 0.1, 1.2), (0.6, 0, 0.1, 1.2)):
                g.m.kutija(x + dx, y + dy, z + 1.5 * (i + 1), sx, sy, 0.1, 0.0, ZUTO)
        g.m.kutija(x + 10.0, y, z + H, 28.0, 0.7, 0.7, 0.0, ZUTO)
        g.m.kutija(x - 3.0, y, z + H - 0.9, 3.0, 1.6, 0.9, 0.0, BETON)
        g.m.kutija(x + 0.9, y - 0.9, z + H - 1.8, 1.4, 1.2, 1.7, 0.0, STAKLO)
        g.m.kutija(x + 19.0, y, z + H - 8.0, 0.07, 0.07, 8.0, 0.0, TAMNO)
    g.gotovo()

def okrugla(pts):
    """okrugla zgrada od pune cigle kod dvorane, dva sprata s visokim prozorima i ravnim krovom"""
    g = Zgrada('okrugla zgrada', pts); VRH = 7.4
    for a, b, ud, L in g.zidovi():
        g.ploha(a, b, -0.6, VRH, CIGLA); g.ploha(a, b, 3.5, 3.85, (0.66, 0.63, 0.56), 0.08)
        g.ploha(a, b, VRH - 0.35, VRH + 0.15, (0.66, 0.63, 0.56), 0.12)
        br = max(1, int(L / 2.6)); w = L / br
        for j in range(br):
            c = a + ud * (w * (j + 0.5))
            for z in (0.9, 4.5): g.ploha(c - ud * min(0.75, w * 0.35), c + ud * min(0.75, w * 0.35), z, z + 2.2, STAKLO, 0.06)
    g.ploca(VRH, (0.52, 0.52, 0.50))
    g.gotovo()

sarena(tlocrti.get(K['sarena']) or K['sarena_tlocrt'])
trake(tlocrti.get(K['trake']) or K['trake_tlocrt'])
siva('siva novogradnja', K['siva'], 8)
siva('zgrada u izgradnji', K['gradiliste'], 6, K['kran'])
okrugla(tlocrti.get(K['okrugla']) or K['okrugla_tlocrt'])
log('17. VKB istok: 5 zgrada')
