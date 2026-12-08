# Faza znamenitosti (generator): Memorijalni kompleks Šušnjar sa spomenikom žrtvama fašizma
# (Petar Krstić, 1970.), po Google satelitu, OSM ogradi platoa i fotografijama (do 2025.).
# - spomenik: visoka srebrnobijela skulptura od lomljenih šiljastih ploha na suženom postolju
# - plato od kvadratnih ploča po obrisu iz OSM-a, niski tamni zidovi-klupe oko njega
# - blago uzdignuta travnata zaravan i staza od ulice
# Mjere skulpture su procjena sa fotografija; natpisi se ne dodaju.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Šušnjar')
m = kit.Mreza('Šušnjar')
rnd = random.Random(1941)

PLOCA = boja('#a9a69d'); PLOCA_T = boja('#98958c'); FUGA = boja('#77746c'); ZID = boja('#4b443d')
METAL = boja('#d3d6d6'); METAL_S = boja('#b9bdc0'); METAL_T = boja('#969ba1'); SJENA = boja('#3a3d42')
STAZA = boja('#bdb6a6'); BETON = boja('#8f8c84')

PLATO = smjer_ccw([B(p) for p in ((1346, 471), (1366, 506), (1361, 509), (1366, 518), (1356, 522), (1338, 521),
                                  (1334, 512), (1331, 513), (1328, 505), (1329, 497), (1321, 479), (1325, 477), (1326, 480))])
C = B((1338.5, 491.5))                                    # spomenik (OSM čvor)
u = (B((1366, 506)) - B((1346, 471))).normalized()        # dulja os platoa
v = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
zp = max(zt(p.x, p.y) for p in PLATO) + 0.35              # ravan plato

PARK = [B(p) for p in ((1269, 434), (1276, 463), (1235, 475), (1246, 520), (1258, 561), (1330, 557), (1383, 556),
                       (1401, 541), (1377, 484), (1391, 477), (1381, 452), (1365, 441), (1345, 431), (1329, 430), (1313, 429))]
def rijetko(q):                                           # od gustog raslinja ostaje otprilike svako sedmo stablo
    return (int(q.x * 7.3) * 31 + int(q.y * 5.7) * 17) % 7 != 0
ocisti_zelenilo(lambda q: unutra(PLATO, q) or (q - C).length < 24.0 or (unutra(PARK, q) and rijetko(q)))

# ---------------------------------------- plato ------------------------------------------------------
ploha_krova(m, PLATO, zp, FUGA)
def kvadrati():
    s = 2.0
    for i in range(-18, 19):
        for j in range(-14, 15):
            c = C + u * (i * s) + v * (j * s)
            ugl = [c + u * a + v * b for a, b in ((-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95))]
            if all(unutra(PLATO, q) for q in ugl):
                ploha_krova(m, smjer_ccw(ugl), zp + 0.03, PLOCA if rnd.random() < 0.65 else PLOCA_T)
kvadrati()
for i in range(len(PLATO)):                               # potporni rub do tla i niski zid-klupa
    a, b = PLATO[i], PLATO[(i + 1) % len(PLATO)]; d = b - a; L = d.length
    br = max(1, int(L / 2.4)); t = math.atan2(d.y, d.x)
    for j in range(br):
        p, q = a + d * (j / br), a + d * ((j + 1) / br)
        m.poly([(p.x, p.y, zt(p.x, p.y) - 0.2), (q.x, q.y, zt(q.x, q.y) - 0.2), (q.x, q.y, zp), (p.x, p.y, zp)], BETON)
        if L > 6.0 and not (i == 0 and j == br // 2):
            s = a + d * ((j + 0.5) / br)
            for k_ in (-0.7, 0.7):
                r = s + d / L * k_; m.kutija(r.x, r.y, zp, 0.3, 0.4, 0.45, t, BETON)
            m.kutija(s.x, s.y, zp + 0.45, L / br - 0.35, 0.55, 0.3, t, ZID)

# ---------------------------------------- spomenik ----------------------------------------------------
MJ = 1.3                                                  # visina oko 17 m (procjena sa fotografija)
def W(a, b, z):
    p = C + (u * a + v * b) * MJ
    return (p.x, p.y, zp + z * MJ)

def prsten(r, z, n=8, faza=0.0, sx=1.0, sy=0.8):
    return [W(r * sx * math.cos(faza + i * 2 * math.pi / n), r * sy * math.sin(faza + i * 2 * math.pi / n), z) for i in range(n)]

def plast(A, Bb, boje):
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        obje_strane(m, [A[i], A[j], Bb[j], Bb[i]], boje[i % len(boje)])

def sjecivo(smjer, r0, r1, z0, z1, vrh_r, vrh_z, sir):
    """šiljasta lomljena ploha: korijen uz os, trbuh prema van, vrh gore"""
    d = Vector((math.cos(smjer), math.sin(smjer))); n = Vector((-d.y, d.x))
    def T(r, s, z): return W(d.x * r + n.x * s, d.y * r + n.y * s, z)
    L0, D0 = T(r0, sir * 0.5, z0), T(r0, -sir * 0.5, z0)
    L1, D1 = T(r1, sir * 0.62, z1), T(r1, -sir * 0.62, z1)
    H = T(r1 + 0.55, 0.0, z1 + 0.3); V = T(vrh_r, 0.0, vrh_z)
    I = T(r0 * 0.4, 0.0, z1 + (vrh_z - z1) * 0.45)
    for pts, rgb in (([L0, H, L1], METAL), ([L0, D0, H], METAL_S), ([D0, D1, H], METAL_T),
                     ([L1, H, V], METAL), ([H, D1, V], METAL_S), ([L1, V, I], METAL_T), ([V, D1, I], METAL_S),
                     ([L0, L1, I], METAL_T), ([D1, D0, I], METAL_T)):
        obje_strane(m, pts, rgb)

# suženo postolje s tamnim usjecima
p0, p1, p2 = prsten(1.9, 0.0), prsten(1.35, 1.4), prsten(1.7, 2.7)
plast(p0, p1, (METAL_T, SJENA, METAL_S, METAL_T)); plast(p1, p2, (METAL_S, METAL_T, SJENA, METAL))
# trup
p3, p4, p5 = prsten(3.1, 4.4, faza=0.35), prsten(2.7, 7.0, faza=0.1), prsten(1.7, 9.2, faza=0.4)
p2b = prsten(1.7, 2.7, faza=0.2)
plast(p2b, p3, (METAL_S, METAL, METAL_T)); plast(p3, p4, (METAL, METAL_T, METAL_S, METAL)); plast(p4, p5, (METAL_S, METAL, METAL_T))
# srednji vrh: visok, s dvije kose plohe i zaobljenim tjemenom
vrh_pr = [(-1.25, 9.0), (1.25, 9.0), (1.0, 11.4), (0.55, 12.9), (0.0, 13.4), (-0.7, 12.7), (-1.15, 11.0)]
for s in (-0.7, 0.7):
    obje_strane(m, [W(a, s, z) for a, z in vrh_pr], METAL if s > 0 else METAL_S)
for i in range(len(vrh_pr)):
    (a0, z0_), (a1, z1_) = vrh_pr[i], vrh_pr[(i + 1) % len(vrh_pr)]
    obje_strane(m, [W(a0, -0.7, z0_), W(a1, -0.7, z1_), W(a1, 0.7, z1_), W(a0, 0.7, z0_)], METAL_T)
for s in (-0.72, 0.72):                                    # tamni prorez na vrhu
    obje_strane(m, [W(-0.45, s, 9.6), W(0.2, s, 9.8), W(0.05, s, 11.7), W(-0.3, s, 11.5)], SJENA)
# šiljci oko trupa, različitih visina
for smjer, r0, r1, z0_, z1_, vr, vz, sir in (
        (0.15, 1.6, 3.0, 3.0, 5.6, 3.6, 10.4, 2.1), (1.35, 1.5, 2.5, 4.2, 6.6, 2.4, 9.4, 1.8),
        (2.45, 1.6, 3.1, 2.9, 5.2, 3.9, 9.0, 2.0), (3.35, 1.5, 2.8, 4.8, 7.4, 2.7, 11.2, 1.9),
        (4.45, 1.6, 2.7, 3.2, 5.9, 3.1, 8.6, 2.2), (5.5, 1.4, 2.4, 5.4, 7.8, 2.2, 10.8, 1.6)):
    sjecivo(smjer, r0, r1, z0_, z1_, vr, vz, sir)
# duboke okrugle niše u trupu (sprijeda i straga)
for s in (-1, 1):
    for rr, rgb, van in ((1.25, METAL_S, 2.55), (0.9, SJENA, 2.62)):
        obje_strane(m, [W(rr * math.cos(i * math.pi / 7), s * van, 4.9 + rr * 1.25 * math.sin(i * math.pi / 7)) for i in range(8)], rgb)
# nisko postolje
pr = prsten(2.6, 0.0, 10, 0.0, 1.0, 1.0); pr2 = prsten(2.5, 0.35, 10, 0.0, 1.0, 1.0)
plast(pr, pr2, (PLOCA_T,)); obje_strane(m, pr2, PLOCA)

# ---------------------------------------- staza od ulice ----------------------------------------------
i0 = max(range(len(PLATO)), key=lambda i: normala(PLATO, i).y + 0.001 * (PLATO[(i + 1) % len(PLATO)] - PLATO[i]).length)
s0 = (PLATO[i0] + PLATO[(i0 + 1) % len(PLATO)]) / 2
s1 = B((1322.0, 436.0))
d = s1 - s0; nn = Vector((-d.y, d.x)).normalized() * 1.5
ploha_po_terenu(m, smjer_ccw([s0 - nn, s1 - nn, s1 + nn, s0 + nn]), lambda p: zt(p.x, p.y) + 0.07, STAZA, 1.5)
ocisti_zelenilo(lambda q: abs((q - s0).cross(d.normalized())) < 3.0 and 0 < (q - s0).dot(d.normalized()) < d.length)

m.objekat(col, kit.mat_atribut('Šušnjar · boje', 0.55))
log('Šušnjar: plato na %.2f, spomenik %.1f m' % (zp, 13.4 * MJ))
