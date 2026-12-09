"""Obrisi modela za zlatni okvir: tlocrt objekta kao unija svih njegovih trokuta (rasterizirano, pa obris).

python generator/alati/okviri_obrisi.py <mapa s trokutima>
Ulaz: mapa s podmapama grad/ i <ostrvo>/ koje pravi okviri_trokuti.py u Blenderu (scena grada i scene ostrva).
Izlaz: generator/alati/okviri_obrisi.json: ključ -> [{"p": tlocrt, "z": tlo, "v": vrh}, ...] (jedan ili više dijelova).
Za razliku od konveksnog omotača obris prati stvarni oblik (L-zgrade, staze, dvorišta) i ne hvata susjedne objekte.
"""
import json, os, re, sys
import numpy as np, cv2

IZLAZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'okviri_obrisi.json')

# ključ: (scena, selektor "kolekcija|objekat", opcije)
#   crop = (x0, y0, x1, y1) trokuti čije je težište unutra; dio = 'najveci' ili (x0, y0, x1, y1) težište dijela; zatvori = metara
GRAD = 'grad'
SPEC = {
    'seja': (GRAD, r'^Trgovina SEJA\|Trgovina SEJA$', {'zgrade': 3.0, 'res': 1.0}),
    'tehnomobil': (GRAD, r'^Tehnomobil\|Tehnomobil$', {'zgrade': 3.0, 'res': 1.0}),
    'westal': (GRAD, r'^Westal\|Westal$', {'zgrade': 3.0, 'res': 1.0}),
    'milksan': (GRAD, r'^Milk-San\|Milk-San$', {'zgrade': 3.0, 'res': 1.0}),
    'sup': (GRAD, r'^ŠUP\|ŠUP$', {'zgrade': 3.0, 'res': 1.0}),
    'remus': (GRAD, r'^REMUS\|REMUS$', {'zgrade': 3.0, 'res': 1.0, 'zatvori': 8.0}),
    'cat': (GRAD, r'^CAT Deluxe, Vita Nova i praona\|CAT Deluxe i Vita Nova$', {'dio': (-1730, 500, -1675, 535), 'zatvori': 2.0, 'zgrade': 3.0, 'res': 1.0}),
    'sparkasse': (GRAD, r'^Sparkasse i BBI\|', {'zgrade': 3.0, 'res': 1.0}),
    'hifa': (GRAD, r'^HIFA Petrol\|HIFA · (dijelovi|garaza|nadstresnica)$', {}),
    'pumpa-ina': (GRAD, r'^Pumpe\|Pumpa · INA$', {}),
    'pumpa-ep': (GRAD, r'^Pumpe\|Pumpa · EP$', {}),
    'pumpa-prodist': (GRAD, r'^Pumpe\|Pumpa · Prodist$', {}),
    'pumpa-cavkunovic': (GRAD, r'^Pumpe\|Pumpa · Čavkunović$', {}),
    'pumpa-cat': (GRAD, r'^Pumpe\|Pumpa · CAT$', {}),
    'stadion': (GRAD, r'^Stadion Podgrmeč\|', {}),
    'partizan': (GRAD, r'^Igralište Partizan\|', {'ispod': 7.0, 'kvadri': ((196.0, -107.4, 10.0, 11.0), (194.8, -92.4, 8.5, 3.8)), 'res': 1.0}),
    'kort': (GRAD, r'^KORT\|', {'zgrade': 3.0, 'res': 1.0}),
    'olimpija': (GRAD, r'^Bazeni Olimpija\|Bazeni Olimpija$', {'zgrade': 3.0, 'res': 1.0, 'hull': True}),
    'hipodrom': (GRAD, r'^Hipodrom i Bazeni Sanski Most\|(Hipodrom i bazeni|Hipodrom · trava)$',
                 {'crop': (900, -2560, 1340, -2100), 'res': 1.0, 'dio': 'najveci', 'minpl': 100}),
    'bazeni': (GRAD, r'^Hipodrom i Bazeni Sanski Most\|(Hipodrom i bazeni|Hipodrom · trava)$',
               {'crop': (1160, -2560, 1340, -2420), 'res': 1.0, 'dio': (1040, -2540, 1290, -2420), 'minpl': 100}),
    'src-stadion': (GRAD, r'^OŠ Mahala i sportski centar\|OŠ Mahala i SRC$', {'dio': 'najveci'}),
    # novi objekti
    'vkb-sarena': ('grad2', r'^17\. VKB · istok\|17\. VKB · šarena zgrada$', {'res': 1.0}),
    'vkb-bijela': ('grad2', r'^17\. VKB · istok\|17\. VKB · bijela zgrada', {'zgrade': 3.0, 'res': 1.0}),
    'vkb-siva': ('grad2', r'^17\. VKB · istok\|17\. VKB · siva novogradnja$', {'res': 1.0}),
    'vkb-gradnja': ('grad2', r'^17\. VKB · istok\|17\. VKB · zgrada u izgradnji$', {'zgrade': 3.0, 'res': 1.0}),
    'vkb-okrugla': ('grad2', r'^17\. VKB · istok\|17\. VKB · okrugla zgrada$', {'res': 1.0}),
    'vkb-novogradnja': ('grad2', r'^Novogradnja 17\. VKB\|', {'zgrade': 3.0, 'res': 1.0}),
    'granit': ('grad2', r'^Bosnia Granit\|', {'zgrade': 3.0, 'res': 1.0}),
    'palazzo': ('grad2', r'^Club Palazzo\|', {'zgrade': 3.0, 'res': 1.0}),
    'cnc': ('grad2', r'^CNC LAB\|', {'zgrade': 3.0, 'res': 1.0}),
    'zlatna-jesen': ('grad2', r'^Dom Zlatna jesen\|', {'zgrade': 3.0, 'res': 1.0, 'hull': True}),
    'sap': ('grad2', r'^Stolarija SAP\|', {'zgrade': 3.0, 'res': 1.0}),
    'front': ('grad2', r'^Front · blokovi\.001\|Front · blokovi$', {'zgrade': 3.0, 'res': 1.0, 'dio': None, 'zatvori': 2.0}),
    'front-fasade': ('grad2', r'^Front · blokovi\|Front · fasade$', {'zgrade': 3.0, 'res': 1.0, 'dio': None, 'zatvori': 2.0}),
    'zelena': ('grad2', r'^Zelena zgrada\|', {'zgrade': 3.0, 'res': 1.0}),
    'venecija': ('grad2', r'^Mala Venecija · mostići\|Mala Venecija · mostići i zidovi$', {'res': 0.5, 'zatvori': 1.0}),
    'vrhpolje-spomenik': ('vrhpolje-most', r'^Spomen\|Most$', {'crop': (5524, -8492, 5550, -8470), 'zgrade': 1.5, 'res': 0.25}),
    'korzo': ('grad3', r'^Korzo\|', {'zgrade': 3.0, 'res': 1.0, 'zatvori': 8.0, 'eps': 3.0}),
    'cat-hotel': ('grad', r'^CAT Deluxe, Vita Nova i praona\|CAT Deluxe i Vita Nova$', {'dio': (-1660, 495, -1625, 525), 'zatvori': 2.0, 'zgrade': 3.0, 'res': 1.0}),
    'hotel-centar': ('grad3', r'^Korzo\|Korzo · Hotel Centar( aneks)?$', {'zatvori': 3.0, 'res': 0.5, 'dio': None, 'hull': True}),
    'masinski': (GRAD, r'^Mašinski most\|Mašinski most · (ploča|railway)', {}),
    'karica': (GRAD, r'^Karića most\|Karića most · ploča$', {}),
    'capljanski': (GRAD, r'^Čapljanski most\|Čapljanski most · ploča$', {}),
    'pijaca': (GRAD, r'^(Pijaca · natkrivena tržnica\|(Pod tržnice|Kuća uz pijacu|Jedinstveni krov tržnice)$|Stara pijaca[^|]*\|Mesh_(1261|1266|1271|1278)$)', {'hull': True, 'res': 1.0}),
    'trg': (GRAD, r'^Trg Ljiljana · kružni tok\|(?!.*(svjetiljka|citylight|jarbol|zastava))', {'hull': True, 'res': 1.0}),
    # ostrva
    'blihe': ('blihe', r'^Litica\|', {'zatvori': 2.0}),
    'sanice': ('slapovi-sanice', r'^Sedra\|', {'zatvori': 7.0, 'res': 1.0, 'dio': None}),
    'oko': ('bobijasko-oko', r'^Litica\|', {}),
    'hrustovacka': ('hrustovacka', r'^Litica\|', {}),
    'kerkezova': ('kerkezova', r'^Litica\|', {'zatvori': 2.0}),
    'dvogrla': ('dvogrla', r'^Litica\|', {'zatvori': 2.0}),
    'celic': ('celic', r'^Litica\|', {'zatvori': 2.0}),
    'japra': ('japra-izvor', r'^(Litica|Voda)\|', {'zatvori': 2.0}),
    'stari-grad': ('kamengrad', r'^Kamengrad\|Stari grad$', {'hull': True, 'res': 1.0}),
    'musalla': ('kamengrad', r'^Kamengrad\|Musalla$', {}),
    'skola-kamengrad': ('kamengrad', r'^Škola Skender Kulenović\|', {'hull': True}),
    'zvecarka': ('jama-zvecarka', r'^Spomen\|', {'zgrade': 1.2, 'res': 0.5, 'zatvori': 2.0}),
    'glavica': ('hrastova-glavica', r'^Spomen\|', {'res': 0.25}),
    'hrustovo': ('hrustovo', r'^Spomen\|', {'res': 0.25}),
    'vrhpolje': ('vrhpolje', r'^Spomen\|', {'res': 0.25}),
    'korcanica-kupole': ('korcanica', r'^Spomenik\|Polukupola', {'res': 0.25, 'zatvori': 1.0}),
    'mezarje': ('vrhpolje-mezarje', r'^Mezarje\|', {}),
    'skola-vrhpolje': ('vrhpolje-mezarje', r'^Škola Vrhpolje\|', {'hull': True}),
    'spomenik-kamengrad': ('kamengrad', r'^Kamengrad\|Kamengrad$', {'crop': (-7745, 1805, -7690, 1860)}),
}


_ob = []
def _OSM():
    if not _ob:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'grad', 'podaci.json')
        _ob.extend(json.load(open(p, encoding='utf-8'))['buildings'])
    return _ob


def footprint(D, idx, sel, crop=None, res=0.5, zatvori=4.0, eps=1.2, minpl=4.0, dio='najveci', iznad=0.0, hull=False, dbg=None, zgrade=0.0, ispod=0.0, izuzmi=(), kvadri=()):
    keys = [k for k in idx if re.search(sel, k)]
    if not keys: raise SystemExit('nema objekata: ' + sel)
    T = []
    for k in keys:
        z = np.load(os.path.join(D, idx[k]))
        tri = z['w'][z['t']]
        if crop:
            c = tri.mean(axis=1)
            tri = tri[(c[:, 0] >= crop[0]) & (c[:, 0] <= crop[2]) & (c[:, 1] >= crop[1]) & (c[:, 1] <= crop[3])]
        T.append(tri)
    tri = np.concatenate(T)
    if not len(tri): raise SystemExit('prazno: ' + sel)
    if ispod:    # bez visokih zgrada u blizini
        z0 = np.percentile(tri[:, :, 2], 5)
        visoki = tri[tri[:, :, 2].max(axis=1) >= z0 + ispod]
        tri = np.concatenate([tri, visoki]) if False else tri
    if iznad:    # bez tla, asfalta i trave: samo ono što strši iznad najniže tačke objekta
        z0 = np.percentile(tri[:, :, 2], 5)
        tri = tri[tri[:, :, 2].max(axis=1) > z0 + iznad]
        if not len(tri): raise SystemExit('prazno nakon visine: ' + sel)
    x0, y0 = tri[:, :, 0].min() - 3, tri[:, :, 1].min() - 3
    W = int((tri[:, :, 0].max() + 3 - x0) / res) + 1; H = int((tri[:, :, 1].max() + 3 - y0) / res) + 1
    img = np.zeros((H, W), np.uint8)
    px = np.stack([(tri[:, :, 0] - x0) / res, (tri[:, :, 1] - y0) / res], -1).astype(np.int32)
    if zgrade:    # samo zgrade: visina površine iznad tla u okolini (tlo = minimum u prozoru od 40 m)
        from scipy.ndimage import minimum_filter
        zt = tri[:, :, 2].max(axis=1); red = np.argsort(zt)
        hm = np.full((H, W), -32000, np.int16)
        for i in red:
            cv2.fillPoly(hm, [px[i]], int(zt[i] * 10))
        valid = hm > -32000
        tlo = minimum_filter(np.where(valid, hm, 32000), size=int(40 / res) | 1)
        img = ((hm - tlo > zgrade * 10) & valid).astype(np.uint8) * 255
    else:
        for i in range(0, len(px), 50000):
            cv2.fillPoly(img, list(px[i:i + 50000]), 255)
    if ispod and len(visoki):    # tlocrt visokih zgrada (i 3 m oko njih) se oduzima
        pv = np.stack([(visoki[:, :, 0] - x0) / res, (visoki[:, :, 1] - y0) / res], -1).astype(np.int32)
        m = np.zeros_like(img)
        for i in range(0, len(pv), 50000): cv2.fillPoly(m, list(pv[i:i + 50000]), 255)
        k = int(3 / res) * 2 + 1
        img[cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0] = 0
    for cx, cy, a, b in kvadri:    # pravougaonici (središte x, y, poluosa x, poluosa y; u metrima, sa 2 m okolo) se brišu
        q = np.array([[(cx - a - 2 - x0) / res, (cy - b - 2 - y0) / res], [(cx + a + 2 - x0) / res, (cy + b + 2 - y0) / res]])
        cv2.rectangle(img, tuple(q[0].astype(int)), tuple(q[1].astype(int)), 0, -1)
    if izuzmi:    # zgrade (OSM id) koje ne pripadaju objektu a leže na njegovom tlu
        for b in _OSM():
            if b['id'] in izuzmi:
                q = np.array([[(x - x0) / res, (-z - y0) / res] for x, z in b['points']], np.float32)
                cv2.fillPoly(img, [q.astype(np.int32)], 0)
                cv2.polylines(img, [q.astype(np.int32)], True, 0, int(3 / res))
    kn = int(zatvori / res) * 2 + 1
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kn, kn)))
    cs, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if dbg: cv2.imwrite(dbg, np.flipud(img))
    if hull: cs = [cv2.convexHull(np.concatenate(cs))]
    dijelovi = []
    for c in cs:
        pov = cv2.contourArea(c) * res * res
        if pov < minpl: continue
        a = cv2.approxPolyDP(c, eps / res, True)[:, 0, :]
        if len(a) < 3: continue
        p = [(float(x0 + q[0] * res), float(y0 + q[1] * res)) for q in a]
        dijelovi.append((pov, p))
    if not dijelovi: return []
    if dio == 'najveci':
        dijelovi = [max(dijelovi)]
    elif dio:
        dijelovi = [d for d in dijelovi if dio[0] <= np.mean([q[0] for q in d[1]]) <= dio[2] and dio[1] <= np.mean([q[1] for q in d[1]]) <= dio[3]]
    z = float(np.percentile(tri[:, :, 2], 5)); v = float(tri[:, :, 2].max())
    return [{'p': [[round(x, 1), round(y, 1)] for x, y in p], 'z': round(z, 1), 'v': round(v, 1)} for _, p in dijelovi]


def main(mapa):
    izlaz, ind = {}, {}
    for kljuc, (scena, sel, op) in SPEC.items():
        D = os.path.join(mapa, scena)
        if D not in ind: ind[D] = json.load(open(os.path.join(D, 'index.json'), encoding='utf-8'))
        izlaz[kljuc] = footprint(D, ind[D], sel, **op)
        if not izlaz[kljuc]: print('PRAZNO:', kljuc)
    json.dump(izlaz, open(IZLAZ, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(izlaz), 'obrisa ->', IZLAZ)


if __name__ == '__main__':
    main(sys.argv[1])
