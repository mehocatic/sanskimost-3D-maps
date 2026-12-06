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
