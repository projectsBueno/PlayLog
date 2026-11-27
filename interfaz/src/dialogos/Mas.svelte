<!-- Menú "Más" del móvil: las secciones que no caben en la barra de abajo. -->
<script lang="ts">
  import { ChartColumn, ChevronRight, Database, Palette, Search, Smartphone } from '@lucide/svelte';
  import type { Component } from 'svelte';
  import Modal from '../componentes/Modal.svelte';
  import Logo from '../componentes/Logo.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';

  let { idModal }: { idModal: number } = $props();

  async function luego(accion: () => void) {
    await ui.cerrar(idModal);
    accion();
  }
  const opciones: { texto: string; detalle: string; icono: Component<any>; hacer: () => void }[] = [
    { texto: 'Estadísticas', detalle: 'Tus cifras y tu historial', icono: ChartColumn, hacer: () => ui.navegar('estadisticas') },
    { texto: 'Datos', detalle: 'Copias, importar, papelera…', icono: Database, hacer: () => ui.navegar('datos') },
    { texto: 'Personalizar', detalle: 'Estilo, tema, fondo, Inicio', icono: Palette, hacer: () => ui.abrir('personalizar') },
    { texto: 'Buscar', detalle: 'Juegos, páginas y acciones', icono: Search, hacer: () => ui.abrir('paleta') },
    { texto: 'Conectar otro aparato', detalle: 'Código QR e instalar la app', icono: Smartphone, hacer: () => ui.abrir('conectar') },
  ];
</script>

<Modal {idModal} ancho="estrecha" etiqueta="Más">
  {#snippet cabecera()}
    <div class="mas__cabecera"><Logo clase="mas__logo" /><b>{almacen.app.nombre}</b><small>{almacen.app.version}</small></div>
  {/snippet}
  <div class="pila" style="--hueco: 4px">
    {#each opciones as o (o.texto)}
      <button class="opcion-mas" onclick={() => luego(o.hacer)}>
        <span class="opcion-mas__icono"><o.icono size={20} /></span>
        <span class="crece"><b>{o.texto}</b><small>{o.detalle}</small></span>
        <ChevronRight size={18} />
      </button>
    {/each}
  </div>
</Modal>
