# Faza znamenitosti (generator): svi kružni tokovi u gradu, po Google satelitu. Preko generičkih traka
# (isprekidane linije kroz krug, trotoari i svjetiljke na kolovozu) crta se čist kolovoz u jednom komadu,
# ostrvo s prelaznim pojasom, trokutasta ostrva na svakom ulazu/izlazu (izdignuta ili iscrtana),
# pješački prelazi, linije za propuštanje, trotoar od kraka do kraka (s ivičnjakom i zaobljenim uglom,
# nikad preko kolovoza) i svjetiljke uz vanjski rub.
# Krak = par jednosmjernih OSM krakova (konfiguracija kruzni_tokovi.popis).
import bpy, bmesh, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['kruzni_tokovi']; col = kolekcija('Kružni tokovi')
ceste = {c['id']: c for c in citaj(izlaz(o['ime'], 'ceste.json'))}
ASFALT = kit.boja('asfalt'); LINIJA = kit.boja('oznaka'); TROTOAR = kit.boja('trotoar')
IVIC = boja('#d8d6cd'); KOCKA = boja('#a89d8f'); TRAVA = boja('#6f9a4a'); GRM = boja('#3f6b2f')
CVIJET = boja('#c8564c'); ZUTO = boja('#e0b23c'); KAMEN = boja('#b9b4a9')
m = kit.Mreza('Kružni tokovi · plohe')

def u_poligonu(p, P):
    h = False
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a.y > p.y) != (b.y > p.y) and p.x < a.x + (b.x - a.x) * (p.y - a.y) / (b.y - a.y): h = not h
    return h

def krug(C, r, N=64):
    return [C + Vector((math.cos(2 * math.pi * i / N), math.sin(2 * math.pi * i / N))) * r for i in range(N)]

def prsten(C, r0, r1, dz, rgb, N=64, preskoci=None):
    for i in range(N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
        q = [C + Vector((math.cos(a), math.sin(a))) * r for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        if preskoci and preskoci((q[0] + q[2]) / 2): continue
        m.poly([(p.x, p.y, zt(p.x, p.y) + dz) for p in q], rgb)

def zid_kruga(C, r, z0, z1, rgb, N=48):
    P = krug(C, r, N)
    for i in range(N):
        a, b = P[i], P[(i + 1) % N]
        m.poly([(a.x, a.y, zt(a.x, a.y) + z0), (b.x, b.y, zt(b.x, b.y) + z0),
                (b.x, b.y, zt(b.x, b.y) + z1), (a.x, a.y, zt(a.x, a.y) + z1)], rgb)

def crta(a, b, sir, dz, rgb=LINIJA):
    d = b - a
    if d.length < 0.05: return
    n = Vector((-d.y, d.x)).normalized() * sir / 2
    q = [a - n, b - n, b + n, a + n]
    m.poly([(p.x, p.y, zt(p.x, p.y) + dz) for p in q], rgb)

def presjek(cid, C, D_):
    """tačka u kojoj krak 'cid' siječe krug poluprečnika D_ oko C (ili najbliži kraj)"""
    P = [Vector((p[0], -p[1])) for p in ceste[cid]['tacke']]
    for a, b in zip(P, P[1:]):
        da, db = (a - C).length, (b - C).length
        if (da - D_) * (db - D_) < 0: return a + (b - a) * ((D_ - da) / (db - da))
    return max((P[0], P[-1]), key=lambda p: (p - C).length)

def trokut_ostrvo(A, B1, B2, vrsta, dz):
    """trokut na ulazu: A = vrh (dalje od kruga), B1, B2 = osnovica uz krug"""
    T = smjer_ccw([A.copy(), B1.copy(), B2.copy()])
    if vrsta == 'izdignuti':
        gore = uvuci(T, 0.3)
        for i in range(3):
            a, b = T[i], T[(i + 1) % 3]
            m.poly([(a.x, a.y, zt(a.x, a.y)), (b.x, b.y, zt(b.x, b.y)),
                    (b.x, b.y, zt(b.x, b.y) + dz + 0.18), (a.x, a.y, zt(a.x, a.y) + dz + 0.18)], IVIC)
        ploha_po_terenu(m, T, lambda p: zt(p.x, p.y) + dz + 0.18, IVIC, 1.5)
        if min((gore[i] - gore[i - 1]).length for i in range(3)) > 0.8:
            ploha_po_terenu(m, gore, lambda p: zt(p.x, p.y) + dz + 0.2, TRAVA, 1.5)
    else:                                                     # iscrtani: bijeli obrub i kose crte
        for i in range(3): crta(T[i], T[(i + 1) % 3], 0.22, dz + 0.012)
        osn = (B1 + B2) / 2
        for u in (0.18, 0.36, 0.54, 0.72):
            p, q = B1.lerp(A, u), B2.lerp(A, u)
            s = p.lerp(q, 0.5) + (A - osn) * 0.1
            crta(p, s, 0.18, dz + 0.012); crta(s, q, 0.18, dz + 0.012)

def zebra(S, ax, t, pola, rupa, dz, duz=2.8):
    """prelaz preko kraka: S = sredina na osi, crte paralelne s osom; rupa = pola širine ostrva"""
    s = -pola + 0.5
    while s <= pola - 0.4:
        if abs(s) > rupa + 0.3:
            c = S + t * s
            crta(c - ax * duz / 2, c + ax * duz / 2, 0.5, dz + 0.014)
        s += 1.05

# --- čišćenje generičkih objekata na kolovozu -----------------------------------------------------
def obrisi_plohe(ime, uslov):
    ob = D.objects.get(ime)
    if not ob: return 0
    bm = bmesh.new(); bm.from_mesh(ob.data)
    van = [f for f in bm.faces if uslov(Vector(((ob.matrix_world @ f.calc_center_median()).x, (ob.matrix_world @ f.calc_center_median()).y)))]
    bmesh.ops.delete(bm, geom=van, context='FACES')
    bm.to_mesh(ob.data); bm.free(); return len(van)

def obrisi_instance(korijen, uslov):
    r = D.objects.get(korijen); n = 0
    for ob in list(r.children) if r else []:
        p = ob.matrix_world.translation
        if uslov(Vector((p.x, p.y))):
            for c in list(ob.children_recursive): D.objects.remove(c, do_unlink=True)
            D.objects.remove(ob, do_unlink=True); n += 1
    return n

def obrisi_tacke(prefiks, uslov):
    for ob in D.objects:
        if ob.type != 'MESH' or not ob.name.startswith(prefiks): continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        van = [v for v in bm.verts if uslov(Vector((v.co.x, v.co.y)))]
        if van:
            bmesh.ops.delete(bm, geom=van, context='VERTS'); bm.to_mesh(ob.data)
        bm.free()

# kolovozi svih cesta, da trotoar i svjetiljke ne završe na tuđem kolovozu
SEG = {}
for c_ in ceste.values():
    if c_['vrsta'] in ('footway', 'path') or c_.get('makadam'): continue
    for p_, q_ in zip(c_['tacke'][:-1], c_['tacke'][1:]):
        a_ = Vector((p_[0], -p_[1])); b_ = Vector((q_[0], -q_[1])); w_ = c_['sirina'] / 2
        for gx in range(int((min(a_.x, b_.x) - w_) // 20), int((max(a_.x, b_.x) + w_) // 20) + 1):
            for gy in range(int((min(a_.y, b_.y) - w_) // 20), int((max(a_.y, b_.y) + w_) // 20) + 1):
                SEG.setdefault((gx, gy), []).append((a_, b_, w_))

def na_cesti(p, rub=-0.3):
    for a_, b_, w_ in SEG.get((int(p.x // 20), int(p.y // 20)), []):
        d = b_ - a_; L2 = d.length_squared
        u = 0 if L2 == 0 else max(0.0, min(1.0, (p - a_).dot(d) / L2))
        if (p - a_ - d * u).length < w_ + rub: return True
    return False

def spoj_s_krugom(a, strana, C, rv):
    """tačka u kojoj ivica kraka (strana +1/-1) ulazi u vanjski krug, u koordinatama (os, okomica)"""
    a0, a1 = Vector((rv - 2.5, a['h0'] + 1.0)), Vector((rv + 2.0, a['h0']))
    lo, hi = 0.0, 1.0
    if a0.length >= rv: hi = 0.0
    for _ in range(30):
        s = (lo + hi) / 2
        if (a0.lerp(a1, s)).length < rv: lo = s
        else: hi = s
    x = a0.lerp(a1, hi)
    return C + a['ax'] * x.x + a['t'] * x.y * strana, math.atan2(x.y, x.x)

def rub_izmedju(a, b, C, rv):
    """ivičnjak od kraja kraka a, kroz ugao, lukom kruga, do kraja sljedećeg kraka b (suprotno od kazaljke)"""
    def tac(k_, os, bok): return C + k_['ax'] * os + k_['t'] * bok
    Xa, da = spoj_s_krugom(a, 1, C, rv); Xb, db = spoj_s_krugom(b, -1, C, rv)
    ua = math.atan2(a['ax'].y, a['ax'].x) + da; ub = math.atan2(b['ax'].y, b['ax'].x) - db
    luk = (ub - ua) % (2 * math.pi)
    if luk > 2 * math.pi - 0.8: luk = 0.0                       # krakovi se dodiruju: nema luka
    zaob = min(2.6 / rv, luk * 0.45)
    def na_luku(u): return C + Vector((math.cos(u), math.sin(u))) * rv
    def bezier(p0, p1, p2, n=6):
        return [p0.lerp(p1, i / n).lerp(p1.lerp(p2, i / n), i / n) for i in range(n + 1)]
    Ea, Eb = tac(a, rv + 2.0, a['h0']), tac(b, rv + 2.0, -b['h0'])
    put = [tac(a, a['dalje'], a['h1']), Ea]
    put += bezier(Xa + (Ea - Xa).normalized() * min(2.6, (Ea - Xa).length), Xa, na_luku(ua + zaob))
    n = max(1, int((luk - 2 * zaob) * rv))
    put += [na_luku(ua + zaob + (luk - 2 * zaob) * i / n) for i in range(n + 1)]
    put += bezier(na_luku(ua + luk - zaob), Xb, Xb + (Eb - Xb).normalized() * min(2.6, (Eb - Xb).length))
    put += [Eb, tac(b, b['dalje'], -b['h1'])]
    sitno = [put[0]]
    for p, q in zip(put, put[1:]):
        k_ = max(1, math.ceil((q - p).length / 0.9))
        sitno += [p.lerp(q, i / k_) for i in range(1, k_ + 1) if (q - p).length > 0.02]
    return sitno

def trotoar_uz_rub(put, sir, dz, zabrana):
    """traka širine sir s vanjske (desne) strane ivičnjaka, s bijelim ivičnjakom uz kolovoz"""
    vani = []
    for i, p in enumerate(put):
        d = (put[min(i + 1, len(put) - 1)] - put[max(i - 1, 0)]).normalized()
        vani.append(p + Vector((d.y, -d.x)) * sir)
    n = 0
    for i in range(len(put) - 1):
        p, q, r, s = put[i], put[i + 1], vani[i + 1], vani[i]
        if zabrana((p + q + r + s) / 4) or zabrana((p + q) / 2 * 0.2 + (r + s) / 2 * 0.8): continue
        if sum(na_cesti(v, -0.8) for v in (p, q, r, s)) >= 2: continue
        m.poly([(v.x, v.y, zt(v.x, v.y) + dz) for v in (p, s, r, q)], TROTOAR); n += 1
        m.poly([(p.x, p.y, zt(p.x, p.y) - 0.05), (q.x, q.y, zt(q.x, q.y) - 0.05),
                (q.x, q.y, zt(q.x, q.y) + dz + 0.03), (p.x, p.y, zt(p.x, p.y) + dz + 0.03)], IVIC)
    return n

proto = D.collections.get('Proto · svjetiljka'); zgrade_t = None
def u_zgradi(p):
    for pts in tlocrti.values():
        a = pts[0]
        if abs(a[0] - p.x) > 80 or abs(-a[1] - p.y) > 80: continue
        if u_poligonu(p, [B(q) for q in pts]): return True
    return False

for R in K['popis']:
    C = B(R['c']); rv = R['r_vanjski']; D_ = rv + R.get('duzina', 7.0) + 1.0
    kolovoz = R.get('kolovoz', True); dz = 0.13 if kolovoz else R.get('dz', 0.14)
    kraci = []
    for par in R.get('kraci', []):
        T_ = [presjek(c, C, D_) for c in par]
        M_ = sum(T_, Vector((0, 0))) / len(T_); ax = (M_ - C).normalized(); t = Vector((-ax.y, ax.x))
        razmak = abs((T_[0] - T_[-1]).dot(t)); w = max(ceste[c]['sirina'] for c in par)
        h1 = razmak / 2 + w / 2                                 # pola širine na kraju proširenja
        h0 = max(h1, R.get('pola_ulaza', 6.0)) + 1.2            # i na ulazu u krug
        dalje = (M_ - C).length + 2.0
        P = [C + ax * (rv - 2.5) + t * (h0 + 1.0), C + ax * (rv + 2.0) + t * h0, C + ax * dalje + t * h1,
             C + ax * dalje - t * h1, C + ax * (rv + 2.0) - t * h0, C + ax * (rv - 2.5) - t * (h0 + 1.0)]
        kraci.append({'ax': ax, 't': t, 'h0': h0, 'h1': h1, 'dalje': dalje, 'P': smjer_ccw(P),
                      'b': min(2.6, max(1.5, razmak / 2 - w / 2 + 1.6))})
    def na_kolovozu(p, rub=0.0, kraci=kraci, C=C, rv=rv):
        return (p - C).length < rv + rub or any(u_poligonu(p, a['P']) for a in kraci)
    def u_krugu(p, C=C, r=R.get('bez_oznaka', D_ + 1.0)): return (p - C).length < r

    n_o = obrisi_plohe('Oznake', u_krugu)
    n_t = 0
    if kolovoz:
        def u_koridoru(p, kraci=kraci, C=C):                  # sve do kraja kraka, uključujući pojas trotoara
            for a in kraci:
                s_ = (p - C).dot(a['ax'])
                if not 0 < s_ < a['dalje']: continue
                u_ = min(1.0, max(0.0, (s_ - rv - 2.0) / max(1.0, a['dalje'] - rv - 2.0)))
                if abs((p - C).dot(a['t'])) < a['h0'] + (a['h1'] - a['h0']) * u_ + 3.0: return True
            return False
        n_t = obrisi_plohe('Trotoari', lambda p: (p - C).length < rv + 2.4 or u_koridoru(p))
        obrisi_plohe('Kolovoz', lambda p: (p - C).length < rv - 1.0)
        obrisi_plohe('Staze', lambda p: na_kolovozu(p, 0.5))
        n_s = obrisi_instance('Vegetacija', lambda p: na_kolovozu(p, 2.5))
        obrisi_tacke('Stabla · ', lambda p: na_kolovozu(p, 3.0))
        obrisi_instance('Rasvjeta', lambda p: na_kolovozu(p, 1.0))
        # kolovoz u jednom komadu
        for a in kraci:
            ploha_po_terenu(m, a['P'], lambda p: zt(p.x, p.y) + dz - 0.004, ASFALT, 1.6)
        prsten(C, R['r_apron'], rv, dz, ASFALT)
        # prelazni pojas od kocke i ivičnjak ostrva
        prsten(C, R['r_ostrvo'], R['r_apron'], dz + 0.05, KOCKA)
        zid_kruga(C, R['r_apron'], dz - 0.02, dz + 0.05, IVIC)
        # vanjska ivična linija između krakova i trotoar oko kruga
        u_kraku = lambda p: any(u_poligonu(p, a['P']) for a in kraci)
        prsten(C, rv - 0.45, rv - 0.25, dz + 0.012, LINIJA, 72, u_kraku)
        po_uglu = sorted(kraci, key=lambda a: math.atan2(a['ax'].y, a['ax'].x))
        for i, a in enumerate(po_uglu):
            b_ = po_uglu[(i + 1) % len(po_uglu)]
            trotoar_uz_rub(rub_izmedju(a, b_, C, rv), 2.0, dz + 0.06,
                           lambda p: u_kraku(p) or u_zgradi(p) or na_cesti(p) or (p - C).length < rv - 0.1)
        if not kraci: prsten(C, rv, rv + 2.0, dz + 0.06, TROTOAR, 72, lambda p: u_zgradi(p) or na_cesti(p))
        zid_kruga(C, R['r_ostrvo'], 0.0, dz + 0.3, IVIC)
        # ostrvo (Korzo ima svoje u modulu korzo)
        ri = R['r_ostrvo']
        if R['ostrvo'] != 'postojece':
            prsten(C, ri - 0.35, ri, dz + 0.3, IVIC)
            prsten(C, 0.0, ri - 0.35, dz + 0.26, TRAVA, 48)
            zc = zt(C.x, C.y) + dz + 0.26
            prsten(C, ri * 0.5, ri * 0.66, dz + 0.3, CVIJET if R['ostrvo'] != 'spomenik' else ZUTO, 48)
            if R['ostrvo'] == 'spomenik':                    # kamena gromada s postoljem
                m.kutija(C.x, C.y, zc, 2.6, 2.0, 0.4, 0.3, KAMEN)
                m.kutija(C.x, C.y, zc + 0.4, 1.5, 1.1, 1.3, 0.3, KOCKA)
                m.kutija(C.x + 0.1, C.y, zc + 1.7, 0.9, 0.7, 0.6, 0.7, KAMEN)
            else:
                m.kutija(C.x, C.y, zc, 0.9, 0.9, 0.9, 0.78, GRM)
                for i in range(6):
                    q = C + Vector((math.cos(i * math.pi / 3), math.sin(i * math.pi / 3))) * ri * 0.3
                    m.kutija(q.x, q.y, zc, 0.55, 0.55, 0.5, i * 1.05, GRM)
        else:
            prsten(C, ri - 0.1, ri + 0.15, dz + 0.3, IVIC)
        # svjetiljke uz vanjski rub, između krakova
        for i in range(8):
            a = math.pi / 8 + i * math.pi / 4
            p = C + Vector((math.cos(a), math.sin(a))) * (rv + 1.4)
            if u_kraku(p) or u_zgradi(p) or na_cesti(p, 0.4) or not proto: continue
            e = D.objects.new('Svjetiljka kruzni %s %d' % (R['ime'], i), None); e.instance_type = 'COLLECTION'
            e.instance_collection = proto; e.location = (p.x, p.y, zt(p.x, p.y)); e.rotation_euler = (0, 0, a + math.pi)
            col.objects.link(e)
        log(R['ime'], 'kraka', len(kraci), '| oznake -%d trotoar -%d stabla -%d' % (n_o, n_t, n_s))
    else:                                                     # postojeći kolovoz: samo ukloni stubove s njega
        obrisi_instance('Rasvjeta', lambda p: na_kolovozu(p, 1.0) or ((p - C).length < 22.0 and na_cesti(p, 0.3)))
        obrisi_instance('Vegetacija', lambda p: na_kolovozu(p, 1.0))
    # trokuti, prelazi i linije za propuštanje
    for a in kraci:
        ax, t, b = a['ax'], a['t'], a['b']
        dug = R.get('duzina', 7.0)
        if R.get('trokuti', True):
            if not kolovoz:                                   # asfalt ispod trokuta, da ne proviruje trava
                T3 = smjer_ccw([C + ax * (rv + dug + 0.8), C + ax * (rv + 0.2) + t * (b + 0.6), C + ax * (rv + 0.2) - t * (b + 0.6)])
                ploha_po_terenu(m, T3, lambda p: zt(p.x, p.y) + dz - 0.008, ASFALT, 1.0)
            trokut_ostrvo(C + ax * (rv + dug), C + ax * (rv + 0.7) + t * b, C + ax * (rv + 0.7) - t * b, R['vrsta'], dz)
        s = rv + R.get('zebra', 4.0)
        u_ = min(1.0, max(0.0, (s - rv - 2.0) / max(1.0, a['dalje'] - rv - 2.0)))
        pola = a['h0'] + (a['h1'] - a['h0']) * u_ if kolovoz else R.get('pola_prelaza', 4.5)
        rupa = b * max(0.0, (rv + dug - s) / (dug - 0.7)) if R.get('trokuti', True) else 0.0
        zebra(C + ax * s, ax, t, pola, rupa, dz)
        x = b + 0.5                                           # isprekidana linija na ulazu (desna strana)
        while x < a['h0'] - 0.5:
            c = C + ax * math.sqrt(max(1.0, (rv + 0.2) ** 2 - x * x)) + t * x
            crta(c - t * 0.3, c + t * 0.3, 0.3, dz + 0.016); x += 1.0
    # ručno zadani trokuti i prelazi (kružni tokovi čiji kolovoz već postoji)
    for T_ in R.get('trokuti_rucno', []):
        trokut_ostrvo(B(T_[0]), B(T_[1]), B(T_[2]), R['vrsta'], dz)
    for p0, p1 in R.get('prelazi_rucno', []):                 # prelaz od tačke do tačke preko kolovoza
        a_, b_ = B(p0), B(p1); d = b_ - a_; t = d.normalized(); ax = Vector((-t.y, t.x))
        zebra((a_ + b_) / 2, ax, t, d.length / 2, 0.0, dz)

    for cid, udalj in R.get('prelazi_cesta', []):             # prelaz preko jednog kraka na zadanoj udaljenosti
        q = presjek(cid, C, udalj); smjer = (presjek(cid, C, udalj + 1.5) - presjek(cid, C, udalj - 1.5))
        if smjer.length < 0.1: continue
        ax = smjer.normalized(); zebra(q, ax, Vector((-ax.y, ax.x)), ceste[cid]['sirina'] / 2 + 0.2, 0.0, dz)

m.objekat(col, kit.mat_atribut('Kružni tokovi · boje', 0.85))
log('kružnih tokova', len(K['popis']))
