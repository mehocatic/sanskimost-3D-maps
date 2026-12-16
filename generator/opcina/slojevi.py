"""Položaj slojeva i oznaka na preglednoj karti, za svaki ugao pogleda.

python generator/opcina/slojevi.py
Svi slojevi imaju istu ortografsku kameru, pa je položaj detaljne slike na preglednoj čist pomak i razmjera.
Rubove detaljnih slojeva pretapa rubovi.py, pa se ne vidi ni ivica makete ni oštar prelaz.
Izlaz: public/mapa/slojevi.json
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'faze'))
from zajedno import konfig, okvir, izlaz, citaj, pisi, putanja, u_lokalno, log

k = konfig(); ZR = k['z_ref']
MAPA = putanja(k['karta']['izlaz'])
# okvir: (uvlačenje ruba, širina pretapanja) u metrima; pločice s pretopljenim rubom pravi rubovi.py
PRETAPANJE = {'grad': (20.0, 110.0), 'blihe': (10.0, 70.0), 'bobijasko-oko': (10.0, 50.0), 'korcanica': (10.0, 60.0), 'kamengrad': (10.0, 60.0), 'stadion-rudara': (10.0, 50.0), 'dabarska': (10.0, 50.0), 'hrustovacka': (10.0, 45.0), 'stari-majdan': (10.0, 60.0)}
PRETAPANJE.update({'mostisce': (10.0, 60.0), 'slapovi-sanice': (10.0, 50.0), 'mulez': (10.0, 60.0)})
PRETAPANJE.update({'jama-zvecarka': (10.0, 45.0), 'hrastova-glavica': (10.0, 45.0)})
PRETAPANJE.update({ime: (10.0, 45.0) for ime in ('kerkezova', 'dvogrla', 'celic', 'japra-izvor', 'usorci', 'pancic', 'hrustovo', 'hrustovo-sport', 'vrhpolje', 'vrhpolje-most', 'vrhpolje-mezarje')})
PRETAPANJE['kop-majdan'] = (10.0, 60.0)
PRETAPANJE['izletiste-vrse'] = (10.0, 45.0)
PRETAPANJE['deponija'] = (10.0, 60.0)
PRETAPANJE['fajtovci-lager'] = (10.0, 60.0)
# Uzak prelaz: široka pretapanja miješala su dva različita rendera (duhovi stabala, kuća i puteva), pa je rub ostrva sada skoro oštar
for _ime in PRETAPANJE:
    PRETAPANJE[_ime] = (20.0, 16.0) if _ime == 'grad' else (8.0, 5.0)
# Kod Slapova Sanice uski rub naglo odsiječe sjenu padine preko šume.
PRETAPANJE['slapovi-sanice'] = (8.0, 20.0)
SLOJEVI = list(PRETAPANJE)
MJESTA = [('grad', 'Sanski Most', 44.76559, 16.66702, 225), ('blihe', 'Vodopad Blihe', 44.78899, 16.52476, 135),
          ('kamengrad', 'Kamengrad i musala', 44.78558, 16.57185, 225), ('stari-majdan', 'Stari Majdan', 44.82787, 16.60498, 135),
          ('dabarska', 'Dabarska pećina', 44.71006, 16.63842, 135), ('hrustovacka', 'Hrustovačka pećina', 44.67267, 16.70065, 315),
          ('bobijasko-oko', 'Bobijaško oko', 44.70157, 16.46336, 315), ('korcanica', 'Korčanica', 44.68727, 16.43762, 45),
          ('stadion-rudara', 'Stadion Rudara', 44.78486, 16.59530, 45)]
MJESTA += [('mostisce', 'Vodopad Mostišće', 44.66091, 16.72746, 45), ('slapovi-sanice', 'Slapovi Sanice', 44.67985, 16.73451, 315),
           ('mulez', 'Mulež', 44.64310, 16.81300, 225), ('kljevacko-vrelo', 'Kljevačko vrelo', 44.67484, 16.69988, 315)]
MJESTA += [('tvrdjava-kamengrad', 'Stari grad Kamengrad', 44.77925, 16.56310, 135), ('jama-zvecarka', 'Jama Zvečarka', 44.77702, 16.34923, 225),
           ('hrastova-glavica', 'Hrastova glavica', 44.84446, 16.48521, 45)]
MJESTA += [('kerkezova', 'Kerkezova pećina', 44.74844, 16.40885, 45), ('dvogrla', 'Pećina Dvogrla', 44.64999, 16.59853, 135),
           ('celic', 'Čelić pećina', 44.66088, 16.59271, 225), ('japra-izvor', 'Izvor Japre', 44.77738, 16.40246, 225),
           ('kop-majdan', 'Kop kod Starog Majdana', 44.84440, 16.59610, 225), ('deponija', 'Deponija', 44.75042, 16.64966, 135), ('usorci', 'Škola Usorci', 44.85347, 16.70585, 135),
           ('pancic', 'Škola „Josif Pančić“', 44.69168, 16.82365, 315), ('hrustovo', 'Spomen-obilježje u Hrustovu', 44.67437, 16.71791, 225),
           ('vrhpolje', 'Spomenik u Vrhpolju', 44.66958, 16.74835, 225), ('vrhpolje-most', 'Spomenik na mostu u Vrhpolju', 44.68992, 16.73700, 225),
           ('vrhpolje-mezarje', 'Šehidsko mezarje Vrhpolje', 44.68545, 16.73365, 45)]
MJESTA += [('izletiste-vrse', 'Izletište Vrše', 44.80947, 16.56641, 225), ('hrustovo-sport', 'Sportski centar Hrustovo', 44.67310, 16.71818, 225)]
MJESTA += [('fajtovci-lager', 'Lager i jezera u Fajtovcima', 44.786507, 16.493303, 225)]
MJESTA += [('skola-vrhpolje', 'Škola „Vrhpolje“', 44.68522, 16.73578, 225), ('skola-kamengrad', 'Škola „Skender Kulenović“', 44.78712, 16.57500, 45)]
NA_DRUGOM = {'kljevacko-vrelo', 'tvrdjava-kamengrad', 'skola-vrhpolje', 'skola-kamengrad'}   # detaljno prikazano na tuđem sloju (ostrva Hrustovačke pećine, Kamengrada i mezarja u Vrhpolju)


def teren(ime):
    t = np.load(izlaz(ime, 'teren.npz'))
    return t['H'].astype(float), float(t['x0']), float(t['z0']), float(t['korak'])


def visina(t, x, z):
    H, x0, z0, s = t
    i = int(np.clip(round((z - z0) / s), 0, H.shape[0] - 1)); j = int(np.clip(round((x - x0) / s), 0, H.shape[1] - 1))
    return float(H[i, j])


def na_sliku(p, x, z, h):
    r = np.array((x, -z, h - ZR)) - np.array(p['centar'])
    return ((float(r @ np.array(p['desno'])) - p['u0']) / p['m_po_pikselu'], (p['v1'] - float(r @ np.array(p['gore']))) / p['m_po_pikselu'])


def ugao_slike(p):
    """tačka scene koja pada u gornji lijevi piksel slike"""
    return np.array(p['centar']) + np.array(p['desno']) * p['u0'] + np.array(p['gore']) * p['v1']


def ostri_sloj(p):
    """oštri sloj cijele općine (ostro.py): isti položaj kao ostali, uz popis postojećih pločica"""
    put = os.path.join(MAPA, 'ostro.json')
    if not os.path.exists(put): return None
    q = next(a for a in citaj(put)['pogledi'] if a['azimut'] == p['azimut'])
    d = ugao_slike(q) - np.array(p['centar'])
    razmjera = q['m_po_pikselu'] / p['m_po_pikselu']
    return {'id': 'ostro', 'popis': 'ostro-%d.json' % q['azimut'], 'dzi': 'ostro-%d.dzi' % q['azimut'],
            'x': (float(d @ np.array(p['desno'])) - p['u0']) / p['m_po_pikselu'], 'y': (p['v1'] - float(d @ np.array(p['gore']))) / p['m_po_pikselu'],
            'sirina': q['sirina'] * razmjera, 'visina': q['visina'] * razmjera}


def main():
    pregled = citaj(os.path.join(MAPA, 'opcina.json'))
    tp = teren('opcina')
    mjesta = []
    for ime, naziv, lat, lon, az in MJESTA:
        x, z = u_lokalno(k, lat, lon)
        h = 395.0 if ime == 'blihe' else visina(tp, x, z)
        mjesta.append({'id': ime, 'naziv': naziv, 'ugao': az, 'detaljno': ime in SLOJEVI or ime in NA_DRUGOM,'x': x, 'z': z, 'h': h})
    pogledi = []
    for p in pregled['pogledi']:
        slojevi = []
        for ime in SLOJEVI:
            karta = citaj(os.path.join(MAPA, ime + '.json'))
            q = next(a for a in karta['pogledi'] if a['azimut'] == p['azimut'])
            d = ugao_slike(q) - np.array(p['centar'])
            x_px = (float(d @ np.array(p['desno'])) - p['u0']) / p['m_po_pikselu']
            y_px = (p['v1'] - float(d @ np.array(p['gore']))) / p['m_po_pikselu']
            sirina = q['sirina'] * q['m_po_pikselu'] / p['m_po_pikselu']
            s = {'id': ime, 'dzi': '%s-rub-%d.dzi' % (ime, q['azimut']), 'x': x_px, 'y': y_px, 'sirina': sirina, 'visina': sirina * q['visina'] / q['sirina']}
            slojevi.append(s)
        ostro = ostri_sloj(p)
        if ostro: slojevi.insert(0, ostro)       # ispod grada i ostrva
        oznake = {m['id']: [round(v, 1) for v in na_sliku(p, m['x'], m['z'], m['h'])] for m in mjesta}
        pogledi.append({'azimut': p['azimut'], 'dzi': p['dzi'], 'sirina': p['sirina'], 'visina': p['visina'],
                        'm_po_pikselu': p['m_po_pikselu'], 'slojevi': slojevi, 'oznake': oznake})
    pisi(os.path.join(MAPA, 'slojevi.json'), {'mjesta': [dict({n: m[n] for n in ('id', 'naziv', 'ugao', 'detaljno')}, tlo=round(m['h'] - ZR, 1)) for m in mjesta],
                                              'pogledi': pogledi, 'atribucija': pregled['atribucija'] + '; ESA WorldCover 2021'})
    log('slojevi', [s['id'] for s in pogledi[0]['slojevi']], '| mjesta', len(mjesta))


if __name__ == '__main__':
    main()
