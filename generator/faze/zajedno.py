"""Zajedničke stvari za faze generatora: konfiguracija, putanje, koordinate."""
import json, math, os, sys

KORIJEN = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
KONFIG = os.path.join(KORIJEN, 'generator', 'config', 'sanski-most.json')
R_ZEMLJE = 6371008.8


def konfig():
    with open(KONFIG, encoding='utf-8') as f:
        k = json.load(f)
    # KARTA_IZLAZ: pločice idu u drugi folder (npr. pločice cijele općine izvan repozitorija)
    if os.environ.get('KARTA_IZLAZ'): k['karta']['izlaz'] = os.environ['KARTA_IZLAZ']
    return k


def varijanta():
    """'' (dan), 'noc', 'zima' ili 'zima-noc', iz varijabli okruženja NOC=1 i ZIMA=1"""
    return '-'.join(n for n, v in (('zima', 'ZIMA'), ('noc', 'NOC')) if os.environ.get(v) == '1')


def uz_varijantu(ime):
    v = varijanta()
    return ime + '-' + v if v else ime


def okvir(k=None, ime=None):
    k = k or konfig()
    ime = ime or os.environ.get('OKVIR') or k['aktivni_okvir']
    o = dict(k['okviri'][ime]); o['ime'] = ime
    return o


def izlaz(ime_okvira, *dijelovi):
    # KARTA_BUILD: scene i međurezultati iz drugog radnog foldera
    p = os.path.join(os.environ.get('KARTA_BUILD') or os.path.join(KORIJEN, 'generator', 'build'), ime_okvira, *dijelovi)
    os.makedirs(os.path.dirname(p) if os.path.splitext(p)[1] else p, exist_ok=True)
    return p


def putanja(rel):
    return os.path.join(KORIJEN, rel)


def u_lokalno(k, lat, lon):
    """lat/lon -> lokalno (x istok, z jug), ista projekcija kao city.json."""
    la0 = math.radians(k['sidro']['lat']); lo0 = math.radians(k['sidro']['lon'])
    x = (math.radians(lon) - lo0) * math.cos(la0) * R_ZEMLJE
    z = -(math.radians(lat) - la0) * R_ZEMLJE
    return x, z


def citaj(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def pisi(p, d):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))


def log(*a):
    print('[%s]' % os.path.basename(sys.argv[0]).replace('.py', ''), *a, flush=True)

def osa_plitkog_potoka(pod, cfg):
    """tačke (x, z) plitkog potoka u zadanom rasponu x; uz cestu je paralelan s njom (sjeverno)"""
    w = next(w for w in pod['waterways'] if w['id'] == cfg['potok'])
    od, do = cfg['x']
    osa = [list(p[:2]) for p in w['points'] if od <= p[0] <= do]
    uz = cfg.get('uz_cestu')
    if uz:
        r = next(r for r in pod['roads'] if r['id'] == uz['cesta'])
        a, b = uz['x']
        c = sorted((p[:2] for p in r['points']), key=lambda p: p[0])
        def z_ceste(x):
            for p, q in zip(c, c[1:]):
                if p[0] <= x <= q[0]: return p[1] + (q[1] - p[1]) * (x - p[0]) / max(1e-6, q[0] - p[0])
            return c[-1][1]
        n = int((b - a) / 6.0) + 1
        uzduz = [[a + (b - a) * i / n, z_ceste(a + (b - a) * i / n) - uz['razmak']] for i in range(n + 1)]
        osa = [p for p in osa if p[0] < a - 6] + uzduz + [p for p in osa if p[0] > b + 6]
    return osa
