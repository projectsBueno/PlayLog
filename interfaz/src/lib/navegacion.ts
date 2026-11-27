// Las páginas de la app con su icono (las usan la barra superior, la inferior y la paleta de comandos).

import { ChartColumn, Database, House, Layers, Library, ListVideo } from '@lucide/svelte';
import type { Component } from 'svelte';
import type { Pagina } from './rutas.svelte';

export interface Enlace {
  pagina: Pagina;
  texto: string;
  icono: Component<any>;
  atajo: string;
}

export const ENLACES: Enlace[] = [
  { pagina: 'inicio', texto: 'Inicio', icono: House, atajo: 'i' },
  { pagina: 'biblioteca', texto: 'Biblioteca', icono: Library, atajo: 'b' },
  { pagina: 'sagas', texto: 'Sagas', icono: Layers, atajo: 's' },
  { pagina: 'listas', texto: 'Listas', icono: ListVideo, atajo: 'l' },
  { pagina: 'estadisticas', texto: 'Estadísticas', icono: ChartColumn, atajo: 'e' },
  { pagina: 'datos', texto: 'Datos', icono: Database, atajo: 'd' },
];
