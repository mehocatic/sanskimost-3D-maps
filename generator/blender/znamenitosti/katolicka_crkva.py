# Faza znamenitosti (generator): katolička crkva Uznesenja Blažene Djevice Marije u Banjalučkoj,
# po Google satelitu i fotografijama posjetilaca (2019–2022).
# - zidovi od žute fasadne opeke sa svijetlim pilastrima, lučni prozori, brod pod crvenim crijepom
# - zvonik na sredini pročelja (prema Banjalučkoj) s tamnim šiljatim krovom i križem
# - ulazni trijem na dva stuba, poligonalna apsida, otvorena betonska lođa na sjeveroistočnoj strani
# - travnjak, staza do ulaza i drvena ograda uz cestu
import bpy, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Katolička crkva')
m = kit.Mreza('Katolička crkva')

OPEKA = boja('#cda566'); SVIJETLO = boja('#d8d2c2'); SOKL = boja('#8f877a'); CRIJEP = boja('#a2483a')
CRIJEP_T = boja('#8c3d32'); LIM = boja('#454b57'); LIM_T = boja('#383d48'); STAKLO = boja('#3f4a59')
BIJELO = boja('#f1efe8'); BETON = boja('#aaa69c'); DRVO = boja('#8a6f52'); STAZA = boja('#b9b4aa'); KRIZ = boja('#55585e')

F = B((461.6, -253.8))                                   # sredina pročelja (uz cestu)
u = (B((475.6, -234.6)) - F).normalized()                # od pročelja prema apsidi
v = Vector((-u.y, u.x))
if v.x < 0: v = -v                                       # v prema sjeveroistoku (lođa)
ang = math.atan2(u.y, u.x)
def W(a, b, z=None):
    p = F + u * a + v * b
    return (p.x, p.y) if z is None else (p.x, p.y, z)
z0 = min(zt(*W(a, b)) for a in (0, 11, 22) for b in (-6, 6))
def P4(a0, a1, b0, b1):
    return smjer_ccw([Vector(W(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])

def lucni(p, t, n, sir, vis, z, okvir_rgb=SVIJETLO, staklo=STAKLO):
    """lučni prozor: sredina dna p, smjer zida t, normala n"""
    def oblik(s, h, van):
        r = s / 2; pts = [(-r, 0), (r, 0), (r, h - r)]
        pts += [(r * math.cos(i * math.pi / 8), h - r + r * math.sin(i * math.pi / 8)) for i in range(1, 8)]
        pts += [(-r, h - r)]
        return [(p[0] + t.x * a + n.x * van, p[1] + t.y * a + n.y * van, z + c) for a, c in pts]
    obje_strane(m, oblik(sir + 0.3, vis + 0.15, 0.05), okvir_rgb)
    obje_strane(m, oblik(sir, vis, 0.09), staklo)

def kriz(p, z, vis, t, deb=0.14, rgb=KRIZ):
    greda(m, (p[0], p[1], z), (p[0], p[1], z + vis), deb, rgb)
    d = t * vis * 0.28
    greda(m, (p[0] - d.x, p[1] - d.y, z + vis * 0.68), (p[0] + d.x, p[1] + d.y, z + vis * 0.68), deb, rgb)

# ---------------------------------------- brod -----------------------------------------------------
DUZ, POLA, STREHA, USPON = 21.0, 6.2, 6.6, 4.6
N = P4(0, DUZ, -POLA, POLA)
for i in range(4):
    L, t, n, blok, ploha, tacka = lice(N, m, i, z0)
    ploha(0, L, 0, 0.7, SOKL, 0.02); ploha(0, L, 0.7, STREHA, OPEKA)
    ploha(0, L, STREHA - 0.3, STREHA, SVIJETLO, 0.06)
    if abs(n.dot(v)) > 0.9:                              # bočni zidovi: pilastri i lučni prozori
        polja = 5
        for j in range(polja + 1): blok(0.2 + (L - 0.4) * j / polja, 0.0, 0.42, 0.16, STREHA, SVIJETLO)
        for j in range(polja):
            s = 0.2 + (L - 0.4) * (j + 0.5) / polja
            lucni(tacka(s, 0), t, n, 1.15, 2.9, z0 + 2.1)
    else:
        for s in (0.2, L - 0.2): blok(s, 0.0, 0.42, 0.16, STREHA, SVIJETLO)
# krov na dvije vode sa zabatima
for s in (-1, 1):
    obje_strane(m, [W(-0.35, s * (POLA + 0.45), z0 + STREHA - 0.15), W(DUZ + 0.35, s * (POLA + 0.45), z0 + STREHA - 0.15),
                    W(DUZ + 0.35, 0, z0 + STREHA + USPON), W(-0.35, 0, z0 + STREHA + USPON)], CRIJEP if s > 0 else CRIJEP_T)
for a in (0.0, DUZ):
    obje_strane(m, [W(a, -POLA, z0 + STREHA), W(a, POLA, z0 + STREHA), W(a, 0, z0 + STREHA + USPON - 0.12)], OPEKA)
    for s in (-1, 1): greda(m, W(a, s * (POLA + 0.2), z0 + STREHA), W(a, 0, z0 + STREHA + USPON + 0.05), 0.24, SVIJETLO)
greda(m, W(-0.35, 0, z0 + STREHA + USPON), W(DUZ + 0.35, 0, z0 + STREHA + USPON), 0.2, CRIJEP_T)
kriz(W(DUZ, 0), z0 + STREHA + USPON, 1.1, v, 0.1)
# bočni prozori na pročelju, lijevo i desno od zvonika, i mali križevi iznad njih
for s in (-4.2, 4.2):
    lucni(W(0, s), v, -u, 0.95, 2.3, z0 + 1.9)
    p = W(-0.14, s); kriz(p, z0 + 5.0, 1.0, v, 0.12, BIJELO)

# ---------------------------------------- zvonik ---------------------------------------------------
TA0, TA1, TP, TV = -1.6, 2.6, 2.1, 19.6
T = P4(TA0, TA1, -TP, TP)
for i in range(4):
    L, t, n, blok, ploha, tacka = lice(T, m, i, z0)
    ploha(0, L, 0, 0.7, SOKL, 0.02); ploha(0, L, 0.7, TV, OPEKA)
    for s in (0.18, L - 0.18): blok(s, 0.0, 0.36, 0.1, TV, SVIJETLO)
    for h in (STREHA - 0.2, 11.4, 15.2, TV - 0.3): blok(L / 2, h, L + 0.3, 0.18, 0.3, SVIJETLO)
    if n.dot(u) < 0.9:                                   # istočna strana je u krovu broda
        lucni(tacka(L / 2, 0), t, n, 0.85, 2.2, z0 + 12.1)
        for s in (L / 2 - 0.55, L / 2 + 0.55): lucni(tacka(s, 0), t, n, 0.75, 2.5, z0 + 16.0, SVIJETLO, boja('#2a2f38'))
    # mali zabat u dnu šiljka
    obje_strane(m, [tacka(0, TV, 0.06), tacka(L, TV, 0.06), tacka(L / 2, TV + 1.7, 0.06)], OPEKA)
    greda(m, tacka(0, TV, 0.1), tacka(L / 2, TV + 1.75, 0.1), 0.2, SVIJETLO)
    greda(m, tacka(L, TV, 0.1), tacka(L / 2, TV + 1.75, 0.1), 0.2, SVIJETLO)
vrh = W((TA0 + TA1) / 2, 0)
ugl = [(p.x + (p.x - vrh[0]) * 0.08, p.y + (p.y - vrh[1]) * 0.08, z0 + TV + 0.35) for p in T]
for i in range(4): obje_strane(m, [ugl[i], ugl[(i + 1) % 4], (*vrh, z0 + TV + 6.8)], LIM if i % 2 else LIM_T)
ploha_krova(m, T, z0 + TV, LIM_T)
kriz(vrh, z0 + TV + 6.6, 1.7, v, 0.14)
# veliki lučni prozor s bijelim križem na pročelju zvonika
pp = W(TA0, 0)
lucni(pp, v, -u, 2.1, 3.2, z0 + 6.9)
q = W(TA0 - 0.16, 0)
greda(m, (q[0], q[1], z0 + 7.5), (q[0], q[1], z0 + 9.6), 0.34, BIJELO)
greda(m, (q[0] - v.x * 0.8, q[1] - v.y * 0.8, z0 + 8.7), (q[0] + v.x * 0.8, q[1] + v.y * 0.8, z0 + 8.7), 0.34, BIJELO)
# portal i trijem na dva stuba
lucni(W(TA0, 0), v, -u, 1.9, 3.1, z0 + 0.35, SVIJETLO, boja('#5a3d28'))
for s in (-1.75, 1.75):
    p = W(TA0 - 1.7, s); m.kutija(p[0], p[1], z0, 0.34, 0.34, 3.55, ang, BIJELO)
p = W(TA0 - 0.95, 0); m.kutija(p[0], p[1], z0 + 3.55, 2.1, 4.1, 0.35, ang, BIJELO)
for s in (-1, 1):
    obje_strane(m, [W(TA0 - 2.1, s * 2.15, z0 + 3.9), W(TA0, s * 2.15, z0 + 3.9), W(TA0, 0, z0 + 4.8), W(TA0 - 2.1, 0, z0 + 4.8)], CRIJEP)
obje_strane(m, [W(TA0 - 2.05, -2.1, z0 + 3.9), W(TA0 - 2.05, 2.1, z0 + 3.9), W(TA0 - 2.05, 0, z0 + 4.75)], SVIJETLO)
for i in range(3):
    p = W(TA0 - 2.1 - i * 0.35, 0); m.kutija(p[0], p[1], z0, 0.4, 4.4 + i * 0.5, 0.36 - i * 0.12, ang, SOKL)

# ---------------------------------------- apsida ---------------------------------------------------
AR, AH = 4.4, 5.4
tacke = [(DUZ + 3.4 * math.sin(i * math.pi / 5), -AR * math.cos(i * math.pi / 5)) for i in range(6)]
AP = smjer_ccw([Vector(W(a, b)) for a, b in tacke])
for i in range(len(AP)):
    L, t, n, blok, ploha, tacka = lice(AP, m, i, z0)
    if n.dot(u) < -0.5: continue                        # stranica unutar broda
    ploha(0, L, 0, 0.7, SOKL, 0.02); ploha(0, L, 0.7, AH, OPEKA); ploha(0, L, AH - 0.28, AH, SVIJETLO, 0.06)
    if L > 1.6: lucni(tacka(L / 2, 0), t, n, 0.9, 2.2, z0 + 2.0)
    obje_strane(m, [tacka(-0.15, AH - 0.1, 0.35), tacka(L + 0.15, AH - 0.1, 0.35), W(DUZ, 0, z0 + AH + 2.6)], CRIJEP if i % 2 else CRIJEP_T)

# ---------------------------------------- lođa na sjeveroistoku -------------------------------------
LA0, LA1, LB0, LB1 = 13.2, 20.8, POLA, POLA + 4.6
for a in (LA0 + 0.2, (LA0 + LA1) / 2, LA1 - 0.2):
    p = W(a, LB1 - 0.2); m.kutija(p[0], p[1], z0, 0.38, 0.38, 3.5, ang, BETON)
for a0, a1, b0, b1 in ((LA0, LA1, LB1 - 0.3, LB1), (LA0, LA0 + 0.3, LB0, LB1), (LA1 - 0.3, LA1, LB0, LB1)):
    p = W((a0 + a1) / 2, (b0 + b1) / 2); m.kutija(p[0], p[1], z0, a1 - a0, b1 - b0, 1.25, ang, OPEKA)
p = W((LA0 + LA1) / 2, (LB0 + LB1) / 2); m.kutija(p[0], p[1], z0 + 3.5, LA1 - LA0 + 0.3, LB1 - LB0 + 0.3, 0.55, ang, BETON)
m.kutija(p[0], p[1], z0, LA1 - LA0, LB1 - LB0, 0.2, ang, STAZA)
p = W((LA0 + LA1) / 2, LB0 + 1.2); m.kutija(p[0], p[1], z0 + 0.2, 2.2, 0.9, 0.95, ang, BIJELO)

# ---------------------------------------- dvorište ---------------------------------------------------
ograda = [B(p) for p in ((433.0, -240.0), (486.0, -280.0))]
parcela = [B(p) for p in ((433, -240), (486, -280), (519, -240), (527, -229), (510, -215), (472, -187), (465, -195), (457, -205))]
jz = (B((433, -240)), B((457, -205)))                    # uz jugozapadnu i južnu među ostaje red drveća
def od_duzi(q, a, b):
    t = max(0.0, min(1.0, (q - a).dot(b - a) / (b - a).length_squared)); return (q - a.lerp(b, t)).length
def smeta(q):                                            # na satelitu je oko crkve otvoren travnjak
    return unutra(parcela, q) and od_duzi(q, *jz) > 5.0 and od_duzi(q, B((457, -205)), B((510, -215))) > 9.0
ocisti_zelenilo(smeta)
staza = smjer_ccw([Vector(W(a, b)) for a, b in ((-8.2, -1.3), (TA0 - 2.8, -1.3), (TA0 - 2.8, 1.3), (-8.2, 1.3))])
ploha_po_terenu(m, staza, lambda p: zt(p.x, p.y) + 0.09, STAZA, 1.2)
# opsega staze oko crkve
for a0, a1, b0, b1 in ((-1.0, 25.5, -POLA - 1.3, -POLA - 0.2), (-1.0, 12.8, POLA + 0.2, POLA + 1.3)):
    ploha_po_terenu(m, P4(a0, a1, b0, b1), lambda p: zt(p.x, p.y) + 0.08, STAZA, 1.5)
a, b = ograda; d = b - a; L = d.length; t = d / L; kapija = (F - a).dot(t)
s = 0.0
while s < L:
    if abs(s - kapija) > 2.0:
        p = a + t * s; zz = zt(p.x, p.y)
        greda(m, (p.x, p.y, zz), (p.x, p.y, zz + 1.05), 0.09, DRVO)
        if int(s / 0.45) % 6 == 0: m.kutija(p.x, p.y, zz, 0.3, 0.3, 1.25, math.atan2(t.y, t.x), SVIJETLO)
        q = a + t * min(L, s + 0.45); zq = zt(q.x, q.y)
        if abs(s + 0.45 - kapija) > 2.0:
            for h in (0.35, 0.85): greda(m, (p.x, p.y, zz + h), (q.x, q.y, zq + h), 0.06, DRVO)
    s += 0.45

m.objekat(col, kit.mat_atribut('Katolička crkva · boje', 0.8))
log('katolička crkva: gotovo, tlo %.2f' % z0)
