# Generator: karta Sanskog Mosta iz podataka

Scena se svaki put gradi iznova iz podataka, bez ručnog krpljenja `.blend` fajla
(po uzoru na [vodič za Rim](https://gizmo-labs.com/guides/claude-code-blender-city/)).

```sh
python generator/run.py                  # sve faze
python generator/run.py scena render     # samo neke
```

Blender se traži u varijabli `BLENDER` ili na `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
Izlazi su u `generator/build/<okvir>/` (nisu u gitu, uvijek se mogu ponovo izgraditi).

## Faze

| Faza | Skripta | Šta radi | Izlaz |
|---|---|---|---|
| centar | `blender/izvoz_centra.py` | jednom: stari teren i popis ručnih znamenitosti iz `blender/Centar.blend` (ponovo: `--centar`) | `centar_teren.npz`, `centar_znamenitosti.json` |
| podaci | `faze/podaci.py` | OSM slojevi koji dodiruju okvir | `podaci.json` |
| teren | `faze/teren.py` | golo tlo iz DEM-a, ispravke iz Street Viewa, rijeka, poravnanje ispod cesta | `teren.npz`, `ceste.json` |
| okolina | `faze/okolina.py` | stabla (krošnje sa Sentinel-2 snimka + parkovi) i rasvjeta | `okolina.json` |
| provjera | `faze/provjera.py` | kontrolna mapa prije Blendera | `provjera.png` |
| scena | `blender/scena.py` | teren, voda, ceste, most, zgrade, instance, svjetlo, kamere | `scena.blend` |
| znamenitosti | `blender/znamenitosti.py` | ručno modelirana mjesta iz `blender/znamenitosti/` (redoslijed u konfiguraciji) | `scena.blend` |
| testovi | `blender/provjere.py` | krovovi gore, stabla ne u zgradama/vodi, zidovi na tlu, kopno iznad vode | izlazni kod |
| render | `blender/render.py` | probni renderi sa imenovanih kamera | `renderi/*.png` |
| plocice | `blender/plocice.py` | izometrijska karta (ortografska kamera iz `karta`), 4 ugla pogleda, pločice od 1024 px bez šavova; sunce se okreće s kamerom | `plocice/a<azimut>/*.png`, `projekcija.json` |
| dzi | `faze/dzi.py` | spajanje i Deep Zoom piramida (webp) po uglu + projekcije | `public/mapa/<okvir>-<azimut>.dzi`, `_files/`, `<okvir>.json` |

## Stranica /mapa

`mapa/index.html` + `src/mapa/` (OpenSeadragon 5.0.1): samo karta preko cijelog ekrana, bez bočne liste i oznaka. Povlačenje, zum,
okretanje u 4 pogleda (desni klik ili Ctrl i povlačenje, dva prsta na dodir, dugmad, Q/E). Najveće uvećanje je `karta.zum_m_po_pikselu` (metara po pikselu ekrana).
Čita `public/mapa/<okvir>.json` i DZI po uglu.
Lokalno: `npm run dev -- --port 5174`, pa `http://localhost:5174/mapa/`. Drugi okvir: `/mapa/?okvir=ime`.

## Konfiguracija

Reference (Street View, fotografije) za Trg Ljiljana: `reference/trg-ljiljana/`.

- `config/sanski-most.json`: sidro, okviri (aktivni: `proba-trg-ljiljana`, 700 × 700 m), zona detalja,
  nivo vode, most, sunce, imenovane kamere. Za veći okvir dodaj novi unos u `okviri` i postavi `aktivni_okvir`
  (ili `OKVIR=ime`).
- `config/kontrolne-tacke.json`: nadmorske visine Street View panorama (tlo = visina − 2,5 m). Nove tačke
  ovdje odmah ispravljaju teren pri sljedećoj izgradnji.

Koordinate: lokalno x istok, z jug (kao `public/data/city.json`); u Blenderu X = x, Y = −z,
Z = nadmorska visina − 158,9 m (ploča mosta = 2,6 m, isto kao u `Centar - Trg Ljiljana v2`).

Drveće kojeg više nema, a OSM ili satelit ga i dalje pokazuju, briše se unosom u `uklonjena_stabla` (konfiguracija).

## Panelni blokovi i preuzeti modeli

Konfiguracija `paneli` bira izdužene tlocrte u zadanim krugovima i daje im izgled panelnog bloka (oker pojasevi s balkonima).
`mostovi_modeli` postavlja preuzete modele mostova iz mape `modeli/`. Ta mapa ne ide u git (licenca ne dozvoljava dijeljenje
fajlova), pa se na drugom računaru mostovi preskaču dok se ne kopira.

Benzinske pumpe (`pumpe`; INA, EP, CAT, Čavkunović, Prodist) koriste isti preuzeti model kao HIFA, obojen po pumpi.
`gimnazija` je srednja škola s dvorištem i parkingom, a `zdena` zgrada Lovca, pješački most, kamena šetnica oko
Konzuma, stepenice s mosta i parking stanara.

`korzo` je Korzo (Prijedorska) od Trga oslobodilaca do malog kružnog toka: zgrade na OSM tlocrtima prema stilu iz
konfiguracije `korzo.zgrade` (boje su sRGB), Hotel Centar s picerijom, popločani pločnici, svjetiljke, žardinjere,
auta, bašte i ostrvo kružnog toka. Izvor izgleda: Google Street View (avgust 2024), satelit i fotografije; Hotel
Centar po arhitektonskom prikazu jer je na Street Viewu još u izgradnji, a iza njega je dvorana Kina Sana s ulazom
pozadi. Modul `zdena` crta i zeleni cestovni most preko Zdene i park uz potok; da cesta preko potoka ne propada u
korito, njena visina je zadana u `teren.mostovi_potoka`. Iznad malog kružnog toka (Prijedorska uz
školu, do otprilike x = -1150) kuće imaju stil u istom popisu, pročelja se okreću prema `korzo.osa_dalje`, kuće u
gradnji imaju `nedovrsena`, a kiosci pred školom su u `korzo.kiosci`.

Kuće kojih nema u OSM-u dolaze iz `izvori.ms_tlocrti` (Microsoftovi tlocrti sa satelita, vidi `data/osm/README.md`);
priprema ih `alati/ms_tlocrti.py` i `alati/ms_provjera.py`.

`cat_deluxe` je dio Bulevara 7. korpusa kod CAT pumpe: Vita Nova (zaobljena bijela zgrada s balkonskim pojasevima,
tirkiznim stubištem i parkingom), Hotel CAT Deluxe (nema ga u OSM-u, tlocrt po satelitu; smeđi paneli, zlatne LED trake,
logo, tamna kula stubišta), CAT praona i radionica. Dvije male OSM kućice kod hotela ne postoje i nisu na karti.
Brzi probni pogled na jedno mjesto, bez pločica: `alati/pregled_mjesta.py` (vidi zaglavlje skripte).

`skola_mahala` je OŠ "Mahala" sa Sportsko-rekreativnim centrom Mahala (satelit, snimci dronom iz 2023. i fotografija
škole): dva siva dvoetažna krila, bijela sala, stadion s umjetnom travom i tartan stazom sa sprinterskim pravcem,
crveni rukometni i plavi teniski teren, svlačionice, parking i dječije igralište.

Plaža Kožara (`kozara`, ležaljke na travi) i stolarija SAP (`sap`, varijanta `po_slici` ili `mini_office`) su moduli znamenitosti
modelirani po fotografijama; postavke su u konfiguraciji.

## Veliki okvir (oko 5,1 × 4,4 km)

Okvir `grad` seže do industrijske zone Zdena i Čapljanskog mosta; podaci su u `data/osm/prosirenje/karta.json`.
Potoci i jezera prate svoj teren (dalje od centra, `teren.potoci_prate_teren`), Sana drži nivo s padom, a gdje joj OSM
nema poligon korita širi se na `sirina_glavne_rijeke`. Mostovi preko potoka spajaju tlo na krajevima. Dalje od centra
stabala je manje (`prorijedi_stabla`). Hale u Zdeni (`hale`) i CNC LAB (`cnc_lab`, mjere su procjena) su moduli.

## Prilazi mostovima i mjesta po satelitu

`rampe_mostova`: ceste uz navedene mostove dižu se do kote ploče, a teren pod pločom se spušta. `dodane_zgrade`: tlocrti
kojih u OSM-u nema ili trebaju više krila (škola, vrtić, novogradnja u 17. VKB). Moduli `hifa`, `skola_vrtic` i
`novogradnja_17vkb` modelirani su po fotografijama, satelitu i Street Viewu. Asfaltne ceste su iste boje; srednju liniju imaju samo glavne ceste i mostovi. Putevi (`track`) i ceste koje
OSM označava kao neasfaltirane (`surface`) su makadam, bez linija i trotoara; visoki mostovi imaju vlastitu ploču ispod iste trake kolovoza, a zadnji modul `asfalt` izjednačava boju s
gradskim ulicama i Gradskim mostom.

## Firme i istočni dio 17. VKB

Modul `firme` gradi poslovnu zonu Šejkovača (Sana Metall, Vrhpolje promet, Svijet keramike, Autocentar Kukavica, GAT, Alagić i druge)
na OSM tlocrtima; izgled svake firme je jedan zapis u `firme.popis` (boje, krov, natpis, zastave, plac). Nova firma = novi zapis,
uz njen OSM id u `znamenitosti.zamjenjuju_osm`. Modul `vkb17_istok` gradi nove zgrade istočno od gradske dvorane.

## Kružni tokovi i 17. VKB mansarde

Modul `kruzni_tokovi` (konfiguracija `kruzni_tokovi.popis`) preko generičkih traka crta svaki kružni tok: kolovoz u jednom
komadu, ostrvo, trokutasta ostrva na ulazima (izdignuta ili iscrtana, po satelitu), pješačke prelaze, linije za
propuštanje i trotoar. Novi kružni tok = novi zapis s parovima OSM krakova. Modul `vkb17_mansarde` gradi četiri zgrade s
mansardom, garaže i trospratnu kuću od opeke.

## Zgrade (`blender/zgrade.py`)

Modul `front_blokovi` (konfiguracija `front_blokovi`) gradi stambene blokove na Frontu po tipovima sa Street Viewa: krem
blokove uz istočnu ulicu, blokove s drvenim roletama, dva duga bloka sa solarnim panelima, blok sa zaobljenim balkonima,
blok s lokalima, kuće u nizu i niz radnji uz ulicu 17. VKB. Isti modul crta podloge (asfalt, šljunak, beton, kamene ploče,
trava), travnate otoke s rubnjacima, park s igralištem, garaže, kontejnere, živice, auta i svjetiljke. Šumica smrča i drvoredi
su u `dodana_stabla`. Zgrade koje modul zamjenjuje navedene su u `znamenitosti.zamjenjuju_osm`.

Svaka zgrada se slaže iz dijelova na svom pravom OSM tlocrtu: zidovi sa zabatima, krov (ravan, na dvije vode,
četverovodni; algoritam iz `src/buildings.ts`), prozori s okvirima, vrata, izlozi radnji uz glavne ulice,
balkoni, dimnjaci, atika na ravnim krovovima. Sjeme iz OSM id-a: ista zgrada je ista pri svakoj izgradnji,
susjedne se razlikuju (boja fasade iz palete, 12 % malih kuća s nedovršenom fasadom od blok-opeke,
veličina i razmak prozora, balkoni, crijep). Prozore i vrata imaju sve kuće u gradu; svaka ima svoj stil prozora
(dvokrilni, križ, kapci, rolete, široki), boju okvira i vrata, nadstrešnicu, sokl, zabat, 0–2 dimnjaka, ponekad
krovnu kućicu ili solarne panele.

## Stanje (2026-12-03)

- Prvi krug radi od početka do kraja (~20 s): 800 zgrada, 128 cesta, 685 stabala, 113 svjetiljki; testovi prolaze.
- Teren pogađa Street View tačke na ±0,3 m.
- Većina visina zgrada su procjene (OSM nema etaže). Ispravke idu u podatke, ne u scenu (`visine` u konfiguraciji,
  primjenjuje faza `podaci`):
  - `etaze_rucno`: etaže provjerene na Street Viewu, po OSM id-u (3 zgrade uz Trg Ljiljana, 4 etaže);
  - `blokovi`: izduženi stambeni blokovi u krugu 1,1 km od centra (250–1600 m², širina 9–17 m) dobijaju 4 etaže
    umjesto visine kuće; trgovine, škole, hoteli i garaže se preskaču po imenu. Cijeli grad: 46 blokova.
  - izvor svake visine (`izvori_visina` u `podaci.json`) ispisuje se u logu.
- Faza `znamenitosti` gradi Trg Ljiljana: ostrvo s ljiljanom i stelom, Hotel Sanus s terasom, stepenicama
  i kioscima, Poštu sa stubom, blok s muralima, rotondu ZiraatBank, Ključku 6, Općinu, park sa žardinjerama
  i portalom, parking s potpornim zidom. OSM zgrade koje one zamjenjuju generator preskače
  (`znamenitosti.zamjenjuju_osm`), a boje provjerene na Street Viewu su u `znamenitosti.boje`.
- Parking uz Sanu je poravnat u fazi teren (`teren.poravnanja`).
- Faza `znamenitosti` prenosi i ručno rađene znamenitosti iz `Centar.blend` (`iz_centra`): džamiju s dvorištem, Mahalu,
  Konzum, banke, staru pijacu, Plazu, Cvijet Srebrenice, Šehidsko spomen-obilježje i detaljni Gradski most (ploča poravnata
  na 2,6 m). Na zapadnoj obali teren i ceste dolaze iz `Centar.blend` (`teren.iz_centra`).
- Izgled kao karta Sarajeva: koso toplo sunce (`sunce`), zasićena paleta; `plocice` + `dzi` daju kartu za `/mapa`.
- Okvir `grad` (cijeli 3 × 3 km iz `city.json`, mreža 3 m): 5023 generisane zgrade + 35 znamenitosti, 629 cesta,
  ~22 300 stabala (u zoni detalja kao objekti, izvan nje kao Geometry Nodes instance), 392 svjetiljke; cijela izgradnja
  ~2 min, testovi prolaze. Prozori i balkoni samo u zoni detalja (650 m oko centra).
- Nivo vode je jedan za cijelu Sanu (155,6 m); za duže okvire treba pad rijeke duž toka.
- Izvor OSM-a je za sada `public/data/city.json` (3 × 3 km); za Blihe i Korčanicu `faze/podaci.py`
  treba čitati regionalni OSM izvoz (Geofabrik).

`hipodrom_bazen` je Hipodrom Šejkovac (ovalna pješčana staza od oko 1 km oko zarasle livade, parking, pojasevi šume; nema ga u OSM-u, staza je ucrtana po Esri satelitu) i aquapark "Bazeni Sanski Most" uz M-15 (tribina, šadrvan "restoran", svadbeni salon s crnim krovom, okrugli toranj bara, bijeli tobogan, velika laguna, bazeni sa gljivama, terakota ploče, ograda, ulazna rotonda). Položaji se zadaju u pikselima dva satelitska snimka (`HIP`, `BAZ`), poravnata po OSM objektima. Šest OSM objekata aquaparka zamjenjuje modul (`znamenitosti.zamjenjuju_osm`).

## Kameni zidovi uz Sanu

`zidovi_sane` su zidovi za odbranu od poplava: sjeverno od ušća Zdene, u centru od Gradskog mosta uzvodno uz stazu do blizine Štranda i u
Jezernicama od Mašinskog mosta preko krivine na Ključkoj ( trase po satelitskim snimcima, izgled po Street Viewu). Faza teren
(`faze/zidovi.py`) spušta pojas prema rijeci za `pad` metara i po potrebi odmakne zid od ceste, a modul `zidovi_sane`
(mora biti prvi) gradi blokove i kapu i iza zida vraća ravno tlo u mrežu terena. Novi zid = novi zapis s tačkama
[x, z] u `zidovi_sane.zidovi`; `stil` je `stari` ili `novi`.

## Katolička crkva i Šušnjar

`katolicka_crkva` je crkva Uznesenja Blažene Djevice Marije u Banjalučkoj (satelit i fotografije posjetilaca): žuta
fasadna opeka, crveni krov, zvonik na pročelju, apsida, lođa i travnjak s ogradom. `susnjar` je Memorijalni kompleks
Šušnjar sa spomenikom žrtvama fašizma (Petar Krstić, 1970.): plato po OSM ogradi, skulptura (visina oko 17 m je
procjena) i prorijeđen park. Natpisi i bijeli kameni križevi iz parka nisu modelirani jer im položaj nije potvrđen.

## ZiraatBank i Club Palazzo

`ziraat` je okrugla žuta zgrada na Trgu ljiljana (Street View 2024.): crveni pojas s natpisom, dva sprata stakla u
žutoj rešetki i plitka siva kupola. `palazzo` je Club Palazzo: crvena fasada s natpisom na Ključkoj, sala iza nje i
betonska terasa s crnim krovom prema Sani, podignuta iznad kamenog zida. Mjere terase i bočne strane su procjena.

## Bitni objekti

- `bosnia_granit`: hala sa staklenom stijenom, solarnim panelima, zastavama i placem s kamenom (Street View, fotografija).
- `stari_hotel`: stari hotel na Banjalučkoj 11, danas Hotel Asi (zgrada uz ulicu, sala za svadbe i dogradnja).
- `biblioteka`: Narodna biblioteka, niska narandžasta zgrada sa zaobljenim zidom prema parku (Street View).
- `stari_nisan`: drevni kameni nišan uz Sanu; položaj iz OSM-a, izgled je procjena.
- `zlatna_jesen`: starački dom "Zlatna jesen" (Prvomajska 51A, Centar Fenix). OSM "Starački Dom Sana" je na Google
  Mapama trajno zatvoren i nije posebno modeliran.
- `lijeva_obala`: ugao oko Šehidskog spomen-obilježja i asfalt na spoju cesta iz Centar.blend i generatora.
- `krovovi.py` nije modul nego zajednički dijelovi (kosi krov, prozori, lukovi, klupa).

GAT i apoteka Eše crta samo modul `firme` (ranije ih je `bitne_zgrade` crtao drugi put preko toga).

## Sparkasse, BBI i zgrade uz ZiraatBank

`banke` je zgrada Sparkasse i Bosna Bank International na Trgu oslobodilaca s parkingom, platoom, kioskom i pločnikom
(zamjenjuje stari model iz Centar.blend). `square` su dvije zgrade s mansardom istočno od ZiraatBanke, s galerijom,
reklamama, stepenicama, baštom kafića Square pod galerijom i pergolom Rolex. Sve po Street
Viewu (avgust 2024.); mjere, začelja i strane koje se ne vide su procjena.

## Ključka ulica

`kljucka_istok` i `kljucka_zapad` su zgrade od Gradskog mosta do OŠ "Hasan Kikić" po Street Viewu; zajednički
dijelovi su u `kljucka_dijelovi.py`. U OSM-u je ta ulica upisana kao "1. marta".
Mjesta na pročelju zadaju se udjelom od lijevog do desnog kraja. Palazzo i ZiraatBank imaju svoje module.

## Naselje Domet i zgrade iza Hotel Centra

- `domet`: šest stambenih blokova iza trgovine Robot (Jezernice); pročelja se slažu iz uzorka polja.
- `domet_dvoriste`: ograđeni betonski teren, dječije igralište, garaže, parkinzi i auti.
- `iza_hotela`: stari sivi i crveni blok, šljunčani parking, drvene i zidane garaže, bijela kuća.
- `parking_hotel`: ograđeni parking s naplatnom kućicom i rampom.
