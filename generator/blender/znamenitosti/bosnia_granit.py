# Faza znamenitosti (generator): Bosnia Granit u industrijskoj zoni Šejkovača, po Street Viewu i
# fotografiji s Google Mapa: svijetlosiva hala s plavim rubom krova, velika staklena stijena u plavom
# okviru na pročelju prema cesti, solarni paneli na krovu, tri jarbola, ograda i plac s kamenom.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('Bosnia Granit'); m = kit.Mreza('Bosnia Granit'); rnd = random.Random(31)
PANEL = boja('#c9ced2'); FUGA = boja('#a7adb2'); PLAVA = boja('#1f4f9a'); STAKLO = boja('#22344a')
BIJELO = boja('#eef0ef'); SOKL = boja('#8f9193'); METAL = boja('#8e9498'); KROV = boja('#b9bec2')
SOLAR = boja('#26334f'); SLJUNAK = boja('#b9b3a4')

P = tlocrt('w686399797'); z0 = min(zt(p.x, p.y) for p in P); H = 10.0
# pročelje gleda prema cesti (jugozapad)
cilj = Vector((-0.8, -0.6)).normalized()
pr = max(range(len(P)), key=lambda i: normala(P, i).dot(cilj))
for i in range(len(P)):
    L, u, n, blok, ploha, tacka = lice(P, m, i, z0)
    ploha(0, L, -0.8, 0.5, SOKL); ploha(0, L, 0.5, H, PANEL)
    s = 3.0
    while s < L - 0.5: ploha(s - 0.03, s + 0.03, 0.5, H - 0.3, FUGA, 0.02); s += 3.0
    blok(L / 2, H - 0.05, L + 0.3, 0.2, 0.3, PLAVA, -0.05)
    if i == (pr + 1) % len(P) or i == (pr - 1) % len(P):          # trake prozora na bočnim stranama
        ploha(1.5, L * 0.55, 5.2, 7.4, STAKLO, 0.06)
        s = 1.5
        while s <= L * 0.55: ploha(s - 0.05, s + 0.05, 5.2, 7.4, BIJELO, 0.08); s += 2.2

