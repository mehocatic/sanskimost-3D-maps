# Objava karte

Stranica karte je mala (oko 3 MB). Pločice zauzimaju više gigabajta i idu na zaseban hosting.
Predviđen je Cloudflare R2. Ključeve upisuj samo u `rclone config`, nikad u projekat ili razgovor.

## Jednom: priprema

1. Napravi Cloudflare račun i uključi R2, pa napravi bucket `karta-sanski-most`.
2. Javna adresa bucketa: vlastita poddomena (npr. `plocice.tvojadomena.ba`; domena mora biti na Cloudflareu).
   Adresa `r2.dev` služi samo za probu, jer je ograničena.
3. U postavkama bucketa, CORS pravilo (upiši adresu sajta na kojem je karta):

   ```json
   [{ "AllowedOrigins": ["https://tvojadomena.ba"], "AllowedMethods": ["GET", "HEAD"], "AllowedHeaders": ["*"] }]
   ```

4. Napravi R2 API token (čitanje i pisanje samo za taj bucket), pa instaliraj i podesi rclone
   (tip `s3`, provider `Cloudflare`, naziv `r2`):

   ```powershell
   winget install Rclone.Rclone
   ```

   ```powershell
   rclone config
   ```

## Svaka objava

Pokreće se iz glavnog foldera projekta.

1. Ako su gradske pločice ponovo renderovane, obnovi gradski sloj na karti općine:

   ```powershell
   python generator/opcina/rubovi.py grad
   ```

2. Provjeri razlike prema R2 u probnom prolazu. Skripta poredi sadržaj pločica iz `mapa-opcina/public/mapa` i četiri JSON datoteke iz glavnog projekta.

   ```powershell
   .\scripts\objavi_plocice.ps1 -Odrediste r2:karta-sanski-most/tiles -Probno
   ```

3. Nakon izričitog odobrenja ponovi komandu bez `-Probno`, pa izgradi stranicu s adresom koja uključuje prefiks `/tiles/`:

   ```powershell
   $env:VITE_PLOCICE = 'https://plocice.tvojadomena.ba/tiles/'; npm run build
   ```

4. Sadržaj foldera `dist` prenesi na hosting sajta. Karta je na `/mapa/` (korijen je stari 3D atlas).
   Ako ne ide u korijen domene, izgradi s `npm run build -- --base /putanja/`.

Provjereno lokalno: izgradnja s `VITE_PLOCICE` na drugoj adresi učitava pločice i podatke s nje.
