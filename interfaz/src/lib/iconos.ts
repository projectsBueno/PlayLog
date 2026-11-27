// Iconos por nombre (los estados de config.py indican su icono con un texto, por ejemplo "trophy").
// Solo se incluyen en la app los iconos que se importan aquí y en los componentes: el resto de la
// colección Lucide no pesa nada.

import {
  Ban, Circle, CircleExclamationPoint, Clock, Gamepad2, Heart, Info, Joystick, ListPlus, Target, Trash, Trophy,
  Users, CircleCheck, Sparkles,
} from '@lucide/svelte';
import type { Component } from 'svelte';

const ICONOS: Record<string, Component<any>> = {
  'gamepad-2': Gamepad2,
  clock: Clock,
  trophy: Trophy,
  users: Users,
  joystick: Joystick,
  ban: Ban,
  heart: Heart,
  trash: Trash,
  target: Target,
  info: Info,
  'list-plus': ListPlus,
  'alert-triangle': CircleExclamationPoint,
  check: CircleCheck,
  sparkles: Sparkles,
};

export function icono(nombre: string | undefined | null): Component<any> {
  return (nombre && ICONOS[nombre]) || Circle;
}
