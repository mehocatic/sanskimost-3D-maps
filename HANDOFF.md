# HANDOFF: nastavak rada (Codex)

Stanje 15.12.2026. Radna grana: `claude/project-thread-h5oe2j` (pushana, nije spojena u `main`, nema PR-a).

## Šta je projekat

Izometrijska 3D mapa općine Sanski Most (OpenSeadragon, pločice se renderuju u Blenderu). Postoji i odvojena stranica
`sanskimost.pages.dev` (repo `github.com/mehocatic/sanskimost`, folderi `3d-mapa`, `map-app`, `docs`, `js`, `css`, ...).
Cilj korisnika je jedan projekat: mapa na Cloudflare R2, spojena sa stranicom. Taj repo ovdje nije kloniran, pa o njemu
znam samo ono što piše u komentarima commitova ("Poveži 3D mapu s pločicama na R2", "Dodaj lokalni pregled spojene stranice
i mape"). Prvi korak u Codexu je pročitati `3d-mapa/` i `map-app/` u tom repou i vidjeti šta je već spojeno.

## Gdje je šta (mapa je razbacana)

| Mjesto | Šta je |
|---|---|
| `C:\Projekti\3D mapa Sanskog Mosta` (git, `main`) | Kod: `generator\` (Blender skripte), `generator\opcina\` (oštri sloj, ostrva), `src\mapa\` (stranica `/mapa`), `vite.config.ts`, `OBJAVA.md`, `scripts\objavi_plocice.ps1` |
| `C:\Projekti\mapa-opcina` (git worktree, grana `opcina`) | **Jedini izvor pločica**: `public\mapa\` (oko 7 GB, nije u gitu) i `generator\build\` (međupodaci i scene, nije u gitu) |
| `C:\Projekti\mapa-popravke` | Stariji worktree, grad od 14.12. (kopiran u mapa-opcina) |
| `C:\Projekti\mapa-*` ostalo | Stari worktree-ovi pojedinih popravki, nisu potrebni za objavu |
| `C:\Projekti\_radno\arhiva-1312` | Pločice od 13.12. koje su bile u main (premještene, ne brisati) |
| `C:\Projekti\_radno\arhiva-opcina-grad-0712` | Stare gradske pločice od 7.12. |
| `C:\Projekti\_radno\poredjenje-1412` | Slike prije/poslije |
| `C:\Projekti\_radno\render-1412` | Logovi rendera, `popravi_krugove.py` (zakrpa `tlo.npy`) i rezerva starih krugova (`tlo-krugovi-staro.npz`) |
| `C:\Projekti\_radno\probe-voda` | Probni renderi, oko 1,4 GB, može se obrisati |

Pravila: ne mijenjati `modeli\`; ne commitati pločice (.git je oko 4 GB).

## Odakle server uzima pločice

`vite.config.ts` (plugin `plociceOpcine`) uzima pločice isključivo iz `MAPA_PLOCICE` ili `../mapa-opcina/public/mapa`.
Iz `public/mapa` glavnog repoa uzimaju se samo JSON podaci: `objekti.json`, `objekti-dodatni.json`, `svjetla.json`,
`slojevi.json`. Prije toga je server miješao generacije po pločici (main pa mapa-opcina), što je kvarilo rubove.

## Dev server i render

```powershell
cd "C:\Projekti\3D mapa Sanskog Mosta"
npx vite --port 5180
```

Stranica: `http://localhost:5180/mapa/?mjesto=<id>&noc=0&zima=0` (npr. `hrustovo`, `vrhpolje-most`, `slapovi-sanice`).

Oštri sloj (0,35 m/px; 19627 rendera, 2363 komada, 0,5 do 0,6 s po renderu, 147 do 186 min po varijanti):

```powershell
$env:KARTA_BUILD='C:/Projekti/mapa-opcina/generator/build'; $env:KARTA_IZLAZ='C:/Projekti/mapa-opcina/public/mapa'
$env:NOC='0'; $env:ZIMA='0'   # varijante: dan, NOC=1, ZIMA=1, oboje
python generator/opcina/ostro.py --blizu x,z,r --ponovo         # komadi blizu tačke (x,z,r mogu biti odvojeni sa ;)
python generator/opcina/ostro.py --tacke "x,z;x,z" --ponovo     # komadi u čijem se pogledu nalaze tačke (preciznije od --blizu)
```

Napomena: u `--blizu` se udaljenost mjeri od sredine komada u ravni pogleda, koja nije ista za sva četiri azimuta
(45, 135, 225, 315), pa mali radijus promašuje komade. Zato je dodan `--tacke`. Svaki poziv radi sva četiri azimuta.

Ostrva (detaljna mjesta, 0,12 do 0,22 m/px) se grade i renderuju zasebno, po mjestu i varijanti:

```powershell
# gradnja scene (Blender), pa pločice, pa DZI, pa rubovi
$B = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$env:OKVIR='hrustovo'
& $B -b --python-exit-code 1 --python generator/opcina/hrustovo.py -- hrustovo
& $B -b "$env:KARTA_BUILD/hrustovo/scena.blend" --python generator/blender/plocice.py
python generator/faze/dzi.py ; python generator/opcina/rubovi.py hrustovo
```

Skripta za 10 ostrva u 4 varijante je u `C:\Projekti\_radno\render-1412\ostrva.sh`. Cijeli oštri sloj ne renderovati bez
odobrenja korisnika (oko 11 sati za 4 varijante).

## Šta je urađeno u ovoj grani

- Jedan izvor pločica (mapa-opcina), gradski sloj od 14.12. kopiran u mapa-opcina.
- Zajednička paleta rijeka `kit.VODA_*` u `generator/blender/kit.py` (zelenkasto-smeđa uz obalu, tamnija s dubinom).
  Koriste je `ostro_scena.py`, `scena.py`, `sanica.py`, `ostrvo.py`, Mala Venecija, potoci na Kamengradu, stadionu Rudara
  i Starom Majdanu. Voda u pećinama, izvorima i vodopadima (Dabarska, Hrustovačka, Mulež, Japra itd.) namjerno je ostala
  s vlastitim bojama (svijetla tirkizna za vrela).
- Poravnanje obala rijeke na rubu ostrva s rijekom oštrog sloja (`sanica.uskladi_obale`): Slapovi Sanice i Mostišće.
- Most u Vrhpolju: isti asfalt kao cesta, bez crne trake uz obalu.
- Bijeli oblak oko džamija: uzrok je krug od 13 m koji `ostro_podaci.py` crta oko svih 67 bogomolja u `tlo.npy`.
  Izvorni kod sada crta mali zelenkasti krug od 6 m, a postojeći `tlo.npy` je zakrpan skriptom `popravi_krugove.py`
  (ne ponovnom generacijom).
- Ostrvo Hrustovo sada crta džamiju (prije je imala samo munaru koja viri).
- Renderovano: oštri sloj oko Hrustova, Vrhplja i Sanice (4 varijante), 10 ostrva (Hrustovo, Hrustovo-sport, Vrhpolje,
  Vrhpolje-most, Vrhpolje-mezarje, Slapovi Sanice, Mostišće, Kamengrad, Stadion Rudara, Stari Majdan) u 4 varijante,
  te komadi oko bogomolja.

## Šta ostaje

1. Mrlja kod džamije u Hrustovu: prvi render komada oko bogomolja je promašio dio komada (zbog `--blizu`). Ponovni render
   s `--tacke` za sve bogomolje u sve 4 varijante (provjeri jesu li pločice `ostro-225_files/17/200_72.webp` itd.
   noviji od zakrpe tla). Provjeri na `?mjesto=hrustovo`.
2. Kontrast zelenila između ostrva i oštrog sloja (npr. Sanica): ostrva imaju stvarne sjene reljefa, oštri sloj ne.
   Nije mjereno ni popravljeno.
3. Rub rijeke na Blihe i Japri (vlastiti potoci) nije mjeren u odnosu na oštri sloj.
4. Prilaz sportskom centru u Hrustovu: korisnik je spomenuo da nije uredan, nije detaljno pregledan.
5. "Kolina" iz prvobitnog zadatka je nejasna stavka (korisnik ne zna šta je), preskočena.
6. Zima i rub grada: `grad-zima*` i `grad-rub*` su privremeno kopirani iz main-a (13.12./14.12.) u mapa-opcina; novi
   render grada za te varijante nije urađen. Gradski sloj (Trg Ljiljana, Hamza-begova džamija) nije dirnut, a krug oko
   bogomolja u gradu je i dalje stari ako grad koristi vlastito tlo.
7. Voda u pećinama i izvorima nije usklađena (namjerno, vidi gore); potrebna je odluka korisnika.

## Objava na sajt (R2 i Cloudflare Pages)

Postojeći opis je u `OBJAVA.md`. Ukratko: pločice (oko 7 GB, oko 160.000 fajlova) idu na Cloudflare R2 bucket
(`karta-sanski-most` u opisu, tačno ime provjeriti), stranica se gradi s `VITE_PLOCICE=<javna adresa bucketa>/`.

Važno za Codex:
- `scripts/objavi_plocice.ps1` je napisan za staru podjelu: gradske pločice šalje iz `public\mapa` glavnog repoa, a ostalo
  iz mapa-opcina bez `grad*`. Sada je gradski sloj (14.12.) u mapa-opcina, pa treba poslati iz mapa-opcina, a gradske
  pločice iz main-a (13.12.) ne smiju prepisati novije. Prilagoditi skriptu prije slanja.
- Ništa ne slati na R2 i ništa ne objavljivati bez izričite riječi korisnika. Ključeve upisivati samo u `rclone config`.
- Slanje na R2 iz ove mašine nije isprobano.
- Sajt `sanskimost.pages.dev` i repo `mehocatic/sanskimost` imaju folder `3d-mapa` (commit "Poveži 3D mapu s pločicama na R2",
  prije 2 dana) i `map-app`. Treba utvrditi: kako stranica sada učitava mapu (adresa pločica, `VITE_PLOCICE`), da li je
  `3d-mapa` kopija ovog koda ili samo omotač, i da li pločice već stoje na R2 (koja generacija).
- Prijedlog plana spajanja: (1) u repou sajta pronaći gdje se mapa uključuje; (2) odlučiti da kod mape živi na jednom
  mjestu (npr. ovaj repo kao podmodul ili kopija `src/mapa` u `3d-mapa`); (3) generisati `dist` s `VITE_PLOCICE`;
  (4) probno `rclone copy --dry-run`, pa slanje tek uz odobrenje; (5) provjeriti CORS na bucketu za domen sajta.

## Git

Commiti na grani `claude/project-thread-h5oe2j`, pushana na `origin` (`mehocatic/sanskimost-3D-maps`). Pločice nikad
u git. Mali commiti, manje pushanja.
