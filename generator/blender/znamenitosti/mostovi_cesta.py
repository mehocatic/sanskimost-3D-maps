# Faza znamenitosti (generator): konstrukcija automatskih mostova preko potoka i rijeka (faze/mostovi.py
# -> build/<okvir>/mostovi.json). Kolovoz i trotoar crta scena kao i na ostatku ceste; ovdje su ploča
# pod njima, vijenci, ograde po vrsti ceste, upornjaci na rubu vode i stubovi u koritu.
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

ZR = k['z_ref']
mostovi = citaj(izlaz(o['ime'], 'mostovi.json'))
ceste = citaj(izlaz(o['ime'], 'ceste.json'))
_t = np.load(izlaz(o['ime'], 'teren.npz'))
C_, x0_, z0_, S_ = _t['C'], float(_t['x0']), float(_t['z0']), float(_t['korak'])
VODA = json.loads(str(_t['klase']))['voda']

def na_vodi(p):
    i = int(round((-p.y - z0_) / S_)); j = int(round((p.x - x0_) / S_))
    return 0 <= i < C_.shape[0] and 0 <= j < C_.shape[1] and C_[i, j] == VODA

_stara = D.collections.get('Mostovi preko potoka')               # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Mostovi preko potoka')
m = kit.Mreza('Mostovi · konstrukcija')
BETON = boja('#bab6ac'); BETON_T = boja('#98948a'); VIJENAC = boja('#d2cfc5'); METAL = boja('#8d949a'); CIJEV = boja('#6f747a'); ZUTA = boja('#e0ac12')
GLAVNE = ('primary', 'secondary', 'tertiary', 'primary_link', 'tertiary_link')

# kolovozi svih cesta: ograda mosta ne smije preko ulice koja se spaja uz most
polja = {}
for c in ceste:
    if c['vrsta'] in ('footway', 'path'): continue
    for p, q in zip(c['tacke'][:-1], c['tacke'][1:]):
        a, b = B(p), B(q); pola = c['sirina'] / 2 + c['trotoar']
        for gx in range(int((min(a.x, b.x) - pola) // 20), int((max(a.x, b.x) + pola) // 20) + 1):
            for gy in range(int((min(a.y, b.y) - pola) // 20), int((max(a.y, b.y) + pola) // 20) + 1):
                polja.setdefault((gx, gy), []).append((a, b, c['sirina'] / 2, pola))

def na_kolovozu(t, s_trotoarom=False):
    for a, b, kol, sve in polja.get((int(t.x // 20), int(t.y // 20)), []):
        pola = sve if s_trotoarom else kol
        d = b - a; u = max(0.0, min(1.0, (t - a).dot(d) / max(1e-6, d.length_squared)))
        if (t - a - d * u).length < pola - 0.1: return True
    return False

zauzeto = []                                    # za uklanjanje drveća i svjetiljki: (tačka, poluprečnik)
for mo in mostovi:
    P = [B(p) for p in mo['tacke']]
    duz = [0.0]
    for a, b in zip(P[:-1], P[1:]): duz.append(duz[-1] + (b - a).length)
    L = duz[-1]; ha, hb = (h - ZR for h in mo['kote']); voda = mo['voda'] - ZR
    def mjesto(s):
        s = min(max(s, 0.0), L)
        i = 0
        while i < len(P) - 2 and duz[i + 1] < s: i += 1
        u = (P[i + 1] - P[i]).normalized()
        return P[i] + u * (s - duz[i]), u, Vector((-u.y, u.x))
    def kota(s): return ha + (hb - ha) * min(max(s / L, 0.0), 1.0)
    glavna = mo['vrsta'] in GLAVNE
    tip = mo.get('ograda') or ('metal' if glavna else 'cijev' if mo['makadam'] else 'beton')
    pola = mo['sirina'] / 2 + mo['trotoar'] + 0.35            # polovina ploče
    deb = 0.6 if glavna else 0.45
    br = max(2, int(round(L / 2.0)))
    for i in range(br):
        s0, s1 = L * i / br, L * (i + 1) / br
        (a, _, na), (b, _, nb) = mjesto(s0), mjesto(s1)
        z0, z1 = kota(s0) - 0.03, kota(s1) - 0.03
        la, ra = a + na * pola, a - na * pola; lb, rb = b + nb * pola, b - nb * pola
        # ploča: gornja i donja ploha i dva boka
        m.poly([(ra.x, ra.y, z0), (rb.x, rb.y, z1), (lb.x, lb.y, z1), (la.x, la.y, z0)], BETON)
        m.poly([(la.x, la.y, z0 - deb), (lb.x, lb.y, z1 - deb), (rb.x, rb.y, z1 - deb), (ra.x, ra.y, z0 - deb)], BETON_T)
        for p, q in ((la, lb), (rb, ra)):
            zp, zq = (z0, z1) if p is la else (z1, z0)
            obje_strane(m, [(p.x, p.y, zp - deb), (q.x, q.y, zq - deb), (q.x, q.y, zq), (p.x, p.y, zp)], BETON)
        # vijenac i ograda na oba ruba
        for st in (-1, 1):
            p, q = a + na * st * (pola - 0.17), b + nb * st * (pola - 0.17)
            c = (p + q) / 2
            if na_kolovozu(c) or na_kolovozu(p) or na_kolovozu(q): continue
            d = q - p; ang = math.atan2(d.y, d.x); l = d.length + 0.03; zc = (z0 + z1) / 2 + 0.03
            m.kutija(c.x, c.y, zc - 0.12, l, 0.34, 0.34, ang, VIJENAC)
            if tip == 'beton':                  # obična betonska ograda: stupići i puna greda
                m.kutija(p.x, p.y, z0 + 0.2, 0.26, 0.26, 0.78, ang, VIJENAC)
                greda(m, (p.x, p.y, z0 + 0.82), (q.x, q.y, z1 + 0.82), 0.2, VIJENAC)
                greda(m, (p.x, p.y, z0 + 0.5), (q.x, q.y, z1 + 0.5), 0.1, BETON)
            elif tip == 'metal':                # čelična ograda s gustim šipkama
                m.kutija(p.x, p.y, z0 + 0.2, 0.14, 0.14, 1.05, ang, CIJEV)
                greda(m, (p.x, p.y, z0 + 1.22), (q.x, q.y, z1 + 1.22), 0.12, METAL)
                greda(m, (p.x, p.y, z0 + 0.42), (q.x, q.y, z1 + 0.42), 0.07, METAL)
                for j in range(1, 6):
                    r = p.lerp(q, j / 6); zr = z0 + (z1 - z0) * j / 6
                    m.kutija(r.x, r.y, zr + 0.42, 0.05, 0.05, 0.8, ang, METAL)
            elif tip == 'zuta':                 # niski betonski vijenac i žuta cijevna ograda (Otoke kod TNG-a, Street View)
                m.kutija(p.x, p.y, z0 + 0.2, 0.12, 0.12, 1.0, ang, ZUTA)
                greda(m, (p.x, p.y, z0 + 1.1), (q.x, q.y, z1 + 1.1), 0.08, ZUTA)
                greda(m, (p.x, p.y, z0 + 0.65), (q.x, q.y, z1 + 0.65), 0.07, ZUTA)
                greda(m, (p.x, p.y, z0 + 0.35), (q.x, q.y, z1 + 0.35), 0.06, ZUTA)
            else:                               # makadamski most: cijevi
                m.kutija(p.x, p.y, z0 + 0.2, 0.12, 0.12, 0.85, ang, CIJEV)
                greda(m, (p.x, p.y, z0 + 1.0), (q.x, q.y, z1 + 1.0), 0.1, CIJEV)
    # krajnji stupovi ograde
    for s in (0.0, L):
        p, _, n = mjesto(s)
        for st in (-1, 1):
            q = p + n * st * (pola - 0.17)
            if not na_kolovozu(q): m.kutija(q.x, q.y, kota(s) - 0.1, 0.42, 0.42, 1.25 if tip == 'beton' else 1.45, 0.0, BETON)
    # upornjaci na rubu vode i stubovi u koritu
    mokro = [s for s in (L * i / 80 for i in range(81)) if na_vodi(mjesto(s)[0])]
    if mokro:
        w0, w1 = mokro[0], mokro[-1]
        dno = voda - 1.8
        def stub(s, duzina, sir, rgb):
            p, u, _ = mjesto(s)
            m.kutija(p.x, p.y, dno, duzina, sir, kota(s) - 0.03 - deb - dno, math.atan2(u.y, u.x), rgb)
        for s, smjer in ((max(0.8, w0 - 0.3), 1), (min(L - 0.8, w1 + 0.3), -1)):
            stub(s, 1.3, 2 * pola + 0.25, BETON_T)
            p, u, n = mjesto(s)
            for st in (-1, 1):                  # krilni zidovi prema obali
                q = p - u * smjer * 1.3 + n * st * (pola + 0.02)
                if any(na_kolovozu(q + u * d) for d in (-1.2, 0.0, 1.2)): continue
                m.kutija(q.x, q.y, dno, 2.4, 0.35, kota(s) - 0.25 - dno, math.atan2(u.y, u.x), BETON_T)
        raspon = w1 - w0
        broj = 0 if raspon < 5.0 else 1 if raspon < 14.0 else 2
        for i in range(broj):
            s = w0 + raspon * (i + 1) / (broj + 1)
            stub(s, 0.7, 2 * pola - 1.0, BETON)
            p, u, _ = mjesto(s)
            m.kutija(p.x, p.y, kota(s) - 0.03 - deb - 0.3, 1.0, 2 * pola - 0.4, 0.3, math.atan2(u.y, u.x), VIJENAC)
    for s in (L * i / 12 for i in range(13)): zauzeto.append((mjesto(s)[0], pola + 1.6))

# potporni zidovi cesta uz potok: gdje je korito tik uz rub, zid od vode do kolovoza s niskim rubnjakom
KAMEN = [boja(h) for h in ('#a8a296', '#97918a', '#b6b0a2')]
zidova = 0
for ob_ in citaj(izlaz(o['ime'], 'obale.json')):
    t = ob_['tacke']; rub = ob_['sirina'] / 2 + ob_['trotoar'] + 0.1
    for i, (p_, q_) in enumerate(zip(t[:-1], t[1:])):
        a, b = B(p_), B(q_); d = b - a
        if d.length < 0.2: continue
        u = d.normalized(); n = Vector((-u.y, u.x)); ang = math.atan2(u.y, u.x)
        z = (p_[2] + q_[2]) / 2 - ZR; w = (p_[3] + q_[3]) / 2 - ZR
        for st in (-1, 1):
            c = (a + b) / 2 + n * st * rub
            if not (na_vodi(c) or na_vodi(c + n * st * 1.5)) or zt(*(c + n * st * 1.5)) > z - 0.5: continue
            kraj = n * st * rub
            if any(na_kolovozu(r, True) for r in (a + kraj, c, b + kraj)): continue        # spoj s drugom ulicom
            m.kutija(c.x, c.y, w - 1.5, d.length + 0.06, 0.4, z - (w - 1.5), ang, KAMEN[(i // 2) % 3])
            m.kutija(c.x, c.y, z, d.length + 0.08, 0.5, 0.2, ang, VIJENAC)
            zidova += 1
    zauzeto += [(B(p_), ob_['sirina'] / 2 + ob_['trotoar'] + 0.9) for p_ in t]      # bez drveća na kolovozu

m.objekat(col, kit.mat_atribut('Mostovi · beton', 0.8))
log('potpornih zidova', zidova)
if zauzeto:
    T_ = np.array([(p.x, p.y, r) for p, r in zauzeto])
    ocisti_zelenilo(lambda t: bool((np.hypot(T_[:, 0] - t.x, T_[:, 1] - t.y) < T_[:, 2]).any()))
log('mostova preko potoka', len(mostovi))
