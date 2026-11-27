<!-- Pestañas con una rayita que se desliza hasta la pestaña elegida. -->
<script lang="ts" generics="T extends string">
  import type { Component } from 'svelte';

  interface Pestana {
    valor: T;
    texto: string;
    icono?: Component<any>;
    cuenta?: number;
  }
  interface Props {
    pestanas: Pestana[];
    valor: T;
    alCambiar: (valor: T) => void;
  }
  let { pestanas, valor, alCambiar }: Props = $props();

  let contenedor: HTMLElement | undefined = $state();
  let indicador = $state({ left: 0, width: 0 });

  function medir() {
    const activa = contenedor?.querySelector<HTMLElement>('[aria-selected="true"]');
    if (activa) indicador = { left: activa.offsetLeft, width: activa.offsetWidth };
  }

  $effect(() => {
    void valor;
    void pestanas.length;
    requestAnimationFrame(medir);
  });
</script>

<svelte:window onresize={medir} />

<div class="pestanas" role="tablist" bind:this={contenedor}>
  {#each pestanas as p (p.valor)}
    {@const Icono = p.icono}
    <button class="pestanas__boton" role="tab" aria-selected={p.valor === valor} onclick={() => alCambiar(p.valor)}>
      {#if Icono}<Icono size={17} />{/if}
      {p.texto}
      {#if p.cuenta}<span class="pestanas__cuenta">{p.cuenta}</span>{/if}
    </button>
  {/each}
  <span class="pestanas__indicador" style:left="{indicador.left}px" style:width="{indicador.width}px"></span>
</div>
