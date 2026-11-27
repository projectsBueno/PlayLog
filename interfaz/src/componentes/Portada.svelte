<!--
  Portada de un juego (o de una saga). Si no hay imagen, dibuja un "cartel" con las iniciales
  y un color propio de cada nombre. La imagen aparece con un fundido al terminar de cargar.
-->
<script lang="ts">
  import { Heart } from '@lucide/svelte';
  import { iniciales, numero, tono, urlImagen } from '../lib/formato';
  import { almacen } from '../lib/estado.svelte';
  import type { Juego } from '../tipos';

  interface Props {
    juego?: (Pick<Juego, 'nombre' | 'foto' | 'valoracion' | 'favorito' | 'estado'> & { color?: string | null }) | null;
    nombre?: string;
    foto?: string | null;
    /** Color dominante de la imagen: se ve de fondo mientras la imagen termina de cargar. */
    color?: string | null;
    /** Ancho de la miniatura que se pide al servidor (más pequeña = más rápida). */
    ancho?: number;
    nota?: boolean;
    fav?: boolean;
    estado?: boolean;
    nombreTransicion?: string | null;
    clase?: string;
  }

  let { juego = null, nombre = '', foto = null, color = null, ancho = 320, nota = false, fav = false, estado = false,
    nombreTransicion = null, clase = '' }: Props = $props();

  const titulo = $derived(juego?.nombre ?? nombre);
  const src = $derived(urlImagen(juego ? juego.foto : foto, ancho));
  let cargada = $state(false);
  let fallo = $state(false);
  let imagen: HTMLImageElement | undefined = $state();

  // Si cambia la imagen (has puesto otra portada), se vuelve a esperar a que cargue
  $effect(() => {
    void src;
    cargada = false;
    fallo = false;
  });
  // Las imágenes que ya estaban en la caché del navegador pueden estar listas antes de escuchar "load"
  $effect(() => {
    if (imagen?.complete && imagen.naturalWidth) cargada = true;
  });
</script>

<div
  class="portada {clase}"
  class:portada--sin-imagen={!src || fallo}
  style:--tono={tono(titulo)}
  style:background-color={src && !fallo && !cargada ? (juego?.color ?? color ?? undefined) : undefined}
  style:--estado={estado && juego ? almacen.estado(juego.estado).color : undefined}
  style:view-transition-name={nombreTransicion}
>
  {#if src && !fallo}
    <img
      bind:this={imagen}
      class="portada__img"
      class:cargada
      {src}
      alt=""
      loading="lazy"
      decoding="async"
      draggable="false"
      onload={() => (cargada = true)}
      onerror={() => (fallo = true)}
    />
  {:else}
    <span class="portada__iniciales" aria-hidden="true">{iniciales(titulo)}</span>
  {/if}
  {#if nota && juego?.valoracion !== null && juego?.valoracion !== undefined}
    <span class="portada__nota" title="Tu valoración">{numero(juego.valoracion)}</span>
  {/if}
  {#if fav && juego?.favorito}
    <span class="portada__fav" title="Favorito"><Heart size={18} fill="currentColor" strokeWidth={1.5} /></span>
  {/if}
  {#if estado && juego}<span class="portada__estado"></span>{/if}
</div>
