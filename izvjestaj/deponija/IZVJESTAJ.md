# Ostrvo „deponija“ — izvještaj

Detaljno ostrvo u [generator/opcina/deponija.py](../../generator/opcina/deponija.py) (uzor `kop_majdan.py`), okvir `deponija` u `generator/config/sanski-most.json`
(x −1800…−710, z 1440…2100, korak 1,5 m, 0,3 m po pikselu), upis u `PRETAPANJE` i `MJESTA` u `generator/opcina/slojevi.py`
(oznaka „Deponija“, 44.75042, 16.64966), teren u `priprema.py` (`python generator/opcina/priprema.py deponija` priprema samo to ostrvo).
Probni pogledi: `generator/alati/pregled_ostrva.py` (odozgo + iso, bez pločica). **Pločice nisu renderovane, ništa nije slano na R2.**

## Položaj i izvor
- Google Maps oznaka „Mülldeponie“: 44.7506994, 16.649511 (≈ lokalno −1380.7, 1779.2). Deponija je cijela unutar okvira „grad“, ali kao zasebno ostrvo ima gušću mrežu.
- Geometrija je precrtana s **Appleova** snimka (ortogonalan, 0,7609 m po tački: 1235,6 m širine / 1624 tačke). Georeferenciranje provjereno preko OSM-a:
  raskrsnice cesta i tlocrti kuća padaju na iste prelaze (OSM ceste i kuće su na snimku pomaknute 10–30 m, pa se ne crtaju, nego se prate sa satelita).
- Google snimak (3D pogled, ~0,57 m po tački, nagnut) korišten samo kvalitativno: detalji ulaza, unutrašnji trag i tamni predmeti.

## Šta je modelirano
Istočni goli dio (svijetla zemlja, sivi šut, građevinski otpad s raznobojnim komadima), zapadni zarasli dio (smeđe šiblje), šut na JZ vrhu,
tamne mrlje otpada, hrpe (~270 grudvi), makadam od JZ prema SI (glavni, 4,2 m), južni krak prema selu, seoski put sa sjevera na jug, unutrašnji tragovi,
šest livada i krčevina oko deponije, selo istočno (14 kuća + 6 šupa) i šuma (~28 000 stabala, 15 % četinara).

## TODO(verify)
0. **Naziv mjesta:** ostrvo je neutralno nazvano „deponija“ (bez imena sela). Najbliže imenovano naselje u OSM-u (Nominatim, zoom 14) je zaselak Đedovača (≈ 1 km JZ), ali nije potvrđeno da deponija pripada njemu, a ni kako se selo istočno od deponije zove. Pitati korisnika za lokalni naziv prije ikakvog javnog natpisa.
1. **Ograda i kapija:** na oba snimka se ne vidi ograda ni kapija; nisu modelirane. Potrebno Street View/teren (na kraju makadama Street View nema pokrivenosti: probano, crn ekran).
2. **Tri tamna objekta na ulazu** (Apple ≈ (782,524), (785,545), (789,566); Google ≈ (1025–1050, 480–560)): modelirani kao tamni blokovi 2,4×5 m — mogu biti betonski blokovi, kontejneri ili zemljani nasip.
3. **Mašine/kontejneri:** nisu vidljivi; nema ih. Tamna mrlja na Google (≈1330, 560) može biti mašina ili hrpa.
4. **Visine hrpa i otpada** (do ~6 m) i **boje** (plavo/crveno/bijelo = plastika, vreće) su procjene; Copernicus DEM (30 m) ne daje oblik hrpa.
5. **Južni trag duž ruba zapadnog dijela** (vidljiv na Google, ne i na Apple): nije crtan.
6. **Krovovi i veličine kuća** u selu procijenjeni (boje s krova na snimku, mjere ~9×7 m); kuće i šupe nisu provjeravane na Street Viewu.
7. **Vrsta šume:** svugdje miješana (15 % četinara); na snimku ima i tamnijih četinarskih zaplata.
8. **Granica općine/stvarnog zemljišta** deponije (oznaka „Mülldeponie“) i naziv na karti nisu potvrđeni izvan Google Mapa.

## Slike
- [satelit-i-model-odozgo.jpg](satelit-i-model-odozgo.jpg): lijevo Apple satelit, desno model (isti okvir).
- [model-iso.jpg](model-iso.jpg), [model-deponija-iso.jpg](model-deponija-iso.jpg): iso pogledi.
