// Aplica tus ajustes de aspecto a la página: estilo, tema, color de acento, tamaño de portadas
// y animaciones. Se hace poniendo atributos en la etiqueta <html> (data-estilo="medieval"...),
// y el CSS de cada estilo se activa solo según esos atributos.

import { preferencias } from './movimiento.svelte';
import type { Ajustes } from '../tipos';

const COLOR_BARRA: Record<string, [string, string]> = {
  // [oscuro, claro]: color de la barra del navegador en el móvil
  moderno: ['#13101E', '#F4F2FA'], medieval: ['#16100A', '#E8DAB8'], galactico: ['#05070D', '#DCE1E7'],
  cyberpunk: ['#0A0A0F', '#E9EAEC'], arcade: ['#0B0618', '#F1E9D6'], synthwave: ['#120725', '#FCE9F1'],
};

export function temaEfectivo(tema: string): 'oscuro' | 'claro' {
  if (tema === 'sistema') return matchMedia('(prefers-color-scheme: light)').matches ? 'claro' : 'oscuro';
  return tema === 'claro' ? 'claro' : 'oscuro';
}

export function aplicarAspecto(ajustes: Ajustes) {
  const html = document.documentElement;
  const tema = temaEfectivo(ajustes.tema);
  html.dataset.estilo = ajustes.estilo;
  html.dataset.tema = tema;
  if (ajustes.estilo === 'moderno') html.dataset.acento = ajustes.acento;
  else delete html.dataset.acento;
  html.dataset.portadas = ajustes.tamano_portadas;
  const reducido = !ajustes.animaciones || matchMedia('(prefers-reduced-motion: reduce)').matches;
  html.dataset.movimiento = reducido ? 'reducido' : 'normal';
  preferencias.movimiento = !reducido;
  const colores = COLOR_BARRA[ajustes.estilo] ?? COLOR_BARRA.moderno;
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', colores[tema === 'claro' ? 1 : 0]);
}
