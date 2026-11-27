// Punto de entrada de la interfaz: carga los estilos y "monta" la app en la página.

import { mount } from 'svelte';
import App from './App.svelte';
import './estilos/fuentes.css';
import './estilos/base.css';
import './estilos/componentes.css';
import './estilos/paginas.css';
import './estilos/animaciones.css';
import './estilos/temas/medieval.css';
import './estilos/temas/galactico.css';
import './estilos/temas/cyberpunk.css';
import './estilos/temas/arcade.css';
import './estilos/temas/synthwave.css';

const app = mount(App, { target: document.getElementById('app')! });

// El "service worker" permite instalar Playlog como app y abrirla aunque falle la conexión (ver public/sw.js).
// Los navegadores solo lo permiten en conexiones seguras: https://... o http://localhost.
if ('serviceWorker' in navigator && window.isSecureContext && import.meta.env.PROD) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => {
      /* sin service worker la app funciona igual, solo que no se puede instalar */
    });
  });
}

export default app;
