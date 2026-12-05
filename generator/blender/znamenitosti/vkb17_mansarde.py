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
