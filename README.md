# Sanski Most 3D

Interaktivni atlas izrađen u Three.js-u, TypeScriptu i Viteu. Gradska geometrija pokriva kvadrat od 3 × 3 km oko 44,7667° N i 16,6670° E. Kamera počinje iznad Sane s pogledom na centar grada. Aplikacija učitava podatke, modele, fontove i teksture s vlastitog servera.

## Pokretanje i objava

Potreban je Node.js 22.12 ili noviji. Iz korijena projekta pokreni:

```sh
npm ci
npm run dev -- --port 5174
```

Za produkciju pokreni `npm run build`. Na statički hosting prenesi **sadržaj direktorija dist** u korijen domene. Sačuvaj direktorije assets, art, data i licenses. Za ugradnju pod drugom putanjom koristi Viteovu opciju `--base /ime-putanje/` pri izgradnji. Potreban je preglednik s WebGL 2. Podaci se isporučuju preko HTTP-a ili HTTPS-a.

## Izometrijska karta (/mapa)

Pored 3D atlasa projekt ima i stranicu `/mapa`: unaprijed renderovanu izometrijsku minijaturu grada u stilu karte Sarajeva (Deep Zoom pločice, OpenSeadragon). Karta se gradi iz podataka u Blenderu, generatorom u [generator](generator/README.md):

```sh
python generator/run.py                     # probni okvir oko Trga Ljiljana
OKVIR=grad python generator/run.py          # cijeli grad (3 × 3 km)
```

Faza `dzi` upisuje pločice u `public/mapa/`, pa ih `npm run build` objavljuje zajedno s atlasom. Ručno rađene znamenitosti iz `blender/Centar.blend` i provjerene reference (`reference/`) generator uključuje automatski.

## Geografski izvori

- Stvarni tlocrti, ceste, obale, otoci i imenovane lokacije potiču iz OpenStreetMapa. Priloženi izvoz dopunjen je na sjevernom i južnom rubu. Lokalni izvorni snimci i metodologija su u [data/osm](data/osm/README.md). Bazu možeš ponovo izgraditi naredbom `python scripts/import_osm.py`. © OpenStreetMap contributors, ODbL 1.0.
- Okolni reljef pokriva 10,8 × 10,8 km. Izvor je Copernicus GLO-30, uzorkovan na 60 m. [Potpuna atribucija](public/data/terrain-license.txt).
- Tekstura tla je georeferencirani izrez snimka Sentinel-2B od 14. augusta 2026. Rezolucija je 10 m. Klasifikacija označava 184 od 1.166.400 uzoraka kao ciruse. Podloga je pomiješana s kartiranim površinama. Contains modified Copernicus Sentinel data 2026. [Porijeklo i granice snimka](public/data/ground.json).
- Za 38 zgrada visina je izvedena iz broja etaža. Ostale generičke visine, fasade i krovovi su procjene. Posebni modeli džamije i stadiona generiraju se u Three.js-u prema stvarnim konturama. [Izvori modela](public/data/landmarks-sources.txt).
- Vodena površina je izravnata za refleksije. Automobili simuliraju promet duž kartiranih segmenata. Dopunska stabla, trotoari, detalji mostova i svjetiljke predstavljaju ilustrativnu rekonstrukciju.
- U Mahali i Hamzibegovoj 19 objekata prati lokalne OSM tlocrte. Ugaona zgrada, Pekara Klas s voćarom i još pet objekata imaju posebno modelirane fasade. Visine, materijali i raspored fasadnih detalja procijenjeni su prema dostavljenim pogledima s ulice. U pretragu upiši „Pekara Klas“ ili „Kuća s arkadama“ za pogled na pročelje.
- Na prilazu Gradskom mostu rekonstruisani su Konzum i terasa Hami VF, zelena i roze zgrada, dvije zgrade s bankama, parking te kružno ostrvo s Cvijetom Srebrenice. Most ima dva pješačka proširenja i modeliranu ploču s gradskim grbom. Svaku lokaciju možeš pronaći pretragom. Tlocrt i položaj prate lokalnu bazu, a visine, oprema i detalji su procjene prema dostavljenim fotografijama.

## Provjera

Uz lokalno pokrenut server na portu 5174 i instaliran Chrome pokreni `node scripts/verify-browser.mjs`. Adresa drugog lokalnog servera može se zadati varijablom `MAP_TEST_URL`. Skripta provjerava desktop i simulirani dodirni prikaz, odabir objekta, pretragu, sačuvane lokacije, slojeve, osvjetljenje, kameru, obilazak i izvore. Prijavljuje greške konzole i neuspjele ili vanjske zahtjeve. Snimke sprema u [screenshots](screenshots).

Za poređenje fasada test snima i ugaonu zgradu, pekaru i arkade. Za spremanje snimaka u drugi direktorij postavi `MAP_SCREENSHOTS`.
