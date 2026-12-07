"""Kameni zidovi za odbranu od poplava uz Sanu (konfiguracija 'zidovi_sane'); poziva ih faza teren.

Zid ide po zadanoj liniji (po potrebi se odmakne prema rijeci da ne stoji na cesti). Tlo iza zida
ostaje kakvo je, a pojas prema rijeci spušta se za 'pad' metara, ali ne ispod vode.

Mreža terena je gruba (3 m), pa kosina ne može biti okomita: tjemena se spuštaju već malo iza zida,
tako da cijela kosina ostane iza njega, a modul zidovi_sane preko nje vrati ravno tlo ('traka').
"""
import math
import numpy as np
from scipy import ndimage

KORAK = 1.5                                   # razmak tačaka zida


def _razmaknuto(tacke, korak):
    a = np.asarray(tacke, float)
    cs = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]
    s = np.linspace(0, cs[-1], max(2, int(round(cs[-1] / korak)) + 1))
    p = np.c_[np.interp(s, cs, a[:, 0]), np.interp(s, cs, a[:, 1])]
    q = ndimage.uniform_filter1d(p, 7, axis=0, mode='nearest')      # ruka na snimku nije mirna
    q[0], q[-1] = p[0], p[-1]
    return q


def _normale(p, X0, Z0, S, voda):
    """jedinične normale prema rijeci; strana se bira za cijeli zid"""
    u = np.gradient(p, axis=0); u /= np.linalg.norm(u, axis=1)[:, None]
    n = np.c_[-u[:, 1], u[:, 0]]

    def do_vode(q, v):
        for d in range(1, 60):
            i = int(round((q[1] + v[1] * d - Z0) / S)); j = int(round((q[0] + v[0] * d - X0) / S))
            if voda[i, j]: return d
        return 60
    glasova = sum(np.sign(do_vode(q, -v) - do_vode(q, v)) for q, v in zip(p[::4], n[::4]))
    return u, n if glasova >= 0 else -n


def _udaljenost(t, a, b):
    d = b - a; s = max(0.0, min(1.0, float((t - a) @ d) / max(1e-9, float(d @ d))))
    return float(np.linalg.norm(t - a - d * s)), a + d * s


def _unutra(poli, t):
    h = False
    for i in range(len(poli)):
        (ax, az), (bx, bz) = poli[i - 1], poli[i]
        if (az > t[1]) != (bz > t[1]) and t[0] < ax + (bx - ax) * (t[1] - az) / (bz - az): h = not h
    return h


def primijeni(cfg, pod, ceste, H, W, voda, X, Z, S):
    """vraća (H za mrežu, Hv za predmete na tlu, zidove za zidovi.json); mijenja profile staza"""
    X0, Z0 = float(X[0, 0]), float(Z[0, 0])
    gl = lambda A, p: ndimage.map_coordinates(A, [(p[:, 1] - Z0) / S, (p[:, 0] - X0) / S], order=1, mode='nearest')
    H0 = H.copy(); Hm = H.copy(); iza = np.zeros(H.shape, bool)
    rubovi = (S * 1.45, S * 2.9)                  # do kud se iza zida spuštaju tjemena i seže traka
    segmenti = []
    for c in ceste:
        a = np.array(c['tacke'])[:, :2]
        for p, q in zip(a[:-1], a[1:]): segmenti.append((p, q, c))
    kuce = [(np.array(b['points'], float).min(0), np.array(b['points'], float).max(0), b['points']) for b in pod['buildings']]

    # ceste (ne staze) i okolina mostova: tu se tlo na strani rijeke ne dira
    cuvaj = np.zeros(H.shape, bool)
    for p, q, c in segmenti:
        if c['vrsta'] in ('footway', 'path'): continue
        pola = 14.0 if c['most'] else c['sirina'] / 2 + c['trotoar'] + 1.0
        j0 = max(0, int((min(p[0], q[0]) - pola - X0) / S)); j1 = min(H.shape[1], int((max(p[0], q[0]) + pola - X0) / S) + 2)
        i0 = max(0, int((min(p[1], q[1]) - pola - Z0) / S)); i1 = min(H.shape[0], int((max(p[1], q[1]) + pola - Z0) / S) + 2)
        if i0 >= i1 or j0 >= j1: continue
        sx, sz = X[i0:i1, j0:j1], Z[i0:i1, j0:j1]; d = q - p
        t = np.clip(((sx - p[0]) * d[0] + (sz - p[1]) * d[1]) / max(1e-6, float(d @ d)), 0, 1)
        cuvaj[i0:i1, j0:j1] |= np.hypot(sx - p[0] - t * d[0], sz - p[1] - t * d[1]) < pola

    zidovi = []
    for zid in cfg['zidovi']:
        p = _razmaknuto(zid['tacke'], KORAK)
        u, n = _normale(p, X0, Z0, S, voda)
        # odmak prema rijeci da zid ne stoji na cesti koja ide uz njega
        F = np.full(len(p), cfg.get('odmak', 0.8))
        for i, t in enumerate(p):
            for a, b, c in segmenti:
                if c['vrsta'] in ('footway', 'path') or c['most']: continue
                if abs(a[0] - t[0]) > 40 or abs(a[1] - t[1]) > 40: continue
                d, blizu = _udaljenost(t, a, b)
                smjer = (b - a) / max(1e-6, np.linalg.norm(b - a))
                if d > 12 or abs(float(smjer @ u[i])) < 0.8: continue
                os_ = float((blizu - t) @ n[i]); pola = c['sirina'] / 2 + c['trotoar'] + 0.4
                if os_ - pola < F[i] and os_ + pola > F[i]: F[i] = min(os_ + pola, cfg.get('najveci_odmak', 6.0))
        F = ndimage.uniform_filter1d(ndimage.maximum_filter1d(F, 9), 9, mode='nearest')
        q = p + n * F[:, None]
        uq = np.gradient(q, axis=0); uq /= np.linalg.norm(uq, axis=1)[:, None]
        nq = np.c_[-uq[:, 1], uq[:, 0]]
        nq *= np.sign((nq * n).sum(1))[:, None]

        s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; L = s[-1]
        tlo = ndimage.uniform_filter1d(gl(H0, q), 9, mode='nearest')
        pri_kraju = np.clip(np.minimum(s, L - s) / cfg.get('prijelaz', 8.0), 0, 1)
        dno = np.minimum(np.maximum(gl(W, q) + 0.45, tlo - cfg['pad'] * pri_kraju), tlo)

        # spuštanje tla: za svaku ćeliju najbliža dužina zida i strana (dalje > 0 prema rijeci)
        naj = np.full(H.shape, 1e9); strana = np.zeros(H.shape); razina = np.zeros(H.shape); kraj = np.zeros(H.shape, bool)
        sirina = cfg.get('pojas', 30.0)
        for i in range(len(q) - 1):
            a, b = q[i], q[i + 1]; d = b - a
            j0 = max(0, int((min(a[0], b[0]) - sirina - X0) / S)); j1 = min(H.shape[1], int((max(a[0], b[0]) + sirina - X0) / S) + 2)
            i0 = max(0, int((min(a[1], b[1]) - sirina - Z0) / S)); i1 = min(H.shape[0], int((max(a[1], b[1]) + sirina - Z0) / S) + 2)
            sx, sz = X[i0:i1, j0:j1], Z[i0:i1, j0:j1]
            tt = ((sx - a[0]) * d[0] + (sz - a[1]) * d[1]) / max(1e-6, float(d @ d)); t = np.clip(tt, 0, 1)
            dx, dz = sx - a[0] - t * d[0], sz - a[1] - t * d[1]
            dd = np.hypot(dx, dz); m = dd < naj[i0:i1, j0:j1]
            m_n = nq[i] + nq[i + 1]; m_n /= np.linalg.norm(m_n)
            naj[i0:i1, j0:j1][m] = dd[m]
            strana[i0:i1, j0:j1][m] = (dx * m_n[0] + dz * m_n[1])[m]
            razina[i0:i1, j0:j1][m] = (dno[i] + (dno[i + 1] - dno[i]) * t)[m]
            van = ((i == 0) & (tt < 0)) | ((i == len(q) - 2) & (tt > 1))     # iza kraja zida
            kraj[i0:i1, j0:j1][m] = van[m]
        spusti = (naj < sirina) & ~kraj & (strana > -rubovi[0]) & ~voda & ~((strana > 0) & cuvaj)
        tezina = np.clip((sirina - naj) / 8.0, 0, 1)
        nova = Hm + (np.minimum(Hm, razina) - Hm) * tezina
        Hm = np.where(spusti, nova, Hm)
        iza |= spusti & (strana <= 0)

        # otvori: ceste i staze koje sijeku zid, i mjesta gdje je u zidu kuća
        otvor = np.zeros(len(q), bool); kuca = np.zeros(len(q), bool)
        for i, t in enumerate(q):
            for a, b, c in segmenti:
                if abs(a[0] - t[0]) > 40 or abs(a[1] - t[1]) > 40: continue
                d, _ = _udaljenost(t, a, b)
                smjer = (b - a) / max(1e-6, np.linalg.norm(b - a))
                popreko = abs(float(smjer @ uq[i])) < 0.75
                pola = c['sirina'] / 2
                if (popreko and d < pola + 0.3) or (c['vrsta'] not in ('footway', 'path') and d < pola - 0.2): otvor[i] = True
            kuca[i] = any(lo[0] <= t[0] <= hi[0] and lo[1] <= t[1] <= hi[1] and _unutra(poli, t) for lo, hi, poli in kuce)

        trake = []
        for o_ in np.linspace(0.0, -rubovi[1], 7):
            r = q + nq * o_
            trake.append(gl(H0, r))
        trake = np.array(trake).T
        zidovi.append({'ime': zid['ime'], 'stil': zid.get('stil', 'stari'), 'traka': rubovi[1],
                       'tacke': [{'p': q[i].round(3).tolist(), 'n': nq[i].round(4).tolist(),
                                  'tlo': round(float(tlo[i]), 3), 'dno': round(float(dno[i]), 3),
                                  'otvor': bool(otvor[i]), 'kuca': bool(kuca[i]),
                                  'h': trake[i].round(3).tolist()} for i in range(len(q))]})

    # staze na strani rijeke leže na spuštenom tlu
    for c in ceste:
        if c['vrsta'] not in ('footway', 'path') or c['most']: continue
        a = np.array(c['tacke']); novo = gl(Hm, a[:, :2]); staro = gl(H0, a[:, :2])
        m = (novo < staro - 0.05) & (gl(iza.astype(float), a[:, :2]) < 0.5)
        if m.any():
            a[:, 2] = np.where(m, novo, a[:, 2]); c['tacke'] = a.round(3).tolist()
    return Hm, np.where(iza, H0, Hm), zidovi
