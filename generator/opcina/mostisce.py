"""Detaljno ostrvo: vodopad Mostišće na Sanici (kod Hrustova i Vrhpolja).

blender -b --python-exit-code 1 --python generator/opcina/mostisce.py
Raspored je iz OpenStreetMap-a (slap, brzaci, brana, mlinski kanali, dvije vodenice, plaža) i satelitskog snimka
(obale, sedrena polica, crveni i smeđi krov vodenica, šljunak, makadam trasom stare pruge, livade).
Izgled slapa prema fotografiji s tog mjesta (Wikimedia Commons, "Sanica - panoramio"): nizak širok slap preko
tamne mahovinaste sedre u više mlazova, bistar dubok vir ispod i blijede sedrene plićine iznad.
Procjene: visine skokova (glavni oko 2,5 m), izgled i visina vodenica i brane, nivo i širina puta.
"""
import math, os, sys
import numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ostrvo import Ostrvo, OVDJE, citaj, kit, glatko, mijesaj, u_poligonu, udaljenost, zgusni
import pecina as pe
import sanica as sa

o = Ostrvo('mostisce', 11)
R = o.R; X, Z = o.X, o.Z


def px(a, b):
    """piksel satelitskog isječka (16.7248-16.7302 E, 44.6592-44.6628 N, 800 x 600) -> lokalne koordinate"""
    return 4569.0 + (a - 80) * 0.667, 11554.0 + b * 0.667


ZAPAD = [(4540, 12010), (4600, 11992)] + [px(*p) for p in (
    (195, 600), (240, 575), (282, 540), (312, 500), (334, 450), (350, 400), (363, 345), (374, 305), (372, 282), (388, 255),
    (396, 230), (399, 200), (402, 170), (404, 140), (406, 110), (402, 70), (398, 40), (400, 0))] + [(4793, 11500), (4800, 11440), (4806, 11390)]
ISTOK = [(4562, 12022), (4628, 12000)] + [px(*p) for p in (
    (258, 600), (300, 560), (330, 520), (346, 470), (368, 420), (392, 370), (412, 325), (426, 295), (429, 270), (436, 250),
    (440, 220), (438, 195), (437, 170), (436, 140), (436, 110), (438, 80), (450, 40), (462, 0))] + [(4832, 11500), (4834, 11440), (4838, 11390)]

# sedrene pregrade (linije po rastućem x): glavni slap po OSM liniji, ostalo brzaci
SLAP = [(4752, 11740), (4764, 11749), (4772, 11758), (4777, 11763), (4784, 11761), (4794, 11756), (4812, 11747)]
BRZAK1 = [(4755, 11738), (4771, 11743), (4777, 11747), (4789, 11736), (4812, 11731)]
BRZAK2 = [(4757, 11711), (4777, 11711), (4787, 11708), (4793, 11708), (4812, 11716)]
BRZAK3 = [(4760, 11697), (4783, 11698), (4790, 11695), (4804, 11697), (4812, 11699)]
ZAPAD, ISTOK = sa.uskladi_obale(o, ZAPAD, ISTOK)             # rijeka na rubu ostrva nastavlja liniju i širinu rijeke oštrog sloja
r = sa.Rijeka(o, ZAPAD, ISTOK, 185.2, 0.0012, [(BRZAK3, 0.35), (BRZAK2, 0.45), (BRZAK1, 0.55), (SLAP, 2.8)])
GORE = float(r.nivo(4778, 11766))                    # nivo vode iznad slapa

# --- brana i mlinski kanali (OSM) ---------------------------------------------------------------
KANAL_I = [(4793, 11763), (4798, 11755), (4801, 11735), (4806, 11706), (4811, 11690), (4814, 11678)]
ODVOD_I = [(4814, 11671), (4806, 11668), (4794, 11665)]
BRANA = [(4794, 11752), (4797, 11738), (4798, 11730), (4801, 11713), (4803, 11705), (4808, 11690), (4810, 11678)]
KANAL_Z = [(4769, 11773), (4761, 11753), (4760, 11746), (4762, 11737), (4764, 11716), (4770, 11699), (4768, 11676), (4767, 11663), (4770, 11644), (4771, 11636)]
ODVOD_Z = [(4772, 11633), (4780, 11634), (4795, 11635)]
PRELIV_Z = [(4771, 11641), (4776, 11640), (4793, 11641)]
VODENICA_I = (4814.0, 11674.5)
VODENICA_Z = (4771.5, 11629.0)

# makadam trasom stare pruge, na zapadnoj padini
PRUGA = [(4490, 12000), (4535, 11982), (4559, 11968), (4587, 11957), (4628, 11929), (4660, 11901), (4690, 11872), (4703, 11853),
         (4714, 11819), (4735, 11769), (4747, 11745), (4755, 11721), (4759, 11682), (4760, 11640), (4762, 11591), (4762, 11537), (4756, 11501), (4752, 11400)]
PRUGA_H = [194.5, 193.6, 193.2, 192.9, 192.6, 192.4, 192.2, 192.1, 192.0, 191.4, 191.0, 190.8, 190.6, 190.2, 189.8, 189.4, 189.2, 188.6]
# kanal na zapadu prolazi tik uz put: put je malo zapadnije od kanala
PRUGA = [(x - 6.0 if 11620 < z < 11760 else x, z) for x, z in PRUGA]

r.usijeci()
sa.zasijek(o, PRUGA, PRUGA_H, 2.4, 9.0)


def kanal_u_terenu(linija, nivo, pola=1.6):
    d = udaljenost(X, Z, linija)
    obala = nivo + 0.35 - np.clip(d - pola - 2.0, 0, None) * 0.5
    o.H = np.where(d < pola, nivo - 0.7, np.where((d < pola + 4.0) & (r.d < 0.5), np.maximum(o.H, obala), o.H))


kanal_u_terenu(KANAL_I, GORE - 0.15)
kanal_u_terenu(KANAL_Z, GORE - 0.15, 1.4)
# plaža na istočnoj obali, sjeverno od vodenice (OSM natural=beach)
PLAZA = [(4813, 11664), (4807, 11646), (4810, 11629), (4803, 11610), (4805, 11594), (4816, 11584), (4827, 11570), (4834, 11584),
         (4832, 11601), (4821, 11614), (4812, 11627), (4815, 11650), (4817, 11662)]
SPRUD = [(4795, 11571), (4790, 11556), (4801, 11555), (4801, 11567)]
for poli, h in ((PLAZA, 0.18), (SPRUD, 0.14)):
    f = pe.meko(X, Z, poli, 2.5)
    o.H = o.H + (r.L + h + np.clip(X - 4815, 0, None) * 0.06 - o.H) * f
# zaravni pod vodenicama
for (cx, cz), rad, h in ((VODENICA_I, 9.0, GORE - 0.9), (VODENICA_Z, 14.0, GORE - 0.9)):
    d = np.hypot(X - cx, Z - cz)
    o.H = np.where(d < rad, np.minimum(o.H, h + np.clip(d - rad * 0.6, 0, None) * 0.5), o.H)

# --- boje tla ----------------------------------------------------------------------------------
LIVADE = [([px(*p) for p in ((568, 292), (700, 266), (735, 330), (735, 625), (520, 625), (524, 505), (590, 492), (600, 420), (566, 385))], (0.33, 0.52, 0.17)),
          ([px(*p) for p in ((60, -10), (150, -10), (190, 130), (214, 285), (165, 372), (60, 450))], (0.31, 0.45, 0.16)),
          ([px(*p) for p in ((505, -10), (575, -10), (590, 30), (555, 45), (520, 40))], (0.36, 0.52, 0.18)),
          ([px(*p) for p in ((572, 5), (720, -10), (720, 22), (600, 30))], (0.52, 0.45, 0.25))]
col = o.osnovne_boje()
n0 = o.sum_polje(np.ones(X.shape, bool), 0.04, 7.0)
col[..., :3] = np.array((0.15, 0.30, 0.09)) + n0[..., None] * np.array((0.05, 0.05, 0.02))       # šumsko tlo, bez ESA kvadrata
otvoreno = np.zeros(X.shape, bool)
for poli, boja in LIVADE:
    f = pe.meko(X, Z, poli, 2.5)
    pe.oboji(col, f, np.array(boja) + n0[..., None] * np.array((0.08, 0.05, 0.02)))
    otvoreno |= f > 0.4
ORANICA = [px(*p) for p in ((645, 362), (674, 362), (672, 392), (643, 390))]
f = pe.meko(X, Z, ORANICA, 1.2)
pe.oboji(col, f, np.array((0.30, 0.17, 0.08)) * (1 - 0.12 * (1 + np.sin(X * 2.4)))[..., None])
DVORISTE_Z = [(4757, 11612), (4787, 11610), (4789, 11646), (4759, 11648)]
pe.oboji(col, pe.meko(X, Z, DVORISTE_Z, 2.0), (0.30, 0.42, 0.14))
r.boje_obale(col)
pijesak = np.array((0.55, 0.45, 0.25)) + o.sum_polje(np.hypot(X - 4815, Z - 11610) < 80, 0.3, 2.0)[..., None] * 0.12
pe.oboji(col, pe.meko(X, Z, PLAZA, 2.2), pijesak)
pe.oboji(col, pe.meko(X, Z, SPRUD, 1.8), (0.50, 0.44, 0.30))
o.teren(col)
r.voda()
for i, mlazova in ((3, 1.25), (2, 1.0), (1, 0.9), (0, 0.85)):
    r.slapovi(i, mlazova)

# sedreni otočići i busenje u slapu i brzacima (na snimku zelene mrlje usred bijele vode)
r.travke([(4772, 11752, 14), (4786, 11745, 12), (4776, 11730, 6), (4790, 11722, 8), (4782, 11704, 6), (4795, 11702, 4), (4768, 11745, 5)], 1.6)
sljunak = [(4795 + R.gauss(0, 3.5), 11563 + R.gauss(0, 5.0)) for _ in range(110)]
pe.kamenje(o, [(x, z, float(r.nivo(x, z)) + 0.05) for x, z in sljunak], 0.2, 0.7, boje=((0.48, 0.43, 0.30), (0.36, 0.33, 0.24), (0.55, 0.50, 0.36), (0.12, 0.18, 0.05)))
r.travke([(4793, 11560, 5), (4799, 11569, 4)], 1.4)
sedra = []
for cx, cz, n in ((4770, 11754, 16), (4786, 11750, 14), (4779, 11736, 10), (4792, 11718, 8), (4772, 11718, 8), (4784, 11702, 6)):
    for _ in range(n):
        x, z = cx + R.gauss(0, 2.4), cz + R.gauss(0, 1.8)
        sedra.append((x, z, float(r.nivo(x, z)) - 0.25))
pe.kamenje(o, sedra, 0.35, 1.1, boje=((0.10, 0.14, 0.04), (0.22, 0.18, 0.08), (0.07, 0.11, 0.03), (0.33, 0.28, 0.15)), uronjeno=0.05)

m = kit.Mreza('Mostišće detalji')

# --- kanali i brana -----------------------------------------------------------------------------
mat_kanal = pe.mat_vode(o, 'kanal', 0.07)


def vodena_traka(ime, linija, sirina, visine, boja=kit.voda_boja(1.2), do_rijeke=False):
    g = zgusni(linija, 1.2)
    if do_rijeke:                                       # odvod završava na obali, ne crta se preko rijeke
        n_obala = next((n for n, (x, z) in enumerate(g) if r.d[o.indeks(x, z)] > 0.0), len(g) - 1)
        g = g[:n_obala + 1]
    duzine = [0.0]
    for a, b in zip(g[:-1], g[1:]): duzine.append(duzine[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    verts, boje = [], []
    for n, (x, z) in enumerate(g):
        ax, az = g[max(n - 1, 0)]; bx, bz = g[min(n + 1, len(g) - 1)]
        L = math.hypot(bx - ax, bz - az) or 1.0; nx_, nz_ = -(bz - az) / L, (bx - ax) / L
        f = duzine[n] / duzine[-1]
        h = float(np.interp(f, np.linspace(0, 1, len(visine)), visine))
        pad = abs(float(np.interp(min(f + 0.08, 1), np.linspace(0, 1, len(visine)), visine)) - h)
        for t in (-sirina / 2, sirina / 2):
            verts.append(o.P(x + nx_ * t, z + nz_ * t, h)); boje.append(mijesaj(boja, sa.PJENA, (pad - 0.25) * 2.0))
    import voda_ostrva                                  # 16.12.2026.: kanali u istom izgledu vode kao rijeka (oštri sloj)
    voda_ostrva.postavi_tok(o.objekat_boje(ime, verts, [(2 * n, 2 * n + 1, 2 * n + 3, 2 * n + 2) for n in range(len(g) - 1)], boje, mat_kanal, 'Voda'))
    o.zauzmi(g, sirina / 2 + 1.0)


NIZE = float(r.nivo(4795, 11650))
vodena_traka('Kanal istok', KANAL_I, 3.0, [GORE - 0.12, GORE - 0.15])
vodena_traka('Odvod istok', ODVOD_I, 2.6, [GORE - 1.0, NIZE + 0.5, NIZE + 0.05], do_rijeke=True)
vodena_traka('Kanal zapad', KANAL_Z, 2.6, [GORE - 0.12, GORE - 0.18])
vodena_traka('Odvod zapad', ODVOD_Z, 2.8, [GORE - 1.0, NIZE + 0.4, NIZE + 0.05], do_rijeke=True)
vodena_traka('Preliv zapad', PRELIV_Z, 1.8, [GORE - 0.2, NIZE + 0.5, NIZE + 0.05], do_rijeke=True)

KAMEN = [(0.30, 0.28, 0.22), (0.23, 0.22, 0.17), (0.38, 0.35, 0.26), (0.13, 0.16, 0.07)]


def suhozid(linija, vrh, sirina=1.1, kuda=m):
    """kameni zid od dna korita do zadane visine"""
    g = zgusni(linija, 0.9)
    for n, (x, z) in enumerate(g):
        ax, az = g[max(n - 1, 0)]; bx, bz = g[min(n + 1, len(g) - 1)]
        h = vrh(x, z) if callable(vrh) else vrh
        dno = min(o.h_at(x, z), float(r.nivo(x, z)) - o.ZR - 0.5)
        kuda.kutija(x + R.uniform(-0.1, 0.1), -z, dno, 1.0, sirina * R.uniform(0.85, 1.15), h - o.ZR - dno + R.uniform(-0.12, 0.08),
                    math.atan2(-(bz - az), bx - ax), KAMEN[R.randrange(4)])
    o.zauzmi(g, sirina / 2 + 0.6)


# brana: niski nasip od krupnog kamena, mjestimično obrastao
for x, z in zgusni(BRANA, 0.8):
    dno = float(r.nivo(x, z))
    for h in np.arange(dno - 0.4, GORE + 0.05, 0.55):
        o.grudva((x + R.uniform(-0.45, 0.45), -(z + R.uniform(-0.3, 0.3)), h - o.ZR), R.uniform(0.42, 0.72),
                 kit.mat_boja('Mostišće · brana %d' % (n_ := R.randrange(4)), KAMEN[n_], 0.95), 0.7, 0.4, 'Brana')
    if R.random() < 0.16: o.sadi('grm', x + R.uniform(-0.3, 0.3), z, R.uniform(0.25, 0.55), GORE - 0.1)
o.zauzmi(zgusni(BRANA, 1.5), 1.3)
suhozid([(4815, 11666), (4806, 11665)], GORE - 0.2, 0.9)


# --- vodenice -------------------------------------------------------------------------------------
def vodenica(cx, cz, sx, sy, ang, krov, zid=(0.34, 0.22, 0.11)):
    """kamen u prizemlju iznad kanala, drveni zidovi, dvovodni krov"""
    ca, sn = math.cos(ang), math.sin(ang)
    tlo = GORE - 1.0 - o.ZR

    def p(u, v, h): return (cx + u * ca - v * sn, -cz + u * sn + v * ca, tlo + h)
    m.kutija(cx, -cz, tlo - 1.2, sx, sy, 2.5, ang, (0.36, 0.33, 0.26), dno=False)
    m.kutija(cx, -cz, tlo + 1.3, sx - 0.1, sy - 0.1, 2.5, ang, zid, dno=False)
    for v in (-sy / 2 + 0.05, sy / 2 - 0.05):                       # vertikalne daske
        for u in np.arange(-sx / 2 + 0.3, sx / 2, 0.75):
            m.kutija(*p(u, v, 0)[:2], tlo + 1.35, 0.14, 0.16, 2.4, ang, mijesaj(zid, (0.05, 0.03, 0.01), 0.5))
    u, v, vr, sljeme = sx / 2 + 0.7, sy / 2 + 0.7, 3.8, min(sx, sy) * 0.30
    m.poly([p(-u, -v, vr), p(u, -v, vr), p(u, 0, vr + sljeme), p(-u, 0, vr + sljeme)], krov)
    m.poly([p(u, v, vr), p(-u, v, vr), p(-u, 0, vr + sljeme), p(u, 0, vr + sljeme)], krov)
    for e in (-sx / 2, sx / 2):
        m.poly([p(e, -sy / 2, vr), p(e, sy / 2, vr), p(e, 0, vr + sljeme)], zid)
    for k in np.arange(-v + 0.5, v, 0.9):                            # redovi crijepa
        h = vr + sljeme * (1 - abs(k) / v)
        m.kutija(*p(0, k, 0)[:2], tlo + h - 0.02, 2 * u, 0.16, 0.08, ang, mijesaj(krov, (0.04, 0.02, 0.01), 0.35))
    m.kutija(*p(-sx / 2, 0, 0)[:2], tlo + 1.35, 0.2, 1.1, 1.9, ang, (0.09, 0.05, 0.02))
    for e in (-sx * 0.25, sx * 0.25):
        for w in (-sy / 2, sy / 2):
            m.kutija(*p(e, w, 0)[:2], tlo + 2.2, 0.9, 0.18, 0.8, ang, (0.04, 0.06, 0.08))
    for e in np.arange(-sx / 2 + 1.2, sx / 2 - 1.0, 1.9):           # otvori ispod kuda voda izlazi
        for w in (-sy / 2, sy / 2):
            m.kutija(*p(e, w, 0)[:2], tlo - 0.5, 0.8, 0.14, 0.9, ang, (0.02, 0.03, 0.03))
    o.zauzmi([(cx, cz)], max(sx, sy) * 0.75 + 2.5)


vodenica(*VODENICA_I, 8.5, 7.0, math.pi / 2 - 0.08, (0.48, 0.10, 0.05))
vodenica(VODENICA_Z[0], VODENICA_Z[1] + 1.0, 13.0, 8.0, math.pi / 2 + 0.05, (0.20, 0.11, 0.07))
vodenica(4776.0, 11624.0, 5.0, 4.6, 0.05, (0.23, 0.13, 0.08))          # dogradnja po tlocrtu iz OSM-a
# daske preko kanala do vodenica
pe.most(o, m, (4761.0, 11621.0), (4768.0, 11621.5), GORE + 0.25, 1.6, 0.1)
pe.most(o, m, (4813.0, 11660.0), (4806.0, 11672.0), GORE - 0.35, 1.2, 0.05)

# --- putevi, kuće, ljudi --------------------------------------------------------------------------
sa.put(o, m, PRUGA, 3.4, sa.MAKADAM)
sa.put(o, m, [(4756, 11623), (4761, 11621)], 1.8, (0.46, 0.38, 0.24))
sa.put(o, m, [(4844, 11592), (4857, 11587), (4870, 11587), (4902, 11595), (4924, 11598), (4944, 11593), (4958, 11585), (4972, 11587), (4995, 11588), (5017, 11583)], 3.0, sa.MAKADAM)
sa.put(o, m, [(4844, 11592), (4834, 11594), (4826, 11598)], 1.6, (0.50, 0.40, 0.24))
sa.put(o, m, [(4817, 11662), (4821, 11640), (4826, 11615), (4826, 11598)], 1.4, (0.44, 0.36, 0.22))

kuce = [b['points'] for b in citaj(os.path.join(OVDJE, '..', '..', 'data', 'opcina', 'ms-mostisce.json'))]
vodenice_xz = (VODENICA_I, (4772.0, 11629.0))
kuce += [p_ for p_ in o.pod['zgrade'] if o.u_okviru(*p_[0]) and all(math.hypot(p_[0][0] - a, p_[0][1] - b) > 25 for a, b in vodenice_xz)]
sa.kuce_iz_tlocrta(o, m, kuce, krovovi=((0.16, 0.18, 0.22), (0.50, 0.11, 0.06), (0.30, 0.15, 0.11)))

# kupači na plaži: peškiri i ljudi
PESKIRI = [(0.60, 0.04, 0.03), (0.03, 0.12, 0.45), (0.75, 0.55, 0.03), (0.75, 0.75, 0.72), (0.02, 0.35, 0.30)]
for n, (x, z) in enumerate(((4815.0, 11597.0), (4820.0, 11603.0), (4812.0, 11612.0), (4809.5, 11632.0), (4810.0, 11641.0), (4822.0, 11585.0))):
    m.kutija(x, -z, o.h_at(x, z) + 0.12, 2.0, 1.1, 0.12, R.uniform(0, 3.1), PESKIRI[n % 5])
    o.covjek(m, x + 1.4, z + 0.6, o.h_at(x + 1.4, z + 0.6) + o.ZR + 0.1, PESKIRI[(n + 2) % 5])
for x, z in ((4801.0, 11620.0), (4799.0, 11637.0), (4803.0, 11601.0)):          # u plićaku
    o.covjek(m, x, z, float(r.nivo(x, z)) - 0.8, (0.55, 0.30, 0.20))
o.zauzmi([(x, z) for x, z in zgusni(PLAZA + [PLAZA[0]], 3.0)], 3.0)
m.objekat(o.kolekcija('Detalji'), kit.mat_atribut('Mostišće · detalji', 0.85))

# --- raslinje --------------------------------------------------------------------------------------
o.zauzeto |= (r.d > -2.0) | (pe.meko(X, Z, PLAZA, 2.0) > 0.1) | (pe.meko(X, Z, SPRUD, 2.0) > 0.1) | (pe.meko(X, Z, DVORISTE_Z, 1.0) > 0.4)
METE = [(4772.0, 11757.0, GORE - 1.0), (4786.0, 11757.0, GORE - 1.0), (4780.0, 11742.0, GORE - 2.0), (4787.0, 11708.0, GORE - 3.0),
        (VODENICA_I[0], VODENICA_I[1], GORE + 1.5), (VODENICA_Z[0], VODENICA_Z[1], GORE + 1.5), (4810.0, 11615.0, GORE - 2.5), (4798.0, 11680.0, GORE - 1.0)]


def pokriva(x, z, vel):
    return pe.zaklanja(o, x, z, o.h_at(x, z) + o.ZR + 9.0 * vel, METE, (45, 135, 225, 315), el=36.0, pola=6.0)


def blizu(x, z):
    return math.hypot(x - 4788, z - 11690) < 190


def uslov(x, z, i, j):
    if otvoreno[i, j]:
        if R.random() < 0.035: o.sadi('listopadno', x, z, R.uniform(0.6, 1.0))
        elif R.random() < 0.06: o.sadi('grm', x, z, R.uniform(0.5, 1.0))
        return 0
    f = min(1.0, 0.62 + max(0.0, -r.d[i, j] - 3) / 40.0)
    if blizu(x, z) and pokriva(x, z, f * 1.1):
        for ff in (0.6, 0.4):
            if not pokriva(x, z, ff): return ff
        o.sadi('grm', x, z, R.uniform(0.5, 0.9))
        return 0
    return f


o.C = o.C.copy(); o.C[:] = 10
o.suma(4.4, uslov, cetinari=0.04)
sa.obalno_raslinje(o, r, 1.7, izuzmi=lambda x, z: blizu(x, z) and pokriva(x, z, 0.35))
for _ in range(2600):                                    # podrast u klisuri
    x, z = R.uniform(4690, 4870), R.uniform(11540, 11830)
    i, j = o.indeks(x, z)
    if o.zauzeto[i, j] or otvoreno[i, j] or pokriva(x, z, 0.22): continue
    o.sadi('grm', x, z, R.uniform(0.4, 0.9))
o.zavrsi()
