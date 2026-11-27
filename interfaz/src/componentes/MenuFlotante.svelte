<!--
  Caja flotante para menús: se coloca en las coordenadas indicadas sin salirse de la pantalla
  y se cierra al hacer clic fuera, pulsar Esc o desplazar la página.
-->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import { onMount } from 'svelte';
  import { scale } from 'svelte/transition';
  import { dur } from '../lib/movimiento.svelte';

  interface Props {
    x: number;
    y: number;
    alCerrar: () => void;
    children: Snippet;
    etiqueta?: string;
    alinear?: 'inicio' | 'fin';
  }
  let { x, y, alCerrar, children, etiqueta = 'Menú', alinear = 'inicio' }: Props = $props();
  let caja: HTMLElement | undefined = $state();
  let pos = $state({ x: 0, y: 0, origen: 'top left' });

  function colocar() {
    if (!caja) return;
    const { width, height } = caja.getBoundingClientRect();
    let nx = alinear === 'fin' ? x - width : x;
    let ny = y;
    let origen = 'top left';
    if (nx + width > innerWidth - 8) { nx = innerWidth - width - 8; origen = 'top right'; }
    if (nx < 8) nx = 8;
    if (ny + height > innerHeight - 8) { ny = Math.max(8, y - height); origen = origen.replace('top', 'bottom'); }
    pos = { x: nx, y: ny, origen };
  }

  onMount(() => {
    colocar();
    caja?.querySelector<HTMLElement>('button:not([disabled])')?.focus({ preventScroll: true });
    const fuera = (e: PointerEvent) => { if (caja && !caja.contains(e.target as Node)) alCerrar(); };
    const tecla = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); alCerrar(); }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        const opciones = [...(caja?.querySelectorAll<HTMLElement>('button:not([disabled])') ?? [])];
        const i = opciones.indexOf(document.activeElement as HTMLElement);
        opciones[(i + (e.key === 'ArrowDown' ? 1 : -1) + opciones.length) % opciones.length]?.focus();
      }
    };
    const desplazar = (e: Event) => { if (!caja?.contains(e.target as Node)) alCerrar(); };
    setTimeout(() => document.addEventListener('pointerdown', fuera, true));
    window.addEventListener('keydown', tecla, true);
    window.addEventListener('scroll', desplazar, true);
    window.addEventListener('resize', alCerrar);
    return () => {
      document.removeEventListener('pointerdown', fuera, true);
      window.removeEventListener('keydown', tecla, true);
      window.removeEventListener('scroll', desplazar, true);
      window.removeEventListener('resize', alCerrar);
    };
  });
</script>

<div
  bind:this={caja}
  class="menu-flotante"
  role="menu"
  aria-label={etiqueta}
  tabindex="-1"
  style:left="{pos.x}px"
  style:top="{pos.y}px"
  style:transform-origin={pos.origen}
  transition:scale={{ start: 0.92, duration: dur(160), opacity: 0 }}
>
  {@render children()}
</div>
