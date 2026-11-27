<!-- Mensaje para cuando no hay nada que enseñar (con sugerencia de qué hacer). -->
<script lang="ts">
  import type { Component, Snippet } from 'svelte';

  interface Props {
    icono: Component<any>;
    titulo: string;
    texto?: string;
    compacto?: boolean;
    children?: Snippet;
  }
  let { icono: Icono, titulo, texto = '', compacto = false, children }: Props = $props();
</script>

<div class="vacio" class:vacio--compacto={compacto}>
  <span class="vacio__icono"><Icono size={compacto ? 22 : 28} /></span>
  <p class="vacio__titulo">{titulo}</p>
  {#if texto}<p class="vacio__texto">{texto}</p>{/if}
  {#if children}<div class="grupo-botones">{@render children()}</div>{/if}
</div>
