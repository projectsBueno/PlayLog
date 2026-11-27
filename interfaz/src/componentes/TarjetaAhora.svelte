<!--
  Tarjeta de "Jugando ahora": la portada sobre un fondo teñido con el color del juego, con un
  borde de luz que gira y un brillo que "respira" (se pueden apagar con las animaciones).
-->
<script lang="ts">
  import { Maximize2, Pause, Trophy } from '@lucide/svelte';
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { abrirFicha, aparcar, terminar } from '../lib/acciones';
  import { urlImagen } from '../lib/formato';
  import type { Juego } from '../tipos';

  let { juego }: { juego: Juego } = $props();
  let caja: HTMLElement | undefined = $state();
  const color = $derived(juego.color ?? almacen.estado('jugando').color);
  const fondo = $derived(urlImagen(juego.foto, 160));
  const detalle = $derived([juego.plataforma, juego.compania].filter(Boolean).join(' · '));

  function ficha() {
    abrirFicha(juego.id, caja?.querySelector<HTMLElement>('.portada'));
  }
</script>

<article class="ahora" style:--color-juego={color} data-juego={juego.id}>
  <div class="ahora__interior">
    {#if fondo}<div class="ahora__fondo" style:background-image="url('{fondo}')"></div>{/if}
    <button class="ahora__portada" bind:this={caja} onclick={ficha} aria-label="Abrir {juego.nombre}">
      <Portada {juego} ancho={320} />
    </button>
    <div class="ahora__datos">
      <span class="ahora__en-vivo"><i></i>Jugando</span>
      <h3 class="ahora__titulo">{juego.nombre}</h3>
      {#if detalle}<p class="ahora__meta">{detalle}</p>{/if}
      <div class="ahora__acciones">
        <button class="boton boton--primario boton--pequeno" onclick={() => terminar(juego.id)}><Trophy size={16} /> Terminado</button>
        <button class="boton boton--pequeno" onclick={() => aparcar(juego.id)} title="Vuelve al final de tu cola de pendientes">
          <Pause size={16} /> Aparcar
        </button>
        <button class="boton boton--fantasma boton--pequeno" onclick={ficha}><Maximize2 size={15} /> Ficha</button>
      </div>
    </div>
  </div>
</article>
