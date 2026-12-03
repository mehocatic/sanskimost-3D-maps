"""Pokreće faze generatora redom (ili samo navedene).

python generator/run.py                 # sve: centar podaci teren okolina provjera scena znamenitosti testovi render plocice dzi
python generator/run.py scena render    # samo te faze
OKVIR=proba-trg-ljiljana python generator/run.py
Blender se traži u BLENDER (varijabla okruženja) ili na uobičajenoj putanji.
"""
import os, subprocess, sys, time

KOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
sys.path.insert(0, os.path.join(KOR, 'generator', 'faze'))
from zajedno import okvir, izlaz

FAZE = ['centar', 'podaci', 'teren', 'okolina', 'provjera', 'scena', 'znamenitosti', 'testovi', 'render', 'plocice', 'dzi']
def pokreni(faza):
    if faza in ('podaci', 'teren', 'okolina', 'provjera', 'dzi'):
        cmd = [sys.executable, os.path.join(KOR, 'generator', 'faze', faza + '.py')]
    elif faza == 'centar':   # jednom: stari teren i popis znamenitosti iz Centar.blend (preskače se ako postoji)
        if os.path.exists(izlaz(okvir()['ime'], 'centar_teren.npz')) and '--centar' not in sys.argv:
            print('==> centar (već izvezeno)'); return
        cmd = [BLENDER, '-b', os.path.join(KOR, 'blender', 'Centar.blend'), '--python-exit-code', '1', '--python', os.path.join(KOR, 'generator', 'blender', 'izvoz_centra.py')]
    elif faza == 'scena':
        cmd = [BLENDER, '-b', '--python-exit-code', '1', '--python', os.path.join(KOR, 'generator', 'blender', 'scena.py')]
    else:
        scena = izlaz(okvir()['ime'], 'scena.blend')
        skripta = {'testovi': 'provjere.py', 'render': 'render.py', 'znamenitosti': 'znamenitosti.py', 'plocice': 'plocice.py'}[faza]
        cmd = [BLENDER, '-b', scena, '--python-exit-code', '1', '--python', os.path.join(KOR, 'generator', 'blender', skripta)]
    t = time.time(); print('==>', faza, flush=True)
    r = subprocess.run(cmd, cwd=KOR, capture_output=True, text=True, encoding='utf-8', errors='replace')
    for l in (r.stdout + r.stderr).splitlines():
        if l.startswith('[') or l.startswith('nema') or 'Error' in l or 'Traceback' in l or 'File "' in l or 'GREŠKA' in l: print('   ', l)
    if r.returncode:
        print('!! faza', faza, 'nije prošla (kod %d)' % r.returncode); sys.exit(r.returncode)
    print('   gotovo za %.1f s' % (time.time() - t))

for f in ([a for a in sys.argv[1:] if not a.startswith('--')] or FAZE):
    if f not in FAZE: sys.exit('nepoznata faza: %s (moguće: %s)' % (f, ' '.join(FAZE)))
    pokreni(f)
