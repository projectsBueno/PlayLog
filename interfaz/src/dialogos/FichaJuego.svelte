<!--
  Ficha de un juego: portada grande, datos, nota, estado (se cambia con un toque), acciones,
  sagas y listas en las que está, tus notas y su historial.
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import { fade } from 'svelte/transition';
  import { CalendarDays, Heart, Layers, ListPlus, Pencil, Play, RotateCcwClock, Trash, Trophy, X } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Portada from '../componentes/Portada.svelte';
  import BarraNota from '../componentes/BarraNota.svelte';
  import LineaActividad from '../componentes/LineaActividad.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { api } from '../lib/api';
  import { dur } from '../lib/movimiento.svelte';
  import { icono } from '../lib/iconos';
  import { alternarFavorito, anadirALista, cambiarEstado, cerrarFicha, editarJuego, eliminar, empezar, terminar } from '../lib/acciones';
  import { fechaCorta, haceCuanto, urlImagen } from '../lib/formato';
  import type { Evento } from '../tipos';

  let { idModal, id, conVuelo = false }: { idModal: number; id: number; conVuelo?: boolean } = $props();

  const juego = $derived(almacen.porId.get(id));
  const info = $derived(juego ? almacen.estado(juego.estado) : null);
  const sagas = $derived(almacen.sagasDelJuego(id).map((saga) => {
    const juegos = almacen.juegosDeSaga(saga);
    return { saga, posicion: juegos.findIndex((j) => j.id === id) + 1, total: juegos.length };
  }));
  const listas = $derived(almacen.listasDelJuego(id));
  const fondo = $derived(juego ? urlImagen(juego.foto, 320) : null);
  const completadoEn = $derived(almacen.completadosEn[id]);
  let favoritoAnimado = $state(false);

  let eventos = $state<Evento[]>([]);
  async function cargarHistorial() {
    try {
      eventos = await api.get<Evento[]>(`/api/actividad?juego=${id}&limite=12`);
    } catch {
      /* no es grave */
    }
  }
  onMount(cargarHistorial);
  $effect(() => {
    void juego?.actualizado_en;
    void juego?.favorito;
    const t = setTimeout(cargarHistorial, 300);
    return () => clearTimeout(t);
  });

  function cerrar() {
    cerrarFicha(idModal, id);
  }

  async function borrar() {
    if (!juego) return;
    const ok = await ui.confirmar({ titulo: `¿Enviar «${juego.nombre}» a la papelera?`, texto: 'Podrás recuperarlo desde Datos → Papelera.', boton: 'Enviar a la papelera', peligro: true });
    if (!ok) return;
    await ui.cerrar(idModal);
    eliminar(id);
  }

  function favorito() {
    favoritoAnimado = false;
    requestAnimationFrame(() => (favoritoAnimado = true));
    alternarFavorito(id);
  }

  async function verSaga(idSaga: number) {
    ui.abrir('saga', { id: idSaga });
  }
</script>

<Modal {idModal} ancho="ancha" etiqueta={juego?.nombre ?? 'Ficha'} alCerrar={cerrar} sinEntrada={conVuelo} clase="modal--ficha"
  estilo="--color-juego: {juego?.color ?? info?.color ?? 'var(--acento)'}">
  {#snippet cabecera()}
    <button class="boton boton--icono ficha__cerrar" aria-label="Cerrar" onclick={cerrar}><X size={20} /></button>
  {/snippet}

  {#if !juego || !info}
    <p class="texto-suave">Este juego ya no está en tu biblioteca.</p>
  {:else}
    <div class="ficha">
      {#if fondo}<div class="ficha__fondo" style:background-image="url('{fondo}')"></div>{/if}
      <div class="ficha__resplandor"></div>

      <div class="ficha__lateral">
        <div class="ficha__portada">
          <Portada {juego} ancho={720} nombreTransicion={ui.portadaViajera === id ? 'portada-viajera' : null} />
        </div>
      </div>

      <div class="ficha__info">
        <span class="chip-estado" style:--estado={info.color}>{info.nombre}</span>
        <h2 class="ficha__titulo">{juego.nombre}</h2>
        <p class="ficha__sub">{[juego.compania, juego.anio].filter(Boolean).join(' · ') || 'Sin compañía ni año todavía'}</p>

        <div class="ficha__etiquetas">
          {#if juego.favorito}<span class="etiqueta etiqueta--favorita"><Heart size={14} fill="currentColor" /> Favorito</span>{/if}
          {#if juego.plataforma}<span class="etiqueta">{juego.plataforma}</span>{/if}
          {#each juego.categorias as c (c)}<span class="etiqueta">{c}</span>{/each}
        </div>

        {#if juego.valoracion !== null}
          <div class="ficha__nota"><BarraNota valor={juego.valoracion} /></div>
        {:else if juego.estado === 'completado'}
          <p class="texto-tenue pequeno">Aún no lo has valorado. Pulsa «Editar» para ponerle nota.</p>
        {/if}

        <div class="ficha__estados" role="group" aria-label="Estado">
          {#each Object.entries(almacen.catalogo.estados) as [clave, e] (clave)}
            {@const Icono = icono(e.icono)}
            <button class="chip chip--pequeno" style:--color={e.color} aria-pressed={juego.estado === clave} onclick={() => cambiarEstado(id, clave)}>
              <Icono size={14} /> {e.nombre}
            </button>
          {/each}
        </div>

        <div class="ficha__acciones">
          {#if juego.estado === 'jugando'}
            <button class="boton boton--primario" onclick={() => terminar(id)}><Trophy size={17} /> ¡Terminado!</button>
          {:else if juego.estado === 'pendiente' || juego.estado === 'abandonado'}
            <button class="boton boton--primario" onclick={() => empezar(id)}><Play size={17} /> Empezar a jugar</button>
          {/if}
          <button class="boton" class:boton--acento={juego.favorito} onclick={favorito} aria-pressed={juego.favorito}>
            <span class:estallar={favoritoAnimado} style="display:inline-flex"><Heart size={17} fill={juego.favorito ? 'currentColor' : 'none'} /></span>
            Favorito
          </button>
          <button class="boton" onclick={() => editarJuego(id)}><Pencil size={16} /> Editar</button>
          <button class="boton" onclick={() => anadirALista([id])}><ListPlus size={17} /> A una lista</button>
          <button class="boton boton--fantasma boton--peligro boton--icono" title="Enviar a la papelera" aria-label="Enviar a la papelera" onclick={borrar}>
            <Trash size={17} />
          </button>
        </div>

        <dl class="ficha__hechos">
          <div><dt><CalendarDays size={14} /> En tu biblioteca desde</dt><dd>{fechaCorta(juego.creado_en)}</dd></div>
          {#if completadoEn}<div><dt><Trophy size={14} /> Completado</dt><dd>{fechaCorta(completadoEn)}</dd></div>{/if}
          <div><dt><Pencil size={14} /> Última modificación</dt><dd>{haceCuanto(juego.actualizado_en)}</dd></div>
          {#each sagas as s (s.saga.id)}
            <div><dt><Layers size={14} /> Saga</dt><dd><button class="enlace" onclick={() => verSaga(s.saga.id)}>{s.saga.nombre}</button> · {s.posicion}.º de {s.total}</dd></div>
          {/each}
          {#if listas.length}
            <div class="ficha__listas"><dt><ListPlus size={14} /> En tus listas</dt>
              <dd>{#each listas as l, i (l.id)}{#if i}, {/if}<button class="enlace" onclick={() => ui.abrir('lista', { id: l.id })}>{l.nombre}</button>{/each}</dd></div>
          {/if}
        </dl>

        {#if juego.descripcion}
          <blockquote class="ficha__notas" in:fade={{ duration: dur(200) }}>{juego.descripcion}</blockquote>
        {/if}

        {#if eventos.length}
          <section class="ficha__historial">
            <h3><RotateCcwClock size={16} /> Su historia</h3>
            <ul class="actividad actividad--compacta">
              {#each eventos as evento (evento.id)}<LineaActividad {evento} sinPortada />{/each}
            </ul>
          </section>
        {/if}
      </div>
    </div>
  {/if}
</Modal>
