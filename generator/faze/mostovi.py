"""Automatski mostovi preko vode: za svaki OSM most na cesti odredi ploču (raspon i visinu), blage
prilaze i, za ceste koje samo idu uz potok, obalu da kolovoz ne uđe u vodu. Koristi ih faza teren.

Podešavanja su u konfiguraciji (teren.mostovi_auto):
  svijetlo   visina kolovoza iznad vode po vrsti ceste (m)
  rub        koliko ploča prelazi rub vode na svakoj strani (m)
  mostovi    po OSM id-u: preskoci, kota (m n. v.), svijetlo, od / do (m od prelaza), ograda
"""
import heapq, math
import numpy as np

GLAVNE = ('primary', 'secondary', 'tertiary', 'primary_link', 'tertiary_link')
PJESACKE = ('footway', 'path')
kljuc = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))


def _duzine(pts):
    return np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts[:-1], pts[1:])])]


def _na(pts, cs, s):
    return float(np.interp(s, cs, [p[0] for p in pts])), float(np.interp(s, cs, [p[1] for p in pts]))


def _produzi(put, putevi, vlastiti, koliko):
    """nastavlja polilinijom najravnije susjedne ceste dok se na kraju ne doda 'koliko' metara"""
    dodano = 0.0; koristene = {vlastiti}
    while dodano < koliko:
        kraj = kljuc(put[-1])
        sx, sz = put[-1][0] - put[-2][0], put[-1][1] - put[-2][1]; sl = math.hypot(sx, sz) or 1.0
        najbolji = None
        for r in putevi.get(kraj, []):
            if r['id'] in koristene: continue
            pts = r['points']; i = next(j for j, p in enumerate(pts) if kljuc(p) == kraj)
            for dio in (pts[i:], pts[:i + 1][::-1]):
                if len(dio) < 2: continue
                dx, dz = dio[1][0] - dio[0][0], dio[1][1] - dio[0][1]
                c = (sx * dx + sz * dz) / (sl * (math.hypot(dx, dz) or 1.0))
                if c > 0.5 and (najbolji is None or c > najbolji[0]): najbolji = (c, dio, r['id'])
        if not najbolji: break
        for p in najbolji[1][1:]:
            dodano += math.hypot(p[0] - put[-1][0], p[1] - put[-1][1]); put.append(list(p[:2]))
            if dodano >= koliko: break
        koristene.add(najbolji[2])
    return put


def _isjecak(pts, cs, a, b, korak=1.0):
    n = max(2, int((b - a) / korak) + 1)
    return [_na(pts, cs, s) for s in np.linspace(a, b, n)]


def ploce(pod, k, na_vodi, preskoci_id):
    """geometrija ploča: [{id, vrsta, tacke [(x, z)], sirina_ceste ...}]; na_vodi(x, z) -> bool"""
    cfg = k['teren']['mostovi_auto']; posebno = cfg.get('mostovi', {})
    ceste = [r for r in pod['roads'] if r['kind'] not in PJESACKE and len(r['points']) > 1]
    putevi = {}
    for r in ceste:
        for p in r['points']: putevi.setdefault(kljuc(p), []).append(r)
    plitki = [(c['potok'], c['x']) for c in k['teren'].get('plitki_potoci', [])]
    rez = []
    for r in ceste:
        p_ = posebno.get(r['id'], {})
        if not r.get('bridge') or r['id'] in preskoci_id or p_.get('preskoci'): continue
        pts = [list(p[:2]) for p in r['points']]; cs = _duzine(pts); L = float(cs[-1])
        ss = np.arange(0, L + 0.25, 0.5)
        mokro = [s for s in ss if na_vodi(*_na(pts, cs, s))]
        if not mokro: continue
        sredina = _na(pts, cs, mokro[len(mokro) // 2])
        # plitki potok (Mala Venecija) ima svoje mostiće u znamenitostima
        if any(x[0] < sredina[0] < x[1] and any(w['id'] == i and min(math.hypot(q[0] - sredina[0], q[1] - sredina[1]) for q in w['points']) < 40
                                                for w in pod['waterways']) for i, x in plitki): continue
        put = _produzi(pts[::-1], putevi, r['id'], 30.0)[::-1]
        put = _produzi(put, putevi, r['id'], 30.0)
        cs = _duzine(put); L = float(cs[-1])
        pocetak = float(cs[next(i for i, p in enumerate(put) if kljuc(p) in (kljuc(r['points'][0]), kljuc(r['points'][-1])))])
        duz_mosta = float(_duzine(r['points'])[-1])
        s0 = pocetak + float(mokro[len(mokro) // 2])
        pola = r.get('width') or 5.6
        def mokro_na(s):
            x, z = _na(put, cs, s); x1, z1 = _na(put, cs, min(L, s + 0.5)); x0, z0 = _na(put, cs, max(0, s - 0.5))
            dx, dz = x1 - x0, z1 - z0; d = math.hypot(dx, dz) or 1.0
            return any(na_vodi(x - dz / d * o, z + dx / d * o) for o in (-pola / 2, 0.0, pola / 2))
        def kraj(smjer):
            s = s0; zadnja = s0
            while abs(s - s0) < cfg.get('najvise_pola', 15.0) and 0 < s < L:
                s += 0.5 * smjer
                if mokro_na(s): zadnja = s
                elif abs(s - zadnja) > 3.0: break
            return zadnja + smjer * cfg.get('rub', 2.0)
        a, b = kraj(-1), kraj(1)
        a = min(a, max(pocetak, s0 - 12.0)); b = max(b, min(pocetak + duz_mosta, s0 + 12.0))
        if 'od' in p_: a = s0 - p_['od']
        if 'do' in p_: b = s0 + p_['do']
        a, b = max(0.0, a), min(L, b)
        rez.append({'id': r['id'], 'vrsta': r['kind'], 'ime': r.get('name'), 'tacke': _isjecak(put, cs, a, b),
                    'prelaz': _na(put, cs, s0), 'posebno': p_})
    return rez


def visine(mostovi, k, nivo, tlo):
    """kota ploče na oba kraja: 'svijetlo' iznad vode, a nikad ispod tla na kraju"""
    cfg = k['teren']['mostovi_auto']
    for m in mostovi:
        p_ = m['posebno']; v = m['vrsta']
        sv = p_.get('svijetlo', cfg['svijetlo']['glavne' if v in GLAVNE else v if v in cfg['svijetlo'] else 'ostale'])
        voda = nivo(*m['prelaz']); m['voda'] = voda
        ha, hb = (max(voda + sv, tlo(*m['tacke'][i])) for i in (0, -1))
        if 'kota' in p_: ha = hb = p_['kota']
        m['kote'] = [float(ha), float(hb)]


class Prilazi:
    """podiže ceste uz most: po udaljenosti cestom od kraja ploče visina prelazi u kotu kraja"""

    def __init__(self, pod, mostovi, k, tlo):
        cfg = k['teren']['mostovi_auto']
        self.mostovi = mostovi; self.graf = {}; self.gusto = {}
        for r in pod['roads']:
            if r['kind'] in PJESACKE or len(r['points']) < 2: continue
            g = [tuple(r['points'][0][:2])]
            for a, b in zip(r['points'][:-1], r['points'][1:]):
                d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, math.ceil(d / 2.0))
                g += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
            self.gusto[r['id']] = g
            for a, b in zip(g[:-1], g[1:]):
                d = math.hypot(b[0] - a[0], b[1] - a[1])
                self.graf.setdefault(kljuc(a), []).append((kljuc(b), d)); self.graf.setdefault(kljuc(b), []).append((kljuc(a), d))
        cvorovi = np.array(list(self.graf))
        self.izvori = []
        for m in mostovi:
            for i, h in zip((0, -1), m['kote']):
                e = m['tacke'][i]
                porast = max(0.0, h - tlo(*e))
                duz = min(cfg.get('rampa_najvise', 36.0), max(cfg.get('rampa_najmanje', 12.0), porast * cfg.get('rampa_po_metru', 16.0)))
                du = np.hypot(cvorovi[:, 0] - e[0], cvorovi[:, 1] - e[1])
                poceci = [(float(du[j]), tuple(cvorovi[j])) for j in np.nonzero(du < 2.2)[0]]
                self.izvori.append((self._dijkstra(poceci, duz), duz, h))

    def _dijkstra(self, poceci, najdalje):
        dist = {}; red = [(d, (float(p[0]), float(p[1]))) for d, p in poceci]; heapq.heapify(red)
        while red:
            d, p = heapq.heappop(red)
            if p in dist or d > najdalje: continue
            dist[p] = d
            for q, l in self.graf.get(p, []):
                if q not in dist: heapq.heappush(red, (d + l, q))
        return dist

    def digni(self, rid, px, pz, h):
        """vraća nove visine uzoraka ceste i udio prilaza (1 na kraju ploče, 0 daleko)"""
        udio = np.zeros(len(h))
        g = self.gusto.get(rid)
        if not g: return h, udio
        cs = _duzine(g); kl = [kljuc(p) for p in g]
        s = _duzine(np.c_[px, pz])
        s *= cs[-1] / max(s[-1], 1e-6)
        zbir = np.zeros(len(h)); tezine = np.zeros(len(h))     # više krajeva: bliži odlučuje o koti
        for dist, duz, kota in self.izvori:
            di = np.array([dist.get(c, np.inf) for c in kl])
            if not np.isfinite(di).any(): continue
            d = np.interp(s, cs, np.where(np.isfinite(di), di, 10 * duz))
            w = np.clip(1 - d / duz, 0, 1); w = w * w * (3 - 2 * w)
            t = w / (d * d + 0.25)
            zbir += t * kota; tezine += t; udio = np.maximum(udio, w)
        cilj = np.where(tezine > 0, zbir / np.maximum(tezine, 1e-12), h)
        return h + (cilj - h) * udio, udio

    def ploca(self, px, pz, h, pola=4.0):
        """uzorci iznad same ploče dobiju njenu visinu"""
        for m in self.mostovi:
            t = np.asarray(m['tacke']); cs = _duzine(m['tacke']); L = cs[-1]
            ha, hb = m['kote']
            for i, (x, z) in enumerate(zip(px, pz)):
                if abs(x - t[0, 0]) > L + pola or abs(z - t[0, 1]) > L + pola: continue
                d = np.hypot(t[:, 0] - x, t[:, 1] - z); j = int(d.argmin())
                if d[j] < (pola if 0 < j < len(t) - 1 else 1.2): h[i] = ha + (hb - ha) * cs[j] / L
        return h
