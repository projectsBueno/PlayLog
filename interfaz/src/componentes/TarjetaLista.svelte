<!-- Tarjeta de una lista: tira de hasta 4 portadas, nombre, descripción (siempre 2 líneas) y recuento. -->
<script lang="ts">
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { plural } from '../lib/formato';
  import type { Lista } from '../tipos';

  let { lista, alAbrir }: { lista: Lista; alAbrir: () => void } = $props();

  const juegos = $derived(almacen.juegosDeLista(lista));
  const muestra = $derived(juegos.slice(0, 4));
  const completados = $derived(juegos.filter((j) => j.estado === 'completado').length);
  const resumen = $derived(plural(juegos.length, 'juego', 'juegos') + (completados ? ` · ${plural(completados, 'completado', 'completados')}` : ''));
</script>

<button class="tarjeta-lista" onclick={alAbrir} aria-label="Abrir lista {lista.nombre}">
  <div class="tarjeta-lista__tira">
    {#if muestra.length}
      {#each muestra as juego (juego.id)}<div class="tarjeta-lista__hueco"><Portada {juego} ancho={320} /></div>{/each}
      {#each Array(4 - muestra.length) as _}<div class="tarjeta-lista__hueco tarjeta-lista__hueco--vacio"></div>{/each}
    {:else}
      <div class="tarjeta-lista__vacia">Lista vacía</div>
    {/if}
  </div>
  <div class="tarjeta-lista__cuerpo">
    <h3 class="tarjeta-lista__titulo">{lista.nombre}</h3>
    <p class="tarjeta-lista__descripcion">{lista.descripcion ?? ''}</p>
    <p class="tarjeta-lista__recuento">{resumen}</p>
  </div>
</button>
