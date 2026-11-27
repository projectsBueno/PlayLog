// Atajos de teclado (en el ordenador). "G" seguido de una letra lleva a una página: G B = Biblioteca.

import { ui } from './ui.svelte';
import { ENLACES } from './navegacion';
import { nuevoJuego, sortear } from './acciones';

let esperandoSegunda = false;
let temporizador: ReturnType<typeof setTimeout>;

function escribiendo(destino: EventTarget | null) {
  return destino instanceof HTMLElement && !!destino.closest('input, textarea, select, [contenteditable="true"]');
}

export function alPulsarTecla(evento: KeyboardEvent) {
  // Ctrl+K / ⌘K: la paleta de comandos, desde cualquier sitio
  if ((evento.ctrlKey || evento.metaKey) && evento.key.toLowerCase() === 'k') {
    evento.preventDefault();
    if (ui.abierta('paleta')) ui.cerrar(ui.modales.find((m) => m.tipo === 'paleta')?.id);
    else ui.abrir('paleta');
    return;
  }
  if (evento.ctrlKey || evento.metaKey || evento.altKey || escribiendo(evento.target) || ui.modales.length || ui.menu) return;

  const tecla = evento.key.toLowerCase();
  if (esperandoSegunda) {
    esperandoSegunda = false;
    clearTimeout(temporizador);
    const enlace = ENLACES.find((e) => e.atajo === tecla);
    if (enlace) {
      evento.preventDefault();
      ui.navegar(enlace.pagina);
    }
    return;
  }
  if (tecla === 'g') {
    esperandoSegunda = true;
    temporizador = setTimeout(() => (esperandoSegunda = false), 1200);
  } else if (tecla === '/') {
    evento.preventDefault();
    ui.abrir('paleta');
  } else if (tecla === 'n') {
    evento.preventDefault();
    nuevoJuego();
  } else if (tecla === 'r') {
    evento.preventDefault();
    sortear();
  } else if (evento.key === '?') {
    evento.preventDefault();
    ui.abrir('atajos');
  }
}
