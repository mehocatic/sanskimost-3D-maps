"""Vodi render oštrog sloja cijele općine: komad po komad, prvo naselja, pa doline, pa šuma.

python generator/opcina/ostro.py [--radnika 2] [--samo-komada N] [--blizu x,z,r[;x,z,r...]] [--azimuti 225,315] [--klase 0,1]
Svaki render od 1022 px odmah se reže na četiri DZI pločice i briše, pa na disku nema velikih privremenih fajlova.
Prekinuti render nastavlja se gdje je stao (generator/build/ostro/gotovo.txt).
Izlaz: public/mapa/ostro-<azimut>.dzi, _files/, ostro-<azimut>.json (koje pločice postoje) i ostro.json
"""
import argparse, glob, json, math, os, queue, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, izlaz, citaj, pisi, putanja, log, varijanta, uz_varijantu

Image.MAX_IMAGE_PIXELS = None
k = konfig(); K = k['karta']; ZR = k['z_ref']
RES = 0.35            # m po pikselu, kao karta grada
TS = 1020             # render = 2 x 2 DZI pločice
DZ = 510; OV = 1
SUPER = 3             # komad = 3 x 3 rendera (jedna izgradnja scene)
KVALITET = 80
BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
MAPA = putanja(K['izlaz'])
OVDJE = os.path.dirname(os.path.abspath(__file__))
SKRIPTA = os.path.join(OVDJE, 'ostro_scena.py')


def pogledi():
    """projekcija po uglu: ista kamera kao ostali slojevi, mreža slike obuhvata cijeli teren"""
    H = np.load(izlaz('ostro', 'H0.npy'), mmap_mode='r')
    ob = citaj(izlaz('ostro', 'objekti.json'))
    s = 8
    h = np.asarray(H[::s, ::s], np.float64) - ZR
    x = ob['x0'] + np.arange(h.shape[1]) * ob['korak'] * s; z = ob['z0'] + np.arange(h.shape[0]) * ob['korak'] * s
    X, Z = np.meshgrid(x, z)
    C = np.array(((ob['x0'] + ob['x1']) / 2, -(ob['z0'] + ob['z1']) / 2, 100.0))
    el = math.radians(K['elevacija'])
    out = {}
    for az in K['azimuti']:
        a = math.radians(az)
        naprijed = -np.array((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el)))
        desno = np.cross(naprijed, (0, 0, 1)); desno /= np.linalg.norm(desno)
        gore = np.cross(desno, naprijed); gore /= np.linalg.norm(gore)
        P = np.stack([X - C[0], -Z - C[1], h - C[2]], -1)
        u = P @ desno; v = P @ gore
        u0 = float(u.min()) - 20; v1 = float(v.max()) + 60
        kol = int(math.ceil((u.max() + 20 - u0) / (RES * TS))); red = int(math.ceil((v1 - v.min() + 20) / (RES * TS)))
        # koje ploče uopšte imaju teren: gusto uzorkovanje projekcije
        ima = np.zeros((red, kol), bool)
        px = ((u - u0) / RES); py = ((v1 - v) / RES)
        for du in (-90, 0, 90):
            for dv in (-90, 0, 90):
                ci = np.clip(((px + du / RES) // TS).astype(int), 0, kol - 1); ri = np.clip(((py + dv / RES) // TS).astype(int), 0, red - 1)
                ima[ri, ci] = True
        out[az] = {'azimut': az, 'm_po_pikselu': RES, 'centar': C.tolist(), 'desno': desno.tolist(), 'gore': gore.tolist(),
                   'u0': u0, 'v1': v1, 'sirina': kol * TS, 'visina': red * TS, 'kol': kol, 'red': red, 'ima': ima}
    return out


def komadi(P):
    """svi komadi s prioritetom: 0 naselja, 1 doline i polja, 2 šuma i planina"""
    ob = citaj(izlaz('ostro', 'objekti.json'))
    H = np.load(izlaz('ostro', 'H0.npy'), mmap_mode='r'); TLO = np.load(izlaz('ostro', 'tlo.npy'), mmap_mode='r')
    T, x0, z0, S = ob['korak'], ob['x0'], ob['z0'], ob['piksel']
    zg = np.array([z['points'][0] for z in ob['zgrade']])
    s = 16
    h = np.asarray(H[::s, ::s], np.float64)
    X, Z = np.meshgrid(x0 + np.arange(h.shape[1]) * T * s, z0 + np.arange(h.shape[0]) * T * s)
    st = np.load(izlaz('ostro', 'stabla.npz'))
    uz = slice(None, None, 40)
    sx, sz = st['x'][uz], st['z'][uz]

    def visine(x, z):
        return H[np.clip(((z - z0) / T).astype(int), 0, H.shape[0] - 1), np.clip(((x - x0) / T).astype(int), 0, H.shape[1] - 1)]

    def prebroj(V, x, z, hh):
        d = np.stack([x - V['centar'][0], -z - V['centar'][1], hh - ZR - V['centar'][2]], -1)
        px = (d @ np.array(V['desno']) - V['u0']) / RES; py = (V['v1'] - d @ np.array(V['gore'])) / RES
        n = np.zeros((V['red'] // SUPER + 1, V['kol'] // SUPER + 1))
        ci = (px // (TS * SUPER)).astype(int).ravel(); ri = (py // (TS * SUPER)).astype(int).ravel()
        m = (ci >= 0) & (ri >= 0) & (ci < n.shape[1]) & (ri < n.shape[0])
        np.add.at(n, (ri[m], ci[m]), 1)
        return n

    out = []
    for az, V in P.items():
        nz = prebroj(V, zg[:, 0], zg[:, 1], visine(zg[:, 0], zg[:, 1]))
        tl = prebroj(V, X, Z, h); sum_ = prebroj(V, sx, sz, visine(sx, sz)) * 40
        for r in range(0, V['red'], SUPER):
            for c in range(0, V['kol'], SUPER):
                pl = [(cc, rr) for rr in range(r, min(V['red'], r + SUPER)) for cc in range(c, min(V['kol'], c + SUPER)) if V['ima'][rr, cc]]
                if not pl: continue
                i, j = r // SUPER, c // SUPER
                zgrada = nz[i, j]
                povrsina = tl[i, j] * (T * s) ** 2
                pokriveno = min(1.0, sum_[i, j] * 40.0 / povrsina) if povrsina else 1.0
                klasa = 0 if zgrada >= 12 else 1 if zgrada >= 1 or pokriveno < 0.55 else 2
                # tlo ispod sredine komada, za redoslijed od grada prema rubu i za --blizu
                a = math.radians(az); gh = np.array(V['gore'][:2]); sinel = np.linalg.norm(gh); gh /= sinel
                u = V['u0'] + (c + SUPER / 2) * TS * RES; v = V['v1'] - (r + SUPER / 2) * TS * RES
                q = np.array(V['centar'][:2]) + np.array(V['desno'][:2]) * u + gh * ((v - (260 - ZR - V['centar'][2]) * V['gore'][2]) / sinel)
                out.append({'az': az, 'k': '%d:%d' % (c, r), 'plocice': pl, 'klasa': klasa, 'zgrada': int(zgrada), 'x': float(q[0]), 'z': float(-q[1])})
    # grad i doline oko njega prvi; sva četiri ugla istog mjesta zajedno
    out.sort(key=lambda e: (e['klasa'], int(math.hypot(e['x'], e['z']) // 2000), int(e['x'] // 1500), int(e['z'] // 1500), e['az']))
    return out


# --- DZI -------------------------------------------------------------------------------------
class Piramida:
    def __init__(s, V):
        s.az = V['azimut']; s.W = V['sirina']; s.H = V['visina']
        s.maxn = math.ceil(math.log2(max(s.W, s.H)))
        s.dir = os.path.join(MAPA, '%s-%d_files' % (uz_varijantu('ostro'), s.az))
        s.ima = {n: set() for n in range(s.maxn + 1)}
        for n in range(s.maxn + 1):
            for f in glob.glob(os.path.join(s.dir, str(n), '*.webp')):
                a, b = os.path.basename(f)[:-5].split('_'); s.ima[n].add((int(a), int(b)))
        s.prljave = set()
        with open(os.path.join(MAPA, '%s-%d.dzi' % (uz_varijantu('ostro'), s.az)), 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<Image xmlns="http://schemas.microsoft.com/deepzoom/2008" '
                    'Format="webp" Overlap="%d" TileSize="%d"><Size Width="%d" Height="%d"/></Image>\n' % (OV, DZ, s.W, s.H))

    def velicina(s, n):
        f = 2 ** (s.maxn - n)
        return math.ceil(s.W / f), math.ceil(s.H / f)

    def put(s, n, x, y):
        return os.path.join(s.dir, str(n), '%d_%d.webp' % (x, y))

    def spremi(s, a, n, x, y):
        """a: RGBA niz; potpuno providne pločice se ne spremaju"""
        if a[..., 3].max() == 0:
            if os.path.exists(s.put(n, x, y)): os.remove(s.put(n, x, y))     # ponovni render je ispraznio pločicu
            s.ima[n].discard((x, y))
            return False
        os.makedirs(os.path.join(s.dir, str(n)), exist_ok=True)
        im = Image.fromarray(a[..., :3] if a[..., 3].min() == 255 else a)
        im.save(s.put(n, x, y), quality=KVALITET, method=4)
        return True

    def iz_rendera(s, png, c, r):
        a = np.asarray(Image.open(png).convert('RGBA'))
        w, h = s.velicina(s.maxn)
        nx, ny = math.ceil(w / DZ), math.ceil(h / DZ)
        nove = []
        for i in (0, 1):
            for j in (0, 1):
                x, y = 2 * c + i, 2 * r + j
                x0 = i * DZ + 1 - (OV if x else 0); y0 = j * DZ + 1 - (OV if y else 0)
                x1 = (i + 1) * DZ + 1 + (OV if x < nx - 1 else 0); y1 = (j + 1) * DZ + 1 + (OV if y < ny - 1 else 0)
                bila = (x, y) in s.ima[s.maxn]
                if s.spremi(a[y0:y1, x0:x1], s.maxn, x, y): nove.append((x, y))
                elif bila: s.prljave.add((x, y))
        return nove

    def jezgro(s, n, x, y, kes):
        if (x, y) not in s.ima[n]: return None
        if (x, y) not in kes:
            a = np.asarray(Image.open(s.put(n, x, y)).convert('RGBA'))
            kes[(x, y)] = a[OV if y else 0:, OV if x else 0:][:DZ, :DZ]
        return kes[(x, y)]

    def azuriraj(s):
        """niži nivoi iznad pločica koje su se promijenile"""
        prljave = s.prljave; s.prljave = set()
        for n in range(s.maxn - 1, -1, -1):
            if not prljave: break
            w, h = s.velicina(n); nx, ny = math.ceil(w / DZ), math.ceil(h / DZ)
            roditelji = {(x // 2, y // 2) for x, y in prljave}
            kes = {}
            for x, y in sorted(roditelji):
                # dio slike nižeg nivoa u koordinatama višeg (dvostruko veći), s preklopom
                ax = 2 * (x * DZ - (OV if x else 0)); ay = 2 * (y * DZ - (OV if y else 0))
                bx = 2 * min(w, (x + 1) * DZ + OV); by = 2 * min(h, (y + 1) * DZ + OV)
                blok = np.zeros((by - ay, bx - ax, 4), np.uint8)
                for cx in range(max(0, ax // DZ), (bx - 1) // DZ + 1):
                    for cy in range(max(0, ay // DZ), (by - 1) // DZ + 1):
                        t = s.jezgro(n + 1, cx, cy, kes)
                        if t is None: continue
                        ox = cx * DZ - ax; oy = cy * DZ - ay
                        sx0 = max(0, -ox); sy0 = max(0, -oy)
                        sx1 = min(t.shape[1], bx - ax - ox); sy1 = min(t.shape[0], by - ay - oy)
                        if sx1 > sx0 and sy1 > sy0: blok[oy + sy0:oy + sy1, ox + sx0:ox + sx1] = t[sy0:sy1, sx0:sx1]
                q = blok.astype(np.float32)
                q = q.reshape(q.shape[0] // 2, 2, q.shape[1] // 2, 2, 4)
                alfa = q[..., 3:4]
                zbir = alfa.sum((1, 3))
                boja = (q[..., :3] * alfa).sum((1, 3)) / np.maximum(zbir, 1)
                if 'noc' in varijanta():                 # sitna svjetla ne smiju nestati pri umanjivanju
                    boja += 0.45 * np.clip(q[..., :3].max((1, 3)) - boja - 24, 0, None)
                    boja = np.minimum(boja, 255)
                novi = np.concatenate([boja, zbir / 4], -1).round().astype(np.uint8)
                if s.spremi(novi, n, x, y): s.ima[n].add((x, y))
                if len(kes) > 300: kes.clear()
            prljave = roditelji

    def popis(s):
        """za preglednik: po nivou i redu rasponi kolona koje postoje"""
        nivoi = {}
        for n, skup in s.ima.items():
            redovi = {}
            for x, y in skup: redovi.setdefault(y, []).append(x)
            zapis = {}
            for y, xs in redovi.items():
                xs.sort(); rasponi = []
                for x in xs:
                    if rasponi and x == rasponi[-1] + 1: rasponi[-1] = x
                    else: rasponi += [x, x]
                zapis[str(y)] = rasponi
            nivoi[str(n)] = zapis
        pisi(os.path.join(MAPA, '%s-%d.json' % (uz_varijantu('ostro'), s.az)), {'sirina': s.W, 'visina': s.H, 'plocica': DZ, 'preklop': OV, 'nivoi': nivoi})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--radnika', type=int, default=1)
    ap.add_argument('--po-poslu', type=int, default=8)
    ap.add_argument('--samo-komada', type=int, default=0)
    ap.add_argument('--blizu')
    ap.add_argument('--azimuti')
    ap.add_argument('--tacke', help='x,z;x,z: komadi u čijem su pogledu ove tačke (sa marginom)')
    ap.add_argument('--klase', default='0,1,2')
    ap.add_argument('--uzorci', type=int, default=16)
    ap.add_argument('--ponovo', action='store_true', help='renderuj i već gotove komade')
    arg = ap.parse_args()
    P = pogledi()
    pisi(os.path.join(MAPA, 'ostro.json'), {'m_po_pikselu': RES, 'pogledi': [{n: V[n] for n in ('azimut', 'm_po_pikselu', 'centar', 'desno', 'gore', 'u0', 'v1', 'sirina', 'visina')} for V in P.values()]})
    svi = komadi(P)
    log('komada', len(svi), '| rendera', sum(len(e['plocice']) for e in svi), '| po klasi',
        [sum(len(e['plocice']) for e in svi if e['klasa'] == i) for i in range(3)])
    put_gotovo = izlaz('ostro', uz_varijantu('gotovo') + '.txt')
    gotovo = set(open(put_gotovo).read().split()) if os.path.exists(put_gotovo) and not arg.ponovo else set()
    red = [e for e in svi if '%d/%s' % (e['az'], e['k']) not in gotovo and str(e['klasa']) in arg.klase.split(',')]
    if arg.azimuti: red = [e for e in red if str(e['az']) in arg.azimuti.split(',')]
    if arg.blizu:
        tacke = [[float(a) for a in t.split(',')] for t in arg.blizu.split(';')]           # više tačaka: x,z,r;x,z,r
        red = [e for e in red if any(math.hypot(e['x'] - x, e['z'] - z) <= r for x, z, r in tacke)]
    if arg.tacke:                                                     # komadi u čijem se pogledu nalaze tačke (x,z;x,z): projekcija kao u komadi()
        ob_ = citaj(izlaz('ostro', 'objekti.json')); H_ = np.load(izlaz('ostro', 'H0.npy'), mmap_mode='r')
        T_, x0_, z0_ = ob_['korak'], ob_['x0'], ob_['z0']
        tacke_ = [[float(a) for a in t.split(',')[:2]] for t in arg.tacke.split(';')]
        zaPogled = {}
        for az_, V_ in P.items():
            zaPogled[az_] = []
            for x_, z_ in tacke_:
                hh = float(H_[min(max(int((z_ - z0_) / T_), 0), H_.shape[0] - 1), min(max(int((x_ - x0_) / T_), 0), H_.shape[1] - 1)])
                d_ = np.array([x_ - V_['centar'][0], -z_ - V_['centar'][1], hh - ZR - V_['centar'][2]])
                zaPogled[az_].append((((d_ @ np.array(V_['desno'])) - V_['u0']) / RES / TS, (V_['v1'] - d_ @ np.array(V_['gore'])) / RES / TS))
        def blizu_(e, M=0.7):
            c_, r_ = [int(a) for a in e['k'].split(':')]
            return any(c_ - M <= cc < c_ + SUPER + M and r_ - M - 1.0 <= rr < r_ + SUPER + M for cc, rr in zaPogled[e['az']])
        red = [e for e in red if blizu_(e)]
    if arg.samo_komada: red = red[:arg.samo_komada]
    ukupno = sum(len(e['plocice']) for e in red)
    log('za render', len(red), 'komada,', ukupno, 'rendera')
    piramide = {az: Piramida(V) for az, V in P.items()}
    poslovi = queue.Queue()
    for i in range(0, len(red), arg.po_poslu): poslovi.put((i // arg.po_poslu, red[i:i + arg.po_poslu]))
    brava = threading.Lock(); stanje = {'gotovo': 0, 't0': time.time(), 'greske': 0, 'zadnje': time.time()}
    rezaci = ThreadPoolExecutor(6)
    for f in glob.glob(os.path.join(izlaz('ostro', 'tmp'), '*', '*.png')): os.remove(f)

    def radnik(w):
        while stanje['greske'] < 4:
            try: n, grupa = poslovi.get_nowait()
            except queue.Empty: return
            tmp = izlaz('ostro', 'tmp', 'radnik%d' % w)
            posao = izlaz('ostro', 'tmp', 'posao%d.json' % w)
            pisi(posao, {'plocica': TS, 'izlaz': tmp, 'uzorci': arg.uzorci, 'komadi': grupa,
                         'pogledi': {str(az): {n_: V[n_] for n_ in ('azimut', 'm_po_pikselu', 'centar', 'desno', 'gore', 'u0', 'v1')} for az, V in P.items()}})
            with open(izlaz('ostro', 'log', 'radnik%d.txt' % w), 'a', encoding='utf-8') as lf:
                rc = subprocess.call([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '--python', SKRIPTA, '--', posao], stdout=lf, stderr=subprocess.STDOUT)
            if rc:
                log('Blender greška', rc, 'posao', n, '- vidi generator/build/ostro/log/radnik%d.txt' % w)
                with brava: stanje['greske'] += 1
            gotovi = []
            for e in grupa:
                put = [(os.path.join(tmp, 'a%03d_r%04d_k%04d.png' % (e['az'], r, c)), c, r) for c, r in e['plocice']]
                if rc and not all(os.path.exists(p) for p, _, _ in put): continue
                gotovi.append((e, [p for p in put if os.path.exists(p[0])]))
            for e, put in gotovi:
                pir = piramide[e['az']]
                for nove in rezaci.map(lambda a: pir.iz_rendera(*a), put):
                    with brava: pir.ima[pir.maxn].update(nove); pir.prljave.update(nove)
                for p, _, _ in put: os.remove(p)
            with brava:
                with open(put_gotovo, 'a') as f: f.write(''.join('%d/%s\n' % (e['az'], e['k']) for e, _ in gotovi))
                stanje['gotovo'] += sum(len(e['plocice']) for e, _ in gotovi)
                if time.time() - stanje['zadnje'] > 240 or poslovi.empty():
                    for pir in piramide.values(): pir.azuriraj(); pir.popis()
                    stanje['zadnje'] = time.time()
                proslo = time.time() - stanje['t0']
                log('gotovo %d / %d rendera | %.2f s po renderu | još oko %.0f min | zadnji komad klasa %d' % (
                    stanje['gotovo'], ukupno, proslo / max(1, stanje['gotovo']), proslo / max(1, stanje['gotovo']) * (ukupno - stanje['gotovo']) / 60, grupa[-1]['klasa']))

    niti = [threading.Thread(target=radnik, args=(w,)) for w in range(arg.radnika)]
    for t in niti: t.start()
    for t in niti: t.join()
    for pir in piramide.values(): pir.azuriraj(); pir.popis()
    log('kraj |', '%.1f min' % ((time.time() - stanje['t0']) / 60))


if __name__ == '__main__':
    main()
