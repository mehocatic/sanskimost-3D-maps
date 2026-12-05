# Faza znamenitosti (generator): okolina Gradske sportske dvorane i Bingo (satelit i fotografije s
# Google Mapa).
# - ispred dvorane (zapadno i južno) nema šume: betonske ploče s fugama kod ulaza, travnati kvadrati
#   u betonskoj mreži na sjeverozapadu, popločano oko okrugle zgrade
# - Bingo: prizemni supermarket sa svijetlom atikom i zelenim natpisom SUPERMARKET, kafić s crvenom
#   tendom; iza njega bijela zgrada od 6 spratova sa zelenim krilom i velikim Bingo znakom
# - veliki asfaltirani parking južno od Binga s linijama, autima, svjetiljkama i zastavama
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Dvorana i Bingo')
rnd = random.Random(171)
m = kit.Mreza('Dvorana i Bingo')

STAKLO = boja('#4d6072'); BIJELO = boja('#ecebe6'); ATIKA = boja('#d9dbd8'); TAMNO = boja('#2e3030')
KROV = boja('#9a9b97'); KROV_T = boja('#6f7173'); ZELENA = boja('#3fa54a'); ZELENA_T = boja('#1d6b3c')
CRVENA = boja('#c22f28'); LIM = boja('#aeb2b5'); BETON = boja('#bdb9b0'); BETON_T = boja('#a29e95')
FUGA = boja('#85827a'); TRAVA = boja('#6f9a4a'); ASFALT = kit.boja('asfalt'); LINIJA = kit.boja('oznaka')

def pod(pts, rgb, dz, korak=1.5):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def pravougaonik(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

def crta(a, b, sir, rgb, dz):
    """tanka traka od a do b (lokalne tačke), prati teren"""
    a, b = B(a), B(b); d = b - a
    n = Vector((-d.y, d.x)).normalized() * sir / 2; k_ = max(1, int(d.length / 2))
    for i in range(k_):
        p, q = a + d * (i / k_), a + d * ((i + 1) / k_)
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p - n, q - n, q + n, p + n)], rgb)

def zidovi(P, z0, za, zb, rgb):
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0); ploha(0, L, za, zb, rgb)

def strane(P, z0, najmanje=2.0):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (normala(P, i),) + r

def zastava(p, rgb):
    z = zt(p.x, p.y)
    greda(m, (p.x, p.y, z), (p.x, p.y, z + 8.0), 0.1, LIM)
    obje_strane(m, [(p.x, p.y, z + 7.9), (p.x + 0.9, p.y, z + 7.8), (p.x + 0.9, p.y, z + 5.4), (p.x, p.y, z + 5.6)], rgb)

proto = D.collections.get('Proto · svjetiljka')
def svjetiljka(x, z_, kut):
    if not proto: return
    p = B((x, z_))
    e = D.objects.new('Svjetiljka parking Bingo', None); e.instance_type = 'COLLECTION'; e.instance_collection = proto
    e.location = (p.x, p.y, zt(p.x, p.y)); e.rotation_euler = (0, 0, kut); col.objects.link(e)

def ocisti(P): ocisti_zelenilo(lambda p: unutra(P, p))

# ====================================== ispred sportske dvorane =====================================
ocisti(smjer_ccw([B(p) for p in pravougaonik(-772, -286, -724, -214)]))
ocisti(smjer_ccw([B(p) for p in pravougaonik(-724, -222.5, -668, -214)]))
# betonske ploče kod ulaza
pod(pravougaonik(-750, -283, -724, -214), BETON, 0.1)
for x in range(-750, -723, 4): crta((x, -283), (x, -214), 0.12, FUGA, 0.115)
for z_ in range(-283, -213, 4): crta((-750, z_), (-724, z_), 0.12, FUGA, 0.115)
pod(pravougaonik(-724, -222.5, -668, -215.5), BETON_T, 0.1)
# sjeverozapad: travnati kvadrati u betonskoj mreži
pod(pravougaonik(-771, -283, -750, -250), BETON, 0.1)
for x in (-769.5, -763.0, -756.5):
    for z_ in (-281.0, -273.0, -265.0, -257.0):
        pod(pravougaonik(x, z_, x + 5.0, z_ + 5.5), TRAVA, 0.12)
# popločano oko okrugle zgrade od cigle
pod(pravougaonik(-771, -250, -750, -217), BETON_T, 0.095)
# ulaz u dvoranu: nadstrešnica na zapadnom zidu, stepenik i kante
e = B((-731.5, -252.0)); ze = zt(e.x, e.y)
m.kutija(e.x, e.y, ze + 3.2, 3.4, 9.0, 0.3, 0.0, KROV_T)
for dz_ in (-4.0, 4.0): greda(m, (e.x - 1.5, e.y + dz_, ze), (e.x - 1.5, e.y + dz_, ze + 3.2), 0.16, LIM)
m.kutija(e.x + 0.4, e.y, ze, 3.0, 8.4, 0.22, 0.0, BETON)
m.kutija(e.x + 1.75, e.y, ze + 0.2, 0.12, 4.2, 2.7, 0.0, STAKLO)
for k_ in range(5):                                                    # ograđeni agregati uz zid
    p = B((-731.0, -279.0 + k_ * 3.4)); m.kutija(p.x, p.y, zt(p.x, p.y), 1.6, 2.4, 1.3, 0.0, BIJELO)
for x, z_, ang in ((-744, -262, 1.57), (-744, -259, 1.57), (-744, -251, 1.57), (-740, -230, 0.1), (-737, -230, 0.1)):
    p = B((x, z_)); auto(m, p, ang + 1.57, zt(p.x, p.y) + 0.12, rnd.choice(AUTA))

# =============================================== Bingo ==============================================
SZ, JZ, JI, SI = Vector((-753.42, -428.76)), Vector((-759.34, -350.84)), Vector((-722.12, -347.94)), Vector((-716.57, -426.64))
a_, b_ = SZ.lerp(JZ, 0.40), SI.lerp(JI, 0.40)                          # granica: zgrada iza / supermarket
M_ = tlocrt([list(a_), list(JZ), list(JI), list(b_)])                  # supermarket
T = tlocrt([list(SZ), list(a_), list(b_), list(SI)])                   # bijelo-zelena zgrada iza
z0 = min(zt(p.x, p.y) for p in M_ + T)
zidovi(M_, z0, 0, 5.6, BIJELO)
ploha_krova(m, M_, z0 + 5.45, KROV)
for n, L, u, nn, blok, ploha, tacka in strane(M_, z0, 5.0):
    juzno = n.y < -0.7; zapadno = n.x < -0.7
    blok(L / 2, 3.7, L + 0.5, 0.45, 1.9, ATIKA)                        # svijetla atika
    ploha(0, L, 3.7, 3.82, ZELENA_T, 0.47)
    if juzno or zapadno:
        ploha(0.8, L - 0.8, 0.15, 3.1, STAKLO, 0.05)
        s = 0.8
        while s < L - 0.8:
            ploha(s - 0.06, s + 0.06, 0.15, 3.1, ATIKA, 0.09); s += 2.2
    if juzno:
        tekst(col, 'Natpis SUPERMARKET', 'SUPERMARKET', tacka(L * 0.27, 4.65, 0.52), n, 1.5, L * 0.46, tuple(ZELENA_T), 0.5)
        tekst(col, 'Natpis INdigo', 'INdigo café', tacka(L * 0.83, 4.65, 0.52), n, 1.0, L * 0.26, tuple(TAMNO), 0.2)
        blok(L * 0.3, 3.0, 8.0, 3.0, 0.3, KROV_T)                       # nadstrešnica ulaza
        for s in (L * 0.3 - 3.8, L * 0.3 + 3.8): greda(m, tacka(s, 0, 2.9), tacka(s, 3.0, 2.9), 0.14, LIM)
        obje_strane(m, [tacka(L * 0.68, 3.2, 0.5), tacka(L * 0.97, 3.2, 0.5), tacka(L * 0.97, 2.4, 3.2), tacka(L * 0.68, 2.4, 3.2)], CRVENA)
        for k_ in range(4):                                             # stolovi kafića
            p = Vector(tacka(L * 0.72 + k_ * 2.0, 0, 2.2)[:2]); zz = zt(p.x, p.y)
            greda(m, (p.x, p.y, zz), (p.x, p.y, zz + 0.75), 0.08, TAMNO); m.kutija(p.x, p.y, zz + 0.75, 0.8, 0.8, 0.06, 0.4, LIM)
for k_ in range(14):                                                   # klima uređaji na ravnom krovu
    p = a_.lerp(JZ, rnd.uniform(0.1, 0.9)).lerp(b_.lerp(JI, 0.5), rnd.uniform(0.1, 0.9))
    q = B((p.x, p.y)); m.kutija(q.x, q.y, z0 + 5.45, rnd.uniform(1.0, 2.4), 1.2, 0.7, 0.07, LIM)
# bijela zgrada iza, 6 spratova, zeleni rubovi
H = 19.0
zidovi(T, z0, 0, H, BIJELO)
ploha_krova(m, T, z0 + H - 0.15, KROV)
for n, L, u, nn, blok, ploha, tacka in strane(T, z0, 5.0):
    korak = 4.2; broj = int((L - 1.2) // korak)
    for f in range(6):
        z = 0.9 + f * 2.95
        for i in range(broj):
            s = (L - broj * korak) / 2 + korak * (i + 0.5)
            ploha(s - 0.85, s + 0.85, z, z + 1.55, ATIKA, 0.03); ploha(s - 0.75, s + 0.75, z + 0.08, z + 1.47, STAKLO, 0.06)
            ploha(s - 0.035, s + 0.035, z + 0.08, z + 1.47, BIJELO, 0.08)
            if f and i % 3 == 1:
                blok(s, z - 0.95, 2.4, 1.0, 0.14, ATIKA); blok(s, z - 0.81, 2.4, 0.08, 0.95, ZELENA, 0.92)
    blok(L / 2, H - 0.1, L + 0.3, 0.3, 0.9, ZELENA)
    if n.y < -0.7:                                                     # zeleno krilo s Bingo znakom
        s0 = L * 0.18
        blok(s0, 0, 9.0, 0.7, H + 3.2, ZELENA)
        for f in range(6): ploha(s0 + 2.0, s0 + 3.6, 0.9 + f * 2.95 + 2.9 * 0, 0.9 + f * 2.95 + 1.5, STAKLO, 0.74)
        zs = 12.6
        blok(s0 - 0.6, zs, 6.2, 0.35, 6.2, ZELENA_T, 0.7)
        blok(s0 - 0.6, zs + 0.25, 5.7, 0.08, 5.7, boja('#17201b'), 1.05)
        c = s0 - 0.6
        for k_, (dz_, dx) in enumerate(((4.9, 0.45), (3.85, 0.05), (2.8, -0.35))):   # tri kose zelene crte
            obje_strane(m, [tacka(c - 1.35 + dx, zs + dz_, 1.16), tacka(c + 1.15 + dx, zs + dz_, 1.16),
                            tacka(c + 1.55 + dx, zs + dz_ + 0.65, 1.16), tacka(c - 0.95 + dx, zs + dz_ + 0.65, 1.16)],
                        ZELENA if k_ != 1 else boja('#e9f2e6'))
        tekst(col, 'Natpis Bingo', 'Bingo', tacka(c, zs + 1.45, 1.17), n, 1.8, 5.0, tuple(BIJELO), 0.9)
        # rešetkasti reklamni okvir na krovu
        for s in (L * 0.6, L * 0.78):
            greda(m, tacka(s, H, -2), tacka(s, H + 4.5, -2), 0.12, LIM)
        for z in (H + 2.0, H + 4.5):
            greda(m, tacka(L * 0.6, z, -2), tacka(L * 0.78, z, -2), 0.1, LIM)

# ---------------------------------------- parking južno od Binga ------------------------------------
PK = [(-761.0, -346.5), (-719.0, -343.5), (-721.5, -294.0), (-764.0, -297.0)]
ocisti(smjer_ccw([B(p) for p in PK]))
pod(PK, ASFALT, 0.12)
pod([(-760.5, -347.0), (-719.5, -344.0), (-719.8, -339.0), (-760.8, -342.0)], BETON, 0.15)   # šetnica uz izloge
for red, (z_, smjer) in enumerate(((-335.0, 1), (-322.0, -1), (-316.6, 1), (-303.5, -1))):
    x = -758.0
    while x < -724:
        zz = z_ + (x + 740) * 0.07
        crta((x, zz - 2.4), (x, zz + 2.4), 0.12, LINIJA, 0.135)
        if rnd.random() < 0.62:
            p = B((x + 1.35, zz)); auto(m, p, 1.5708 + 0.07, zt(p.x, p.y) + 0.14, rnd.choice(AUTA))
        x += 2.7
    crta((x, z_ + (x + 740) * 0.07 - 2.4), (x, z_ + (x + 740) * 0.07 + 2.4), 0.12, LINIJA, 0.135)
for x, z_ in ((-752, -328.5), (-730, -327.0), (-752, -310), (-730, -308.5)): svjetiljka(x, z_, 0.0)
for k_, rgb in enumerate((boja('#22438f'), BIJELO, ZELENA, ZELENA_T)): zastava(B((-757.5 + k_ * 2.2, -339.5)), rgb)
t = B((-723.0, -299.0)); zz = zt(t.x, t.y)                              # trafostanica
m.kutija(t.x, t.y, zz, 3.2, 2.6, 3.4, 0.07, boja('#b9b6ad')); m.kutija(t.x, t.y, zz + 3.4, 3.6, 3.0, 0.25, 0.07, KROV_T)
for dz_ in (0.8, 1.3, 1.8, 2.3):
    m.kutija(t.x, t.y, zz + dz_, 3.26, 2.0, 0.12, 0.07, FUGA)

m.objekat(col, kit.mat_atribut('Dvorana i Bingo · boje', 0.82))
log('dvorana i Bingo')
