# Faza znamenitosti (generator): Bulevar 7. korpusa kod CAT pumpe, istočno od kružnog toka. Po Apple
# satelitu, Google Street Viewu (kol 2024, hotel tada u izgradnji) i fotografijama hotela iz 2025:
# - Vita Nova (OSM w1082193889): bijela zgrada sa zaobljenim zapadnim krajem, 4 etaže + peta na
#   zapadnom dijelu, bijeli pojasevi balkona oko svake etaže, plavo staklo na istoku, tirkizno
#   stubište na sjeveru, nadstrešnica na stubovima nad istočnom terasom; ispred popločan parking s
#   ostrvima, grmljem i FIS tablom
# - Hotel CAT Deluxe (nema ga u OSM-u, tlocrt po satelitu i korisniku): prizemlje tamnosivo sa
#   staklenim izlogom, tri etaže smeđih panela s ukrasnim perforiranim kapcima i zlatnim LED
#   trakama, uvučena gornja etaža pod bijelim okvirom, bijeli zapadni zid s logom, tamna kula
#   stubišta s vanjskim čeličnim stepenicama; ispred kocka, zakrivljena travnata ostrva s ivičnjakom
#   i svjetiljke s okruglim tanjirom
# - CAT praona (w1082193886): nadstrešnica s plavo-bijelim vijencem i natpisom, 4 boksa s tamnim
#   pregradama, kabina u sredini, usisivači; radionica (w1082193885) tamnosiva sa staklom, ravnim
#   prepustom krova, plavom LED linijom i garažnim vratima; dvorište od kocke, travnata traka uz cestu
import bpy, os, sys, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dijelovi import *
from zajedno import log

col = kolekcija('CAT Deluxe, Vita Nova i praona')
rnd = random.Random(405)
m = kit.Mreza('CAT Deluxe i Vita Nova')
imena = []
led = kit.Mreza('CAT LED zlatna'); led_p = kit.Mreza('CAT LED plava'); tanjiri = kit.Mreza('CAT svjetiljke tanjiri')


m.objekat(col, kit.mat_atribut('CAT Deluxe · boje', 0.8))
led.objekat(col, kit.mat_boja('Natpis CAT LED zlatna', ZLATO, 0.4, emit=0.6))
led_p.objekat(col, kit.mat_boja('Natpis CAT LED plava', PLAVA, 0.4, emit=0.4))
tanjiri.objekat(col, kit.mat_boja('Rasvjeta · tanjir CAT', (0.95, 0.93, 0.86), 0.3, 0, 0.6))
log('CAT Deluxe, Vita Nova i praona:', ', '.join(imena))
