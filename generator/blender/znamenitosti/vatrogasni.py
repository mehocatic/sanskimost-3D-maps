# Faza znamenitosti (generator): Vatrogasni dom Sanski Most (Prijedorska 54, ulaz s 17. VKB), po Street Viewu
# (aug. 2024) i satelitu: jednospratne garaže s četiri siva rolo-vrata (ružičasto-bež fasada, natpis VATROGASNI DOM,
# ravan krov sa strehom), uz njih viši ružičasti dio s prozorima, iza njih krilo, a istočno kvadratni betonski
# toranj za sušenje crijeva (otvorene platforme i vanjsko stepenište). Ispred je makadamsko dvorište, crvena
# ograda (mreža na crvenim stubovima) sa šrafom i znakom zabrane parkiranja, crveno vatrogasno vozilo, stub.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

# ponovno pokretanje na već izgrađenoj sceni: ukloni ranije napravljeno
for _c in [c_ for c_ in D.collections if c_.name == 'Vatrogasni dom']:
    for _ob in list(_c.objects): D.objects.remove(_ob, do_unlink=True)
    D.collections.remove(_c)

K = k['vatrogasni']; col = kolekcija('Vatrogasni dom')
FASADA = boja('#e4b9a2'); ROZA = boja('#e9c2b7'); BIJELO = boja('#efede6'); SOKL = boja('#b3ada2')
VRATA = boja('#9b9ea3'); STAKLO = boja('#4d5d6b'); KROV = boja('#8d9093'); BETON = boja('#cfcbc0'); BETON2 = boja('#bdb9ae')
TAMNO = boja('#34363a'); CRVENA = boja('#c4201c'); MAKADAM = boja('#847d70'); ASFALT = boja('#5a5c60')
SIVA = boja('#8c8f92')
m = kit.Mreza('Vatrogasni dom · zgrade')

# --- zgrade s ravnim krovom --------------------------------------------------------------------------
def terenski_z(P): return min(zt(p.x, p.y) for p in P)

def zgrada(P, H, rgb, prozori=(), sirina_prozora=1.2, razmak=2.7, z0=None, sokl=0.4):
    """kutija nad tlocrtom P (ccw) s ravnim krovom i strehom; prozori su parovi (donja, gornja) visina"""
    z0 = terenski_z(P) if z0 is None else z0
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        ploha(0, L, -0.8, H, rgb); ploha(0, L, -0.8, sokl, SOKL, 0.03)
        br = int(L / razmak)
        for j in range(br):
            s = L * (j + 0.5) / br
            for za, zb in prozori:
                ploha(s - sirina_prozora / 2 - 0.08, s + sirina_prozora / 2 + 0.08, za - 0.08, zb + 0.08, BIJELO, 0.04)
                ploha(s - sirina_prozora / 2, s + sirina_prozora / 2, za, zb, STAKLO, 0.07)
        blok(L / 2, H - 0.18, L + 1.0, 0.55, 0.22, SIVA, 0.0)
    ploha_krova(m, P, z0 + H + 0.02, KROV)
    return z0

TH = -0.0801                                                              # zgrada je zaokrenuta ~4,6° od osa
ex = Vector((math.cos(TH), math.sin(TH))); ey = Vector((-math.sin(TH), math.cos(TH)))
A0 = B((-589.9, -72.9))
def F(a, b): return A0 + ey * a + ex * b                                  # a: sjeverno uz zapadno pročelje, b: istočno

# garaže: dvije garaže, četiri rolo-vrata na zapadnom pročelju
G, LG, DG = 5.0, 16.2, 14.0
PG = [F(0, 0), F(0, DG), F(LG, DG), F(LG, 0)]
z0 = terenski_z(PG); zg = z0
L, u, n, blok, ploha, tacka = lice(PG, m, 3, z0)
for i in range(4):
    L, u, n, blok, ploha, tacka = lice(PG, m, i, z0)
    ploha(0, L, -0.8, G, FASADA); ploha(0, L, -0.8, 0.45, SOKL, 0.03)
    blok(L / 2, G - 0.2, L + 1.0, 0.6, 0.24, SIVA)                         # streha
    if i == 3:
        pitch = 3.8
        for j in range(4):
            s = 2.4 + pitch * j
            ploha(s - 1.82, s + 1.82, 0.0, 3.55, BIJELO, 0.05)
            ploha(s - 1.68, s + 1.68, 0.05, 3.45, VRATA, 0.09)
            z = 0.3
            while z < 3.4: blok(s, z, 3.36, 0.03, 0.05, TAMNO, 0.09); z += 0.33
        blok(8.1, 3.55, 0.35, 0.03, 0.2, BIJELO, 0.05)
        blok(L / 2, 3.62, L - 0.4, 0.08, 1.2, FASADA, 0.0)
        tekst(col, 'Vatrogasni · natpis', 'VATROGASNI  DOM', tacka(L / 2, 4.28, 0.2), n, 0.5, L - 3.0, boja('#7d1a16'))
    elif i == 0:
        for j in range(3):
            s = L * (j + 0.5) / 3
            ploha(s - 1.2, s + 1.2, 2.4, 3.5, STAKLO, 0.06)
ploha_krova(m, PG, z0 + G + 0.02, KROV)

# viši ružičasti dio iznad sjevernog dijela garaža, uvučen od pročelja, s nizom prozora
PR = [F(4.2, 3.2), F(4.2, 12.6), F(14.6, 12.6), F(14.6, 3.2)]
zgrada(PR, 7.8, ROZA, prozori=((5.35, 6.85),), sirina_prozora=1.1, razmak=2.6, z0=z0, sokl=0.3)

# krilo iza garaža i istočno krilo (OSM), niži ružičasti dio s prozorima
PK1 = tlocrt(K['krilo'])
zgrada(PK1, 5.4, ROZA, prozori=((1.1, 2.4), (3.3, 4.5)), sirina_prozora=1.3, razmak=3.0)
PK2 = smjer_ccw([B(p) for p in K['istok']])
zgrada(PK2, 5.4, ROZA, prozori=((1.1, 2.4), (3.3, 4.5)), sirina_prozora=1.3, razmak=3.0)

# ulazni dio između garaža i krila (tu je ulaz u dom): zapadno pročelje s dvokrilnim staklenim vratima i nadstrešnicom
PU = smjer_ccw([B(p) for p in K['ulaz']])
zU = terenski_z(PU); HU = 4.4
for i in range(4):
    L, u, n, blok, ploha, tacka = lice(PU, m, i, zU)
    ploha(0, L, -0.8, HU, ROZA); ploha(0, L, -0.8, 0.45, SOKL, 0.03); blok(L / 2, HU - 0.18, L + 1.0, 0.55, 0.22, SIVA)
    if (PU[(i + 1) % 4] - PU[i]).normalized().dot(Vector((0, -1))) > 0.9:       # zapadna stranica (smjer jug)
        s = L / 2
        ploha(s - 1.25, s + 1.25, 0.0, 2.5, BIJELO, 0.05); ploha(s - 1.12, s - 0.03, 0.05, 2.4, STAKLO, 0.09); ploha(s + 0.03, s + 1.12, 0.05, 2.4, STAKLO, 0.09)
        ploha(s - 1.12, s + 1.12, 1.0, 1.06, BIJELO, 0.1)
        blok(s, 0.0, 3.0, 1.1, 0.12, BETON, 0.0); blok(s, 0.12, 2.6, 0.7, 0.12, BETON2, 0.0)   # stepenice
        tekst(col, 'Vatrogasni · ulaz', 'ULAZ', tacka(s, 3.4, 0.06), n, 0.3, 2.0, boja('#7d1a16'))
    else:
        for j in range(int(L / 2.8)):
            s = L * (j + 0.5) / int(L / 2.8); ploha(s - 0.6, s + 0.6, 1.2, 2.5, STAKLO, 0.07)
ploha_krova(m, PU, zU + HU + 0.02, KROV)

# --- toranj za sušenje crijeva -----------------------------------------------------------------------
C = B(K['toranj']); zT = zt(C.x, C.y)
def tk(u, v, za, su, sv, h, rgb):
    p = C + ex * u + ey * v; m.kutija(p.x, p.y, zT + za, su, sv, h, TH, rgb)
HT, R = K['toranj_visina'], 2.7                                           # visina, pola širine jezgre
nivoi = [3.8 * (i + 1) for i in range(5)]
for su_, sv_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)): tk(su_ * (R - 0.3), sv_ * (R - 0.3), -0.8, 0.6, 0.6, HT + 0.8, BETON)
tk(R - 0.1, 0, -0.8, 0.2, 2 * R, HT + 0.8 - 0.4, BETON2)                  # puni istočni zid
tk(0, R - 0.1, -0.8, 2 * R, 0.2, HT + 0.8 - 0.4, BETON2)                  # puni sjeverni zid
for za in nivoi:
    tk(0, 0, za - 0.25, 2 * R + 0.3, 2 * R + 0.3, 0.25, BETON)             # platforma
    tk(-R + 0.07, 0, za, 0.14, 2 * R, 1.05, BETON)                         # parapet prema stepenicama (zapad)
    tk(0, -R + 0.07, za, 2 * R, 0.14, 1.05, BETON)                         # parapet prema jugu
    for d in (-1.6, -0.6, 0.6, 1.6): tk(-R + 0.07, d, za + 1.05, 0.05, 0.05, 0.25, TAMNO)
tk(0, 0, HT, 2 * R + 1.2, 2 * R + 1.2, 0.4, KROV)                          # krovna ploča sa strehom
tk(0, 0, HT + 0.4, 2 * R + 0.8, 2 * R + 0.8, 0.18, SIVA)
# vanjsko stepenište uz zapadnu stranu: kraci naizmjenično, odmorišta na krajevima
SX = -R - 1.35                                                             # osa stepeništa (u)
nivoi_s = [0.0] + nivoi
for j in range(5):
    za, zb = nivoi_s[j], nivoi_s[j + 1]; smjer = 1 if j % 2 == 0 else -1
    korak = 12
    for t in range(korak):
        v = smjer * (-R + 0.6 + t * 0.4)
        tk(SX, v, za + (zb - za) * (t + 1) / (korak + 1), 1.15, 0.42, 0.1, TAMNO)
    tk(SX, smjer * (R - 0.05), zb - 0.25, 1.5, 1.3, 0.25, BETON)
    # rukohvat uz vanjsku stranu kraka
    for t in range(0, korak, 3):
        v = smjer * (-R + 0.6 + t * 0.4); tk(SX - 0.55, v, za + (zb - za) * (t + 1) / (korak + 1), 0.05, 0.05, 1.0, TAMNO)
    a_ = Vector((SX - 0.55, smjer * (-R + 0.6))); b_ = Vector((SX - 0.55, smjer * (-R + 0.6 + 11 * 0.4)))
    pa = C + ex * a_.x + ey * a_.y; pb = C + ex * b_.x + ey * b_.y
    greda(m, (pa.x, pa.y, zT + za + 1.15), (pb.x, pb.y, zT + zb + 0.85), 0.05, TAMNO)
tk(SX, 0, 0.0, 1.5, 2 * R, 0.25, BETON2)

# --- dvorište, vozilo, ograda sa šrafom, stub, drva -------------------------------------------------
D_ = [B(p) for p in K['dvoriste']]
ploha_po_terenu(m, D_, lambda p: zt(p.x, p.y) + 0.1, MAKADAM, 1.6)
for n_, (x, z_, kut) in enumerate(K['vozila']):
    p = B((x, z_)); h = zt(p.x, p.y) + 0.12; u = Vector((math.cos(kut), math.sin(kut)))
    m.kutija(p.x, p.y, h + 0.6, 6.4, 2.4, 0.5, kut, TAMNO)
    q = p - u * 1.0; m.kutija(q.x, q.y, h + 1.1, 4.2, 2.45, 1.7, kut, CRVENA)
    m.kutija(q.x, q.y, h + 1.55, 4.24, 2.49, 0.16, kut, BIJELO)
    q = p + u * 2.25; m.kutija(q.x, q.y, h + 1.1, 1.9, 2.4, 1.0, kut, CRVENA)
    m.kutija(q.x, q.y, h + 2.1, 1.8, 2.34, 0.75, kut, STAKLO); m.kutija(q.x, q.y, h + 2.85, 1.9, 2.4, 0.15, kut, CRVENA)
    rotacija(col, q, kut, h + 3.0, 0.5, trepce=n_ == 0)
    rotacija(col, p - u * 2.95, kut, h + 2.85, 0.8, trepce=n_ == 0)
    for du in (-2.2, -0.7, 2.2):
        r = p + u * du; m.kutija(r.x, r.y, h, 1.0, 2.55, 0.95, kut, boja('#1d1d1f'))
    for dv in (-0.45, 0.45):
        r = p - u * 1.0 + Vector((-u.y, u.x)) * dv; m.kutija(r.x, r.y, h + 2.9, 4.4, 0.1, 0.1, kut, boja('#d9dadc'))

# crvena ograda: crveni stubovi, mreža, dva kraka s procjepom za ulaz (šraf)
MREZA = boja('#8f9499')
for seg in K['ograda']:
    for a, b in zip(seg, seg[1:]):
        a, b = B(a), B(b); L_ = (b - a).length; br = max(1, round(L_ / 2.5)); u = (b - a).normalized(); ang = math.atan2(u.y, u.x)
        for i in range(br + 1):
            p = a.lerp(b, i / br); zz = zt(p.x, p.y)
            m.kutija(p.x, p.y, zz, 0.1, 0.1, 1.75, 0, CRVENA)
            if i == br: break
            q = a.lerp(b, (i + 1) / br); c = (p + q) / 2; zc = min(zz, zt(q.x, q.y))
            for hh in (0.1, 1.55): m.kutija(c.x, c.y, zc + hh, (q - p).length, 0.05, 0.05, ang, CRVENA)
            for t_ in range(1, int((q - p).length / 0.22)):                # mreža: tanke žice
                w = p + (q - p) * (t_ * 0.22 / (q - p).length); m.kutija(w.x, w.y, zc + 0.1, 0.015, 0.015, 1.5, 0, MREZA)
            for hh in (0.5, 0.95, 1.3): m.kutija(c.x, c.y, zc + hh, (q - p).length, 0.012, 0.012, ang, MREZA)
a, b = B(K['rampa'][0]), B(K['rampa'][1]); u = (b - a).normalized(); LR = (b - a).length; ang = math.atan2(u.y, u.x)
h = zt(a.x, a.y)
m.kutija(a.x, a.y, h, 0.35, 0.35, 1.1, ang, boja('#8e9196'))                 # kutija šrafa
br = int(LR / 0.5)
for j in range(br):
    p = a + u * (0.3 + (LR - 0.3) * (j + 0.5) / br)
    m.kutija(p.x, p.y, h + 0.95, (LR - 0.3) / br + 0.02, 0.09, 0.09, ang, CRVENA if j % 2 else BIJELO)
zn = B(K['znak'])                                                          # znak zabrane parkiranja (plavi, crveno)
hz = zt(zn.x, zn.y)
m.kutija(zn.x, zn.y, hz, 0.06, 0.06, 2.1, 0, boja('#8e9196'))
m.kutija(zn.x - 0.06, zn.y, hz + 1.4, 0.03, 0.62, 0.62, 0, boja('#2457b5'))
m.kutija(zn.x - 0.08, zn.y, hz + 1.44, 0.02, 0.54, 0.1, 0, CRVENA)
pole = B(K['stub']); hp = zt(pole.x, pole.y)
m.kutija(pole.x, pole.y, hp, 0.28, 0.28, 9.0, 0, boja('#9a9a94')); m.kutija(pole.x, pole.y, hp + 8.3, 1.6, 0.08, 0.08, 0, boja('#6b6b66'))
# živica između dvorišta doma i susjednog parkinga s parkiranim autima
ZIVICA = [boja('#3f7a34'), boja('#468536'), boja('#386f30')]
a, b = B(K['ziva_ograda'][0]), B(K['ziva_ograda'][1]); u = (b - a).normalized(); ang = math.atan2(u.y, u.x); n_ = int((b - a).length / 0.9)
for i in range(n_):
    p = a + u * ((i + 0.5) * (b - a).length / n_); zz = zt(p.x, p.y); hh = 1.15 + 0.12 * ((i * 7) % 3)
    m.kutija(p.x, p.y, zz, (b - a).length / n_ + 0.05, 0.85, hh, ang, ZIVICA[i % 3])
    m.kutija(p.x, p.y, zz + hh, (b - a).length / n_ - 0.15, 0.7, 0.12, ang, ZIVICA[(i + 1) % 3])
# hrpa drva i drvarnica (uz južno krilo), po satelitu
for g_, (dx, dz) in enumerate(K['drva']):
    p = B((dx, dz)); hd = zt(p.x, p.y)
    m.kutija(p.x, p.y, hd, 3.2, 1.3, 1.4, 0, boja('#7a5a3a'))
    for r_ in range(4): m.kutija(p.x, p.y - 0.66, hd + 0.2 + r_ * 0.34, 3.2, 0.02, 0.1, 0, boja('#a07a50'))

# parking južno od doma (satelit) i prilaz s ulice bez trotoara preko dvorišta
PK = smjer_ccw([B(p) for p in ((-625.3, -70.0), (-590.5, -72.0), (-590.5, -62.0), (-603.0, -61.5), (-626.2, -64.0))])
ocisti_zelenilo(lambda t: unutra(PK, t) or unutra(D_, t))
ploha_po_terenu(m, PK, lambda p: zt(p.x, p.y) + 0.1, boja('#77797c'), 1.6)
for j in range(9):
    x = -619.0 + j * 3.0
    a_, b_ = B((x - 1.5, -69.6)), B((x - 1.5, -64.8))
    v_ = Vector((0.06, 0.0))
    m.poly([(q.x, q.y, zt(q.x, q.y) + 0.14) for q in (a_ - v_, b_ - v_, b_ + v_, a_ + v_)][::-1], boja('#e8e6df'))
    if j % 4 != 2:
        q = B((x, -67.1)); auto(m, q, math.pi / 2, zt(q.x, q.y) + 0.1, AUTA[(j * 5 + 2) % len(AUTA)])
import bmesh
for ime_ in ('Trotoari',):
    ob_ = D.objects.get(ime_)
    if ob_:
        bm = bmesh.new(); bm.from_mesh(ob_.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if unutra(D_, f.calc_center_median().xy) or unutra(PK, f.calc_center_median().xy)], context='FACES')
        bm.to_mesh(ob_.data); bm.free()

m.objekat(col, kit.mat_atribut('Vatrogasni dom · boje', 0.7))
log('Vatrogasni dom: garaže, krilo, toranj, ograda i %d vozilo' % len(K['vozila']))
