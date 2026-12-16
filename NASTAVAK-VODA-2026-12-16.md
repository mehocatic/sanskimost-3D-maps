# Nastavak: voda rijeka na karti (16.12.2026.)

## Cilj
Rijeke (Sana, Sanica, potoci, jezera) na izometrijskoj karti Sanskog Mosta moraju izgledati kao prava svijetlo plava rijeka s tokom: bez zelene boje, bez šavova i pravougaonih ploča, bez preklapanja nijansi, bez piksela i kvadratića, voda do same obale, bez drveća u vodi. Sve na AKTUELNOJ mapi (onoj koja je danas na živoj stranici), ne na starijoj kopiji.

## Prvi korak (obavezno prije svega): utvrdi šta je aktuelno
Živa stranica ima stvari kojih nema u lokalnom izvoru pločica `C:\Projekti\mapa-opcina\public\mapa`: izletište, vrelo Zdene, vodovod/fabrika vode, ispravne zgrade u 17. VKB. Utvrdi:
1. Odakle živa stranica (sanskimost.pages.dev/3d-mapa/) uzima pločice (R2 `r2:karta-sanski-most/tiles`) i šta je u njima novije od lokalnog izvora. `scripts\objavi_plocice.ps1 -Probno` i `rclone` `--dry-run` su dozvoljeni (samo čitanje).
2. Kojoj grani/folderu pripadaju te novije stvari (provjeri `git log`, grane, foldere `C:\Projekti\mapa-*`, `generator\build\*`).
3. Tek kad imaš aktuelnu osnovu, nastavi s vodom. Ako je živa mapa novija od lokalne, osnova za vodu je ŽIVA mapa (preuzmi pločice u radni folder, ne u izvor).

## Šta je već urađeno (radni folderi u `generator\build`, ništa nije u izvoru ni na R2)
- Izgled vode: `generator\blender\kit.py` (paleta `VODA_PLITKO=(0.28,0.53,0.53)`, `VODA_DUBOKO=(0.15,0.38,0.45)`, `VODA_DUBINA=7`, `VODA_PODIZANJE=1.0`) i `generator\opcina\ostro_scena.py` (materijal `Voda · tok`, UV `tok`, funkcija `tok_uv`, preskakanje trake rijeke gdje preklapa vodeni poligon). To su neposjećene izmjene u radnom stablu.
- Oštri sloj uz rijeke: `rijeke-20261216` (render `izlaz`, spojeno u `sloj`, 16 kombinacija; skripte `pokreni.py`, `ostro-proba.py`, `spoji.py`, `izrezi.py`).
- Grad: `grad-voda-20261216` (`slojevi`, `popis-zamjena.json`, `sigurnosna-kopija-izvora`, `IZVJESTAJ.md`); u probnom sloju je i ispravljen `grad-*-rub-*` da se vidi žuti Mašinski most (u izvoru ga stari rub sloj prekriva).
- Ostrva: `ostrva-voda-20261216` (9 ostrva, `popis-zamjene.csv`).
- Probni server svih slojeva: `rijeke-20261216\pregled-server-sve.mjs` (port 5184).
- Starija zelena/tamna voda iz 14.12. (commiti `912269711`, `7cf4803d5`) je odbačena.

## Greške koje je korisnik našao na probnoj karti (treba ispraviti)
- Voda nije dobro spojena: pravougaone ploče i vidljivi šavovi, razlika nijansi (ušće Sanice u vrhpolju, zavoj Sane, ravni pojasevi preko toka).
- Pikseli i kvadratići u vodi na pojedinim mjestima.
- Drveće raste u vodi.
- Uski potoci: prekinuti, svijetli komadi uz livadu, prelazi na cesti.
- Jezero kod škole/zgrade: voda na asfaltu.
- Nedostaju izletište, vrelo Zdene, vodovod (fabrika vode); zgrade u 17. VKB loše urađene.

## Pravila (korisnikova, obavezna)
- Odgovaraj na bosanskom i redovno javljaj šta radiš (renderuje se / spaja / provjerava). Prije zamjene pokaži slike prije/poslije.
- JEDINI izvor pločica: `C:\Projekti\mapa-opcina\public\mapa`. Četiri JSON-a (`objekti.json`, `objekti-dodatni.json`, `svjetla.json`, `slojevi.json`) idu iz `public\mapa` glavnog projekta.
- NIŠTA na R2, ništa objavljivati, bez korisnikovog izričitog „da“ (`--dry-run` smije).
- Ne diraj `modeli\`, ne briši bez pitanja, nikad `git add -A`, ne commituj pločice.
- Ne renderuj cijeli oštri sloj bez posebnog odobrenja (dozvoljen je ciljani render samo pločica uz vodu).
- Računar neka ostane budan tokom rendera (`SetThreadExecutionState`, vrati u `finally`).
- Ne tvrdi da „radi“ ako proces ne radi; provjeri stvarno stanje (procesi, logovi).
- Preskoči „Kolinu“. Ne ispisuj ključeve/R2 podatke.
- Pazi: izmjena `kit.py` dok teče render kontaminira render, zaustavi render prije izmjene.
