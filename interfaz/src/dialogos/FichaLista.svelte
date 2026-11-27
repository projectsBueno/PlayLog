<!-- Ficha de una lista: sus juegos (ordénalos arrastrando), añadir y quitar, editar y borrar. -->
<script lang="ts">
  import { Library, ListVideo, Pencil, Plus, Trash, X } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Marcador from '../componentes/Marcador.svelte';
  import ListaOrdenable from '../componentes/ListaOrdenable.svelte';
  import SelectorJuegos from '../componentes/SelectorJuegos.svelte';
  import ChipEstado from '../componentes/ChipEstado.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { media, plural } from '../lib/formato';

  let { idModal, id }: { idModal: number; id: number } = $props();
  const lista = $derived(almacen.listas.find((l) => l.id === id));
  const juegos = $derived(lista ? almacen.juegosDeLista(lista) : []);
  let nuevos = $state<number[]>([]);
  let anadiendo = $state(false);

  async function anadir() {
    if (!nuevos.length) return;
    anadiendo = true;
    try {
      await almacen.anadirALista(id, nuevos);
      ui.avisar(`${plural(nuevos.length, 'juego añadido', 'juegos añadidos')}`);
      nuevos = [];
    } catch (error) {
      ui.error(error);
    } finally {
      anadiendo = false;
    }
  }

  async function quitar(juegoId: number, nombre: string) {
    try {
      await almacen.quitarDeLista(id, juegoId);
      ui.avisar(`«${nombre}» quitado de la lista`, { accion: { texto: 'Deshacer', hacer: () => almacen.anadirALista(id, [juegoId]) } });
    } catch (error) {
      ui.error(error);
    }
  }

  async function borrar() {
    if (!lista) return;
    const ok = await ui.confirmar({ titulo: `¿Eliminar la lista «${lista.nombre}»?`, texto: 'Sus juegos seguirán en tu biblioteca.', boton: 'Eliminar lista', peligro: true });
    if (!ok) return;
    try {
      await almacen.eliminarLista(id);
      await ui.cerrar(idModal);
      ui.avisar(`Lista «${lista.nombre}» eliminada`, { icono: 'trash' });
    } catch (error) {
      ui.error(error);
    }
  }
</script>

<Modal {idModal} titulo={lista?.nombre ?? 'Lista'} ancho="media">
  {#if !lista}
    <p class="texto-suave">Esta lista ya no existe.</p>
  {:else}
    <div class="pila" style="--hueco: 18px">
      {#if lista.descripcion}<p class="texto-suave" style="margin-top: -8px">{lista.descripcion}</p>{/if}
      <Marcador cifras={[
        { valor: juegos.length, rotulo: 'juegos' },
        { valor: juegos.filter((j) => j.estado === 'completado').length, rotulo: 'completados' },
        { valor: media(juegos), rotulo: 'nota media', decimales: 1, destacada: true },
      ]} />
      <div class="panel panel--suave">
        <span class="campo__etiqueta" style="margin-bottom: 8px">Añadir juegos de tu biblioteca</span>
        <SelectorJuegos bind:elegidos={nuevos} excluir={lista.juegos_ids} />
        {#if nuevos.length}
          <button class="boton boton--acento" class:cargando={anadiendo} style="margin-top: 10px" onclick={anadir}>
            <Plus size={17} /> Añadir {plural(nuevos.length, 'juego', 'juegos')}
          </button>
        {/if}
      </div>
      {#if juegos.length}
        <p class="texto-tenue pequeno">Arrastra por ⋮⋮ para cambiar el orden.</p>
        <ListaOrdenable {juegos} tipo="lista-{id}" alOrdenar={(ids) => almacen.ordenarLista(id, ids).catch((e) => ui.error(e))}>
          {#snippet extra(juego)}<ChipEstado estado={juego.estado} />{/snippet}
          {#snippet acciones(juego)}
            <button class="boton boton--fantasma boton--icono boton--pequeno" title="Quitar de la lista" aria-label="Quitar {juego.nombre} de la lista"
              onclick={() => quitar(juego.id, juego.nombre)}><X size={16} /></button>
          {/snippet}
        </ListaOrdenable>
      {:else}
        <Vacio compacto icono={ListVideo} titulo="Lista vacía" texto="Busca arriba los juegos que quieres guardar en ella." />
      {/if}
    </div>
  {/if}
  {#snippet pie()}
    <button class="boton boton--fantasma boton--peligro" onclick={borrar} style="margin-right:auto"><Trash size={16} /> Eliminar</button>
    <button class="boton" onclick={() => ui.navegar('biblioteca', { lista: String(id) })}><Library size={16} /> Ver en Biblioteca</button>
    <button class="boton boton--primario" onclick={() => ui.abrir('formulario-lista', { id })}><Pencil size={16} /> Editar</button>
  {/snippet}
</Modal>
