import { defineConfig, type Connect, type Plugin } from 'vite';
import { resolve, join, extname, sep } from 'node:path';
import { createReadStream, existsSync, readdirSync, rmSync, statSync } from 'node:fs';

// Pločice cijele općine (nekoliko GB) nisu u gitu. Razvojni server ih čita samo iz jednog foldera
// (mapa-opcina ili MAPA_PLOCICE), da se generacije rendera iz različitih foldera ne miješaju pločicu po pločicu.
// Četiri datoteke s podacima karte uvijek se čitaju iz glavnog projekta.
function plociceOpcine(): Plugin {
  const IZVOR = resolve(process.env.MAPA_PLOCICE || join(__dirname, '../mapa-opcina/public/mapa'));
  const PODACI = resolve(__dirname, 'public/mapa');
  const VRSTE: Record<string, string> = { '.json': 'application/json', '.dzi': 'application/xml', '.webp': 'image/webp' };
  const IZ_GITA = new Set(['/objekti.json', '/objekti-dodatni.json', '/svjetla.json', '/slojevi.json']);
  const dodaj = (middlewares: Connect.Server) => {
    middlewares.use('/mapa', (req, res, next) => {
      let put: string;
      try {
        put = decodeURIComponent((req.url || '').split('?')[0]);
      } catch {
        res.statusCode = 400;
        return res.end();
      }
      const vrsta = VRSTE[extname(put)];
      if (!vrsta) return next();
      const korijen = IZ_GITA.has(put) ? PODACI : IZVOR;
      const fajl = resolve(korijen, '.' + put);
      const zapis = fajl.startsWith(korijen + sep) && statSync(fajl, { throwIfNoEntry: false });
      if (!zapis || !zapis.isFile()) {
        res.statusCode = 404;
        return res.end();
      }
      res.setHeader('Content-Type', vrsta);
      res.setHeader('Content-Length', zapis.size);
      res.setHeader('Cache-Control', 'no-cache');
      if (req.method === 'HEAD') return res.end();
      createReadStream(fajl).on('error', (err) => res.destroy(err)).pipe(res);
    });
  };
  return {
    name: 'plocice-opcine',
    configureServer: (server) => dodaj(server.middlewares),
    configurePreviewServer: (server) => dodaj(server.middlewares),
  };
}

// Objava s pločicama na zasebnom hostingu (VITE_PLOCICE): u dist/mapa ostaje samo stranica.
function bezPlocica(): Plugin {
  let dist = '';
  return {
    name: 'bez-plocica',
    apply: 'build',
    configResolved(c) { dist = resolve(c.root, c.build.outDir); },
    closeBundle() {
      const mapa = join(dist, 'mapa');
      if (!process.env.VITE_PLOCICE || !existsSync(mapa)) return;
      for (const ime of readdirSync(mapa)) if (ime !== 'index.html') rmSync(join(mapa, ime), { recursive: true, force: true });
    },
  };
}

// Dvije stranice: interaktivni 3D atlas (index.html) i izometrijska karta iz generatora (mapa/index.html).
export default defineConfig({
  plugins: [plociceOpcine(), bezPlocica()],
  build: {
    rollupOptions: {
      input: {
        atlas: resolve(__dirname, 'index.html'),
        mapa: resolve(__dirname, 'mapa/index.html'),
      },
    },
  },
});
