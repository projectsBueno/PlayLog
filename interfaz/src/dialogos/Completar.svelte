<!-- "¡Terminado!": ponle nota y cuenta qué te ha parecido. Al guardar, confeti. -->
<script lang="ts">
  import { untrack } from 'svelte';
  import { slide } from 'svelte/transition';
  import { Trophy } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Portada from '../componentes/Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import { completar } from '../lib/acciones';
  import { numero } from '../lib/formato';

  let { idModal, id }: { idModal: number; id: number } = $props();
  const juego = untrack(() => almacen.porId.get(id));   // el juego de esta ventana (se lee una vez)
  let conNota = $state(true);
  let nota = $state(juego?.valoracion ?? 7.5);
  let opinion = $state(juego?.descripcion ?? '');
  let guardando = $state(false);
  let boton: HTMLButtonElement | undefined = $state();

  const frase = $derived(nota >= 9.5 ? 'Obra maestra' : nota >= 8.5 ? 'Imprescindible' : nota >= 7.5 ? 'Muy bueno'
    : nota >= 6 ? 'Está bien' : nota >= 4 ? 'Regulero' : 'Para olvidar');

  async function guardar() {
    guardando = true;
    const r = boton?.getBoundingClientRect();
    try {
      await ui.cerrar(idModal);
      await completar(id, conNota ? Number(nota) : null, opinion.trim() || null, r ? { x: r.left + r.width / 2, y: r.top } : undefined);
    } catch (error) {
      ui.error(error);
    } finally {
      guardando = false;
    }
  }
</script>

<Modal {idModal} titulo="¡Juego terminado!" ancho="normal">
  {#if juego}
    <div class="completar">
      <div class="completar__juego">
        <div style="width: 74px"><Portada {juego} ancho={160} /></div>
        <div>
          <b class="completar__nombre">{juego.nombre}</b>
          <p class="texto-suave pequeno">{[juego.plataforma, juego.anio].filter(Boolean).join(' · ')}</p>
        </div>
      </div>

      <div class="campo">
        <div class="fila fila--entre">
          <span class="campo__etiqueta">Tu valoración</span>
          <label class="interruptor" style="min-height:0">
            <input type="checkbox" bind:checked={conNota} />
            <span class="interruptor__pista" aria-hidden="true"></span>
            <span class="interruptor__texto pequeno">{conNota ? 'Con nota' : 'Prefiero no puntuarlo'}</span>
          </label>
        </div>
        {#if conNota}
          <div class="completar__nota" transition:slide={{ duration: dur(220) }}>
            <span class="completar__numero">{numero(nota)}</span>
            <span class="completar__frase">{frase}</span>
            <input type="range" min="0" max="10" step="0.5" bind:value={nota} style:--relleno="{nota * 10}%" aria-label="Valoración" />
            <div class="completar__marcas" aria-hidden="true">{#each [0, 2, 4, 6, 8, 10] as m}<span>{m}</span>{/each}</div>
          </div>
        {/if}
      </div>

      <label class="campo">
        <span class="campo__etiqueta">¿Qué te ha parecido?</span>
        <textarea class="entrada" rows="3" bind:value={opinion} placeholder="Lo mejor, lo peor, si lo recomendarías…"></textarea>
      </label>
    </div>
  {/if}
  {#snippet pie()}
    <button class="boton boton--fantasma" onclick={() => ui.cerrar(idModal)}>Ahora no</button>
    <button bind:this={boton} class="boton boton--primario boton--grande" class:cargando={guardando} onclick={guardar}>
      <Trophy size={19} /> ¡Completado!
    </button>
  {/snippet}
</Modal>
