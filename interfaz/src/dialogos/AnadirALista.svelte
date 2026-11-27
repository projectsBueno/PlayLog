<!-- Añadir uno o varios juegos a tus listas (o crear una lista nueva al vuelo). -->
<script lang="ts">
  import { Check, ListPlus, Plus } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { plural } from '../lib/formato';

  let { idModal, ids }: { idModal: number; ids: number[] } = $props();
  let nueva = $state('');
  let ocupado = $state<number | 'nueva' | null>(null);

  const titulo = $derived(ids.length === 1 ? `Añadir «${almacen.porId.get(ids[0])?.nombre ?? ''}» a…` : `Añadir ${plural(ids.length, 'juego', 'juegos')} a…`);

  function estaEn(idLista: number) {
    const lista = almacen.listas.find((l) => l.id === idLista);
    return !!lista && ids.every((id) => lista.juegos_ids.includes(id));
  }

  async function alternar(idLista: number, nombre: string) {
    ocupado = idLista;
    try {
      if (estaEn(idLista) && ids.length === 1) {
        await almacen.quitarDeLista(idLista, ids[0]);
        ui.avisar(`Quitado de «${nombre}»`);
      } else {
        await almacen.anadirALista(idLista, ids);
        ui.avisar(`${ids.length === 1 ? 'Añadido' : plural(ids.length, 'juego añadido', 'juegos añadidos')} a «${nombre}»`, { icono: 'list-plus' });
      }
    } catch (error) {
      ui.error(error);
    } finally {
      ocupado = null;
    }
  }

  async function crear(evento: Event) {
    evento.preventDefault();
    if (!nueva.trim()) return;
    ocupado = 'nueva';
    try {
      const lista = await almacen.crearLista(nueva.trim(), null, ids);
      ui.avisar(`Lista «${lista.nombre}» creada`, { icono: 'list-plus' });
      nueva = '';
    } catch (error) {
      ui.error(error);
    } finally {
      ocupado = null;
    }
  }
</script>

<Modal {idModal} {titulo} ancho="estrecha">
  <div class="pila" style="--hueco: 6px">
    {#each almacen.listas as lista (lista.id)}
      {@const dentro = estaEn(lista.id)}
      <button class="opcion-lista" class:opcion-lista--dentro={dentro} aria-pressed={dentro} disabled={ocupado !== null}
        onclick={() => alternar(lista.id, lista.nombre)}>
        <span class="opcion-lista__casilla">{#if dentro}<Check size={15} strokeWidth={3} />{/if}</span>
        <span class="crece cortar">{lista.nombre}</span>
        <small class="texto-tenue">{lista.juegos_ids.length}</small>
      </button>
    {:else}
      <p class="texto-suave">Aún no tienes listas. Crea la primera aquí abajo.</p>
    {/each}
  </div>
  <form class="fila" style="--hueco: 8px; flex-wrap: nowrap; margin-top: 16px" onsubmit={crear}>
    <input class="entrada" placeholder="Nueva lista: Platinos, Para jugar en pareja…" bind:value={nueva} maxlength="80" />
    <button class="boton boton--acento" class:cargando={ocupado === 'nueva'} type="submit" disabled={!nueva.trim()}><Plus size={17} /> Crear</button>
  </form>
  {#snippet pie()}
    <button class="boton boton--primario" onclick={() => ui.cerrar(idModal)}><ListPlus size={17} /> Hecho</button>
  {/snippet}
</Modal>
