<!--
  Barra de arriba: el nombre de la app (abre Personalizar), las páginas en el centro
  (con un fondo que se desliza hasta la página activa) y, a la derecha, buscar y añadir.
-->
<script lang="ts">
  import { ChevronDown, Plus, Search } from '@lucide/svelte';
  import Logo from './Logo.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { rutas } from '../lib/rutas.svelte';
  import { ui } from '../lib/ui.svelte';
  import { ENLACES } from '../lib/navegacion';
  import { nuevoJuego } from '../lib/acciones';

  let nav: HTMLElement | undefined = $state();
  let indicador = $state({ left: 0, width: 0, visible: false });
  let primeraVez = $state(true);
  const mac = /Mac|iPhone|iPad/.test(navigator.platform);

  function medir() {
    const activo = nav?.querySelector<HTMLElement>('[aria-current="page"]');
    if (activo) indicador = { left: activo.offsetLeft, width: activo.offsetWidth, visible: true };
    else indicador = { ...indicador, visible: false };
  }

  $effect(() => {
    void rutas.pagina;
    void rutas.noEncontrada;
    requestAnimationFrame(() => {
      medir();
      requestAnimationFrame(() => (primeraVez = false));
    });
  });

  function ir(evento: MouseEvent, pagina: (typeof ENLACES)[number]['pagina']) {
    if (evento.ctrlKey || evento.metaKey || evento.shiftKey) return;   // abrir en otra pestaña
    evento.preventDefault();
    ui.navegar(pagina);
  }
</script>

<svelte:window onresize={medir} />

<header class="barra-superior">
  <button class="marca" onclick={() => ui.abrir('personalizar')} aria-haspopup="dialog" aria-expanded={ui.abierta('personalizar')}
    title="Personalizar Playlog">
    <Logo />
    <span class="marca__nombre">{almacen.app.nombre}</span>
    <ChevronDown size={16} class="marca__flecha" />
  </button>

  <nav class="nav-principal" bind:this={nav} aria-label="Secciones">
    <span class="nav-principal__indicador" style:left="{indicador.left}px" style:width="{indicador.width}px"
      style:opacity={indicador.visible ? 1 : 0} style:transition={primeraVez ? 'none' : undefined}></span>
    {#each ENLACES as enlace (enlace.pagina)}
      <a href={rutas.enlace(enlace.pagina)} class="nav-principal__enlace" onclick={(e) => ir(e, enlace.pagina)}
        aria-current={rutas.pagina === enlace.pagina && !rutas.noEncontrada ? 'page' : undefined} title={enlace.texto}>
        <enlace.icono size={18} />
        <span>{enlace.texto}</span>
      </a>
    {/each}
  </nav>

  <div class="barra-superior__acciones">
    <button class="boton-buscar solo-escritorio" onclick={() => ui.abrir('paleta')} aria-label="Buscar o ir a…">
      <Search size={16} />
      <span>Buscar…</span>
      <kbd>{mac ? '⌘' : 'Ctrl'} K</kbd>
    </button>
    <button class="boton boton--fantasma boton--icono solo-movil" onclick={() => ui.abrir('paleta')} aria-label="Buscar">
      <Search size={20} />
    </button>
    <button class="boton boton--primario solo-escritorio" onclick={() => nuevoJuego()}>
      <Plus size={18} strokeWidth={2.5} /> Añadir juego
    </button>
  </div>
</header>
