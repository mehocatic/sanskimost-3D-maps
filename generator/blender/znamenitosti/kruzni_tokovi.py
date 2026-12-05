# Faza znamenitosti (generator): svi kružni tokovi u gradu, po Google satelitu. Preko generičkih traka
# (isprekidane linije kroz krug, trotoari i svjetiljke na kolovozu) crta se čist kolovoz u jednom komadu,
# ostrvo s prelaznim pojasom, trokutasta ostrva na svakom ulazu/izlazu (izdignuta ili iscrtana),
# pješački prelazi, linije za propuštanje, trotoar oko kruga i svjetiljke uz vanjski rub.
# Krak = par jednosmjernih OSM krakova (konfiguracija kruzni_tokovi.popis).
import bpy, bmesh, os, sys, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

K = k['kruzni_tokovi']; col = kolekcija('Kružni tokovi')
ceste = {c['id']: c for c in citaj(izlaz(o['ime'], 'ceste.json'))}
ASFALT = kit.boja('asfalt'); LINIJA = kit.boja('oznaka'); TROTOAR = kit.boja('trotoar')
IVIC = boja('#d8d6cd'); KOCKA = boja('#a89d8f'); TRAVA = boja('#6f9a4a'); GRM = boja('#3f6b2f')
CVIJET = boja('#c8564c'); ZUTO = boja('#e0b23c'); KAMEN = boja('#b9b4a9')
m = kit.Mreza('Kružni tokovi · plohe')

