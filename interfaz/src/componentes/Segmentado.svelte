<!-- Varias opciones en una barra, de las que se elige una (Oscuro/Claro, Portadas/Lista/Tabla...). -->
<script lang="ts" generics="T extends string">
  import type { Component } from 'svelte';

  interface Opcion {
    valor: T;
    texto: string;
    icono?: Component<any>;
    soloIcono?: boolean;
  }
  interface Props {
    opciones: Opcion[];
    valor: T;
    alCambiar: (valor: T, evento: MouseEvent) => void;
    bloque?: boolean;
    etiqueta?: string;
  }
  let { opciones, valor, alCambiar, bloque = false, etiqueta = '' }: Props = $props();
</script>

<div class="segmentado" class:segmentado--bloque={bloque} role="group" aria-label={etiqueta}>
  {#each opciones as opcion (opcion.valor)}
    {@const Icono = opcion.icono}
    <button class="segmentado__opcion" aria-pressed={opcion.valor === valor} title={opcion.soloIcono ? opcion.texto : undefined}
      aria-label={opcion.soloIcono ? opcion.texto : undefined} onclick={(e) => alCambiar(opcion.valor, e)}>
      {#if Icono}<Icono size={16} />{/if}
      {#if !opcion.soloIcono}{opcion.texto}{/if}
    </button>
  {/each}
</div>
