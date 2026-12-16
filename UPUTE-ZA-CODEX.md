# Upute za nastavak rada (Codex), stanje 15.12.2026.

Projekt: izometrijska 3D mapa općine Sanski Most (OpenSeadragon + pločice iz Blendera). Jezik komunikacije: bosanski.

## 1. Folderi i grane
- Glavni projekt (git): `C:\Projekti\3D mapa Sanskog Mosta`. Radna grana: `claude/project-thread-h5oe2j` (već pushana, 5 commita do `16e997e36`). `main` ne diraj bez odobrenja.
- Jedini izvor pločica: `C:\Projekti\mapa-opcina\public\mapa` (grana `opcina`, pločice su izvan gita, ne commitaj ih; `.git` je oko 4 GB).
- `C:\Projekti\mapa-popravke\public\mapa`: najnoviji grad (dan i noć, 14.12.), još NIJE prenesen u mapa-opcina.
- `C:\Projekti\_radno\arhiva-1312`: stare pločice iz main od 13.12. (arhiva, ne vraćati).
- Ostali `C:\Projekti\mapa-*` su git worktree-ovi/stare kopije, ne koristiti kao izvor.
- Folder `modeli/` ne mijenjaj.
- Dev server: `npx vite --port 5180` u glavnom folderu. `vite.config.ts` (commit `4e0a52e`) uzima pločice iz mapa-opcina.
- Kod: `generator\README.md`, `generator\opcina\` (ostro.py, ostro_scena.py, ostro_podaci.py, ostrvo.py, sanica.py, slojevi.py, rubovi.py), `generator\blender\kit.py` (zajednička paleta vode `kit.VODA_*`), `src\mapa\`.
- Skripte renderiranja: `C:\Projekti\_radno\render-1412\` i `_radno\ostrva_render.py` (kod iz mapa-popravke, BUILD i IZLAZ u mapa-opcina).

## 2. Pravila korisnika (Meho)
- Radi korak po korak, uz kratak izvještaj nakon svakog.
- Mali commiti na grani, push dozvoljen, ali PRIJE pusha pokaži screenshot poređenja prije/poslije.
- Render područja tek uz odobrenje. Cijeli oštri sloj (oko 11 h) samo uz posebno odobrenje.
- Slanje na R2 (Cloudflare) samo uz izričito odobrenje; ključeve unosi korisnik ručno, nikad ih ne snimaj.
- Screenshotovi: Playwright, Edge (`channel: 'msedge'`), URL `?mjesto=<id>&noc=0&zima=0`.

## 3. Šta je urađeno
- Odlučeno: jedan izvor pločica = mapa-opcina (13.12. pločice iz main premještene u arhivu).
- Zajednička paleta rijeka u `kit.VODA_*` (zelenkasto-smeđa uz obalu, tamnija zelena s dubinom); primijenjena u ostro_scena, sanica, ostrvo, vrhpolje-most, potocima Kamengrada, stadionu Rudara, Starom Majdanu, Mostišću.
- Renderovano u mapa-opcina: oštri sloj `python generator/opcina/ostro.py --blizu 5200,9650,2500` (Hrustovo + Vrhpolje + Sanica, 4 varijante) i 10 ostrva (hrustovo, hrustovo-sport, vrhpolje, vrhpolje-most, vrhpolje-mezarje, slapovi-sanice, mostisce, kamengrad, stadion-rudara, stari-majdan) s rubovima.
- Bogomolje: krug u tlu smanjen sa 13 na 6 m i zelenkast (commit `7b015ea9e`); `ostro.py --blizu` prima više tačaka.

## 4. Šta nije urađeno
1. Regenerirati `tlo.npy` (ostro_podaci.py ~red 421–423) i renderirati komade oko 67 bogomolja (35 džamija) da nestane bijeli oblak. Probno prvo džamija u Hrustovu.
2. Prenijeti grad 14.12. iz `mapa-popravke` u `mapa-opcina` (grad, grad-noc, grad-zima po potrebi; provjeri da zima/rub postoje).
3. Preostalih 17 ostrva iz zajedničke palete i rubova (`rubovi.py`) ako imaju vodu.
4. Provjera u pregledniku na zumu: džamija u Hrustovu, most u Vrhpolju, Spalovi Sanice, Kolina i prilaz sportskom centru u Hrustovu.
5. Tek poslije toga, uz odobrenje, puni render oštrog sloja.

## 5. R2 (provjereno 15.12. samo čitanjem)
- R2 URL: `https://pub-295d198d393f45a7994750dbf1496b35.r2.dev/tiles/`, bucket `karta-sanski-most`, folder `tiles/`.
- R2 NIJE kopija lokalnog stanja: grad = 13.12. iz main; ostro = mješavina 13.12. (iz main) preko 7–9.12.; ostrva 14.12. 19:08 (starije od 15.12. dorada, razlika 30–40% pločica u uzorku); opcina = 10.12.; `grad-rub` 14.12.; `slojevi.json` 14.12. identičan lokalnom.
- `svjetla.json` u mapa-opcina je stara (8.12., 4636 B); ispravna je ona u glavnom projektu (13.12., 3276 B). Zato oba skripta šalju četiri data jsona (`objekti.json`, `objekti-dodatni.json`, `svjetla.json`, `slojevi.json`) iz glavnog projekta, a sve ostalo iz mapa-opcina.
- Skripte (prepravljene 15.12., necommitane): `scripts\objavi_plocice.ps1` (glavni projekt) i `C:\Users\Administrator\Desktop\vodopad\tools\upload-r2.ps1` (traži endpoint i ključeve).
- Prije objave: završi korake 4.1–4.4, pokreni skriptu s `-Probno` i pokaži korisniku popis promjena, tek na odobrenje objavi (koristi `--checksum` da se prepišu zastarjele pločice).

## 6. Izvještaj korisniku
Na početku kratko potvrdi stanje (`git status`, `git log -3`), pa nastavi od 4.1. Nakon svakog koraka: šta je urađeno, screenshot prije/poslije, šta slijedi.
