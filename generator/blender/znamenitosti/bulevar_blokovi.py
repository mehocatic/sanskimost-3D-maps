# Faza znamenitosti (generator): stambeno-poslovni blokovi oko raskršća Bulevara 7. korpusa i Ulice
# Muse Ćazima Ćatića, po Street Viewu (avgust 2024): bijeli blokovi s lokalima i smeđom strehom,
# crveno-bijela zgrada s bankom i osiguranjem te zeleno-bijelo-žuti blok. Izgled svake zgrade je jedan
# zapis u konfiguraciji (bulevar_blokovi.zgrade), boje su sRGB.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Blokovi uz Bulevar')
rnd = random.Random(2024)
m = kit.Mreza('Blokovi Bulevar')
CFG = k['bulevar_blokovi']

BIJELO = boja('#eeece6'); STAKLO = boja('#4a5a6b'); TAMNO = boja('#34363b'); OKVIR = boja('#dfe0de')
LODJA = boja('#5d5f66'); SOKL = boja('#9a978f'); AC = boja('#d5d6d4')

def blok_zgrada(e):
    P = tlocrt(e['osm']); z0 = min(zt(p.x, p.y) for p in P)
    ocisti_zelenilo(lambda t: unutra(P, t))
    VP, VE, n_et = 3.6, 2.9, e['etaza']                    # prizemlje, sprat, broj spratova iznad prizemlja
    H = VP + n_et * VE
    zid_, nag = boja(e['zid']), boja(e['naglasak'])
    nag2 = boja(e.get('naglasak2', e['naglasak'])); priz = boja(e['prizemlje'])
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.5: continue
        ploha(0, L, -0.8, VP, priz)
        ploha(0, L, VP, H, zid_)
        duga = L > 18
        br = max(1, int(L // 3.3)); w = L / br
        for j in range(br):
            s = w * (j + 0.5)
            vrsta = e['ritam'][(j + i) % len(e['ritam'])] if L > 6 else 'p'
            if vrsta == 't':                               # uspravno obojeno polje
                ploha(s - w / 2, s + w / 2, VP, H, nag, 0.02)
            if vrsta == 'u':
                ploha(s - w / 2, s + w / 2, VP, H, nag2, 0.02)
            for f in range(n_et):
                z = VP + f * VE
                if vrsta == 'b':                           # balkon: tamna niša, ploča i parapet
                    ploha(s - w * 0.42, s + w * 0.42, z + 0.15, z + 2.55, LODJA, 0.05)
                    blok(s, z - 0.05, w * 0.9, 1.0, 0.18, BIJELO, 0.0)
                    blok(s, z + 0.13, w * 0.9, 0.1, 0.95, boja(e.get('balkon', e['zid'])), 0.9)
                elif vrsta == 'l':                         # ostakljena lođa
                    ploha(s - w * 0.44, s + w * 0.44, z + 0.55, z + 2.5, OKVIR, 0.06)
                    ploha(s - w * 0.40, s + w * 0.40, z + 0.65, z + 2.4, STAKLO, 0.09)
                    for q in (-0.14, 0.14): ploha(s + w * q - 0.04, s + w * q + 0.04, z + 0.65, z + 2.4, OKVIR, 0.11)
                else:
                    ploha(s - 0.7, s + 0.7, z + 0.85, z + 2.4, OKVIR, 0.06)
                    ploha(s - 0.6, s + 0.6, z + 0.95, z + 2.3, STAKLO, 0.09)
                    ploha(s - 0.03, s + 0.03, z + 0.95, z + 2.3, OKVIR, 0.11)
                    if rnd.random() < 0.14: blok(s + 1.1, z + 0.6, 0.8, 0.3, 0.5, AC, 0.0)
        for f in range(1, n_et):                           # tanke međuspratne linije
            ploha(0, L, VP + f * VE - 0.05, VP + f * VE + 0.03, boja(e.get('linija', e['zid'])), 0.03)
        if e.get('lokali') and duga:                       # izlozi i krović nad njima
            br2 = int((L - 1.0) // 3.6); w2 = (L - 1.0) / max(1, br2)
            for j in range(br2):
                s = 0.5 + w2 * (j + 0.5)
                ploha(s - w2 * 0.42, s + w2 * 0.42, 0.05, 2.85, OKVIR, 0.06)
                ploha(s - w2 * 0.38, s + w2 * 0.38, 0.1, 2.75, STAKLO if j % 5 else TAMNO, 0.09)
                ploha(s - 0.04, s + 0.04, 0.1, 2.75, OKVIR, 0.11)
            blok(L / 2, VP - 0.45, L - 0.2, 1.25, 0.22, boja(e.get('tenda', '#6d7f6a')), 0.0)
        elif duga:
            br2 = int((L - 1.0) // 3.3); w2 = (L - 1.0) / max(1, br2)
            for j in range(br2):
                s = 0.5 + w2 * (j + 0.5); ploha(s - 0.55, s + 0.55, 1.1, 2.5, STAKLO, 0.07)
    if e.get('streha'):
        mansarda(m, P, z0 + H, 1.35, 1.7, 0.7, boja(e['streha']), vrh=boja(e.get('krov', '#8d8f91')))
    else:
        ploha_krova(m, P, z0 + H + 0.1, boja(e.get('krov', '#c9cbca')))
        for i in range(len(P)):
            L, u, n, blok, ploha, tacka = lice(P, m, i, z0 + H)
            blok(L / 2, 0.0, L + 0.1, 0.25, 0.6, zid_, -0.2)
    c = sum(P, Vector((0, 0))) / len(P)
    for dx in (-3.0, 3.5):                                  # izlazi lifta
        m.kutija(c.x + dx, c.y - dx * 0.8, z0 + H + 1.3, 2.6, 2.6, 1.4, 0.75, zid_)
    for nat in e.get('natpisi', []):
        i = max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length ** 0.5 *
                normala(P, i).dot(Vector((nat['prema'][0], -nat['prema'][1])).normalized()))
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        s = L * nat['mjesto']; sir = nat.get('sirina', 4.5)
        blok(s, 2.8, sir, 0.16, 0.75, boja(nat['podloga']), 1.15)
        tekst(col, 'Natpis ' + nat['red'], nat['red'], tacka(s, 3.17, 1.36), n, 0.55, sir - 0.4, boja(nat['slova']), 0.8)
    return P

for e in CFG['zgrade']:
    blok_zgrada(e)

# --------------------------------- pločnici, parking, bašta i drveće -------------------------------
PLOCE = boja('#b4aea2'); CIGLA_PLOCA = boja('#a97f6e'); ASFALT = boja('#707276'); CRTA = boja('#e8e6df')

def ispred(a, b, s, d, prema):
    """lokalna tačka na udaljenosti d ispred zida a-b (lokalno x, z), na metru s od a"""
    a, b = Vector(a), Vector(b); u = (b - a).normalized(); n = Vector((-u.y, u.x))
    if n.dot(Vector(prema)) < 0: n = -n
    return tuple(a + u * s + n * d)

def pas(a, b, d0, d1, prema, rgb, dz=0.075):
    L = (Vector(b) - Vector(a)).length
    podloga(m, [ispred(a, b, 0, d0, prema), ispred(a, b, L, d0, prema), ispred(a, b, L, d1, prema), ispred(a, b, 0, d1, prema)], rgb, dz)

# dugi blok: pločnik uz lokale i kosi parking prema bulevaru
a, b = (476.0, 307.0), (500.0, 394.0)
pas(a, b, 0.1, 2.8, (-1, 0), PLOCE, 0.095)
pas(a, b, 2.8, 8.6, (-1, 0), boja('#a8a298'))
L = (Vector(b) - Vector(a)).length
s = 3.0
while s < L - 3.0:
    if rnd.random() < 0.65:
        p, q = Vector(ispred(a, b, s, 3.4, (-1, 0))), Vector(ispred(a, b, s + 0.9, 7.8, (-1, 0)))
        c_ = B(tuple((p + q) / 2)); d_ = B(tuple(q)) - B(tuple(p))
        auto(m, c_, math.atan2(d_.y, d_.x), zt(c_.x, c_.y) + 0.08, rnd.choice(AUTA))
    s += 2.9
# crveno-bijela zgrada: popločani plato od crvenkaste opeke i žardinjere
a, b = (456.0, 419.0), (417.0, 377.0)
pas(a, b, 0.1, 6.0, (1, -1), CIGLA_PLOCA, 0.09)
for s in (8.0, 13.0, 31.0, 36.0, 41.0):
    q = B(ispred(a, b, s, 4.8, (1, -1))); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 1.6, 0.6, 0.45, -0.8, boja('#c9a22c'))
    m.kutija(q.x, q.y, z + 0.45, 1.4, 0.45, 0.25, -0.8, boja('#4f7f3a'))
# blok sa smeđim prizemljem: pločnik, bašta kafića sa zelenim suncobranima
a, b = (398.0, 324.0), (457.0, 391.0)
pas(a, b, 0.1, 4.6, (-1, 1), PLOCE, 0.09)
ZEL = boja('#2f8a4e')
for s in (5.0, 9.5, 14.0, 18.5):
    q = B(ispred(a, b, s, 2.8, (-1, 1))); z = zt(q.x, q.y)
    m.kutija(q.x, q.y, z, 0.1, 0.1, 2.3, 0, boja('#8d9094'))
    mansarda(m, smjer_ccw([q + Vector((dx, dy)) for dx, dy in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5))]), z + 2.3, 0.55, 1.3, 0.0, ZEL)
    m.kutija(q.x, q.y, z + 0.7, 0.8, 0.8, 0.07, 0.8, BIJELO)
    for dx in (-0.8, 0.8):
        m.kutija(q.x + dx * 0.7, q.y - dx * 0.7, z + 0.05, 0.45, 0.45, 0.45, 0.8, TAMNO)
for s in (2.0, 25.0, 33.0):
    drvo(col, ispred(a, b, s, 4.4, (-1, 1)), 0.62, rnd)

# -------------------------------------- niski objekat zelenog krova --------------------------------
P = tlocrt('w237029468'); z0 = min(zt(p.x, p.y) for p in P)
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 5.6, BIJELO)
    br = max(1, int((L - 0.8) // 3.2)); w = (L - 0.8) / br
    for j in range(br):
        s = 0.4 + w * (j + 0.5)
        ploha(s - w * 0.4, s + w * 0.4, 0.1, 2.7, STAKLO, 0.07)
        ploha(s - 0.7, s + 0.7, 3.6, 4.9, STAKLO, 0.07)
    blok(L / 2, 3.0, L + 0.2, 0.9, 0.18, boja('#3f8a63'), 0.0)
mansarda(m, P, z0 + 5.6, 1.5, 4.0, 0.5, boja('#4f9b78'), vrh=boja('#5fa886'))

# ---------------------------------- nova zgrada u gradnji (neomalterisana) -------------------------
# na satelitu skelet istočno od dugog bloka, na dronskom snimku iz novembra 2026. zidana od cigle
G = tlocrt([(531.0, 330.0), (550.0, 323.0), (568.0, 367.0), (549.0, 374.0)])
z0 = min(zt(p.x, p.y) for p in G)
ocisti_zelenilo(lambda t: unutra(G, t))
podloga(m, [(526.0, 329.0), (552.0, 318.0), (574.0, 370.0), (547.0, 380.0)], boja('#a89a80'), 0.05)
OPEKA = boja('#b9673f'); BETON = boja('#bdb9b0')
for f in range(6):
    z = f * 3.0
    ploha_krova(m, uvuci(G, -0.25), z0 + z + 3.0, BETON)
    for i in range(len(G)):
        L, u, n, blok, ploha, tacka = lice(G, m, i, z0)
        ploha(0, L, z + 2.75, z + 3.0, BETON, 0.25)
        br = max(1, int(L // 3.6)); w = L / br
        for j in range(br + 1):
            blok(min(L - 0.18, max(0.18, j * w)), z, 0.35, 0.35, 2.75, BETON, -0.2)
        for j in range(br):
            if f < 5:
                ploha(j * w, (j + 1) * w, z, z + 2.75, OPEKA, -0.05)
                ploha(j * w + w * 0.28, j * w + w * 0.72, z + 0.9, z + 2.3, TAMNO, -0.02)

m.objekat(col, kit.mat_atribut('Blokovi Bulevar · boje', 0.75))
log('blokovi uz Bulevar: %d' % len(CFG['zgrade']))
