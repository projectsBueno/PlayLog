<!--
  Una lista de juegos que se ordena arrastrando (por el asa ⋮⋮). Funciona con ratón, con el dedo
  y con el teclado (Tab hasta el asa, Espacio para cogerlo, flechas para moverlo, Espacio para soltar).
  Se usa para tu cola de pendientes y para el orden de las listas.
-->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import { flip } from 'svelte/animate';
  import { dragHandle, dragHandleZone, type DndEvent } from 'svelte-dnd-action';
  import { GripVertical } from '@lucide/svelte';
  import FilaJuego from './FilaJuego.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import type { Juego } from '../tipos';

  interface Props {
    juegos: Juego[];
    alOrdenar: (ids: number[]) => void;
    posiciones?: boolean;
    meta?: (juego: Juego) => string;
    acciones?: Snippet<[Juego]>;
    extra?: Snippet<[Juego]>;
    tipo?: string;
  }
  let { juegos, alOrdenar, posiciones = true, meta, acciones: accionesJuego, extra: extraJuego, tipo = 'juegos' }: Props = $props();

  let elementos = $state<Juego[]>([]);
  let arrastrando = $state(false);

  // Mientras no se está arrastrando, la lista refleja los datos (que pueden cambiar por otras acciones)
  $effect(() => {
    if (!arrastrando) elementos = [...juegos];
  });

  function considerar(evento: CustomEvent<DndEvent<Juego>>) {
    arrastrando = true;
    elementos = evento.detail.items;
  }

  function finalizar(evento: CustomEvent<DndEvent<Juego>>) {
    elementos = evento.detail.items;
    arrastrando = false;
    const antes = juegos.map((j) => j.id).join();
    const ahora = elementos.map((j) => j.id);
    if (ahora.join() !== antes) alOrdenar(ahora);
  }
</script>

<div
  class="filas lista-ordenable"
  use:dragHandleZone={{ items: elementos, flipDurationMs: dur(220), type: tipo, dropTargetStyle: {} }}
  onconsider={considerar}
  onfinalize={finalizar}
>
  {#each elementos as juego, i (juego.id)}
    <div class="lista-ordenable__elemento" animate:flip={{ duration: dur(220) }}>
      {#snippet asa()}
        <span class="fila-juego__asa" use:dragHandle aria-label="Arrastrar {juego.nombre} para ordenarlo"><GripVertical size={18} /></span>
      {/snippet}
      {#snippet extraFila()}{@render extraJuego?.(juego)}{/snippet}
      {#snippet accionesFila()}{@render accionesJuego?.(juego)}{/snippet}
      <FilaJuego {juego} posicion={posiciones ? i + 1 : undefined} meta={meta?.(juego)} {asa}
        extra={extraJuego ? extraFila : undefined} acciones={accionesJuego ? accionesFila : undefined} />
    </div>
  {/each}
</div>
