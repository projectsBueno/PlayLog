<!-- Tarjeta de saga: imagen (o abanico de portadas), progreso, nota media y el siguiente juego. -->
<script lang="ts">
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { media, numero, urlImagen } from '../lib/formato';
  import type { Saga } from '../tipos';

  let { saga, alAbrir }: { saga: Saga; alAbrir: () => void } = $props();

  const juegos = $derived(almacen.juegosDeSaga(saga));
  const completados = $derived(juegos.filter((j) => j.estado === 'completado').length);
  const porcentaje = $derived(juegos.length ? Math.round((100 * completados) / juegos.length) : 0);
  const nota = $derived(media(juegos));
  const siguiente = $derived(almacen.siguienteDeSaga(juegos));
  const imagen = $derived(urlImagen(saga.foto, 720));
  const abanico = $derived(juegos.slice(0, 3));
  const posiciones: Record<number, number[]> = { 1: [0], 2: [-0.6, 0.6], 3: [-1, 0, 1] };
</script>

<button class="tarjeta-saga" onclick={alAbrir} style:--color-juego={saga.color ?? juegos[0]?.color ?? null} aria-label="Abrir saga {saga.nombre}">
  <div class="tarjeta-saga__cabecera">
    {#if imagen}
      <img class="tarjeta-saga__imagen" src={imagen} alt="" loading="lazy" />
    {:else}
      {#each abanico as juego, i (juego.id)}
        <div class="tarjeta-saga__carta" style:--x={posiciones[abanico.length][i]}><Portada {juego} ancho={320} /></div>
      {/each}
    {/if}
  </div>
  <div class="tarjeta-saga__cuerpo">
    <h3 class="tarjeta-saga__titulo">{saga.nombre}</h3>
    <p class="tarjeta-saga__resumen">
      <span>{juegos.length ? `${completados} de ${juegos.length} completados` : 'Sin juegos todavía'}</span>
      {#if nota !== null}<b>{numero(nota)}</b>{/if}
    </p>
    <div class="progreso"><i style:--valor="{porcentaje}%"></i></div>
    {#if siguiente}
      <p class="tarjeta-saga__siguiente">{siguiente.estado === 'jugando' ? 'Jugando' : 'Siguiente'}: <span>{siguiente.nombre}</span></p>
    {:else if juegos.length && completados === juegos.length}
      <p class="tarjeta-saga__siguiente tarjeta-saga__siguiente--completa">Saga completada ✓</p>
    {:else}
      <p class="tarjeta-saga__siguiente">&nbsp;</p>
    {/if}
  </div>
</button>
