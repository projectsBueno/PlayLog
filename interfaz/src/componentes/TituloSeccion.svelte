<script lang="ts">
  import type { Snippet } from 'svelte';

  interface Props {
    titulo: string;
    detalle?: string;
    accion?: Snippet;
  }
  let { titulo, detalle = '', accion }: Props = $props();
</script>

<div class="titulo-seccion">
  <h2>{titulo}</h2>
  {#if detalle}<span class="titulo-seccion__detalle">{detalle}</span>{/if}
  {#if accion}<div class="titulo-seccion__accion">{@render accion()}</div>{/if}
</div>
