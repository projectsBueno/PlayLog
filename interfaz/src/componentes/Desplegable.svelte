<!-- Un botón que abre un menú debajo de él (por ejemplo "Ordenar" o "Cambiar estado"). -->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import MenuFlotante from './MenuFlotante.svelte';

  interface Props {
    boton: Snippet;
    children: Snippet<[() => void]>;
    clase?: string;
    titulo?: string;
    etiqueta?: string;
    alinear?: 'inicio' | 'fin';
    desactivado?: boolean;
  }
  let { boton, children, clase = 'boton', titulo = '', etiqueta = '', alinear = 'inicio', desactivado = false }: Props = $props();

  let abierto = $state(false);
  let disparador: HTMLButtonElement | undefined = $state();
  let posicion = $state({ x: 0, y: 0 });

  function alternar() {
    if (abierto) {
      abierto = false;
      return;
    }
    const r = disparador!.getBoundingClientRect();
    posicion = { x: alinear === 'fin' ? r.right : r.left, y: r.bottom + 6 };
    abierto = true;
  }

  function cerrar() {
    abierto = false;
    disparador?.focus({ preventScroll: true });
  }
</script>

<button bind:this={disparador} class={clase} title={titulo} aria-label={etiqueta || undefined} aria-haspopup="menu"
  aria-expanded={abierto} disabled={desactivado} onclick={alternar}>
  {@render boton()}
</button>
{#if abierto}
  <MenuFlotante x={posicion.x} y={posicion.y} alCerrar={cerrar} {alinear} etiqueta={etiqueta || titulo}>
    {@render children(cerrar)}
  </MenuFlotante>
{/if}
