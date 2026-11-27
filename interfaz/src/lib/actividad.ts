// Cómo se cuenta cada evento de tu actividad ("Completaste Hades con un 9"...).

import { CircleCheck, Heart, ListPlus, Play, Plus, RotateCcw, Trash, Trophy, Ban, Clock, Users, Joystick } from '@lucide/svelte';
import type { Component } from 'svelte';
import { almacen } from './estado.svelte';
import { numero } from './formato';
import type { Evento } from '../tipos';

export interface DescripcionEvento {
  icono: Component<any>;
  color: string;
  verbo: string;     // texto antes del nombre del juego
  detalle: string;   // texto después
}

const ICONO_ESTADO: Record<string, Component<any>> = {
  jugando: Play, completado: Trophy, pendiente: Clock, abandonado: Ban, multijugador: Users, retro: Joystick,
};

export function describirEvento(evento: Evento): DescripcionEvento {
  const d = evento.datos;
  switch (evento.tipo) {
    case 'anadido':
      return { icono: Plus, color: 'var(--acento)', verbo: 'Añadiste', detalle: d.estado ? `a ${almacen.estado(d.estado).plural.toLowerCase()}` : 'a tu biblioteca' };
    case 'estado': {
      const a = d.a ?? '';
      const color = almacen.estado(a).color;
      const icono = ICONO_ESTADO[a] ?? CircleCheck;
      if (a === 'completado') return { icono, color, verbo: 'Completaste', detalle: d.valoracion !== undefined && d.valoracion !== null ? `con un ${numero(d.valoracion)}` : '' };
      if (a === 'jugando') return { icono, color, verbo: d.de === 'completado' ? 'Volviste a jugar a' : 'Empezaste', detalle: '' };
      if (a === 'abandonado') return { icono, color, verbo: 'Abandonaste', detalle: '' };
      if (a === 'pendiente') return { icono, color, verbo: d.de === 'jugando' ? 'Aparcaste' : 'Pasaste a pendientes', detalle: '' };
      return { icono, color, verbo: 'Moviste', detalle: `a ${almacen.estado(a).nombre}` };
    }
    case 'favorito':
      return { icono: Heart, color: '#FF5D8F', verbo: d.valor ? 'Marcaste como favorito' : 'Quitaste de favoritos', detalle: '' };
    case 'papelera':
      return { icono: Trash, color: 'var(--texto-tenue)', verbo: 'Enviaste a la papelera', detalle: '' };
    case 'restaurado':
      return { icono: RotateCcw, color: 'var(--verde)', verbo: 'Recuperaste', detalle: 'de la papelera' };
    case 'lista':
      return { icono: ListPlus, color: 'var(--acento)', verbo: 'Añadiste', detalle: `a la lista «${d.lista ?? ''}»` };
    default:
      return { icono: CircleCheck, color: 'var(--texto-tenue)', verbo: 'Cambiaste', detalle: '' };
  }
}
