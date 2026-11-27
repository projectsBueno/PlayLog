<!-- Barra de abajo (solo en el móvil): las secciones al alcance del pulgar. -->
<script lang="ts">
  import { Ellipsis, Plus } from '@lucide/svelte';
  import { rutas } from '../lib/rutas.svelte';
  import { ui } from '../lib/ui.svelte';
  import { ENLACES } from '../lib/navegacion';
  import { nuevoJuego } from '../lib/acciones';

  const principales = ENLACES.slice(0, 4);
  const enMas = $derived(rutas.pagina === 'estadisticas' || rutas.pagina === 'datos');

  // El botón "+" se esconde al bajar por la página (para no tapar lo que lees) y vuelve al subir
  let oculto = $state(false);
  let ultimaY = 0;
  function alDesplazar() {
    const y = window.scrollY;
    if (Math.abs(y - ultimaY) < 6) return;      // ignorar movimientos mínimos
    oculto = y > ultimaY && y > 120;
    ultimaY = y;
  }
</script>

<svelte:window onscroll={alDesplazar} />

<nav class="barra-inferior" aria-label="Secciones">
  {#each principales as enlace (enlace.pagina)}
    <a href={rutas.enlace(enlace.pagina)} class="barra-inferior__enlace" aria-current={rutas.pagina === enlace.pagina ? 'page' : undefined}
      onclick={(e) => { e.preventDefault(); ui.navegar(enlace.pagina); }}>
      <span class="barra-inferior__icono"><enlace.icono size={21} /></span>
      {enlace.texto}
    </a>
  {/each}
  <button class="barra-inferior__enlace" aria-current={enMas ? 'page' : undefined} onclick={() => ui.abrir('mas')}>
    <span class="barra-inferior__icono"><Ellipsis size={21} /></span>
    Más
  </button>
</nav>

<button class="boton-flotante" class:boton-flotante--oculto={oculto} aria-label="Añadir juego" onclick={() => nuevoJuego()}>
  <Plus size={26} strokeWidth={2.5} />
</button>
