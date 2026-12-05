# Faza znamenitosti (generator): četiri stambene zgrade s tamnim mansardnim krovom u 17. VKB (Front),
# garaže i nadstrešnica uz njih i trospratna kuća od opeke, po Google satelitu i Street Viewu:
# svijetlo krem fasade na sivom soklu, smeđe i oker rolete, balkoni na srednjem dijelu pročelja,
# krovni prozori u mansardi i dimnjaci; kuća je neomalterisana, sa betonskim serklažima i balkonima.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['vkb17_mansarde']; col = kolekcija('17. VKB · mansarde')
KREM = boja('#dcd8cc'); SOKL = boja('#8d8a82'); STAKLO = boja('#4d6072'); OKV = boja('#6b4a33')
ROLO = [boja('#c9a45a'), boja('#8a6a45'), boja('#6b4a33')]; KROV = boja('#3b3b40'); KROV_VRH = boja('#4a4a50')
PLOCA = boja('#c9c5ba'); OGRADA = boja('#4b4038'); DIM = boja('#9a958c'); TAMNO = boja('#3a332e')
CIGLA = boja('#c4653c'); SERKLAZ = boja('#b3afa6'); CRIJEP = boja('#74402f'); BIJELO = boja('#e9e7e0')
LIM = boja('#a9adb0'); DASKA = boja('#3a2f27'); STUB = boja('#7c3a2c'); SIVOZID = boja('#d6d2c6')
KAT = 2.85
rnd = random.Random(171)
m = kit.Mreza('17. VKB · mansarde')

def prozor(ploha, s, z, sir, vis, van=0.0, okvir_=OKV):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, z - 0.09, z + vis + 0.09, okvir_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)

# --- zgrade ------------------------------------------------------------------------------------
for osm in K['zgrade']:
    P = tlocrt(osm); z0 = min(zt(p.x, p.y) for p in P); H = 0.8 + KAT * K['katova']
    duge = sorted(range(len(P)), key=lambda i: -(P[(i + 1) % len(P)] - P[i]).length)[:2]
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 0.25: continue
        ploha(0, L, -0.8, H, KREM); ploha(0, L, -0.8, 0.8, SOKL, 0.04)
        if L < 1.9: continue
        br = max(1, int(L / 3.1)); w = L / br
        for j in range(br):
            s = w * (j + 0.5); balkon = i in duge and j == br // 2
            for f in range(K['katova']):
                z = 0.8 + f * KAT
                if balkon:
                    sir = min(w * 0.95, 3.4)
                    prozor(ploha, s, z + 0.12, 1.5, 2.15)
                    if f:                                                   # balkon s metalnom ogradom
                        blok(s, z - 0.02, sir, 1.05, 0.16, PLOCA)
                        blok(s, z + 1.04, sir, 0.07, 0.08, OGRADA, 1.0)
                        for t in range(int(sir / 0.32) + 1):
                            blok(s - sir / 2 + t * 0.32, z + 0.14, 0.05, 0.05, 0.9, OGRADA, 1.0)
                else:
                    prozor(ploha, s, z + 0.85, 1.1, 1.4)
                    if rnd.random() < 0.55:
                        ploha(s - 0.55, s + 0.55, z + 0.85 + rnd.choice((0.0, 0.6, 0.95)), z + 2.25, rnd.choice(ROLO), 0.075)
        if i in duge:                                                       # ulaz s nadstrešnicom
            s = w * (br // 2 + 0.5)
            ploha(s - 0.8, s + 0.8, 0.05, 2.4, TAMNO, 0.09); blok(s, 2.5, 2.4, 1.2, 0.15, KROV)
    # mansarda s krovnim prozorima i dimnjacima
    vis, uvl = 3.0, 1.15
    mansarda(m, P, z0 + H, vis, uvl, 0.35, KROV, KROV_VRH)
    for i in range(len(P)):
        L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
        if L < 3.2: continue
        br = max(1, int(L / 4.0)); w = L / br
        for j in range(br):
            s = w * (j + 0.5)
            blok(s, H + 0.55, 1.5, 0.7, 1.55, KROV, -0.55)                  # krovni prozor (ispust)
            blok(s, H + 2.1, 1.75, 0.95, 0.14, KROV_VRH, -0.6)
            ploha(s - 0.55, s + 0.55, H + 0.75, H + 1.95, rnd.choice((STAKLO, STAKLO, ROLO[0])), 0.17)
    c = sum(P, Vector((0, 0))) / len(P)
    for dx, dy in ((-3.5, 1.5), (3.0, -1.0), (0.5, 3.0), (-1.0, -3.0)):
        q = c + Vector((dx, dy))
        m.kutija(q.x, q.y, z0 + H + vis - 0.3, 0.6, 0.6, 1.5, 0.05, DIM)
        m.kutija(q.x, q.y, z0 + H + vis + 1.2, 0.8, 0.8, 0.14, 0.05, KROV)

# --- garaže i nadstrešnica ---------------------------------------------------------------------
for x, z, sir, dub, vrsta in K['garaze']:
    c = B((x, z)); z0 = zt(c.x, c.y)
    uzduz = sir >= dub; duz = max(sir, dub)
    zid_b = DASKA if vrsta == 'drvo' else SIVOZID
    m.kutija(c.x, c.y, z0 - 0.3, sir, dub, 2.7, 0.0, zid_b)
    br = max(1, int(duz / 3.0)); korak = duz / br
    for j in range(br):                                   # limeni krov po poljima i vrata s obje duge strane
        o_ = -duz / 2 + korak * (j + 0.5)
        q = c + (Vector((o_, 0)) if uzduz else Vector((0, o_)))
        m.kutija(q.x, q.y, z0 + 2.4, korak - 0.12 if uzduz else sir + 0.5, dub + 0.5 if uzduz else korak - 0.12, 0.14, 0.0, LIM if j % 4 else BIJELO)
        for strana in (-1, 1):
            r = q + (Vector((0, strana * dub / 2)) if uzduz else Vector((strana * sir / 2, 0)))
            m.kutija(r.x, r.y, z0, 2.2 if uzduz else 0.08, 0.08 if uzduz else 2.2, 2.0, 0.0, boja(rnd.choice(('#7a7f84', '#8d6b4a', '#5c5f66'))))
for x, z, sir, dub in K['nadstresnice']:
    c = B((x, z)); z0 = zt(c.x, c.y)
    for dx in (-sir / 2, 0, sir / 2):
        for dy in (-dub / 2, dub / 2):
            m.kutija(c.x + dx, c.y + dy, z0, 0.18, 0.18, 2.6, 0.0, STUB)
    m.kutija(c.x, c.y, z0 + 2.6, sir + 0.6, dub + 0.6, 0.16, 0.0, STUB)
    m.kutija(c.x, c.y, z0 + 2.76, sir + 0.4, dub + 0.4, 0.05, 0.0, LIM)

# --- trospratna kuća od opeke --------------------------------------------------------------------
Q = K['kuca']; P = tlocrt(Q['osm']); z0 = min(zt(p.x, p.y) for p in P); H = 3 * 3.0 + 0.2
xs = [p.x for p in P]; ys = [p.y for p in P]; cx = (min(xs) + max(xs)) / 2
pola = (max(xs) - min(xs)) / 2; rise = 3.2
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, H, CIGLA)
    for f in range(1, 4): ploha(0, L, f * 3.0 - 0.12, f * 3.0 + 0.12, SERKLAZ, 0.03)
    for s in (0.15, L - 0.15): ploha(s - 0.15, s + 0.15, 0, H, SERKLAZ, 0.04)
    br = max(1, int(L / 3.6)); w = L / br
    for j in range(br):
        s = w * (j + 0.5)
        for f in range(3):
            if f == 0 and n.x > 0.7 and j % 2 == 0: ploha(s - 0.65, s + 0.65, 0.05, 2.3, TAMNO, 0.06)
            else: prozor(ploha, s, f * 3.0 + 0.95, 1.15, 1.35, 0.0, BIJELO)
    if abs(n.y) > 0.7:                                   # zabat s prozorima
        a_, b_ = P[i], P[(i + 1) % len(P)]; sred = (a_ + b_) / 2
        m.poly([(a_.x, a_.y, z0 + H), (b_.x, b_.y, z0 + H), (sred.x, sred.y, z0 + H + rise)], CIGLA)
        for ds in (-1.4, 1.4): prozor(ploha, L / 2 + ds, H + 0.45, 0.9, 1.1, 0.0, BIJELO)
    if n.y > 0.7:                                        # balkoni na sjevernom zabatu
        for f in (1, 2):
            s = 3.0 if u.x > 0 else L - 3.0
            blok(s, f * 3.0, 3.8, 1.3, 0.18, SERKLAZ)
            blok(s, f * 3.0 + 1.1, 3.8, 0.07, 0.08, OGRADA, 1.25)
            for t in range(12): blok(s - 1.85 + t * 0.335, f * 3.0 + 0.18, 0.05, 0.05, 0.92, OGRADA, 1.25)
            ploha(s - 0.55, s + 0.55, f * 3.0 + 0.2, f * 3.0 + 2.35, STAKLO, 0.09)
y0, y1 = min(ys) - 0.5, max(ys) + 0.5
for strana in (-1, 1):                                   # krov na dvije vode, sljeme sjever-jug
    q = [(cx + strana * (pola + 0.6), y0, z0 + H - 0.25), (cx + strana * (pola + 0.6), y1, z0 + H - 0.25),
         (cx, y1, z0 + H + rise + 0.12), (cx, y0, z0 + H + rise + 0.12)]
    obje_strane(m, q, CRIJEP)
for y in (y0 + 5.0, y1 - 6.0):
    m.kutija(cx + 1.6, y, z0 + H + 1.6, 0.7, 0.7, 2.4, 0.0, CIGLA)
    m.kutija(cx + 1.6, y, z0 + H + 4.0, 0.9, 0.9, 0.14, 0.0, SERKLAZ)
# poprečni zabat prema ulici (istok)
yc = (min(ys) + max(ys)) / 2 + 3.0; xe = max(xs) + 0.05
m.poly([(xe, yc - 3.2, z0 + H - 0.2), (xe, yc + 3.2, z0 + H - 0.2), (xe, yc, z0 + H + 2.4)], CIGLA)
for strana in (-1, 1):
    obje_strane(m, [(xe + 0.5, yc + strana * 3.7, z0 + H - 0.3), (xe + 0.5, yc, z0 + H + 2.6), (cx + 0.5, yc, z0 + H + 2.6), (cx + 0.5, yc + strana * 3.7, z0 + H - 0.3)], CRIJEP)

m.objekat(col, kit.mat_atribut('17. VKB · boje', 0.8))
log('17. VKB: zgrada %d, garaža %d i kuća od opeke' % (len(K['zgrade']), len(K['garaze'])))
