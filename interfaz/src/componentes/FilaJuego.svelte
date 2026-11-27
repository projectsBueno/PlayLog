<!-- Un juego en formato fila: miniatura, nombre y datos (para la cola, las sagas, las listas...). -->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import Portada from './Portada.svelte';
  import { abrirFicha } from '../lib/acciones';
  import { ui } from '../lib/ui.svelte';
  import type { Juego } from '../tipos';

  interface Props {
    juego: Juego;
    posicion?: number | string;
    meta?: string;
    extra?: Snippet;
    acciones?: Snippet;
    asa?: Snippet;
    onabrir?: () => void;
  }
  let { juego, posicion, meta, extra, acciones, asa, onabrir }: Props = $props();
  let mini: HTMLElement | undefined = $state();

  const textoMeta = $derived(meta ?? ([juego.plataforma, juego.anio, juego.compania].filter(Boolean).join(' · ') || 'Sin datos todavía'));

  function abrir() {
    if (onabrir) onabrir();
    else abrirFicha(juego.id, mini?.querySelector<HTMLElement>('.portada'));
  }

  function menu(evento: MouseEvent) {
    evento.preventDefault();
    ui.menu = { x: evento.clientX, y: evento.clientY, juegoId: juego.id };
  }
</script>

<div class="fila-juego" data-juego={juego.id} style:--color-juego={juego.color}>
  <button class="fila-juego__abrir" aria-label="Abrir {juego.nombre}" onclick={abrir} oncontextmenu={menu}></button>
  {#if asa}{@render asa()}{/if}
  {#if posicion !== undefined}<span class="fila-juego__posicion">{posicion}</span>{/if}
  <div class="fila-juego__mini" bind:this={mini}><Portada {juego} ancho={160} /></div>
  <div class="fila-juego__textos">
    <div class="fila-juego__titulo">{juego.nombre}</div>
    <div class="fila-juego__meta">{textoMeta}</div>
  </div>
  {#if extra}<div class="fila-juego__extra">{@render extra()}</div>{/if}
  {#if acciones}<div class="fila-juego__acciones">{@render acciones()}</div>{/if}
</div>
