"""DODATAK 16.12.2026.: voda detaljnih ostrva u istom izgledu kao oštri sloj (opcina/ostro_scena.py).

Oštri sloj crta rijeke materijalom 'Voda · tok' (ravna normala + blage pruge uzduž toka preko UV mape 'tok') i bojom po vrhu iz
kit.voda_boja (svijetlo plavo uz obalu, tamnije prema matici). Ostrva su ranije imala vlastite boje i materijale, pa se na
rubu vidio šav. Ovdje je isti materijal i isti način računanja UV-a, a ostrva samo zovu:

    voda_ostrva.postavi_tok(objekat)                 # već napravljena vodena mreža s atributom 'Boja' -> materijal i UV 'tok'
    voda_ostrva.traka(kol, ime, linije, sirina)      # potok/rijeka kao traka (obala, matica, obala) koja prati teren ostrva

kit.py i ostro_scena.py se ne mijenjaju: materijal je ovdje napisan isto kao u ostro_scena.py (ne može se uvesti, jer taj
fajl pri uvozu gradi cijelu scenu). Pruge su u metrima svijeta, pa se poklapaju s oštrim slojem na rubu ostrva.
"""
import math, os, sys
import bpy
import numpy as np
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, os.path.join(OVDJE, '..', 'blender'))
from zajedno import izlaz, citaj, log
import kit

D = bpy.data
_TOK = {}


def mat_tok():
    """isti materijal kao 'Voda · tok' u ostro_scena.py"""
    if _TOK.get('mat'): return _TOK['mat']
    m = kit.mat_atribut('Voda · tok', 0.08)
    nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF')
    nz = nt.nodes.new('ShaderNodeCombineXYZ'); nz.inputs['Z'].default_value = 1.0
    nt.links.new(nz.outputs[0], bsdf.inputs['Normal'])
    uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'tok'

    def sum_(mjerilo, detalj):
        sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'MULTIPLY'
        nt.links.new(uv.outputs['UV'], sc.inputs[0]); sc.inputs[1].default_value = mjerilo
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = detalj; n.inputs['Scale'].default_value = 1.0
        nt.links.new(sc.outputs[0], n.inputs['Vector']); return n.outputs[0]

    def mat(op, a, b=None, c=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    p1 = mat('SUBTRACT', sum_((0.045, 0.28, 1.0), 3.0), 0.5)        # duge pruge
    p2 = mat('SUBTRACT', sum_((0.16, 0.90, 1.0), 2.0), 0.5)         # sitnije, blagi treperenje
    f = mat('ADD', 1.0, mat('ADD', mat('MULTIPLY', p1, 0.30), mat('MULTIPLY', p2, 0.14)))
    at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE')
    bc = nt.nodes.new('ShaderNodeVectorMath'); bc.operation = 'SCALE'
    nt.links.new(at.outputs['Color'], bc.inputs[0]); nt.links.new(f, bc.inputs['Scale'])
    nt.links.new(bc.outputs[0], bsdf.inputs['Base Color'])
    _TOK['mat'] = m
    return m


def _vode():
    if 'vode' not in _TOK:
        ob = citaj(izlaz('ostro', 'objekti.json'))
        _TOK['vode'] = [v for v in ob['vode'] if v['s'] > 6 and len(v['t']) > 1]
    return _TOK['vode']


def tok_uv(vs):
    """(u, v) u metrima za vrhove vode [(x, y, z) u Blenderu]: u = put duž najbliže rijeke oštrog sloja, v = bočni pomak;
    daleko od rijeka izotropno (x, z). Isto računanje kao tok_uv() u ostro_scena.py, pa pruge nastavljaju oštri sloj."""
    P = np.array([(x, -y) for x, y, _ in vs], float)
    out = P * 0.9
    pmin, pmax = P.min(0), P.max(0)
    best = np.full(len(P), 150.0)
    for v_ in _vode():
        t = np.asarray(v_['t'], float)[:, :2]
        bl = (t[:, 0] >= pmin[0] - 160) & (t[:, 0] <= pmax[0] + 160) & (t[:, 1] >= pmin[1] - 160) & (t[:, 1] <= pmax[1] + 160)
        if not bl.any(): continue
        od = max(int(np.argmax(bl)) - 1, 0); do_ = min(len(bl) - int(np.argmax(bl[::-1])) + 1, len(t))
        cum0 = float(np.hypot(*np.diff(t[:od + 1], axis=0).T).sum()) if od > 0 else 0.0
        t = t[od:do_]
        if len(t) < 2: continue
        lo, hi = t.min(0) - 150, t.max(0) + 150
        m = (P[:, 0] >= lo[0]) & (P[:, 0] <= hi[0]) & (P[:, 1] >= lo[1]) & (P[:, 1] <= hi[1])
        if not m.any(): continue
        idx = np.where(m)[0]
        A = t[:-1]; Bv = t[1:]; AB = Bv - A; L = np.hypot(AB[:, 0], AB[:, 1]); L2 = np.maximum(L * L, 1e-9)
        cum = cum0 + np.concatenate(([0.0], np.cumsum(L)))[:-1]
        for i0 in range(0, len(idx), 1024):
            ii = idx[i0:i0 + 1024]; q = P[ii]
            tt = np.clip(((q[:, None, 0] - A[:, 0]) * AB[:, 0] + (q[:, None, 1] - A[:, 1]) * AB[:, 1]) / L2, 0, 1)
            dx = q[:, None, 0] - (A[:, 0] + tt * AB[:, 0]); dz = q[:, None, 1] - (A[:, 1] + tt * AB[:, 1])
            d = np.hypot(dx, dz); j = d.argmin(1); r = np.arange(len(ii)); dm = d[r, j]
            bolje = dm < best[ii]
            if not bolje.any(): continue
            side = np.sign(AB[j, 0] * dz[r, j] - AB[j, 1] * dx[r, j]); side[side == 0] = 1
            u = cum[j] + tt[r, j] * L[j]; vv = side * dm
            sel = ii[bolje]; out[sel, 0] = u[bolje]; out[sel, 1] = vv[bolje]; best[sel] = dm[bolje]
    return out.tolist()


def postavi_tok(obj):
    """vodenoj mreži (boja po vrhu u 'Boja') dodaje UV 'tok' i materijal 'Voda · tok'"""
    me = obj.data
    uv = tok_uv([tuple(v.co) for v in me.vertices])
    if 'tok' in me.uv_layers: me.uv_layers.remove(me.uv_layers['tok'])
    sloj = me.uv_layers.new(name='tok'); vi = [0] * len(me.loops); me.loops.foreach_get('vertex_index', vi)
    sloj.data.foreach_set('uv', [c for i in vi for c in uv[i]])
    me.materials.clear(); me.materials.append(mat_tok())
    return obj


def traka(kol, ime, linije, sirina, eps=0.12):
    """potok/rijeka kao traka duž linija [[(x, z), ...], ...] koja prati teren ostrva (kit.h_at), s bojom po vrhu kao u oštrom sloju:
    plitko uz obalu, tamnije u matici, i materijalom 'Voda · tok'"""
    verts, lica, boje = [], [], []
    w = sirina / 2
    for linija in linije:
        pts = [(x, -z, 0.0) for x, z in linija]
        if len(pts) < 2: continue
        N = kit._normale(pts)
        baza = len(verts)
        for (x, y, _), n in zip(pts, N):
            for k in (1, 0, -1):
                px, py = x + n.x * w * k, y + n.y * w * k
                verts.append((px, py, kit.h_at(px, -py) + eps))
            boje += [kit.voda_boja(0.0), kit.voda_boja(w), kit.voda_boja(0.0)]
        for i in range(len(pts) - 1):
            a = baza + 3 * i
            lica += [(a, a + 1, a + 4), (a, a + 4, a + 3), (a + 1, a + 2, a + 5), (a + 1, a + 5, a + 4)]
    if not lica: return None
    return kit.voda_objekat(ime, verts, lica, boje, kol, mat_tok(), tok_uv(verts))


def rijeke_ostrog(o, kol=None, min_sirina=6.0):
    """široke rijeke oštrog sloja (objekti.json 'vode', s > min_sirina) koje prolaze kroz ostrvo, kao vodeni poligon odsječen na rub ostrva
    (kit.voda_poligon: boja po udaljenosti od obale, kao u oštrom sloju). Za ostrva koja su ih do sada imala samo kao boju terena (Sana kod Usoraca)."""
    ob = citaj(izlaz('ostro', 'objekti.json'))
    bb = (o.xs[0] + 0.5, o.zs[0] + 0.5, o.xs[-1] - 0.5, o.zs[-1] - 0.5)
    verts, lica, boje = [], [], []
    for v in ob['vode']:
        if v['s'] <= min_sirina: continue
        w = v['s'] / 2
        t = np.array(v['t'], float)
        bl = (t[:, 0] > bb[0] - 3 * w) & (t[:, 0] < bb[2] + 3 * w) & (t[:, 1] > bb[1] - 3 * w) & (t[:, 1] < bb[3] + 3 * w)
        if bl.sum() < 2: continue
        idx = np.nonzero(bl)[0]; t = t[idx[0]:idx[-1] + 1]
        dx = np.gradient(t[:, 0]); dz = np.gradient(t[:, 1]); L = np.hypot(dx, dz); L[L == 0] = 1.0
        nx_, nz_ = -dz / L, dx / L
        h = t[:, 2] - kit.VODA_PODIZANJE                       # voda_poligon sam podiže za kit.VODA_PODIZANJE, a oštri sloj rijeke-trake ne podiže
        poli = [(x + a * w, z + b * w, hh) for x, z, hh, a, b in zip(t[:, 0], t[:, 1], h, nx_, nz_)] + \
               [(x - a * w, z - b * w, hh) for x, z, hh, a, b in zip(t[::-1, 0], t[::-1, 1], h[::-1], nx_[::-1], nz_[::-1])]
        vj, fj, bj = kit.voda_poligon(poli, bb)
        baza = len(verts)
        verts += [(x, -z, hh - o.ZR) for x, z, hh in vj]; boje += bj
        lica += [tuple(baza + i for i in f) for f in fj]
    if not lica: return None
    log('rijeke iz oštrog sloja:', len(lica))
    return kit.voda_objekat('Rijeka', verts, lica, boje, kol or o.kolekcija('Voda'), mat_tok(), tok_uv(verts))


def izdubi_rijeke(o, min_sirina=6.0, margina=3.0):
    """zvati PRIJE o.teren(): udubi korito širokih rijeka oštrog sloja u terenu ostrva (da voda ne ostane ispod terena), blag nasip uz obalu,
    bez stabala u koritu (o.zauzeto) i s maskom vode za boju terena (o.voda_maska)"""
    from ostrvo import udaljenost, zgusni, glatko
    ob = citaj(izlaz('ostro', 'objekti.json'))
    if not hasattr(o, 'voda_maska'): o.voda_maska = np.zeros((o.ny, o.nx), bool)
    for v in ob['vode']:
        if v['s'] <= min_sirina: continue
        w = v['s'] / 2
        t = np.array(v['t'], float)
        bl = (t[:, 0] > o.xs[0] - 60) & (t[:, 0] < o.xs[-1] + 60) & (t[:, 1] > o.zs[0] - 60) & (t[:, 1] < o.zs[-1] + 60)
        if bl.sum() < 2: continue
        idx = np.nonzero(bl)[0]; t = t[idx[0]:idx[-1] + 1]
        poli = zgusni([(x, z) for x, z, _ in t], 2.0)
        j0 = max(0, int((t[:, 0].min() - w - 12 - o.x0) / o.S)); j1 = min(o.nx, int((t[:, 0].max() + w + 12 - o.x0) / o.S) + 2)
        i0 = max(0, int((t[:, 1].min() - w - 12 - o.z0) / o.S)); i1 = min(o.ny, int((t[:, 1].max() + w + 12 - o.z0) / o.S) + 2)
        if j1 <= j0 or i1 <= i0: continue
        X = o.X[i0:i1, j0:j1]; Z = o.Z[i0:i1, j0:j1]
        d = udaljenost(X, Z, poli) - w                                     # < 0 unutra
        niv = float(np.median(t[:, 2]))
        unutra = d < 0
        obala = glatko((6.0 - d) / 6.0) * ~unutra
        blok = o.H[i0:i1, j0:j1]
        blok[:] = np.where(unutra, np.minimum(blok, niv - 0.9), blok * (1 - obala) + np.minimum(blok, niv + 0.4 + 0.25 * np.maximum(d, 0)) * obala)
        o.voda_maska[i0:i1, j0:j1] |= (d < 4.0)                            # i nasip uz vodu: tamno vlažno tlo umjesto blijede boje iz stare podloge
        o.zauzeto[i0:i1, j0:j1] |= unutra | (d < margina)
        log('korito rijeke:', int(unutra.sum()), 'ćelija')
