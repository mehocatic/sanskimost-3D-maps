"""Noćni i zimski prikaz cijele općine: pregledna karta, detaljna ostrva, grad i oštri sloj.

python generator/opcina/varijante.py noc zima zima-noc
Scene se uzimaju iz KARTA_BUILD, a pločice idu u KARTA_IZLAZ (obje varijable moraju biti zadane),
gradska scena iz GRAD_BUILD ako je zadana, a gradske noćne pločice iz GRAD_IZLAZ. Može se prekinuti i pokrenuti ponovo: gotovo se preskače.
Kad je varijanta cijela, upisuje se u varijante.json i stranica je ponudi.
"""
import argparse, json, os, subprocess, sys, time
OVDJE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OVDJE, '..', 'faze'))
sys.path.insert(0, OVDJE)
from zajedno import konfig, izlaz, log
from slojevi import PRETAPANJE

BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
GEN = os.path.dirname(OVDJE)
AZ = konfig()['karta']['azimuti']
MAPA = os.environ['KARTA_IZLAZ']


def korak(env, naredba, dnevnik):
    with open(dnevnik, 'a', encoding='utf-8') as f:
        rc = subprocess.call(naredba, env=env, stdout=f, stderr=subprocess.STDOUT)
    if rc: raise RuntimeError('greška %d, vidi %s' % (rc, dnevnik))


def sloj(ime, v, env, dnevnik):
    """jedan okvir: render pločica, piramida i pretopljeni rub"""
    gotovo = izlaz('varijante', '%s-%s.gotovo' % (ime, v))
    if os.path.exists(gotovo): return
    env = dict(env, OKVIR=ime)
    if ime == 'grad' and os.environ.get('GRAD_BUILD'): env['KARTA_BUILD'] = os.environ['GRAD_BUILD']
    scena = os.path.join(env['KARTA_BUILD'], ime, 'scena.blend')
    # gradske noćne pločice već postoje (u glavnom folderu): treba samo pretopljeni rub, uz njih
    if ime == 'grad' and v == 'noc' and os.environ.get('GRAD_IZLAZ'): env['KARTA_IZLAZ'] = os.environ['GRAD_IZLAZ']
    if not (ime == 'grad' and v == 'noc'):
        korak(env, [BLENDER, '-b', scena, '--python-exit-code', '1', '--python', os.path.join(GEN, 'blender', 'plocice.py')], dnevnik)
        korak(env, [sys.executable, os.path.join(GEN, 'faze', 'dzi.py')], dnevnik)
    if ime in PRETAPANJE:
        korak(env, [sys.executable, os.path.join(OVDJE, 'rubovi.py'), ime], dnevnik)
    open(gotovo, 'w').close()


def cijela(v):
    imena = ['opcina-%s' % v] + ['%s-%s-rub' % (i, v) for i in PRETAPANJE] + ['ostro-%s' % v]
    # noćni gradski rub stoji uz gradske noćne pločice
    gdje = lambda i: os.environ.get('GRAD_IZLAZ', MAPA) if i == 'grad-noc-rub' else MAPA
    return all(os.path.exists(os.path.join(gdje(i), '%s-%d.dzi' % (i, a))) for i in imena for a in AZ)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('varijante', nargs='+', choices=['noc', 'zima', 'zima-noc'])
    ap.add_argument('--radnika', type=int, default=2)
    ap.add_argument('--bez-ostrog', action='store_true')
    arg = ap.parse_args()
    for v in arg.varijante:
        t0 = time.time(); log('=== varijanta', v)
        env = dict(os.environ, NOC='1' if 'noc' in v else '0', ZIMA='1' if 'zima' in v else '0')
        dnevnik = izlaz('varijante', v + '.txt')
        for ime in ['opcina'] + list(PRETAPANJE):   # redoslijed: pregled, grad, ostrva
            sloj(ime, v, env, dnevnik)
            log(v, ime, '| %.1f min' % ((time.time() - t0) / 60))
        if not arg.bez_ostrog:
            subprocess.check_call([sys.executable, os.path.join(OVDJE, 'ostro.py'), '--radnika', str(arg.radnika)], env=env)
        if cijela(v) and not arg.bez_ostrog:
            put = os.path.join(MAPA, 'varijante.json')
            sve = set(json.load(open(put))) if os.path.exists(put) else set()
            with open(put, 'w') as f: json.dump(sorted(sve | {v}), f)
            log('upisana varijanta', v)


if __name__ == '__main__':
    main()
