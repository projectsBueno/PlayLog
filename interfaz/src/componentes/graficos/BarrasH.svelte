<!--
  Barras horizontales. Si un dato trae "partes", la barra se divide en trozos de colores
  (por ejemplo, cuántos juegos de cada plataforma están completados, pendientes...).
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import { numero } from '../../lib/formato';

  interface Parte { etiqueta: string; valor: number; color: string }
  interface Dato { etiqueta: string; valor: number; color?: string; partes?: Parte[]; maximo?: number; texto?: string }
  let { datos, decimales = false, alClic }: { datos: Dato[]; decimales?: boolean; alClic?: (etiqueta: string) => void } = $props();

  const maximo = $derived(Math.max(1, ...datos.map((d) => d.maximo ?? d.valor)));
  let visible = $state(false);
  onMount(() => requestAnimationFrame(() => (visible = true)));
</script>

<ul class="barras-h">
  {#each datos as d, i (d.etiqueta)}
    <li class="barras-h__fila">
      {#if alClic}
        <button class="barras-h__etiqueta barras-h__etiqueta--enlace" onclick={() => alClic(d.etiqueta)} title="Ver en la Biblioteca">{d.etiqueta}</button>
      {:else}
        <span class="barras-h__etiqueta" title={d.etiqueta}>{d.etiqueta}</span>
      {/if}
      <div class="barras-h__pista">
        <div class="barras-h__barra" style:width="{visible ? (100 * d.valor) / (d.maximo ?? maximo) : 0}%" style:transition-delay="{i * 45}ms"
          style:background={d.partes ? 'none' : d.color ?? 'var(--grad-marca)'}>
          {#if d.partes}
            {#each d.partes.filter((p) => p.valor > 0) as p (p.etiqueta)}
              <span style:flex={p.valor} style:background={p.color} title="{p.etiqueta}: {p.valor}"></span>
            {/each}
          {/if}
        </div>
      </div>
      <b class="barras-h__valor">{d.texto ?? (decimales ? numero(d.valor) : d.valor)}</b>
    </li>
  {/each}
</ul>
