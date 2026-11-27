<!-- Ficha de una saga: sus juegos en orden de lanzamiento, progreso y cuál te toca. -->
<script lang="ts">
  import { Library, Pencil, Play, Trash } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Marcador from '../componentes/Marcador.svelte';
  import FilaJuego from '../componentes/FilaJuego.svelte';
  import ChipEstado from '../componentes/ChipEstado.svelte';
  import Portada from '../componentes/Portada.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { empezar } from '../lib/acciones';
  import { media, numero, urlImagen } from '../lib/formato';

  let { idModal, id }: { idModal: number; id: number } = $props();
  const saga = $derived(almacen.sagas.find((s) => s.id === id));
  const juegos = $derived(saga ? almacen.juegosDeSaga(saga) : []);
  const completados = $derived(juegos.filter((j) => j.estado === 'completado').length);
  const siguiente = $derived(almacen.siguienteDeSaga(juegos));
  const imagen = $derived(saga ? urlImagen(saga.foto, 720) : null);

  async function borrar() {
    if (!saga) return;
    const ok = await ui.confirmar({ titulo: `¿Eliminar la saga «${saga.nombre}»?`, texto: 'Sus juegos seguirán en tu biblioteca.', boton: 'Eliminar saga', peligro: true });
    if (!ok) return;
    try {
      await almacen.eliminarSaga(id);
      await ui.cerrar(idModal);
      ui.avisar(`Saga «${saga.nombre}» eliminada`, { icono: 'trash' });
    } catch (error) {
      ui.error(error);
    }
  }
</script>

<Modal {idModal} titulo={saga?.nombre ?? 'Saga'} ancho="media" clase="modal--saga">
  {#if !saga}
    <p class="texto-suave">Esta saga ya no existe.</p>
  {:else}
    <div class="pila" style="--hueco: 18px">
      <div class="saga-cabecera" style:--color-juego={saga.color ?? juegos[0]?.color ?? null}>
        {#if imagen}
          <img src={imagen} alt="" class="saga-cabecera__imagen" />
        {:else}
          <div class="saga-cabecera__portadas">
            {#each juegos.slice(0, 7) as juego (juego.id)}<div class="saga-cabecera__carta"><Portada {juego} ancho={160} /></div>{/each}
          </div>
        {/if}
      </div>
      <Marcador cifras={[
        { valor: juegos.length, rotulo: 'juegos' },
        { valor: completados, rotulo: 'completados' },
        { valor: juegos.length - completados, rotulo: 'por completar' },
        { valor: media(juegos), rotulo: 'nota media', decimales: 1, destacada: true },
      ]} />
      {#if juegos.length}
        <div class="progreso"><i style:--valor="{(100 * completados) / juegos.length}%"></i></div>
        <p class="texto-tenue pequeno">Ordenados por año de lanzamiento.</p>
        <div class="filas">
          {#each juegos as juego, i (juego.id)}
            <FilaJuego {juego} posicion={i + 1} meta={[juego.anio, juego.plataforma].filter(Boolean).join(' · ') || 'Sin año'}>
              {#snippet extra()}
                <ChipEstado estado={juego.estado} />
                {#if juego.valoracion !== null}<span>{numero(juego.valoracion)}</span>{/if}
              {/snippet}
              {#snippet acciones()}
                {#if siguiente?.id === juego.id && juego.estado === 'pendiente'}
                  <button class="boton boton--acento boton--pequeno" onclick={() => empezar(juego.id)} title="Es el siguiente de la saga">
                    <Play size={15} /> Empezar
                  </button>
                {/if}
              {/snippet}
            </FilaJuego>
          {/each}
        </div>
      {:else}
        <Vacio compacto icono={Library} titulo="Esta saga está vacía" texto="Pulsa «Editar» para elegir los juegos que la forman." />
      {/if}
    </div>
  {/if}
  {#snippet pie()}
    <button class="boton boton--fantasma boton--peligro" onclick={borrar} style="margin-right:auto"><Trash size={16} /> Eliminar</button>
    <button class="boton" onclick={() => ui.navegar('biblioteca', { saga: String(id) })}><Library size={16} /> Ver en Biblioteca</button>
    <button class="boton boton--primario" onclick={() => ui.abrir('formulario-saga', { id })}><Pencil size={16} /> Editar</button>
  {/snippet}
</Modal>
