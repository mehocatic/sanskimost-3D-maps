"""Faza 2 - teren: visinska mreža tla, pokrivač tla i visinski profili cesta.

1. Copernicus DEM (površinski model: uključuje krovove i krošnje) se uzorkuje na mreži od
   'korak' metara i spušta za medijan razlike prema kontrolnim tačkama -> približno golo tlo.
2. Kontrolne tačke iz Street Viewa (generator/config/kontrolne-tacke.json) ispravljaju teren
   lokalno (Gaussova težina, 'radijus_ispravke'); daleko od tačaka ispravka nestaje.
3. Rijeka: korito ispod 'nivo_vode', obala se blago spušta prema vodi.
4. Ceste: profil uz osu ceste se izgladi i teren ispod ceste i trotoara se poravna s njim.

Izlaz: generator/build/<okvir>/teren.npz (H u m n. v., klase pokrivača) i ceste.json (profili).
"""
import heapq, math
import numpy as np
from scipy import ndimage
from matplotlib.path import Path
from zajedno import *
import mostovi as MO
import zidovi as ZI

k = konfig(); o = okvir(k); T = k['teren']
pod = citaj(izlaz(o['ime'], 'podaci.json'))
S = o.get('korak', T['korak']); x0, x1 = o['x']; z0, z1 = o['z']   # veći okviri imaju grublju mrežu
xs = np.arange(x0, x1 + S / 2, S); zs = np.arange(z0, z1 + S / 2, S)
X, Z = np.meshgrid(xs, zs)            # [red = z, kolona = x]

# --- 1. DEM -------------------------------------------------------------------------------
dem = citaj(putanja(k['izvori']['dem']))
Hd = np.array(dem['heights'], dtype=float).reshape(dem['rows'], dem['cols'])
# golo tlo: DEM vidi krovove i krošnje, pa uzimamo lokalni minimum (3 x 3 ćelije = 180 m),
# ali bez rijeke (inače bi obale propale do vode), pa izgladimo
_gx = dem['x0'] + np.arange(dem['cols']) * dem['step']; _gz = dem['z0'] + np.arange(dem['rows']) * dem['step']
_GX, _GZ = np.meshgrid(_gx, _gz); _P = np.c_[_GX.ravel(), _GZ.ravel()]
_voda = np.zeros(Hd.shape, bool)
for a in pod['areas']:
    if a['kind'] == 'water': _voda |= Path(a['points']).contains_points(_P).reshape(Hd.shape)
_tmp = np.where(_voda, np.inf, Hd)
_min = ndimage.minimum_filter(_tmp, size=3, mode='nearest')
_min = np.where(np.isinf(_min), Hd, _min)
Hd = np.where(_voda, Hd, ndimage.gaussian_filter(_min, 0.8))
def dem_at(x, z):
    fx = (np.asarray(x) - dem['x0']) / dem['step']; fz = (np.asarray(z) - dem['z0']) / dem['step']
    return ndimage.map_coordinates(Hd, [fz, fx], order=1, mode='nearest')
H = dem_at(X, Z)

# --- 2. kontrolne tačke -------------------------------------------------------------------------
kt = citaj(putanja(k['izvori']['kontrolne_tacke']))['tacke']
tlo = []
for t in kt:
    if t['vrsta'] != 'tlo': continue
    x, z = u_lokalno(k, t['lat'], t['lon']); tlo.append((x, z, t['a'] - T['visina_kamere_street_view'], t['opis']))
tx = np.array([p[0] for p in tlo]); tz = np.array([p[1] for p in tlo]); th = np.array([p[2] for p in tlo])
pomak = float(np.median(dem_at(tx, tz) - th))
H -= pomak
R = T['radijus_ispravke']
def gl(z, A=None):   # bilinearno iz mreže
    A = H if A is None else A
    return ndimage.map_coordinates(A, [(np.asarray(z[1]) - z0) / S, (np.asarray(z[0]) - x0) / S], order=1, mode='nearest')
def ispravi(A, R, krug=4):
    """Gaussova ispravka prema kontrolnim tačkama, ponovljena dok greška ne spadne."""
    for _ in range(krug):
        r_ = th - gl((tx, tz), A)
        num = np.zeros_like(A); den = np.full_like(A, 0.15)
        for x, z, r in zip(tx, tz, r_):
            w = np.exp(-((X - x) ** 2 + (Z - z) ** 2) / R ** 2); num += w * r; den += w
        A = A + num / den
    return A
res = th - gl((tx, tz))
log('DEM pomak prema tlu (krovovi/krošnje)', round(pomak, 2), 'm | odstupanje DEM-a na tačkama', np.round(res, 2).tolist())

# --- pokrivač tla -------------------------------------------------------------------------------
KLASE = {'trava': 0, 'voda': 1, 'park': 2, 'suma': 3, 'asfalt': 4, 'njiva': 5, 'groblje': 6,
         'igraliste': 7, 'cesta': 8, 'zgrada': 9, 'naselje': 10, 'pijesak': 11, 'makadam': 12}
POVRSINE = {'park': 'park', 'grass': 'park', 'forest': 'suma', 'parking': 'asfalt', 'paved': 'asfalt',
            'farmland': 'njiva', 'orchard': 'njiva', 'cemetery': 'groblje', 'pitch': 'igraliste',
            'residential': 'naselje', 'commercial': 'naselje', 'industrial': 'asfalt', 'sand': 'pijesak'}
P = np.c_[X.ravel(), Z.ravel()]
C = np.full(X.shape, KLASE['trava'], dtype=np.uint8)
def maska(poly):
    """tačke mreže unutar poligona; računa se samo u obuhvatu poligona (5000+ zgrada na velikoj mreži)"""
    a = np.asarray(poly, float); m = np.zeros(X.shape, bool)
    j0 = max(0, int((a[:, 0].min() - x0) / S)); j1 = min(X.shape[1], int((a[:, 0].max() - x0) / S) + 2)
    i0 = max(0, int((a[:, 1].min() - z0) / S)); i1 = min(X.shape[0], int((a[:, 1].max() - z0) / S) + 2)
    if i0 >= i1 or j0 >= j1: return m
    sub = np.c_[X[i0:i1, j0:j1].ravel(), Z[i0:i1, j0:j1].ravel()]
    m[i0:i1, j0:j1] = Path(a).contains_points(sub).reshape(i1 - i0, j1 - j0)
    return m
red = ['residential', 'commercial', 'industrial', 'farmland', 'orchard', 'forest', 'cemetery', 'grass', 'park', 'pitch', 'sand', 'paved', 'parking']
# OSM 'industrial' parcele često obuhvataju i livade, šumu i šljunak (Šušnjar, Vrhpolje...): asfalt se crta samo do
# DVORISTE_M od zgrada unutar parcele (isto kao u oštrom sloju općine, ostro_podaci.py), ostalo ostaje trava/šuma.
# Zona Zdene (x < ZDENA_X) ostaje kako jeste: tamo je industrija stvarna i o njoj brine posebna sesija.
DVORISTE_M = 22.0; ZDENA_X = -2500.0
def dvoriste_parcele(poly):
    """maska ćelija parcele koje su do DVORISTE_M od neke zgrade čije je središte unutar parcele; None ako zgrade nema"""
    a = np.asarray(poly, float); P_ = Path(a)
    unutra = [b for b in pod['buildings'] if P_.contains_point(np.mean(np.asarray(b['points'], float), axis=0))]
    if not unutra: return None
    zg = np.zeros(X.shape, bool)
    for b in unutra: zg |= maska(b['points'])
    if not zg.any(): return None
    return ndimage.distance_transform_edt(~zg) * S <= DVORISTE_M
for vrsta in red:
    for a in pod['areas']:
        if a['kind'] == vrsta and a['kind'] in POVRSINE:
            m_ = maska(a['points'])
            if vrsta == 'industrial' and np.mean(np.asarray(a['points'], float)[:, 0]) > ZDENA_X:
                d_ = dvoriste_parcele(a['points'])
                m_ = np.zeros_like(m_) if d_ is None else m_ & d_
            C[m_] = KLASE[POVRSINE[a['kind']]]
voda = np.zeros(X.shape, bool)
sana = np.zeros(X.shape, bool)           # glavna rijeka: drži nivo s padom; ostale vode prate teren
tacke_sane = np.array([p for w in pod['waterways'] if w.get('name') == T.get('glavna_rijeka') for p in w['points']] or [[1e9, 1e9]])
for a in pod['areas']:
    if a['kind'] != 'water': continue
    m = maska(a['points'])
    for rupa in a.get('holes', []): m &= ~maska(rupa)        # ostrva i sprudovi ostaju kopno
    voda |= m
    q = np.array(a['points'], float)
    povrsina = abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
    if povrsina > 100000 or Path(q).contains_points(tacke_sane).any(): sana |= m
poligoni_sane = ndimage.distance_transform_edt(~sana) * S if sana.any() else np.full(X.shape, 1e9)
voda_poly = voda.copy()
# --- glatka voda -----------------------------------------------------------------------------
# Voda je polje potpisane udaljenosti F (m, < 0 u vodi) a ne maska ćelija: tok se gradi iz izglađene
# ose (Chaikin) s širinom koja se polako mijenja, pa su rubovi glatki lukovi, bez stepenica mreže.
GLATKO = S <= 4.0
F = np.full(X.shape, 1e3)
def glatka_osa(pts, prolaza=3):
    a = np.array(pts, float)
    if len(a) < 3: return a
    for _ in range(2):                                   # ukloni cik-cak digitalizacije
        a[1:-1] = 0.25 * a[:-2] + 0.5 * a[1:-1] + 0.25 * a[2:]
    for _ in range(prolaza):                             # Chaikin: rezanje uglova -> krivulja
        q = 0.75 * a[:-1] + 0.25 * a[1:]; r = 0.25 * a[:-1] + 0.75 * a[1:]
        b = np.empty((2 * len(q), 2)); b[0::2] = q; b[1::2] = r
        a = np.vstack([a[:1], b, a[-1:]])
    return a
def pola_sirine(osa, pola, kljuc):
    """pola širine uz osu: prirodno promjenjiva (šira i uža mjesta), nikad uža od onog što mreža može nacrtati"""
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(osa, axis=0).T))]
    ph = (sum(map(ord, kljuc)) % 628) / 100.0
    f = 1 + 0.16 * np.sin(s_ / 55.0 + ph) + 0.09 * np.sin(s_ / 23.0 + 2 * ph)
    return np.maximum(pola * f, 0.8 * S)
def traka_sd(Fx, a, b, pa, pb, marg=14.0, dozvoli=None):
    """Fx = min(Fx, udaljenost do dužine a-b minus pola širine); računa se samo u obuhvatu dužine"""
    r = max(pa, pb) + marg
    j0 = max(0, int((min(a[0], b[0]) - r - x0) / S)); j1 = min(X.shape[1], int((max(a[0], b[0]) + r - x0) / S) + 2)
    i0 = max(0, int((min(a[1], b[1]) - r - z0) / S)); i1 = min(X.shape[0], int((max(a[1], b[1]) + r - z0) / S) + 2)
    if i0 >= i1 or j0 >= j1: return
    sx, sz = X[i0:i1, j0:j1], Z[i0:i1, j0:j1]; dx, dz = b[0] - a[0], b[1] - a[1]; L = max(1e-6, dx * dx + dz * dz)
    t = np.clip(((sx - a[0]) * dx + (sz - a[1]) * dz) / L, 0, 1)
    d = np.hypot(sx - a[0] - t * dx, sz - a[1] - t * dz) - (pa + t * (pb - pa))
    if dozvoli is not None: d = np.where(dozvoli[i0:i1, j0:j1], d, 1e3)
    Fx[i0:i1, j0:j1] = np.minimum(Fx[i0:i1, j0:j1], d)
def osa_trake(Fx, osa, pola_, dozvoli=None, preskoci=None):
    for i_ in range(len(osa) - 1):
        a, b = osa[i_], osa[i_ + 1]
        if preskoci and preskoci(a, b): continue
        traka_sd(Fx, a, b, pola_[i_], pola_[i_ + 1], dozvoli=dozvoli)
def potp_sd(m, sig=1.0):
    """izglađena potpisana udaljenost do ruba maske (poligoni vode iz OSM-a)"""
    if not m.any(): return np.full(X.shape, 1e3)
    sd = np.where(m, -(ndimage.distance_transform_edt(m) * S - 0.5 * S), ndimage.distance_transform_edt(~m) * S - 0.5 * S)
    return ndimage.gaussian_filter(sd, sig)
OSE = {}      # izglađene ose tokova (za mostove i sačuvanu vodu)
def traka_vode(a, b, pola):
    """ćelije bliže od 'pola' metara dužini a-b (računa se samo u obuhvatu dužine)"""
    m = np.zeros(X.shape, bool)
    j0 = max(0, int((min(a[0], b[0]) - pola - x0) / S)); j1 = min(X.shape[1], int((max(a[0], b[0]) + pola - x0) / S) + 2)
    i0 = max(0, int((min(a[1], b[1]) - pola - z0) / S)); i1 = min(X.shape[0], int((max(a[1], b[1]) + pola - z0) / S) + 2)
    if i0 >= i1 or j0 >= j1: return m
    sx, sz = X[i0:i1, j0:j1], Z[i0:i1, j0:j1]; dx, dz = b[0] - a[0], b[1] - a[1]; L = max(1e-6, dx * dx + dz * dz)
    t = np.clip(((sx - a[0]) * dx + (sz - a[1]) * dz) / L, 0, 1)
    m[i0:i1, j0:j1] = np.hypot(sx - a[0] - t * dx, sz - a[1] - t * dz) < pola
    return m
# plitki potoci (Zdena kroz Muhiće): u njihovom rasponu se ne kopa široko duboko korito, nego se
# poslije dubi uski kanal nešto ispod ulice (vidi niže)
PLITKI = [(cfg, np.array(osa_plitkog_potoka(pod, cfg), float)) for cfg in T.get('plitki_potoci', [])]
H_tlo = H.copy()
for w in pod['waterways']:               # potoci kao trake
    pts = np.array(w['points'], float); wd0 = max(2.0, w.get('width', 3))
    uze = [c for c in T.get('sirine_potoka', []) if c['potok'] == w['id']]     # stvarna širina potoka (OSM daje 9 m svima)
    raspon = next((cfg['x'] for cfg, _ in PLITKI if cfg['potok'] == w['id']), None)
    glavna = w.get('name') == T.get('glavna_rijeka')
    if GLATKO:
        osa = glatka_osa(pts); OSE[w['id']] = osa; wd = wd0
        sir_ = np.array([next((c['sirina'] for c in uze if c['x'][0] < x_ < c['x'][1]), wd0) for x_ in osa[:, 0]], float)
        pola_ = pola_sirine(osa, sir_ / 2, w['id'])
        izvan = (lambda a, b: raspon[0] < (a[0] + b[0]) / 2 < raspon[1]) if raspon else None
        osa_trake(F, osa, pola_, preskoci=izvan)
        if glavna:
            Fg = np.full(X.shape, 1e3); osa_trake(Fg, osa, pola_, preskoci=izvan); sana |= Fg < 0
            # gdje OSM nema poligon korita, linija se proširi na stvarnu širinu rijeke
            osa_trake(F, osa, np.full(len(osa), T.get('sirina_glavne_rijeke', wd) / 2), dozvoli=poligoni_sane > 120, preskoci=izvan)
            Fg = np.full(X.shape, 1e3); osa_trake(Fg, osa, np.full(len(osa), T.get('sirina_glavne_rijeke', wd) / 2), dozvoli=poligoni_sane > 120, preskoci=izvan); sana |= Fg < 0
        continue
    for a, b in zip(pts[:-1], pts[1:]):
        if raspon and raspon[0] < (a[0] + b[0]) / 2 < raspon[1]: continue
        wd = next((c['sirina'] for c in uze if c['x'][0] < (a[0] + b[0]) / 2 < c['x'][1]), wd0)
        m = traka_vode(a, b, wd / 2); voda |= m
        if glavna:
            sana |= m
            # gdje OSM nema poligon korita, linija se proširi na stvarnu širinu rijeke
            sir = traka_vode(a, b, T.get('sirina_glavne_rijeke', wd) / 2) & (poligoni_sane > 120)
            voda |= sir; sana |= sir
if GLATKO:
    F = np.minimum(F, potp_sd(voda_poly, 1.0)); voda = F < 0; sana &= voda
else:
    F = potp_sd(voda, 0.7)

# --- mostovi i ceste uz vodu ---------------------------------------------------------------------
# ploče automatskih mostova određuju se prema vodi kakva je u podacima; zatim se pod cestama koje
# idu uz potok voda povlači na obalu (uz osu potoka ostaje, da tok ne bude prekinut)
def celija(x, z):
    return (min(max(int(round((z - z0) / S)), 0), X.shape[0] - 1), min(max(int(round((x - x0) / S)), 0), X.shape[1] - 1))
POSEBNI = set(k.get('rampe_mostova', {}).get('mostovi', {})) | {k['most']['osm']} | set(T['mostovi_auto'].get('bez', []))
MOSTOVI = MO.ploce(pod, k, lambda x, z: bool(voda[celija(x, z)]), POSEBNI)
sacuvaj = np.zeros(X.shape, bool)         # voda koju ne diramo: uz osu toka i oko mostova
for w in pod['waterways']:
    _o = OSE.get(w['id'], w['points'])
    for a, b in zip(_o[:-1], _o[1:]): sacuvaj |= traka_vode(a, b, T['mostovi_auto'].get('uz_osu', 2.2))
for r in pod['roads']:
    if r.get('bridge'):
        for a, b in zip(r['points'][:-1], r['points'][1:]): sacuvaj |= traka_vode(a, b, 8.0)
for m in MOSTOVI:
    for a, b in zip(m['tacke'][:-1], m['tacke'][1:]): sacuvaj |= traka_vode(a, b, 6.0)
for m in T.get('mostovi_potoka', []): sacuvaj |= traka_vode(m['od'], m['do'], m.get('pola', 9.0))
uz_cestu = np.zeros(X.shape, bool)
for r in pod['roads']:
    if r.get('bridge') or r['kind'] in ('footway', 'path'): continue
    for a, b in zip(r['points'][:-1], r['points'][1:]):
        uz_cestu |= traka_vode(a, b, (r.get('width') or 5.0) / 2 + T['mostovi_auto'].get('obala_uz_cestu', 1.5))
povuci = voda & uz_cestu & ~sacuvaj
voda &= ~povuci; sana &= ~povuci
F = np.where(voda, np.minimum(F, -0.25 * S), np.maximum(F, 0.25 * S))      # F ostaje u skladu s maskom
log('voda povučena ispod cesta na', int(povuci.sum()), 'ćelija')

# --- 3. rijeka i obala ----------------------------------------------------------------------------
# nivo vode: Sana teče prema sjeveru, pa nivo opada niz tok ('pad_rijeke' m/km duž z, 0 na mostu)
W0 = T['nivo_vode']; nagib = T.get('pad_rijeke', 0.0) / 1000.0; zm = T.get('z_nivoa', 190.0)
W_sane = W0 + nagib * (Z - zm)
# potoci i jezera leže na svom terenu (Zdena i Bliha su uzvodno i 20 m iznad Sane)
nisko = ndimage.minimum_filter(H, size=max(3, int(24 / S) | 1))
nisko = ndimage.gaussian_filter(nisko, 18 / S)
# kod centra su kontrolne tačke potvrdile da su i potoci na nivou Sane (DEM tu mjeri krovove i krošnje)
cx_, cz_, od_, do_ = T['potoci_prate_teren']
udio = np.clip((np.hypot(X - cx_, Z - cz_) - od_) / (do_ - od_), 0, 1)
nivo = np.where(sana, W_sane, W_sane + udio * np.maximum(0, nisko - 0.8 - W_sane))
dist, (ii, jj) = ndimage.distance_transform_edt(~voda, return_indices=True)
dist = dist * S
W = np.where(dist < 30, nivo[ii, jj], W_sane)   # nivo najbliže vode; dalje od voda vrijedi nivo Sane
dno = W - np.where(sana[ii, jj], T['dubina_korita'], 0.8)
ss = np.clip((np.maximum(F, 0) if GLATKO else dist) / T['sirina_obale'], 0, 1); ss = ss * ss * (3 - 2 * ss)
H = (W + 0.4) + (H - (W + 0.4)) * ss            # obala se spušta do 0,4 m iznad vode
H = np.maximum(H, W + 0.3)                      # kopno nikad ispod vode (DEM uz rijeku zna biti nizak)
# uski kanal plitkog potoka: voda 'dubina' ispod okolnog tla, na krajevima se spušta na nivo ostatka
for cfg, osa in PLITKI:
    kanal = np.zeros(X.shape, bool); siri = np.zeros(X.shape, bool)
    if GLATKO:
        Fk = np.full(X.shape, 1e3); _o = glatka_osa(osa); osa_trake(Fk, _o, np.full(len(_o), float(cfg['pola'])))
        kanal = Fk < 0; siri = Fk < 5.0; F = np.minimum(F, Fk)
    else:
        for a, b in zip(osa[:-1], osa[1:]):
            kanal |= traka_vode(a, b, cfg['pola']); siri |= traka_vode(a, b, cfg['pola'] + 5.0)
    red_ = np.argsort(osa[:, 0]); ox = osa[red_, 0]
    tlo_ = np.max([gl((osa[red_, 0], osa[red_, 1] + d), H_tlo) for d in (-9.0, 9.0)], axis=0)
    tlo_ = ndimage.uniform_filter1d(tlo_, 9, mode='nearest')
    udio_x = np.clip(np.minimum(X - cfg['x'][0], cfg['x'][1] - X) / cfg['prijelaz'], 0, 1)
    Wp = np.interp(X, ox, tlo_) - cfg['dubina']
    Wp = W + (Wp - W) * udio_x
    W = np.where(siri & (kanal | ~voda), Wp, W)
    dno = np.where(kanal, Wp - 0.4, dno)
    voda |= kanal; C[kanal] = KLASE['voda']
# korito: dno se uz rub vode glatko diže do obale (po F, pa je crta vode luk, a ne stepenice mreže)
F = np.where(voda, np.minimum(F, -0.25 * S), np.maximum(F, 0.25 * S))
_t = np.clip(-F / 1.5, 0, 1); _t = _t * _t * (3 - 2 * _t)
KORITO = (W + 0.4) + (dno - (W + 0.4)) * _t
H = np.where(voda, KORITO, H)
H = ispravi(H, R)                               # kontrolne tačke imaju prednost nad obalom
H = np.where(voda, KORITO, H)
C[voda] = KLASE['voda']

# visine ploča i prilaza (voda i obale su sada poznate)
tlo_bez_cesta = H.copy()
# na zapadnoj obali konačni teren dolazi iz Centar.blend (vidi niže); krajevi mostova mjere se prema njemu
if T.get('iz_centra') and os.path.exists(izlaz(o['ime'], 'centar_teren.npz')):
    Hs = np.load(izlaz(o['ime'], 'centar_teren.npz'))['Hc'].astype(float) + k['z_ref']
    tlo_bez_cesta = np.where(maska(T['iz_centra']['podrucje']) & np.isfinite(Hs) & ~voda & (np.nan_to_num(Hs) > W + 0.3), np.nan_to_num(Hs), tlo_bez_cesta)
def nivo_na(x, z): return float(W[celija(x, z)])
def tlo_na(x, z): return float(ndimage.map_coordinates(tlo_bez_cesta, [[(z - z0) / S], [(x - x0) / S]], order=1, mode='nearest')[0])
MO.visine(MOSTOVI, k, nivo_na, tlo_na)
PRILAZI = MO.Prilazi(pod, MOSTOVI, k, tlo_na)
MOSTOVI_ID = {m['id'] for m in MOSTOVI}
blizu_vode = ndimage.binary_dilation(voda, iterations=2)
na_obali = ndimage.binary_dilation(povuci, iterations=2)      # trase kojima je voda povučena
obale = []                                                     # komadi cesta uz potok (za potporne zidove)

# --- 4. ceste: izglađeni profil i poravnanje terena --------------------------------------------
SIR = {'primary': 9, 'secondary': 8, 'tertiary': 6.5, 'residential': 5.6, 'living_street': 5, 'service': 4,
       'primary_link': 6, 'tertiary_link': 5, 'track': 3, 'footway': 1.8, 'path': 1.5}
TROT = {'primary': 2.2, 'secondary': 2.0, 'tertiary': 2.0, 'residential': 1.5, 'living_street': 0, 'service': 0}
ceste = []; most = k['most']
# makadam: putevi i ceste koje OSM označava kao neasfaltirane; oni nemaju asfalt, trotoar ni liniju
NEASFALT = {'gravel', 'fine_gravel', 'ground', 'unpaved', 'dirt', 'earth', 'compacted', 'sand', 'mud', 'grass'}
ASFALTNO = {'asphalt', 'concrete', 'paved', 'paving_stones', 'sett'}
def je_makadam(r):
    if r['kind'] in ('footway', 'path'): return False
    if r.get('bridge') and r['kind'] != 'track': return False
    p = (r.get('tags') or {}).get('surface')
    return p in NEASFALT or (r['kind'] == 'track' and p not in ASFALTNO)
Hc = H.copy(); Wc = np.zeros_like(H); Hn = np.zeros_like(H)
# prilazi mostovima: ceste povezane s mostom se po udaljenosti (cestom) od njegovog kraja glatko
# dižu do kote ploče, pa ploča i cesta čine jednu cjelinu
RM = k.get('rampe_mostova', {}).get('mostovi', {})
kljuc = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))
graf = {}
for r in pod['roads']:
    if r['id'] in RM or r['kind'] in ('footway', 'path'): continue
    for a_, b_ in zip(r['points'][:-1], r['points'][1:]):
        d_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        graf.setdefault(kljuc(a_), []).append((kljuc(b_), d_)); graf.setdefault(kljuc(b_), []).append((kljuc(a_), d_))
def udaljenosti(poceci, najdalje):
    dist = {}; red = [(0.0, p) for p in poceci]; heapq.heapify(red)
    while red:
        d_, p = heapq.heappop(red)
        if p in dist or d_ > najdalje: continue
        dist[p] = d_
        for q, l in graf.get(p, []):
            if q not in dist: heapq.heappush(red, (d_ + l, q))
    return dist
DIST = {r['id']: udaljenosti([kljuc(r['points'][0]), kljuc(r['points'][-1])], RM[r['id']]['duzina']) for r in pod['roads'] if r['id'] in RM}
def digni(pts, cs, s, h):
    """visina ceste uz most prelazi u kotu ploče; vraća i udio (1 na mostu, 0 daleko od njega)"""
    naj = np.zeros(len(s))
    for i, d_ in DIST.items():
        di = np.array([d_.get(kljuc(p), np.inf) for p in pts])
        if not np.isfinite(di).any(): continue
        d = np.min(di[None, :] + np.abs(s[:, None] - cs[None, :]), axis=1)
        w = np.clip(1 - d / RM[i]['duzina'], 0, 1); w = w * w * (3 - 2 * w)
        h = h + (RM[i]['kota'] - h) * w; naj = np.maximum(naj, w)
    return h, naj
# mostovi preko potoka na gradskoj ulici: cesta ide ravno od tačke 'od' do tačke 'do' i ne spušta se
# u korito (OSM-ov most je kraći od korita s obalama, pa bi inače kolovoz propao u vodu)
MP = [dict(m, h=m.get('kote') or gl((np.array([m['od'][0], m['do'][0]]), np.array([m['od'][1], m['do'][1]])))) for m in T.get('mostovi_potoka', [])]
def preko_potoka(px, pz, h):
    for m in MP:
        (ax, az), (bx, bz) = m['od'], m['do']; dx, dz = bx - ax, bz - az
        t = ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)
        na = (t > 0) & (t < 1) & (np.hypot(px - ax - t * dx, pz - az - t * dz) < m.get('pola', 9.0))
        h = np.where(na, m['h'][0] + (m['h'][1] - m['h'][0]) * t, h)
    return h
H_prije = H.copy(); Wr = np.zeros_like(H); uz_nasip = np.zeros(H.shape, bool); uz_prilaz = np.zeros(H.shape, bool); trasa = np.zeros(H.shape, bool)
zgrade_m = np.zeros(H.shape, bool)
for b in pod['buildings']: zgrade_m |= maska(b['points'])
zgrade_m = ndimage.binary_dilation(zgrade_m)           # nasip ne smije zatrpati kuće
for r in pod['roads']:
    pts = np.array(r['points'], dtype=float)
    if len(pts) < 2: continue
    seg = np.hypot(*np.diff(pts, axis=0).T); L = seg.sum()
    if L < 1: continue
    n = max(2, int(L / 2) + 1); s = np.linspace(0, L, n); cs = np.r_[0, np.cumsum(seg)]
    px = np.interp(s, cs, pts[:, 0]); pz = np.interp(s, cs, pts[:, 1])
    wr = np.zeros(n); wa = np.zeros(n)          # prilazi visokim mostovima i mostovima preko potoka
    sir = r.get('width') or SIR.get(r['kind'], 4); tro = TROT.get(r['kind'], 0) if r['kind'] not in ('footway', 'path', 'track') else 0
    if r['id'] in RM:                                   # visoki mostovi: kota i širina iz konfiguracije
        h = np.full(n, RM[r['id']]['kota']); sir = RM[r['id']]['sirina']; tro = RM[r['id']]['trotoar']
    elif r.get('bridge'):
        # mostovi preko Sane drže kotu ploče; mostovi preko potoka spajaju tlo na krajevima
        ij = [(min(H.shape[0] - 1, max(0, int(round((z - z0) / S)))), min(H.shape[1] - 1, max(0, int(round((x - x0) / S))))) for x, z in zip(px, pz)]
        krajevi = gl((px[[0, -1]], pz[[0, -1]]))
        if any(sana[i, j] for i, j in ij) and krajevi.max() < most['kota'] + 4: h = np.full(n, most['kota'])
        else: h = np.linspace(krajevi[0], krajevi[1], n)
    else:
        h = gl((px, pz)); win = min(5, n)
        h = np.convolve(np.r_[[h[0]] * (win // 2), h, [h[-1]] * (win // 2)], np.ones(win) / win, 'valid')[:n]
        if r['kind'] not in ('footway', 'path'): h, wr = digni(pts, cs, s, h)
    if r['kind'] not in ('footway', 'path'):
        h = preko_potoka(px, pz, h)
        h, wa = PRILAZI.digni(r['id'], px, pz, h); h = PRILAZI.ploca(px, pz, h)
    c_ = {'id': r['id'], 'vrsta': r['kind'], 'ime': r.get('name'), 'most': bool(r.get('bridge')),
          'sirina': sir, 'trotoar': tro, 'tacke': np.c_[px, pz, h].round(3).tolist()}
    if je_makadam(r): c_['makadam'] = True; c_['trotoar'] = tro = 0
    if r['id'] in RM: c_['visoki_most'] = True
    if wr.max() > 0.01: c_['rampa'] = True
    ceste.append(c_)
    if r.get('bridge') or r['kind'] in ('footway', 'path'): continue
    half = sir / 2 + tro + 0.5; band = 7.0 if max(wr.max(), wa.max()) > 0.05 else 3.0   # širi nasip uz mostove
    xa, xb = px.min() - half - band, px.max() + half + band; za, zb = pz.min() - half - band, pz.max() + half + band
    i0, i1 = max(0, int((za - z0) / S)), min(H.shape[0], int((zb - z0) / S) + 2)
    j0, j1 = max(0, int((xa - x0) / S)), min(H.shape[1], int((xb - x0) / S) + 2)
    if i0 >= i1 or j0 >= j1: continue
    sx, sz = X[i0:i1, j0:j1], Z[i0:i1, j0:j1]
    best = np.full(sx.shape, 1e9); bh = np.zeros(sx.shape); bw = np.zeros(sx.shape); ba = np.zeros(sx.shape)
    for q in range(n - 1):
        ax, az, bx, bz = px[q], pz[q], px[q + 1], pz[q + 1]; dx, dz = bx - ax, bz - az; LL = max(1e-6, dx * dx + dz * dz)
        t = np.clip(((sx - ax) * dx + (sz - az) * dz) / LL, 0, 1)
        dd = np.hypot(sx - ax - t * dx, sz - az - t * dz)
        m = dd < best; best[m] = dd[m]; bh[m] = (h[q] + (h[q + 1] - h[q]) * t)[m]; bw[m] = (wr[q] + (wr[q + 1] - wr[q]) * t)[m]
        ba[m] = (wa[q] + (wa[q + 1] - wa[q]) * t)[m]
    # uz mostove preko potoka nasip se širi samo na samom prilazu, ne cijelom dužinom ceste
    sirok = band if wr.max() > 0.05 else np.where(ba > 0.05, band, 3.0)
    w = 1 - np.clip((best - half) / sirok, 0, 1); w = w * w * (3 - 2 * w)
    upd = w > Wc[i0:i1, j0:j1]
    Wc[i0:i1, j0:j1][upd] = w[upd]; Hn[i0:i1, j0:j1][upd] = bh[upd]
    slobodno = C[i0:i1, j0:j1] != KLASE['voda']
    if c_.get('makadam'): slobodno &= C[i0:i1, j0:j1] != KLASE['cesta']    # makadam ne prekriva asfalt na spoju
    C[i0:i1, j0:j1][(best < sir / 2) & slobodno] = KLASE['makadam' if c_.get('makadam') else 'cesta']
    Wr[i0:i1, j0:j1] = np.maximum(Wr[i0:i1, j0:j1], np.where(best < half + 1.0, bw, 0))
    uz_nasip[i0:i1, j0:j1] |= (best < half + band) & (wr.max() > 0.05)
    uz_prilaz[i0:i1, j0:j1] |= (best < half + sirok) & (ba > 0.05)
    trasa[i0:i1, j0:j1] |= best < half + 0.5 * S
H = H + (Hn - H) * Wc
# uz kuće se nasip ne sipa; na samoj trasi prilaza ipak, da trava ne viri kroz cestu
H = np.where(zgrade_m & (uz_nasip | (uz_prilaz & ~trasa)), H_prije, H)
H = ispravi(H, 30.0)                            # završno: tačke iz Street Viewa su na cestama
H = np.where(voda, KORITO, np.maximum(H, W + 0.3))
# poravnanja iz konfiguracije (npr. parking ispod ceste, s oštrom ivicom = potporni zid)
for por in T.get('poravnanja', []):
    a = {'points': por['poligon']} if por.get('poligon') else next((a for a in pod['areas'] + pod['buildings'] if a['id'] == por.get('osm')), None)
    if not a: log('nema površine', por.get('osm')); continue
    m = maska(a['points']); dd = ndimage.distance_transform_edt(~m) * S
    w = 1 - np.clip(dd / por.get('ivica', 1.0), 0, 1)
    H = H + (por['kota'] - H) * w
# zapadna obala: znamenitosti iz Centar.blend (džamija, Mahala, Konzum, pijaca, Plaza) su
# uklopljene u stari teren, pa ga tu preuzimamo (faza centar: centar_teren.npz)
izc = T.get('iz_centra')
put_c = izlaz(o['ime'], 'centar_teren.npz')
if izc and os.path.exists(put_c):
    ct = np.load(put_c); Hc = ct['Hc'].astype(float) + k['z_ref']
    reg = maska(izc['podrucje'])
    ok_ = reg & np.isfinite(Hc) & ~voda & (np.nan_to_num(Hc, nan=0) > W + 0.3)
    dd = ndimage.distance_transform_edt(ok_) * S                    # udaljenost od ivice područja
    w = np.clip(dd / izc.get('prelaz', 20.0), 0, 1); w = w * w * (3 - 2 * w)
    H = np.where(ok_, H + (np.nan_to_num(Hc) - H) * w, H)
    log('stari teren preuzet na', int(ok_.sum()), 'ćelija (prelaz', izc.get('prelaz', 20.0), 'm)')
# pod prilazima mostovima teren je malo niži od ceste, da trava ne viri preko kolovoza
H = np.where((C == KLASE['cesta']) & (Wr > 0.05), H - 0.35 * Wr, H)
# ni ispod same ploče mosta teren ne smije do kolovoza
for r in pod['roads']:
    if r['id'] in RM:
        m_ = RM[r['id']]
        for a_, b_ in zip(r['points'][:-1], r['points'][1:]):
            H = np.where(traka_vode(a_, b_, m_['sirina'] / 2 + m_['trotoar'] + 1.5), np.minimum(H, m_['kota'] - 1.1), H)
# pod pločama mostova preko potoka teren ne smije do kolovoza
for m in MOSTOVI:
    pola_ = next(c['sirina'] / 2 + c['trotoar'] for c in ceste if c['id'] == m['id'])
    for i_, (a_, b_) in enumerate(zip(m['tacke'][:-1], m['tacke'][1:])):
        if min(i_, len(m['tacke']) - 2 - i_) < pola_ + 1.0: continue      # krajevi ploče leže na tlu
        kota_ = m['kote'][0] + (m['kote'][1] - m['kote'][0]) * (i_ + 0.5) / (len(m['tacke']) - 1)
        H = np.where(traka_vode(a_, b_, pola_ + 1.0), np.minimum(H, kota_ - 0.25), H)
# profili cesta se ponovo čitaju s konačnog terena (da cesta tačno leži na tlu); prilazi mostovima
# zadržavaju izračunati glatki profil
for c in ceste:
    if c['most'] or c.get('rampa'): continue
    a = np.array(c['tacke']); a[:, 2] = gl((a[:, 0], a[:, 1]))
    if c['vrsta'] in ('footway', 'path'): a[:, 2] += 0.3 * (gl((a[:, 0], a[:, 1]), Wr) > 0.02)   # staze preko nasipa malo iznad kosine
    c['tacke'] = a.round(3).tolist()
for c in ceste:
    if c['vrsta'] in ('footway', 'path'): continue
    a = np.array(c['tacke']); a[:, 2] = preko_potoka(a[:, 0], a[:, 1], a[:, 2])
    if c['most'] and c['id'] not in MOSTOVI_ID: c['tacke'] = a.round(3).tolist(); continue
    # cesta uz vodu drži se iznad nje (mreža terena se prema koritu spušta pod kolovoz)
    najmanje = np.array([W[celija(x, z)] + T['mostovi_auto'].get('nad_vodom', 0.5) if blizu_vode[celija(x, z)] else -1e9 for x, z in a[:, :2]])
    if not c.get('rampa'): a[:, 2] = np.maximum(a[:, 2], najmanje)
    # cesta uz potok dobija miran profil (teren uz korito je nazubljen)
    uz = np.array([bool(na_obali[celija(x, z)]) for x, z in a[:, :2]]) & (not c['most'] and not c.get('rampa'))
    if uz.any():
        udio_ = ndimage.uniform_filter1d(ndimage.maximum_filter1d(uz.astype(float), 7), 7, mode='nearest')
        miran = ndimage.uniform_filter1d(ndimage.uniform_filter1d(a[:, 2], 11, mode='nearest'), 7, mode='nearest')
        nad = np.array([W[celija(x, z)] + T['mostovi_auto'].get('nad_vodom', 0.5) for x, z in a[:, :2]])
        a[:, 2] = a[:, 2] + (np.maximum(miran, np.where(uz, nad, miran)) - a[:, 2]) * udio_
    # prilazi mostovima i same ploče: cesta se samo diže, nikad ne tone pod teren
    h, udio = PRILAZI.digni(c['id'], a[:, 0], a[:, 1], a[:, 2].copy())
    if udio.max() > 0.01: a[:, 2] = h if c['most'] else np.maximum(a[:, 2], h)
    a[:, 2] = PRILAZI.ploca(a[:, 0], a[:, 1], a[:, 2])
    # makadamski priključak na podignutu cestu ostaje tik pod asfaltom
    if c.get('makadam') and not c['most']: a[:, 2] -= 0.06 * (udio > 0.02)
    # tlo pod cestom uz potok se poravna s njenim profilom, a komad se zapamti za potporni zid
    if uz.any():
        pola_ = c['sirina'] / 2 + c['trotoar']
        komad = []
        for i_ in range(len(a)):
            if not uz[max(0, i_ - 2):i_ + 3].any():
                if len(komad) > 1: obale.append({'tacke': komad, 'sirina': c['sirina'], 'trotoar': c['trotoar']})
                komad = []; continue
            komad.append([float(v) for v in a[i_].round(3)] + [float(W[celija(*a[i_, :2])])])
            if i_ + 1 < len(a):
                m_ = traka_vode(a[i_, :2], a[i_ + 1, :2], pola_ + 0.5) & ~voda
                H = np.where(m_, (a[i_, 2] + a[i_ + 1, 2]) / 2 - 0.03, H)
        if len(komad) > 1: obale.append({'tacke': komad, 'sirina': c['sirina'], 'trotoar': c['trotoar']})
    c['tacke'] = a.round(3).tolist()
pisi(izlaz(o['ime'], 'mostovi.json'), [{n: v for n, v in m.items() if n != 'posebno'} | {
    'ograda': m['posebno'].get('ograda'), 'sirina': next(c['sirina'] for c in ceste if c['id'] == m['id']),
    'trotoar': next(c['trotoar'] for c in ceste if c['id'] == m['id']),
    'makadam': next(c.get('makadam', False) for c in ceste if c['id'] == m['id'])} for m in MOSTOVI])
# na raskrsnicama uz potok susjedni profil zna podići tlo: pod kolovozom ostaje ispod ceste
for ob_ in obale:
    for p_, q_ in zip(ob_['tacke'][:-1], ob_['tacke'][1:]):
        H = np.where(traka_vode(p_[:2], q_[:2], ob_['sirina'] / 2 + 0.5 * S), np.minimum(H, (p_[2] + q_[2]) / 2 - 0.03), H)
pisi(izlaz(o['ime'], 'obale.json'), obale)
log('automatskih mostova', len(MOSTOVI), '| komada ceste uz potok', len(obale))

# kameni zidovi uz Sanu: iza zida tlo ostaje, pojas prema rijeci se spušta (faze/zidovi.py)
Hv = H
if k.get('zidovi_sane'):
    H, Hv, zidovi_ = ZI.primijeni(k['zidovi_sane'], pod, ceste, H, W, voda, X, Z, S)
    pisi(izlaz(o['ime'], 'zidovi.json'), zidovi_)
    log('zidova uz Sanu', len(zidovi_))

# zgrade u pokrivaču (za drveće i provjere)
for b in pod['buildings']:
    C[maska(b['points']) & ~voda] = KLASE['zgrada']      # korito ostaje voda i kad tlocrt zalazi u rijeku

np.savez_compressed(izlaz(o['ime'], 'teren.npz'), H=H.astype(np.float32), Hv=Hv.astype(np.float32), C=C, x0=x0, z0=z0, korak=S, F=np.clip(F, -50, 50).astype(np.float32),
                    nivo_vode=W0, W=W.astype(np.float32), klase=json.dumps(KLASE))
pisi(izlaz(o['ime'], 'ceste.json'), ceste)
err = [round(float(gl(([x], [z]))[0] - h), 2) for x, z, h, _ in tlo]
log('mreža', H.shape, '| visine', round(float(H.min()), 1), '-', round(float(H.max()), 1), 'm n. v.',
    '| greška na kontrolnim tačkama', err, '| cesta', len(ceste))
