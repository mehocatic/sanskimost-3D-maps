# Sportsko-rekreativna mjesta: Zdena, Vrše, Hrustovo (2026-12-12)

Pločice nisu renderovane, ništa nije poslano na R2. Probni pogledi: `generator/build/<okvir>/pregled/` (alat `generator/alati/pregled_mjesta.py`).

## 1. Zdena (u okviru `grad`, modul `zdena_sport`)
- **Stadion NK „Radnički“ Zdena**: Google Maps ga vodi kao „Stadion NK Radnički Zdena“ (OSM ima samo `pitch` w209092113, bez objekata). Travnato igralište ~66 x 90 m uz Prvomajsku, ograđeno zelenom mrežom, bez tribina; sjeverno asfaltni teren za mali fudbal. Modelirano: ograda, golovi, izlizana trava, klupe za rezerve, mreža iza južnog gola.
- **Izletište i ribnjak** su isto mjesto: **Ribnjak „Eko riba“** (restoran s pastrmkom) uz **izvor rijeke Zdene**, 44.76220, 16.62919. U OSM-u su već voda (w1088479879, tankovi w1088479886/7) i 2 male kućice. Dodano: drvene staze s ogradom, molo, terasa, stolovi s klupama i krem suncobranima, kameni obruč izvora, vrbe. Izgled prema fotografijama (maj 2023, jul 2024).
- Nije nađeno posebno izletište u Zdeni.
- Napomena: OSM voda je na ribnjaku široka i jednobojna; model je prilagođen njoj.

## 2. „U vršu“ = Izletište Vrše (ne Vrhpolje), novo ostrvo `vrse`
- Google Maps „Izletište Vrše“, 44.80947, 16.56641, šumska čistina uz makadam i potok Suhaču (sjeverno od Kamengrada). Nema stadiona s tribinama: „stadion“ je pokošena livada ~57 x 28 m s izlizanom sredinom, drvena kućica, sjenice, brvnara, čistina sa stolovima. Golovi i stolovi su procjena (TODO(verify)).
- Vrhpolje: „Sportski centar Vrhpolje“ (44.66946, 16.74852) je mali ograđeni teren sa stepenicama uz spomenik, ne izletište sa stadionom. Postojeće ostrvo `vrhpolje` ima veći teren s tribinama (procjena) — to bi trebalo provjeriti; nije mijenjano.

## 3. Hrustovo, novo ostrvo `hrustovo-sport`
- Google Maps „Hrustovo Sports Center“, 44.67311, 16.71818 (uz R410, južno od škole). Sportski kompleks mještana, ali **bez stadiona**: ograđeni mali teren s umjetnom travom (dijelom pod tamnim krovom), betonski teren, 3 drvene nadstrešnice, zgrada s dječijom igraonicom, parking i plato. Modelirano prema satelitu.
- Ostrvo `hrustovo` (spomen-obilježje) ne obuhvata kompleks (preklapanje ~100 m), zato novi okvir.

## Šta je upisano
- `generator/config/sanski-most.json`: okviri `hrustovo-sport` (3950..4200 x 10310..10550) i `vrse` (-8120..-7820 x -4880..-4580); modul `zdena_sport` u znamenitostima.
- `generator/opcina/priprema.py` i `slojevi.py` (PRETAPANJE + MJESTA).
- Moduli: `generator/blender/znamenitosti/zdena_sport.py`, `generator/opcina/hrustovo_sport.py`, `generator/opcina/vrse.py`.
- Za render: `python generator/opcina/priprema.py` (teren novih okvira) pa ostali koraci ostrva; `okviri_dodatni.py` (zlatni okviri na /mapa) nije dopunjen.

## Nesigurnosti
Satelit je poravnat po OSM cestama (Zdena ±3 m, Vrše pomak 8 m južno). Street View nije pregledan. Oblik krovova u Hrustovu i raspored stolova su procjene.
