# Faza znamenitosti (generator): velika zelena stambeno-poslovna zgrada na kružnom toku kod džamije
# (Braće Muhić / Korzo), po Street Viewu. Sve je jedna zgrada: bijelo prizemlje s lokalima i bijeli
# prvi sprat s istaknutim erkerima, iznad maslinasto zeleni spratovi s polukružnim balkonima, tamni
# mansardni krov, a na uglu prema kružnom toku zaobljeni toranj od tirkiznog stakla (UniCredit).
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['zelena']; col = kolekcija('Zelena zgrada')
ZID = boja('#a3b274'); TAMNOZEL = boja('#76874a'); BIJELO = boja('#e9e8e2'); KREM = boja('#d8d3c2')
STAKLO = boja('#5d7183'); IZLOG = boja('#39454f'); KROV = boja('#7d4a3b'); SIVO = boja('#8e9093')    # KROV: crvenosmeđi crijep (satelit: obasjana strana je rozo-smeđa)
TIRKIZ = boja('#2f8f86'); TIRKIZ2 = boja('#3aa097'); OKVIR = boja('#cfd8d6')
G, PRVI, KAT = 3.8, 3.2, 3.0
rnd = random.Random(7)
m = kit.Mreza('Zelena zgrada · krila')

def gledaju(P, smjerovi):
    """indeksi stranica koje gledaju prema nekom od zadanih smjerova [x, z]"""
    return [i for i in range(len(P)) if any(normala(P, i).dot(B(s).normalized()) > 0.8 for s in smjerovi)
            and (P[(i + 1) % len(P)] - P[i]).length > 6]

def polukrug(m, c, u, n, z, r, h, rgb, vrh=None, N=8):
    """pola valjka na zidu: središte c, uz zid u, van n"""
    tac = [c + u * (r * math.cos(math.pi * (1 - i / N))) + n * (r * 0.8 * math.sin(math.pi * i / N)) for i in range(N + 1)]
    for p, q in zip(tac, tac[1:]):
        obje_strane(m, [(p.x, p.y, z), (q.x, q.y, z), (q.x, q.y, z + h), (p.x, p.y, z + h)], rgb)
    m.poly([(p.x, p.y, z + h) for p in tac][::-1], vrh or rgb)
    m.poly([(p.x, p.y, z) for p in tac], vrh or rgb)

def krilo(W_):
    P = tlocrt(W_['tlocrt']); N_ = W_['katova']; z0 = min(zt(p.x, p.y) for p in P)
    H = G + PRVI + KAT * N_
    ulica = gledaju(P, W_['ulica'])
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        a = P[i]
        ploha(0, L, -0.8, G + PRVI, BIJELO); ploha(0, L, G + PRVI, H, ZID)
        ploha(0, L, -0.8, 0.4, SIVO, 0.04)
        if i in ulica:
            br = max(1, int(L / 3.0)); w = L / br
            for j in range(br):                                    # izlozi i prvi sprat s erkerima
                s = w * (j + 0.5)
                ploha(s - w * 0.44, s + w * 0.44, 0.15, G - 0.6, IZLOG, 0.07)
                ploha(s - 0.04, s + 0.04, 0.15, G - 0.6, BIJELO, 0.09)
                blok(s, G, w * 0.82, 0.9, 0.55, BIJELO)             # donji vijenac erkera
                blok(s, G + 0.55, w * 0.66, 0.75, 1.95, BIJELO)
                ploha(s - w * 0.28, s + w * 0.28, G + 0.75, G + 2.35, STAKLO, 0.77)
                ploha(s - 0.04, s + 0.04, G + 0.75, G + 2.35, BIJELO, 0.79)
                blok(s, G + 2.5, w * 0.82, 0.95, 0.22, KREM)
            blok(L / 2, G - 0.5, L, 0.35, 0.45, BIJELO)
            blok(L / 2, G + PRVI - 0.18, L + 0.1, 0.3, 0.28, KREM)
            for s, ime, rgb in ((L * 0.2, 'BH Telecom', '#e0561f'), (L * 0.72, 'AQUARIUS', '#b3202a')):
                if L > 25:
                    blok(s, G - 0.5, 3.2, 0.12, 0.5, boja(rgb), 0.35)
                    tekst(col, 'Zelena · ' + ime, ime, tacka(s, G - 0.25, 0.5), n, 0.36, 2.9, boja('#ffffff'), 0.3)
            # polukružni balkoni, naslagani u stupove
            bb = max(1, int(L / 7.0)); bw = L / bb
            for j in range(bb):
                c = a + u * (bw * (j + 0.5))
                for f in range(N_):
                    z = z0 + G + PRVI + f * KAT
                    polukrug(m, c, u, n, z, 2.0, 0.22, KREM)
                    polukrug(m, c, u, n, z + 0.22, 1.9, 0.9, ZID, KREM)
                    for t in (0.28, 0.5, 0.72):                    # zaobljeni prozori iza balkona
                        ang = math.pi * (1 - t)
                        q = c + u * (1.72 * math.cos(ang)) + n * (1.72 * 0.8 * math.sin(ang))
                        m.kutija(q.x, q.y, z + 1.12, 0.8, 0.1, 1.55, math.atan2(u.y, u.x) - math.cos(ang) * 0.7, STAKLO)
                    polukrug(m, c, u, n, z + 2.68, 1.8, 0.32, BIJELO)
                polukrug(m, c, u, n, z0 + H, 2.05, 0.3, KROV)
                polukrug(m, c, u, n, z0 + H + 0.3, 1.2, 0.5, KROV)
                for s in (bw * j + 0.9, bw * (j + 1) - 0.9):       # prozori između stupova
                    for f in range(N_):
                        z = G + PRVI + f * KAT
                        ploha(s - 0.75, s + 0.75, z + 0.75, z + 2.4, BIJELO, 0.05)
                        ploha(s - 0.63, s + 0.63, z + 0.87, z + 2.28, STAKLO, 0.08)
                blok(bw * j + 0.12, G + PRVI, 0.24, 0.18, H - G - PRVI, TAMNOZEL)
        else:
            br = int(L / 2.8)
            for j in range(br):
                s = L * (j + 0.5) / br
                for z in [1.2, G + 0.8] + [G + PRVI + f * KAT + 0.75 for f in range(N_)]:
                    ploha(s - 0.65, s + 0.65, z, z + 1.55, BIJELO, 0.05)
                    ploha(s - 0.55, s + 0.55, z + 0.1, z + 1.45, STAKLO, 0.08)
            ploha(0, L, G + PRVI - 0.15, G + PRVI + 0.15, KREM, 0.05)
            if L > 6:
                for s in (0.5, L - 0.5): blok(s, G + PRVI, 0.55, 0.12, H - G - PRVI, TAMNOZEL)
        for s in W_.get('rolo', []):                               # spuštene sive rolete na uglu
            if s[0] == i:
                blok(L / 2, 0.15, L * 0.82, 0.12, G - 0.5, boja('#a7abae'))
                z = 0.4
                while z < G - 0.6: blok(L / 2, z, L * 0.82, 0.02, 0.04, boja('#7d8185'), 0.12); z += 0.22
        blok(L / 2, H - 0.2, L + 0.3, 0.35, 0.3, KREM)
    mansarda(m, P, z0 + H + 0.1, 2.4, 2.0, 0.7, KROV, boja('#8a5646'))
    gore = uvuci(P, 1.0)
    for i in ulica:                                                # mali krovni prozori i dimnjaci
        L, u, n, blok, ploha, tacka = lice(gore, m, i, z0)
        for j in range(int(L / 4.0)):
            s = L * (j + 0.5) / int(L / 4.0)
            blok(s, H + 0.8, 1.1, 0.6, 1.0, BIJELO, -0.35)
            blok(s, H + 0.95, 0.75, 0.05, 0.7, STAKLO, 0.26)
            blok(s, H + 1.8, 1.35, 0.8, 0.16, KROV, -0.45)
    c = sum(P, Vector((0, 0))) / len(P)
    for _ in range(W_.get('dimnjaci', 4)):
        q = c + Vector((rnd.uniform(-3, 3), rnd.uniform(-3, 3)))
        m.kutija(q.x, q.y, z0 + H + 2.4, 0.7, 0.5, 0.9, rnd.random(), boja('#8a5b4a'))

for W_ in K['krila']: krilo(W_)
m.objekat(col, kit.mat_atribut('Zelena zgrada · fasade', 0.7))

# --- toranj na uglu: sivo kameno podnožje s bankom, iznad zaobljena tirkizna staklena fasada ----------
t = kit.Mreza('Zelena zgrada · toranj'); T_ = K['toranj']
P = tlocrt(T_['tlocrt']); z0 = min(zt(p.x, p.y) for p in P)
DNO, N_ = G + PRVI, T_['katova']; H = DNO + KAT * N_ + 0.6
okruglo = [i for i in range(len(P)) if normala(P, i).dot(B((1, -0.1)).normalized()) > 0.3]
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, t, i, z0)
    if L < 0.25: continue
    ploha(0, L, -0.8, DNO, SIVO)
    br = max(1, int(L / 2.6)); w = L / br
    for j in range(br):
        s = w * (j + 0.5)
        ploha(s - w * 0.4, s + w * 0.4, 0.2, G - 0.7, IZLOG, 0.05)
        ploha(s - w * 0.4, s + w * 0.4, G + 0.5, DNO - 0.6, BIJELO, 0.05)
        ploha(s - w * 0.35, s + w * 0.35, G + 0.62, DNO - 0.72, STAKLO, 0.08)
    if i in okruglo:                                               # staklena zavjesa
        br = max(1, int(L / 1.1)); w = L / br
        for j in range(br):
            for f in range(N_):
                z = DNO + f * KAT
                ploha(j * w, (j + 1) * w, z, z + KAT, TIRKIZ if (j + f) % 3 else TIRKIZ2, 0.06)
            ploha(j * w, j * w + 0.07, DNO, H - 0.6, OKVIR, 0.09)
        for f in range(N_ + 1):
            blok(L / 2, DNO + f * KAT - 0.08, L + 0.05, 0.14, 0.14, OKVIR)
    else:
        ploha(0, L, DNO, H, ZID)
        br = int(L / 2.8)
        for j in range(br):
            s = L * (j + 0.5) / br
            for f in range(N_):
                z = DNO + f * KAT + 0.75
                ploha(s - 0.6, s + 0.6, z, z + 1.55, BIJELO, 0.05); ploha(s - 0.5, s + 0.5, z + 0.1, z + 1.45, STAKLO, 0.08)
    blok(L / 2, DNO - 0.2, L + 0.3, 0.45, 0.35, KREM)
    blok(L / 2, H - 0.4, L + 0.4, 0.5, 0.5, boja('#33403f'))
ploha_krova(t, P, z0 + H + 0.05, boja('#b6b6b1'))     # ravan krov tornja: svijetli šljunak/beton
i = max(okruglo, key=lambda i: (P[(i + 1) % len(P)] - P[i]).length)
L, u, n, blok, ploha, tacka = lice(P, t, i, z0)
blok(L / 2, G - 0.55, min(L - 0.3, 6.0), 0.15, 0.8, boja('#f4f3f0'), 0.1)
tekst(col, 'UniCredit', 'UniCredit Bank', tacka(L / 2, G - 0.15, 0.3), n, 0.55, min(L - 0.6, 5.6), boja('#c8102e'), 0.2)
t.objekat(col, kit.mat_atribut('Zelena zgrada · staklo', 0.35))
log('Zelena zgrada: %d krila i toranj' % len(K['krila']))
