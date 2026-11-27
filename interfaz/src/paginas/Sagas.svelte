<!-- SAGAS: tus series de juegos, con su progreso y el siguiente que te toca. -->
<script lang="ts">
  import { flip } from 'svelte/animate';
  import { scale } from 'svelte/transition';
  import { ChevronDown, Layers, Plus, Search } from '@lucide/svelte';
  import Cabecera from '../componentes/Cabecera.svelte';
  import TarjetaSaga from '../componentes/TarjetaSaga.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import { media, normalizar, plural } from '../lib/formato';
  import type { Juego, Saga } from '../tipos';

  type Datos = { saga: Saga; juegos: Juego[]; progreso: number; nota: number | null };
  const ORDENES: Record<string, { texto: string; clave: (d: Datos) => number | string; desc: boolean }> = {
    nombre: { texto: 'Nombre', clave: (d) => d.saga.nombre.toLowerCase(), desc: false },
    avanzadas: { texto: 'Más avanzadas', clave: (d) => (d.juegos.length ? d.progreso : -1), desc: true },
    menos: { texto: 'Menos avanzadas', clave: (d) => (d.juegos.length ? d.progreso : 2), desc: false },
    nota: { texto: 'Mejor valoradas', clave: (d) => d.nota ?? -1, desc: true },
    juegos: { texto: 'Más juegos', clave: (d) => d.juegos.length, desc: true },
  };

  let texto = $state('');
  let orden = $state('nombre');

  const datos = $derived.by(() => {
    const t = normalizar(texto);
    const lista: Datos[] = almacen.sagas.map((saga) => {
      const juegos = almacen.juegosDeSaga(saga);
      const hechos = juegos.filter((j) => j.estado === 'completado').length;
      return { saga, juegos, progreso: juegos.length ? hechos / juegos.length : 0, nota: media(juegos) };
    }).filter((d) => !t || normalizar(d.saga.nombre).includes(t) || d.juegos.some((j) => normalizar(j.nombre).includes(t)));
    const { clave, desc } = ORDENES[orden];
    return lista.sort((a, b) => {
      const [x, y] = [clave(a), clave(b)];
      const r = x < y ? -1 : x > y ? 1 : 0;
      return desc ? -r : r;
    });
  });

  const completas = $derived(almacen.sagas.filter((s) => {
    const js = almacen.juegosDeSaga(s);
    return js.length > 0 && js.every((j) => j.estado === 'completado');
  }).length);
</script>

<Cabecera titulo="Sagas" antetitulo="Tus series"
  texto={almacen.sagas.length ? `${plural(almacen.sagas.length, 'saga', 'sagas')}, ${plural(completas, 'completada', 'completadas')}.` : 'Agrupa los juegos de una misma serie y sabrás siempre cuál te toca después.'}>
  {#snippet acciones()}
    <button class="boton boton--primario" onclick={() => ui.abrir('formulario-saga')}><Plus size={18} strokeWidth={2.5} /> Crear saga</button>
  {/snippet}
</Cabecera>

{#if !almacen.sagas.length}
  <Vacio icono={Layers} titulo="Todavía no tienes sagas"
    texto="Crea una (por ejemplo «The Legend of Zelda»), elige sus juegos y Playlog los ordenará por año para decirte cuál es el siguiente.">
    <button class="boton boton--primario" onclick={() => ui.abrir('formulario-saga')}><Plus size={18} /> Crear mi primera saga</button>
  </Vacio>
{:else}
  {#if almacen.sagas.length > 3}
    <div class="herramientas">
      <div class="buscador herramientas__buscar">
        <Search size={18} />
        <input class="entrada" type="search" placeholder="Buscar una saga o un juego" bind:value={texto} aria-label="Buscar saga" />
      </div>
      <div class="selector herramientas__orden">
        <select class="entrada" bind:value={orden} aria-label="Ordenar sagas">
          {#each Object.entries(ORDENES) as [clave, o] (clave)}<option value={clave}>{o.texto}</option>{/each}
        </select>
        <ChevronDown size={16} />
      </div>
    </div>
  {/if}
  {#if datos.length}
    <div class="rejilla-tarjetas">
      {#each datos as d (d.saga.id)}
        <div animate:flip={{ duration: dur(320) }} in:scale={{ start: 0.95, duration: dur(240) }}>
          <TarjetaSaga saga={d.saga} alAbrir={() => ui.abrir('saga', { id: d.saga.id })} />
        </div>
      {/each}
    </div>
  {:else}
    <Vacio icono={Search} titulo="Ninguna saga coincide" texto="Prueba con otro nombre." />
  {/if}
{/if}
