// Estado de la interfaz: ventanas abiertas, avisos, menú contextual...
//
// Ventanas (modales): cada ventana que se abre añade una entrada al historial del navegador.
// Así, en el móvil, el gesto o botón "Atrás" cierra la ventana en vez de salir de la app,
// que es lo que la gente espera de una app de verdad.

import { rutas, type Pagina } from './rutas.svelte';

export type TipoModal =
  | 'juego' | 'formulario-juego' | 'completar' | 'sorteo' | 'saga' | 'formulario-saga' | 'lista'
  | 'formulario-lista' | 'confirmar' | 'personalizar' | 'conectar' | 'atajos' | 'paleta' | 'mas' | 'anadir-a-lista';

export interface Modal {
  id: number;
  tipo: TipoModal;
  props: Record<string, any>;
}

export interface Aviso {
  id: number;
  texto: string;
  tipo: 'exito' | 'error' | 'info';
  icono?: string;
  accion?: { texto: string; hacer: () => void };
  duracion: number;
}

export interface OpcionesConfirmar {
  titulo: string;
  texto?: string;
  boton?: string;
  peligro?: boolean;
}

let contador = 0;

class UI {
  modales = $state<Modal[]>([]);
  avisos = $state<Aviso[]>([]);
  menu = $state<{ x: number; y: number; juegoId: number } | null>(null);
  /** Id del juego cuya portada debe "volar" a la ficha (transición de elemento compartido). */
  portadaViajera = $state<number | null>(null);

  private esperandoAtras: (() => void)[] = [];

  constructor() {
    window.addEventListener('popstate', (evento) => {
      const nivel = evento.state?.modales ?? 0;
      if (this.modales.length > nivel) this.modales = this.modales.slice(0, nivel);
      const esperas = this.esperandoAtras;
      this.esperandoAtras = [];
      esperas.forEach((f) => f());
    });
  }

  // -----------------------------------------------------------------
  // Ventanas
  // -----------------------------------------------------------------
  abrir(tipo: TipoModal, props: Record<string, any> = {}): number {
    this.menu = null;
    const modal = { id: ++contador, tipo, props };
    this.modales.push(modal);
    history.pushState({ ...history.state, modales: this.modales.length }, '');
    return modal.id;
  }

  /** Cierra una ventana (y las que tenga encima). Devuelve una promesa que se cumple al terminar. */
  cerrar(id?: number): Promise<void> {
    const indice = id === undefined ? this.modales.length - 1 : this.modales.findIndex((m) => m.id === id);
    if (indice < 0) return Promise.resolve();
    const cuantas = this.modales.length - indice;
    if ((history.state?.modales ?? 0) === this.modales.length) {
      return new Promise((resolver) => {
        this.esperandoAtras.push(resolver);
        history.go(-cuantas);
      });
    }
    this.modales = this.modales.slice(0, indice);
    return Promise.resolve();
  }

  cerrarTodas(): Promise<void> {
    return this.modales.length ? this.cerrar(this.modales[0].id) : Promise.resolve();
  }

  /** Cierra las ventanas abiertas y va a otra página. */
  async navegar(pagina: Pagina, consulta: Record<string, string> = {}) {
    await this.cerrarTodas();
    rutas.ir(pagina, consulta);
  }

  abierta(tipo: TipoModal) {
    return this.modales.some((m) => m.tipo === tipo);
  }

  // -----------------------------------------------------------------
  // Avisos (los mensajitos que aparecen abajo)
  // -----------------------------------------------------------------
  avisar(texto: string, opciones: Partial<Omit<Aviso, 'id' | 'texto'>> = {}): number {
    const aviso: Aviso = { id: ++contador, texto, tipo: 'exito', duracion: opciones.accion ? 6000 : 3800, ...opciones };
    this.avisos.push(aviso);
    if (this.avisos.length > 4) this.avisos.shift();
    return aviso.id;
  }

  error(error: unknown) {
    const texto = error instanceof Error ? error.message : String(error);
    this.avisar(texto, { tipo: 'error', icono: 'alert-triangle', duracion: 6500 });
  }

  quitarAviso(id: number) {
    this.avisos = this.avisos.filter((a) => a.id !== id);
  }

  // -----------------------------------------------------------------
  // Confirmar ("¿Seguro que quieres...?")
  // -----------------------------------------------------------------
  confirmar(opciones: OpcionesConfirmar): Promise<boolean> {
    return new Promise((resolver) => {
      this.abrir('confirmar', { ...opciones, resolver });
    });
  }
}

export const ui = new UI();
