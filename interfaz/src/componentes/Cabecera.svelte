<!-- Cabecera de cada página: antetítulo, título grande, texto y botones a la derecha. -->
<script lang="ts">
  import type { Snippet } from 'svelte';

  interface Props {
    titulo: string;
    antetitulo?: string;
    texto?: string;
    acciones?: Snippet;
  }
  let { titulo, antetitulo = '', texto = '', acciones }: Props = $props();
</script>

<header class="cabecera-pagina">
  <div>
    {#if antetitulo}<p class="cabecera-pagina__antetitulo">{antetitulo}</p>{/if}
    <h1 class="cabecera-pagina__titulo">{titulo}</h1>
    {#if texto}<p class="cabecera-pagina__texto">{texto}</p>{/if}
  </div>
  {#if acciones}<div class="cabecera-pagina__acciones">{@render acciones()}</div>{/if}
</header>
