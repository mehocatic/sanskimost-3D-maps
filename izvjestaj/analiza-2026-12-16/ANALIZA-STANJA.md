# Analiza stanja: šta je gdje i šta je aktuelno (16. 12. 2026., uveče)

Sve je utvrđeno samo čitanjem. Ništa nije mijenjano, ništa nije poslano na R2, nema commita.

## 1. Četiri mjesta, četiri uloge

| Mjesto | Šta je | GitHub |
|---|---|---|
| `C:\Projekti\3D mapa Sanskog Mosta` | Kod generatora (Blender skripte), gradska scena `generator\build\grad\scena.blend`, 4 JSON-a mape u `public\mapa`, **i gradske pločice koje su danas na živoj stranici** | `mehocatic/sanskimost-3D-maps` |
| `C:\Projekti\mapa-opcina` | Worktree grane `opcina`. Pločice općine, oštrog sloja i svih ostrva (`public\mapa`, ~7 GB, nije u gitu) | ista repo, grana `opcina` |
| `C:\Users\Administrator\Desktop\vodopad` | **Web stranica** sanskimost.pages.dev (Cloudflare Pages). `3d-mapa\` je gotov build mape, `map-app\src\` njen izvorni kod, `tools\upload-r2.ps1` šalje pločice na R2 | `mehocatic/sanskimost` |
| R2 `karta-sanski-most/tiles` | Pločice koje stranica učitava, javno `pub-295d…r2.dev/tiles/` | — |

Dodatno postoje još 20 starih `C:\Projekti\mapa-*` worktree-ova i 12 u `.claude\worktrees`. Za objavu nisu potrebni, ali zbunjuju.

## 2. Šta je zapravo na živoj stranici

- Stranica učitava sve s R2 (provjereno u pregledniku). Zadnje slanje na R2 je bilo **14. 12.**: najnoviji datum na R2 je 14.12. u 14:31.
- Slanje je uradila **stara verzija** `tools\upload-r2.ps1` (commit od 13.12.). Ona je slala:
  1. **grad i sve ostalo iz `3D mapa Sanskog Mosta\public\mapa`**, pa
  2. `mapa-opcina\public\mapa` s `--ignore-existing`, dakle bez prepisivanja onoga što je već poslano.
- Poređenje 8.306 nasumičnih pločica (MD5 na R2 naspram MD5 lokalno):
  - **Grad na R2 = grad iz glavnog projekta** (325 od 325 uzoraka isto). To je render od **13.12. u 19:33**.
  - Općina, oštri sloj i ostrva na R2 = `mapa-opcina` u stanju od 14.12.
  - Dio oštrog sloja na R2 (~10 % uzorka) su komadi "sive plohe" od 13.12. koji su tada bili u glavnom projektu. Sada su premješteni u `C:\Projekti\_radno\arhiva-1312`.
- Kod mape na stranici (`map-app\src`) se **razlikuje** od `src\mapa` u glavnom projektu: stranica ima svoje dodatke (`fotografije-mjesta.ts`, `mjesta-dopune.ts`, `stambene-zgrade.ts`, teme). Mjerodavan je kod na stranici.

## 3. Šta je novije lokalno (nema ga na stranici)

U `mapa-opcina` je novije (14.–16.12.):
- **Rudnik Lager i jezero u Fajtovcima**: sloj `fajtovci-lager` postoji samo lokalno. Na R2 ga nema, a nema ga ni u živom `slojevi.json`.
- **Džamija u Hrustovu** i ostrva Hrustovo, Hrustovo-sport, Vrhpolje (3 ostrva), Slapovi Sanice, Mostišće, Kamengrad, Stadion Rudara i Stari Majdan: ponovo renderovano 14.–15.12.
- **Oštri sloj** oko Hrustova, Vrhplja, Sanice i bogomolja (15.12.).
- `slojevi.json` (glavni projekat) ima dodan Lager i izmijenjene poglede.

Samo u probnim folderima, nije u izvoru:
- **Žuti Mašinski most** i nova svijetloplava voda s tokom u gradu: `generator\build\grad-voda-20261216\slojevi`.
- Voda uz rijeke u oštrom sloju: `rijeke-20261216`. Voda na ostrvima: `ostrva-voda-20261216`. Ušće Sanice: `usce-zavrsno-20261216`.

## 4. GLAVNI PROBLEM: lokalni grad je na mnogo mjesta lošiji od živog

Grad u `mapa-opcina` je kopiran iz `mapa-popravke` (render 14.12.). Na 15.12. su na njega dodane zelene vodene zakrpe (4.516 fajlova, boja koju si odbio). Uporedne slike su u ovom folderu:
- `1-industrijska-zona…jpg`: lokalno ima **velike sive asfaltne ploče** preko livada i parkinga. Živi grad ih nema.
- `2-centar…jpg`: na živom su detalji (staze, igrališta, bazen) i svijetloplavi potok. Lokalni potok je tamnozelen, a detalji su drugačiji ili ih nema.
- `3-stadion-sana…jpg`: živa Sana je svijetloplava. Lokalna je tamna, a uz stadion se opet vidi siva ploča.
- `0-grad-razlike-ljubicasto.jpg`: ljubičasto je sve što se razlikuje (Sana, šume na jugu, grupe zgrada).

**Posljedica:** pripremljeni rad `grad-voda-20261216` je spajan na **lokalni (lošiji) grad**. Ako bi se takav prenio u izvor i na R2, popravila bi se voda i Mašinski most, ali bi se **izgubilo ono što je na stranici dobro** (Zdena, 17. VKB, uredne površine bez sivih ploča). To se uklapa u ono što si primijetio: „jedna mapa je na stranici, na drugoj se radi“.

## 5. Prijedlog kako to srediti (ništa od ovoga nije urađeno, čeka tvoje „da“)

1. **Jedna osnova za grad = živi grad** (`3D mapa Sanskog Mosta\public\mapa\grad*`, isti je kao na R2). Napraviti radnu kopiju (ne u izvor).
2. Na tu osnovu ponovo primijeniti **samo vodene piksele** iz `grad-voda-20261216` (njegov `spoji.py` već mijenja samo vodu) i ispravku ruba za **žuti Mašinski most**. Prije/poslije slike za tvoju provjeru.
3. Općinu, oštri sloj i ostrva zadržati iz `mapa-opcina` (tu je lokalno novije: Lager, Hrustovo itd.). Ispravke vode iz `rijeke-20261216` i `ostrva-voda-20261216` također dati na pregled prije/poslije.
4. Tek kad sve odobriš: sigurnosna kopija, pa prenos u `mapa-opcina\public\mapa`. Zatim `upload-r2.ps1 -Probno` (nova verzija već šalje sve iz `mapa-opcina`), pa slanje na R2 samo uz tvoje „da“.
5. Pospremanje (kasnije, uz pitanje za svaki folder): stari `mapa-*` worktree-ovi i dvije kopije koda mape (stranica i glavni projekat).

## 6. Dopuna: voda kao na stranici (korisnik želi zadržati svijetloplavu vodu sa stranice)

- Ostrva renderovana lokalno 14.–15.12. imaju **tamnozelenu vodu** (zajednička paleta `kit.VODA_*`): `vrhpolje-most`, `slapovi-sanice`, vjerovatno i `mostisce`, `kamengrad`, `stadion-rudara`, `stari-majdan`, te oštri sloj oko Vrhplja i Sanice. Na stranici je voda u tim slojevima svijetloplava.
- Lokalni sloj `hrustovo` nema vode i ima popravljenu džamiju (na stranici je bijela mrlja). Može se uzeti bez problema s bojom vode.
- `fajtovci-lager` (Lager i jezero) ne postoji na R2. To su nove pločice, ništa postojeće ne bi prepisale.
- **OPASNO:** trenutna (necommitana) verzija `vodopad\tools\upload-r2.ps1`, kao i `scripts\objavi_plocice.ps1`, šalju CIJELI `mapa-opcina` s `--checksum`. To bi prepisalo dobar živi grad lošijim lokalnim gradom i stavilo zelenu vodu. Ne pokretati ih bez `-Probno` dok se ne napravi ograničen popis fajlova.
- Siguran put: R2 ostaje osnova, a šalju se samo odobreni fajlovi po popisu (`rclone copy --files-from`, prvo `--dry-run`): Lager, Hrustovo, ispravka Mašinskog mosta (zakrpa na živom `grad-rub`), uz `slojevi.json` sa stranice kojem je dodan samo Lager.

## 7. Džamija u Hrustovu i drveće na Šušnjaru

- **Hrustovo:** na stranici je umjesto džamije bijela mutna mrlja sa samo munarom. Lokalno je džamija ispravna, a vode u blizini nema (slika 6). Za stranicu treba uzeti sloj `hrustovo-*` (15.12.) i samo one komade oštrog sloja oko te džamije. Ponovni render komada od 15.12. obuhvata i Vrhpolje, Sanicu i gradske džamije uz Sanu, a ti komadi imaju zelenu vodu, pa ne smiju ići cijeli.
- **Uski prelazi rub-slojeva** („nema duhova stabala“, commit 6dcf24164, 14.12. u 15:44) **već su na stranici**: R2 `grad-rub` je poslan 14.12. u 16:45, a rubovi ostrva od 20:07 do 21:01, svi poslije te popravke. Izuzetak su ostrva ponovo renderovana 15.12., koja na R2 imaju verziju od 14.12.
- **Šušnjar:** ovdje je lokalno lošije od stranice (slika 7: siva ploča oko fabrike, zelena jezera, manje drveća u parku). Drveće „skače“ kad se mijenja zum zato što su općina, oštri sloj i grad odvojeni renderi s drugačije raspoređenim drvećem. Na R2 je oštri sloj uz to mješavina dvije generacije (7.–9.12. i komadi od 13.12.). Lokalna popravka „stabla iz oštrog sloja“ (969495c15) važi samo za ostrva, ne za grad. Lokalno zato nema gotove popravke za Šušnjar.

## Napomene
- rclone ključevi se upisuju ručno pri svakom pokretanju `upload-r2.ps1` i nigdje nisu snimljeni. Zato ja ne mogu ni čitati R2 kroz rclone. Poređenje je urađeno preko javne adrese (samo čitanje).
- Trenutno ne radi nijedan render. Blender od 14.12. je samo otvoren prozor.
