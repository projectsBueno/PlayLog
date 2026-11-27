<!--
  Elegir una imagen: arrastrarla, pegarla (Ctrl+V), subir un archivo o pegar un enlace.
  La imagen se sube al momento y se guarda su ruta (las imágenes que al final no se usan
  se pueden borrar desde Datos → Mantenimiento).
-->
<script lang="ts">
  import { ImagePlus, Link, Search, X } from '@lucide/svelte';
  import { slide } from 'svelte/transition';
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import { urlImagen } from '../lib/formato';

  interface Props {
    ruta: string | null;
    tipo?: 'portadas' | 'sagas' | 'fondos';
    nombre?: string;
    forma?: 'portada' | 'ancha';
    alCambiar?: (ruta: string | null, color: string | null) => void;
  }
  let { ruta = $bindable(null), tipo = 'portadas', nombre = '', forma = 'portada', alCambiar }: Props = $props();

  let subiendo = $state(false);
  let encima = $state(false);
  let verEnlace = $state(false);
  let enlace = $state('');
  let caja: HTMLElement | undefined = $state();

  async function subir(origen: File | string) {
    subiendo = true;
    try {
      const r = await almacen.subirImagen(origen, tipo);
      ruta = r.ruta;
      alCambiar?.(r.ruta, r.color);
      verEnlace = false;
      enlace = '';
    } catch (error) {
      ui.error(error);
    } finally {
      subiendo = false;
    }
  }

  function soltar(evento: DragEvent) {
    evento.preventDefault();
    encima = false;
    const archivo = evento.dataTransfer?.files?.[0];
    if (archivo?.type.startsWith('image/')) return subir(archivo);
    const texto = evento.dataTransfer?.getData('text/uri-list') || evento.dataTransfer?.getData('text/plain');
    if (texto?.startsWith('http')) subir(texto.trim());
  }

  // Pegar una imagen copiada (por ejemplo, "Copiar imagen" en Google Imágenes) con Ctrl+V
  function pegar(evento: ClipboardEvent) {
    // Solo responde el selector de la ventana que está delante (puede haber varias abiertas)
    const capas = document.querySelectorAll('.capa-modal');
    if (capas.length && !capas[capas.length - 1].contains(caja ?? null)) return;
    const destino = evento.target as HTMLElement | null;
    if (destino?.closest('input, textarea') && !destino.closest('.elegir-imagen')) return;
    const archivo = [...(evento.clipboardData?.files ?? [])].find((f) => f.type.startsWith('image/'));
    if (archivo) {
      evento.preventDefault();
      subir(archivo);
    }
  }

  const busqueda = $derived(`https://www.google.com/search?tbm=isch&q=${encodeURIComponent(`${nombre} ${tipo === 'portadas' ? 'cover art' : ''}`.trim())}`);
</script>

<svelte:window onpaste={pegar} />

<div class="elegir-imagen elegir-imagen--{forma}" bind:this={caja}>
  <label class="elegir-imagen__zona" class:encima class:subiendo ondragover={(e) => { e.preventDefault(); encima = true; }}
    ondragleave={() => (encima = false)} ondrop={soltar}>
    {#if forma === 'portada'}
      <Portada {nombre} foto={ruta} ancho={480} />
    {:else if ruta}
      <img class="elegir-imagen__ancha" src={urlImagen(ruta, 720)} alt="" />
    {:else}
      <span class="elegir-imagen__vacia"></span>
    {/if}
    <span class="elegir-imagen__capa">
      <ImagePlus size={24} />
      <span>{subiendo ? 'Subiendo…' : ruta ? 'Cambiar imagen' : 'Arrastra, pega o elige una imagen'}</span>
    </span>
    <input type="file" accept="image/*" class="solo-lector" onchange={(e) => { const f = e.currentTarget.files?.[0]; if (f) subir(f); e.currentTarget.value = ''; }} />
  </label>
  <div class="elegir-imagen__botones">
    <button type="button" class="boton boton--pequeno" onclick={() => (verEnlace = !verEnlace)}><Link size={15} /> Enlace</button>
    {#if nombre && tipo !== 'fondos'}
      <a class="boton boton--pequeno boton--fantasma" href={busqueda} target="_blank" rel="noreferrer" title="Busca la portada en Google Imágenes; luego cópiala y pégala aquí">
        <Search size={15} /> Google
      </a>
    {/if}
    {#if ruta}
      <button type="button" class="boton boton--pequeno boton--fantasma boton--peligro" onclick={() => { ruta = null; alCambiar?.(null, null); }}>
        <X size={15} /> Quitar
      </button>
    {/if}
  </div>
  {#if verEnlace}
    <form class="fila" style="--hueco: 8px; flex-wrap: nowrap" transition:slide={{ duration: dur(200) }}
      onsubmit={(e) => { e.preventDefault(); if (enlace.trim()) subir(enlace.trim()); }}>
      <input class="entrada" type="url" placeholder="https://…" bind:value={enlace} aria-label="Enlace de la imagen" />
      <button class="boton boton--acento" class:cargando={subiendo} type="submit">Usar</button>
    </form>
    <p class="texto-tenue pequeno">En Google Imágenes: clic derecho sobre la imagen → «Copiar dirección de imagen». O copia la imagen y pégala con Ctrl+V.</p>
  {/if}
</div>
