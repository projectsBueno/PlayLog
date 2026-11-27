<!--
  Ventana (modal). En el ordenador aparece en el centro; en el móvil es una "hoja" que sube desde
  abajo y se cierra deslizándola hacia abajo. También se cierra con Esc, tocando fuera o con el
  botón/gesto "Atrás" del móvil (ver ui.svelte.ts).
-->
<script lang="ts">
  import type { Snippet } from 'svelte';
  import { onMount } from 'svelte';
  import { fade } from 'svelte/transition';
  import { X } from '@lucide/svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';

  interface Props {
    idModal: number;
    titulo?: string;
    ancho?: 'estrecha' | 'normal' | 'media' | 'ancha';
    children: Snippet;
    pie?: Snippet;
    cabecera?: Snippet;
    alCerrar?: () => void;
    etiqueta?: string;
    sinEntrada?: boolean;
    clase?: string;
    estilo?: string;
  }
  let { idModal, titulo = '', ancho = 'normal', children, pie, cabecera, alCerrar, etiqueta = '', sinEntrada = false,
    clase = '', estilo = '' }: Props = $props();

  let caja: HTMLElement | undefined = $state();
  let desplazamiento = $state(0);
  let arrastrando = $state(false);

  function cerrar() {
    if (alCerrar) alCerrar();
    else ui.cerrar(idModal);
  }

  /** Salida: si hay una View Transition en marcha (portada que vuela), sin animación propia. */
  function duracionSalida(ms: number) {
    return document.documentElement.dataset.transicion ? 0 : dur(ms);
  }

  function salida(_nodo: Element) {
    const movil = innerWidth <= 720;
    return {
      duration: duracionSalida(movil ? 280 : 180),
      css: (t: number) => (movil
        ? `transform: translateY(${(1 - t) * 100}%)`
        : `opacity: ${t}; transform: scale(${0.965 + 0.035 * t})`),
    };
  }

  function esLaDeArriba() {
    return ui.modales.at(-1)?.id === idModal;
  }

  function teclado(evento: KeyboardEvent) {
    if (!esLaDeArriba()) return;
    if (evento.key === 'Escape' && !ui.menu) {
      evento.preventDefault();
      cerrar();
    }
    if (evento.key === 'Tab' && caja) {
      // Mantener el foco dentro de la ventana (accesibilidad)
      const enfocables = [...caja.querySelectorAll<HTMLElement>('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])')]
        .filter((e) => !e.hasAttribute('disabled') && e.offsetParent !== null);
      if (!enfocables.length) return;
      const primero = enfocables[0];
      const ultimo = enfocables[enfocables.length - 1];
      if (evento.shiftKey && document.activeElement === primero) {
        evento.preventDefault();
        ultimo.focus();
      } else if (!evento.shiftKey && document.activeElement === ultimo) {
        evento.preventDefault();
        primero.focus();
      }
    }
  }

  // Tocar fuera cierra (solo si el toque empezó fuera: así no se cierra al seleccionar texto)
  let pulsadoFuera = false;

  // --- Deslizar hacia abajo para cerrar (móvil) ---
  let inicioY = 0;
  let inicioT = 0;
  function empezarArrastre(evento: PointerEvent) {
    if (innerWidth > 720) return;
    arrastrando = true;
    inicioY = evento.clientY;
    inicioT = performance.now();
    (evento.currentTarget as HTMLElement).setPointerCapture(evento.pointerId);
  }
  function arrastrar(evento: PointerEvent) {
    if (!arrastrando) return;
    desplazamiento = Math.max(0, evento.clientY - inicioY);
  }
  function soltar() {
    if (!arrastrando) return;
    arrastrando = false;
    const velocidad = desplazamiento / Math.max(1, performance.now() - inicioT);
    if (desplazamiento > 120 || velocidad > 0.7) cerrar();
    else desplazamiento = 0;
  }

  onMount(() => {
    caja?.focus({ preventScroll: true });
  });
</script>

<svelte:window onkeydown={teclado} />

<div
  class="capa-modal"
  class:sin-entrada={sinEntrada}
  role="presentation"
  out:fade|global={{ duration: duracionSalida(200) }}
  onpointerdown={(e) => (pulsadoFuera = e.target === e.currentTarget)}
  onclick={(e) => {
    if (pulsadoFuera && e.target === e.currentTarget) cerrar();
  }}
>
  <div
    bind:this={caja}
    class="modal modal--{ancho} {clase}"
    class:sin-entrada={sinEntrada}
    role="dialog"
    aria-modal="true"
    aria-label={etiqueta || titulo}
    tabindex="-1"
    style={estilo}
    style:transform={desplazamiento ? `translateY(${desplazamiento}px)` : undefined}
    style:transition={arrastrando ? 'none' : 'transform 260ms var(--curva-salida)'}
    out:salida|global
  >
    <div class="modal__asa" role="presentation" onpointerdown={empezarArrastre} onpointermove={arrastrar} onpointerup={soltar}
      onpointercancel={soltar}></div>
    {#if cabecera}
      {@render cabecera()}
    {:else if titulo}
      <div class="modal__cabecera">
        <h2 class="modal__titulo">{titulo}</h2>
        <button class="boton boton--fantasma boton--icono modal__cerrar" aria-label="Cerrar" onclick={cerrar}><X size={20} /></button>
      </div>
    {/if}
    <div class="modal__cuerpo">
      {@render children()}
    </div>
    {#if pie}<div class="modal__pie">{@render pie()}</div>{/if}
  </div>
</div>
