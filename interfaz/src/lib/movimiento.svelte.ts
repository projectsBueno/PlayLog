// Animaciones y transiciones.
//
// Hay dos tipos de animación en Playlog:
//   1. Las de Svelte (transition:fly, animate:flip...): elementos que aparecen, desaparecen o se recolocan.
//   2. Las "View Transitions" del navegador: al cambiar de página o abrir la ficha de un juego, el navegador
//      hace una "foto" de la pantalla antes y otra después, y anima el paso de una a otra. Así, por ejemplo,
//      la portada de un juego "vuela" desde la rejilla hasta su ficha.
// Todo se apaga si desactivas las animaciones en el menú o si tu sistema pide "reducir movimiento".

import { tick } from 'svelte';

export const preferencias = $state({ movimiento: true });

/** Duración de una animación: la que se pide, o 0 si las animaciones están apagadas. */
export function dur(ms: number): number {
  return preferencias.movimiento ? ms : 0;
}

type Cambio = () => void | Promise<void>;

let enCurso: ViewTransition | null = null;

/**
 * Ejecuta "cambio" con una View Transition (si el navegador la soporta y hay animaciones).
 * tipo: 'pagina' | 'tema' | 'ficha' ... se pone en <html data-transicion="..."> para que el CSS
 * elija la animación adecuada (ver estilos/animaciones.css).
 */
export async function transicionVista(cambio: Cambio, tipo = 'pagina', datos: Record<string, string> = {}) {
  const html = document.documentElement;
  if (!preferencias.movimiento || typeof document.startViewTransition !== 'function') {
    await cambio();
    return;
  }
  enCurso?.skipTransition();
  html.dataset.transicion = tipo;
  for (const [clave, valor] of Object.entries(datos)) html.style.setProperty(`--vt-${clave}`, valor);
  const transicion = document.startViewTransition(async () => {
    await cambio();
    await tick();
  });
  enCurso = transicion;
  try {
    await transicion.finished;
  } catch {
    /* la transición se ha saltado: no pasa nada */
  } finally {
    if (enCurso === transicion) {
      delete html.dataset.transicion;
      enCurso = null;
    }
  }
}
