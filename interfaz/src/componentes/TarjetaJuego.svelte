<!--
  Tarjeta de un juego en la rejilla: portada + nombre + plataforma.
    - Clic: abre su ficha (la portada "vuela" hasta ella).
    - Clic derecho o mantener pulsado (móvil): menú con acciones rápidas.
    - Al pasar el ratón: botones de favorito y de cambio de estado.
    - En modo selección: clic marca o desmarca la tarjeta.
-->
<script lang="ts">
  import { Check, Ellipsis, Heart } from '@lucide/svelte';
  import Portada from './Portada.svelte';
  import { abrirFicha, alternarFavorito } from '../lib/acciones';
  import { ui } from '../lib/ui.svelte';
  import type { Juego } from '../tipos';

  interface Props {
    juego: Juego;
    seleccionando?: boolean;
    seleccionado?: boolean;
    onseleccionar?: (id: number, evento: MouseEvent) => void;
    estado?: boolean;
    rapidas?: boolean;
    ancho?: number;
    meta?: string;
  }
  let { juego, seleccionando = false, seleccionado = false, onseleccionar, estado = true, rapidas = true, ancho = 320,
    meta }: Props = $props();

  let caja: HTMLElement | undefined = $state();
  const textoMeta = $derived(meta ?? ([juego.plataforma, juego.anio].filter(Boolean).join(' · ') || 'Sin plataforma'));

  // --- Mantener pulsado en el móvil = menú contextual ---
  let temporizador: ReturnType<typeof setTimeout> | undefined;
  let inicio = { x: 0, y: 0 };
  let menuAbiertoAhora = false;

  function alPulsar(evento: PointerEvent) {
    if (evento.pointerType === 'mouse') return;
    inicio = { x: evento.clientX, y: evento.clientY };
    clearTimeout(temporizador);
    temporizador = setTimeout(() => {
      menuAbiertoAhora = true;
      navigator.vibrate?.(12);
      ui.menu = { x: inicio.x, y: inicio.y, juegoId: juego.id };
    }, 480);
  }
  function alMover(evento: PointerEvent) {
    if (Math.hypot(evento.clientX - inicio.x, evento.clientY - inicio.y) > 10) clearTimeout(temporizador);
  }
  function alSoltar() {
    clearTimeout(temporizador);
  }

  function alHacerClic(evento: MouseEvent) {
    if (menuAbiertoAhora) {
      menuAbiertoAhora = false;
      return;
    }
    if (seleccionando) {
      onseleccionar?.(juego.id, evento);
      return;
    }
    abrirFicha(juego.id, caja?.querySelector<HTMLElement>('.portada'));
  }

  function menuContextual(evento: MouseEvent) {
    evento.preventDefault();
    clearTimeout(temporizador);
    ui.menu = { x: evento.clientX, y: evento.clientY, juegoId: juego.id };
  }

  function menuDesdeBoton(evento: MouseEvent) {
    const r = (evento.currentTarget as HTMLElement).getBoundingClientRect();
    ui.menu = { x: r.left, y: r.bottom + 6, juegoId: juego.id };
  }
</script>

<article
  class="tarjeta-juego"
  class:tarjeta-juego--seleccionando={seleccionando}
  class:tarjeta-juego--seleccionada={seleccionado}
  style:--color-juego={juego.color}
  data-juego={juego.id}
>
  <div bind:this={caja}>
    <Portada {juego} {ancho} nota fav {estado} />
  </div>
  <div>
    <h3 class="tarjeta-juego__titulo">{juego.nombre}</h3>
    <p class="tarjeta-juego__meta cortar">{textoMeta}</p>
  </div>
  <button
    class="tarjeta-juego__boton"
    aria-label={seleccionando ? `${seleccionado ? 'Desmarcar' : 'Marcar'} ${juego.nombre}` : `Abrir ${juego.nombre}`}
    aria-pressed={seleccionando ? seleccionado : undefined}
    onclick={alHacerClic}
    oncontextmenu={menuContextual}
    onpointerdown={alPulsar}
    onpointermove={alMover}
    onpointerup={alSoltar}
    onpointercancel={alSoltar}
  ></button>
  {#if seleccionando}
    <span class="tarjeta-juego__marca" aria-hidden="true"><Check size={16} strokeWidth={3} /></span>
  {:else if rapidas}
    <div class="tarjeta-juego__rapidas">
      <button class="boton-rapido" class:boton-rapido--activo={juego.favorito} title={juego.favorito ? 'Quitar de favoritos' : 'Favorito'}
        aria-label="Favorito" onclick={() => alternarFavorito(juego.id)}>
        <Heart size={16} fill={juego.favorito ? 'currentColor' : 'none'} />
      </button>
      <button class="boton-rapido" title="Más acciones" aria-label="Más acciones" onclick={menuDesdeBoton}>
        <Ellipsis size={16} />
      </button>
    </div>
  {/if}
</article>
