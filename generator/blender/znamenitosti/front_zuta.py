# Faza znamenitosti (generator): stepenasta žuta stambena zgrada kod 17. VKB (w1082192149), po
# satelitu i Street Viewu (aug 2024): garaže u prizemlju, pet spratova, bež i žuta pročelja, ulazi s
# malim crijepom i betonskim zidićima, stub balkona na uglu svake stepenice, oker lođe prema jugu i
# smeđi krovovi na četiri vode. Sjeverna i istočna strana su sa snimaka, zapadna je procjena.
import os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['front_zuta']; col = kolekcija('Front · žuta zgrada')
rnd = random.Random(1082)
m = kit.Mreza('Front · žuta zgrada')

BEZ = boja('#d3c4a6'); BEZ_S = boja('#ddcda9'); ZUTA = boja('#e0bd73'); OKER = boja('#cf9a45')
SOKL = boja('#6f5648'); STAKLO = boja('#4f6275'); OKVIR_ = boja('#edebe6'); ROLO = boja('#c4c6c3')
GARAZA = boja('#e6e6e3'); FUGA = boja('#a9abaa'); PLOCA = boja('#cbc6b8'); OGRADA = boja('#6d7176')
BETON = boja('#a5a39c'); KROV = boja('#7a4a3a'); KROV2 = boja('#6c4134'); STREHA = boja('#43302a')
CRIJEP = boja('#9a4f38'); LIM = boja('#83868a'); DIM = boja('#b5ada0'); KAPA = boja('#4c4744')
G, KAT, SPRATOVA = 2.7, 2.8, 5
H = G + KAT * SPRATOVA + 0.25

P = tlocrt(K['osm'])
z0 = min(zt(p.x, p.y) for p in P)
x0, z_0 = K['ishodiste']; ugao = math.radians(K['ugao'])
CA, SA = math.cos(ugao), math.sin(ugao)

def uv(p):
    """Blender tačka -> (u prema istoku, v prema jugu) u osama zgrade"""
    dx, dz = p.x - x0, -p.y - z_0
    return dx * CA + dz * SA, -dx * SA + dz * CA

def xy(u, v):
    """(u, v) -> Blender tačka"""
    return B((x0 + u * CA - v * SA, z_0 + u * SA + v * CA))

def prozor(ploha, s, z, sir=1.15, vis=1.35, van=0.0, roleta=None):
    ploha(s - sir / 2 - 0.09, s + sir / 2 + 0.09, z - 0.09, z + vis + 0.2, OKVIR_, van + 0.03)
    ploha(s - sir / 2, s + sir / 2, z, z + vis, STAKLO, van + 0.06)
    if sir > 0.8: ploha(s - 0.03, s + 0.03, z, z + vis, OKVIR_, van + 0.08)
    r = rnd.random() if roleta is None else roleta
    if r < 0.55:                                               # spuštena roleta, negdje samo dopola
        dno = z if r < 0.34 else z + vis * 0.55
        ploha(s - sir / 2, s + sir / 2, dno, z + vis, ROLO, van + 0.1)

def garaza(ploha, s, sir=2.7, van=0.0):
    ploha(s - sir / 2, s + sir / 2, 0.05, 2.2, GARAZA, van + 0.07)
    for t in range(1, 5): ploha(s - sir / 2, s + sir / 2, 0.05 + t * 0.43, 0.08 + t * 0.43, FUGA, van + 0.09)

