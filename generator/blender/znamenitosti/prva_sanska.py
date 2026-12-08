# Faza znamenitosti (generator): osnovna škola "Prva sanska škola" u Banjalučkoj ulici.
# Po Google satelitu, OSM tlocrtu (w226962360) i fotografijama: prizemno svijetlozeleno krilo s trakom visokih
# prozora, uvučen ulaz sa zelenim stranama, bijelim vijencem, plavom tablom, stepenicama i rampom; iza njega
# dugo dvospratno bijelo krilo sa zabatom, niži blok na sjeveroistoku i visoki dimnjak kotlovnice; ispred
# asfaltirano dvorište s crnom željeznom ogradom i kapijom, a na livadi betonska igrališta.
# Procjena: visine, raspored prozora na stranama koje se ne vide na snimcima i sitni mobilijar.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

_stara = D.collections.get('Prva sanska škola')              # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('Prva sanska škola')
rnd = random.Random(31)
m = kit.Mreza('Prva sanska')

ZELENA = boja('#a5d1b5'); ZELENA_T = boja('#3f9c6a'); BIJELO = boja('#eeede7'); VIJENAC = boja('#e3e6e2')
SOKL = boja('#7e837f'); STAKLO = boja('#46596a'); OKVIR = boja('#f1f1ec'); RUB = boja('#34353b')
KROV = boja('#6d6761'); KROV_S = boja('#8b827a'); RAVNI = boja('#65636a'); BETON = boja('#b5b1a8')
STEPEN = boja('#55575c'); CRNA = boja('#232427'); PLAVA = boja('#1f3f8f'); ZUTA = boja('#f2c81f')
ASFALT = boja('#85868a'); IGRALISTE = boja('#c3beb2'); CRTA = boja('#f2f1ec'); DIMNJAK = boja('#a9a8a3')
DRVO = boja('#8a6243'); NARANDZA = boja('#d8641e')

# pročelje škole: ishodište na jugozapadnom uglu, s uz pročelje prema sjeveroistoku, d van prema dvorištu
P12 = Vector((529.1, -209.8))
U = Vector((0.778, -0.628)); N = Vector((-0.628, -0.778))


def F(s, d):
    return tuple(P12 + U * s + N * d)                        # lokalno (x, z)


def FB(s, d):
    return B(F(s, d))                                        # Blender (x, y)


UB = Vector((U.x, -U.y)); NB = Vector((N.x, -N.y)); ANG = math.atan2(UB.y, UB.x)
Z0 = min(zt(*FB(s, d)) for s, d in ((0, 0), (33.6, 0), (-9, -8), (-9, -56), (8, -56), (40, -20), (40, -6)))


def kutija(s, d, z, sir, dub, vis, rgb):
    """kutija poravnata s pročeljem: sir uz s, dub uz d"""
    p = FB(s, d); m.kutija(p.x, p.y, Z0 + z, sir, dub, vis, ANG, rgb)


def pravougaonik(s0, s1, d0, d1):
    return tlocrt([F(s0, d0), F(s1, d0), F(s1, d1), F(s0, d1)])


def prozor(blok, ploha, c, za, vis, sir, krila=3):
    ploha(c - sir / 2 - 0.1, c + sir / 2 + 0.1, za - 0.1, za + vis + 0.1, OKVIR, 0.03)
    ploha(c - sir / 2, c + sir / 2, za, za + vis, STAKLO, 0.05)
    for i in range(1, krila):
        x = c - sir / 2 + sir * i / krila
        ploha(x - 0.035, x + 0.035, za, za + vis, OKVIR, 0.07)
    blok(c, za - 0.19, sir + 0.25, 0.12, 0.09, OKVIR)


def red_prozora(blok, ploha, L, za, vis, sir, razmak, krila=3, od=0.6, do=None):
    do = L - 0.6 if do is None else do
    br = int((do - od) // razmak)
    for j in range(br):
        c = (od + do) / 2 + (j - (br - 1) / 2) * razmak
        prozor(blok, ploha, c, za, vis, sir, krila)


def dvovodni(s0, s1, d0, d1, z, uspon, sljeme, zabat, prep=0.55, lijevo=None, desno=None):
    """dvovodni krov nad pravougaonikom; sljeme 's' ide uz pročelje, 'd' okomito na njega"""
    z += Z0
    if sljeme == 's':
        sm = (d0 + d1) / 2
        tac = lambda a, b: FB(a, b)
        u0, u1, v0, v1 = s0, s1, d0, d1
    else:
        sm = (s0 + s1) / 2
        tac = lambda a, b: FB(b, a)
        u0, u1, v0, v1 = d0, d1, s0, s1

    def t(a, b, h):
        p = tac(a, b); return (p.x, p.y, h)
    for strana, rgb in ((v0, lijevo or KROV), (v1, desno or KROV_S)):
        van = strana - prep if strana == v0 else strana + prep
        pad = uspon * prep / ((v1 - v0) / 2)
        obje_strane(m, [t(u0 - prep, van, z - pad), t(u1 + prep, van, z - pad), t(u1 + prep, sm, z + uspon),
                        t(u0 - prep, sm, z + uspon)], rgb)
        for kraj in (u0 - prep, u1 + prep):                  # tamni rub krova na zabatima
            greda(m, t(kraj, van, z - pad), t(kraj, sm, z + uspon), 0.22, RUB)
        greda(m, t(u0 - prep, van, z - pad), t(u1 + prep, van, z - pad), 0.2, RUB)
    for kraj in (u0, u1):                                    # zabati
        obje_strane(m, [t(kraj, v0, z), t(kraj, v1, z), t(kraj, sm, z + uspon)], zabat)
    greda(m, t(u0 - prep, sm, z + uspon), t(u1 + prep, sm, z + uspon), 0.28, RUB)


