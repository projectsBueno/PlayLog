<!--
  Paleta de comandos (Ctrl+K o ⌘K): escribe para buscar un juego, ir a una página o hacer algo
  ("añadir", "tema claro", "elegir por mí"...). Flechas para moverte y Enter para elegir.
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import type { Component } from 'svelte';
  import { CornerDownLeft, Dices, Keyboard, Moon, Palette, Plus, Search, Smartphone, Sun } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Portada from '../componentes/Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { ENLACES } from '../lib/navegacion';
  import { abrirFicha, cambiarAspecto, nuevoJuego, sortear } from '../lib/acciones';
  import { normalizar } from '../lib/formato';
  import type { Juego } from '../tipos';

  let { idModal }: { idModal: number } = $props();

  interface Opcion {
    clave: string;
    grupo: string;
    texto: string;
    detalle?: string;
    icono?: Component<any>;
    juego?: Juego;
    hacer: () => void;
  }

  let texto = $state('');
  let activo = $state(0);
  let entrada: HTMLInputElement | undefined = $state();
  let lista: HTMLElement | undefined = $state();

  async function ejecutar(accion: () => void) {
    await ui.cerrar(idModal);
    accion();
  }

  const acciones = $derived<Opcion[]>([
    { clave: 'nuevo', grupo: 'Acciones', texto: 'Añadir un juego', icono: Plus, hacer: () => nuevoJuego() },
    { clave: 'sorteo', grupo: 'Acciones', texto: 'Elegir por mí qué jugar', icono: Dices, hacer: sortear },
    { clave: 'tema', grupo: 'Acciones', texto: document.documentElement.dataset.tema === 'claro' ? 'Cambiar a tema oscuro' : 'Cambiar a tema claro',
      icono: document.documentElement.dataset.tema === 'claro' ? Moon : Sun,
      hacer: () => cambiarAspecto({ tema: document.documentElement.dataset.tema === 'claro' ? 'oscuro' : 'claro' }) },
    { clave: 'personalizar', grupo: 'Acciones', texto: 'Personalizar (estilo, colores, fondo…)', icono: Palette, hacer: () => ui.abrir('personalizar') },
    { clave: 'movil', grupo: 'Acciones', texto: 'Conectar el móvil', icono: Smartphone, hacer: () => ui.abrir('conectar') },
    { clave: 'atajos', grupo: 'Acciones', texto: 'Atajos de teclado', icono: Keyboard, hacer: () => ui.abrir('atajos') },
    ...Object.entries(almacen.catalogo.estilos).map(([clave, e]) => ({
      clave: `estilo-${clave}`, grupo: 'Estilos', texto: `Estilo ${e.nombre}`, icono: Palette, hacer: () => cambiarAspecto({ estilo: clave }),
    })),
  ]);

  const opciones = $derived.by((): Opcion[] => {
    const t = normalizar(texto);
    const paginas: Opcion[] = ENLACES.map((e) => ({ clave: `ir-${e.pagina}`, grupo: 'Ir a', texto: e.texto, icono: e.icono, detalle: `G ${e.atajo.toUpperCase()}`,
      hacer: () => ui.navegar(e.pagina) }));
    if (!t) return [...paginas, ...acciones.filter((a) => a.grupo === 'Acciones')];
    const juegos = almacen.juegos
      .map((j) => ({ j, n: normalizar(j.nombre) }))
      .filter(({ j, n }) => n.includes(t) || normalizar(j.compania).includes(t))
      .sort((a, b) => Number(!a.n.startsWith(t)) - Number(!b.n.startsWith(t)) || a.j.nombre.localeCompare(b.j.nombre))
      .slice(0, 8)
      .map(({ j }) => ({ clave: `juego-${j.id}`, grupo: 'Juegos', texto: j.nombre, juego: j,
        detalle: [almacen.estado(j.estado).nombre, j.plataforma].filter(Boolean).join(' · '), hacer: () => abrirFicha(j.id) }));
    const resto = [...paginas, ...acciones].filter((o) => normalizar(o.texto).includes(t));
    return [...juegos, ...resto];
  });

  $effect(() => {
    void texto;
    activo = 0;
  });

  function teclado(evento: KeyboardEvent) {
    if (evento.key === 'ArrowDown') { evento.preventDefault(); activo = (activo + 1) % Math.max(1, opciones.length); }
    else if (evento.key === 'ArrowUp') { evento.preventDefault(); activo = (activo - 1 + opciones.length) % Math.max(1, opciones.length); }
    else if (evento.key === 'Enter' && opciones[activo]) { evento.preventDefault(); ejecutar(opciones[activo].hacer); }
  }

  $effect(() => {
    void activo;
    lista?.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: 'nearest' });
  });

  onMount(() => entrada?.focus());
</script>

<Modal {idModal} ancho="normal" etiqueta="Buscar o ir a…" clase="modal--paleta">
  {#snippet cabecera()}
    <div class="paleta__cabecera">
      <Search size={20} />
      <input bind:this={entrada} class="paleta__entrada" placeholder="Busca un juego, una página o una acción…" bind:value={texto}
        onkeydown={teclado} aria-label="Buscar" aria-controls="paleta-resultados" role="combobox" aria-expanded="true" autocomplete="off" />
      <kbd>Esc</kbd>
    </div>
  {/snippet}
  <div class="paleta__resultados" id="paleta-resultados" role="listbox" bind:this={lista}>
    {#each opciones as opcion, i (opcion.clave)}
      {#if i === 0 || opciones[i - 1].grupo !== opcion.grupo}<div class="paleta__grupo">{opcion.grupo}</div>{/if}
      <button class="paleta__opcion" role="option" aria-selected={i === activo} onmouseenter={() => (activo = i)} onclick={() => ejecutar(opcion.hacer)}>
        {#if opcion.juego}
          <span class="paleta__mini"><Portada juego={opcion.juego} ancho={160} /></span>
        {:else if opcion.icono}
          <span class="paleta__icono"><opcion.icono size={18} /></span>
        {/if}
        <span class="paleta__texto">{opcion.texto}</span>
        {#if opcion.detalle}<small class="paleta__detalle">{opcion.detalle}</small>{/if}
        {#if i === activo}<CornerDownLeft size={15} class="paleta__enter" />{/if}
      </button>
    {:else}
      <p class="texto-suave" style="padding: 18px">Nada coincide con «{texto}».</p>
    {/each}
  </div>
</Modal>
