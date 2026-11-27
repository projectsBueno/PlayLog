import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

// Vite compila la interfaz (Svelte + TypeScript) y deja el resultado en playlog/web,
// que es la carpeta que sirve el servidor de Python.
export default defineConfig({
  plugins: [svelte()],
  build: {
    outDir: '../playlog/web',
    emptyOutDir: true,
    target: 'es2022',
    chunkSizeWarningLimit: 900,
  },
  server: {
    // Con "npm run dev" la interfaz se recarga sola al editar; las peticiones a la API van al servidor de Python
    proxy: { '/api': 'http://localhost:8000', '/media': 'http://localhost:8000' },
  },
});
