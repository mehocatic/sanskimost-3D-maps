import { defineConfig, type Plugin } from 'vite';
import { resolve, join, extname } from 'node:path';
import { createReadStream, existsSync, statSync } from 'node:fs';

// Pločice cijele općine (nekoliko GB) nisu u gitu: dok ih nema u public/mapa, razvojni server ih čita
// iz radnog foldera u kojem se renderuju (ili iz foldera MAPA_PLOCICE).
function plociceOpcine(): Plugin {
  const IZVOR = resolve(process.env.MAPA_PLOCICE || join(__dirname, '../mapa-opcina/public/mapa'));
  const VRSTE: Record<string, string> = { '.json': 'application/json', '.dzi': 'application/xml', '.webp': 'image/webp' };
  return {
    name: 'plocice-opcine',
    configureServer(server) {
      server.middlewares.use('/mapa', (req, res, next) => {
        const put = decodeURIComponent((req.url || '').split('?')[0]), vrsta = VRSTE[extname(put)];
        const fajl = join(IZVOR, put);
        if (!vrsta || !fajl.startsWith(IZVOR) || existsSync(join(__dirname, 'public/mapa', put)) || !existsSync(fajl)) return next();
        res.setHeader('Content-Type', vrsta);
        res.setHeader('Content-Length', statSync(fajl).size);
        res.setHeader('Cache-Control', 'no-cache');
        createReadStream(fajl).pipe(res);
      });
    },
  };
}

// Dvije stranice: interaktivni 3D atlas (index.html) i izometrijska karta iz generatora (mapa/index.html).
export default defineConfig({
  plugins: [plociceOpcine()],
  build: {
    rollupOptions: {
      input: {
        atlas: resolve(__dirname, 'index.html'),
        mapa: resolve(__dirname, 'mapa/index.html'),
      },
    },
  },
});
