# Faza znamenitosti (generator): OŠ "Hasan Kikić" i žuto-bijeli Hram svetih apostola Petra i Pavla uz
# nju (Ključka), po Google satelitu i Street Viewu (avgust 2024).
# - škola: bijela zgrada s velikim prozorima na 3 etaže, tamni krov sa solarnim panelima, ulaz s
#   Ključke popločanom stazom između živica
# - igralište iza škole (OSM pitch) s linijama i golovima, travnati voćnjak do njega (stabla su u
#   konfiguraciji dodana_stabla)
# - crkva: krem zidovi sa žutim okvirima, krstasta osnova, osmougaoni tambur s kupolom, visoki
#   zvonik s južne strane pročelja, sivi limeni krovovi, travnjak i crna ograda
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Škola Hasan Kikić i hram')
rnd = random.Random(23)
m = kit.Mreza('Škola i hram')

STAKLO = boja('#4d6072'); BIJELO = boja('#ecebe4'); ZID = boja('#e6e4dc'); SOKL = boja('#9d9a92')
KROV = boja('#565a60'); PANEL = boja('#232b3e'); CRVENA = boja('#b4492f'); TAMNO = boja('#2c2c2e')
KREM = boja('#f0ead6'); ZUTA = boja('#e3bd4f'); LIM = boja('#747a80'); LIM_T = boja('#5d636a'); ZLATO = boja('#d9a93a')
ASFALT = boja('#77797c'); CRTA = boja('#e8e6df'); TERAKOTA = boja('#a56a55'); PLOCNIK = boja('#a4766a')
ZIVICA = boja('#3f6b2f'); TRAVA = boja('#77a44f'); OGRADA = boja('#26272a')

def strane(P, z0, najmanje=2.0):
    for i in range(len(P)):
        r = lice(P, m, i, z0)
        if r[0] >= najmanje: yield (normala(P, i),) + r

def pod(pts, rgb, dz, korak=1.5):
    P = smjer_ccw([B(p) for p in pts])
    ploha_po_terenu(m, P, lambda p: zt(p.x, p.y) + dz, rgb, korak)
    return P

def linija(a, b, rgb, dz, sir=0.14):
    a, b = Vector(a), Vector(b); d = b - a
    if d.length < 0.05: return
    n = Vector((-d.y, d.x)).normalized() * sir / 2; k_ = max(1, int(d.length / 1.5))
    for i in range(k_):
        p, q = a + d * (i / k_), a + d * ((i + 1) / k_)
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p - n, q - n, q + n, p + n)], rgb)

# ================================================ škola =============================================
S = tlocrt('w959151513')
z0 = min(zt(p.x, p.y) for p in S); H = 10.2
for i in range(len(S)):
    L, u, n, blok, ploha, tacka = lice(S, m, i, z0)
    ploha(0, L, 0, 0.9, SOKL); ploha(0, L, 0.9, H, ZID)
for n, L, u, nn, blok, ploha, tacka in strane(S, z0, 3.5):
    korak = 3.5; broj = int((L - 0.6) // korak)
    for f in range(3):
        z = 1.35 + f * 3.0
        for i in range(broj):
            s = (L - broj * korak) / 2 + korak * (i + 0.5)
            ploha(s - 1.3, s + 1.3, z - 0.08, z + 1.83, BIJELO, 0.04)
            ploha(s - 1.2, s + 1.2, z, z + 1.75, STAKLO, 0.07)
            for k_ in (-0.4, 0.4): ploha(s + k_ - 0.035, s + k_ + 0.035, z, z + 1.75, BIJELO, 0.09)
            ploha(s - 1.2, s + 1.2, z + 1.2, z + 1.27, BIJELO, 0.09)
        ploha(0, L, 0.9 + f * 3.0, 1.02 + f * 3.0, boja('#d3d0c6'), 0.05)
    blok(L / 2, H - 0.1, L + 0.5, 0.35, 0.45, boja('#cfccc3'))
ploha_krova(m, uvuci(S, -0.1), z0 + H + 0.32, KROV)
for k_ in range(9):                                                   # solarni paneli na dugom krilu
    a = B((97.0 + k_ * 5.6, 349.5 - k_ * 2.38))
    for d_ in (-1.9, 1.9):
        m.kutija(a.x + d_ * 0.39, a.y - d_ * 0.92, z0 + H + 0.45, 4.6, 2.3, 0.12, 0.40, PANEL)
# ulaz s Ključke (zapadno krilo): crvena nadstrešnica, vrata, staza između živica
ulaz = B((86.6, 357.2)); smjer = Vector((-0.92, -0.39)); ang = math.atan2(smjer.y, smjer.x)
zu = zt(ulaz.x, ulaz.y)
p = ulaz + smjer * 1.2
m.kutija(p.x, p.y, zu + 3.3, 2.6, 5.0, 0.35, ang, CRVENA)
for s in (-2.2, 2.2):
    q = p + Vector((-smjer.y, smjer.x)) * s + smjer * 1.0
    greda(m, (q.x, q.y, zu), (q.x, q.y, zu + 3.3), 0.16, BIJELO)
q = ulaz + smjer * 0.12; m.kutija(q.x, q.y, zu + 0.1, 0.12, 3.0, 2.8, ang, STAKLO)
natpis_p = ulaz + smjer * 2.55
tekst(col, 'Natpis OŠ Hasan Kikić', 'OŠ HASAN KIKIĆ', (natpis_p.x, natpis_p.y, zu + 3.5), smjer, 0.34, 4.6, tuple(BIJELO), 0.2)
kraj = ulaz + smjer * 17.0
okomito = Vector((-smjer.y, smjer.x))
ploha_po_terenu(m, smjer_ccw([ulaz + okomito * 2.2, ulaz - okomito * 2.2, kraj - okomito * 2.2, kraj + okomito * 2.2]),
                lambda t: zt(t.x, t.y) + 0.12, PLOCNIK, 1.2)
for s in (-2.7, 2.7):
    k_ = 2.0
    while k_ < 15.0:
        q = ulaz + smjer * k_ + okomito * s
        m.kutija(q.x, q.y, zt(q.x, q.y), 1.5, 0.7, 0.9, ang, ZIVICA)
        k_ += 1.5

# igralište: asfalt, crvena sredina, linije, golovi
IG = [(148.24, 363.37), (114.54, 377.65), (106.83, 359.47), (140.53, 345.18)]
pod(IG, ASFALT, 0.1)
c4 = [B(p) for p in IG]; sred = sum(c4, Vector((0, 0))) / 4
du = ((c4[0] - c4[1]) + (c4[3] - c4[2])) / 2; dv = ((c4[1] - c4[2]) + (c4[0] - c4[3])) / 2
u = du.normalized(); v = dv.normalized(); pu = du.length / 2 - 1.2; pv = dv.length / 2 - 1.2
def T(a, b): return sred + u * a + v * b
ploha_po_terenu(m, smjer_ccw([T(-pu, -pv), T(pu, -pv), T(pu, pv), T(-pu, pv)]), lambda t: zt(t.x, t.y) + 0.12, TERAKOTA, 1.5)
rub = [T(-pu, -pv), T(pu, -pv), T(pu, pv), T(-pu, pv)]
for i in range(4): linija(rub[i], rub[(i + 1) % 4], CRTA, 0.135)
linija(T(0, -pv), T(0, pv), CRTA, 0.135)
for k_ in range(24):
    a0, a1 = k_ * math.pi / 12, (k_ + 1) * math.pi / 12
    linija(T(math.cos(a0) * 3, math.sin(a0) * 3), T(math.cos(a1) * 3, math.sin(a1) * 3), CRTA, 0.135)
for s in (-1, 1):
    for k_ in range(12):
        a0, a1 = -math.pi / 2 + k_ * math.pi / 12, -math.pi / 2 + (k_ + 1) * math.pi / 12
        linija(T(s * (pu - math.cos(a0) * 6), math.sin(a0) * 6), T(s * (pu - math.cos(a1) * 6), math.sin(a1) * 6), CRTA, 0.135)
    a, b = T(s * pu, -1.5), T(s * pu, 1.5)
    za, zb = zt(a.x, a.y), zt(b.x, b.y)
    greda(m, (a.x, a.y, za), (a.x, a.y, za + 2.0), 0.12, CRTA); greda(m, (b.x, b.y, zb), (b.x, b.y, zb + 2.0), 0.12, CRTA)
    greda(m, (a.x, a.y, za + 2.0), (b.x, b.y, zb + 2.0), 0.12, CRTA)
    for q, zq in ((a, za), (b, zb)):
        r = q + u * s * 0.9; greda(m, (q.x, q.y, zq + 2.0), (r.x, r.y, zt(r.x, r.y)), 0.07, LIM)
ocisti_zelenilo(lambda q: unutra(smjer_ccw([B(p) for p in IG]), q))

# voćnjak: tamnija zemlja ispod redova (stabla dolaze iz dodana_stabla)
VOC = [(188.13, 406.43), (181.94, 377.41), (149.7, 391.03), (133.11, 397.72), (143.2, 421.2)]
pod(VOC, boja('#86a857'), 0.06, 2.0)
vp = [B(p) for p in VOC]
for i in range(len(vp)):                                              # drvena ograda oko voćnjaka
    a, b = vp[i], vp[(i + 1) % len(vp)]; k_ = max(1, int((b - a).length / 2.5))
    for j in range(k_):
        p, q = a.lerp(b, j / k_), a.lerp(b, (j + 1) / k_)
        zp, zq = zt(p.x, p.y), zt(q.x, q.y)
        greda(m, (p.x, p.y, zp), (p.x, p.y, zp + 1.1), 0.12, boja('#7a5a3c'))
        greda(m, (p.x, p.y, zp + 0.9), (q.x, q.y, zq + 0.9), 0.08, boja('#8b6a48'))

# ================================================ crkva =============================================
C = B((72.4, 319.0))
u = Vector((22.7, 7.8)).normalized()                                   # od pročelja (zapad) prema oltaru (istok)
v = Vector((-u.y, u.x))                                                # prema sjeveru
ang = math.atan2(u.y, u.x)
def W(a, b, z=None):
    p = C + u * a + v * b
    return (p.x, p.y) if z is None else (p.x, p.y, z)
zc = min(zt(*W(a, b)) for a in (-11, 11) for b in (-4, 4))

def krov2(a0, a1, b0, b1, z, uspon, uzduzno=True):
    """krov na dvije vode nad pravougaonikom u osama crkve, sa zabatima"""
    if uzduzno:
        bm_ = (b0 + b1) / 2
        for b in (b0, b1):
            bb = b + (0.35 if b == b1 else -0.35)
            obje_strane(m, [W(a0 - 0.3, bb, z - 0.1), W(a1 + 0.3, bb, z - 0.1), W(a1 + 0.3, bm_, z + uspon), W(a0 - 0.3, bm_, z + uspon)], LIM)
        for a in (a0, a1):
            obje_strane(m, [W(a, b0, z), W(a, b1, z), W(a, bm_, z + uspon - 0.1)], KREM)
            greda(m, W(a, b0, z), W(a, bm_, z + uspon), 0.22, ZUTA); greda(m, W(a, b1, z), W(a, bm_, z + uspon), 0.22, ZUTA)
    else:
        am = (a0 + a1) / 2
        for a in (a0, a1):
            aa = a + (0.35 if a == a1 else -0.35)
            obje_strane(m, [W(aa, b0 - 0.3, z - 0.1), W(aa, b1 + 0.3, z - 0.1), W(am, b1 + 0.3, z + uspon), W(am, b0 - 0.3, z + uspon)], LIM)
        for b in (b0, b1):
            obje_strane(m, [W(a0, b, z), W(a1, b, z), W(am, b, z + uspon - 0.1)], KREM)
            greda(m, W(a0, b, z), W(am, b, z + uspon), 0.22, ZUTA); greda(m, W(a1, b, z), W(am, b, z + uspon), 0.22, ZUTA)

def lucni(p, t, n, sir, vis, z, rgb_okvir=ZUTA):
    """lučni prozor na zidu: sredina dna p (x, y), smjer zida t, normala n"""
    def oblik(s, h, van):
        r = s / 2; pts = [(-r, 0), (r, 0), (r, h - r)]
        pts += [(r * math.cos(k_ * math.pi / 8), h - r + r * math.sin(k_ * math.pi / 8)) for k_ in range(1, 8)]
        pts += [(-r, h - r)]
        return [(p[0] + t.x * a + n.x * van, p[1] + t.y * a + n.y * van, z + b) for a, b in pts]
    obje_strane(m, oblik(sir + 0.34, vis + 0.17, 0.05), rgb_okvir)
    obje_strane(m, oblik(sir, vis, 0.09), STAKLO)

def tijelo(a0, a1, b0, b1, h):
    P = smjer_ccw([Vector(W(a, b)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
    for i in range(4):
        L, t, n, blok, ploha, tacka = lice(P, m, i, zc)
        ploha(0, L, 0, 0.8, SOKL, 0.02); ploha(0, L, 0.8, h, KREM)
        ploha(0, L, h - 0.35, h, ZUTA, 0.06)
        for s in (0.18, L - 0.18): blok(s, 0.8, 0.36, 0.1, h - 1.1, ZUTA)
        broj = max(1, int((L - 1.2) // 3.2))
        for k_ in range(broj):
            s = (L - broj * 3.2) / 2 + 3.2 * (k_ + 0.5) if L > 4.4 else L / 2
            q = tacka(s, 0)
            lucni(q, t, n, 1.0, 3.4, zc + 1.9)

tijelo(-11, 11, -4.1, 4.1, 7.2); krov2(-11, 11, -4.1, 4.1, zc + 7.2, 2.6)
tijelo(-2.8, 4.2, -6.4, 6.4, 6.8); krov2(-2.8, 4.2, -6.4, 6.4, zc + 6.8, 2.4, uzduzno=False)
# apsida na istoku
for k_ in range(8):
    a0, a1 = -math.pi / 2 + k_ * math.pi / 8, -math.pi / 2 + (k_ + 1) * math.pi / 8
    p0, p1 = (11 + math.cos(a0) * 3.0, math.sin(a0) * 3.0), (11 + math.cos(a1) * 3.0, math.sin(a1) * 3.0)
    m.poly([W(*p0, zc), W(*p1, zc), W(*p1, zc + 5.6), W(*p0, zc + 5.6)], KREM)
    obje_strane(m, [W(*p0, zc + 5.6), W(*p1, zc + 5.6), W(11, 0, zc + 7.0)], LIM)
# tambur s kupolom
def osmougao(c, r): return [(c[0] + r * math.cos((k_ + 0.5) * math.pi / 4 + ang), c[1] + r * math.sin((k_ + 0.5) * math.pi / 4 + ang)) for k_ in range(8)]
T8 = [Vector(p) for p in osmougao(W(0.7, 0), 3.3)]
for i in range(8):
    L, t, n, blok, ploha, tacka = lice(T8, m, i, zc)
    ploha(0, L, 7.4, 12.6, KREM); ploha(0, L, 12.3, 12.7, ZUTA, 0.12); ploha(0, L, 9.2, 9.45, ZUTA, 0.07)
    blok(0.0, 7.4, 0.3, 0.12, 5.2, ZUTA)
    q = tacka(L / 2, 0); lucni(q, t, n, 0.75, 2.4, zc + 9.7)
sredina = W(0.7, 0)
pojasevi = [(3.55, 12.7), (3.0, 13.7), (2.1, 14.6), (1.0, 15.2), (0.15, 15.45)]
for (r0, h0), (r1, h1) in zip(pojasevi, pojasevi[1:]):
    A = osmougao(sredina, r0); Bb = osmougao(sredina, r1)
    for i in range(8):
        j = (i + 1) % 8
        obje_strane(m, [(*A[i], zc + h0), (*A[j], zc + h0), (*Bb[j], zc + h1), (*Bb[i], zc + h1)], LIM if i % 2 else LIM_T)
def krst(p, z, vis):
    greda(m, (p[0], p[1], z), (p[0], p[1], z + vis), 0.14, ZLATO)
    greda(m, (p[0] - v.x * vis * 0.25, p[1] - v.y * vis * 0.25, z + vis * 0.7), (p[0] + v.x * vis * 0.25, p[1] + v.y * vis * 0.25, z + vis * 0.7), 0.14, ZLATO)
krst(sredina, zc + 15.4, 1.6)
# zvonik uz južni ugao pročelja
Z = smjer_ccw([Vector(W(a, b)) for a, b in ((-11.3, -8.6), (-7.1, -8.6), (-7.1, -4.4), (-11.3, -4.4))])
for i in range(4):
    L, t, n, blok, ploha, tacka = lice(Z, m, i, zc)
    ploha(0, L, 0, 17.2, KREM)
    for z_ in (6.4, 11.2, 16.9): blok(L / 2, z_, L + 0.4, 0.2, 0.35, ZUTA)
    for s in (0.15, L - 0.15): blok(s, 0.0, 0.3, 0.09, 16.9, ZUTA)
    lucni(tacka(L / 2, 0), t, n, 1.1, 3.0, zc + 2.2)
    # okrugli prozor
    c_ = tacka(L / 2, 8.8, 0.07); r = 0.8
    for rr, rgb, van in ((0.98, ZUTA, 0.0), (0.72, STAKLO, 0.04)):
        obje_strane(m, [(c_[0] + t.x * math.cos(k_ * math.pi / 8) * rr + n.x * van, c_[1] + t.y * math.cos(k_ * math.pi / 8) * rr + n.y * van,
                         c_[2] + math.sin(k_ * math.pi / 8) * rr) for k_ in range(16)], rgb)
    for s in (L / 2 - 0.9, L / 2 + 0.9): lucni(tacka(s, 0), t, n, 0.85, 3.2, zc + 12.3)
vrh = W(-9.2, -6.5)
cet = [(p.x + (p.x - vrh[0]) * 0.12, p.y + (p.y - vrh[1]) * 0.12, zc + 17.25) for p in Z]
for i in range(4): obje_strane(m, [cet[i], cet[(i + 1) % 4], (*vrh, zc + 21.6)], LIM if i % 2 else LIM_T)
ploha_krova(m, Z, zc + 17.2, LIM)
krst(vrh, zc + 21.4, 1.5)
# ulaz na zapadnom pročelju: lučni portal s nadstrešnicom i stepenicama
pz = W(-11.0, 0)
lucni(pz, v, -u, 2.0, 3.6, zc + 0.5)
for s in (-1, 1):
    obje_strane(m, [W(-12.6, s * 1.9, zc + 4.2), W(-11.0, s * 1.9, zc + 4.2), W(-11.0, 0, zc + 5.2), W(-12.6, 0, zc + 5.2)], CRVENA)
    greda(m, W(-12.4, s * 1.7, zc), W(-12.4, s * 1.7, zc + 4.2), 0.22, KREM)
for k_ in range(3):
    q = W(-11.5 - k_ * 0.4, 0); m.kutija(q[0], q[1], zc, 0.45, 4.2, 0.5 - k_ * 0.16, ang, SOKL)
lucni(W(-11.0, 0), v, -u, 1.8, 2.0, zc + 5.4)
# travnjak, staza i crna ograda
PL = [(54.5, 312.5), (88.5, 302.0), (90.0, 311.0), (91.5, 322.5), (62.5, 332.5)]
pod([(54.8, 318.5), (61.3, 316.6), (62.9, 321.8), (56.4, 323.8)], boja('#bfb9ad'), 0.13)
pl = [B(p) for p in PL]
for i in range(len(pl)):
    a, b = pl[i], pl[(i + 1) % len(pl)]; k_ = max(1, int((b - a).length / 1.4))
    for j in range(k_):
        p, q = a.lerp(b, j / k_), a.lerp(b, (j + 1) / k_)
        zp, zq = zt(p.x, p.y), zt(q.x, q.y)
        greda(m, (p.x, p.y, zp), (p.x, p.y, zp + 1.25), 0.1, OGRADA)
        greda(m, (p.x, p.y, zp + 1.05), (q.x, q.y, zq + 1.05), 0.07, OGRADA)
        greda(m, (p.x, p.y, zp + 0.25), (q.x, q.y, zq + 0.25), 0.07, OGRADA)
j_ = B((57.5, 326.0)); zj = zt(j_.x, j_.y)
greda(m, (j_.x, j_.y, zj), (j_.x, j_.y, zj + 7.0), 0.1, BIJELO)
for k_, rgb in enumerate((boja('#b8332e'), boja('#24488f'), BIJELO)):
    obje_strane(m, [(j_.x, j_.y, zj + 6.9 - k_ * 0.35), (j_.x + 1.4, j_.y, zj + 6.9 - k_ * 0.35), (j_.x + 1.4, j_.y, zj + 6.55 - k_ * 0.35), (j_.x, j_.y, zj + 6.55 - k_ * 0.35)], rgb)
ocisti_zelenilo(lambda q: unutra(smjer_ccw([B(p) for p in PL]), q))

m.objekat(col, kit.mat_atribut('Škola i hram · boje', 0.8))
log('škola Hasan Kikić i hram')
