<!-- La nota de un juego como 10 segmentos que se rellenan (un 7,5 llena siete y medio). -->
<script lang="ts">
  import { numero } from '../lib/formato';

  let { valor }: { valor: number } = $props();
</script>

<div class="barra-nota" aria-label="Valoración: {numero(valor)} de 10">
  <span class="barra-nota__numero">{numero(valor)}</span>
  <div class="barra-nota__segmentos">
    {#each Array(10) as _, i}
      <i style:--lleno="{Math.max(0, Math.min(1, valor - i)) * 100}%" style:transition-delay="{i * 35}ms"></i>
    {/each}
  </div>
</div>
