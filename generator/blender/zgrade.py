"""Zgrade iz OSM tlocrta, složene iz dijelova: zidovi, krov (ravan / dvije vode / četverovodni),
prozori s okvirima, radnje u prizemlju uz glavne ulice, vrata, balkoni, dimnjaci, atika.

Krov je prenesen iz web aplikacije (src/buildings.ts): orijentacija po najmanjem opisanom
pravougaoniku, ravni krovovi su ravni poligon, kosi krov je minimum ravni (strana i, kod
četverovodnog, čela). Radi za bilo koji tlocrt (L, U, nepravilan).

Svaka zgrada ima svoje sjeme (iz OSM id-a): ista zgrada je ista pri svakoj izgradnji,
a susjedne se razlikuju bojom, prozorima, balkonima i krovom.
"""
import math, random, hashlib
from mathutils import Vector, geometry
import kit

FASADE = [(0.93, 0.88, 0.79), (0.84, 0.76, 0.59), (0.86, 0.73, 0.59), (0.81, 0.83, 0.78), (0.71, 0.68, 0.63),
          (0.91, 0.82, 0.58), (0.73, 0.67, 0.58), (0.78, 0.59, 0.52), (0.86, 0.84, 0.78), (0.95, 0.94, 0.91),
          (0.88, 0.80, 0.70), (0.80, 0.70, 0.55), (0.96, 0.96, 0.94), (0.90, 0.72, 0.42), (0.88, 0.56, 0.36),
          (0.66, 0.74, 0.56), (0.62, 0.72, 0.80), (0.93, 0.74, 0.66), (0.76, 0.40, 0.30), (0.74, 0.84, 0.74),
          (0.95, 0.86, 0.55), (0.60, 0.60, 0.62), (0.85, 0.65, 0.50)]
BLOK_OPEKA = (0.60, 0.57, 0.53)        # nedovršena fasada od sive blok-opeke (česta u BiH)
CRIJEP = [(0.62, 0.27, 0.17), (0.55, 0.25, 0.16), (0.70, 0.35, 0.22), (0.72, 0.40, 0.26), (0.47, 0.27, 0.21),
          (0.68, 0.42, 0.29), (0.42, 0.25, 0.19), (0.30, 0.29, 0.30), (0.37, 0.34, 0.33), (0.74, 0.30, 0.15),
          (0.50, 0.17, 0.12), (0.33, 0.18, 0.13), (0.22, 0.23, 0.25), (0.78, 0.46, 0.26), (0.60, 0.20, 0.14),
          (0.28, 0.36, 0.28), (0.24, 0.28, 0.38)]
RAVNI = [(0.73, 0.72, 0.68), (0.66, 0.64, 0.59), (0.57, 0.58, 0.55), (0.85, 0.84, 0.78)]
STAKLO = (0.16, 0.20, 0.24); OKVIR = (0.95, 0.94, 0.91); VRATA = (0.34, 0.24, 0.17); IZLOG = (0.20, 0.27, 0.31)
ATIKA = (0.80, 0.79, 0.76); DIMNJAK = (0.60, 0.42, 0.32); OGRADA = (0.85, 0.85, 0.85)
PANEL_SIVA = (0.82, 0.81, 0.77); PANEL_OKER = (0.83, 0.62, 0.36)
# razlike među kućama (bez plavih tonova na vratima i kapcima: noću bi svijetlili kao staklo)
VRATA_B = [VRATA, (0.20, 0.12, 0.08), (0.50, 0.32, 0.16), (0.90, 0.89, 0.86), (0.22, 0.22, 0.23), (0.42, 0.10, 0.09), (0.18, 0.28, 0.16)]
OKVIRI_B = [OKVIR, OKVIR, OKVIR, (0.40, 0.24, 0.12), (0.26, 0.17, 0.11), (0.30, 0.31, 0.32), (0.68, 0.46, 0.24)]
KAPCI = [(0.42, 0.24, 0.12), (0.16, 0.30, 0.18), (0.48, 0.12, 0.10), (0.88, 0.87, 0.83), (0.58, 0.40, 0.22)]
SOKLOVI = [(0.45, 0.43, 0.40), (0.34, 0.24, 0.18), (0.58, 0.54, 0.48), (0.55, 0.28, 0.20), (0.30, 0.30, 0.31)]
DIMNJACI = [DIMNJAK, (0.52, 0.24, 0.17), (0.86, 0.84, 0.80), (0.55, 0.54, 0.52)]
OGRADE = [OGRADA, (0.20, 0.20, 0.21), (0.46, 0.28, 0.15), (0.78, 0.78, 0.76), (0.50, 0.14, 0.11)]
VISINA_ETAZE = 3.0

def _povrsina(r):
    return sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(len(r))) / 2

def _cisti(pts):
    r = []
    for p in pts:
        if not r or math.hypot(p[0] - r[-1][0], p[1] - r[-1][1]) > 0.05: r.append(p)
    if len(r) > 2 and math.hypot(r[0][0] - r[-1][0], r[0][1] - r[-1][1]) < 0.05: r.pop()
    return r

def _dseg(p, a, b):
    d = b - a; L = d.length_squared
    t = 0 if L == 0 else max(0, min(1, (p - a).dot(d) / L)); return (p - a - d * t).length

def izgradi(zgrade, kol, h_at, glavne, zona, preskoci=(), boje=None):
    """preskoci: OSM id-ovi koje gradi faza znamenitosti; boje: {id: {'fasada': rgb, 'krov': rgb}}"""
    boje = boje or {}
    zid = kit.Mreza('Zgrade · zidovi'); krov = kit.Mreza('Zgrade · krovovi'); pro = kit.Mreza('Zgrade · prozori')
    okv = kit.Mreza('Zgrade · okviri'); bal = kit.Mreza('Zgrade · balkoni'); dim = kit.Mreza('Zgrade · dimnjaci')
    glavne_xy = [[Vector((p[0], -p[1])) for p in g] for g in glavne]
    zc = Vector((zona['centar'][0], -zona['centar'][1])); zr = zona['radijus']
    st = {'ukupno': 0, 'ravni': 0, 'dvije_vode': 0, 'cetverovodni': 0, 'radnje': 0, 'balkoni': 0, 'opeka': 0, 'preskoceno': 0}
    for b in zgrade:
        if b['id'] in preskoci: st['znamenitost'] = st.get('znamenitost', 0) + 1; continue
        ring = _cisti([(x, -z) for x, z in b['points']])
        if len(ring) < 3 or abs(_povrsina(ring)) < 4: st['preskoceno'] += 1; continue
        if _povrsina(ring) < 0: ring.reverse()
        r = random.Random(int(hashlib.md5(b['id'].encode()).hexdigest()[:8], 16))
        P = [Vector(p) for p in ring]; n = len(P)
        cx = sum(p.x for p in P) / n; cy = sum(p.y for p in P) / n
        base = h_at(cx, -cy); low = min(h_at(p.x, -p.y) for p in P) - 0.4
        hgt = float(b.get('height') or 6.0); tags = b.get('tags', {})
        # najmanji opisani pravougaonik -> smjer sljemena
        best = None
        for i in range(n):
            a_, b_ = P[i], P[(i + 1) % n]; d = b_ - a_
            if d.length < 0.2: continue
            u = d.normalized(); v = Vector((-u.y, u.x))
            al = [p.dot(u) for p in P]; ac = [p.dot(v) for p in P]
            w, h = max(al) - min(al), max(ac) - min(ac)
            if best is None or w * h < best[0]:
                best = (w * h, u, v, al, ac, w, h)
        area, u, v, al, ac, w, h = best
        if w < h: u, v = v, Vector((-v.y, v.x)) * -1; al, ac = [p.dot(u) for p in P], [p.dot(v) for p in P]
        mid = (max(ac) + min(ac)) / 2; half = max(1.0, (max(ac) - min(ac)) / 2)
        amin, amax = min(al), max(al)
        panel = b.get('stil') == 'panel'
        hala = b.get('stil') == 'hala'
        flat = panel or tags.get('roof:shape') == 'flat' or hgt >= 15 or (area > 800 and not hala) or b.get('holes')
        rise = 0.0 if flat else min(half * 0.48, 4.5, hgt * 0.4)
        if hala and rise: rise = min(rise, half * 0.18, 2.2)
        eave = base + hgt - rise
        hip = (not flat) and not hala and n <= 6 and (tags.get('roof:shape') == 'hipped' or (not tags.get('roof:shape') and r.random() < 0.54))
        mjera = lambda p: p.dot(v) - mid
        planes = [lambda p: 1 - mjera(p) / half, lambda p: 1 + mjera(p) / half]
        if hip:
            run = max(0.5, min(half * 0.85, (amax - amin) * 0.39))
            planes += [lambda p: (p.dot(u) - amin) / run, lambda p: (amax - p.dot(u)) / run]
        top = lambda p: eave + rise * max(0.0, min(f(p) for f in planes))
        st['ukupno'] += 1; st['ravni' if flat else ('cetverovodni' if hip else 'dvije_vode')] += 1
        kuca = hgt < 10 and not flat and not hala
        opeka = kuca and r.random() < 0.12; st['opeka'] += opeka
        fas = BLOK_OPEKA if opeka else r.choice(FASADE)
        fas = tuple(min(1, c * r.uniform(0.95, 1.04)) for c in fas)
        krov_b = r.choice(RAVNI) if flat else r.choice(CRIJEP)
        if b['id'] in boje:   # boje provjerene na Street Viewu
            fas = tuple(boje[b['id']].get('fasada', fas)); krov_b = tuple(boje[b['id']].get('krov', krov_b))
        if panel: fas = PANEL_SIVA; krov_b = (0.62, 0.61, 0.58)
        if hala: fas = (0.76, 0.77, 0.76); krov_b = (0.70, 0.72, 0.73)
        fas = tuple(b.get('fasada', fas)); krov_b = tuple(b.get('krov', krov_b))
        # --- izgled ove kuće (isti pri svakoj izgradnji, različit od susjeda) ---
        dnevni = random.Random(int(hashlib.md5(('izgled ' + b['id']).encode()).hexdigest()[:8], 16))
        obicna = not (panel or hala or b.get('detalj'))
        stil_p = dnevni.choice(['obican', 'dvokrilni', 'dvokrilni', 'kriz', 'kapci', 'rolete', 'siroki']) if obicna else 'obican'
        okvir_b = dnevni.choice(OKVIRI_B) if obicna else OKVIR
        vrata_b = dnevni.choice(VRATA_B); kapci_b = dnevni.choice(KAPCI); ograda_b = dnevni.choice(OGRADE)
        sokl = dnevni.choice(SOKLOVI) if obicna and not opeka and dnevni.random() < 0.55 else None
        prizemlje = None; zabat = fas; vijenac = None
        if obicna and not opeka:
            if kuca and dnevni.random() < 0.18: prizemlje = tuple(min(1, c * 0.55 + d * 0.45) for c, d in zip(fas, dnevni.choice(SOKLOVI)))
            if rise and dnevni.random() < 0.16: zabat = dnevni.choice([(0.46, 0.28, 0.15), (0.34, 0.20, 0.12), (0.92, 0.90, 0.85), (0.70, 0.50, 0.30)])
            if dnevni.random() < 0.15: vijenac = (0.94, 0.93, 0.89)
        # --- zidovi (zabati prate krov) ---
        for i in range(n):
            a_, b_ = P[i], P[(i + 1) % n]
            dijelovi = [a_, b_]
            if rise and mjera(a_) * mjera(b_) < 0:
                t = mjera(a_) / (mjera(a_) - mjera(b_)); dijelovi = [a_, a_ + (b_ - a_) * t, b_]
            for p, q in zip(dijelovi[:-1], dijelovi[1:]):
                zid.poly([(p.x, p.y, low), (q.x, q.y, low), (q.x, q.y, min(eave, top(q))), (p.x, p.y, min(eave, top(p)))], fas)
                if rise and (top(p) > eave + 0.02 or top(q) > eave + 0.02):          # zabat (nekad obložen drvetom)
                    dg = [(p.x, p.y, eave), (q.x, q.y, eave)]
                    if top(q) > eave + 0.02: dg.append((q.x, q.y, top(q)))
                    if top(p) > eave + 0.02: dg.append((p.x, p.y, top(p)))
                    zid.poly(dg, zabat)
            out_ = Vector(((b_ - a_).y, -(b_ - a_).x)).normalized()
            def pojas(z_od, z_do, rgb, van):
                p0 = a_ + out_ * van; p1 = b_ + out_ * van
                okv.poly([(p0.x, p0.y, z_od), (p1.x, p1.y, z_od), (p1.x, p1.y, z_do), (p0.x, p0.y, z_do)], rgb)
            if prizemlje: pojas(base, base + min(2.9, eave - base - 0.3), prizemlje, 0.012)
            if sokl: pojas(low, base + 0.55, sokl, 0.022)
            if vijenac and eave - base > 4: pojas(base + 2.92, base + 3.08, vijenac, 0.03)
        # --- panel: dva oker pojasa s balkonima na dugim fasadama, siva sredina i krajevi ---
        if panel:
            for i in range(n):
                a_, b_ = P[i], P[(i + 1) % n]; d = b_ - a_; L = d.length
                if L < 14: continue
                ud = d / L; out = Vector((ud.y, -ud.x))
                for od, do in ((0.08, 0.38), (0.62, 0.92)):
                    p0 = a_ + d * od + out * 0.015; p1 = a_ + d * do + out * 0.015
                    bal.poly([(p0.x, p0.y, base + 1.0), (p1.x, p1.y, base + 1.0), (p1.x, p1.y, eave), (p0.x, p0.y, eave)], PANEL_OKER)
        # --- krov ---
        tris = geometry.tessellate_polygon([[Vector((p.x, p.y, 0)) for p in P]])
        def emit(poly):
            if len(poly) < 3: return
            if _povrsina([(p.x, p.y) for p in poly]) < 0: poly = poly[::-1]
            krov.poly([(p.x, p.y, top(p) + 0.02) for p in poly], krov_b)
        for tri in tris:
            pts = [P[i] for i in tri]
            if hip:
                for pl in planes:
                    poly = pts
                    for ot in planes:
                        if ot is pl or not poly: continue
                        nxt = []
                        for j, a_ in enumerate(poly):
                            b_ = poly[(j + 1) % len(poly)]; da = pl(a_) - ot(a_); db = pl(b_) - ot(b_)
                            if da <= 0: nxt.append(a_)
                            if da * db < 0: kk = da / (da - db); nxt.append(a_ + (b_ - a_) * kk)
                        poly = nxt
                    emit(poly)
            elif not rise or all(mjera(p) <= 0 for p in pts) or all(mjera(p) >= 0 for p in pts):
                emit(pts)
            else:
                for sgn in (-1, 1):
                    side = []
                    for j, a_ in enumerate(pts):
                        b_ = pts[(j + 1) % 3]
                        if mjera(a_) * sgn >= 0: side.append(a_)
                        if mjera(a_) * mjera(b_) < 0: tt = mjera(a_) / (mjera(a_) - mjera(b_)); side.append(a_ + (b_ - a_) * tt)
                    emit(side)
        # --- atika na ravnom krovu ---
        if flat:
            for i in range(n):
                a_, b_ = P[i], P[(i + 1) % n]; d = b_ - a_
                if d.length < 0.3: continue
                c = (a_ + b_) / 2; nn = Vector((d.y, -d.x)).normalized() * -0.12
                zid.kutija(c.x + nn.x, c.y + nn.y, eave, d.length + 0.2, 0.25, 0.45, math.atan2(d.y, d.x), (0.82, 0.81, 0.78), dno=False)
            if area > 120 and r.random() < 0.6:   # kućica na krovu
                zid.kutija(cx, cy, eave, min(5, w * 0.25), min(4, h * 0.25), 2.4, math.atan2(u.y, u.x), (0.78, 0.77, 0.74), dno=False)
        # --- prozori, vrata, izlozi, balkoni ---
        ukupna = (base + hgt - rise) - base
        etaze = max(1, int(round(ukupna / VISINA_ETAZE))); fh = ukupna / etaze
        c2 = Vector((cx, cy))
        detalj = not hala                       # prozori i vrata u cijelom gradu (noću svijetle sve kuće)
        uz_cestu = any(_dseg(c2, g[i], g[i + 1]) < 16 for g in glavne_xy for i in range(len(g) - 1))
        radnja = not panel and uz_cestu and hgt >= 6 and r.random() < 0.7; st['radnje'] += radnja
        sir_p = r.choice([1.0, 1.15, 1.3, 1.5]); vis_p = r.choice([1.3, 1.45, 1.6]); korak_p = r.uniform(2.7, 3.4)
        if stil_p == 'siroki': sir_p = dnevni.choice([1.7, 1.95]); vis_p = 1.25; korak_p = dnevni.uniform(3.1, 3.8)
        if stil_p == 'kapci': sir_p = 1.0; korak_p = dnevni.uniform(3.0, 3.5)
        staklo = tuple(b.get('staklo', STAKLO))
        balkoni = not b.get('detalj') and (etaze >= 3 and not kuca and r.random() < 0.55) or (kuca and etaze >= 2 and r.random() < 0.35)
        najduza = max(range(n), key=lambda i: (P[(i + 1) % n] - P[i]).length)
        vrata_ok = False
        for i in range(n if detalj else 0):
            a_, b_ = P[i], P[(i + 1) % n]; d = b_ - a_; L = d.length
            if L < 2.4: continue
            ud = d / L; out = Vector((ud.y, -ud.x))           # vanjska normala (prsten CCW)
            br = max(1, int(L / korak_p)); kor = L / br
            for f in range(etaze):
                zb = base + f * fh
                if f == 0 and radnja:
                    p0 = a_ + ud * 0.35 + out * 0.05; p1 = b_ - ud * 0.35 + out * 0.05
                    pro.poly([(p0.x, p0.y, zb + 0.25), (p1.x, p1.y, zb + 0.25), (p1.x, p1.y, zb + 2.8), (p0.x, p0.y, zb + 2.8)], IZLOG)
                    continue
                for j in range(br):
                    c = a_ + ud * (kor * (j + 0.5))
                    if f == 0 and not vrata_ok and i == najduza and j == br // 2 and not radnja:
                        vrata_ok = True; p0 = c - ud * 0.55 + out * 0.07; p1 = c + ud * 0.55 + out * 0.07
                        pro.poly([(p0.x, p0.y, zb + 0.05), (p1.x, p1.y, zb + 0.05), (p1.x, p1.y, zb + 2.15), (p0.x, p0.y, zb + 2.15)], vrata_b)
                        p0 = c - ud * 0.68 + out * 0.045; p1 = c + ud * 0.68 + out * 0.045
                        okv.poly([(p0.x, p0.y, zb), (p1.x, p1.y, zb), (p1.x, p1.y, zb + 2.28), (p0.x, p0.y, zb + 2.28)], okvir_b)
                        ang = math.atan2(ud.y, ud.x)
                        if obicna and dnevni.random() < 0.55:               # nadstrešnica nad ulazom
                            q = c + out * 0.45; bal.kutija(q.x, q.y, zb + 2.4, 1.9, 0.9, 0.14, ang, dnevni.choice([krov_b, (0.86, 0.85, 0.82)]))
                        if obicna and dnevni.random() < 0.45:               # stepenica
                            q = c + out * 0.35; bal.kutija(q.x, q.y, zb - 0.25, 1.7, 0.7, 0.35, ang, (0.62, 0.60, 0.56))
                        continue
                    z0 = zb + 0.95; z1 = z0 + vis_p
                    if z1 > min(top(a_), top(b_)) - 0.15: continue
                    s = sir_p / 2
                    p0 = c - ud * (s + 0.09) + out * 0.03; p1 = c + ud * (s + 0.09) + out * 0.03
                    okv.poly([(p0.x, p0.y, z0 - 0.12), (p1.x, p1.y, z0 - 0.12), (p1.x, p1.y, z1 + 0.09), (p0.x, p0.y, z1 + 0.09)], okvir_b)
                    p0 = c - ud * s + out * 0.06; p1 = c + ud * s + out * 0.06
                    pro.poly([(p0.x, p0.y, z0), (p1.x, p1.y, z0), (p1.x, p1.y, z1), (p0.x, p0.y, z1)], staklo)
                    def dio(s0, s1, za, zb_, rgb, van):
                        q0 = c + ud * s0 + out * van; q1 = c + ud * s1 + out * van
                        okv.poly([(q0.x, q0.y, za), (q1.x, q1.y, za), (q1.x, q1.y, zb_), (q0.x, q0.y, zb_)], rgb)
                    if stil_p in ('dvokrilni', 'kriz', 'siroki'): dio(-0.05, 0.05, z0, z1, okvir_b, 0.075)
                    if stil_p == 'kriz': dio(-s, s, z0 + vis_p * 0.62, z0 + vis_p * 0.70, okvir_b, 0.08)
                    if stil_p == 'kapci':
                        dio(-s - 0.52, -s - 0.1, z0 - 0.05, z1 + 0.02, kapci_b, 0.05); dio(s + 0.1, s + 0.52, z0 - 0.05, z1 + 0.02, kapci_b, 0.05)
                    if stil_p == 'rolete':
                        dio(-s - 0.09, s + 0.09, z1, z1 + 0.22, kapci_b, 0.09)
                        if dnevni.random() < 0.3: dio(-s, s, z1 - vis_p * dnevni.uniform(0.2, 0.5), z1, kapci_b, 0.085)
                    if obicna and dnevni.random() < 0.9: dio(-s - 0.16, s + 0.16, z0 - 0.18, z0 - 0.1, (0.80, 0.78, 0.73), 0.09)
                    t_ = (j + 0.5) / br
                    u_pojasu = panel and L >= 14 and (0.08 < t_ < 0.38 or 0.62 < t_ < 0.92)
                    if u_pojasu and f >= 1:
                        st['balkoni'] += 1; q = c + out * 0.4
                        bal.kutija(q.x, q.y, zb + 0.02, sir_p + 1.0, 0.8, 1.0, math.atan2(ud.y, ud.x), PANEL_OKER)
                    elif balkoni and not panel and i == najduza and f >= 1 and (j % 2 == 0):
                        st['balkoni'] += 1; ang = math.atan2(ud.y, ud.x); q = c + out * 0.55
                        bal.kutija(q.x, q.y, zb + 0.02, sir_p + 1.3, 1.1, 0.16, ang, (0.86, 0.85, 0.82))
                        qq = c + out * 1.07
                        bal.kutija(qq.x, qq.y, zb + 0.18, sir_p + 1.3, 0.05, 0.95, ang, ograda_b, dno=False)
        # --- dimnjaci, krovne kućice i solarni paneli ---
        if not flat and not hala and area < 450:
            broj = dnevni.choices([0, 1, 2], weights=[12, 60, 28])[0]
            boja_d = dnevni.choice(DIMNJACI); ang = math.atan2(u.y, u.x)
            for j in range(broj):
                p = c2.lerp(P[(j * (n // 2)) % n], dnevni.uniform(0.25, 0.55)); zt = top(p)
                vis = dnevni.uniform(1.2, 1.9); sx = dnevni.uniform(0.45, 0.7)
                dim.kutija(p.x, p.y, zt - 0.6, sx, sx * 1.25, vis, ang, boja_d)
                dim.kutija(p.x, p.y, zt - 0.6 + vis, sx + 0.18, sx * 1.25 + 0.18, 0.12, ang, (0.36, 0.35, 0.34))
            duz = amax - amin
            if obicna and rise > 1.6 and duz > 8 and half > 3 and dnevni.random() < 0.17:      # krovna kućica s prozorom
                strana = dnevni.choice((-1, 1)); al_ = (amin + amax) / 2 + dnevni.uniform(-duz * 0.18, duz * 0.18)
                p = u * al_ + v * (mid + strana * half * 0.55); zt = top(p); out = v * strana
                dim.kutija(p.x, p.y, zt - 0.5, 1.7, 1.5, 1.45, ang, fas)
                dim.kutija(p.x, p.y, zt + 0.95, 2.0, 1.8, 0.16, ang, krov_b)
                f_ = p + out * 0.78; q0 = f_ - u * 0.5 * strana * -1; q1 = f_ + u * 0.5 * strana * -1
                pro.poly([(q0.x, q0.y, zt + 0.05), (q1.x, q1.y, zt + 0.05), (q1.x, q1.y, zt + 0.82), (q0.x, q0.y, zt + 0.82)], STAKLO)
            elif obicna and rise > 1.2 and duz > 9 and dnevni.random() < 0.05:                 # solarni paneli na jednoj vodi
                strana = dnevni.choice((-1, 1)); sred = (amin + amax) / 2
                uglovi = [u * (sred + du) + v * (mid + strana * half * dv) for du, dv in ((-duz * 0.22, 0.2), (duz * 0.22, 0.2), (duz * 0.22, 0.75), (-duz * 0.22, 0.75))]
                if _povrsina([(p.x, p.y) for p in uglovi]) < 0: uglovi.reverse()
                dim.poly([(p.x, p.y, top(p) + 0.12) for p in uglovi], (0.05, 0.07, 0.14))
    for m_ in (zid, krov, pro, okv, bal, dim):
        m_.objekat(kol, kit.mat_atribut(m_.ime, 0.35 if m_ is pro else 0.85))
    return st
