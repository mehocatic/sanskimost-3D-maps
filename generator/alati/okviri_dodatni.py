"""Dodatni objekti za zlatni okvir na /mapa: oni koji nisu u generator/config/objekti.json (ostrva općine,
sportski i trgovački objekti, parkovi, pumpe, mostovi).

python generator/alati/okviri_dodatni.py
Izlaz: public/mapa/objekti-dodatni.json (isti oblik kao objekti.json; objekat s istim id-om zamjenjuje osnovni).

Mjere su iz Blender scena ostrva i grada (kutije izmjerene oko modela) i iz OpenStreetMap tlocrta
(generator/build/grad/podaci.json). Koordinate su svjetske: x, y (= -z lokalnih), a z i v su visina tla i vrha.
Tlocrt pravokutnika zadan je kao (x0, y0, x1, y1); 'v' je visina vrha okvira, ne mora biti visina modela.
"""
import json, math, os

KOR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IZLAZ = os.path.join(KOR, 'public', 'mapa', 'objekti-dodatni.json')
PODACI = os.path.join(KOR, 'generator', 'build', 'grad', 'podaci.json')
OSM = {}
if os.path.exists(PODACI):
    _p = json.load(open(PODACI, encoding='utf-8'))
    for vrsta in ('areas', 'buildings', 'roads'):
        for b in _p[vrsta]:
            OSM[b['id']] = [(x, -z) for x, z in b['points']]


def rect(x0, y0, x1, y1, pad=0.0):
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def okrenut(cx, cy, ugao, du, dv):
    """pravokutnik oko (cx, cy), duljine du uz smjer ugla (stepeni od istoka, suprotno kazaljci) i širine dv"""
    c, s = math.cos(math.radians(ugao)), math.sin(math.radians(ugao))
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((-du / 2, -dv / 2), (du / 2, -dv / 2), (du / 2, dv / 2), (-du / 2, dv / 2))]


def pojas(linija, sirina):
    """linija -> ploha zadane širine (kao pojas() u generator/blender/objekti.py)"""
    lijevo, desno = [], []
    for i, p in enumerate(linija):
        a, b = linija[max(i - 1, 0)], linija[min(i + 1, len(linija) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        n = (-(b[1] - a[1]) / d * sirina / 2, (b[0] - a[0]) / d * sirina / 2)
        lijevo.append((p[0] + n[0], p[1] + n[1])); desno.append((p[0] - n[0], p[1] - n[1]))
    return lijevo + desno[::-1]


def osm(i):
    if i not in OSM: raise SystemExit(f'nema OSM tlocrta {i}')
    p = OSM[i]
    return p[:-1] if len(p) > 2 and p[0] == p[-1] else p


def ob(id_, naziv, vrsta, dijelovi, opis='', pretraga=None):
    """dijelovi: lista (tlocrt, tlo, vrh)"""
    o = {'id': id_, 'naziv': naziv, 'vrsta': vrsta, 'opis': opis,
         'dijelovi': [{'p': [[round(x, 1), round(y, 1)] for x, y in p], 'z': z, 'v': v} for p, z, v in dijelovi]}
    if pretraga: o['pretraga'] = pretraga
    return o


# ---- Sasina: crkva, osa lađe 60 stepeni od sjevera (generator/opcina/crkva_sasina.py) --------------------------------
SASINA = (5642.2, 3573.5)
SAS_UGAO = 90 - 60
# ---- Mulež: linija stijene s via ferratom (GLAVNA u generator/opcina/mulez.py), x, z lokalno -> y = -z ----------------
FERATA = [(11466, 13590), (11492, 13611), (11516, 13630), (11529, 13642), (11540, 13665), (11538, 13696), (11527, 13722),
          (11512, 13745), (11531, 13755), (11556, 13774), (11560, 13790), (11549, 13802), (11539, 13810), (11553, 13826),
          (11552, 13852), (11537, 13876), (11533, 13893), (11511, 13914), (11494, 13936), (11502, 13952)]
# most u Vrhpolju: segment preko Sane duž osi mosta
VM = ((5439.4, -8710), (5527.6, -8480))

PRIRODA, SPOMEN, ZNAM = 'Priroda', 'Spomen-mjesto', 'Znamenitost'
OBJEKTI = [
    # --- navigacija: ostrva općine --------------------------------------------------------------------------------
    ob('blihe', 'Vodopad Blihe', PRIRODA, [(rect(-11243, 2425, -11125, 2515), 143, 223)]),
    ob('slapovi-sanice', 'Slapovi Sanice', PRIRODA, [(rect(5318, -9811, 5366, -9555), 19, 27)]),
    ob('bobijasko-oko', 'Bobijaško oko', PRIRODA, [(rect(-16133, -7264, -16057, -7152), 216, 236)]),
    ob('dabarska', 'Dabarska pećina', PRIRODA, [(rect(-2350, -6428, -2214, -6271), 32, 117)]),
    ob('hrustovacka', 'Hrustovačka pećina', PRIRODA, [(rect(2617, -10489, 2689, -10452), 87, 115)]),
    ob('kerkezova', 'Kerkezova pećina', PRIRODA, [(rect(-20399, -2050, -20375, -2019, 3), 286, 298)]),
    ob('dvogrla', 'Pećina Dvogrla', PRIRODA, [(rect(-5426, -12981, -5389, -12960, 3), 483, 496)]),
    ob('celic', 'Čelić pećina', PRIRODA, [(rect(-5872, -11777, -5844, -11746, 3), 593, 606)]),
    ob('japra-izvor', 'Izvor Japre', PRIRODA, [(rect(-21024, 1110, -20862, 1210), 261, 303)]),
    ob('korcanica', 'Korčanica', SPOMEN, [(rect(-18136, -8856, -18096, -8826), 706, 728)]),
    ob('mulez', 'Via ferrata Mulež', PRIRODA, [(pojas([(x, -z) for x, z in FERATA], 18), 623, 822)],
       'Via ferrata uz stijene iznad kanjona Sane, s visećim mostom između dvije stijenske kule.', 'Via ferrata Mulež'),
    ob('tvrdjava-kamengrad', 'Stari grad Kamengrad', ZNAM, [(rect(-8255, 1352, -8164, 1426), 193, 254)]),
    ob('musala-kamengrad', 'Musala u Kamengradu', 'Vjerski objekat', [(rect(-7520, 2097, -7504, 2112, 3), 54, 66)]),
    ob('jama-zvecarka', 'Jama Zvečarka', SPOMEN, [(rect(-25093, 1117, -25063, 1160), 334, 343)]),
    ob('hrastova-glavica', 'Hrastova glavica', SPOMEN, [(rect(-14357, 8642, -14348, 8651, 4), 279, 285)]),
    ob('hrustovo', 'Spomen-obilježje u Hrustovu', SPOMEN, [(rect(4015, -10271, 4027, -10259, 4), 94, 105)]),
    ob('vrhpolje', 'Spomenik u Vrhpolju', SPOMEN, [(rect(6410, -10810, 6430, -10790), 107, 116)]),
    ob('vrhpolje-most', 'Spomenik na mostu u Vrhpolju', SPOMEN, [(pojas(list(VM), 11), 16, 26)]),
    ob('vrhpolje-mezarje', 'Šehidsko mezarje Vrhpolje', 'Mezarje', [(rect(5203, -9125, 5306, -8994), 26, 34)]),
    ob('sasina', 'Crkva Rođenja Blažene Djevice Marije u Sasini', 'Vjerski objekat',
       [(okrenut(SASINA[0], SASINA[1], SAS_UGAO, 26, 12), 90.0, 112.0)], 'Katolička crkva u Sasini sa župnim dvorištem i grobljem.', 'Crkva u Sasini'),
    # --- bez navigacije: škole, sport ------------------------------------------------------------------------------
    ob('os-vrhpolje', 'Osnovna škola Vrhpolje', 'Škola', [(rect(5352, -9077, 5501, -9030), 28, 38)]),
    ob('os-skender-kulenovic', 'Osnovna škola „Skender Kulenović“', 'Škola', [(rect(-7308, 2208, -7224, 2319), 48, 58)]),
    ob('igraliste-vrhpolje', 'Igralište u Vrhpolju', 'Sport', [(rect(6418, -10848, 6462, -10785), 107, 110)]),
    ob('src-mahala', 'Sportski centar OŠ „Mahala“', 'Sport', [(rect(92, -1296, 267, -1205), 2.4, 6.0)],
       'Stadion s atletskom stazom, rukometni i teniski teren uz školu.'),
    ob('stadion', 'Stadion Podgrmeč', 'Sport', [(osm('w226624054'), 0.4, 9.0)], 'Stadion s tribinama, pomoćnim terenom i okolnim zelenilom.', 'Stadion Podgrmeč'),
    ob('partizan', 'Igralište Partizan', 'Sport', [(rect(183, -139, 283, -58), -3.3, 8.0)]),
    ob('hipodrom', 'Hipodrom i bazeni', 'Sport', [(rect(937, -2538, 1328, -2163), 2.7, 6.0)]),
    ob('olimpija', 'Bazeni Olimpija', 'Sport', [(rect(-3217, 438, -3045, 562), 13.6, 22.0)]),
    ob('kort', 'KORT', 'Objekat', [(rect(412, -195, 524, -104), 0.6, 8.0)]),
    # --- trgovine, trgovi, pijaca ----------------------------------------------------------------------------------
    ob('pijaca', 'Pijaca u Mahali', 'Trgovina', [(rect(-172, -420, -125, -390), 2.5, 9.9), (rect(-162, -449, -113, -403), 1.1, 5.6)],
       'Natkrivena tržnica i tezge stare pijace kod Plaze.'),
    ob('trg-ljiljana', 'Trg ljiljana', 'Trg', [(rect(-46, -218, 70, -125), -1.0, 1.8)], 'Kružni tok s ljiljanom od cvijeća, park i fontana kod Pošte.'),
    ob('seja', 'Trgovina SEJA', 'Trgovina', [(rect(-1974, 263, -1886, 367), 7.9, 17.4)]),
    ob('tehnomobil', 'Tehnomobil', 'Trgovina', [(rect(-560, 70, -392, 170), 1.0, 14.0)]),
    ob('westal', 'Westal', 'Trgovina', [(rect(333, -552, 512, -398), 0.2, 12.8)]),
    ob('milksan', 'Milk-San', 'Trgovina', [(rect(-230, 103, -100, 190), -1.1, 8.5)]),
    ob('sup', 'ŠUP', 'Trgovina', [(rect(-181, 30, -95, 128), -1.7, 10.1)]),
    ob('remus', 'REMUS', 'Proizvodnja', [(rect(-1929, 160, -1700, 430), 7.2, 18.6)]),
    ob('cat-deluxe', 'CAT Deluxe i Vita Nova', 'Trgovina', [(rect(-1750, 469, -1560, 534), 5.6, 16.0)]),
    ob('pekara-klas', 'Pekara Klas i voćara', 'Trgovina', [(rect(-209, -336, -193, -318), 1.9, 11.6)]),
    ob('sparkasse', 'Sparkasse i BBI', 'Banka', [(rect(-252, -281, -224, -248), 1.6, 11.3)]),
    # --- benzinske pumpe -------------------------------------------------------------------------------------------
    ob('pumpa-ina', 'Benzinska pumpa INA', 'Benzinska pumpa', [(rect(-948, 127, -891, 158), 3.5, 11.9)]),
    ob('pumpa-ep', 'Benzinska pumpa EP', 'Benzinska pumpa', [(rect(-523.5, -1184, -481.6, -1143), 3.1, 11.6)]),
    ob('pumpa-prodist', 'Benzinska pumpa Prodist', 'Benzinska pumpa', [(rect(580, -2150.6, 624.3, -2106.3), 4.3, 12.6)]),
    ob('pumpa-cavkunovic', 'Benzinska pumpa Čavkunović', 'Benzinska pumpa', [(rect(472.9, -491, 497, -465), 0.8, 8.8)]),
    ob('pumpa-cat', 'Benzinska pumpa CAT', 'Benzinska pumpa', [(rect(-1775.7, 502, -1728.7, 549.5), 7.1, 15.8)]),
    ob('pumpa-hifa', 'HIFA Petrol', 'Benzinska pumpa', [(rect(290, 225, 322, 270), -0.3, 9.9)]),
    # --- mostovi (OSM linije kolovoza, širina s trotoarima) ----------------------------------------------------------
    ob('masinski-most', 'Mašinski most', 'Most', [(pojas(OSM.get('w77938267', [(0, 0), (1, 1)]), 8), -4.5, 10.0)]),
    ob('karica-most', 'Karića most', 'Most', [(pojas(OSM.get('w77938269', [(0, 0), (1, 1)]), 11.5), -4.5, 3.5)]),
    ob('capljanski-most', 'Čapljanski most', 'Most', [(pojas(OSM.get('w165012206', [(0, 0), (1, 1)]), 12.5), -2.6, 4.0)]),
    # --- parkovi ---------------------------------------------------------------------------------------------------
    ob('park-hamzibegova', 'Park kod Hamza-begove džamije', 'Park', [(osm('w77938276'), 2.6, 3.6)]),
    ob('park-zdena', 'Park uz Zdenu', 'Park', [(osm('w40699110'), -2.5, -1.3)]),
    ob('park-trg', 'Park kod Trga ljiljana', 'Park', [(osm('w1080814801'), -1.0, 0.2)]),
    ob('park-centar', 'Park u centru', 'Park', [(osm('w1081739682'), 0.3, 1.5)]),
    ob('park-kort', 'Park kod KORT-a', 'Park', [(osm('w207968017'), 0.5, 1.5)]),
    ob('park-kikic', 'Park kod škole „Hasan Kikić“', 'Park', [(osm('w227924209'), -1.5, -0.3)]),
]


# ---- stvarni obrisi modela (generator/alati/okviri_obrisi.py) umjesto pravokutnika ----------------------------------------
OBR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'okviri_obrisi.json'), encoding='utf-8'))


def O(kljuc, visina=None, dno=0.0, vrh=0.0):
    """dijelovi obrisa; visina = najviše toliko iznad tla (ravni objekti dobiju nisku ogradu), dno/vrh = pomak"""
    out = []
    for d in OBR[kljuc]:
        v = d['v'] + vrh if visina is None else min(d['v'], d['z'] + visina) + vrh
        out.append(([tuple(q) for q in d['p']], round(d['z'] + dno, 1), round(v, 1)))
    return out


def dijelovi_od(lista):
    return [{'p': [[round(x, 1), round(y, 1)] for x, y in p], 'z': z, 'v': v} for p, z, v in lista]


def zamijeni(id_, lista):
    for o in OBJEKTI:
        if o['id'] == id_:
            o['dijelovi'] = dijelovi_od(lista)
            return
    raise SystemExit('nema ' + id_)


def dodaj(*objekti):
    OBJEKTI.extend(objekti)


# ---- sela: zgrade zadane u lokalnom (u, v) koordinatnom sustavu džamije (generator/blender/dzamija_kit.py) ----------------
def kutija_uv(cx, cy, kibla, u0, u1, v0, v1):
    a = math.radians(90 - kibla); c, s = math.cos(a), math.sin(a)
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]


def omotac(tacke):
    P = sorted(set((round(x, 2), round(y, 2)) for x, y in tacke))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


# Fajtovci: središte kupole lok(44.789977, 16.513267), kibla 162; visina tla iz DEM-a oštrog sloja
FAJ = (-12150.3, 2591.2, 162.0, 209.4)
fx, fy, fk, fz = FAJ
faj_zgrada = omotac([q for r in ((-14.2, 7.8, -10.6, 3.2), (-14.2, 15.4, -11.0, 3.0), (-14.4, 7.4, 8.0, 13.8), (-20.2, -14.2, -11.0, 13.6))
                     for q in kutija_uv(fx, fy, fk, r[0], r[1], r[2], r[3])])
faj_turbe = kutija_uv(fx, fy, fk, 11.6 - 3.2, 11.6 + 3.2, 6.2 - 3.2, 6.2 + 3.2)
# Sasina: središte lađe lok(44.798837, 16.738469), osa 60 stepeni od sjevera, tlo iz DEM-a
SASINA = (5648.6, 3577.5)
dodaj(
    ob('dzamija-fajtovci', 'Džamija u Fajtovcima', 'Vjerski objekat', [(faj_zgrada, fz, fz + 14.0)],
       'Džamija generala Mehmeda Alagića u Fajtovcima.', 'Džamija u Fajtovcima'),
    ob('turbe-alagic', 'Turbe generala Mehmeda Alagića', 'Turbe', [(faj_turbe, fz, fz + 5.0)],
       'Turbe uz džamiju u Fajtovcima.'),
)
OBJEKTI[:] = [o for o in OBJEKTI if o['id'] != 'hipodrom']
zamijeni('sasina', [(okrenut(SASINA[0], SASINA[1], 90 - 60, 26, 12), 92.9, 109.0)])
zamijeni('os-vrhpolje', O('skola-vrhpolje', visina=10))

for id_, k, kw in [
    ('blihe', 'blihe', {}), ('slapovi-sanice', 'sanice', {}), ('bobijasko-oko', 'oko', {'vrh': -13}),
    ('hrustovacka', 'hrustovacka', {}), ('kerkezova', 'kerkezova', {}), ('dvogrla', 'dvogrla', {}), ('celic', 'celic', {}),
    ('japra-izvor', 'japra', {}), ('tvrdjava-kamengrad', 'stari-grad', {}), ('musala-kamengrad', 'musalla', {}),
    ('os-skender-kulenovic', 'skola-kamengrad', {'visina': 10}), ('vrhpolje-mezarje', 'mezarje', {'visina': 4}),
    ('seja', 'seja', {}), ('tehnomobil', 'tehnomobil', {'visina': 14}), ('westal', 'westal', {}), ('milksan', 'milksan', {}),
    ('sup', 'sup', {}), ('remus', 'remus', {'visina': 14}), ('cat-deluxe', 'cat', {'visina': 14}), ('sparkasse', 'sparkasse', {}),
    ('pumpa-ina', 'pumpa-ina', {}), ('pumpa-ep', 'pumpa-ep', {}), ('pumpa-prodist', 'pumpa-prodist', {}),
    ('pumpa-cavkunovic', 'pumpa-cavkunovic', {}), ('pumpa-cat', 'pumpa-cat', {}), ('pumpa-hifa', 'hifa', {}),
    ('stadion', 'stadion', {'visina': 7}), ('partizan', 'partizan', {'visina': 5}), ('kort', 'kort', {'visina': 8}),
    ('olimpija', 'olimpija', {'visina': 8}),
    ('masinski-most', 'masinski', {'visina': 9, 'dno': -1.0}), ('karica-most', 'karica', {'dno': -1.0, 'vrh': 0.8}),
    ('capljanski-most', 'capljanski', {'dno': -1.0, 'vrh': 0.8}),
]:
    zamijeni(id_, O(k, **kw))
# hipodrom (staza) i bazeni su dva objekta; trava staze je niska
dodaj(ob('hipodrom', 'Hipodrom', 'Sport', [(p, z, v) for p, z, v in O('hipodrom', visina=2)], 'Konjička staza s tribinom.'),
      ob('bazeni-hipodrom', 'Bazeni uz hipodrom', 'Sport', [(p, z, v) for p, z, v in O('bazeni', visina=9)], 'Bazeni i pripadajući parking.'))
dodaj(ob('spomenik-kamengrad', 'Spomenik osmanskim šehidima u Kamengradu', SPOMEN, [(p, z, v) for p, z, v in O('spomenik-kamengrad', visina=16)],
         'Obelisk s platoom i tribinama kod Kamengrada.'))
zamijeni('pijaca', O('pijaca', visina=7))
def prsten(i, siri):
    """zatvorena OSM cesta (kružni tok) raširena za pola širine kolovoza"""
    P = OSM[i][:-1]
    cx, cy = sum(x for x, _ in P) / len(P), sum(y for _, y in P) / len(P)
    out = []
    for x, y in P:
        l = math.hypot(x - cx, y - cy) or 1
        out.append((x + (x - cx) / l * siri, y + (y - cy) / l * siri))
    return out


zamijeni('trg-ljiljana', [(prsten('w207515309', 4.0), -1.0, 1.0)])
SRC = O('src-stadion', visina=3)
zamijeni('src-mahala', SRC + [(osm('w226889078'), SRC[0][1], SRC[0][1] + 2.0), (osm('w1564983609'), SRC[0][1], SRC[0][1] + 2.0)])
zamijeni('dabarska', [(rect(-2256, -6300, -2256, -6300, 24), 30.0, 56.0)])   # samo ulaz u pećinu (OSM cave_entrance), ne cijela litica
OBJEKTI[:] = [o for o in OBJEKTI if o['id'] != 'park-trg']


# ======================== drugi krug: priroda, memorijali, trgovine, firme, zgrade ==========================
import numpy as np


def krug(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def prosiri(p, m):
    """poligon pomaknut od težišta za m metara (za izbočene oblike)"""
    cx, cy = sum(x for x, _ in p) / len(p), sum(y for _, y in p) / len(p)
    out = []
    for x, y in p:
        l = math.hypot(x - cx, y - cy) or 1
        out.append((x + (x - cx) / l * m, y + (y - cy) / l * m))
    return out


def omotac_(tacke):
    P = sorted(set((round(x, 2), round(y, 2)) for x, y in tacke))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


# visina tla u gradu (centar_teren.npz je već bez ZR)
_T = os.path.join(KOR, 'generator', 'build', 'grad', 'centar_teren.npz')
_DEM = np.load(_T) if os.path.exists(_T) else None


def zg(x, y, nema=3.0):
    if _DEM is None: return nema
    i = int(round((-y - float(_DEM['z0'])) / float(_DEM['korak']))); j = int(round((x - float(_DEM['x0'])) / float(_DEM['korak'])))
    H = _DEM['Hc']
    if 0 <= i < H.shape[0] and 0 <= j < H.shape[1] and np.isfinite(H[i, j]): return float(H[i, j])
    return nema


_BLD = {b['id']: b for b in json.load(open(PODACI, encoding='utf-8'))['buildings']} if os.path.exists(PODACI) else {}


def zgrade_osm(id_, naziv, vrsta, osm_ids, opis='', pretraga=None, visina=None, hull=False):
    """okvir iz OSM tlocrta zgrada; visinu daje OSM (ili visina)"""
    dijelovi = []
    for i in osm_ids:
        p = osm(i); cx = sum(x for x, _ in p) / len(p); cy = sum(y for _, y in p) / len(p)
        z = zg(cx, cy); h = visina or _BLD[i].get('height', 8.0)
        dijelovi.append((p, round(z, 1), round(z + h, 1)))
    if hull and len(dijelovi) > 1:
        z = min(d[1] for d in dijelovi); v = max(d[2] for d in dijelovi)
        dijelovi = [(omotac_([q for d in dijelovi for q in d[0]]), z, v)]
    return ob(id_, naziv, vrsta, dijelovi, opis, pretraga)


def iz_obrisa(id_, naziv, vrsta, kljuc, opis='', pretraga=None, visina=None, dio=None):
    d = O(kljuc, visina=visina)
    if dio is not None: d = [d[dio]]
    return ob(id_, naziv, vrsta, d, opis, pretraga)


# --- priroda i memorijali ------------------------------------------------------------------------------------------
# Bobijaško oko: krug oko cijelog bazena i litice
zamijeni('bobijasko-oko', [(krug(-16090, -7241, 52), 214.0, 226.0)])
# Slapovi Sanice: jedan okvir oko cijelog sektora slapova
_s = O('sanice')
zamijeni('slapovi-sanice', [(prosiri(omotac_([q for p, _, _ in _s for q in p]), 7), _s[0][1] - 1, _s[0][2] + 1)])
# Jama Zvečarka: samo paviljon i njegova neposredna okolina
_z = O('zvecarka', visina=9)
zamijeni('jama-zvecarka', [(prosiri(_z[0][0], 3), _z[0][1], _z[0][2])])
# Kljevačko vrelo (OSM natural=spring, generator/opcina/hrustovacka.py)
dodaj(ob('kljevacko-vrelo', 'Kljevačko vrelo', PRIRODA, [(krug(2596, -10214, 13), 45.0, 54.0)], 'Izvor ispod Hrustovačke pećine.'))
# spomenik na mostu u Vrhpolju: samo betonska skulptura s jarbolom, ne cijeli most
_v = O('vrhpolje-spomenik', visina=10)
# skulptura s jarbolom: SP = rel(32, -69) u generator/opcina/vrhpolje_most.py (središte ostrva iz osi mosta)
pass
# Korčanica: spomenik s bazenom i napušteni hotel kao jedan objekat
_h = [(-18062, -8474), (-18046, -8517), (-18064, -8524), (-18080, -8481)]
for o_ in OBJEKTI:
    if o_['id'] == 'korcanica':
        o_['naziv'] = 'Korčanica'
        o_['opis'] = 'Spomenik i napušteni planinski hotel.'
        o_['dijelovi'].append({'p': [[x, y] for x, y in prosiri(_h, 2)], 'z': 700.0, 'v': 720.0})
# Rimski (Ćemerlija) most u Starom Majdanu
dodaj(ob('rimski-most', 'Rimski most', ZNAM, [(okrenut(-4896.4, 6800, 0, 11, 17), 33.0, 39.0)], 'Kameni most preko Gračanice u Starom Majdanu.'))
# Mala Venecija: cijeli niz mostića i zidova uz kanal
dodaj(iz_obrisa('mala-venecija', 'Mala Venecija', ZNAM, 'venecija', 'Kanal s mostićima uz Sanu.', visina=3))

# --- javne zgrade i trgovine -----------------------------------------------------------------------------------------
dodaj(
    zgrade_osm('policija', 'Policijska stanica', 'Javna ustanova', ['w1080917692']),
    zgrade_osm('sud', 'Općinski sud', 'Javna ustanova', ['w1080811899']),
    zgrade_osm('bingo', 'Bingo', 'Trgovina', ['w509621747']),
    zgrade_osm('mega-centar', 'Mega Centar', 'Trgovina', ['w731722141', 'w509629132']),
)
KORZO = {    # samo stvarne firme; izmišljene opisne nazive iz konfiguracije ne treba prikazivati
    'w1081822605': 'Camel', 'w959149546': 'dm drogerie', 'w510374623': 'Rent a quad',
    'w510101792': 'Dr. Bego', 'w1081822582': 'GameZone', 'w1081824428': 'La Scala caffe',
    'w387998907': 'Hotel Centar', 'w387998908': 'Kino Sana',
}
for oid, ime in KORZO.items():
    if oid in _BLD:
        dodaj(zgrade_osm('korzo-' + oid, ime, ZNAM if ime in ('Hotel Centar', 'Kino Sana') else ('Diskoteka' if ime == 'Camel' else 'Trgovina'), [oid]))
FIRME = {
    'w1082298662': 'Sana Metall', 'w686399794': 'Vrhpolje promet', 'w686399788': 'Svijet keramike', 'w1082295687': 'Autocentar Kukavica',
    'w686399779': 'GAT', 'w1082298687': 'GAT hala', 'w686399777': 'Alagić A car servis', 'w686404063': 'KemoDoors',
    'w686404065': 'Poljoprivredna apoteka Eše', 'w686404066': 'ADLES montažne kuće', 'w686404067': 'Zlatni med', 'w686399785': 'Javor',
    'w686399784': 'Ferro Plast Pro', 'w686399787': 'Kromex', 'w1082298686': 'Car Industries KFZ Bros', 'w1082298685': 'Betonara Seed',
    'w686399797': 'Bosnia Granit',
}
for oid, ime in FIRME.items():
    if oid in _BLD:
        dodaj(zgrade_osm('firma-' + oid, ime, 'Firma', [oid], 'Industrijska zona Šejkovača.' if oid != 'w686399797' else ''))
HALE = {'HIK': ['w1088476613'], 'Istracom': ['w1088476607'], 'Megacentar skladište': ['w722554620'], 'Velika hala': ['w722554624'],
        'Hala Zdena 1': ['w722554621'], 'Hala Zdena 2': ['w722554623'], 'Hala Zdena 3': ['w722554625'], 'Hala Zdena 4': ['w722554626'],
        'Hala Zdena 5': ['w722554627'], 'Hala Zdena 6': ['w1088476606'], 'Hala Zdena 7': ['w1088476612'], 'Hala Zdena 8': ['w1088476614']}
for ime, ids in HALE.items():
    if all(i in _BLD for i in ids):
        dodaj(zgrade_osm('hala-' + ime.lower().replace(' ', '-'), ime, 'Firma', ids, 'Industrijska zona Zdena.'))
# zgrade bez OSM tlocrta: obris modela
for id_, ime, kljuc, vrsta, vis in (
        ('sap', 'Stolarija SAP', 'sap', 'Firma', 16), ('cnc-lab', 'CNC LAB', 'cnc', 'Firma', 12), ('zlatna-jesen', 'Dom Zlatna jesen', 'zlatna-jesen', 'Javna ustanova', 18), ('palazzo', 'Palazzo', 'palazzo', 'Trgovina', 9),
        ('vkb-sarena', 'Šarena zgrada, 17. VKB', 'vkb-sarena', 'Stambena zgrada', 26), ('vkb-bijela', 'Bijela zgrada s lokalima, 17. VKB', 'vkb-bijela', 'Stambena zgrada', 22),
        ('vkb-siva', 'Siva novogradnja, 17. VKB', 'vkb-siva', 'Stambena zgrada', 28), ('vkb-gradnja', 'Zgrada u izgradnji, 17. VKB', 'vkb-gradnja', 'Stambena zgrada', 36),
        ('vkb-okrugla', 'Okrugla zgrada, 17. VKB', 'vkb-okrugla', 'Stambena zgrada', 12), ('vkb-novogradnja', 'Novogradnja, 17. VKB', 'vkb-novogradnja', 'Stambena zgrada', 28),
        ('zelena-zgrada', 'Zelena zgrada', 'zelena', 'Stambena zgrada', 26)):
    if kljuc and kljuc in OBR and OBR[kljuc]:
        OBJEKTI[:] = [o for o in OBJEKTI if o['id'] != id_]
        dodaj(iz_obrisa(id_, ime, vrsta, kljuc, visina=vis))
# hotel CAT Deluxe
for o_ in OBJEKTI:
    if o_['id'] == 'cat-deluxe': o_['naziv'] = 'Vita Nova'
dodaj(iz_obrisa('hotel-cat-deluxe', 'Hotel CAT Deluxe', 'Hotel', 'cat-hotel', visina=26))
# Korzo cijeli, zaglađen obris
dodaj(iz_obrisa('korzo', 'Korzo', ZNAM, 'korzo', 'Šetalište s trgovinama i kafićima.', visina=18))
# Hotel Centar je veći od jedne OSM zgrade: s aneksom, jedan zaglađen okvir
OBJEKTI[:] = [o for o in OBJEKTI if o['id'] != 'korzo-w387998907']
dodaj(zgrade_osm('hotel-centar', 'Hotel Centar', ZNAM, ['w387998907', 'w387998909'], hull=True))
# KORT: cijeli kompleks, sa halama iza i sa strane
_k = O('kort', visina=10)
_osm = [osm('w1081180660')]
zamijeni('kort', [(prosiri(omotac_([q for p, _, _ in _k for q in p] + [q for p in _osm for q in p]), 1.5), _k[0][1], _k[0][2])])
# zelena zgrada
for o_ in OBJEKTI:
    if o_['id'] == 'zelena-zgrada': o_['naziv'] = 'Fadingova zgrada'
# spomenik na mostu u Vrhpolju: samo modelirani spomenik s jarbolom
zamijeni('vrhpolje-most', [(rect(5526.0, -8536.0, 5526.0, -8536.0, 4.5), 22.0, 29.0)])


def main():
    out = [o for o in OBJEKTI if o['dijelovi']]
    json.dump(out, open(IZLAZ, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(out)} objekata -> {IZLAZ}')


if __name__ == '__main__':
    main()
