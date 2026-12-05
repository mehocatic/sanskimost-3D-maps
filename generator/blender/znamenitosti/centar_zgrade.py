# Faza znamenitosti (generator): zgrade i spomenici u centru po Google Street Viewu (avgust 2024)
# i fotografijama na Google Mapama.
# - BH Pošta i BH Telecom: jedna dugačka zgrada; sjeverni dio bijeli s trakom prozora i isturenim
#   gornjim spratom s uskim okomitim prozorima, južni kraj od žute opeke s bijelim balkonima,
#   ogradom na krovu i velikim antenskim stubom (kraj prema fontani)
# - spomenik civilnim žrtvama uz južni zid: pognuta tamna figura zatočenika i duga bijela ploča s imenima
# - Općina: krem spratovi, maslinasto-zelena sokla, bijeli prozori, crvenosmeđi krov na četiri vode
# - roza općinska zgrada između parka i džamije: kameno prizemlje, dva roza sprata, parking
# - Centralni gradski park: kameni stub sa Cvijetom Srebrenice, popločan trg, klupe, cvjetno ostrvo
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Centar · zgrade i spomenici')
rnd = random.Random(2412)
m = kit.Mreza('Centar · zgrade')

STAKLO = boja('#4d6072'); BIJELO = boja('#ece9e1'); KREM = boja('#e8e1cd'); TAMNO = boja('#352d27')
LIM = boja('#aeb2b5'); CELIK = boja('#8f949a'); KROV_RAVNI = boja('#8a8a86'); ASFALT = boja('#55575a')
OPEKA = boja('#c8a56c'); OPEKA_T = boja('#a9894f'); ZUTA = boja('#e8c21e'); PLAVA = boja('#1f4f9c')
SAGE = boja('#9dad92'); SAGE_T = boja('#7f9077'); CRIJEP = boja('#8c4535'); CRIJEP_T = boja('#6f372c')
ROZA = boja('#d9a196'); ROZA_T = boja('#c48a80'); KAMEN = boja('#b9ab93'); KAMEN_T = boja('#8f836f')
KAMEN_S = boja('#cfc4ae'); SMEDI = boja('#5b4036'); PLOCNIK = boja('#77746f'); PLOCNIK_S = boja('#8d8982')
BRONZA = boja('#3d3833'); MERMER = boja('#e6e4de'); ZELENA = boja('#1f6b3a'); ZUTE_KLUPE = boja('#e3b81f')
CRVENA = boja('#b23a30'); LISCE = boja('#4c7a33'); ZASTAVA = boja('#22438f'); CIGLA_PLOCNIK = boja('#a8695a')

def tlo(P): return min(zt(p.x, p.y) for p in P)

def strane(P, z0, najmanje=0.3):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (i, normala(P, i)) + r

def zidovi(P, z0, za, zb, rgb):
    for i, n, L, u, nn, blok, ploha, tacka in strane(P, z0, 0.01): ploha(0, L, za, zb, rgb)

def prozor(ploha, s, z, sir, vis, van=0.0, krila=1, okvir_=BIJELO):
    ploha(s - sir / 2 - 0.08, s + sir / 2 + 0.08, z - 0.08, z + vis + 0.08, okvir_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)
    for k_ in range(1, krila + 1):
        x = s - sir / 2 + sir * k_ / (krila + 1)
        ploha(x - 0.035, x + 0.035, z, z + vis, okvir_, van + 0.08)

def redom(L, korak, rub=0.6):
    n = int((L - 2 * rub) // korak)
    return [(L - n * korak) / 2 + korak * (i + 0.5) for i in range(n)]

def valjak(p, z0, z1, r0, r1, rgb, n=10):
    A = [(p.x + math.cos(2 * math.pi * i / n) * r0, p.y + math.sin(2 * math.pi * i / n) * r0, z0) for i in range(n)]
    G = [(p.x + math.cos(2 * math.pi * i / n) * r1, p.y + math.sin(2 * math.pi * i / n) * r1, z1) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; m.poly([A[i], A[j], G[j], G[i]], rgb)
    m.poly(G, rgb)

def disk(c, n, r, rgb, N=16):
    """uspravan krug sa središtem c, normale n (vidljiv s obje strane)"""
    t = Vector((-n.y, n.x, 0)).normalized(); g = Vector((0, 0, 1))
    obje_strane(m, [tuple(Vector(c) + t * math.cos(2 * math.pi * i / N) * r + g * math.sin(2 * math.pi * i / N) * r)
                    for i in range(N)], rgb)

def cetverovodni(c4, z, uspon, rgb, pre=0.6):
    """krov na četiri vode nad četverouglom"""
    Q = smjer_ccw([B(p) for p in c4])
    if (Q[1] - Q[0]).length < (Q[2] - Q[1]).length: Q = Q[1:] + Q[:1]
    dno = uvuci(Q, -pre)
    d = ((Q[1] - Q[0]) + (Q[2] - Q[3])).normalized()
    s0, s1 = (dno[3] + dno[0]) / 2, (dno[1] + dno[2]) / 2
    pola = ((dno[3] - dno[0]).length + (dno[2] - dno[1]).length) / 4
    a, b = s0 + d * pola, s1 - d * pola
    zv = z + uspon
    A, Bb = (a.x, a.y, zv), (b.x, b.y, zv)
    D4 = [(p.x, p.y, z) for p in dno]
    obje_strane(m, [D4[0], D4[1], Bb, A], rgb)
    obje_strane(m, [D4[2], D4[3], A, Bb], rgb)
    obje_strane(m, [D4[1], D4[2], Bb], boja('#7c3d30'))
    obje_strane(m, [D4[3], D4[0], A], boja('#7c3d30'))
    ploha_krova(m, dno, z - 0.03, TAMNO)
    for i in range(4): greda(m, (dno[i].x, dno[i].y, z - 0.08), (dno[(i + 1) % 4].x, dno[(i + 1) % 4].y, z - 0.08), 0.16, SMEDI)
    greda(m, A, Bb, 0.2, CRIJEP_T)

# ===================================== BH Pošta i BH Telecom =======================================
SJ = tlocrt([[63.6, 126.4], [79.33, 128.16], [77.71, 142.8], [75.87, 159.38], [70.89, 158.82], [60.14, 157.62]])
JU = tlocrt([[60.14, 157.62], [70.89, 158.82], [69.96, 167.08], [72.5, 175.73], [60.65, 179.2], [58.54, 171.96]])
z0 = min(tlo(SJ), tlo(JU))
# sjeverni bijeli dio
zidovi(SJ, z0, 0, 11.0, BIJELO)
for i, n, L, u, nn, blok, ploha, tacka in strane(SJ, z0, 4.0):
    ploha(0.2, L - 0.2, 0.5, 3.0, STAKLO, 0.04)                       # tamna staklena traka prizemlja
    for s in redom(L, 2.2, 0.2): ploha(s - 0.05, s + 0.05, 0.5, 3.0, TAMNO, 0.07)
    ploha(0, L, 3.0, 3.6, BIJELO, 0.08)
    ploha(0.2, L - 0.2, 4.5, 6.2, STAKLO, 0.04)                       # traka prozora na spratu
    for s in redom(L, 1.4, 0.2): ploha(s - 0.045, s + 0.045, 4.5, 6.2, BIJELO, 0.07)
GORE = uvuci(SJ, -0.7)
zidovi(GORE, z0, 7.2, 11.0, BIJELO)
ploha_krova(m, GORE, z0 + 7.2, KROV_RAVNI)
for i, n, L, u, nn, blok, ploha, tacka in strane(GORE, z0, 3.0):
    for s in redom(L, 2.1, 0.4):
        ploha(s - 0.3, s + 0.3, 7.7, 10.3, STAKLO, 0.04)              # uski okomiti prozori
        blok(s + 0.55, 7.2, 0.18, 0.14, 3.8, boja('#d6d3ca'))
    ploha(0, L, 10.7, 11.15, SMEDI, 0.06)                             # tamnosmeđi rub krova
ploha_krova(m, GORE, z0 + 11.0, KROV_RAVNI)
# južni dio od žute opeke
zidovi(JU, z0, 0, 12.4, OPEKA)
ploha_krova(m, JU, z0 + 12.4, KROV_RAVNI)
for i, n, L, u, nn, blok, ploha, tacka in strane(JU, z0, 3.0):
    for z in [0.6 + 0.42 * k_ for k_ in range(28)]: ploha(0, L, z, z + 0.05, OPEKA_T, 0.01)
    juzni = n.y < -0.75                                               # zid prema fontani nosi ploču s imenima
    zapadni = n.x < -0.6
    if zapadni:
        ploha(0.4, L - 0.4, 0.4, 2.9, STAKLO, 0.05)
        for z in (3.9, 7.1):
            blok(L / 2, z, L - 0.8, 0.7, 1.15, BIJELO)                # bijeli balkon-kutije
            ploha(0.8, L - 0.8, z + 1.15, z + 2.5, STAKLO, 0.06)
    elif juzni:
        blok(L / 2 - 1.2, 5.0, L - 3.5, 0.8, 2.4, BIJELO)             # veliki bijeli isturen volumen
        ploha(1.2, L - 3.6, 8.2, 9.9, STAKLO, 0.05)
        for s in redom(L - 3.0, 1.5, 0.2): ploha(1.2 + s - 0.05, 1.2 + s + 0.05, 8.2, 9.9, BIJELO, 0.07)
        ploha(L - 1.9, L - 1.2, 3.4, 11.4, STAKLO, 0.05)
    else:
        for z in (1.0, 4.3, 7.6):
            for s in redom(L, 2.8): prozor(ploha, s, z, 1.3, 1.6)
    ploha(0, L, 12.1, 12.45, OPEKA_T, 0.05)
    for s in redom(L, 1.1, 0.05): blok(s, 12.4, 0.08, 0.08, 1.05, SMEDI, -0.1)
    blok(L / 2, 13.4, L, 0.08, 0.08, SMEDI, -0.1)
# žuti znak pošte i natpisi
for i, n, L, u, nn, blok, ploha, tacka in strane(SJ, z0, 20.0):
    if n.x < -0.8:
        blok(L * 0.5, 3.05, 4.2, 0.16, 0.75, ZUTA)
        tekst(col, 'Natpis BH Pošta', 'BH POŠTA', tacka(L * 0.5, 3.42, 0.2), n, 0.55, 3.8, tuple(PLAVA), 0.4)
        blok(L * 0.2, 3.05, 4.6, 0.12, 0.75, BIJELO)
        tekst(col, 'Natpis BH Telecom', 'BH TELECOM', tacka(L * 0.2, 3.42, 0.16), n, 0.55, 4.3, tuple(PLAVA), 0.4)
# antenski stub na južnom kraju
cs = Vector((sum(p.x for p in JU) / len(JU), sum(p.y for p in JU) / len(JU))); zk = z0 + 12.4; H = 19.0
def noga(t, i):
    w = 1.9 - 1.35 * t; sx, sy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[i % 4]
    return (cs.x + sx * w, cs.y + sy * w, zk + t * H)
for i in range(4): greda(m, noga(0, i), noga(1, i), 0.2, CELIK)
for k_ in range(10):
    for i in range(4):
        greda(m, noga(k_ / 10, i), noga(k_ / 10, i + 1), 0.09, CELIK if k_ % 2 else CRVENA)
        greda(m, noga(k_ / 10, i), noga((k_ + 1) / 10, i + 1), 0.07, CELIK)
greda(m, (cs.x, cs.y, zk + H), (cs.x, cs.y, zk + H + 3.5), 0.1, CRVENA)
for t, ang, r in ((0.45, 200, 1.1), (0.62, 300, 1.2), (0.55, 40, 0.7), (0.74, 160, 0.65), (0.34, 250, 0.7)):
    a = math.radians(ang); nn = Vector((math.cos(a), math.sin(a))); w = 1.9 - 1.35 * t
    c = (cs.x + nn.x * (w + 0.45), cs.y + nn.y * (w + 0.45), zk + t * H)
    disk(c, nn, r, MERMER); disk((c[0] + nn.x * 0.05, c[1] + nn.y * 0.05, c[2]), nn, r * 0.25, CELIK)
for k_ in range(8):
    a = k_ * math.pi / 4; t = 0.93 if k_ % 2 else 0.85; w = 1.9 - 1.35 * t + 0.4
    m.kutija(cs.x + math.cos(a) * w, cs.y + math.sin(a) * w, zk + t * H, 0.16, 0.42, 1.8, a, BIJELO)
# zastava na južnom zidu
for i, n, L, u, nn, blok, ploha, tacka in strane(JU, z0, 8.0):
    if n.y < -0.75:
        greda(m, tacka(L * 0.2, 7.6, 0.1), tacka(L * 0.2, 10.4, 1.6), 0.07, CELIK)
        obje_strane(m, [tacka(L * 0.2, 8.2, 0.55), tacka(L * 0.2, 10.2, 1.55), tacka(L * 0.2 + 1.3, 9.2, 1.55), tacka(L * 0.2 + 1.3, 7.2, 0.55)], ZASTAVA)
        obje_strane(m, [tacka(L * 0.2 + 0.3, 8.6, 0.72), tacka(L * 0.2 + 1.1, 9.0, 1.45), tacka(L * 0.2 + 1.1, 7.7, 0.8)], ZUTA)

# ------------------------------- spomenik civilnim žrtvama ------------------------------------------
for i, n, L, u, nn, blok, ploha, tacka in strane(JU, z0, 8.0):
    if n.y >= -0.75: continue
    blok(L / 2, 0.75, L - 1.4, 0.12, 2.5, MERMER, 0.05)               # duga bijela ploča s imenima
    ploha(1.0, L - 1.0, 2.75, 3.05, BRONZA, 0.19)
    tekst(col, 'Natpis spomenik', 'NESTALI I UBIJENI BOŠNJACI I HRVATI', tacka(L / 2, 2.9, 0.22), n, 0.24, L - 2.4, tuple(MERMER))
    for k_ in range(14):                                              # stupci imena
        s = 1.05 + k_ * (L - 2.1) / 14
        for z in [0.95 + 0.15 * r for r in range(11)]:
            ploha(s + 0.05, s + 0.05 + rnd.uniform(0.35, 0.58), z, z + 0.05, boja('#55524d'), 0.19)
    # postolje i figura pognutog zatočenika, ispred ploče
    nv = n.normalized(); t_ = Vector((u.x, u.y)); ang = math.atan2(u.y, u.x)
    p = Vector(tacka(L * 0.72, 0, 2.6)[:2]); zp = zt(p.x, p.y)
    def q(bok, napr): v = p + t_ * bok + nv * napr; return (v.x, v.y)
    m.kutija(p.x, p.y, zp, 1.7, 1.2, 0.25, ang, KAMEN_T)
    m.kutija(p.x, p.y, zp + 0.25, 1.2, 0.8, 0.8, ang, SMEDI)
    obje_strane(m, [(*q(-0.65, 0.75), zp + 0.55), (*q(0.65, 0.75), zp + 0.55), (*q(0.65, 0.35), zp + 1.15), (*q(-0.65, 0.35), zp + 1.15)], boja('#9a9488'))
    for s in (-0.22, 0.22):
        greda(m, (*q(s, 0.0), zp + 1.05), (*q(s * 0.8, -0.05), zp + 2.2), 0.28, BRONZA)
    greda(m, (*q(0, -0.1), zp + 2.15), (*q(0, 0.22), zp + 3.15), 0.62, BRONZA)
    m.kutija(*q(0, 0.5), zp + 3.12, 0.36, 0.38, 0.42, ang, BRONZA)
    for s in (-0.36, 0.36):
        greda(m, (*q(s, 0.12), zp + 2.95), (*q(s * 0.25, -0.38), zp + 2.15), 0.17, BRONZA)

# ============================================ Općina ================================================
O = tlocrt([[9, 104], [55, 109], [57, 89], [47, 88], [46, 96], [35, 95], [36, 83], [25, 82], [24, 88], [10, 87]])
z0 = tlo(O)
zidovi(O, z0, 0, 1.5, SAGE)
zidovi(O, z0, 1.5, 4.4, boja('#b6c3a9'))
zidovi(O, z0, 4.4, 10.6, KREM)
for i, n, L, u, nn, blok, ploha, tacka in strane(O, z0, 3.0):
    ploha(0, L, 1.45, 1.6, SAGE_T, 0.03); ploha(0, L, 4.35, 4.55, BIJELO, 0.07); ploha(0, L, 10.3, 10.65, BIJELO, 0.1)
    mjesta = redom(L, 2.9, 0.5)
    for k_, s in enumerate(mjesta):
        prozor(ploha, s, 0.35, 1.2, 0.7, krila=2, okvir_=boja('#d9d9d2'))
        prozor(ploha, s, 2.1, 1.35, 1.75, krila=1)
        for z in (5.1, 8.0):
            prozor(ploha, s, z, 1.35, 1.75, krila=1)
            ploha(s - 0.8, s + 0.8, z - 0.18, z - 0.08, BIJELO, 0.14)
        if rnd.random() < 0.22: blok(s + 1.1, rnd.choice((4.9, 7.8)), 0.8, 0.28, 0.55, boja('#d4d4d0'))
    for s in (0.12, L - 0.12): blok(s, 0, 0.22, 0.1, 10.6, BIJELO)
for kr in ([[9.4, 87], [56.9, 90.5], [55.1, 108.9], [9, 104.2]],):
    cetverovodni(kr, z0 + 10.65, 3.6, CRIJEP)
cetverovodni([[24.4, 82.2], [36.3, 83.3], [35.2, 96], [23.8, 94.8]], z0 + 10.62, 2.9, CRIJEP)
for x, zz in ((18, 96), (30, 97), (43, 99), (50, 98)):
    p = B((x, zz)); m.kutija(p.x, p.y, z0 + 12.4, 0.7, 0.7, 2.2, 0, boja('#b9a58e')); m.kutija(p.x, p.y, z0 + 14.6, 0.9, 0.9, 0.15, 0, TAMNO)
# ulaz s juga: stepenice, nadstrešnica, natpis, zastave
for i, n, L, u, nn, blok, ploha, tacka in strane(O, z0, 30.0):
    if n.y > -0.8: continue
    s = L * 0.47
    for k_ in range(5): blok(s, 0, 5.4 - k_ * 0.3, 2.0 - k_ * 0.36, 0.22 * (k_ + 1), KAMEN_S)
    ploha(s - 1.5, s + 1.5, 1.1, 3.7, SMEDI, 0.1); ploha(s - 1.3, s - 0.1, 1.2, 3.5, STAKLO, 0.12); ploha(s + 0.1, s + 1.3, 1.2, 3.5, STAKLO, 0.12)
    blok(s, 3.9, 4.6, 1.5, 0.22, BIJELO)
    tekst(col, 'Natpis Općina', 'OPĆINA SANSKI MOST', tacka(s, 4.75, 0.2), n, 0.5, 8.0, tuple(TAMNO))
    for ds, rgb in ((-3.4, ZASTAVA), (-4.4, boja('#e8e8e8')), (3.4, boja('#2f7a45'))):
        x, y, _ = tacka(s + ds, 0, 2.6); zz = zt(x, y)
        greda(m, (x, y, zz), (x, y, zz + 7.0), 0.09, LIM)
        obje_strane(m, [(x, y, zz + 6.9), (x + u.x * 1.5, y + u.y * 1.5, zz + 6.75), (x + u.x * 1.5, y + u.y * 1.5, zz + 5.8), (x, y, zz + 5.95)], rgb)
    pl = [Vector(tacka(a, 0, b)[:2]) for a, b in ((0.5, 0.1), (L - 0.5, 0.1), (L - 0.5, 4.6), (0.5, 4.6))]
    ploha_po_terenu(m, smjer_ccw(pl), lambda p: zt(p.x, p.y) + 0.09, CIGLA_PLOCNIK, 1.2)

# =============================== roza zgrada između parka i džamije ================================
R = tlocrt('w1080919896')
z0 = tlo(R)
zidovi(R, z0, 0, 3.7, KAMEN)
zidovi(R, z0, 3.7, 9.6, ROZA)
for i, n, L, u, nn, blok, ploha, tacka in strane(R, z0, 3.0):
    for _ in range(int(L * 9)):                                       # lomljeni kamen u prizemlju
        s = rnd.uniform(0.2, L - 0.55); z = rnd.uniform(0.08, 3.3)
        ploha(s, s + rnd.uniform(0.25, 0.5), z, z + rnd.uniform(0.18, 0.32), rnd.choice((KAMEN_S, KAMEN_T, boja('#a4967e'), boja('#cbbd9f'))), 0.02 + rnd.random() * 0.02)
    ploha(0, L, 3.55, 3.8, KAMEN_S, 0.07)
    dugo = L > 20
    for s in redom(L, 4.3 if dugo else 3.6, 0.6):
        prozor(ploha, s, 0.35, 1.9, 0.65, 0.04, krila=3)
        prozor(ploha, s, 1.75, 2.3, 1.3, 0.04, krila=2)
    korak = 3.35 if dugo else 1.45
    for s in redom(L, korak, 0.5):
        for z in (4.35, 7.1):
            if dugo: prozor(ploha, s, z, 2.55, 1.75, krila=2)
            elif z > 6: prozor(ploha, s, z, 1.2, 1.7, krila=1)
        if dugo: blok(s + korak / 2, 3.8, 0.5, 0.09, 5.8, ROZA_T)
    ploha(0, L, 6.55, 6.75, ROZA_T, 0.04); ploha(0, L, 9.35, 9.65, BIJELO, 0.08)
    if dugo:
        for s in (L * 0.31, L * 0.69): greda(m, tacka(s, 0, 0.14), tacka(s, 9.5, 0.14), 0.12, CELIK)
        blok(L * 0.9, 6.9, 0.9, 0.3, 0.6, boja('#d4d4d0'))
cetverovodni([[-162.5, 260.8], [-205.31, 273.18], [-208.78, 261.2], [-165.98, 248.79]], z0 + 9.65, 2.8, CRIJEP_T)
# parking ispred južnog zida i plavi kiosk na zapadnom kraju
for i, n, L, u, nn, blok, ploha, tacka in strane(R, z0, 20.0):
    if n.y > 0: continue
    pl = [Vector(tacka(a, 0, b)[:2]) for a, b in ((1.0, 0.1), (L - 1.0, 0.1), (L - 1.0, 4.4), (1.0, 4.4))]
    ploha_po_terenu(m, smjer_ccw(pl), lambda p: zt(p.x, p.y) + 0.1, ASFALT, 1.2)
    s = 2.2
    while s < L - 2:
        p = Vector(tacka(s, 0, 2.35)[:2])
        if rnd.random() < 0.85: auto(m, p, math.atan2(n.y, n.x), zt(p.x, p.y) + 0.12, rnd.choice(AUTA))
        a, b = Vector(tacka(s + 1.35, 0, 0.2)[:2]), Vector(tacka(s + 1.35, 0, 4.3)[:2])
        greda(m, (a.x, a.y, zt(a.x, a.y) + 0.13), (b.x, b.y, zt(b.x, b.y) + 0.13), 0.08, MERMER)
        s += 2.7
kp = B((-210.6, 266.2)); kz = zt(kp.x, kp.y)
m.kutija(kp.x, kp.y, kz, 2.6, 2.0, 2.4, 0.28, boja('#d7dde4')); m.kutija(kp.x, kp.y, kz + 2.4, 3.0, 2.5, 0.35, 0.28, PLAVA)
m.kutija(kp.x - 1.32, kp.y - 0.35, kz + 0.9, 0.06, 1.3, 1.1, 0.28, STAKLO)

# ================================= Centralni gradski park ===========================================
c = B((-177.0, 235.0))
zc = zt(c.x, c.y)
trg = smjer_ccw([c + Vector((a, b)) for a, b in ((-8, -7), (8, -7), (8, 7), (-8, 7))])
ploha_po_terenu(m, trg, lambda p: zt(p.x, p.y) + 0.1, PLOCNIK, 1.2)
for k_ in range(220):                                                  # tamnije i svjetlije kocke
    p = c + Vector((rnd.uniform(-7.6, 7.6), rnd.uniform(-6.6, 6.6)))
    m.kutija(p.x, p.y, zt(p.x, p.y) + 0.095, 0.55, 0.28, 0.012, 0.0, PLOCNIK_S)
# stepenasto postolje i stub od lomljenog kamena
for k_, (a, h) in enumerate(((3.4, 0.45), (2.4, 0.45))):
    m.kutija(c.x, c.y, zc + 0.45 * k_, a, a, h, 0.0, KAMEN_T if k_ == 0 else KAMEN)
for r in range(11):
    zz = zc + 0.9 + r * 0.31
    m.kutija(c.x, c.y, zz, 0.95 + (0.04 if r % 2 else 0), 0.95 + (0.04 if r % 2 else 0), 0.3, 0.0, (KAMEN, KAMEN_T, KAMEN_S)[r % 3])
for s in (-1, 1):                                                      # bijela ploča s imenima na stubu
    y = c.y + s * 0.51
    obje_strane(m, [(c.x - 0.38, y, zc + 2.4), (c.x + 0.38, y, zc + 2.4), (c.x + 0.38, y, zc + 3.45), (c.x - 0.38, y, zc + 3.45)], MERMER)
    for r in range(6):
        obje_strane(m, [(c.x - 0.28, y + s * 0.01, zc + 2.55 + r * 0.14), (c.x + 0.28, y + s * 0.01, zc + 2.55 + r * 0.14),
                        (c.x + 0.28, y + s * 0.01, zc + 2.6 + r * 0.14), (c.x - 0.28, y + s * 0.01, zc + 2.6 + r * 0.14)], TAMNO)
# Cvijet Srebrenice: 11 bijelih latica i zelena sredina
zf = zc + 5.3; nf = Vector((0, 1))
for k_ in range(11):
    a = 2 * math.pi * k_ / 11 + math.pi / 2
    disk((c.x + math.cos(a) * 0.68, c.y + (0.012 if k_ % 2 else -0.012), zf + math.sin(a) * 0.68), nf, 0.33, MERMER, 12)
disk((c.x, c.y + 0.02, zf), nf, 0.62, MERMER); disk((c.x, c.y - 0.02, zf), nf, 0.62, MERMER)
for s in (-1, 1): disk((c.x, c.y + s * 0.07, zf), nf, 0.27, ZELENA)
# jarbol sa zastavom
j = c + Vector((2.9, 0.6))
greda(m, (j.x, j.y, zc), (j.x, j.y, zc + 8.0), 0.1, LIM)
obje_strane(m, [(j.x, j.y, zc + 7.9), (j.x + 1.4, j.y, zc + 7.5), (j.x + 1.1, j.y, zc + 6.3), (j.x, j.y, zc + 6.5)], ZASTAVA)
# žute klupe
for dx, dy, ang in ((-6.0, -1.5, math.pi / 2), (-6.0, 3.0, math.pi / 2), (6.0, -1.5, math.pi / 2), (6.0, 3.0, math.pi / 2), (-2.5, -5.8, 0.0), (2.5, -5.8, 0.0)):
    p = c + Vector((dx, dy)); zz = zt(p.x, p.y) + 0.1
    m.kutija(p.x, p.y, zz + 0.42, 2.0, 0.5, 0.12, ang, ZUTE_KLUPE)
    d = Vector((math.cos(ang), math.sin(ang)))
    for s in (-0.8, 0.8):
        q = p + d * s; m.kutija(q.x, q.y, zz, 0.15, 0.45, 0.42, ang, TAMNO)
# cvjetno ostrvo: obruč od sivih blokova s cvijećem
o_ = B((-182.0, 244.5)); zo = zt(o_.x, o_.y)
for k_ in range(22):
    a = 2 * math.pi * k_ / 22
    m.kutija(o_.x + math.cos(a) * 2.3, o_.y + math.sin(a) * 2.3, zo, 0.55, 0.45, 0.5, a + math.pi / 2, boja('#c7c5bf'))
valjak(o_, zo, zo + 0.38, 2.15, 2.15, boja('#5d4636'), 20)
for k_ in range(70):
    a = rnd.uniform(0, 6.283); r = 1.95 * math.sqrt(rnd.random())
    m.kutija(o_.x + math.cos(a) * r, o_.y + math.sin(a) * r, zo + 0.36, 0.3, 0.3, rnd.uniform(0.14, 0.3), a,
             LISCE if r > 1.3 or k_ % 3 == 0 else CRVENA)
valjak(o_, zo + 0.38, zo + 1.15, 0.45, 0.05, LISCE, 8)

# generička stabla i svjetiljke koji smetaju trgu, spomeniku i zgradama
fontana, spomenik = B((65.0, 196.0)), B((68.5, 182.0))                 # ništa ne smije zaklanjati
def smeta(p):
    return (p - c).length < 10.5 or (p - o_).length < 4.0 or (p - fontana).length < 7.5 or (p - spomenik).length < 9.0
ocisti_zelenilo(lambda q: smeta(q) or unutra(R, q) or unutra(O, q) or unutra(SJ, q) or unutra(JU, q))

m.objekat(col, kit.mat_atribut('Centar · boje', 0.82))
# ================================ veliki parking zapadno od općine (satelit) =========================
pk = kit.Mreza('Parking kod općine')
PK = smjer_ccw([B(p) for p in ((-22.5, 35.5), (13.5, 37.5), (11.5, 57.0), (-1.0, 58.5), (-0.5, 101.0), (-23.0, 101.0))])
ocisti_zelenilo(lambda t: unutra(PK, t))
ploha_po_terenu(pk, PK, lambda p: zt(p.x, p.y) + 0.055, boja('#6f7174'), 1.5)
import bmesh
_st = D.objects.get('Staze')
if _st:
    bm = bmesh.new(); bm.from_mesh(_st.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if unutra(PK, f.calc_center_median().xy)], context='FACES')
    bm.to_mesh(_st.data); bm.free()

def crta_pk(a, b):
    a, b = B(a), B(b); d = b - a; v = Vector((-d.y, d.x)).normalized() * 0.06
    pk.poly([(q.x, q.y, zt(q.x, q.y) + 0.085) for q in (a - v, b - v, b + v, a + v)], boja('#e8e6df'))

rp = random.Random(52)
for x, od, do, gust in ((-19.6, 38.0, 98.0, 0.85), (-4.0, 61.0, 98.0, 0.7), (8.6, 40.0, 55.0, 0.7), (-4.0, 40.0, 55.0, 0.55)):
    z = od
    crta_pk((x - 2.6, z), (x + 2.6, z))
    while z + 2.6 <= do:
        if rp.random() < gust:
            q = B((x, z + 1.3)); auto(pk, q, 0.0 + rp.uniform(-0.03, 0.03), zt(q.x, q.y) + 0.05, rp.choice(AUTA))
        z += 2.6; crta_pk((x - 2.6, z), (x + 2.6, z))
# rubnjak prema Sani i prema zgradama, s nekoliko svjetiljki
for a, b in zip(PK, PK[1:] + PK[:1]):
    d = b - a; br = max(1, int(d.length / 2.0))
    if abs(B((-11.0, 101.0)).y - (a.y + b.y) / 2) < 3: continue          # ulaz s juga
    for i in range(br):
        q = a + d * ((i + 0.5) / br)
        pk.kutija(q.x, q.y, zt(q.x, q.y), d.length / br, 0.25, 0.22, math.atan2(d.y, d.x), boja('#bcb9b0'))
for x, z in ((-22.0, 50.0), (-22.0, 80.0), (-0.9, 70.0), (-0.9, 92.0)):
    q = B((x, z)); zz = zt(q.x, q.y)
    pk.kutija(q.x, q.y, zz, 0.16, 0.16, 5.0, 0, boja('#6b6f73'))
    pk.kutija(q.x, q.y, zz + 4.9, 0.8, 0.35, 0.2, 0, boja('#f2ecd2'))
pk.objekat(col, kit.mat_atribut('Parking kod općine', 0.85))

log('centar: pošta, općina, roza zgrada, park, spomenici')
