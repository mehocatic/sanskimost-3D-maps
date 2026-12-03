import { defineConfig } from 'vite';
import { resolve } from 'node:path';

// Dvije stranice: interaktivni 3D atlas (index.html) i izometrijska karta iz generatora (mapa/index.html).
export default defineConfig({
  build: {
    rollupOptions: {
      input: {
        atlas: resolve(__dirname, 'index.html'),
        mapa: resolve(__dirname, 'mapa/index.html'),
      },
    },
  },
});
