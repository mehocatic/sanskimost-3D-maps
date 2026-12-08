# Faza znamenitosti (generator): osnovna škola "Prva sanska škola" u Banjalučkoj ulici.
# Po Google satelitu, OSM tlocrtu (w226962360) i fotografijama: prizemno svijetlozeleno krilo s trakom visokih
# prozora, uvučen ulaz sa zelenim stranama, bijelim vijencem, plavom tablom, stepenicama i rampom; iza njega
# dugo dvospratno bijelo krilo sa zabatom, niži blok na sjeveroistoku i visoki dimnjak kotlovnice; ispred
# asfaltirano dvorište s crnom željeznom ogradom i kapijom, a na livadi betonska igrališta.
# Procjena: visine, raspored prozora na stranama koje se ne vide na snimcima i sitni mobilijar.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Prva sanska škola')              # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Prva sanska škola')
rnd = random.Random(31)
m = kit.Mreza('Prva sanska')

ZELENA = boja('#a5d1b5'); ZELENA_T = boja('#3f9c6a'); BIJELO = boja('#eeede7'); VIJENAC = boja('#e3e6e2')
SOKL = boja('#7e837f'); STAKLO = boja('#46596a'); OKVIR = boja('#f1f1ec'); RUB = boja('#34353b')
KROV = boja('#6d6761'); KROV_S = boja('#8b827a'); RAVNI = boja('#65636a'); BETON = boja('#b5b1a8')
STEPEN = boja('#55575c'); CRNA = boja('#232427'); PLAVA = boja('#1f3f8f'); ZUTA = boja('#f2c81f')
ASFALT = boja('#85868a'); IGRALISTE = boja('#c3beb2'); CRTA = boja('#f2f1ec'); DIMNJAK = boja('#a9a8a3')
DRVO = boja('#8a6243'); NARANDZA = boja('#d8641e')

# pročelje škole: ishodište na jugozapadnom uglu, s uz pročelje prema sjeveroistoku, d van prema dvorištu
P12 = Vector((529.1, -209.8))
U = Vector((0.778, -0.628)); N = Vector((-0.628, -0.778))


def F(s, d):
    return tuple(P12 + U * s + N * d)                        # lokalno (x, z)


def FB(s, d):
    return B(F(s, d))                                        # Blender (x, y)


UB = Vector((U.x, -U.y)); NB = Vector((N.x, -N.y)); ANG = math.atan2(UB.y, UB.x)
Z0 = min(zt(*FB(s, d)) for s, d in ((0, 0), (33.6, 0), (-9, -8), (-9, -56), (8, -56), (40, -20), (40, -6)))


def kutija(s, d, z, sir, dub, vis, rgb):
    """kutija poravnata s pročeljem: sir uz s, dub uz d"""
    p = FB(s, d); m.kutija(p.x, p.y, Z0 + z, sir, dub, vis, ANG, rgb)


def pravougaonik(s0, s1, d0, d1):
    return tlocrt([F(s0, d0), F(s1, d0), F(s1, d1), F(s0, d1)])


def prozor(blok, ploha, c, za, vis, sir, krila=3):
    ploha(c - sir / 2 - 0.1, c + sir / 2 + 0.1, za - 0.1, za + vis + 0.1, OKVIR, 0.03)
    ploha(c - sir / 2, c + sir / 2, za, za + vis, STAKLO, 0.05)
    for i in range(1, krila):
        x = c - sir / 2 + sir * i / krila
        ploha(x - 0.035, x + 0.035, za, za + vis, OKVIR, 0.07)
    blok(c, za - 0.19, sir + 0.25, 0.12, 0.09, OKVIR)


def red_prozora(blok, ploha, L, za, vis, sir, razmak, krila=3, od=0.6, do=None):
    do = L - 0.6 if do is None else do
    br = int((do - od) // razmak)
    for j in range(br):
        c = (od + do) / 2 + (j - (br - 1) / 2) * razmak
        prozor(blok, ploha, c, za, vis, sir, krila)


def dvovodni(s0, s1, d0, d1, z, uspon, sljeme, zabat, prep=0.55, lijevo=None, desno=None):
    """dvovodni krov nad pravougaonikom; sljeme 's' ide uz pročelje, 'd' okomito na njega"""
    z += Z0
    if sljeme == 's':
        sm = (d0 + d1) / 2
        tac = lambda a, b: FB(a, b)
        u0, u1, v0, v1 = s0, s1, d0, d1
    else:
        sm = (s0 + s1) / 2
        tac = lambda a, b: FB(b, a)
        u0, u1, v0, v1 = d0, d1, s0, s1

    def t(a, b, h):
        p = tac(a, b); return (p.x, p.y, h)
    for strana, rgb in ((v0, lijevo or KROV), (v1, desno or KROV_S)):
        van = strana - prep if strana == v0 else strana + prep
        pad = uspon * prep / ((v1 - v0) / 2)
        obje_strane(m, [t(u0 - prep, van, z - pad), t(u1 + prep, van, z - pad), t(u1 + prep, sm, z + uspon),
                        t(u0 - prep, sm, z + uspon)], rgb)
        for kraj in (u0 - prep, u1 + prep):                  # tamni rub krova na zabatima
            greda(m, t(kraj, van, z - pad), t(kraj, sm, z + uspon), 0.22, RUB)
        greda(m, t(u0 - prep, van, z - pad), t(u1 + prep, van, z - pad), 0.2, RUB)
    for kraj in (u0, u1):                                    # zabati
        obje_strane(m, [t(kraj, v0, z), t(kraj, v1, z), t(kraj, sm, z + uspon)], zabat)
    greda(m, t(u0 - prep, sm, z + uspon), t(u1 + prep, sm, z + uspon), 0.28, RUB)


_OKOLO = [pravougaonik(-11, 42, -58, 19.5)]
ocisti_zelenilo(lambda t: unutra(_OKOLO[0], t))

# --- dvorište ----------------------------------------------------------------------------------------
podloga(m, [F(-7, -0.2), F(36, -0.2), F(36, 18.6), F(-7, 18.6)], ASFALT, 0.06, ocisti=False)

# --- prizemno zeleno krilo s ulazom ------------------------------------------------------------------
ULAZ0, ULAZ1, UVUCEN = 9.0, 16.2, 2.2
VIS = 4.1
krilo = tlocrt([F(-0.4, 0), F(33.6, 0), F(33.6, -6.2), F(27.2, -6.2), F(27.2, -20.2), F(7.8, -20.2),
                F(7.8, -8.1), F(-0.4, -8.1)])
for i in range(len(krilo)):
    L, u_, n, blok, ploha, tacka = lice(krilo, m, i, Z0)
    if n.dot(NB) > 0.9:                                      # pročelje: s udubljenjem za ulaz
        p0 = (krilo[i] - FB(0, 0)).dot(UB)                    # s na početku stranice
        smjer = 1.0 if u_.dot(UB) > 0 else -1.0
        a, b = sorted(((ULAZ0 - p0) * smjer, (ULAZ1 - p0) * smjer))
        for s0, s1 in ((0.0, a), (b, L)):
            ploha(s0, s1, -1.2, 0.45, SOKL)
            ploha(s0, s1, 0.45, 3.25, ZELENA)
            ploha(s0 + 0.3, s1 - 0.3, 2.45, 3.05, OKVIR, 0.03)   # traka visokih prozora
            x = s0 + 0.45
            while x + 1.15 < s1 - 0.3:
                ploha(x, x + 1.15, 2.53, 2.97, STAKLO, 0.05); x += 1.35
            blok(s0 + 0.2, 0.4, 0.14, 0.14, 3.0, RUB)            # oluk
    else:
        ploha(0.0, L, -1.2, 0.45, SOKL)
        ploha(0.0, L, 0.45, 3.25, ZELENA)
        if L > 4: red_prozora(blok, ploha, L, 1.0, 1.7, 1.8, 2.7)
    ploha(0.0, L, 3.25, VIS, VIJENAC, 0.12)                   # bijeli vijenac ravnog krova
    blok(L / 2, VIS - 0.08, L + 0.3, 0.28, 0.14, RUB)
ploha_krova(m, krilo, Z0 + VIS - 0.12, RAVNI)

# udubljeni ulaz: bočne zelene strane, zastakljen zid, vrata, pod, stepenice i rampa
POD = 0.6
sr = (ULAZ0 + ULAZ1) / 2
pod = pravougaonik(ULAZ0, ULAZ1, -UVUCEN, 0.0)
ploha_krova(m, pod, Z0 + POD, STEPEN)
ploha_krova(m, pod, Z0 + 3.24, VIJENAC)
for s in (ULAZ0, ULAZ1):
    a, b = FB(s, 0), FB(s, -UVUCEN)
    obje_strane(m, [(a.x, a.y, Z0 - 0.5), (b.x, b.y, Z0 - 0.5), (b.x, b.y, Z0 + 3.25), (a.x, a.y, Z0 + 3.25)], ZELENA_T)
kutija(sr, -UVUCEN - 0.06, 0.0, ULAZ1 - ULAZ0, 0.12, 3.25, ZELENA_T)
zadnji = -UVUCEN + 0.04
kutija(sr, zadnji, POD, 6.0, 0.06, 2.45, OKVIR)
for ds, sir in ((-2.15, 1.5), (2.15, 1.5)):                      # prozori lijevo i desno od vrata
    kutija(sr + ds, zadnji + 0.04, POD + 0.9, sir, 0.04, 1.35, STAKLO)
    kutija(sr + ds, zadnji + 0.07, POD + 0.9, 0.06, 0.03, 1.35, OKVIR)
    kutija(sr + ds, zadnji + 0.07, POD + 1.75, sir, 0.03, 0.06, OKVIR)
for ds in (-0.62, 0.0, 0.62):                                    # staklena vrata
    kutija(sr + ds, zadnji + 0.05, POD + 0.1, 0.54, 0.04, 1.95, STAKLO)
    kutija(sr + ds, zadnji + 0.08, POD + 1.0, 0.54, 0.03, 0.06, OKVIR)
kutija(sr, zadnji + 0.05, POD + 2.12, 2.0, 0.04, 0.3, STAKLO)
for ds in (-1.6, 1.6):                                           # svjetiljke pod stropom
    kutija(sr + ds, -UVUCEN / 2, 3.17, 1.1, 0.16, 0.06, BIJELO)
for i in range(4):                                               # četiri stepenika
    kutija(sr, 0.2 + i * 0.36, -0.4, ULAZ1 - ULAZ0 - 0.2, 0.4, 0.4 + POD - 0.15 * (i + 1) + 0.15, STEPEN)
    kutija(sr, 0.38 + i * 0.36, POD - 0.15 * i - 0.04, ULAZ1 - ULAZ0 - 0.2, 0.05, 0.04, BETON)
# rampa sjeveroistočno od ulaza, sa zidićem i crnim rukohvatom
r0, r1 = ULAZ1 + 0.1, ULAZ1 + 4.6
a, b, c, d_ = FB(r0, 0.05), FB(r1, 0.05), FB(r1, 1.35), FB(r0, 1.35)
obje_strane(m, [(a.x, a.y, Z0 + POD), (b.x, b.y, Z0 + 0.06), (c.x, c.y, Z0 + 0.06), (d_.x, d_.y, Z0 + POD)], BETON)
kutija(ULAZ1 + 0.25, 0.75, -0.3, 0.3, 1.5, 0.3 + POD + 0.35, SOKL)
kutija(ULAZ0 - 0.25, 0.75, -0.3, 0.3, 1.5, 0.3 + POD + 0.35, SOKL)
p, q = FB(r0, 1.35), FB(r1, 1.35)
greda(m, (p.x, p.y, Z0 + POD + 0.9), (q.x, q.y, Z0 + 0.96), 0.07, CRNA)
for t in (0.0, 0.5, 1.0):
    k_ = p.lerp(q, t); h = POD * (1 - t) + 0.06 * t
    greda(m, (k_.x, k_.y, Z0 + h - 0.05), (k_.x, k_.y, Z0 + h + 0.9), 0.07, CRNA)
# plava tabla s imenom na vijencu iznad ulaza
kutija(sr, 0.16, 3.26, 5.2, 0.08, 0.82, PLAVA)
for i in range(14):                                              # grb: zlatni prsten
    ug = math.tau * i / 14
    kutija(sr + 2.15 + 0.25 * math.cos(ug), 0.21, 3.67 + 0.25 * math.sin(ug) - 0.035, 0.08, 0.04, 0.07, ZUTA)
t_ = FB(sr - 0.4, 0.23)
tekst(col, 'Prva sanska · tabla', 'OSNOVNA ŠKOLA\n„PRVA SANSKA ŠKOLA“', (t_.x, t_.y, Z0 + 3.67), NB, 0.34, 4.1, boja('#f3f3ee'))
# betonske žardinjere uz pročelje
for s in (22.5, 25.5, 28.5, 31.5):
    kutija(s, 0.9, 0.0, 0.8, 0.55, 0.45, BETON)
    kutija(s, 0.9, 0.45, 0.62, 0.4, 0.2, boja('#4f7a3c'))

# --- dugo dvospratno bijelo krilo (zabat prema dvorištu) ---------------------------------------------
H = 6.8
dugo = pravougaonik(-9.3, 7.8, -56.2, -8.1)
for i in range(len(dugo)):
    L, u_, n, blok, ploha, tacka = lice(dugo, m, i, Z0)
    ploha(0.0, L, -1.2, 0.5, SOKL)
    ploha(0.0, L, 0.5, H, BIJELO)
    if L > 30:
        for za in (1.2, 4.3): red_prozora(blok, ploha, L, za, 1.6, 2.1, 3.1, od=1.0, do=L - 1.0)
    else:
        if n.dot(NB) > 0.9:
            prozor(blok, ploha, L / 2, 4.5, 1.5, 2.4, 3)
            red_prozora(blok, ploha, L, 1.1, 1.7, 1.8, 3.2, od=1.0, do=8.0)
        else:
            for za in (1.2, 4.3): red_prozora(blok, ploha, L, za, 1.6, 1.8, 3.6, od=1.5, do=L - 1.5)
dvovodni(-9.3, 7.8, -56.2, -8.1, H, 2.7, 'd', BIJELO)

# --- sjeveroistočni blok sa sljemenom uz pročelje ----------------------------------------------------
H2 = 5.8
blok_si = pravougaonik(27.2, 40.0, -20.4, -6.2)
for i in range(len(blok_si)):
    L, u_, n, blok, ploha, tacka = lice(blok_si, m, i, Z0)
    ploha(0.0, L, -1.2, 0.5, SOKL)
    ploha(0.0, L, 0.5, H2, BIJELO)
    ploha(0.0, L, 0.5, 1.1, ZELENA, 0.02)
    if n.dot(-UB) > 0.9:
        red_prozora(blok, ploha, L, 4.5, 0.9, 1.5, 2.8)
    else:
        for za in (1.5, 3.9): red_prozora(blok, ploha, L, za, 1.4, 1.7, 3.0)
dvovodni(27.2, 40.0, -20.4, -6.2, H2, 2.0, 's', BIJELO, lijevo=KROV_S, desno=KROV)

# --- kotlovnica, dimnjak i bijela nadstrešnica pozadi ------------------------------------------------
kot = pravougaonik(15.5, 22.2, -29.9, -20.2)
for i in range(len(kot)):
    L, u_, n, blok, ploha, tacka = lice(kot, m, i, Z0)
    ploha(0.0, L, -1.2, 3.6, BIJELO)
    if L > 7: red_prozora(blok, ploha, L, 1.5, 1.0, 1.3, 2.8)
    blok(L / 2, 3.55, L + 0.2, 0.2, 0.15, RUB)
ploha_krova(m, kot, Z0 + 3.62, RAVNI)
kutija(16.2, -26.3, 0.0, 1.5, 1.5, 17.5, DIMNJAK)
kutija(16.2, -26.3, 17.5, 1.8, 1.8, 0.35, SOKL)
for z in (6.0, 11.5): kutija(16.2, -26.3, z, 1.6, 1.6, 0.18, SOKL)
for s, d in ((22.6, -20.6), (26.8, -20.6), (22.6, -24.2), (26.8, -24.2)):
    kutija(s, d, 0.0, 0.16, 0.16, 2.9, SOKL)
kutija(24.7, -22.4, 2.9, 4.8, 4.2, 0.16, BIJELO)

# --- ograda s kapijom, tabla, zastava ----------------------------------------------------------------
OGR = 18.6


def zeljezna(s0, s1, d=OGR):
    ograda(m, [F(s0, d), F(s1, d)], 1.55, CRNA, 2.5, (0.12, 0.92), 0.07)
    br = int((s1 - s0) / 0.22)
    for i in range(1, br):
        p = FB(s0 + (s1 - s0) * i / br, d); z = zt(p.x, p.y)
        greda(m, (p.x, p.y, z + 0.15), (p.x, p.y, z + 1.55), 0.035, CRNA)


zeljezna(-7.0, 10.0)
zeljezna(16.0, 36.0)
for s, ds in ((10.0, 0.5), (16.0, -0.5)):                        # krila kapije otvorena prema dvorištu
    kraj = (s + ds, OGR - 2.8)
    ograda(m, [F(s, OGR), F(*kraj)], 1.55, CRNA, 1.4, (0.12, 0.55, 0.92), 0.06)
    p = FB(s, OGR); greda(m, (p.x, p.y, zt(p.x, p.y)), (p.x, p.y, zt(p.x, p.y) + 3.6), 0.14, CRNA)
# plava EU tabla desno od kapije (zvjezdice u krugu, bez teksta)
p = FB(8.0, OGR + 0.35); z = zt(p.x, p.y)
for ds in (-0.7, 0.7):
    q = FB(8.0 + ds, OGR + 0.35); greda(m, (q.x, q.y, z), (q.x, q.y, z + 1.5), 0.09, CRNA)
m.kutija(p.x, p.y, z + 1.45, 2.0, 0.1, 1.7, ANG, PLAVA)
for i in range(12):
    ug = math.tau * i / 12
    q = FB(8.0 + 0.55 * math.cos(ug), OGR + 0.42)
    m.kutija(q.x, q.y, z + 2.3 + 0.55 * math.sin(ug) - 0.07, 0.14, 0.04, 0.14, ANG, ZUTA)
# jarbol sa zastavom Bosne i Hercegovine
p = FB(17.2, OGR - 0.8); z = zt(p.x, p.y)
greda(m, (p.x, p.y, z), (p.x, p.y, z + 6.0), 0.12, boja('#9b9da1'))
a, b = Vector((p.x, p.y)), Vector((p.x, p.y)) + UB * 1.5
obje_strane(m, [(a.x, a.y, z + 5.0), (b.x, b.y, z + 5.0), (b.x, b.y, z + 5.9), (a.x, a.y, z + 5.9)], PLAVA)
c = a.lerp(b, 0.75); e = a.lerp(b, 0.28)
for van in (0.01, -0.01):
    o_ = NB * van
    obje_strane(m, [(c.x + o_.x, c.y + o_.y, z + 5.9), (e.x + o_.x, e.y + o_.y, z + 5.9),
                    (c.x + o_.x, c.y + o_.y, z + 5.05)], ZUTA)

# --- automobili parkirani okomito uz prilaznu ulicu -------------------------------------------------
KRAJ = Vector((523.0, -238.0)); ULICA = Vector((-0.61, -0.79)); BOK = Vector((-0.79, 0.61))
podloga(m, [tuple(KRAJ + ULICA * a + BOK * b) for a, b in ((4, 3.0), (40, 3.0), (40, 8.2), (4, 8.2))], ASFALT, 0.07)
smjer = Vector((BOK.x, -BOK.y))
for i in range(12):
    if i in (4, 9): continue
    p = B(tuple(KRAJ + ULICA * (5.6 + i * 2.95) + BOK * 5.6))
    auto(m, p, math.atan2(smjer.y, smjer.x), zt(p.x, p.y) + 0.08, rnd.choice(AUTA))

# --- betonska igrališta na livadi, staza do njih i klupa ---------------------------------------------


def igraliste(ugl, golovi):
    """betonska ploča s bijelim crtama; ugl su četiri ugla (x, z), kraći rub prvi"""
    P = podloga(m, ugl, IGRALISTE, 0.09)
    a, b, c, e = [Vector(p) for p in ugl]
    s0, s1 = (a + b) / 2, (c + e) / 2
    if (c - b).length < (b - a).length:                          # osa uz dužu stranu
        s0, s1 = (b + c) / 2, (e + a) / 2
    os_ = (s1 - s0).normalized(); bok = Vector((-os_.y, os_.x))
    duz = (s1 - s0).length; sir = min((b - a).length, (c - b).length)
    sred = (s0 + s1) / 2

    def crta(p, q):
        br = max(1, int((q - p).length / 2.0))
        for i in range(br):
            r, t = B(p.lerp(q, i / br)), B(p.lerp(q, (i + 1) / br))
            greda(m, (r.x, r.y, zt(r.x, r.y) + 0.12), (t.x, t.y, zt(t.x, t.y) + 0.12), 0.12, CRTA)
    w = os_ * (duz / 2 - 0.8); h = bok * (sir / 2 - 0.8)
    for p, q in ((sred - w - h, sred + w - h), (sred + w - h, sred + w + h), (sred + w + h, sred - w + h),
                 (sred - w + h, sred - w - h), (sred - h, sred + h)):
        crta(p, q)
    krug = [sred + os_ * (1.9 * math.cos(math.tau * i / 16)) + bok * (1.9 * math.sin(math.tau * i / 16)) for i in range(17)]
    for p, q in zip(krug, krug[1:]): crta(p, q)
    for strana in (-1, 1):
        g = B(sred + os_ * strana * (duz / 2 - 1.0)); z = zt(g.x, g.y)
        bb = B(bok)
        if golovi:
            for ds in (-1.5, 1.5):
                q = g + bb * ds; greda(m, (q.x, q.y, z), (q.x, q.y, z + 2.0), 0.12, CRTA)
            l, r = g + bb * -1.5, g + bb * 1.5
            greda(m, (l.x, l.y, z + 2.0), (r.x, r.y, z + 2.0), 0.12, CRTA)
        else:
            ob = B(os_) * strana
            greda(m, (g.x, g.y, z), (g.x, g.y, z + 3.2), 0.16, CRNA)
            f = g - ob * 0.3
            m.kutija(f.x, f.y, z + 2.8, 1.8, 0.08, 1.05, math.atan2(bb.y, bb.x), CRTA)
            f = g - ob * 0.65
            m.kutija(f.x, f.y, z + 2.95, 0.45, 0.45, 0.06, 0.0, NARANDZA)


igraliste([(597, -228), (609, -238), (635, -208), (623, -198)], True)
igraliste([(578, -250), (588, -259), (605, -241), (594, -231)], False)
podloga(m, [(595, -257), (602, -263), (613, -250), (607, -244)], IGRALISTE, 0.09)
staza = [(566.0, -232.0), (572.0, -236.5), (581.0, -238.0), (588.0, -241.0)]
for a, b in zip(staza, staza[1:]):
    d_ = Vector((b[0] - a[0], b[1] - a[1])).normalized(); o_ = Vector((-d_.y, d_.x)) * 1.0
    podloga(m, [tuple(Vector(a) + o_), tuple(Vector(b) + o_), tuple(Vector(b) - o_), tuple(Vector(a) - o_)], BETON, 0.1)
for x, z in ((577.0, -212.0), (574.0, -240.0)):                  # klupe na travi
    p = B((x, z)); h = zt(p.x, p.y)
    m.kutija(p.x, p.y, h + 0.42, 1.8, 0.45, 0.08, ANG, DRVO)
    for ds in (-0.7, 0.7):
        q = p + UB * ds; m.kutija(q.x, q.y, h, 0.1, 0.4, 0.42, ANG, CRNA)
for p, vel in (((559.5, -234.5), 1.0), (F(37.5, 4.0), 0.85), (F(-5.0, 15.5), 0.9)):
    drvo(col, p, vel, rnd)

m.objekat(col, kit.mat_atribut('Prva sanska', 0.75))
log('Prva sanska škola: krila, ulaz, dvorište i igrališta')
