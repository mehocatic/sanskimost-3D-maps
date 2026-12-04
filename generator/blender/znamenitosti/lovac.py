# Faza znamenitosti (generator): zgrada "Lovca" uz Zdenu, po Street Viewu sa svih strana. Duga bijela
# zgrada s nizom strmih šiljatih zabata na obje duge strane i tri na strani prema Korzu; zeleni
# betonski kraci svakog zabata spuštaju se do zemlje i ukrštaju sa susjednima. Crijep, trouglasti
# prozori u šiljcima, bijeli balkoni, terasa sa zelenom ogradom, crveni suncobrani uz potok.
import os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['lovac']; col = kolekcija('Lovac')
BIJELO = boja('#e6e6e0'); ZELENO = boja('#7f9c66'); TAMNOZEL = boja('#3f6a42'); CRIJEP = boja('#7e3f36')
STAKLO = boja('#6e8f92'); TAMNO = boja('#333c40'); SIVO = boja('#a9a7a0'); CRVENA = boja('#b3202a')

pts = tlocrt(K['osm'])
duga = max(range(len(pts)), key=lambda i: (pts[(i + 1) % len(pts)] - pts[i]).length)
U = (pts[(duga + 1) % len(pts)] - pts[duga]).normalized()
V = Vector((-U.y, U.x))
a_ = [p.dot(U) for p in pts]; b_ = [p.dot(V) for p in pts]
C = U * ((max(a_) + min(a_)) / 2) + V * ((max(b_) + min(b_)) / 2)
L = max(a_) - min(a_)
KORZO = B(K['procelje'])
if (C + U * L / 2 - KORZO).length < (C - U * L / 2 - KORZO).length: U, V = -U, -V     # u raste od ceste
W = K['sirina']
Jv = 1 if V.dot(B((0.4, 1.0))) > 0 else -1           # strana prema Zdeni (jugoistok)
HE, HA = K['streha'], K['siljak']
z0 = zt(*(KORZO * 0.35 + (C - U * L / 2) * 0.65))
m = kit.Mreza('Lovac · zgrada'); ang = math.atan2(U.y, U.x)

def T(u, v, z): p = C + U * u + V * v; return (p.x, p.y, z0 + z)
def kutija(u, v, z, su, sv, h, rgb):
    p = C + U * u + V * v; m.kutija(p.x, p.y, z0 + z, su, sv, h, ang, rgb)

kutija(0, 0, -3.5, L, W, HE + 3.5, BIJELO)
kutija(0, 0, -3.5, L + 0.14, W + 0.14, 3.9, SIVO)

class Strana:
    """lokalne koordinate pročelja: s = uz zid od sredine, d = van zida"""
    def __init__(s, os_, znak):
        s.os = os_; s.znak = znak
        s.duz = L if os_ == 'duga' else W
    def T(s, a, d, z):
        if s.os == 'duga': return T(a, s.znak * (W / 2 + d), z)
        return T(s.znak * (L / 2 + d), a, z)
    def kutija(s, a, d, z, sir, dub, h, rgb):
        if s.os == 'duga': kutija(a, s.znak * (W / 2 + d + dub / 2), z, sir, dub, h, rgb)
        else: kutija(s.znak * (L / 2 + d + dub / 2), a, z, dub, sir, h, rgb)
    def n(s):
        q = V * s.znak if s.os == 'duga' else U * s.znak
        return q

def zabat(S, c, w, vrh):
    """jedan šiljati zabat: bijeli trokut, trouglasti prozor, zeleni kraci do zemlje"""
    obje_strane(m, [S.T(c - w / 2, 0.06, HE - 0.05), S.T(c + w / 2, 0.06, HE - 0.05), S.T(c, 0.06, vrh - 0.1)], BIJELO)
    dno, gore, pol = HE + 0.15, vrh - 1.0, w * 0.27
    obje_strane(m, [S.T(c - pol, 0.12, dno), S.T(c + pol, 0.12, dno), S.T(c, 0.12, gore)], STAKLO)
    for p, q in (((c - pol, dno), (c, gore)), ((c + pol, dno), (c, gore)), ((c, dno), (c, gore)),
                 ((c - pol * 0.55, dno + (gore - dno) * 0.45), (c + pol * 0.55, dno + (gore - dno) * 0.45))):
        greda(m, S.T(p[0], 0.16, p[1]), S.T(q[0], 0.16, q[1]), 0.11, TAMNOZEL)
    nagib = (vrh - HE) / (w / 2)
    for s in (-1, 1):
        kraj = c + s * vrh / nagib; zk_ = 0.0
        rub = S.duz / 2 - 0.2
        if abs(kraj) > rub:
            kraj = math.copysign(rub, kraj); zk_ = vrh - abs(kraj - c) * nagib
        greda(m, S.T(c, 0.28, vrh), S.T(kraj, 0.28, zk_), 0.46, ZELENO)
        if zk_ > 0.3: greda(m, S.T(kraj, 0.28, zk_), S.T(kraj, 0.28, 0.0), 0.4, ZELENO)

def balkon(S, c, w, z, dub=0.9, kutijasti=True):
    S.kutija(c, 0.0, z, w, dub, 0.2, BIJELO)
    if kutijasti: S.kutija(c, dub - 0.1, z + 0.2, w, 0.1, 0.55, BIJELO)
    for h in (1.0, 1.15): S.kutija(c, dub - 0.1, z + h, w, 0.07, 0.07, TAMNOZEL)
    for j in range(int(w / 0.35) + 1):
        S.kutija(c - w / 2 + j * w / int(w / 0.35), dub - 0.1, z + 0.2, 0.05, 0.05, 0.85, TAMNOZEL)

# --- duge strane: nizovi zabata ------------------------------------------------------------------------
nz = K['zabata']; w = L / nz
for znak in (1, -1):
    S = Strana('duga', znak); prema_zdeni = znak == Jv
    for j in range(nz):
        c = -L / 2 + (j + 0.5) * w
        vrh = HA + (0.7 if j == 1 else 0.0)
        zabat(S, c, w, vrh)
        S.kutija(c, 0.02, 6.45, 1.5, 0.08, 1.35, TAMNO)                      # vrata na balkon
        balkon(S, c, 2.4, 5.9, 0.95)
        if prema_zdeni:
            S.kutija(c, 0.02, 3.4, w - 0.5, 0.08, 2.2, TAMNO)                # ložа: tamno staklo
            S.kutija(c, 0.02, 0.15, w - 0.7, 0.08, 2.5, STAKLO)
        else:
            S.kutija(c, 0.02, 3.6, 1.6, 0.08, 1.5, ZELENO); S.kutija(c, 0.07, 3.7, 1.4, 0.06, 1.3, STAKLO)
            S.kutija(c - 0.5, 0.02, 0.9, 1.0, 0.08, 1.3, TAMNOZEL)
            S.kutija(c + w / 2 - 0.25, 0.02, 0.0, 0.14, 0.14, HE, TAMNO)    # oluk
    if prema_zdeni:
        balkon(S, 0.0, L - 0.4, 3.0, 1.5, False)
        for j in range(int(L / 3.2)):                                        # stolovi na terasi
            a = -L / 2 + 1.8 + j * 3.2
            S.kutija(a, 0.55, 3.2, 0.7, 0.7, 0.75, boja('#d9d7cf'))
            S.kutija(a + 0.7, 0.6, 3.2, 0.42, 0.42, 0.55, boja('#e9e8e2'))

# --- strana prema Korzu: tri zabata sa svojim krovovima ------------------------------------------------
S = Strana('kraj', -1); wk = W / 3
for j in range(3):
    c = -W / 2 + (j + 0.5) * wk
    vrh = HA + (0.9 if j == 1 else 0.0)
    zabat(S, c, wk, vrh)
    q0, q1 = c - wk / 2, c + wk / 2
    for s0 in (q0, q1):
        obje_strane(m, [T(-L / 2 - 0.35, s0, HE), T(-L / 2 + w * 0.95, s0, HE), T(-L / 2 + w * 0.95, c, vrh), T(-L / 2 - 0.35, c, vrh)], CRIJEP)
    S.kutija(c, 0.02, 6.4, wk * 0.62, 0.08, 1.5, ZELENO); S.kutija(c, 0.07, 6.5, wk * 0.55, 0.06, 1.3, STAKLO)
    balkon(S, c, wk * 0.72, 5.5 if j == 1 else 3.1, 0.85)
    S.kutija(c, 0.02, 3.4, wk - 0.8, 0.08, 1.9, TAMNO)
S.kutija(0.0, 0.02, 0.15, W - 1.4, 0.1, 2.25, STAKLO)
for j in range(7):
    S.kutija(-W / 2 + 0.8 + j * (W - 1.6) / 6, 0.12, 0.15, 0.1, 0.06, 2.25, BIJELO)
S.kutija(0.0, 0.02, 2.5, W * 0.62, 0.22, 0.8, CRVENA)
tekst(col, 'Lovac · CIDACO', 'CIDACO', S.T(0.0, 0.3, 2.9), S.n(), 0.68, W * 0.55, boja('#f4f4f0'), 0.3)
# zelena tenda s natpisom restorana iznad terase
q = [S.T(-wk * 0.75, 0.05, 5.55), S.T(wk * 0.75, 0.05, 5.55), S.T(wk * 0.75, 1.5, 5.05), S.T(-wk * 0.75, 1.5, 5.05)]
obje_strane(m, q, boja('#1f5b3a'))
S.kutija(0.0, 1.45, 4.62, wk * 1.5, 0.1, 0.45, boja('#1f5b3a'))
tekst(col, 'Lovac · restoran', 'PREMINGER  RESTORAN LOVAC', S.T(0.0, 1.62, 4.85), S.n(), 0.34, wk * 1.4, boja('#f4f4f0'), 0.3)
S.kutija(-Jv * (W / 2 - 0.55), 0.35, 3.4, 0.7, 0.1, 0.9, boja('#1d57a8'))   # plavi znak P
tekst(col, 'Lovac · P', 'P', S.T(-Jv * (W / 2 - 0.55), 0.48, 3.85), S.n(), 0.65, 0.6, boja('#ffffff'), 0.4)

# --- poprečni krovovi niza ---------------------------------------------------------------------------
for j in range(nz):
    c = -L / 2 + (j + 0.5) * w; vrh = HA + (0.7 if j == 1 else 0.0)
    for s0 in (c - w / 2, c + w / 2):
        obje_strane(m, [T(s0, -W / 2 - 0.2, HE), T(s0, W / 2 + 0.2, HE), T(c, W / 2 + 0.2, vrh), T(c, -W / 2 - 0.2, vrh)], CRIJEP)
    greda(m, T(c, -W / 2 - 0.2, vrh), T(c, W / 2 + 0.2, vrh), 0.18, boja('#5d2e28'))
kutija(L * 0.12, 0.0, HA - 1.0, 0.6, 0.6, 1.8, SIVO)                          # dimnjak
# stražnja strana (prema rijeci): isti šiljati zabati, balkoni i prozori
Z = Strana('kraj', 1)
for j in range(3):
    c = -W / 2 + (j + 0.5) * wk
    vrh = HA + (0.5 if j == 1 else 0.0)
    zabat(Z, c, wk, vrh)
    for s0 in (c - wk / 2, c + wk / 2):
        obje_strane(m, [T(L / 2 + 0.35, s0, HE), T(L / 2 - w * 0.95, s0, HE), T(L / 2 - w * 0.95, c, vrh), T(L / 2 + 0.35, c, vrh)], CRIJEP)
    balkon(Z, c, wk * 0.72, 5.6, 0.85); Z.kutija(c, 0.02, 6.4, 1.5, 0.08, 1.4, TAMNO)
    for zz in (1.1, 3.7):
        Z.kutija(c, 0.02, zz, 1.7, 0.08, 1.5, ZELENO); Z.kutija(c, 0.07, zz + 0.1, 1.5, 0.06, 1.3, STAKLO)

# --- ljetna bašta na uglu uz most: deka sa zelenom ogradom, cvijeće i crveni suncobrani ------------------
SJ = Strana('duga', Jv)
for u in (-L / 2 + 2.0, -L / 2 + 5.6, -L / 2 + 9.2):
    SJ.kutija(u, 0.1, -0.25, 3.6, 3.0, 0.28, boja('#8c6a4c'))
    for z in (0.55, 0.95): SJ.kutija(u, 3.02, z, 3.6, 0.07, 0.08, TAMNOZEL)
    for j in range(8): SJ.kutija(u - 1.75 + j * 0.5, 3.02, 0.0, 0.05, 0.05, 1.0, TAMNOZEL)
    SJ.kutija(u, 2.75, 0.0, 2.8, 0.3, 0.35, boja('#5d4a3a')); SJ.kutija(u, 2.75, 0.35, 2.7, 0.28, 0.2, boja('#4f7a35'))
    for j in range(5): SJ.kutija(u - 1.1 + j * 0.55, 2.75, 0.55, 0.24, 0.22, 0.14, boja(('#c4262e', '#e7e4dc')[j % 2]))
    SJ.kutija(u, 1.4, 0.03, 0.8, 0.8, 0.72, boja('#8a6a48'))
    SJ.kutija(u, 1.76, 0.03, 0.07, 0.07, 2.4, TAMNO)
    r = 1.6; sred = SJ.T(u, 1.76, 2.85)
    rub = [SJ.T(u + du * r, 1.76 + dv * r, 2.3) for du, dv in ((-1, -0.9), (1, -0.9), (1, 0.9), (-1, 0.9))]
    for t_ in range(4): obje_strane(m, [rub[t_], rub[(t_ + 1) % 4], sred], CRVENA)
m.objekat(col, kit.mat_atribut('Lovac · fasada', 0.7))
log('Lovac: %.0f x %.0f m, %d zabata po strani' % (L, W, nz))
