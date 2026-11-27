<!--
  Menú contextual de un juego (clic derecho, mantener pulsado o botón "···"):
  cambiar de estado, favorito, añadir a una lista, editar, papelera...
-->
<script lang="ts">
  import { Check, ExternalLink, Heart, ListPlus, Pencil, Play, Trash, Trophy } from '@lucide/svelte';
  import MenuFlotante from './MenuFlotante.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { abrirFicha, alternarFavorito, anadirALista, cambiarEstado, editarJuego, eliminar, empezar, terminar } from '../lib/acciones';

  const menu = $derived(ui.menu);
  const juego = $derived(menu ? almacen.porId.get(menu.juegoId) : undefined);

  function hacer(accion: () => unknown) {
    ui.menu = null;
    accion();
  }
</script>

{#if menu && juego}
  {#key menu}
    <MenuFlotante x={menu.x} y={menu.y} alCerrar={() => (ui.menu = null)} etiqueta="Acciones de {juego.nombre}">
      <div class="menu-flotante__titulo">{juego.nombre}</div>
      <button class="menu-flotante__opcion" role="menuitem" onclick={() => hacer(() => abrirFicha(juego.id))}>
        <ExternalLink size={17} /> Abrir ficha
      </button>
      {#if juego.estado === 'pendiente'}
        <button class="menu-flotante__opcion" role="menuitem" onclick={() => hacer(() => empezar(juego.id))}><Play size={17} /> Empezar a jugar</button>
      {/if}
      {#if juego.estado === 'jugando'}
        <button class="menu-flotante__opcion" role="menuitem" onclick={() => hacer(() => terminar(juego.id))}><Trophy size={17} /> ¡Terminado!</button>
      {/if}
      <div class="menu-flotante__separador"></div>
      <div class="menu-flotante__titulo">Estado</div>
      {#each Object.entries(almacen.catalogo.estados) as [clave, info] (clave)}
        <button class="menu-flotante__opcion" role="menuitemradio" aria-checked={juego.estado === clave}
          onclick={() => hacer(() => cambiarEstado(juego.id, clave))}>
          <span class="punto" style:background={info.color}></span>
          {info.nombre}
          {#if juego.estado === clave}<Check size={16} style="margin-left:auto" />{/if}
        </button>
      {/each}
      <div class="menu-flotante__separador"></div>
      <button class="menu-flotante__opcion" role="menuitem" onclick={() => hacer(() => alternarFavorito(juego.id))}>
        <Heart size={17} fill={juego.favorito ? 'currentColor' : 'none'} /> {juego.favorito ? 'Quitar de favoritos' : 'Marcar como favorito'}
      </button>
      <button class="menu-flotante__opcion" role="menuitem" onclick={() => hacer(() => anadirALista([juego.id]))}><ListPlus size={17} /> Añadir a una lista…</button>
      <button class="menu-flotante__opcion" role="menuitem" onclick={() => hacer(() => editarJuego(juego.id))}><Pencil size={17} /> Editar ficha</button>
      <div class="menu-flotante__separador"></div>
      <button class="menu-flotante__opcion menu-flotante__opcion--peligro" role="menuitem" onclick={() => hacer(() => eliminar(juego.id))}>
        <Trash size={17} /> Enviar a la papelera
      </button>
    </MenuFlotante>
  {/key}
{/if}
