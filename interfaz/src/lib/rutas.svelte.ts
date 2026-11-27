// Navegación entre páginas sin recargar (lo que se llama una "SPA", aplicación de una sola página).
//
// La dirección del navegador (/biblioteca?estado=pendiente) dice qué página se ve y con qué filtros.
// Al pulsar un enlace no se pide otra página al servidor: se cambia la dirección con history.pushState
// y Svelte dibuja la página nueva, con su animación. Los botones Atrás/Adelante también funcionan.

import { transicionVista } from './movimiento.svelte';

export const PAGINAS = ['inicio', 'biblioteca', 'sagas', 'listas', 'estadisticas', 'datos'] as const;
export type Pagina = (typeof PAGINAS)[number];

function paginaDeRuta(ruta: string): Pagina | null {
  const nombre = ruta.replace(/^\/+|\/+$/g, '') || 'inicio';
  return (PAGINAS as readonly string[]).includes(nombre) ? (nombre as Pagina) : null;
}

function rutaDePagina(pagina: Pagina): string {
  return pagina === 'inicio' ? '/' : `/${pagina}`;
}

class Rutas {
  pagina = $state<Pagina>(paginaDeRuta(location.pathname) ?? 'inicio');
  consulta = $state(new URLSearchParams(location.search));
  noEncontrada = $state(paginaDeRuta(location.pathname) === null);

  constructor() {
    // Botones Atrás / Adelante del navegador (las ventanas abiertas las gestiona ui.svelte.ts)
    window.addEventListener('popstate', () => this.sincronizar(true));
  }

  /** Lee la dirección actual del navegador. */
  sincronizar(animar = false) {
    const nueva = paginaDeRuta(location.pathname);
    const cambiaPagina = (nueva ?? 'inicio') !== this.pagina;
    const aplicar = () => {
      this.noEncontrada = nueva === null;
      this.pagina = nueva ?? 'inicio';
      this.consulta = new URLSearchParams(location.search);
    };
    if (animar && cambiaPagina) transicionVista(aplicar, 'pagina', { sentido: '-1' });
    else aplicar();
  }

  /** Ir a otra página (con transición). */
  ir(pagina: Pagina, consulta: Record<string, string> = {}) {
    const parametros = new URLSearchParams(consulta);
    const url = rutaDePagina(pagina) + (parametros.size ? `?${parametros}` : '');
    if (url === location.pathname + location.search) {
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
    const sentido = PAGINAS.indexOf(pagina) >= PAGINAS.indexOf(this.pagina) ? '1' : '-1';
    transicionVista(() => {
      history.pushState({}, '', url);
      this.noEncontrada = false;
      this.pagina = pagina;
      this.consulta = parametros;
      window.scrollTo(0, 0);
    }, 'pagina', { sentido });
  }

  /** Cambia los parámetros de la dirección (filtros) sin crear una entrada nueva en el historial. */
  ponerConsulta(valores: Record<string, string | null | undefined>) {
    const parametros = new URLSearchParams(location.search);
    for (const [clave, valor] of Object.entries(valores)) {
      if (valor === null || valor === undefined || valor === '') parametros.delete(clave);
      else parametros.set(clave, valor);
    }
    const url = location.pathname + (parametros.size ? `?${parametros}` : '');
    history.replaceState(history.state, '', url);
    this.consulta = parametros;
  }

  enlace(pagina: Pagina) {
    return rutaDePagina(pagina);
  }
}

export const rutas = new Rutas();
