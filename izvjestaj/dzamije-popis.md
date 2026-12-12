# Džamije i mesdžidi općine Sanski Most: popis i usporedba s kartom

Datum: 2026-12-12. Alat: `generator/alati/popis_dzamija.py` (ponovljivo, sirovi podaci u ovoj mapi).

## Izvori

- OSM (Overpass, 2026-12-12): `amenity=place_of_worship` + `religion=muslim`, `building=mosque`, bogomolje bez vjere i imena s „džamij/mesdžid/musalla“ unutar okvira 44.55–44.95 N, 16.35–16.90 E (`osm_dzamije.json`, `osm_dodatno.json`).
- Granica općine: OSM relacija 2528261 „Općina Sanski Most“ (`granica_opcine.json`, oko 735 km², 44.63–44.865 N). Tačke su filtrirane tačka-u-poligonu.
- Google Maps pretrage „džamija“, „mesdžid“, „džamija Sanski Most“ (popis mjesta s koordinatama) i satelit za sporne tačke.
- Karta: `generator/blender/znamenitosti/dzamije.py`, `generator/opcina/dzamije_sela.py`, ostrva `opcina/kamengrad.py`, `opcina/majdan.py`, ručni model Hamza-begove iz Centar.blend, okviri u `public/mapa/objekti*.json`.

## Zaključak

- U općini je 34 OSM tačaka džamija/mesdžida: **33 je već na karti sa svojim modelom**, 1 je OSM greška (nema objekta), **nijedna ne fali**. Zato u generator nije dodana nijedna nova džamija.
- Još 29 OSM tačaka je izvan općine (Prijedor, Ključ, Bosanska Krupa i dr.), ne ulaze u popis.
- Džamije koje Google ima, a OSM nema: Demiševci i Kijevo; obje su već modelirane u `dzamije_sela.py`.
- Google „Džemat Kruhari-Jezernice“ (44.76049, 16.67565) vodi na stambenu zgradu u naselju Domet (satelit): džematska prostorija, ne džamija; ne modelira se.
- OSM „Musala“ w207772127 (44.76967, 16.63767): na satelitu je otvorena livada uz Blihu, bez zgrade; nije džamija, ne modelira se.
- OSM w1550136994 (44.71937, 16.66965): satelit pokazuje šumu i obalu Sane, nema objekta; i dalje `BEZ_OBJEKTA`.
- Navigacija: `objekti*.json` ima okvire samo za Hamza-begovu, džamiju bosanskih muhadžira i Fajtovce. Ostale džamije su na karti, ali nemaju svoj okvir; to je moguće dodati ako korisnik želi.

## Tabela: unutar općine

| OSM | Naziv | Lat, lon | Stanje | Gdje je na karti |
|---|---|---|---|---|
| w587657211 | (bez imena) | 44.662961, 16.774362 | ima | dzamije_sela: Donji Kamičak (2 m od OSM tačke) |
| w587635000 | Džamija Gornje Hrustovo | 44.665033, 16.71565 | ima | dzamije_sela: Gornje Hrustovo (8 m od OSM tačke) |
| w350148859 | (bez imena) | 44.672912, 16.746889 | ima | dzamije_sela: Vrhpolje (6 m od OSM tačke) |
| w418914189 | (bez imena) | 44.675577, 16.717793 | ima | dzamije_sela: Hrustovo (3 m od OSM tačke) |
| w346183794 | Tominska džamija | 44.70279, 16.73392 | ima | dzamije_sela: Tomina (6 m od OSM tačke) |
| w1550136994 | (bez imena) | 44.719371, 16.669654 | nema objekta | NEMA OBJEKTA: šuma na obali Sane, satelit 2026-12-12 (dzamije_sela.BEZ_OBJEKTA) |
| w1044500178 | (bez imena) | 44.728645, 16.69149 | ima | dzamije_sela: Čaplje (13 m od OSM tačke) |
| w686387624 | Mesdžid Sanski Most | 44.758048, 16.71003 | ima | dzamije_sela: Kruhari mesdžid (0 m od OSM tačke) |
| w346175347 | Džamija bosanskih muhadžira | 44.759411, 16.680294 | ima | džamija bosanskih muhadžira (znamenitosti/dzamije.py) |
| w346178044 | Hamza-begova džamija | 44.763825, 16.664862 | ima | Hamza-begova (ručni model iz Centar.blend) |
| w387996518 | Džamija | 44.766319, 16.647263 | ima | Podbriježje (znamenitosti/dzamije.py) |
| w614520946 | (bez imena) | 44.773497, 16.641834 | ima | Zdena (znamenitosti/dzamije.py) |
| w294800384 | Džamija | 44.778103, 16.676607 | ima | Šehovci (znamenitosti/dzamije.py) |
| w393586320 | (bez imena) | 44.781842, 16.481933 | ima | dzamije_sela: Gorice (7 m od OSM tačke) |
| w841406401 | (bez imena) | 44.782085, 16.609396 | ima | dzamije_sela: Husimovci (3 m od OSM tačke) |
| w393580740 | (bez imena) | 44.782699, 16.511814 | ima | dzamije_sela: Naprelje (8 m od OSM tačke) |
| w393586318 | (bez imena) | 44.784129, 16.458885 | ima | dzamije_sela: Skucani Vakuf desni (4 m od OSM tačke) |
| n519029537 | Fatihova Musalla | 44.785581, 16.571875 | ima | ostrvo Kamengrad (opcina/kamengrad.py, musalla) |
| w292142674 | Sultan Mehmed Fatihova Džamija | 44.786312, 16.574623 | ima | ostrvo Kamengrad (opcina/kamengrad.py, džamija sultana Mehmeda Fatiha) |
| w301906019 | Nova Džamija Donji Kamengrad | 44.789561, 16.56905 | ima | dzamije_sela: Donji Kamengrad (2 m od OSM tačke) |
| w393580870 | Džamija Generala Mehmeda Alagića | 44.789981, 16.513253 | ima | dzamije_sela: Fajtovci (1 m od OSM tačke) |
| w377053331 | (bez imena) | 44.790307, 16.468743 | ima | dzamije_sela: Skucani Vakuf lijevi (9 m od OSM tačke) |
| w591617030 | (bez imena) | 44.795112, 16.626095 | ima | dzamije_sela: Bartikovci (4 m od OSM tačke) |
| w291591158 | Džamija Došci | 44.800943, 16.538091 | ima | dzamije_sela: Došci (3 m od OSM tačke) |
| w245401682 | Trnavska džamija | 44.802549, 16.668353 | ima | dzamije_sela: Trnova (6 m od OSM tačke) |
| w447360980 | (bez imena) | 44.80698, 16.640009 | ima | dzamije_sela: Dževar (0 m od OSM tačke) |
| w291587132 | (bez imena) | 44.814336, 16.527325 | ima | dzamije_sela: Okreč (9 m od OSM tačke) |
| w591569126 | Džamijs Vrše | 44.814603, 16.551519 | ima | dzamije_sela: Vrše (3 m od OSM tačke) |
| w443736955 | (bez imena) | 44.814825, 16.491646 | ima | dzamije_sela: Lukavice (1 m od OSM tačke) |
| w443736945 | (bez imena) | 44.827184, 16.469908 | ima | dzamije_sela: Modra (19 m od OSM tačke) |
| w447353526 | Džamija Stari Majdan | 44.828492, 16.606085 | ima | ostrvo Stari Majdan (opcina/majdan.py, džamija s kupolom) |
| w443737312 | (bez imena) | 44.829157, 16.510665 | ima | dzamije_sela: Čirkići (2 m od OSM tačke) |
| w447355423 | Džamija Gornji Utriš | 44.832867, 16.606377 | ima | ostrvo Stari Majdan (opcina/majdan.py, Gornji Utriš) |
| w443738296 | (bez imena) | 44.844297, 16.459292 | ima | dzamije_sela: Zenkovići (0 m od OSM tačke) |

## Izvan općine (nije u popisu karte)

| OSM | Naziv | Lat, lon |
|---|---|---|
| w292290753 | Džamija Srednji Bišćani | 44.550319, 16.364242 |
| w587428313 | (bez imena) | 44.551222, 16.793357 |
| w590324234 | Gradska džamija | 44.554059, 16.368755 |
| w589566666 | (bez imena) | 44.558102, 16.736196 |
| w356944879 | (bez imena) | 44.562461, 16.791534 |
| w1268593498 | (bez imena) | 44.576144, 16.851783 |
| w647490897 | Džemat Ramići | 44.584507, 16.719801 |
| w587377489 | (bez imena) | 44.596471, 16.744993 |
| w514298886 | (bez imena) | 44.597157, 16.679098 |
| w295792921 | Sanička džamija | 44.619509, 16.648545 |
| w1388882813 | (bez imena) | 44.620498, 16.681949 |
| w599526454 | (bez imena) | 44.635912, 16.70588 |
| w513473481 | (bez imena) | 44.656454, 16.767294 |
| w1047677580 | (bez imena) | 44.86374, 16.693698 |
| w345713444 | (bez imena) | 44.881742, 16.43338 |
| w350563747 | (bez imena) | 44.914704, 16.872421 |
| w293355361 | (bez imena) | 44.918389, 16.666801 |
| w191458513 | (bez imena) | 44.919507, 16.863855 |
| w410568760 | (bez imena) | 44.924842, 16.818103 |
| w410568797 | (bez imena) | 44.924861, 16.818085 |
| w287097979 | (bez imena) | 44.92725, 16.441196 |
| w1418948796 | (bez imena) | 44.929018, 16.88974 |
| w192254613 | (bez imena) | 44.933208, 16.736695 |
| w192254614 | (bez imena) | 44.933213, 16.736851 |
| w192254617 | Džamija Ćela | 44.933213, 16.736843 |
| w292744847 | (bez imena) | 44.936046, 16.614142 |
| w295824256 | (bez imena) | 44.938452, 16.675536 |
| w331583591 | (bez imena) | 44.94046, 16.804692 |
| w285270431 | Džamija Čelopek | 44.949604, 16.461798 |
