"""Obrisi modela za zlatni okvir: konveksni omotač tlocrta pojedinih objekata iz Blender scena.

python generator/alati/okviri_obrisi.py <mapa s omotačima>
Ulaz: mapa s grad.json i <ostrvo>.json, koje u Blenderu pravi izvlačenje omotača (po objektu: tlocrt 'h', tlo 'z0', vrh 'z1').
Izlaz: generator/alati/okviri_obrisi.json, ključ -> {"p": [[x, y], ...], "z": tlo, "v": vrh}; čita ga okviri_dodatni.py.
Ključ se spaja iz svih odabranih objekata (spoji=True) ili je jedan po objektu (ključ.0, ključ.1 ...).
"""
import json, os, re, sys

IZLAZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'okviri_obrisi.json')
NE = r'tanjir|asfalt|trava|LED|svjetilj|stabl|Prilazi|Stela|citylight|jarbol|zastava|kleka'

# ključ: (scena, kolekcija, uključi, isključi, spoji)
SPEC = {
    'seja': ('grad', 'Trgovina SEJA', r'^Trgovina SEJA$', None, True),
    'tehnomobil': ('grad', 'Tehnomobil', r'^Tehnomobil$', None, True),
    'westal': ('grad', 'Westal', r'^Westal$', None, True),
    'milksan': ('grad', 'Milk-San', r'^Milk-San$', None, True),
    'sup': ('grad', 'ŠUP', r'^ŠUP$', None, True),
    'remus': ('grad', 'REMUS', r'^REMUS$', None, True),
    'cat': ('grad', 'CAT Deluxe, Vita Nova i praona', r'^CAT Deluxe i Vita Nova$', None, True),
    'sparkasse': ('grad', 'Sparkasse i BBI', None, None, True),
    'hifa': ('grad', 'HIFA Petrol', None, None, False),
    'pumpa-ina': ('grad', 'Pumpe', r'^Pumpa · INA$', None, True),
    'pumpa-ep': ('grad', 'Pumpe', r'^Pumpa · EP$', None, True),
    'pumpa-prodist': ('grad', 'Pumpe', r'^Pumpa · Prodist$', None, True),
    'pumpa-cavkunovic': ('grad', 'Pumpe', r'^Pumpa · Čavkunović$', None, True),
    'pumpa-cat': ('grad', 'Pumpe', r'^Pumpa · CAT$', None, True),
    'stadion': ('grad', 'Stadion Podgrmeč', None, None, True),
    'partizan': ('grad', 'Igralište Partizan', None, None, True),
    'kort': ('grad', 'KORT', None, None, True),
    'olimpija': ('grad', 'Bazeni Olimpija', r'^Bazeni Olimpija$', None, True),
    'hipodrom': ('grad', 'Hipodrom i Bazeni Sanski Most', r'trava', None, True),
    'masinski': ('grad', 'Mašinski most', r'railway', None, True),
    'karica': ('grad', 'Karića most', r'ploča', None, True),
    'capljanski': ('grad', 'Čapljanski most', r'ploča', None, True),
    'pijaca': ('grad', 'Pijaca · natkrivena tržnica', r'^(Pod tržnice|Kuća uz pijacu)$', None, False),
    'stara-pijaca': ('grad', r'^Stara pijaca', r'^Mesh_(1261|1266|1271|1278)$', None, False),
    'trg': ('grad', 'Trg Ljiljana · kružni tok', r'trava ostrva', None, True),
    # ostrva
    'blihe': ('blihe', 'Litica', None, None, True),
    'sanice': ('slapovi-sanice', 'Sedra', None, None, True),
    'oko': ('bobijasko-oko', 'Litica', None, None, True),
    'dabarska': ('dabarska', 'Litica', None, None, True),
    'hrustovacka': ('hrustovacka', 'Litica', None, None, True),
    'kerkezova': ('kerkezova', 'Litica', None, None, True),
    'dvogrla': ('dvogrla', 'Litica', None, None, True),
    'celic': ('celic', 'Litica', None, None, True),
    'japra': ('japra-izvor', r'^(Litica|Voda)$', None, None, True),
    'stari-grad': ('kamengrad', 'Kamengrad', r'^Stari grad$', None, True),
    'musalla': ('kamengrad', 'Kamengrad', r'^Musalla$', None, True),
    'skola-kamengrad': ('kamengrad', 'Škola Skender Kulenović', None, None, True),
    'zvecarka': ('jama-zvecarka', 'Spomen', None, None, True),
    'mezarje': ('vrhpolje-mezarje', 'Mezarje', None, None, True),
    'skola-vrhpolje': ('vrhpolje-mezarje', 'Škola Vrhpolje', None, None, True),
}


def hull(P):
    P = sorted(set(map(tuple, P)))
    if len(P) < 3: return P
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def main(mapa):
    dump = {}
    izlaz = {}
    for kljuc, (scena, kol, uklj, isklj, spoji) in SPEC.items():
        dump.setdefault(scena, json.load(open(os.path.join(mapa, scena + '.json'), encoding='utf-8')))
        objekti = [(n, o) for k, d in dump[scena].items() if re.search(kol, k) for n, o in d.items()
                   if (not uklj or re.search(uklj, n)) and (uklj or not re.search(NE, n))]
        if not objekti: raise SystemExit(f'nema objekata za {kljuc}')
        if spoji:
            tacke = [p for _, o in objekti for p in o['h']]
            izlaz[kljuc] = {'p': hull(tacke), 'z': min(o['z0'] for _, o in objekti), 'v': max(o['z1'] for _, o in objekti)}
        else:
            for i, (n, o) in enumerate(objekti):
                izlaz[f'{kljuc}.{i}'] = {'p': o['h'], 'z': o['z0'], 'v': o['z1']}
    json.dump(izlaz, open(IZLAZ, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(izlaz), 'obrisa ->', IZLAZ)


if __name__ == '__main__':
    main(sys.argv[1])
