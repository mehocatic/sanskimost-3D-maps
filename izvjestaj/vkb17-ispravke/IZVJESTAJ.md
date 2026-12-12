# 17. VKB: ispravke zgrada i okoline po Apple snimku s crvenim oznakama

Izvor: `17vkb-oznacene-zgrade-apple.webp` (kopija: `snimak-oznake.jpg`). Snimak je poravnat sa scenom (mjerilo 1 px snimka ≈ 0,37 m,
oslonac raskršće u (-1070, -370)); preklapanje se slaže na nekoliko metara. Koordinate su lokalne (x istok, z jug).

## Koje su zgrade označene (OSM id, modul)

| Oznaka na snimku | OSM id | Modul / tip |
|---|---|---|
| dugi red gore lijevo (dvije crte) | w226886570 | front_blokovi, `dugi_narandzasti` |
| dugi red gore desno (L-oblik, tri krila) | w1082032954 | front_blokovi, `dugi_bordo` |
| 5 blokova s jednom crtom | w226886583, w226886587, w226433896, w226433898, w225589785 | front_blokovi, `rolete` |
| tri nizane zgrade (tri luka) | w1082192136 | front_blokovi, `nizovi` |
| 4 male zgrade s tačkama | w1082192137, w1082192138, w1082192139, w1082192140 | vkb17_mansarde |
| narandžasta i smeđa zgrada s tačkom | w447621150 (obli balkoni), w1082032961 (s lokalima) | front_blokovi |

Napomena: korisnik nije napisao šta znače crte i tačke. Izmjerio sam im položaj (crte leže uz sljeme ili na južnoj/zapadnoj vodi krova,
bez dosljednog odstupanja od sredine, pa ih nisam tumačio kao pomak sljemena) i ispravljao ono što se na satelitu i Street Viewu jasno razlikuje od modela.
Ako je crvenom bojom bilo mišljeno nešto drugo (npr. oblik sljemena ili balkoni), treba mi kratak odgovor.

## Šta je bilo pogrešno i šta je ispravljeno

1. **Dva dugačka reda (w226886570, w1082032954):** model je imao solarne panele na obje vode. Apple i Google (Airbus 2026) pokazuju smeđi crijep,
   sjevernu vodu samo tamniju zbog sjene (isto vrijedi za sive krovove susjednih blokova), a panela nema. Panela više nema; južna voda je smeđi
   crijep (`#72453a`), sjeverna tamnija (`#40332f`); kućice na krovu i skošeni krajevi ostaju. (`krov_dvije_vode` ima novi argument `rgb_sjever`.)
2. **Tri nizane zgrade (w1082192136):** model je imao crvene krovove, a na satelitu su sivi, s kosim krajevima (šatorski). Sada su sivi (`#62666b`)
   sa skošenim krajevima (`niz_krov` u konfiguraciji, `kapa` u `krov_dvije_vode`).
3. **Garaže uz dugi red (ispravljeno):** umjesto jedne tanke trake (47 × 6 m) su dva reda po satelitu, svaki dubine 14 do 15 m, sa šarenim krovovima i vratima:
   (-1003..-967, -444..-430) i (-961..-921, -440..-425); novi tip boje `mjesovite` (sivi, bijeli, smeđi zidovi i krovovi).
4. **Istočni parking s autima (stvarno su to garaže):** na satelitu na (-841..-814, -431..-417) stoji red garaža s bijelim i sivim krovom i plava šupa
   (-857..-849, -433..-424), a ne asfaltni parking s četiri auta. Auta su obrisana, parking je pijesak, dodan red garaža i plava šupa.
5. **Garažni red sjeverno od kuća s mansardom (novo):** (-1107..-1080, -371..-363), sivi i smeđi krovovi.
6. **Okolina: pijesak umjesto trave i asfalta.** Satelit (oba, Apple i Google) pokazuje da su dvorišta, prilazi garažama i servisni putevi između blokova
   goli pijesak i šljunak, a ne trava ni asfalt. Novi modul `vkb17_ispravke` slika pijesak (`#b9ab8d`) na 5 dvorišnih ploha i preko 14 servisnih puteva
   koje je OSM crtao kao asfaltne ceste (driveway: w226886577..581, w226886584, w226886588, w731722145, w1082032962, w209089232, w722552718..721). Asfalt ostaje na:
   17. VKB ulici, Bulevaru VII korpusa, ulici uz kuće s mansardom i uskoj asfaltnoj traci uz parking (w722552722).

## Izmijenjeno u kodu

- `generator/blender/znamenitosti/front_blokovi.py`: `krov_dvije_vode(..., rgb_sjever)`, dugi redovi bez solarnih panela, `niz_krov`, garaže tipa `mjesovite`.
- `generator/blender/znamenitosti/vkb17_ispravke.py` (novi modul): pijesak, pješčani putevi, garažni redovi, plava šupa.
- `generator/config/sanski-most.json`: ključ `vkb17_ispravke`, modul upisan u `znamenitosti.moduli` iza `front_blokovi`; u `front_blokovi` nove garaže,
  uklonjena stara traka i auta na istočnom parkingu, `niz_krov`. `zamjenjuju_osm` nije mijenjan (isti OSM id-evi ostaju u modulima).

## Probni pogledi (bez pločica, bez R2)

Pokrenuto: `OKVIR=grad blender -b generator/build/grad/scena.blend --python generator/alati/pregled_mjesta.py -- ...` (stara kolekcija `Front · blokovi.001` se prije
probe briše jer je modul već ugrađen u scena.blend). Nije rađen puni `scena` ni `plocice`, scena.blend je netaknut.

| | prije | poslije |
|---|---|---|
| blokovi | `blokovi-prije.jpg` | `blokovi-poslije.jpg` |
| kuće s mansardom | `mansarde-prije.jpg` | `mansarde-poslije.jpg` |
| satelit i model, mreža 20 m | `satelit-blokovi-mreza.jpg` | `model-blokovi-mreza-poslije.jpg` |

## Šta nije urađeno / ograničenja

- Street View je u ovoj sesiji dostupan samo kroz preglednik (spor, drveće zaklanja pročelja); pogledano je nekoliko pozicija (ulica uz blokove, Bulevar VII korpusa).
  Oblici, krovovi, garaže i tlo su zato izvedeni iz Apple i Google satelita. Pročelja (balkoni, ulazi, boje) ovih blokova su već bila rađena po Street Viewu
  i nisam ih mijenjao bez novog pogleda.
- Nije obiđeno cijelo naselje: obrađeno je područje x -1190..-770, z -470..-290. Garaže i parkinzi na istoku (x > -770) i sjeverno od Bulevara nisu provjereni.
- Pješčane plohe su pravougaone i grube (±2 m); sitne staze i trave oko drveća nisu precizno prepisane.
- Za konačan izgled treba pun `scena` pa `znamenitosti` (ovdje samo probni pogledi).
