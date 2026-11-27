<!-- Los avisos que aparecen abajo ("Juego completado", "Deshacer"...). Se pausan al pasar el ratón. -->
<script lang="ts">
  import { fly } from 'svelte/transition';
  import { flip } from 'svelte/animate';
  import { CircleCheck, X } from '@lucide/svelte';
  import { ui, type Aviso } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import { icono } from '../lib/iconos';

  const temporizadores = new Map<number, { quedan: number; desde: number; id?: ReturnType<typeof setTimeout> }>();
  let pausados = $state<Record<number, boolean>>({});

  function programar(aviso: Aviso) {
    const t = temporizadores.get(aviso.id) ?? { quedan: aviso.duracion, desde: 0 };
    t.desde = performance.now();
    t.id = setTimeout(() => quitar(aviso.id), t.quedan);
    temporizadores.set(aviso.id, t);
  }

  function pausar(id: number) {
    const t = temporizadores.get(id);
    if (!t) return;
    clearTimeout(t.id);
    t.quedan -= performance.now() - t.desde;
    pausados[id] = true;
  }

  function seguir(aviso: Aviso) {
    pausados[aviso.id] = false;
    programar(aviso);
  }

  function quitar(id: number) {
    clearTimeout(temporizadores.get(id)?.id);
    temporizadores.delete(id);
    ui.quitarAviso(id);
  }

  // Cada aviso nuevo empieza su cuenta atrás
  $effect(() => {
    for (const aviso of ui.avisos) if (!temporizadores.has(aviso.id)) programar(aviso);
  });
</script>

<div class="avisos" role="status" aria-live="polite">
  {#each ui.avisos as aviso (aviso.id)}
    {@const Icono = aviso.icono ? icono(aviso.icono) : CircleCheck}
    <div
      class="aviso aviso--{aviso.tipo}"
      role="presentation"
      animate:flip={{ duration: dur(260) }}
      in:fly={{ y: 24, duration: dur(320) }}
      out:fly={{ y: 12, opacity: 0, duration: dur(200) }}
      onpointerenter={() => pausar(aviso.id)}
      onpointerleave={() => seguir(aviso)}
    >
      <span class="aviso__icono"><Icono size={18} /></span>
      <span class="aviso__texto">{aviso.texto}</span>
      {#if aviso.accion}
        <button class="aviso__accion" onclick={() => { aviso.accion?.hacer(); quitar(aviso.id); }}>{aviso.accion.texto}</button>
      {/if}
      <button class="boton boton--fantasma boton--icono boton--pequeno" aria-label="Cerrar aviso" onclick={() => quitar(aviso.id)}><X size={16} /></button>
      <span class="aviso__barra" style:animation="barra-tiempo {aviso.duracion}ms linear forwards"
        style:animation-play-state={pausados[aviso.id] ? 'paused' : 'running'}></span>
    </div>
  {/each}
</div>
