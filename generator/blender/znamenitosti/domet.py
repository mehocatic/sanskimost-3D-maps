# Faza znamenitosti (generator): stambene zgrade naselja "Domet" (Jezernice) iza trgovine Robot, po Google
# Street Viewu i satelitu. Svako dulje pročelje je niz polja iz uzorka:
#   W prozori · S stubište s ulazom · L lođa u boji s ravnim balkonom · O zaobljeni balkon
#   D drvom zastakljena lođa · G prozori nad garažom
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from krovovi import krov_nad
from zajedno import log

col = kolekcija('Naselje Domet'); m = kit.Mreza('Domet zgrade')
rnd = random.Random(1983)
KAT = 2.85
BIJELO = boja('#ece9e2'); STAKLO = boja('#45525d'); TAMNO = boja('#3a3436'); SOKL = boja('#9a928a')
ROLETA = [boja(h) for h in ('#d9d6cf', '#8a6a55', '#b9b4ab')]

def prozor(ploha, s, sir, za, zb, okvir):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, za - 0.09, zb + 0.09, okvir, 0.05)
    ploha(s - sir / 2, s + sir / 2, za, zb, STAKLO, 0.07)
    ploha(s - 0.03, s + 0.03, za, zb, okvir, 0.09)
    if rnd.random() < 0.35:
        ploha(s - sir / 2, s + sir / 2, zb - (zb - za) * rnd.uniform(0.3, 1.0), zb, ROLETA[rnd.randrange(3)], 0.1)

def zaobljen(F, s, sir, z, dub, ploca, ograda_, puna):
    """balkon polukružnog tlocrta: ploča i puni parapet ili tanke šipke s rukohvatom"""
    L, u, n, blok, ploha, tacka = F
    luk_ = [(s - sir / 2 * math.cos(i * math.pi / 8), dub * math.sin(i * math.pi / 8)) for i in range(9)]
    m.poly([tacka(a, z - 0.02, v) for a, v in luk_], ploca)
    m.poly([tacka(a, z + 0.14, v) for a, v in luk_][::-1], ploca)
    for (a, v), (b, w) in zip(luk_, luk_[1:]):
        obje_strane(m, [tacka(a, z - 0.04, v), tacka(b, z - 0.04, w), tacka(b, z + 0.16, w), tacka(a, z + 0.16, v)], ploca)
        if puna:
            obje_strane(m, [tacka(a, z + 0.16, v), tacka(b, z + 0.16, w), tacka(b, z + 1.05, w), tacka(a, z + 1.05, v)], ograda_)
        else:
            greda(m, tacka(a, z + 1.05, v), tacka(b, z + 1.05, w), 0.09, ograda_)
            for t in (0.0, 0.5):
                c, d = a + (b - a) * t, v + (w - v) * t
                greda(m, tacka(c, z + 0.1, d), tacka(c, z + 1.05, d), 0.05, ograda_)

def ravan(F, s, sir, z, dub, ploca, ograda_, puna):
    """ravni balkon s punim parapetom ili metalnom ogradom"""
    L, u, n, blok, ploha, tacka = F
    blok(s, z - 0.04, sir, dub, 0.16, ploca, 0.0)
    if puna:
        blok(s, z + 0.12, sir, 0.12, 0.95, ograda_, dub - 0.12)
        for k_ in (-1, 1): blok(s + k_ * (sir / 2 - 0.06), z + 0.12, 0.12, dub - 0.12, 0.95, ograda_, 0.0)
        return
    br = max(2, int(sir / 0.28))
    for j in range(br + 1): blok(s - sir / 2 + sir * j / br, z + 0.1, 0.05, 0.05, 0.9, ograda_, dub - 0.07)
    blok(s, z + 1.0, sir, 0.1, 0.08, ograda_, dub - 0.1)
    for k_ in (-1, 1): blok(s + k_ * (sir / 2 - 0.04), z + 1.0, 0.08, dub, 0.08, ograda_, 0.0)

def polje(F, vrsta, s, sir, etaze, st):
    L, u, n, blok, ploha, tacka = F
    ok = st.get('okvir', BIJELO)
    if vrsta in ('L', 'D'): ploha(s - sir / 2 + 0.15, s + sir / 2 - 0.15, 0.4, etaze * KAT + 0.3, st['akcent'], 0.02)
    if vrsta == 'S':
        ploha(s - 1.0, s + 1.0, 0.0, etaze * KAT + 0.4, st.get('stubiste', st['akcent']), 0.025)
        for f in range(1, etaze): prozor(ploha, s, 0.9, f * KAT + 0.2, f * KAT + 1.5, ok)
        ploha(s - 0.8, s + 0.8, 0.1, 2.4, ok, 0.06); ploha(s - 0.68, s + 0.68, 0.1, 2.3, STAKLO, 0.09)
        ploha(s - 0.03, s + 0.03, 0.1, 2.3, ok, 0.11)
        blok(s, 2.55, 2.4, 1.1, 0.14, st.get('nadstresnica', st['akcent']), 0.0)
        return
    for f in range(etaze):
        z = f * KAT + 0.4
        if vrsta == 'W':
            if sir > 4.2:
                for d in (-sir * 0.22, sir * 0.22): prozor(ploha, s + d, 1.25, z + 0.85, z + 2.25, ok)
            else:
                prozor(ploha, s, min(1.6, sir - 1.2), z + 0.85, z + 2.25, ok)
        elif vrsta == 'G':
            if f == 0:                                                     # garažna rolo-vrata
                ploha(s - 1.5, s + 1.5, 0.0, 2.35, boja('#e6e5e0'), 0.06)
                for j in range(1, 8): ploha(s - 1.5, s + 1.5, j * 0.29, j * 0.29 + 0.025, boja('#bcbbb6'), 0.08)
            else:
                prozor(ploha, s, min(2.2, sir - 1.0), z + 0.85, z + 2.25, ok)
        elif f == 0:
            prozor(ploha, s - sir * 0.16, 0.8, z + 1.0, z + 2.0, ok)
        elif vrsta == 'L':
            prozor(ploha, s, min(2.0, sir - 1.2), z + 0.15, z + 2.25, ok)
            boje = st['balkoni']
            ravan(F, s, sir - 0.5, z, 1.0, st.get('ploca', BIJELO), boje[(f + int(s)) % len(boje)], st['puna'])
        elif vrsta == 'O':
            prozor(ploha, s, min(2.0, sir - 1.2), z + 0.15, z + 2.25, ok)
            boje = st['balkoni']
            zaobljen(F, s, sir - 0.6, z, 1.15, st.get('ploca', BIJELO), boje[f % len(boje)], st['puna'])
        elif vrsta == 'D':
            drvo_ = boja('#7a452e')
            blok(s, z + 0.05, sir - 0.6, 0.55, 0.85, drvo_, 0.0)
            blok(s, z + 0.9, sir - 0.7, 0.5, 1.45, STAKLO, 0.0)
            br = 4
            for j in range(br + 1): blok(s - (sir - 0.7) / 2 + (sir - 0.7) * j / br, z + 0.9, 0.09, 0.06, 1.45, drvo_, 0.48)
            blok(s, z + 2.35, sir - 0.6, 0.6, 0.12, drvo_, 0.0)

def zabat_kraj(F, etaze, st):
    """bočna (kraća) stranica: puni zid s jednim nizom malih prozora"""
    L, u, n, blok, ploha, tacka = F
    for f in range(etaze):
        prozor(ploha, L * 0.5, 0.8, f * KAT + 1.4, f * KAT + 2.5, st.get('okvir', BIJELO))

def zgrada(osm, etaze, st, uzorak, drugi=None):
    """zidovi i polja; uzorak ide na pročelje čija normala najbolje prati 'prema', drugi na suprotno"""
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P); H = etaze * KAT + 0.5
    prema = Vector(st['prema']).normalized()
    ocisti_zelenilo(lambda t: unutra(uvuci(P, -3.0), t))
    for i in range(len(P)):
        F = lice(P, m, i, z0); L, u, n, blok, ploha, tacka = F
        naprijed = n.dot(prema)
        ploha(0, L, -0.8, 0.4, SOKL)
        ploha(0, L, 0.4, H, st['zid'] if abs(naprijed) > 0.7 else st['zabat'])
        if abs(naprijed) > 0.7 and L > 15:
            red = uzorak if naprijed > 0 else (drugi or uzorak)
            red = red[:max(2, round(len(red) * min(1.0, L / st['duzina'])))]
            for j, v in enumerate(red): polje(F, v, L * (j + 0.5) / len(red), L / len(red), etaze, st)
        elif L > 7:
            zabat_kraj(F, etaze, st)
        blok(L / 2, H - 0.12, L + 0.15, 0.2, 0.18, st.get('vijenac', BIJELO), 0.0)
    ploha_krova(m, P, z0 + H, st['krov'])
    return P, z0, H

def osa(pts, a, b):
    """pravougaonik oko tačaka pts s dužom osom a -> b: sredina (x, z), kut, dužina, širina"""
    d = Vector((b[0] - a[0], -(b[1] - a[1]))).normalized(); v = Vector((-d.y, d.x))
    uu = [Vector((p[0], -p[1])).dot(d) for p in pts]; vv = [Vector((p[0], -p[1])).dot(v) for p in pts]
    c = d * (min(uu) + max(uu)) / 2 + v * (min(vv) + max(vv)) / 2
    return (c.x, -c.y), math.degrees(math.atan2(d.y, d.x)), max(uu) - min(uu), max(vv) - min(vv)

def krov(pravougaonik, z, st, zabatici=(), vis=2.7, strana=1):
    """dvovodni krov s dimnjacima; zabatici su udjeli duž ose gdje na strani 'strana' strši manji zabat"""
    sredina, kut, duz, sir = pravougaonik
    krov_nad(m, sredina, kut, duz, sir, z, vis, st['krov'], zabat=st['zabat'], pre=0.6)
    c = B(sredina); t = math.radians(kut); u = Vector((math.cos(t), math.sin(t))); v = Vector((-u.y, u.x))
    if v.dot(Vector(st['prema'])) < 0: v = -v
    v = v * strana
    def T(s, w, h): p = c + u * s + v * w; return (p.x, p.y, z + h)
    pola = sir / 2 + 0.6
    for udio in zabatici:                                       # manji zabati i bijeli krovni prozori
        s = (udio - 0.5) * duz; w, h = 2.6, 2.0
        dub = h / vis * pola
        obje_strane(m, [T(s - w, pola - 0.5, 0.05), T(s + w, pola - 0.5, 0.05), T(s, pola - 0.5, h)], st['zid'])
        obje_strane(m, [T(s - w - 0.25, pola, 0.0), T(s, pola, h + 0.18), T(s, pola - dub, h + 0.18)], st['krov'])
        obje_strane(m, [T(s + w + 0.25, pola, 0.0), T(s, pola - dub, h + 0.18), T(s, pola, h + 0.18)], st['krov'])
        q = c + u * s + v * (pola - 0.45); m.kutija(q.x, q.y, z + 0.45, 1.1, 0.12, 0.7, t, STAKLO)
    for j in range(int(duz // 6)):
        s = -duz / 2 + (j + 0.5) * duz / int(duz // 6)
        q = c + u * s + v * rnd.uniform(-0.8, 0.8)
        m.kutija(q.x, q.y, z + vis - 0.8, 0.55, 0.45, 1.4, t, boja('#b7aba0'))
        m.kutija(q.x, q.y, z + vis + 0.6, 0.7, 0.6, 0.12, t, TAMNO)

# ============================================ sjeverni blok uz ulicu (w237036599) =======================
# bijeli zid, roza zabati, crvene lođe s bijelom metalnom ogradom, prizemlje + 4
st = dict(zid=boja('#ecebe5'), zabat=boja('#e8bbb2'), akcent=boja('#d4604a'), krov=boja('#7d4036'),
          balkoni=[boja('#d9d9d5')], puna=False, prema=(0.42, -0.91), duzina=49)
P, z0, H = zgrada('w237036599', 5, st, 'LWSWLLWSWL', 'WLSWWLWSLW')
krov(osa(tlocrti['w237036599'], (664.7, 645.7), (709.1, 625.0)), z0 + H, st, (0.2, 0.5, 0.8), strana=-1)

# ============================================ lososni blok u obliku slova L (w1081183644) ===============
# zaobljeni balkoni s tamnom ogradom i drvom zastakljene lođe na sjeveru
st = dict(zid=boja('#dfb199'), zabat=boja('#e4b49d'), akcent=boja('#a9533c'), krov=boja('#7a3f35'),
          balkoni=[boja('#3a3436')], puna=False, prema=(-0.43, 0.9), duzina=47, nadstresnica=boja('#8a4a34'))
P, z0, H = zgrada('w1081183644', 5, st, 'OWSDOWDSWO', 'WOSWWDWSOW')
krov(osa([(683.0, 674.8), (677.8, 663.8), (720.9, 643.1), (726.4, 654.0)], (683.0, 674.8), (718.7, 657.6)),
     z0 + H, st, (0.22, 0.5, 0.76))
st_k = dict(st, prema=(0.9, 0.43))
krov(osa([(738.3, 671.0), (727.6, 676.1), (714.9, 649.7), (725.4, 644.1)], (727.6, 676.1), (718.7, 657.6)),
     z0 + H + 0.03, st_k, (0.3,))
# istočno krilo: zaobljeni balkoni na istočnoj strani
for i in range(len(P)):
    F = lice(P, m, i, z0)
    if F[2].dot(Vector((0.9, 0.43))) > 0.9 and F[0] > 20:
        for j, v in enumerate('WOWOW'): polje(F, v, F[0] * (j + 0.5) / 5, F[0] / 5, 5, st)

# ============================================ zapadni blok (w1081183645) ================================
# rozi zid, plavičasti zabati i zaobljeni plavi balkoni, prizemlje + 3
st = dict(zid=boja('#e3b4a3'), zabat=boja('#aeb8dc'), akcent=boja('#8d9bd0'), krov=boja('#74403a'),
          balkoni=[boja('#93a2d6')], puna=True, prema=(0.45, -0.89), duzina=49)
P, z0, H = zgrada('w1081183645', 4, st, 'WOSWLOWSWO', 'OWSOWWOSWL')
krov(osa(tlocrti['w1081183645'], (622.8, 703.6), (666.9, 681.5)), z0 + H, st, (0.2, 0.5, 0.8), strana=-1)

# ============================================ zeleni blok (w1081183643) =================================
# svijetlozeleni zid s oker trakama i smeđim balkonima
st = dict(zid=boja('#bcd6c6'), zabat=boja('#b6d0c0'), akcent=boja('#c4803f'), krov=boja('#74443a'),
          balkoni=[boja('#7a4a2e')], puna=False, ploca=boja('#c4803f'), prema=(-0.79, -0.62), duzina=34)
P, z0, H = zgrada('w1081183643', 5, st, 'LWSWWSL', 'WWLWLWW')
krov(osa(tlocrti['w1081183643'], (736.3, 717.2), (715.5, 690.5)), z0 + H, st, ())

# ============================================ narandžasti južni blok (w237036603) =======================
# terakota s krem pojasevima i narandžastim parapetima balkona, tlocrt u tri smaknuta dijela
st = dict(zid=boja('#c76844'), zabat=boja('#c25f3e'), akcent=boja('#e6d0a8'), krov=boja('#6f3c34'),
          balkoni=[boja('#d9763f')], puna=True, okvir=boja('#eadfc6'), prema=(0.96, 0.27), duzina=20)
P, z0, H = zgrada('w237036603', 5, st, 'WSLW', 'WLSW')
for i in range(len(P)):                                          # krem pojasevi među etažama
    F = lice(P, m, i, z0)
    for f in range(1, 5): F[4](0, F[0], f * KAT + 0.35, f * KAT + 0.5, st['akcent'], 0.015)
for j, (dio, a_, b_) in enumerate((
        ([(656.6, 767.3), (669.6, 763.8), (664.4, 745.0), (651.4, 748.1)], (669.6, 763.8), (664.4, 745.0)),
        ([(647.6, 749.1), (662.7, 745.5), (657.6, 726.9), (643.0, 732.3)], (662.7, 745.5), (657.6, 726.9)),
        ([(640.5, 733.0), (655.3, 727.5), (651.2, 712.8), (636.1, 716.9)], (655.3, 727.5), (651.2, 712.8)))):
    krov(osa(dio, a_, b_), z0 + H + 0.03 * j, st, (0.5,), vis=2.6)

# ============================================ dugi blok s garažama (w1081183642) ========================
# bijeli zid, žuti i narandžasti parapeti, garaže u prizemlju, ulazi sa stubama i smeđim nadstrešnicama
st = dict(zid=boja('#eeece6'), zabat=boja('#e9e6de'), akcent=boja('#c58058'), krov=boja('#7b4338'),
          balkoni=[boja('#e5c04c'), boja('#c9835c'), boja('#e5c04c')], puna=True,
          prema=(0.38, -0.92), duzina=85, stubiste=boja('#c58058'), nadstresnica=boja('#8a5238'))
uz = 'GGLSGLLGSGGLSGLLGSGG'
P, z0, H = zgrada('w1081183642', 5, st, uz, 'WWLWWLWWSWWLWWLWWSWW')
for i in range(len(P)):
    F = lice(P, m, i, z0); L, u, n, blok, ploha, tacka = F
    if n.dot(Vector(st['prema'])) > 0.9 and L > 60:
        for j, v in enumerate(uz):
            if v != 'S': continue
            s = L * (j + 0.5) / len(uz)
            for k_ in range(5): blok(s, k_ * 0.2, 2.2, 0.35, 0.2, boja('#b09484'), (4 - k_) * 0.35)   # stube
            for d in (-1.1, 1.1): greda(m, tacka(s + d, 0.9, 1.75), tacka(s + d, 1.9, 0.05), 0.07, TAMNO)
krov(osa([(839.2, 610.0), (760.2, 642.3), (745.6, 632.4), (833.7, 596.4)], (760.2, 642.3), (839.2, 610.0)),
     z0 + H, st, (0.12, 0.31, 0.5, 0.69, 0.88), strana=-1)

m.objekat(col, kit.mat_atribut('Domet · boje', 0.8))
log('Domet: šest stambenih zgrada iza Robota')
