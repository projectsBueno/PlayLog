<script lang="ts">
  import { untrack } from 'svelte';
  import { Save } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import SelectorJuegos from '../componentes/SelectorJuegos.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';

  let { idModal, id }: { idModal: number; id?: number } = $props();
  const existente = untrack(() => (id ? almacen.listas.find((l) => l.id === id) : undefined));

  let nombre = $state(existente?.nombre ?? '');
  let descripcion = $state(existente?.descripcion ?? '');
  let juegos = $state<number[]>([]);
  let guardando = $state(false);
  let error = $state('');

  async function guardar(evento: Event) {
    evento.preventDefault();
    if (!nombre.trim()) {
      error = 'Ponle un nombre a la lista.';
      return;
    }
    guardando = true;
    try {
      if (id) {
        await almacen.editarLista(id, nombre.trim(), descripcion.trim() || null);
        await ui.cerrar(idModal);
        ui.avisar('Lista guardada');
      } else {
        const lista = await almacen.crearLista(nombre.trim(), descripcion.trim() || null, juegos);
        await ui.cerrar(idModal);
        ui.avisar(`Lista «${lista.nombre}» creada`, { icono: 'list-plus' });
        ui.abrir('lista', { id: lista.id });
      }
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      guardando = false;
    }
  }
</script>

<Modal {idModal} titulo={id ? 'Editar lista' : 'Crear lista'} ancho="normal">
  <form class="pila" style="--hueco: 16px" id="formulario-lista-{idModal}" onsubmit={guardar}>
    <label class="campo">
      <span class="campo__etiqueta">Nombre *</span>
      <input class="entrada entrada--grande" bind:value={nombre} maxlength="80" placeholder="Ej.: Platinos" required />
    </label>
    <label class="campo">
      <span class="campo__etiqueta">Descripción</span>
      <textarea class="entrada" rows="2" bind:value={descripcion} maxlength="300" placeholder="Ej.: Juegos que he platinado"></textarea>
    </label>
    {#if !id}
      <div class="campo">
        <span class="campo__etiqueta">Juegos</span>
        <SelectorJuegos bind:elegidos={juegos} />
        <span class="campo__ayuda">También podrás añadir o quitar juegos después.</span>
      </div>
    {/if}
    {#if error}<p class="campo__error temblar">{error}</p>{/if}
  </form>
  {#snippet pie()}
    <button class="boton boton--fantasma" onclick={() => ui.cerrar(idModal)}>Cancelar</button>
    <button class="boton boton--primario" class:cargando={guardando} type="submit" form="formulario-lista-{idModal}"><Save size={17} /> {id ? 'Guardar' : 'Crear lista'}</button>
  {/snippet}
</Modal>
