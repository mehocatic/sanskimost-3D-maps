"""Seoske džamije za oštri sloj općine, svaka po svom izgledu (Google fotografije, Street View, satelit).

Koristi ih ostro_scena.py umjesto generičke džamije. Trnova, Čaplje, Tomina i Sanica imaju vlastite modele,
ostale su sastavljene po fotografiji ili satelitu: boja zida i krova, krov ili kupola, munara i šerefe.
Procjena su visine, raspored prozora i strane koje se ne vide na snimcima.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from dzamija_kit import Dzamija, boja, STAKLO, BIJELO, SOKL, TAMNO, KAMEN, DRVO

SIDRO = (44.7667, 16.667)


def lok(lat, lon):
    return ((lon - SIDRO[1]) * 111320 * math.cos(math.radians(SIDRO[0])), -(lat - SIDRO[0]) * 111320)


KREC = boja('#eeece5'); KREM = boja('#eadfc2'); ZELENKASTA = boja('#a9d39a'); TOMINA = boja('#7fbf8a')
CRIJEP = boja('#9a4534'); CRIJEP_T = boja('#6f3a30'); SIVI = boja('#4a4e55'); PLAVI = boja('#4f6f9e'); SMEDI = boja('#6d4a3c')
OLOVO = boja('#545b64'); OLOVO_T = boja('#3b4149'); BAKAR = boja('#6a5f57'); SILJAK = boja('#2f343b')
ZELENI = boja('#3f8f68'); PLOCE = boja('#b3aea3'); MESING = boja('#8d4b36')

# --- popis: (lat, lon): opis ---------------------------------------------------------------------------
# tip: 'krov' četverovodni, 'kupola' ravan krov s kupolom; m = (visina do šiljka, broj šerefa) ili None
SELA = {
    'Demiševci':        ((44.7850029, 16.6180497), dict(tip='krov', krov=SIVI, a=6.5, b=5.5, H=8.0, m=(19.0, 1), ograda='bijela')),
    'Husimovci':        ((44.782108, 16.609395), dict(tip='kupola', a=6.0, b=6.0, H=7.5, m=(25.0, 1), okvir=TAMNO)),
    'Donji Kamengrad':  ((44.789554, 16.569028), dict(tip='kupola', a=7.5, b=6.5, H=7.8, m=(27.0, 2), male=4, kuca=True)),
    'Kijevo':           ((44.732325, 16.735268), dict(tip='krov', zid=ZELENKASTA, krov=SIVI, a=7.0, b=5.5, H=6.0, m=(20.0, 1))),
    'Ališići':          ((44.8637209, 16.6937175), dict(tip='krov', krov=CRIJEP_T, a=6.0, b=5.5, H=7.6, m=(20.0, 1))),
    'Došci':            ((44.80096, 16.538057), dict(tip='kupola', a=6.5, b=6.0, H=6.2, m=(23.0, 1), male=3, trijem=True)),
    'Gornje Hrustovo':  ((44.665078, 16.7157331), dict(tip='krov', zid=KREM, krov=SIVI, a=6.5, b=5.8, H=7.2, m=(21.0, 1), erker=True)),
    'Okreč':            ((44.8143783, 16.5272311), dict(tip='krov', krov=SIVI, a=7.0, b=5.5, H=6.0, m=(22.0, 1), ograda='mreza')),
    'Šljivari':         ((44.6359261, 16.7059196), dict(tip='krov', krov=CRIJEP, a=6.5, b=5.5, H=6.4, m=(20.0, 1), aneks=True)),
    'Donji Kamičak':    ((44.6629533, 16.7743799), dict(tip='krov', krov=PLAVI, a=5.0, b=4.2, H=4.6, m=(19.0, 1))),
    'Gornji Kamičak':   ((44.6564395, 16.7672054), dict(tip='krov', krov=CRIJEP_T, a=5.5, b=4.8, H=5.5, m=(18.0, 1))),
    'Budimlić Japra':   ((44.8817293, 16.4333783), dict(tip='krov', krov=SMEDI, a=5.5, b=4.8, H=7.0, m=(19.0, 1), ograda='mreza')),
    'Gorice':           ((44.781896, 16.481894), dict(tip='krov', krov=SIVI, a=6.5, b=5.5, H=6.2, m=(24.0, 1))),
    'Skucani Vakuf desni': ((44.784164, 16.458858), dict(tip='krov', krov=SIVI, a=5.5, b=4.8, H=5.0, m=(19.0, 1))),
    'Skucani Vakuf lijevi': ((44.790377, 16.468696), dict(tip='kupola', a=7.0, b=6.5, H=6.5, m=(23.0, 1), k=OLOVO_T, ograda='mreza')),
    'Vrše':             ((44.814613, 16.551478), dict(tip='krov', zid=ZELENKASTA, krov=CRIJEP_T, a=6.0, b=5.2, H=5.6, m=(21.0, 1), ograda='zid')),
    'Hrustovo':         ((44.6755466, 16.7177863), dict(tip='kupola', zid=KREM, a=6.5, b=6.0, H=7.2, m=(25.0, 2), male=3, male_boja=MESING, trijem=True)),
    'Naprelje':         ((44.7827589, 16.5117679), dict(tip='krov', krov=SIVI, a=7.0, b=6.0, H=6.5, m=(21.0, 1))),
    'Čirkići':          ((44.829164, 16.510638), dict(tip='kupola', a=6.0, b=6.0, H=6.0, m=(20.0, 1), k=OLOVO_T, osam=True)),
    'Modra':            ((44.8270175, 16.4699565), dict(tip='krov', krov=SMEDI, a=7.0, b=5.8, H=6.2, m=(21.0, 1))),
    'Bartikovci':       ((44.795103, 16.626042), dict(tip='krov', krov=CRIJEP, a=6.0, b=4.8, H=5.4, m=(17.0, 1))),
    'Dževar':           ((44.80698, 16.64001), dict(tip='krov', krov=CRIJEP_T, a=6.5, b=5.5, H=6.0, m=(21.0, 1), ograda='mreza')),
    'Lukavice':         ((44.81482, 16.49165), dict(tip='krov', krov=CRIJEP_T, a=5.8, b=5.5, H=5.8, m=(19.0, 1))),
    'Zenkovići':        ((44.8443, 16.45929), dict(tip='krov', krov=CRIJEP_T, a=5.5, b=5.0, H=5.5, m=(18.0, 1))),
    'Korjenovo':        ((44.6205, 16.68195), dict(tip='krov', krov=SIVI, a=6.5, b=5.5, H=6.0, m=(20.0, 1))),
    'Kruhari mesdžid':  ((44.75805, 16.71003), dict(tip='krov', krov=CRIJEP, a=4.5, b=4.0, H=5.0, m=None)),
}
POSEBNE = {
    'Trnova':  (44.80250, 16.66834),
    'Čaplje':  (44.72853, 16.69147),
    'Tomina':  (44.7028177, 16.7338595),
    'Sanica':  (44.61951, 16.64855),
    'Vrhpolje': (44.672886, 16.746825),
    'Fajtovci': (44.789977, 16.513267),                        # središte kupole
}
KIBLE = {'Vrhpolje': 148.0, 'Fajtovci': 162.0}                                     # po satelitu; ostale gledaju na 137°
# OSM oznaka na šumovitoj obali Sane: na satelitu tu nema nikakvog objekta, pa se ništa ne crta
BEZ_OBJEKTA = [(44.71937, 16.66965)]

MJESTA = {ime: lok(*p) for ime, (p, _) in SELA.items()}
MJESTA.update({ime: lok(*p) for ime, p in POSEBNE.items()})
# oštri sloj staje na rubu karte općine: ono dalje (Sanica, Korjenovo, Šljivari, Budimlić Japra, Ališići) se ne gradi
MJESTA = {ime: (x, z) for ime, (x, z) in MJESTA.items() if -26000 < x < 13000 and -10500 < z < 14000}
# krug bez generičkih kuća i drveća oko svakog modela
KRUG = {ime: 14.0 for ime in MJESTA}
KRUG.update({'Trnova': 22.0, 'Čaplje': 21.0, 'Tomina': 18.0, 'Sanica': 18.0, 'Donji Kamengrad': 17.0, 'Vrhpolje': 18.0, 'Fajtovci': 27.0})
ZONE = [(MJESTA[i][0], MJESTA[i][1], KRUG[i]) for i in MJESTA]


def sredi(bogomolje):
    """popis bogomolja sloja: naše na svojim mjestima (i one kojih nema u OSM-u), bez lažne oznake"""
    van = [lok(*p) for p in BEZ_OBJEKTA]
    out = [b for b in bogomolje
           if b.get('vjera') == 'christian' or not any(math.hypot(b['x'] - x, b['z'] - z) < 45 for x, z in list(MJESTA.values()) + van)]
    out += [{'x': x, 'z': z, 'vjera': 'muslim', 'ime': ime, 'model': ime} for ime, (x, z) in MJESTA.items()]
    return out


def zauzeto(x, z):
    return any(math.hypot(x - a, z - b) < r for a, b, r in ZONE)


# --- crtanje ------------------------------------------------------------------------------------------
def gradi(m, b, h_at):
    """nacrta džamiju ako ima svoj model; False = neka je crta generički kod"""
    ime = b.get('model')
    if not ime: return False
    x, z = b['x'], b['z']
    h = min(h_at(x + dx, z + dz) for dx in (-5, 0, 5) for dz in (-5, 0, 5))
    d = Dzamija(m, x, -z, h, KIBLE[ime]) if ime in KIBLE else Dzamija(m, x, -z, h)
    posebna = {'Trnova': trnova, 'Čaplje': caplje, 'Tomina': tomina, 'Sanica': sanica, 'Vrhpolje': vrhpolje, 'Fajtovci': fajtovci}.get(ime)
    if posebna: posebna(d, h_at)
    else: obicna(d, h_at, **SELA[ime][1])
    return True


def ploce(d, h_at, u0, u1, v0, v1, rgb=PLOCE, korak=2.0):
    """popločana ploha po terenu u koordinatama džamije"""
    nu = max(1, int((u1 - u0) / korak)); nv = max(1, int((v1 - v0) / korak))
    for i in range(nu):
        for j in range(nv):
            q = []
            for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                p = d.p(u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * c / nv, 0)
                q.append((p[0], p[1], h_at(p[0], -p[1]) + 0.2))
            d.m.poly(q, rgb)


def ograda(d, h_at, tacke, vrsta):
    """tacke u koordinatama džamije (u, v)"""
    P = [d.p(u, v, 0) for u, v in tacke]
    d.ograda([(p[0], p[1], h_at(p[0], -p[1])) for p in P], vrsta, 2.6)


def prozori(d, a, b, redovi, okvir, razmak=3.0, cu=0.0, cv=0.0, strane=('iza', 'ulaz', 'lijevo', 'desno')):
    for strana in strane:
        f = d.lice(strana, a, b, cu, cv); n = max(1, int((f.sirina - 1.0) // razmak))
        for i in range(n):
            s = (i - (n - 1) / 2) * razmak
            for h, vis, luk in redovi: f.prozor(s, h, 0.95, vis, okvir, luk=luk, rub=0.1)


def obicna(d, h_at, tip, a, b, H, m, zid=KREC, krov=CRIJEP, okvir=None, k=OLOVO, male=0, male_boja=None,
           trijem=False, kuca=False, erker=False, aneks=False, ograda_=None, osam=False, **vise):
    ograda_ = vise.get('ograda', ograda_)
    okv = okvir or boja('#b9b6ac')
    d.tijelo(a, b, -1.2, 0.45, SOKL)
    d.tijelo(a, b, 0.45, H, zid)
    redovi = [(1.3, 1.5, False), (H - 2.6, 1.2, True)] if H >= 6.4 else [(1.5, H - 3.4 if H > 4.8 else 1.3, True)]
    prozori(d, a, b, redovi, okv, strane=('iza', 'lijevo', 'desno') if trijem else ('iza', 'ulaz', 'lijevo', 'desno'))
    if not trijem: d.lice('ulaz', a, b).vrata(0.0, 1.5, 2.2, DRVO, okv, False)
    if tip == 'krov':
        d.cetverovodni(a, b, H, 2.2 + b * 0.12, krov, 0.6, boja('#4a3f37'))
        if not erker: d.lice('iza', a, b).blok(0.0, 0.45, 2.2, 0.55, 3.8, zid)
    else:
        d.vijenac(a, b, H, 0.3, boja('#6b7076'), 0.15)
        d.tijelo(a - 0.2, b - 0.2, H + 0.3, H + 0.45, zid, vrh=boja('#8d9298'))
        r = min(a, b) * 0.66
        n = 8 if osam else 12
        d.valjak(0, 0, r * 1.08, r * 1.08, H + 0.4, H + 1.9, zid, n, vrh=boja('#6b7076'))
        for i in range(n):
            an = i * math.tau / n + math.pi / n
            d.kvadar(math.cos(an) * r * 1.02, math.sin(an) * r * 1.02, H + 0.8, 0.5, 0.5, 0.7, STAKLO)
        d.kupola(0, 0, r, H + 1.9, k, 0.82, 20, OLOVO_T if k == OLOVO else None)
        for i in range(male):
            cv = (i - (male - 1) / 2) * (2 * b - 2.4) / max(1, male - 1)
            cu = -a + 1.3
            d.valjak(cu, cv, 1.1, 1.1, H + 0.4, H + 0.9, zid, 8, vrh=boja('#6b7076'))
            d.kupola(cu, cv, 1.05, H + 0.9, male_boja or k, 0.85, 12)
    if erker:                                                   # polukružni erker s tamnom kapom prema kibli
        d.valjak(a, 0.0, 2.0, 2.0, 0.0, 4.6, zid, 14, faza=0.0)
        for i in range(-2, 3):
            an = i * 0.52
            d.kvadar(a + math.cos(an) * 1.98, math.sin(an) * 1.98, 1.4, 0.25, 0.55, 2.4, STAKLO)
        d.valjak(a, 0.0, 2.25, 2.25, 4.6, 5.1, SILJAK, 14, vrh=SILJAK, faza=0.0)
    if trijem:                                                  # zastakljen trijem s velikim lukovima
        tu = -a - 1.6
        d.tijelo(1.6, b - 0.6, -0.6, 3.6, zid, tu, vrh=boja('#8d9298'))
        d.vijenac(1.6, b - 0.6, 3.6, 0.22, male_boja or boja('#6b7076'), 0.12, tu)
        f = d.lice('ulaz', 1.6, b - 0.6, tu)
        for i in (-1, 0, 1): f.prozor(i * (b - 0.6) * 0.62, 0.3, (b - 0.6) * 0.46, 1.9, BIJELO, rub=0.14)
        if male:
            for cv in (-(b - 2.2), 0.0, b - 2.2):
                d.valjak(tu, cv, 1.1, 1.1, 3.8, 4.2, zid, 8, vrh=boja('#6b7076'))
                d.kupola(tu, cv, 1.05, 4.2, male_boja or k, 0.85, 12)
    if aneks:                                                   # zastakljeno predvorje s nižim krovom
        d.tijelo(1.8, b - 0.3, -0.6, 3.0, zid, -a - 1.8)
        d.cetverovodni(1.8, b - 0.3, 3.0, 1.0, krov, 0.4, None, -a - 1.8)
        prozori(d, 1.8, b - 0.3, [(0.9, 1.5, False)], okv, 1.7, -a - 1.8, 0.0, ('ulaz', 'lijevo', 'desno'))
    if kuca:                                                    # manja bijela zgrada s crvenim krovom uz džamiju
        d.tijelo(4.0, 3.2, -1.0, 4.2, KREC, -a + 2.0, -b - 6.0)
        d.cetverovodni(4.0, 3.2, 4.2, 1.6, CRIJEP, 0.4, None, -a + 2.0, -b - 6.0)
        prozori(d, 4.0, 3.2, [(1.4, 1.3, False)], okv, 2.4, -a + 2.0, -b - 6.0)
    if m:
        visina, n = m
        serefe = [visina - 4.4] if n == 1 else [visina - 8.2, visina - 4.0]
        d.munara(-a * 0.35, -b - 1.15, visina, 0.9, serefe, 5.0, KREC, ograda=boja('#d4d5d3'), siljak=SILJAK, baza_h=min(H, 7.0))
    ploce(d, h_at, -a - 6.0, -a, -2.2, 2.2)
    if ograda_:
        R = max(a, b) + 6.0
        ograda(d, h_at, [(-R, 2.4), (-R, R - 1), (R - 1, R - 1), (R - 1, -R + 1), (-R, -R + 1), (-R, -2.4)], ograda_)


def trnova(d, h_at):
    """bijela moderna džamija s crnim vijencima: velika tamna kupola, male kupole, trijem, krilo s dva
    polukružna zabata na jugozapadu, bijela munara s jednom šerefom i prilaz s parkingom od kapije"""
    CRNA = boja('#2c2f35'); a, b, H = 8.0, 7.0, 8.2
    d.tijelo(a, b, -1.4, 0.4, SOKL)
    d.tijelo(a, b, 0.4, H, KREC)
    d.vijenac(a, b, 4.0, 0.3, CRNA, 0.1)
    d.vijenac(a, b, H, 0.5, CRNA, 0.2)
    d.tijelo(a - 0.2, b - 0.2, H + 0.5, H + 0.75, KREC, vrh=boja('#7e838a'))
    prozori(d, a, b, [(1.2, 1.7, False), (5.2, 1.5, False)], CRNA, 2.2, strane=('iza', 'lijevo', 'desno'))
    f = d.lice('iza', a, b); f.blok(0.0, 0.4, 3.0, 0.8, 6.0, KREC); f.blok(0.0, 6.4, 3.2, 0.9, 0.25, CRNA)
    d.valjak(0.8, 0, 5.5, 5.5, H + 0.5, H + 2.0, KREC, 12, vrh=CRNA)
    d.valjak(0.8, 0, 5.65, 5.65, H + 1.8, H + 2.1, CRNA, 12)
    d.kupola(0.8, 0, 5.2, H + 2.05, boja('#3f454d'), 0.82, 24, boja('#2f343b'))
    for cu, cv in ((-5.8, -4.9), (-5.8, 4.9), (6.4, 4.9)):
        d.valjak(cu, cv, 1.15, 1.15, H + 0.5, H + 1.2, KREC, 8, vrh=CRNA); d.kupola(cu, cv, 1.1, H + 1.2, OLOVO_T, 0.9, 12)
    # ulazni trijem: dva niska krila, luk i kupola nad vratima
    tu = -a - 2.2
    for cv in (-4.6, 3.0):
        d.tijelo(2.2, 1.4, -0.6, 4.4, KREC, tu, cv, vrh=CRNA); d.vijenac(2.2, 1.4, 4.4, 0.3, CRNA, 0.12, tu, cv)
    d.tijelo(2.2, 2.4, 3.5, 4.7, KREC, tu, -0.8, vrh=CRNA); d.vijenac(2.2, 2.4, 4.7, 0.25, CRNA, 0.12, tu, -0.8)
    d.valjak(tu, -0.8, 1.7, 1.7, 4.9, 5.7, KREC, 8, vrh=CRNA); d.kupola(tu, -0.8, 1.6, 5.7, OLOVO_T, 0.9, 14)
    d.lice('ulaz', a, b).vrata(-0.8, 2.2, 2.4, DRVO, CRNA)
    # krilo na jugozapadu (desno gledano s ulaza): dva polukružna zabata s crnim rubom
    for cu, hh, r in ((-a - 1.0, 5.2, 3.2), (-1.0, 8.4, 3.0)):
        cv = -b - 3.0
        d.tijelo(3.0, r, -0.8, hh, KREC, cu, cv)
        for e in (-3.0, 3.0):
            luk = [(cu + e, cv + math.cos(math.pi * i / 10) * r, hh + math.sin(math.pi * i / 10) * r * 0.75) for i in range(11)]
            d.poly(luk, KREC)
        for i in range(10):
            a0, a1 = math.pi * i / 10, math.pi * (i + 1) / 10
            d.poly([(cu - 3.15, cv + math.cos(a0) * (r + 0.2), hh + math.sin(a0) * r * 0.8), (cu + 3.15, cv + math.cos(a0) * (r + 0.2), hh + math.sin(a0) * r * 0.8),
                    (cu + 3.15, cv + math.cos(a1) * (r + 0.2), hh + math.sin(a1) * r * 0.8), (cu - 3.15, cv + math.cos(a1) * (r + 0.2), hh + math.sin(a1) * r * 0.8)], CRNA)
        f = d.lice('ulaz', 3.0, r, cu, cv)
        f.prozor(0.0, 1.4, r * 1.1, 1.5, CRNA, luk=False)
    d.tijelo(1.6, 1.7, 3.6, 4.4, CRNA, -4.8, -b - 2.0, vrh=CRNA)
    d.munara(3.4, -b - 3.2, 27.0, 1.05, [21.0], 5.8, KREC, ograda=boja('#c9cbcd'), siljak=CRNA, baza_h=9.0)
    # prilaz i parking od kapije na sjeverozapadu, ograda od cigle s bijelom metalnom kapijom
    ploce(d, h_at, -a - 36.0, -a - 4.4, -7.5, 4.0, boja('#8f8c86'), 2.5)
    ograda(d, h_at, [(-a - 36.0, 4.4), (-a - 8.0, 4.6), (-a - 6.0, 9.0), (a + 4.0, 9.5)], 'cigla')
    ograda(d, h_at, [(-a - 36.0, -8.0), (-a - 8.0, -8.0), (-6.0, -b - 7.5), (a + 4.0, -b - 7.5), (a + 4.0, 9.5)], 'cigla')


def caplje(d, h_at):
    """bijela džamija sa zelenim ukrasima: trijem sa šiljastim potkovičastim lukovima na stubovima, kruništa
    po rubu ravnog krova, zelena kupola na tamburu, zeleno prošarana munara, zeleni šadrvan i kameni zid"""
    ZEL = boja('#4f9d85'); ZEL_T = boja('#37705f'); a, b, H = 7.0, 7.4, 7.0
    d.tijelo(a, b, -1.4, 0.8, KAMEN)
    d.tijelo(a, b, 0.8, H, KREC)
    prozori(d, a, b, [(1.8, 1.6, False), (4.6, 1.0, True)], ZEL, 2.6, strane=('iza', 'lijevo', 'desno'))

    def kruniste(a_, b_, h, cu=0.0):
        d.vijenac(a_, b_, h, 0.2, ZEL, 0.12, cu); d.vijenac(a_, b_, h + 0.2, 0.35, KREC, 0.05, cu)
        for strana in ('iza', 'ulaz', 'lijevo', 'desno'):
            f = d.lice(strana, a_, b_, cu); n = int(f.sirina // 0.95)
            for i in range(n):
                s = (i - (n - 1) / 2) * 0.95
                f.blok(s, h + 0.55, 0.5, 0.2, 0.4, KREC, -0.15); f.blok(s, h + 0.95, 0.24, 0.2, 0.22, KREC, -0.15)
    kruniste(a, b, H)
    d.valjak(0.5, 0, 4.4, 4.4, H + 0.5, H + 2.1, KREC, 8, vrh=ZEL_T)
    d.valjak(0.5, 0, 4.55, 4.55, H + 1.9, H + 2.2, ZEL, 8)
    d.kupola(0.5, 0, 4.1, H + 2.15, ZEL, 0.95, 24, boja('#5fae94'))
    # trijem: četiri šiljasta luka na vitkim stubovima, stepenice ispred
    tu, tb, th = -a - 1.7, b, 6.4
    d.tijelo(1.7, tb, -1.0, 0.8, KAMEN, tu, vrh=PLOCE)
    f = d.lice('ulaz', 1.7, tb, tu); w = 2 * tb / 4
    d.poly([(tu - 1.7, -tb, th), (tu + 1.7, -tb, th), (tu + 1.7, tb, th), (tu - 1.7, tb, th)], boja('#9a9da0'))
    for i in range(5):
        d.valjak(tu - 1.5, -tb + 0.2 + i * (2 * tb - 0.4) / 4, 0.19, 0.17, 0.8, 4.1, boja('#8fa79d'), 8)
    for i in range(4):
        s = -tb + (i + 0.5) * w; r = w / 2 - 0.15
        # bijelo platno iznad luka: trake od luka do ruba krova
        luk = []
        for j in range(13):
            t = -1 + j / 6.0
            luk.append((s + t * r, 4.1 + r * (math.sqrt(max(0.0, 1 - t * t)) + 0.55 * (1 - abs(t)) ** 1.2)))
        for (s0, h0), (s1, h1) in zip(luk[:-1], luk[1:]):
            d.poly([f.tacka(s0, h0, -0.05), f.tacka(s1, h1, -0.05), f.tacka(s1, th, -0.05), f.tacka(s0, th, -0.05)], KREC)
            d.poly([f.tacka(s0, h0 - 0.16, 0.0), f.tacka(s1, h1 - 0.16, 0.0), f.tacka(s1, h1, 0.0), f.tacka(s0, h0, 0.0)], ZEL)
        f.ploha(s - w / 2, s - r, 4.1, th, KREC, -0.05); f.ploha(s + r, s + w / 2, 4.1, th, KREC, -0.05)
    for strana in ('lijevo', 'desno'):
        d.lice(strana, 1.7, tb, tu).ploha(-1.7, 1.7, 4.8, th, KREC, 0.0)
    kruniste(1.7, tb, th, tu)
    g = d.lice('ulaz', a, b)
    g.prozor(0.0, 0.8, 2.4, 3.2, ZEL, boja('#dfe8e4'), siljat=0.5, rub=0.25)
    g.vrata(0.0, 1.5, 2.2, boja('#d8d3c4'), ZEL)
    for s in (-5.0, -2.9, 2.9, 5.0): g.prozor(s, 2.0, 0.9, 1.8, ZEL, boja('#6f8a82'), luk=False)
    for k_ in range(4): d.kvadar(tu - 1.9 - k_ * 0.45, 0.0, -0.4, 0.46, 2 * tb - 1.0, 1.15 - k_ * 0.22, boja('#8c8d8f'))
    d.munara(1.0, -b - 1.4, 25.0, 1.05, [19.0], 6.2, boja('#7fae9c'), ograda=ZEL_T, siljak=ZEL_T, baza_h=7.5,
             n=14, pruge=ZEL_T)
    # šadrvan: zeleni osmougaoni krov na drvenim stubovima, sjeveroistočno
    su, sv = -a - 5.0, b + 6.0
    d.valjak(su, sv, 2.6, 2.6, -0.4, 0.3, PLOCE, 8, vrh=PLOCE)
    for i in range(8):
        an = i * math.tau / 8
        d.kvadar(su + math.cos(an) * 2.2, sv + math.sin(an) * 2.2, 0.3, 0.2, 0.2, 2.7, DRVO)
    d.valjak(su, sv, 3.1, 1.2, 3.0, 4.2, ZEL_T, 8); d.valjak(su, sv, 1.2, 0.05, 4.2, 5.2, ZEL_T, 8)
    d.valjak(su, sv, 0.9, 0.9, 0.3, 1.1, KREC, 8, vrh=boja('#5f93a8'))
    # prateća bijela zgrada s dva tamna krovna prozora, istočno
    d.tijelo(5.5, 4.0, -1.0, 3.6, KREC, 3.0, b + 13.0, vrh=boja('#e4e3df'))
    for cu in (1.0, 5.0): d.kupola(cu, b + 13.0, 1.3, 3.6, OLOVO_T, 0.55, 10, alem=False)
    prozori(d, 5.5, 4.0, [(1.2, 1.3, False)], ZEL, 2.4, 3.0, b + 13.0)
    ploce(d, h_at, -a - 10.0, -a - 3.4, -2.5, 2.5)
    ograda(d, h_at, [(-a - 10.0, 2.6), (-a - 10.0, b + 12.0)], 'zid')
    ograda(d, h_at, [(-a - 10.0, -2.6), (-a - 10.0, -b - 6.0), (a + 4.0, -b - 6.0)], 'zid')


def tomina(d, h_at):
    """zelena džamija s tamnim kupolama i dvije munare: veća s dvije šerefe i manja s jednom"""
    a, b, H = 8.0, 7.0, 7.0
    d.tijelo(a, b, -1.2, 0.5, SOKL)
    d.tijelo(a, b, 0.5, H, TOMINA)
    d.vijenac(a, b, H, 0.35, ZELENI, 0.18)
    d.tijelo(a - 0.2, b - 0.2, H + 0.35, H + 0.55, TOMINA, vrh=boja('#7e838a'))
    prozori(d, a, b, [(1.4, 1.5, False), (4.3, 1.2, True)], KREC, 2.7)
    d.valjak(0.5, 0, 5.0, 5.0, H + 0.4, H + 1.7, TOMINA, 8, vrh=ZELENI)
    d.kupola(0.5, 0, 4.7, H + 1.7, OLOVO_T, 0.75, 20)
    for cu, cv in ((-5.8, -4.8), (-5.8, 0.0), (-5.8, 4.8), (6.2, -4.8), (6.2, 4.8)):
        d.valjak(cu, cv, 1.2, 1.2, H + 0.4, H + 0.9, TOMINA, 8, vrh=ZELENI); d.kupola(cu, cv, 1.15, H + 0.9, OLOVO_T, 0.85, 12)
    d.tijelo(2.0, b - 0.5, -0.6, 3.4, TOMINA, -a - 2.0, vrh=ZELENI)
    prozori(d, 2.0, b - 0.5, [(0.6, 1.7, True)], KREC, 2.6, -a - 2.0, 0.0, ('ulaz', 'lijevo', 'desno'))
    d.munara(-3.0, -b - 1.6, 29.0, 1.3, [19.5, 24.5], 6.0, KREC, ograda=boja('#d4d5d3'), siljak=boja('#a9b0b6'), baza_h=8.0)
    d.munara(5.0, b + 1.2, 22.0, 0.8, [17.0], 5.0, KREC, siljak=SILJAK, baza_h=7.0)
    ploce(d, h_at, -a - 9.0, -a - 4.0, -4.0, 4.0)
    ograda(d, h_at, [(-a - 9.0, 4.0), (-a - 9.0, b + 4.0), (a + 3.0, b + 4.0)], 'zid')
    ograda(d, h_at, [(-a - 9.0, -4.0), (-a - 9.0, -b - 5.0), (a + 3.0, -b - 5.0)], 'zid')


def sanica(d, h_at):
    """bijela džamija s tamnom kupolom i visokom munarom; ispred nje osmougaoni paviljon na lukovima"""
    a, b, H = 7.0, 6.5, 8.0
    d.tijelo(a, b, -1.2, 0.5, SOKL)
    d.tijelo(a, b, 0.5, H, KREC)
    d.vijenac(a, b, H, 0.35, boja('#5a5f66'), 0.18)
    d.tijelo(a - 0.2, b - 0.2, H + 0.35, H + 0.55, KREC, vrh=boja('#7e838a'))
    prozori(d, a, b, [(1.3, 1.4, True), (4.6, 1.4, True)], boja('#8d9096'), 2.5)
    d.valjak(0, 0, 4.8, 4.8, H + 0.4, H + 1.8, KREC, 8, vrh=boja('#5a5f66'))
    d.kupola(0, 0, 4.5, H + 1.8, OLOVO_T, 0.78, 20)
    d.munara(-4.0, -b - 1.4, 28.0, 1.15, [22.0], 6.2, KREC, ograda=boja('#d4d5d3'), siljak=SILJAK, baza_h=9.0)
    pu, pv = -a - 7.0, b - 0.5
    d.valjak(pu, pv, 3.0, 3.0, -0.5, 0.4, PLOCE, 8, vrh=PLOCE)
    for i in range(8):
        an = i * math.tau / 8 + math.pi / 8
        d.valjak(pu + math.cos(an) * 2.6, pv + math.sin(an) * 2.6, 0.28, 0.26, 0.4, 3.4, KREC, 8)
    d.valjak(pu, pv, 2.85, 2.85, 3.4, 4.7, KREC, 8)
    for i in range(8):                                          # lučni otvori u gornjem pojasu paviljona
        an = i * math.tau / 8
        d.kvadar(pu + math.cos(an) * 2.55, pv + math.sin(an) * 2.55, 3.35, 0.5, 0.9, 0.75, boja('#4a4d52'))
    d.valjak(pu, pv, 3.2, 0.1, 4.7, 7.0, SILJAK, 8); d.alem(pu, pv, 7.0, 1.0)
    ploce(d, h_at, -a - 5.0, -a, -3.0, 3.0)
    ograda(d, h_at, [(-a - 11.0, -b - 4.0), (-a - 11.0, b + 4.0)], 'zid')


def vrhpolje(d, h_at):
    """bijela džamija s velikom tamnom rebrastom kupolom, tri male nad ulazom, visoka munara s tri šerefe,
    zastakljen osmougaoni paviljon sa smeđim krovom i bijela ograda s balusterima uz put"""
    a, b, H = 7.5, 6.2, 8.4
    d.tijelo(a, b, -1.2, 0.5, SOKL)
    d.tijelo(a, b, 0.5, H, KREC)
    d.vijenac(a, b, H, 0.35, boja('#5a5f66'), 0.15)
    d.tijelo(a - 0.2, b - 0.2, H + 0.35, H + 0.55, KREC, vrh=boja('#b9b4a8'))
    prozori(d, a, b, [(1.3, 1.5, False), (5.0, 1.6, True)], boja('#b9b6ac'), 2.6)
    d.valjak(1.2, 0, 4.8, 4.8, H + 0.4, H + 1.7, KREC, 12, vrh=boja('#5a5f66'))
    d.kupola(1.2, 0, 4.5, H + 1.7, OLOVO_T, 0.8, 24, boja('#2f343b'))
    for cv in (-4.2, 0.0, 4.2):
        d.valjak(-5.8, cv, 1.3, 1.3, H + 0.4, H + 1.0, KREC, 8, vrh=boja('#5a5f66'))
        d.kupola(-5.8, cv, 1.25, H + 1.0, OLOVO_T, 0.9, 12)
    # niski ulazni trijem s lučnim vratima
    tu = -a - 1.7
    d.tijelo(1.7, 3.4, -0.6, 4.0, KREC, tu, 1.6, vrh=boja('#8d9298'))
    d.vijenac(1.7, 3.4, 4.0, 0.25, KREC, 0.15, tu, 1.6)
    f = d.lice('ulaz', 1.7, 3.4, tu, 1.6)
    f.vrata(0.0, 1.7, 2.1, BIJELO, boja('#9fa3a6'))
    for sj in (-2.2, 2.2): f.prozor(sj, 0.9, 1.0, 1.4, boja('#b9b6ac'))
    d.munara(-a * 0.8, -b - 1.0, 33.0, 1.15, [20.5, 25.0, 29.2], 5.4, KREC, ograda=boja('#e2e2de'),
             siljak=boja('#8f979e'), baza_h=9.0)
    # paviljon jugozapadno od munare
    pu, pv = -7.0, -13.2
    d.valjak(pu, pv, 2.8, 2.8, -0.6, 0.9, KREC, 8, vrh=PLOCE)
    d.valjak(pu, pv, 2.65, 2.65, 0.9, 2.5, STAKLO, 8)
    for i in range(8):
        an = i * math.tau / 8 + math.pi / 8
        d.valjak(pu + math.cos(an) * 2.65, pv + math.sin(an) * 2.65, 0.16, 0.16, 0.9, 2.6, KREC, 6)
    d.valjak(pu, pv, 2.85, 2.85, 2.5, 3.0, KREC, 8)
    d.valjak(pu, pv, 3.4, 0.1, 3.0, 4.8, SMEDI, 8); d.alem(pu, pv, 4.8, 0.7)
    ploce(d, h_at, -a - 18.0, -a - 3.4, -5.0, 3.0)
    ograda(d, h_at, [(-a - 18.0, 3.4), (-a - 18.0, 8.0), (a + 4.0, b + 4.0)], 'bijela')
    ograda(d, h_at, [(-a - 18.0, -5.4), (-a - 14.0, -b - 13.0), (a + 4.0, -b - 13.0), (a + 4.0, b + 4.0)], 'bijela')


SMEDJA = boja('#7a4a36'); SOKL_F = boja('#8a5f50'); KUPOLA_F = boja('#6c726e'); REBRA_F = boja('#555b58')
RAVNI_F = boja('#9d988d'); KRILO_F = boja('#50545b'); MERMER = boja('#e4e3df'); RESETKA = boja('#454a4e')
TRAVA_F = boja('#4f8a3a'); INOX = boja('#c3c7c9')


def krilo_f(d, u0, u1, v0, v1, H, krov=KRILO_F):
    """niže bijelo krilo sa smeđim soklom, bijelim vijencem i ravnim krovom; vraća (a, b, cu, cv)"""
    a, b, cu, cv = (u1 - u0) / 2, (v1 - v0) / 2, (u0 + u1) / 2, (v0 + v1) / 2
    d.tijelo(a, b, -2.2, 0.7, SOKL_F, cu, cv)
    d.tijelo(a, b, 0.7, H, KREC, cu, cv)
    d.vijenac(a, b, H, 0.4, KREC, 0.3, cu, cv)
    d.tijelo(a - 0.15, b - 0.15, H + 0.4, H + 0.52, KREC, cu, cv, vrh=krov)
    return a, b, cu, cv


def fajtovci(d, h_at):
    """džamija generala Mehmeda Alagića (Google satelit, Street View i fotografije): bijelo stepenasto tijelo
    sa sivozelenom rebrastom kupolom na osmougaonom tamburu, niža krila s lučnim prozorima, visoka munara s
    dvije šerefe na sjeverozapadu i istočni ulaz; na jugoistoku turbe generala, otvorena rešetkasta kupola na
    četiri mermerna stuba. Procjena su visine i prozori na sjevernoj strani."""
    # središnje tijelo u dvije etaže
    d.tijelo(11.0, 9.4, -2.2, 0.7, SOKL_F, -3.2, -1.4)
    d.tijelo(11.0, 9.4, 0.7, 8.4, KREC, -3.2, -1.4)
    d.vijenac(11.0, 9.4, 8.4, 0.45, KREC, 0.35, -3.2, -1.4)
    d.tijelo(10.8, 9.2, 8.85, 9.0, KREC, -3.2, -1.4, vrh=RAVNI_F)
    d.tijelo(8.0, 8.0, 9.0, 10.5, KREC, -0.8, 0.0)
    d.vijenac(8.0, 8.0, 10.5, 0.35, KREC, 0.3, -0.8)
    d.tijelo(7.8, 7.8, 10.85, 10.95, KREC, -0.8, vrh=RAVNI_F)
    for strana, br in (('desno', 4), ('iza', 3), ('ulaz', 3)):       # dva reda lučnih prozora
        f = d.lice(strana, 11.0, 9.4, -3.2, -1.4)
        for i in range(br):
            sj = (i - (br - 1) / 2) * 3.6
            f.prozor(sj, 1.5, 1.5, 1.7, SMEDJA, rub=0.12)
            f.prozor(sj, 5.6, 1.3, 1.1, SMEDJA, rub=0.12)
    # tambur s prozorima, velika kupola i alem
    d.valjak(0, 0, 6.9, 6.9, 10.9, 12.4, KREC, 8, vrh=KRILO_F, faza=math.pi / 8)
    for i in range(8):
        an = i * math.tau / 8
        for pomak in (-1.1, 0.0, 1.1):
            d.kvadar(math.cos(an) * 6.38 - math.sin(an) * pomak, math.sin(an) * 6.38 + math.cos(an) * pomak,
                     11.25, 0.34, 0.34, 0.75, STAKLO)
    d.valjak(0, 0, 6.7, 6.5, 12.4, 12.75, KRILO_F, 24)
    d.kupola(0, 0, 6.35, 12.75, KUPOLA_F, 0.78, 28, REBRA_F)
    # južno krilo prema cesti: tri velika lučna prozora i tri male kupole
    a, b, cu, cv = krilo_f(d, 7.8, 15.4, -11.0, 3.0, 5.0)
    f = d.lice('iza', a, b, cu, cv)
    for sj in (-4.2, 0.0, 4.2): f.prozor(sj, 1.3, 2.7, 1.6, SMEDJA, rub=0.18)
    f = d.lice('desno', a, b, cu, cv)
    for sj in (-1.6, 1.6): f.prozor(sj, 1.3, 1.4, 1.6, SMEDJA, rub=0.14)
    f = d.lice('lijevo', a, b, cu, cv)
    f.vrata(0.0, 1.4, 2.0, SMEDJA, KREC, False)
    for sv in (-6.5, -4.0, -1.5):
        d.valjak(11.6, sv, 0.75, 0.75, 5.5, 5.8, KREC, 8, vrh=KRILO_F)
        d.kupola(11.6, sv, 0.7, 5.8, KUPOLA_F, 0.8, 10, alem=False)
    # istočno krilo s četiri male kupole i ulazom
    a, b, cu, cv = krilo_f(d, -14.4, 7.4, 8.0, 13.8, 4.6)
    f = d.lice('lijevo', a, b, cu, cv)                              # s raste prema sjeveru (-u)
    for sj in (-1.0, 3.0, 7.0): f.prozor(sj, 1.2, 1.7, 1.5, SMEDJA, rub=0.14)
    d.lice('iza', a, b, cu, cv).prozor(0.0, 1.2, 2.0, 1.6, SMEDJA, rub=0.14)
    for su in (-10.0, -6.0, -2.0, 2.0):
        d.valjak(su, 11.2, 0.75, 0.75, 5.1, 5.4, KREC, 8, vrh=KRILO_F)
        d.kupola(su, 11.2, 0.7, 5.4, KUPOLA_F, 0.8, 10, alem=False)
    # ulaz: nadstrešnica na stubu, dvokrilna drvena vrata i ploča s natpisom iznad njih
    f = d.lice('lijevo', a, b, cu, cv)
    f.vrata(-7.2, 2.4, 2.5, DRVO, KREC, False)
    f.blok(-7.2, 3.0, 3.4, 0.1, 0.55, boja('#8e9296'))
    d.tijelo(3.2, 1.3, 3.8, 4.4, KREC, 3.7, 15.1, vrh=KRILO_F)
    for su in (0.8, 6.6): d.kvadar(su, 16.0, -0.4, 0.4, 0.4, 4.3, KREC)
    # sjeverno krilo (mekteb) s dva reda prozora
    a, b, cu, cv = krilo_f(d, -20.2, -14.2, -11.0, 13.6, 5.2)
    prozori(d, a, b, [(1.3, 1.4, False)], SMEDJA, 2.8, cu, cv, ('ulaz', 'desno', 'lijevo'))
    prozori(d, a, b, [(3.4, 1.0, False)], SMEDJA, 2.8, cu, cv, ('ulaz',))
    # munara s dvije šerefe, na sjeverozapadnom uglu tijela
    d.munara(-10.4, -7.8, 29.0, 1.15, [19.0, 24.0], 6.2, KREC, ograda=boja('#e2e2de'), siljak=boja('#7d848b'), baza_h=9.5)
    d.alem(-10.4, -7.8, 35.2, 1.2)
    turbe(d, h_at)
    dvoriste_f(d, h_at)


def turbe(d, h_at):
    """turbe generala Mehmeda Alagića: četiri mermerna stuba koji se sužavaju, prošupljena rešetkasta kupola,
    bijeli nišan, mezar pod cvijećem, hromirana ograda i table na zidu džamije"""
    u0, v0, r = 11.6, 6.2, 2.0
    d.kvadar(u0, v0, -1.2, 5.2, 5.2, 1.45, boja('#5d6064'))          # postolje
    d.kvadar(u0, v0, 0.25, 3.9, 3.9, 0.06, TRAVA_F)
    ugl = [(u0 - r, v0 - r), (u0 + r, v0 - r), (u0 + r, v0 + r), (u0 - r, v0 + r)]
    for su, sv in ugl:
        d.valjak(su, sv, 0.42, 0.24, 0.25, 4.4, MERMER, 4, vrh=MERMER)
    def greda(p, q, deb=0.22):                                       # tanka greda kao niz kutijica
        for i in range(13):
            t = i / 12
            d.kvadar(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t,
                     deb, deb, deb, RESETKA)
    vrh = (u0, v0, 5.6)
    for i in range(4):                                               # lučni rubovi i rebra do vrha
        a, b = ugl[i], ugl[(i + 1) % 4]
        sred = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 5.0)
        greda((a[0], a[1], 4.3), sred); greda(sred, (b[0], b[1], 4.3))
        greda(sred, vrh)
        pola = (u0 + (a[0] - u0) * 0.5, v0 + (a[1] - v0) * 0.5, 5.15)
        greda((a[0], a[1], 4.3), pola); greda(pola, vrh)
        for t in (0.33, 0.66):                                       # mreža u kupoli
            p = (a[0] + (u0 - a[0]) * t, a[1] + (v0 - a[1]) * t, 4.3 + 1.3 * t)
            q = (b[0] + (u0 - b[0]) * t, b[1] + (v0 - b[1]) * t, 4.3 + 1.3 * t)
            greda(p, q, 0.15)
    d.alem(u0, v0, 5.65, 0.7)
    # bijeli nišan zaobljenog vrha s tamnim natpisom i mezar pod cvijećem
    d.kvadar(u0 - 1.0, v0, 0.3, 0.3, 0.62, 1.75, MERMER)
    d.valjak(u0 - 1.0, v0, 0.31, 0.1, 2.05, 2.4, MERMER, 8, vrh=MERMER)
    for h in (1.55, 1.3, 1.1, 0.9): d.kvadar(u0 - 0.84, v0, h, 0.04, 0.4, 0.07, RESETKA)
    for i in range(14):
        boje = (boja('#e8e6e2'), boja('#c0392b'), boja('#e8b23a'), boja('#3f7a34'))
        d.kvadar(u0 - 0.35 + (i % 5) * 0.34, v0 - 0.4 + (i // 5) * 0.38, 0.3, 0.28, 0.3, 0.22, boje[i % 4])
    # hromirana ograda s tri strane; ulaz sa sjevera uz zid
    for (au, av), (bu, bv) in (((u0 + 2.5, v0 - 2.5), (u0 + 2.5, v0 + 2.5)), ((u0 - 2.5, v0 + 2.5), (u0 + 2.5, v0 + 2.5)),
                               ((u0 - 2.5, v0 - 2.5), (u0 + 2.5, v0 - 2.5))):
        for i in range(9):
            t = i / 8
            d.kvadar(au + (bu - au) * t, av + (bv - av) * t, 0.25, 0.07, 0.07, 1.0, INOX)
        d.kvadar((au + bu) / 2, (av + bv) / 2, 1.25, abs(bu - au) + 0.08, abs(bv - av) + 0.08, 0.08, INOX)
    # bijele table na zidu iza turbeta
    for sv in (4.6, 6.3):
        d.kvadar(7.92, sv, 1.7, 0.1, 1.5, 2.0, boja('#f6f5f1'))
        d.kvadar(7.99, sv, 2.0, 0.04, 1.1, 0.9, boja('#9aa7b0'))


def dvoriste_f(d, h_at):
    """popločan plato, bijela metalna ograda prema cesti, stepenice do trotoara, jarbol i drveće u žardinjerama"""
    ploce(d, h_at, -23.0, 19.0, -13.5, 17.5)
    ploce(d, h_at, 19.0, 24.5, 1.0, 4.4)
    bijela = boja('#e9e7e0')

    def tlo(u, v):
        p = d.p(u, v, 0); return h_at(p[0], -p[1]) - d.z0

    def ograda_mreza(p, q):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / 0.45))
        for i in range(n + 1):
            u, v = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
            h = tlo(u, v)
            stub = i % 5 == 0
            d.kvadar(u, v, h - 0.2, 0.22 if stub else 0.07, 0.22 if stub else 0.07, 1.9 if stub else 1.65, bijela)
            if i < n:
                mu, mv = u + (q[0] - p[0]) / n / 2, v + (q[1] - p[1]) / n / 2
                du, dv = abs(q[0] - p[0]) / n + 0.04, abs(q[1] - p[1]) / n + 0.04
                for z in (0.6, 1.2): d.kvadar(mu, mv, h + z, max(du, 0.06), max(dv, 0.06), 0.07, bijela)
    ograda_mreza((19.0, -13.5), (19.0, 1.0))
    ograda_mreza((19.0, 4.4), (19.0, 17.5))
    ograda_mreza((19.0, 17.5), (-2.0, 17.5))
    h0, h1 = tlo(19.0, 2.7), tlo(24.5, 2.7)
    for i in range(10):                                              # stepenice s rukohvatom
        t = (i + 0.5) / 10
        d.kvadar(19.0 + 5.5 * t, 2.7, h0 + (h1 - h0) * t - 0.5, 0.56, 3.2, 0.78, boja('#6a6d70'))
    for sv in (1.1, 4.3):
        for i in range(6):
            t = i / 5
            d.kvadar(19.0 + 5.5 * t, sv, h0 + (h1 - h0) * t, 0.09, 0.09, 1.2, INOX)
        for i in range(20):
            t = i / 19
            d.kvadar(19.0 + 5.5 * t, sv, h0 + (h1 - h0) * t + 1.15, 0.32, 0.07, 0.07, INOX)
    # jarbol sa zastavom: bijela s plavim grbom
    d.kvadar(17.4, 10.2, 0.0, 0.13, 0.13, 7.5, INOX)
    d.kvadar(17.4, 11.1, 5.9, 0.05, 1.7, 1.45, bijela)
    d.kvadar(17.4, 11.1, 6.15, 0.08, 0.7, 0.95, boja('#1f4a9c'))
    for u, v, r in ((17.0, 14.8, 1.5), (17.2, -10.5, 1.2), (17.2, -6.0, 1.0)):
        h = tlo(u, v)
        d.kvadar(u, v, h, 0.3, 0.3, 1.2, DRVO)
        d.kupola(u, v, r, h + 1.0, boja('#4f8a3a'), 1.3, 10, alem=False)
