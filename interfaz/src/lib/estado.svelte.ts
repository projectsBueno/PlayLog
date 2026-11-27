// El estado global de la aplicación: tus juegos, sagas, listas y ajustes.
//
// Con Svelte 5, una variable creada con $state() es "reactiva": cuando cambia, todo lo que se
// dibuja a partir de ella se actualiza solo. $derived() calcula un valor a partir de otros
// (por ejemplo, "la cola" a partir de "los juegos") y se recalcula cuando estos cambian.
//
// Al arrancar se piden todos los datos de una vez (/api/arranque). Después, cada acción
// (completar un juego, crear una lista...) llama a la API y actualiza solo lo que ha cambiado.
// Muchas acciones son "optimistas": la pantalla cambia al instante y, si el servidor falla,
// se deshace el cambio y se avisa.

import { api, cuandoFalteSesion, cuandoLlegueVersion } from './api';
import type { Ajustes, Arranque, Catalogo, DatosJuego, Juego, Lista, Saga } from '../tipos';

const CATALOGO_VACIO: Catalogo = {
  estados: {}, categorias: [], plataformas: [], estilos: {}, acentos: {}, temas: {}, tamanos_portada: {},
  paginas: {}, cola_en_inicio: 8, limites: { nombre: 150, notas: 5000, anio_minimo: 1950, anio_maximo: 2100 },
};

export const AJUSTES_POR_DEFECTO: Ajustes = {
  estilo: 'moderno', tema: 'oscuro', acento: 'ambar', fondo_imagen: null, fondo_oscurecer: 70, fondo_desenfoque: 0,
  inicio_marcador: true, inicio_cola: true, inicio_completados: true, inicio_actividad: true,
  tamano_portadas: 'normal', animaciones: true, pagina_inicial: 'inicio', reto_anual: 0,
};

const CLAVE_LOCAL = 'playlog-ajustes';

/** Los ajustes guardados en este navegador: sirven para pintar los colores correctos desde el primer instante. */
function ajustesLocales(): Ajustes {
  try {
    return { ...AJUSTES_POR_DEFECTO, ...JSON.parse(localStorage.getItem(CLAVE_LOCAL) ?? '{}') };
  } catch {
    return { ...AJUSTES_POR_DEFECTO };
  }
}

function porOrden(a: Juego, b: Juego) {
  return (a.orden ?? 1e9) - (b.orden ?? 1e9) || a.creado_en.localeCompare(b.creado_en);
}

class Almacen {
  // --- Estado de la carga ---
  cargando = $state(true);
  errorCarga = $state<string | null>(null);
  necesitaSesion = $state(false);

  // --- Datos ---
  app = $state({ nombre: 'Playlog', version: '' });
  catalogo = $state<Catalogo>(CATALOGO_VACIO);
  ajustes = $state<Ajustes>(ajustesLocales());
  juegos = $state<Juego[]>([]);
  sagas = $state<Saga[]>([]);
  listas = $state<Lista[]>([]);
  papelera = $state(0);
  completadosEn = $state<Record<string, string>>({});
  seguridadActiva = $state(false);

  private version = '';

  // --- Datos calculados ---
  porId = $derived(new Map(this.juegos.map((j) => [j.id, j])));
  cola = $derived(this.juegos.filter((j) => j.estado === 'pendiente').sort(porOrden));
  jugando = $derived(this.juegos.filter((j) => j.estado === 'jugando').sort((a, b) => b.actualizado_en.localeCompare(a.actualizado_en)));
  completados = $derived(
    this.juegos
      .filter((j) => j.estado === 'completado')
      .sort((a, b) => this.fechaCompletado(b).localeCompare(this.fechaCompletado(a))),
  );
  plataformasUsadas = $derived([...new Set(this.juegos.map((j) => j.plataforma).filter((p): p is string => !!p))].sort());
  categoriasUsadas = $derived([...new Set(this.juegos.flatMap((j) => j.categorias))].sort((a, b) => a.localeCompare(b)));

  constructor() {
    cuandoFalteSesion(() => (this.necesitaSesion = true));
    cuandoLlegueVersion((v) => (this.version = v));
  }

  /** Fecha en que completaste un juego (si la app lo sabe) o, si no, la de su última modificación. */
  fechaCompletado(juego: Juego): string {
    return this.completadosEn[juego.id] ?? juego.actualizado_en;
  }

  estado(clave: string) {
    return this.catalogo.estados[clave] ?? { nombre: clave, plural: clave, icono: 'circle', color: '#888', ayuda: '' };
  }

  // -----------------------------------------------------------------
  // Carga y sincronización
  // -----------------------------------------------------------------
  async cargar(silencioso = false) {
    if (!silencioso) this.cargando = true;
    try {
      const datos = await api.get<Arranque>('/api/arranque');
      this.app = datos.app;
      this.catalogo = datos.catalogo;
      this.ajustes = datos.ajustes;
      this.juegos = datos.juegos;
      this.sagas = datos.sagas;
      this.listas = datos.listas;
      this.papelera = datos.papelera;
      this.completadosEn = datos.completados_en;
      this.seguridadActiva = datos.seguridad.activa;
      this.version = datos.version_datos;
      this.necesitaSesion = false;
      this.errorCarga = null;
      this.guardarAjustesLocales();
    } catch (error) {
      if (!this.necesitaSesion && !silencioso) this.errorCarga = error instanceof Error ? error.message : String(error);
    } finally {
      this.cargando = false;
    }
  }

  /**
   * Cada poco (y al volver a la app) se pregunta al servidor si los datos han cambiado.
   * Si alguien ha hecho cambios desde otro aparato (el móvil, por ejemplo), se recargan.
   */
  iniciarSincronizacion() {
    const comprobar = async () => {
      if (document.hidden || this.necesitaSesion || !this.version) return;
      try {
        const { version } = await api.get<{ version: string }>('/api/version');
        const escribiendo = document.activeElement?.matches('input, textarea, select, [contenteditable]');
        if (version !== this.version && !escribiendo) await this.cargar(true);
      } catch {
        /* sin conexión: ya se avisará al hacer algo */
      }
    };
    setInterval(comprobar, 15000);
    document.addEventListener('visibilitychange', () => !document.hidden && comprobar());
    window.addEventListener('focus', comprobar);
  }

  private guardarAjustesLocales() {
    try {
      localStorage.setItem(CLAVE_LOCAL, JSON.stringify(this.ajustes));
    } catch {
      /* modo privado del navegador: no pasa nada */
    }
  }

  // -----------------------------------------------------------------
  // Utilidades internas
  // -----------------------------------------------------------------
  private poner(juego: Juego) {
    const i = this.juegos.findIndex((j) => j.id === juego.id);
    if (juego.en_papelera) {
      if (i >= 0) this.juegos.splice(i, 1);
    } else if (i >= 0) {
      this.juegos[i] = juego;
    } else {
      this.juegos.push(juego);
    }
  }

  /** Cambio optimista: aplica "cambios" ya mismo y devuelve una función para deshacerlo. */
  private optimista(id: number, cambios: Partial<Juego>): () => void {
    const i = this.juegos.findIndex((j) => j.id === id);
    if (i < 0) return () => {};
    const antes = { ...this.juegos[i] };
    this.juegos[i] = { ...antes, ...cambios };
    return () => this.poner(antes);
  }

  // -----------------------------------------------------------------
  // Juegos
  // -----------------------------------------------------------------
  async crearJuego(datos: DatosJuego): Promise<Juego> {
    const juego = await api.post<Juego>('/api/juegos', datos);
    this.poner(juego);
    return juego;
  }

  async editarJuego(id: number, cambios: Partial<DatosJuego>): Promise<Juego> {
    const deshacer = this.optimista(id, cambios as Partial<Juego>);
    try {
      const juego = await api.patch<Juego>(`/api/juegos/${id}`, cambios);
      this.poner(juego);
      return juego;
    } catch (error) {
      deshacer();
      throw error;
    }
  }

  async cambiarEstado(id: number, estado: string): Promise<Juego> {
    const actual = this.porId.get(id);
    const orden = estado === 'pendiente' ? Math.max(0, ...this.cola.map((j) => j.orden ?? 0)) + 1 : null;
    const deshacer = this.optimista(id, { estado, orden, actualizado_en: new Date().toISOString().slice(0, 19).replace('T', ' ') });
    try {
      const juego = await api.post<Juego>(`/api/juegos/${id}/estado`, { estado });
      this.poner(juego);
      if (estado === 'completado' && actual?.estado !== 'completado') this.completadosEn[id] = juego.actualizado_en;
      return juego;
    } catch (error) {
      deshacer();
      throw error;
    }
  }

  async completar(id: number, valoracion: number | null, descripcion: string | null): Promise<Juego> {
    const juego = await api.post<Juego>(`/api/juegos/${id}/completar`, { valoracion, descripcion });
    this.poner(juego);
    this.completadosEn[id] = juego.actualizado_en;
    return juego;
  }

  async alternarFavorito(id: number): Promise<Juego> {
    const actual = this.porId.get(id);
    const deshacer = this.optimista(id, { favorito: !actual?.favorito });
    try {
      const juego = await api.post<Juego>(`/api/juegos/${id}/favorito`);
      this.poner(juego);
      return juego;
    } catch (error) {
      deshacer();
      throw error;
    }
  }

  async aPapelera(id: number): Promise<Juego> {
    const juego = await api.delete<Juego>(`/api/juegos/${id}`);
    this.poner(juego);
    this.papelera += 1;
    return juego;
  }

  async restaurar(id: number): Promise<Juego> {
    const juego = await api.post<Juego>(`/api/juegos/${id}/restaurar`);
    this.poner(juego);
    this.papelera = Math.max(0, this.papelera - 1);
    return juego;
  }

  async ordenarCola(ids: number[]) {
    // Primero se reordena en pantalla (para que el arrastre sea fluido) y luego se guarda
    ids.forEach((id, i) => {
      const j = this.juegos.find((x) => x.id === id);
      if (j) j.orden = i + 1;
    });
    const cola = await api.put<Juego[]>('/api/cola', { ids });
    cola.forEach((j) => this.poner(j));
  }

  async lote(ids: number[], accion: string, valor?: unknown): Promise<Juego[]> {
    const juegos = await api.post<Juego[]>('/api/juegos/lote', { ids, accion, valor });
    juegos.forEach((j) => this.poner(j));
    if (accion === 'papelera') this.papelera += juegos.length;
    if (accion === 'estado' && valor === 'completado') {
      juegos.forEach((j) => (this.completadosEn[j.id] = j.actualizado_en));
    }
    return juegos;
  }

  async anadirEnBloque(nombres: string[], estado: string, plataforma: string | null) {
    const resultado = await api.post<{ anadidos: Juego[]; repetidos: string[] }>('/api/juegos/bloque', { nombres, estado, plataforma });
    resultado.anadidos.forEach((j) => this.poner(j));
    return resultado;
  }

  // -----------------------------------------------------------------
  // Sagas
  // -----------------------------------------------------------------
  async guardarSaga(datos: { nombre: string; foto: string | null; juegos_ids: number[] }, id?: number): Promise<Saga> {
    const saga = id
      ? await api.put<Saga>(`/api/sagas/${id}`, datos)
      : await api.post<Saga>('/api/sagas', datos);
    const i = this.sagas.findIndex((s) => s.id === saga.id);
    if (i >= 0) this.sagas[i] = { ...saga, color: this.sagas[i].foto === saga.foto ? this.sagas[i].color : null };
    else this.sagas.push(saga);
    return saga;
  }

  async eliminarSaga(id: number) {
    await api.delete(`/api/sagas/${id}`);
    this.sagas = this.sagas.filter((s) => s.id !== id);
  }

  // -----------------------------------------------------------------
  // Listas
  // -----------------------------------------------------------------
  private ponerLista(lista: Lista) {
    const i = this.listas.findIndex((l) => l.id === lista.id);
    if (i >= 0) this.listas[i] = lista;
    else this.listas.unshift(lista);
  }

  async crearLista(nombre: string, descripcion: string | null, juegos_ids: number[]): Promise<Lista> {
    const lista = await api.post<Lista>('/api/listas', { nombre, descripcion, juegos_ids });
    this.ponerLista(lista);
    return lista;
  }

  async editarLista(id: number, nombre: string, descripcion: string | null): Promise<Lista> {
    const lista = await api.patch<Lista>(`/api/listas/${id}`, { nombre, descripcion });
    this.ponerLista(lista);
    return lista;
  }

  async anadirALista(id: number, ids: number[]): Promise<Lista> {
    const lista = await api.post<Lista>(`/api/listas/${id}/juegos`, { ids });
    this.ponerLista(lista);
    return lista;
  }

  async quitarDeLista(id: number, juegoId: number): Promise<Lista> {
    const i = this.listas.findIndex((l) => l.id === id);
    if (i >= 0) this.listas[i].juegos_ids = this.listas[i].juegos_ids.filter((j) => j !== juegoId);
    const lista = await api.delete<Lista>(`/api/listas/${id}/juegos/${juegoId}`);
    this.ponerLista(lista);
    return lista;
  }

  async ordenarLista(id: number, ids: number[]): Promise<Lista> {
    const i = this.listas.findIndex((l) => l.id === id);
    if (i >= 0) this.listas[i].juegos_ids = ids;
    const lista = await api.put<Lista>(`/api/listas/${id}/orden`, { ids });
    this.ponerLista(lista);
    return lista;
  }

  async eliminarLista(id: number) {
    await api.delete(`/api/listas/${id}`);
    this.listas = this.listas.filter((l) => l.id !== id);
  }

  listasDelJuego(id: number): Lista[] {
    return this.listas.filter((l) => l.juegos_ids.includes(id));
  }

  sagasDelJuego(id: number): Saga[] {
    return this.sagas.filter((s) => s.juegos_ids.includes(id));
  }

  /** Juegos de una saga que siguen en tu biblioteca, ordenados por año de lanzamiento. */
  juegosDeSaga(saga: Saga): Juego[] {
    return saga.juegos_ids
      .map((id) => this.porId.get(id))
      .filter((j): j is Juego => !!j)
      .sort((a, b) => (a.anio ?? 9999) - (b.anio ?? 9999) || a.nombre.localeCompare(b.nombre));
  }

  /** El primer juego de la saga (por año) que aún no has terminado. */
  siguienteDeSaga(juegos: Juego[]): Juego | null {
    return juegos.find((j) => j.estado === 'pendiente' || j.estado === 'jugando') ?? null;
  }

  juegosDeLista(lista: Lista): Juego[] {
    return lista.juegos_ids.map((id) => this.porId.get(id)).filter((j): j is Juego => !!j);
  }

  // -----------------------------------------------------------------
  // Ajustes
  // -----------------------------------------------------------------
  async cambiarAjustes(cambios: Partial<Ajustes>) {
    const antes = { ...this.ajustes };
    Object.assign(this.ajustes, cambios);
    this.guardarAjustesLocales();
    try {
      this.ajustes = await api.patch<Ajustes>('/api/ajustes', cambios);
      this.guardarAjustesLocales();
    } catch (error) {
      this.ajustes = antes;
      this.guardarAjustesLocales();
      throw error;
    }
  }

  async restablecerAjustes() {
    this.ajustes = await api.post<Ajustes>('/api/ajustes/restablecer');
    this.guardarAjustesLocales();
  }

  // -----------------------------------------------------------------
  // Imágenes
  // -----------------------------------------------------------------
  async subirImagen(origen: File | string, tipo: 'portadas' | 'sagas' | 'fondos' = 'portadas') {
    if (typeof origen === 'string') {
      return api.post<{ ruta: string; color: string | null }>('/api/imagenes/enlace', { url: origen, tipo });
    }
    const formulario = new FormData();
    formulario.append('archivo', origen);
    formulario.append('tipo', tipo);
    return api.subir<{ ruta: string; color: string | null }>('/api/imagenes', formulario);
  }
}

export const almacen = new Almacen();
