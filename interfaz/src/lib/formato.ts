// Pequeñas funciones para enseñar datos bonitos: números, fechas, plurales, iniciales...

import type { Juego } from '../tipos';

const formatoNumero = new Intl.NumberFormat('es-ES', { maximumFractionDigits: 1 });

/** 8.5 -> "8,5"   9 -> "9" */
export function numero(valor: number | null | undefined): string {
  return valor === null || valor === undefined ? '—' : formatoNumero.format(valor);
}

/** plural(1, 'juego', 'juegos') -> "1 juego"   plural(3, ...) -> "3 juegos" */
export function plural(n: number, singular: string, plural: string): string {
  return `${formatoNumero.format(n)} ${n === 1 ? singular : plural}`;
}

/** 'Pokémon: Edición Y' -> 'pokemon edicion y' (para buscar sin fijarse en tildes ni mayúsculas) */
export function normalizar(texto: string | null | undefined): string {
  return (texto ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}

/** Nota media de una lista de juegos (solo los que tienen nota), o null. */
export function media(juegos: Juego[]): number | null {
  const notas = juegos.map((j) => j.valoracion).filter((v): v is number => v !== null);
  return notas.length ? notas.reduce((a, b) => a + b, 0) / notas.length : null;
}

/** Iniciales para las portadas que no tienen imagen: "Dark Souls III" -> "DS" */
export function iniciales(nombre: string): string {
  const palabras = nombre
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .split(/\s+/)
    .filter((p) => p && !['the', 'of', 'el', 'la', 'los', 'las', 'de', 'del', 'a'].includes(p.toLowerCase()));
  if (!palabras.length) return nombre.trim() ? '?' : '';   // sin nombre todavía (formulario vacío): nada
  if (palabras.length === 1) return palabras[0].slice(0, 2).toUpperCase();
  return (palabras[0][0] + palabras[1][0]).toUpperCase();
}

/** Un tono de color (0-360) siempre igual para el mismo nombre: así cada juego sin portada tiene "su" color. */
export function tono(texto: string): number {
  let h = 0;
  for (const c of texto) h = (h * 31 + c.charCodeAt(0)) % 360;
  return h;
}

/** Ruta de una imagen guardada; con ancho, la miniatura (más ligera). */
export function urlImagen(ruta: string | null | undefined, ancho?: number): string | null {
  if (!ruta) return null;
  if (/^(https?:|data:|blob:)/.test(ruta)) return ruta;
  const limpia = ruta.replace(/\\/g, '/').split('/').map(encodeURIComponent).join('/');
  return ancho ? `/media/m/${ancho}/${limpia}` : `/media/${limpia}`;
}

// ---------------------------------------------------------------------
// Fechas (en la base de datos vienen como "2026-11-26 18:30:05")
// ---------------------------------------------------------------------
export function aFecha(texto: string | null | undefined): Date | null {
  if (!texto) return null;
  const fecha = new Date(texto.replace(' ', 'T'));
  return Number.isNaN(fecha.getTime()) ? null : fecha;
}

const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
const MESES_LARGOS = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre',
  'octubre', 'noviembre', 'diciembre'];

/** "26 nov 2026" */
export function fechaCorta(texto: string | null | undefined): string {
  const f = aFecha(texto);
  return f ? `${f.getDate()} ${MESES[f.getMonth()]} ${f.getFullYear()}` : '—';
}

/** "noviembre de 2026" */
export function mesLargo(clave: string): string {
  const [anio, mes] = clave.split('-').map(Number);
  return `${MESES_LARGOS[mes - 1]} de ${anio}`;
}

/** Primera letra en mayúscula: "noviembre de 2026" -> "Noviembre de 2026". */
export function mayuscula(texto: string): string {
  return texto ? texto[0].toLocaleUpperCase('es') + texto.slice(1) : texto;
}

export function mesCorto(clave: string): string {
  const [, mes] = clave.split('-').map(Number);
  return MESES[mes - 1];
}

/** "hace 5 min", "ayer", "hace 3 días", "12 oct 2025"... */
export function haceCuanto(texto: string | null | undefined): string {
  const f = aFecha(texto);
  if (!f) return '';
  const segundos = (Date.now() - f.getTime()) / 1000;
  if (segundos < 60) return 'ahora mismo';
  if (segundos < 3600) return `hace ${Math.floor(segundos / 60)} min`;
  const hoy = new Date();
  const mismoDia = (a: Date, b: Date) => a.toDateString() === b.toDateString();
  const hora = `${String(f.getHours()).padStart(2, '0')}:${String(f.getMinutes()).padStart(2, '0')}`;
  if (mismoDia(f, hoy)) return `hoy a las ${hora}`;
  const ayer = new Date(hoy);
  ayer.setDate(hoy.getDate() - 1);
  if (mismoDia(f, ayer)) return `ayer a las ${hora}`;
  const dias = Math.floor(segundos / 86400);
  if (dias < 7) return `hace ${dias} días`;
  if (dias < 31) return `hace ${Math.round(dias / 7)} semanas`;
  return fechaCorta(texto);
}

/** Días que han pasado desde una fecha */
export function diasDesde(texto: string | null | undefined): number {
  const f = aFecha(texto);
  return f ? Math.max(0, Math.floor((Date.now() - f.getTime()) / 86400000)) : 0;
}

export function tamanoArchivo(bytes: number): string {
  if (bytes >= 1024 * 1024 * 1024) return `${numero(bytes / 1024 / 1024 / 1024)} GB`;
  if (bytes >= 1024 * 1024) return `${numero(bytes / 1024 / 1024)} MB`;
  return `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

/** Color de texto legible (oscuro o claro) sobre un color de fondo. */
export function textoSobre(hex: string | null | undefined): string {
  if (!hex) return '#fff';
  const r = parseInt(hex.slice(1, 3), 16);
  const g = parseInt(hex.slice(3, 5), 16);
  const b = parseInt(hex.slice(5, 7), 16);
  return (r * 299 + g * 587 + b * 114) / 1000 > 150 ? '#14111F' : '#ffffff';
}

/** Escapa un texto para meterlo en HTML sin que se interprete como código (por ejemplo, un nombre con "<"). */
export function escapar(texto: string | number | null | undefined): string {
  return String(texto ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
}
