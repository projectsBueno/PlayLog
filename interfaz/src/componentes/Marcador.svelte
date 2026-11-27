<!-- Franja de cifras grandes (completados, nota media...). -->
<script lang="ts">
  import NumeroAnimado from './NumeroAnimado.svelte';

  interface Cifra {
    valor: number | null;
    rotulo: string;
    decimales?: number;
    destacada?: boolean;
    sufijo?: string;
  }
  let { cifras }: { cifras: Cifra[] } = $props();
</script>

<div class="marcador">
  {#each cifras as cifra (cifra.rotulo)}
    <div class="marcador__cifra" class:marcador__cifra--destacada={cifra.destacada}>
      <div class="marcador__numero">
        {#if cifra.valor === null}—{:else}<NumeroAnimado valor={cifra.valor} decimales={cifra.decimales ?? 0} />{/if}
        {#if cifra.sufijo}<small>{cifra.sufijo}</small>{/if}
      </div>
      <div class="marcador__rotulo">{cifra.rotulo}</div>
    </div>
  {/each}
</div>
