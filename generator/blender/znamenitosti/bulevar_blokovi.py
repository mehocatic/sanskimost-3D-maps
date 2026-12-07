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

m.objekat(col, kit.mat_atribut('Blokovi Bulevar · boje', 0.75))
log('blokovi uz Bulevar: %d' % len(CFG['zgrade']))
