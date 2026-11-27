// Tipos de datos de Playlog.
//
// TypeScript es JavaScript con "tipos": describimos qué forma tiene cada dato (un Juego tiene un
// nombre que es texto, un año que es un número o null...). Si en algún sitio usamos un campo que
// no existe o con el tipo equivocado, el editor nos avisa ANTES de ejecutar la app.
// Estas formas son las mismas que devuelve la API de Python.

export interface InfoEstado {
  nombre: string;
  plural: string;
  icono: string;
  color: string;
  ayuda: string;
}

export interface Catalogo {
  estados: Record<string, InfoEstado>;
  categorias: string[];
  plataformas: string[];
  estilos: Record<string, { nombre: string; oscuro: string; claro: string }>;
  acentos: Record<string, { nombre: string; color: string }>;
  temas: Record<string, string>;
  tamanos_portada: Record<string, string>;
  paginas: Record<string, string>;
  cola_en_inicio: number;
  limites: { nombre: number; notas: number; anio_minimo: number; anio_maximo: number };
}

export interface Juego {
  id: number;
  nombre: string;
  compania: string | null;
  anio: number | null;
  valoracion: number | null;
  categorias: string[];
  foto: string | null;
  descripcion: string | null;
  plataforma: string | null;
  estado: string;
  favorito: boolean;
  creado_en: string;
  actualizado_en: string;
  orden: number | null;
  eliminado_en: string | null;
  en_papelera: boolean;
  color: string | null;
}

/** Lo que se envía al crear o editar un juego. */
export interface DatosJuego {
  nombre: string;
  estado: string;
  plataforma: string | null;
  compania: string | null;
  anio: number | null;
  categorias: string[];
  valoracion: number | null;
  favorito: boolean;
  descripcion: string | null;
  foto: string | null;
}

export interface Saga {
  id: number;
  nombre: string;
  foto: string | null;
  color?: string | null;
  creado_en: string;
  actualizado_en: string;
  juegos_ids: number[];
}

export interface Lista {
  id: number;
  nombre: string;
  descripcion: string | null;
  creado_en: string;
  actualizado_en: string;
  juegos_ids: number[];
}

export interface Ajustes {
  estilo: string;
  tema: string;
  acento: string;
  fondo_imagen: string | null;
  fondo_oscurecer: number;
  fondo_desenfoque: number;
  inicio_marcador: boolean;
  inicio_cola: boolean;
  inicio_completados: boolean;
  inicio_actividad: boolean;
  tamano_portadas: string;
  animaciones: boolean;
  pagina_inicial: string;
  reto_anual: number;
}

export interface Evento {
  id: number;
  juego_id: number | null;
  tipo: 'anadido' | 'estado' | 'favorito' | 'papelera' | 'restaurado' | 'lista' | string;
  datos: { nombre?: string; de?: string; a?: string; valoracion?: number; valor?: boolean; lista?: string; estado?: string };
  creado_en: string;
}

export interface ResumenActividad {
  meses: { mes: string; completados: number; empezados: number; anadidos: number }[];
  completados_este_anio: number;
  anio: number;
}

export interface Arranque {
  app: { nombre: string; version: string };
  version_datos: string;
  catalogo: Catalogo;
  ajustes: Ajustes;
  juegos: Juego[];
  sagas: Saga[];
  listas: Lista[];
  papelera: number;
  completados_en: Record<string, string>;
  seguridad: { activa: boolean };
}

export interface FichaWikidata {
  id: string;
  nombre: string;
  descripcion: string;
  anio: number | null;
  fecha: string | null;
  compania: string | null;
  desarrolladoras: string[];
  distribuidoras: string[];
  generos: string[];
  categorias: string[];
  plataformas_originales: string[];
  plataformas: string[];
  url: string;
}

export interface Copia {
  nombre: string;
  tamano: number;
  fecha: string;
  etiqueta: string;
  automatica: boolean;
}
