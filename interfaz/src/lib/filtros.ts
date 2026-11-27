// Filtros y orden de la Biblioteca.
//
// Los filtros se guardan en la dirección del navegador (/biblioteca?estado=pendiente&plataforma=PC),
// así al recargar la página, volver atrás o guardar el enlace en favoritos del móvil siguen puestos.

import { normalizar } from './formato';
import type { Juego, Lista, Saga } from '../tipos';

export type Vista = 'portadas' | 'lista' | 'tabla';

export interface Filtros {
  q: string;
  orden: string;
  estado: string;
  vista: Vista;
  plataformas: string[];
  categorias: string[];
  saga: number | null;
  lista: number | null;
  nota: number;
  favoritos: boolean;
}

export const FILTROS_POR_DEFECTO: Filtros = {
  q: '', orden: 'nombre', estado: 'todos', vista: 'portadas', plataformas: [], categorias: [],
  saga: null, lista: null, nota: 0, favoritos: false,
};

interface Contexto {
  completadosEn: Record<string, string>;
}

type Comparador = (a: Juego, b: Juego, ctx: Contexto) => number;

const porNombre: Comparador = (a, b) => a.nombre.localeCompare(b.nombre, 'es', { sensitivity: 'base' });

export const ORDENES: Record<string, { texto: string; comparar: Comparador; porLetra?: boolean }> = {
  nombre: { texto: 'Nombre (A-Z)', comparar: porNombre, porLetra: true },
  'nombre-desc': { texto: 'Nombre (Z-A)', comparar: (a, b, c) => porNombre(b, a, c) },
  recientes: { texto: 'Añadidos recientemente', comparar: (a, b) => b.creado_en.localeCompare(a.creado_en) || b.id - a.id },
  modificados: { texto: 'Modificados recientemente', comparar: (a, b) => b.actualizado_en.localeCompare(a.actualizado_en) },
  nota: { texto: 'Mejor valorados', comparar: (a, b, c) => (b.valoracion ?? -1) - (a.valoracion ?? -1) || porNombre(a, b, c) },
  'anio-desc': { texto: 'Año de lanzamiento (nuevos primero)', comparar: (a, b, c) => (b.anio ?? 0) - (a.anio ?? 0) || porNombre(a, b, c) },
  'anio-asc': { texto: 'Año de lanzamiento (antiguos primero)', comparar: (a, b, c) => (a.anio ?? 9999) - (b.anio ?? 9999) || porNombre(a, b, c) },
  completados: {
    texto: 'Completados recientemente',
    comparar: (a, b, c) => (c.completadosEn[b.id] ?? (b.estado === 'completado' ? b.actualizado_en : ''))
      .localeCompare(c.completadosEn[a.id] ?? (a.estado === 'completado' ? a.actualizado_en : '')),
  },
  cola: {
    texto: 'Tu cola de pendientes',
    comparar: (a, b, c) => (a.orden ?? 1e9) - (b.orden ?? 1e9) || porNombre(a, b, c),
  },
};

export function leerFiltros(consulta: URLSearchParams): Filtros {
  const lista = (clave: string) => consulta.get(clave)?.split('|').filter(Boolean) ?? [];
  const numero = (clave: string) => (consulta.get(clave) ? Number(consulta.get(clave)) : null);
  const vista = consulta.get('vista');
  const orden = consulta.get('orden') ?? '';
  return {
    q: consulta.get('q') ?? '',
    orden: orden in ORDENES ? orden : FILTROS_POR_DEFECTO.orden,
    estado: consulta.get('estado') ?? 'todos',
    vista: vista === 'lista' || vista === 'tabla' ? vista : 'portadas',
    plataformas: lista('plataforma'),
    categorias: lista('categoria'),
    saga: numero('saga'),
    lista: numero('lista'),
    nota: Number(consulta.get('nota') ?? 0) || 0,
    favoritos: consulta.get('favoritos') === '1',
  };
}

export function aConsulta(f: Filtros): Record<string, string | null> {
  return {
    q: f.q || null,
    orden: f.orden !== FILTROS_POR_DEFECTO.orden ? f.orden : null,
    estado: f.estado !== 'todos' ? f.estado : null,
    vista: f.vista !== 'portadas' ? f.vista : null,
    plataforma: f.plataformas.length ? f.plataformas.join('|') : null,
    categoria: f.categorias.length ? f.categorias.join('|') : null,
    saga: f.saga ? String(f.saga) : null,
    lista: f.lista ? String(f.lista) : null,
    nota: f.nota ? String(f.nota) : null,
    favoritos: f.favoritos ? '1' : null,
  };
}

/** Cuántos filtros "del panel" hay puestos (los que no se ven a simple vista). */
export function filtrosActivos(f: Filtros): number {
  return f.plataformas.length + f.categorias.length + (f.saga ? 1 : 0) + (f.lista ? 1 : 0) + (f.nota ? 1 : 0) + (f.favoritos ? 1 : 0);
}

export function aplicarFiltros(juegos: Juego[], f: Filtros, sagas: Saga[], listas: Lista[], ctx: Contexto): Juego[] {
  const texto = normalizar(f.q);
  const idsSaga = f.saga ? new Set(sagas.find((s) => s.id === f.saga)?.juegos_ids ?? []) : null;
  const idsLista = f.lista ? new Set(listas.find((l) => l.id === f.lista)?.juegos_ids ?? []) : null;
  const resultado = juegos.filter((j) => {
    if (f.estado !== 'todos' && j.estado !== f.estado) return false;
    if (texto && !normalizar(`${j.nombre} ${j.compania ?? ''} ${j.descripcion ?? ''} ${j.plataforma ?? ''}`).includes(texto)) return false;
    if (f.plataformas.length && !f.plataformas.includes(j.plataforma ?? '')) return false;
    if (f.categorias.length && !f.categorias.some((c) => j.categorias.includes(c))) return false;
    if (idsSaga && !idsSaga.has(j.id)) return false;
    if (idsLista && !idsLista.has(j.id)) return false;
    if (f.nota && (j.valoracion === null || j.valoracion < f.nota)) return false;
    if (f.favoritos && !j.favorito) return false;
    return true;
  });
  const orden = ORDENES[f.orden] ?? ORDENES.nombre;
  return resultado.sort((a, b) => orden.comparar(a, b, ctx));
}

/** La letra con la que se agrupa un juego al ordenar por nombre ("#" para números y símbolos). */
export function letraDe(nombre: string): string {
  const letra = normalizar(nombre).charAt(0).toUpperCase();
  return /[A-Z]/.test(letra) ? letra : '#';
}
