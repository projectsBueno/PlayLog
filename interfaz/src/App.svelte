<!--
  La aplicación entera: barra de arriba, la página actual, barra de abajo (móvil),
  ventanas, menú contextual y avisos.
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import { RefreshCw, Ghost, WifiOff } from '@lucide/svelte';
  import BarraSuperior from './componentes/BarraSuperior.svelte';
  import BarraInferior from './componentes/BarraInferior.svelte';
  import Modales from './componentes/Modales.svelte';
  import MenuContextual from './componentes/MenuContextual.svelte';
  import Avisos from './componentes/Avisos.svelte';
  import Vacio from './componentes/Vacio.svelte';
  import Inicio from './paginas/Inicio.svelte';
  import Biblioteca from './paginas/Biblioteca.svelte';
  import Sagas from './paginas/Sagas.svelte';
  import Listas from './paginas/Listas.svelte';
  import Estadisticas from './paginas/Estadisticas.svelte';
  import Datos from './paginas/Datos.svelte';
  import Acceso from './paginas/Acceso.svelte';
  import { almacen } from './lib/estado.svelte';
  import { rutas, PAGINAS, type Pagina } from './lib/rutas.svelte';
  import { ui } from './lib/ui.svelte';
  import { aplicarAspecto } from './lib/aspecto';
  import { alPulsarTecla } from './lib/atajos';
  import { urlImagen } from './lib/formato';
  import { nuevoJuego, sortear } from './lib/acciones';

  // Cada vez que cambian tus ajustes, se aplican a la página (colores, estilo, animaciones...)
  $effect(() => {
    aplicarAspecto(almacen.ajustes);
  });

  // Con una ventana abierta, la página de detrás no se desplaza
  $effect(() => {
    document.documentElement.style.overflow = ui.modales.length ? 'hidden' : '';
  });

  const fondo = $derived(almacen.ajustes.fondo_imagen ? urlImagen(almacen.ajustes.fondo_imagen) : null);

  onMount(() => {
    // El tema "automático" y "reducir movimiento" pueden cambiar mientras la app está abierta
    const claro = matchMedia('(prefers-color-scheme: light)');
    const movimiento = matchMedia('(prefers-reduced-motion: reduce)');
    const reaplicar = () => aplicarAspecto(almacen.ajustes);
    claro.addEventListener('change', reaplicar);
    movimiento.addEventListener('change', reaplicar);

    (async () => {
      await almacen.cargar();
      // Página con la que se abre la app (Personalizar → Más opciones)
      const inicial = almacen.ajustes.pagina_inicial as Pagina;
      if (location.pathname === '/' && !location.search && inicial !== 'inicio' && (PAGINAS as readonly string[]).includes(inicial)) {
        history.replaceState(history.state, '', rutas.enlace(inicial));
        rutas.sincronizar();
      }
      almacen.iniciarSincronizacion();
      // Accesos directos de la app instalada (mantén pulsado el icono en el móvil): /?accion=nuevo...
      const accion = rutas.consulta.get('accion');
      if (accion) {
        rutas.ponerConsulta({ accion: null });
        if (accion === 'nuevo') nuevoJuego();
        else if (accion === 'sorteo') sortear();
        else if (accion === 'buscar') ui.abrir('paleta');
      }
    })();

    return () => {
      claro.removeEventListener('change', reaplicar);
      movimiento.removeEventListener('change', reaplicar);
    };
  });
</script>

<svelte:window onkeydown={alPulsarTecla} />

{#if almacen.necesitaSesion}
  <Acceso />
{:else}
  {#if fondo}
    <div class="fondo-personal" style:background-image="url('{fondo}')" style:filter={almacen.ajustes.fondo_desenfoque ? `blur(${almacen.ajustes.fondo_desenfoque}px)` : null}
      style:inset={almacen.ajustes.fondo_desenfoque ? `-${almacen.ajustes.fondo_desenfoque * 2}px` : null}
      style:--oscurecer={almacen.ajustes.fondo_oscurecer / 100}></div>
  {/if}
  <div class="app" class:app--con-fondo={!!fondo}>
    <BarraSuperior />
    <main class="contenido" id="contenido">
      {#if almacen.cargando && !almacen.juegos.length && !almacen.errorCarga}
        <div class="cargando" aria-busy="true" aria-label="Cargando tu biblioteca">
          <div class="esqueleto" style="height: 44px; width: 40%"></div>
          <div class="esqueleto" style="height: 220px"></div>
          <div class="rejilla-juegos">{#each Array(8) as _}<div class="esqueleto" style="aspect-ratio: 2/3"></div>{/each}</div>
        </div>
      {:else if almacen.errorCarga}
        <Vacio icono={WifiOff} titulo="No puedo cargar tu biblioteca" texto={almacen.errorCarga}>
          <button class="boton boton--primario" onclick={() => almacen.cargar()}><RefreshCw size={17} /> Reintentar</button>
        </Vacio>
      {:else if rutas.noEncontrada}
        <Vacio icono={Ghost} titulo="Esta página no existe" texto="Puede que el enlace esté mal escrito.">
          <button class="boton boton--primario" onclick={() => ui.navegar('inicio')}>Ir a Inicio</button>
        </Vacio>
      {:else}
        {#key rutas.pagina}
          <div class="pagina pagina--{rutas.pagina}">
            {#if rutas.pagina === 'inicio'}<Inicio />
            {:else if rutas.pagina === 'biblioteca'}<Biblioteca />
            {:else if rutas.pagina === 'sagas'}<Sagas />
            {:else if rutas.pagina === 'listas'}<Listas />
            {:else if rutas.pagina === 'estadisticas'}<Estadisticas />
            {:else if rutas.pagina === 'datos'}<Datos />{/if}
          </div>
        {/key}
      {/if}
    </main>
    <footer class="pie-app">
      <b>{almacen.app.nombre}</b> · versión {almacen.app.version}
    </footer>
    <BarraInferior />
  </div>
  <Modales />
  <MenuContextual />
{/if}
<Avisos />
