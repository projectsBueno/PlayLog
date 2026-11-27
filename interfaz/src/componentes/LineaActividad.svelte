<!-- Una entrada del diario de actividad ("Completaste Hades con un 9 · ayer a las 22:10"). -->
<script lang="ts">
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { abrirFicha } from '../lib/acciones';
  import { describirEvento } from '../lib/actividad';
  import { haceCuanto } from '../lib/formato';
  import type { Evento } from '../tipos';

  let { evento, sinPortada = false }: { evento: Evento; sinPortada?: boolean } = $props();
  const d = $derived(describirEvento(evento));
  const juego = $derived(evento.juego_id ? almacen.porId.get(evento.juego_id) : undefined);
  const nombre = $derived(juego?.nombre ?? evento.datos.nombre ?? 'un juego');
</script>

<li class="actividad__linea">
  <span class="actividad__icono" style:--color={d.color}><d.icono size={15} /></span>
  {#if !sinPortada}
    <span class="actividad__mini">
      {#if juego}<Portada {juego} ancho={160} />{:else}<Portada nombre={nombre} />{/if}
    </span>
  {/if}
  <p class="actividad__texto">
    {d.verbo}
    {#if juego}
      <button class="actividad__juego" onclick={() => abrirFicha(juego.id)}>{nombre}</button>
    {:else}<b>{nombre}</b>{/if}
    {d.detalle}
  </p>
  <time class="actividad__cuando" datetime={evento.creado_en.replace(' ', 'T')}>{haceCuanto(evento.creado_en)}</time>
</li>
