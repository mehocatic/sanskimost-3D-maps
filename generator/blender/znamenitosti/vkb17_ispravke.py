# Faza znamenitosti (generator): ispravke naselja 17. VKB po Apple/Google satelitu (2026) i Street Viewu (8/2024).
# Dopunjuje front_blokovi i vkb17_mansarde: gdje je u stvarnosti pijesak i šljunak (dvorišta, prilazi garažama, kolski putevi
# bez asfalta), a gdje asfalt; plavi šupa kraj garaža i garažni red sjeverno od kuća s mansardom.
# Sve se čita iz konfiguracije "vkb17_ispravke": pijesak [x0, z0, x1, z1], pijesak_ceste [OSM id puta], garaze, supe_plave.
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['vkb17_ispravke']
_stara = D.collections.get('17. VKB · ispravke')            # ponovno pokretanje na istoj sceni (pregled)
if _stara:
    for _o in list(_stara.objects): D.objects.remove(_o, do_unlink=True)
    D.collections.remove(_stara)
col = kolekcija('17. VKB · ispravke')
m = kit.Mreza('17. VKB · ispravke')
PIJESAK = boja(K.get('boja_pijeska', '#b9ab8d'))


def pravougaonik(x0, z0_, x1, z1_): return smjer_ccw([B((x0, z0_)), B((x1, z0_)), B((x1, z1_)), B((x0, z1_))])


# --- pijesak i šljunak: dvorišta, prilazi garažama --------------------------------------------------------
for x0, z0_, x1, z1_ in K['pijesak']:
    ploha_po_terenu(m, pravougaonik(x0, z0_, x1, z1_), lambda t: zt(t.x, t.y) + 0.052, PIJESAK, 2.2)

# --- servisni putevi koje OSM crta kao ceste, a na satelitu su neasfaltirani: pijesak preko asfalta ---------
ceste = {r['id']: r for r in citaj(izlaz(o['ime'], 'podaci.json'))['roads']}
asfalt_ = [([B(p) for p in r['points']], r.get('width', 3.6) / 2) for rid, r in ceste.items()
           if rid not in K['pijesak_ceste'] and r['kind'] not in ('footway', 'path', 'track', 'steps', 'cycleway') and not r.get('bridge')]
def u_asfaltu(t):
    """tačka leži na asfaltnoj cesti (pijesak se ne smije crtati preko nje: inače se cesta vidi kao prekinuta)"""
    for P_, hw in asfalt_:
        for a_, b_ in zip(P_[:-1], P_[1:]):
            ab = b_ - a_; l2 = ab.length_squared
            if l2 < 1e-9: continue
            sp = max(0.0, min(1.0, (t - a_).dot(ab) / l2))
            if (a_ + ab * sp - t).length < hw + 0.1: return True
    return False
for rid in K['pijesak_ceste']:
    r = ceste.get(rid)
    if not r: log('ispravke: nema puta', rid); continue
    pts = [B(p) for p in r['points']]; w = r.get('width', 3.6) / 2 + 0.3
    for a, b in zip(pts[:-1], pts[1:]):
        if (b - a).length < 0.05: continue
        d = (b - a).normalized(); n = Vector((-d.y, d.x)) * w
        koraka = max(1, int(math.ceil((b - a).length / 0.5)))
        for q in range(koraka):                                  # kratki komadi; komadi na asfaltu se izostavljaju
            a1 = a + (b - a) * (q / koraka); b1 = a + (b - a) * ((q + 1) / koraka)
            if u_asfaltu((a1 + b1) / 2): continue
            ploha_po_terenu(m, smjer_ccw([a1 - n, b1 - n, b1 + n, a1 + n]), lambda t: zt(t.x, t.y) + 0.078, PIJESAK, 2.0)

# --- garaže: nizovi s vratima (ploče, krov od lima), po satelitu ------------------------------------------
def garaza_red(x, z, sir, dub, boje_zida, boje_krova, vrata_boje, ugao=0.0):
    c = B((x, z)); z0 = min(zt(c.x + dx, c.y + dy) for dx in (-sir / 2, sir / 2) for dy in (-dub / 2, dub / 2))
    ocisti_zelenilo(lambda t: abs(t.x - c.x) < sir / 2 + 0.8 and abs(t.y - c.y) < dub / 2 + 0.8)
    uzduz = sir >= dub; duz = max(sir, dub); ud = min(sir, dub)
    br = max(1, round(duz / 3.1)); korak = duz / br
    osa = Vector((1, 0)) if uzduz else Vector((0, 1))
    if ugao: _a = math.radians(ugao); osa = Vector((osa.x * math.cos(_a) + osa.y * math.sin(_a), -osa.x * math.sin(_a) + osa.y * math.cos(_a)))   # niz zakošen kao ulica
    pop = Vector((-osa.y, osa.x)); ang = math.atan2(osa.y, osa.x)
    for j in range(br):
        q = c + osa * (-duz / 2 + korak * (j + 0.5)); h = 2.35 + ((j * 7) % 3) * 0.08
        m.kutija(q.x, q.y, z0 - 0.3, korak - 0.06, ud, h + 0.3, ang, boja(boje_zida[(j * 5 + 1) % len(boje_zida)]))
        m.kutija(q.x, q.y, z0 + h, korak - 0.02, ud + 0.4, 0.12, ang, boja(boje_krova[(j * 3) % len(boje_krova)]))
        for t in (-0.3, 0.0, 0.3):
            r = q + osa * (t * korak); m.kutija(r.x, r.y, z0 + h + 0.12, 0.08, ud + 0.4, 0.05, ang, boja('#a9adb0'))
        for s in (-1, 1):
            r = q + pop * (s * (ud / 2 + 0.02))
            m.kutija(r.x, r.y, z0, korak - 0.6, 0.05, 2.0, ang, boja(vrata_boje[(j + s) % len(vrata_boje)]))

for x, z, sir, dub, zidovi, krovovi, vrata, *_u in K['garaze']:
    garaza_red(x, z, sir, dub, zidovi, krovovi, vrata, *_u)

# --- plava šupa (kiosk) kraj garaža -----------------------------------------------------------------------
for x, z, sir, dub in K['supe_plave']:
    c = B((x, z)); z0 = zt(c.x, c.y)
    m.kutija(c.x, c.y, z0 - 0.2, sir, dub, 2.6, 0.0, boja('#a9a79f'))
    m.kutija(c.x, c.y, z0 + 2.4, sir + 0.4, dub + 0.4, 0.14, 0.0, boja('#2f78a6'))

m.objekat(col, kit.mat_atribut('17. VKB · ispravke', 0.9))
log('17. VKB ispravke: pijesak %d ploha, %d puteva, %d garažnih redova' % (len(K['pijesak']), len(K['pijesak_ceste']), len(K['garaze'])))
