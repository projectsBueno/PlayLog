<script lang="ts">
  import { untrack } from 'svelte';
  import { Save } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import ElegirImagen from '../componentes/ElegirImagen.svelte';
  import SelectorJuegos from '../componentes/SelectorJuegos.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';

  let { idModal, id }: { idModal: number; id?: number } = $props();
  const existente = untrack(() => (id ? almacen.sagas.find((s) => s.id === id) : undefined));

  let nombre = $state(existente?.nombre ?? '');
  let foto = $state<string | null>(existente?.foto ?? null);
  // Los juegos que están en la papelera no salen en el buscador, pero se conservan en la saga
  const ocultos = (existente?.juegos_ids ?? []).filter((i) => !almacen.porId.has(i));
  let juegos = $state<number[]>((existente?.juegos_ids ?? []).filter((i) => almacen.porId.has(i)));
  let guardando = $state(false);
  let error = $state('');

  async function guardar(evento: Event) {
    evento.preventDefault();
    if (!nombre.trim()) {
      error = 'Ponle un nombre a la saga.';
      return;
    }
    guardando = true;
    try {
      const saga = await almacen.guardarSaga({ nombre: nombre.trim(), foto, juegos_ids: [...juegos, ...ocultos] }, id);
      await ui.cerrar(idModal);
      ui.avisar(id ? 'Saga guardada' : `Saga «${saga.nombre}» creada`, { icono: 'check' });
      if (!id) ui.abrir('saga', { id: saga.id });
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      guardando = false;
    }
  }
</script>

<Modal {idModal} titulo={id ? 'Editar saga' : 'Crear saga'} ancho="media">
  <form class="formulario-coleccion" id="formulario-saga-{idModal}" onsubmit={guardar}>
    <div class="formulario-coleccion__imagen">
      <span class="campo__etiqueta">Imagen (opcional)</span>
      <ElegirImagen bind:ruta={foto} tipo="sagas" nombre={nombre} forma="ancha" />
      <p class="texto-tenue pequeno">Si no pones ninguna, se usan las portadas de sus juegos.</p>
    </div>
    <div class="pila" style="--hueco: 16px">
      <label class="campo">
        <span class="campo__etiqueta">Nombre de la saga *</span>
        <input class="entrada entrada--grande" bind:value={nombre} maxlength="120" placeholder="Ej.: The Legend of Zelda" required />
      </label>
      <div class="campo">
        <span class="campo__etiqueta">Juegos que la forman</span>
        <SelectorJuegos bind:elegidos={juegos} />
        <span class="campo__ayuda">Se ordenan solos por año de lanzamiento.</span>
      </div>
      {#if error}<p class="campo__error temblar">{error}</p>{/if}
    </div>
  </form>
  {#snippet pie()}
    <button class="boton boton--fantasma" onclick={() => ui.cerrar(idModal)}>Cancelar</button>
    <button class="boton boton--primario" class:cargando={guardando} type="submit" form="formulario-saga-{idModal}"><Save size={17} /> Guardar saga</button>
  {/snippet}
</Modal>
