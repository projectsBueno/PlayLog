<!-- LISTAS: tus colecciones personales ("Platinos", "Para jugar en pareja"...), en mosaico. -->
<script lang="ts">
  import { flip } from 'svelte/animate';
  import { scale } from 'svelte/transition';
  import { ChevronDown, ListVideo, Plus, Search } from '@lucide/svelte';
  import Cabecera from '../componentes/Cabecera.svelte';
  import TarjetaLista from '../componentes/TarjetaLista.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import { normalizar, plural } from '../lib/formato';
  import type { Lista } from '../tipos';

  const ORDENES: Record<string, { texto: string; comparar: (a: Lista, b: Lista) => number }> = {
    recientes: { texto: 'Modificadas recientemente', comparar: (a, b) => b.actualizado_en.localeCompare(a.actualizado_en) },
    nombre: { texto: 'Nombre', comparar: (a, b) => a.nombre.localeCompare(b.nombre, 'es') },
    juegos: { texto: 'Más juegos', comparar: (a, b) => b.juegos_ids.length - a.juegos_ids.length },
  };

  let texto = $state('');
  let orden = $state('recientes');

  const listas = $derived.by(() => {
    const t = normalizar(texto);
    return almacen.listas
      .filter((l) => !t || normalizar(l.nombre).includes(t) || normalizar(l.descripcion).includes(t)
        || almacen.juegosDeLista(l).some((j) => normalizar(j.nombre).includes(t)))
      .sort(ORDENES[orden].comparar);
  });
</script>

<Cabecera titulo="Listas" antetitulo="Tus colecciones"
  texto={almacen.listas.length ? `${plural(almacen.listas.length, 'lista creada', 'listas creadas')} por ti.` : 'Agrupa tus juegos como quieras: platinos, para jugar en pareja, joyas de tu infancia…'}>
  {#snippet acciones()}
    <button class="boton boton--primario" onclick={() => ui.abrir('formulario-lista')}><Plus size={18} strokeWidth={2.5} /> Crear lista</button>
  {/snippet}
</Cabecera>

{#if !almacen.listas.length}
  <Vacio icono={ListVideo} titulo="Todavía no tienes listas"
    texto="Pulsa «Crear lista», ponle un nombre (por ejemplo «Platinos»), una descripción y elige sus juegos.">
    <button class="boton boton--primario" onclick={() => ui.abrir('formulario-lista')}><Plus size={18} /> Crear mi primera lista</button>
  </Vacio>
{:else}
  {#if almacen.listas.length > 3}
    <div class="herramientas">
      <div class="buscador herramientas__buscar">
        <Search size={18} />
        <input class="entrada" type="search" placeholder="Buscar una lista o un juego" bind:value={texto} aria-label="Buscar lista" />
      </div>
      <div class="selector herramientas__orden">
        <select class="entrada" bind:value={orden} aria-label="Ordenar listas">
          {#each Object.entries(ORDENES) as [clave, o] (clave)}<option value={clave}>{o.texto}</option>{/each}
        </select>
        <ChevronDown size={16} />
      </div>
    </div>
  {/if}
  {#if listas.length}
    <div class="rejilla-tarjetas rejilla-tarjetas--listas">
      {#each listas as lista (lista.id)}
        <div animate:flip={{ duration: dur(320) }} in:scale={{ start: 0.95, duration: dur(240) }}>
          <TarjetaLista {lista} alAbrir={() => ui.abrir('lista', { id: lista.id })} />
        </div>
      {/each}
    </div>
  {:else}
    <Vacio icono={Search} titulo="Ninguna lista coincide" texto="Prueba con otro nombre." />
  {/if}
{/if}
