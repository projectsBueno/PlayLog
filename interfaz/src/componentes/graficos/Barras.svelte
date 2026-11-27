<!-- Barras verticales (notas, décadas, meses). Crecen desde abajo al aparecer. -->
<script lang="ts">
  import { onMount } from 'svelte';

  interface Dato { etiqueta: string; valor: number; detalle?: string; destacado?: boolean }
  let { datos, alto = 180, degradado = 'var(--grad-marca)' }: { datos: Dato[]; alto?: number; degradado?: string } = $props();

  const maximo = $derived(Math.max(1, ...datos.map((d) => d.valor)));
  let visible = $state(false);
  onMount(() => requestAnimationFrame(() => (visible = true)));
</script>

<div class="barras" style:--alto="{alto}px" style:--columnas={datos.length}>
  {#each datos as d, i (d.etiqueta)}
    <div class="barras__columna" title={d.detalle ?? `${d.etiqueta}: ${d.valor}`}>
      <div class="barras__pista">
        <div class="barras__barra" class:barras__barra--destacada={d.destacado}
          style:height="{visible ? (100 * d.valor) / maximo : 0}%" style:--fondo-barra={degradado} style:transition-delay="{i * 35}ms">
          <!-- el número va pegado encima de su barra y sube con ella -->
          <span class="barras__valor" style:opacity={visible && d.valor ? 1 : 0}>{d.valor}</span>
        </div>
      </div>
      <span class="barras__etiqueta">{d.etiqueta}</span>
    </div>
  {/each}
</div>
