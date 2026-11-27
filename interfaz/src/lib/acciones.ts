// Acciones que se pueden hacer desde muchos sitios (una tarjeta, la ficha, el menú contextual,
// la paleta de comandos...). Tenerlas aquí juntas garantiza que se comportan igual en todas partes:
// mismo aviso, misma opción de deshacer, misma animación.

import { almacen } from './estado.svelte';
import { ui } from './ui.svelte';
import { preferencias, transicionVista } from './movimiento.svelte';
import { lanzarConfeti } from './confeti';
import { aplicarAspecto } from './aspecto';
import type { DatosJuego } from '../tipos';

let origenPortada: HTMLElement | null = null;

/** Abre la ficha de un juego. Si se pasa la portada de origen, esta "vuela" hasta la ficha. */
export async function abrirFicha(id: number, origen?: HTMLElement | null) {
  if (!almacen.porId.get(id)) return;
  const conVuelo = !!origen && preferencias.movimiento && typeof document.startViewTransition === 'function';
  if (!conVuelo || !origen) {
    ui.portadaViajera = null;
    ui.abrir('juego', { id });
    return;
  }
  origenPortada = origen;
  origen.style.viewTransitionName = 'portada-viajera';
  await transicionVista(() => {
    origen.style.viewTransitionName = '';
    ui.portadaViajera = id;
    ui.abrir('juego', { id, conVuelo: true });
  }, 'ficha');
}

/** Cierra la ficha devolviendo la portada a su sitio (si sigue a la vista). */
export async function cerrarFicha(idModal: number, idJuego: number) {
  const destino = origenPortada?.isConnected ? origenPortada : null;
  const visible = destino && (() => {
    const r = destino.getBoundingClientRect();
    return r.bottom > 0 && r.top < innerHeight && r.width > 0;
  })();
  if (!destino || !visible || ui.portadaViajera !== idJuego || !preferencias.movimiento) {
    ui.portadaViajera = null;
    await ui.cerrar(idModal);
    return;
  }
  await transicionVista(async () => {
    ui.portadaViajera = null;
    destino.style.viewTransitionName = 'portada-viajera';
    await ui.cerrar(idModal);
  }, 'ficha');
  destino.style.viewTransitionName = '';
  origenPortada = null;
}

export function nuevoJuego(inicial: Partial<DatosJuego> = {}) {
  ui.abrir('formulario-juego', { inicial });
}

export function editarJuego(id: number) {
  ui.abrir('formulario-juego', { id });
}

function nombre(id: number) {
  return almacen.porId.get(id)?.nombre ?? 'El juego';
}

/** Cambia el estado de un juego y avisa (con opción de deshacer). */
export async function cambiarEstado(id: number, estado: string, texto?: string) {
  const anterior = almacen.porId.get(id)?.estado;
  if (!anterior || anterior === estado) return;
  if (estado === 'completado') {
    terminar(id);
    return;
  }
  try {
    await almacen.cambiarEstado(id, estado);
    const info = almacen.estado(estado);
    ui.avisar(texto ?? `«${nombre(id)}» → ${info.nombre}`, {
      icono: info.icono,
      accion: { texto: 'Deshacer', hacer: () => almacen.cambiarEstado(id, anterior).catch((e) => ui.error(e)) },
    });
  } catch (error) {
    ui.error(error);
  }
}

export const empezar = (id: number) => cambiarEstado(id, 'jugando', `¡A jugar! «${nombre(id)}» está en marcha`);
export const aparcar = (id: number) => cambiarEstado(id, 'pendiente', `«${nombre(id)}» vuelve al final de tu cola`);

/** "¡Terminado!": abre la ventana para ponerle nota. */
export function terminar(id: number) {
  ui.abrir('completar', { id });
}

/** Lo llama la ventana Completar al guardar: celebra con confeti. */
export async function completar(id: number, valoracion: number | null, opinion: string | null, origen?: { x: number; y: number }) {
  const juego = await almacen.completar(id, valoracion, opinion);
  const color = juego.color ? [juego.color] : [];
  lanzarConfeti(origen, [...color, '#FFC857', '#FF9A4D', '#FF5D8F', '#3DDBB4', '#7AA7FF', '#ffffff']);
  ui.avisar(`¡«${juego.nombre}» completado${valoracion !== null ? ` con un ${String(valoracion).replace('.', ',')}` : ''}!`, { icono: 'trophy' });
  const reto = almacen.ajustes.reto_anual;
  if (reto > 0) {
    const anio = String(new Date().getFullYear());
    const hechos = Object.values(almacen.completadosEn).filter((f) => f.startsWith(anio)).length;
    if (hechos === reto) setTimeout(() => ui.avisar(`🏆 ¡Reto ${anio} conseguido: ${reto} juegos completados!`, { icono: 'target', duracion: 7000 }), 900);
  }
  return juego;
}

export async function alternarFavorito(id: number) {
  try {
    const juego = await almacen.alternarFavorito(id);
    ui.avisar(juego.favorito ? `«${juego.nombre}» añadido a favoritos` : `«${juego.nombre}» ya no es favorito`, { icono: 'heart' });
  } catch (error) {
    ui.error(error);
  }
}

/** Manda un juego a la papelera (con opción de deshacer). */
export async function eliminar(id: number) {
  try {
    const juego = await almacen.aPapelera(id);
    ui.avisar(`«${juego.nombre}» enviado a la papelera`, {
      icono: 'trash',
      accion: { texto: 'Deshacer', hacer: () => almacen.restaurar(id).catch((e) => ui.error(e)) },
    });
  } catch (error) {
    ui.error(error);
  }
}

export function sortear() {
  ui.abrir('sorteo');
}

export function anadirALista(ids: number[]) {
  ui.abrir('anadir-a-lista', { ids });
}

/** Cambia el estilo o el tema con la animación de "círculo" que sale desde donde has pulsado. */
export async function cambiarAspecto(cambios: Record<string, unknown>, evento?: MouseEvent) {
  const x = evento?.clientX ?? innerWidth / 2;
  const y = evento?.clientY ?? 0;
  const radio = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
  let peticion: Promise<void> | undefined;
  // El cambio se aplica en pantalla al instante (dentro de la transición); el guardado en el
  // servidor sigue después, para no congelar la animación esperando a la red.
  await transicionVista(() => {
    peticion = almacen.cambiarAjustes(cambios);
    aplicarAspecto(almacen.ajustes);
  }, 'tema', { x: `${x}px`, y: `${y}px`, radio: `${radio}px` });
  try {
    await peticion;
  } catch (error) {
    aplicarAspecto(almacen.ajustes);
    ui.error(error);
  }
}
