<!--
  "Elegir por mí": una tragaperras de portadas que gira y se para en el juego elegido al azar
  entre tus pendientes (puedes limitarlo a unas plataformas o a los 10 primeros de tu cola).
-->
<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { Dices, Play } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Portada from '../componentes/Portada.svelte';
  import Interruptor from '../componentes/Interruptor.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur, preferencias } from '../lib/movimiento.svelte';
  import { lanzarConfeti } from '../lib/confeti';
  import { empezar } from '../lib/acciones';
  import { plural } from '../lib/formato';
  import type { Juego } from '../tipos';

  let { idModal }: { idModal: number } = $props();

  let plataformas = $state<string[]>([]);
  let soloPrimeros = $state(false);
  const disponibles = $derived([...new Set(almacen.cola.map((j) => j.plataforma).filter((p): p is string => !!p))].sort());
  const candidatos = $derived.by(() => {
    const lista = almacen.cola.filter((j) => !plataformas.length || plataformas.includes(j.plataforma ?? ''));
    return soloPrimeros ? lista.slice(0, 10) : lista;
  });

  const ANCHO = 112;   // ancho de cada portada del carrete + hueco
  const PARADA = 26;   // posición del ganador dentro del carrete
  let carrete = $state<Juego[]>([]);
  let elegido = $state<Juego | null>(null);
  let desplazamiento = $state(0);
  let girando = $state(false);
  let visor: HTMLElement | undefined = $state();

  async function girar() {
    if (!candidatos.length) return;
    elegido = null;
    const ganador = candidatos[Math.floor(Math.random() * candidatos.length)];
    const azar = () => candidatos[Math.floor(Math.random() * candidatos.length)];
    carrete = [...Array.from({ length: PARADA }, azar), ganador, ...Array.from({ length: 4 }, azar)];
    desplazamiento = 0;
    girando = true;
    await tick();
    const centro = (visor?.clientWidth ?? 600) / 2 - (ANCHO - 12) / 2;
    const final = -(PARADA * ANCHO) + centro + (Math.random() - 0.5) * 30;
    if (!preferencias.movimiento) {
      desplazamiento = -(PARADA * ANCHO) + centro;
      terminarGiro(ganador);
      return;
    }
    requestAnimationFrame(() => requestAnimationFrame(() => (desplazamiento = final)));
    setTimeout(() => {
      desplazamiento = -(PARADA * ANCHO) + centro;   // se recoloca justo en el centro
      terminarGiro(ganador);
    }, 2900);
  }

  function terminarGiro(ganador: Juego) {
    girando = false;
    elegido = ganador;
    const r = visor?.getBoundingClientRect();
    if (r) lanzarConfeti({ x: r.left + r.width / 2, y: r.top + r.height / 2 }, undefined, 60);
  }

  async function aJugar() {
    if (!elegido) return;
    const id = elegido.id;
    await ui.cerrar(idModal);
    empezar(id);
  }

  onMount(girar);
  const posicion = $derived(elegido ? almacen.cola.findIndex((j) => j.id === elegido!.id) + 1 : 0);
</script>

<Modal {idModal} titulo="¿A qué juego ahora?" ancho="media">
  {#if !almacen.cola.length}
    <p class="texto-suave">Añade juegos a tu lista de pendientes y aquí te ayudaré a elegir.</p>
  {:else}
    <div class="sorteo">
      <div class="sorteo__visor" bind:this={visor}>
        <div class="sorteo__carrete" style:transform="translateX({desplazamiento}px)"
          style:transition={girando && desplazamiento !== 0 ? 'transform 2.8s cubic-bezier(.12,.72,.1,1)' : 'none'}>
          {#each carrete as juego, i (i)}
            <div class="sorteo__casilla" class:sorteo__casilla--ganadora={!girando && elegido && i === PARADA}><Portada {juego} ancho={160} /></div>
          {/each}
        </div>
        <span class="sorteo__marca" aria-hidden="true"></span>
      </div>

      <div class="sorteo__resultado" aria-live="polite">
        {#if elegido}
          <div in:fly={{ y: 14, duration: dur(320) }}>
            <span class="cabecera-pagina__antetitulo">Te toca…</span>
            <h3 class="sorteo__titulo">{elegido.nombre}</h3>
            <p class="texto-suave">{elegido.plataforma ?? 'Plataforma sin indicar'} · {posicion}.º en tu cola de {almacen.cola.length}</p>
          </div>
        {:else}
          <p class="texto-suave" in:fade>Girando…</p>
        {/if}
      </div>

      <div class="sorteo__opciones">
        {#if disponibles.length > 1}
          <div class="pildoras">
            {#each disponibles as p (p)}
              <button class="chip chip--pequeno" aria-pressed={plataformas.includes(p)}
                onclick={() => (plataformas = plataformas.includes(p) ? plataformas.filter((x) => x !== p) : [...plataformas, p])}>{p}</button>
            {/each}
          </div>
        {/if}
        <Interruptor activo={soloPrimeros} alCambiar={(v) => (soloPrimeros = v)} texto="Solo el top 10 de mi cola"
          ayuda="Sortear entre los que tienes más arriba." />
        <p class="texto-tenue pequeno">Sorteando entre {plural(candidatos.length, 'juego', 'juegos')}.</p>
      </div>
    </div>
  {/if}
  {#snippet pie()}
    <button class="boton" onclick={girar} disabled={girando || candidatos.length < 1}><Dices size={17} /> Otra vez</button>
    <button class="boton boton--primario" onclick={aJugar} disabled={!elegido || girando}><Play size={17} /> ¡Me lo pido!</button>
  {/snippet}
</Modal>
