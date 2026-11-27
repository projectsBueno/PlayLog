<!--
  Buscar y elegir juegos de tu biblioteca (para sagas y listas). Escribe para filtrar,
  usa las flechas y Enter, o toca un juego. Los elegidos aparecen como etiquetas arriba.
-->
<script lang="ts">
  import { Check, Search, X } from '@lucide/svelte';
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { normalizar } from '../lib/formato';

  interface Props {
    elegidos: number[];
    excluir?: number[];
    placeholder?: string;
    verElegidos?: boolean;
  }
  let { elegidos = $bindable([]), excluir = [], placeholder = 'Busca en tu biblioteca…', verElegidos = true }: Props = $props();

  let texto = $state('');
  let abierto = $state(false);
  let activo = $state(0);
  let caja: HTMLElement | undefined = $state();

  const resultados = $derived.by(() => {
    const t = normalizar(texto);
    return almacen.juegos
      .filter((j) => !excluir.includes(j.id) && (!t || normalizar(j.nombre).includes(t) || normalizar(j.compania).includes(t)))
      .sort((a, b) => {
        // Primero los que empiezan por lo que has escrito
        const pa = normalizar(a.nombre).startsWith(t) ? 0 : 1;
        const pb = normalizar(b.nombre).startsWith(t) ? 0 : 1;
        return pa - pb || a.nombre.localeCompare(b.nombre);
      })
      .slice(0, 50);
  });

  function alternar(id: number) {
    elegidos = elegidos.includes(id) ? elegidos.filter((x) => x !== id) : [...elegidos, id];
  }

  function teclado(evento: KeyboardEvent) {
    if (evento.key === 'ArrowDown') { evento.preventDefault(); abierto = true; activo = Math.min(activo + 1, resultados.length - 1); }
    else if (evento.key === 'ArrowUp') { evento.preventDefault(); activo = Math.max(activo - 1, 0); }
    else if (evento.key === 'Enter' && abierto && resultados[activo]) { evento.preventDefault(); alternar(resultados[activo].id); }
    else if (evento.key === 'Escape' && abierto) { evento.stopPropagation(); abierto = false; }
  }

  $effect(() => {
    void texto;
    activo = 0;
  });
</script>

<div class="pila" style="--hueco: 8px" bind:this={caja}
  onfocusout={(e) => { if (!caja?.contains(e.relatedTarget as Node)) abierto = false; }}>
  {#if verElegidos && elegidos.length}
    <div class="elegidos">
      {#each elegidos as id (id)}
        {@const juego = almacen.porId.get(id)}
        {#if juego}
          <span class="elegido">
            <span style="width:20px"><Portada {juego} ancho={160} /></span>
            {juego.nombre}
            <button class="chip__quitar" aria-label="Quitar {juego.nombre}" onclick={() => alternar(id)}><X size={13} /></button>
          </span>
        {/if}
      {/each}
    </div>
  {/if}
  <div class="buscador">
    <Search size={18} />
    <input class="entrada" type="search" {placeholder} bind:value={texto} onfocus={() => (abierto = true)}
      oninput={() => (abierto = true)} onkeydown={teclado} role="combobox" aria-expanded={abierto} aria-controls="sugerencias-juegos"
      aria-autocomplete="list" autocomplete="off" />
  </div>
  {#if abierto}
    <div class="sugerencias" id="sugerencias-juegos" role="listbox" aria-multiselectable="true">
      {#each resultados as juego, i (juego.id)}
        {@const elegido = elegidos.includes(juego.id)}
        <button class="sugerencia" class:sugerencia--elegida={elegido} role="option" aria-selected={i === activo}
          onmousedown={(e) => e.preventDefault()} onclick={() => alternar(juego.id)} onmouseenter={() => (activo = i)}>
          <Portada {juego} ancho={160} />
          <span class="sugerencia__texto">
            <span class="cortar" style="display:block">{juego.nombre}</span>
            <small>{[juego.plataforma, juego.anio].filter(Boolean).join(' · ') || almacen.estado(juego.estado).nombre}</small>
          </span>
          {#if elegido}<Check size={18} />{/if}
        </button>
      {:else}
        <p class="texto-tenue pequeno" style="padding: 10px">Ningún juego coincide con «{texto}».</p>
      {/each}
    </div>
  {/if}
</div>
