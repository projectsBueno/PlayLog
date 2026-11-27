<!--
  INICIO: lo que estás jugando, tus cifras, tu cola de pendientes (se ordena arrastrando),
  lo último que has completado y tu actividad reciente. Lo que se ve debajo de "Jugando ahora"
  se elige en Personalizar (pulsando el nombre de la app).
-->
<script lang="ts">
  import { ArrowRight, Dices, Gamepad2, Inbox, Play, Plus, RotateCcwClock, Trophy, Upload } from '@lucide/svelte';
  import { onMount } from 'svelte';
  import TarjetaAhora from '../componentes/TarjetaAhora.svelte';
  import TarjetaJuego from '../componentes/TarjetaJuego.svelte';
  import Marcador from '../componentes/Marcador.svelte';
  import TituloSeccion from '../componentes/TituloSeccion.svelte';
  import ListaOrdenable from '../componentes/ListaOrdenable.svelte';
  import LineaActividad from '../componentes/LineaActividad.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { api } from '../lib/api';
  import { empezar, nuevoJuego, sortear } from '../lib/acciones';
  import { diasDesde, media, plural } from '../lib/formato';
  import type { Evento } from '../tipos';

  const a = $derived(almacen.ajustes);
  const limiteCola = $derived(almacen.catalogo.cola_en_inicio);
  const anio = new Date().getFullYear();
  const completadosAnio = $derived(
    Object.entries(almacen.completadosEn).filter(([id, fecha]) => fecha.startsWith(String(anio)) && almacen.porId.get(Number(id))?.estado === 'completado').length,
  );
  const nota = $derived(media(almacen.completados));
  const ambas = $derived(a.inicio_cola && a.inicio_completados);

  const cifras = $derived([
    ...(a.reto_anual > 0
      ? [{ valor: completadosAnio, rotulo: `Reto ${anio}: ${completadosAnio >= a.reto_anual ? '¡conseguido!' : `faltan ${a.reto_anual - completadosAnio}`}`,
          sufijo: `/ ${a.reto_anual}`, destacada: completadosAnio >= a.reto_anual }]
      : []),
    { valor: almacen.completados.length, rotulo: 'juegos completados' },
    { valor: almacen.juegos.length, rotulo: 'juegos en la biblioteca' },
    { valor: nota, rotulo: 'nota media', decimales: 1, destacada: a.reto_anual === 0 },
    { valor: almacen.cola.length, rotulo: 'esperando turno' },
  ]);

  // Actividad reciente: se pide al servidor y se vuelve a pedir cuando cambian tus juegos
  let actividad = $state<Evento[]>([]);
  async function cargarActividad() {
    if (!a.inicio_actividad) return;
    try {
      actividad = await api.get<Evento[]>('/api/actividad?limite=7');
    } catch {
      /* no es grave */
    }
  }
  onMount(cargarActividad);
  let primera = true;
  $effect(() => {
    void almacen.juegos;
    if (primera) { primera = false; return; }
    const t = setTimeout(cargarActividad, 400);
    return () => clearTimeout(t);
  });

  function metaCola(juego: { plataforma: string | null; creado_en: string }) {
    const dias = diasDesde(juego.creado_en);
    const espera = dias === 0 ? 'añadido hoy' : dias === 1 ? 'esperando desde ayer' : `esperando ${dias} días`;
    return [juego.plataforma, espera].filter(Boolean).join(' · ');
  }
</script>

<div class="inicio pila entrada-escalonada" style="--hueco: clamp(26px, 4.5vw, 44px)">
  <div class="inicio__barra">
    <div>
      <p class="cabecera-pagina__antetitulo">Jugando ahora</p>
      {#if almacen.jugando.length}
        <p class="texto-suave">{plural(almacen.jugando.length, 'partida en marcha', 'partidas en marcha')}</p>
      {/if}
    </div>
    <div class="grupo-botones">
      <button class="boton" onclick={sortear} disabled={!almacen.cola.length} title="Sortea un juego de tu cola de pendientes">
        <Dices size={18} /> Elegir por mí
      </button>
      <button class="boton boton--primario solo-escritorio" onclick={() => nuevoJuego({ estado: 'jugando' })}>
        <Plus size={18} strokeWidth={2.5} /> Añadir juego
      </button>
    </div>
  </div>

  {#if !almacen.juegos.length}
    <Vacio icono={Gamepad2} titulo="Tu biblioteca está vacía"
      texto="Apunta lo que estás jugando, lo que tienes pendiente o lo que ya te has pasado. Si ya tienes una lista en Excel, puedes importarla desde Datos.">
      <button class="boton boton--primario" onclick={() => nuevoJuego({ estado: 'jugando' })}><Plus size={18} /> Añadir mi primer juego</button>
      <button class="boton" onclick={() => ui.navegar('datos', { pestana: 'importar' })}><Upload size={18} /> Importar una lista</button>
    </Vacio>
  {:else}
    {#if almacen.jugando.length}
      <section class="rejilla-ahora">
        {#each almacen.jugando as juego (juego.id)}
          <TarjetaAhora {juego} />
        {/each}
      </section>
    {:else}
      <Vacio compacto icono={Gamepad2} titulo="Nada en marcha" texto="Empieza uno de tus pendientes desde la cola de abajo, o deja que el azar elija por ti.">
        <button class="boton boton--acento" onclick={sortear} disabled={!almacen.cola.length}><Dices size={18} /> Elegir por mí</button>
      </Vacio>
    {/if}

    {#if a.inicio_marcador}
      <Marcador {cifras} />
    {/if}

    {#if a.inicio_cola || a.inicio_completados}
      <div class:dos-columnas={ambas}>
        {#if a.inicio_cola}
          <section class="panel">
            <TituloSeccion titulo="Tu cola" detalle={almacen.cola.length ? plural(almacen.cola.length, 'pendiente', 'pendientes') : ''}>
              {#snippet accion()}
                {#if almacen.cola.length > limiteCola}
                  <button class="boton boton--fantasma boton--pequeno" onclick={() => ui.navegar('biblioteca', { estado: 'pendiente', orden: 'cola' })}>
                    Ver todos <ArrowRight size={15} />
                  </button>
                {/if}
              {/snippet}
            </TituloSeccion>
            {#if almacen.cola.length}
              <p class="texto-tenue pequeno" style="margin: -8px 0 10px">Arrastra por ⋮⋮ para ordenarla: el primero es el siguiente que vas a jugar.</p>
              <ListaOrdenable
                juegos={almacen.cola.slice(0, limiteCola)}
                meta={metaCola}
                tipo="cola"
                alOrdenar={(ids) => almacen.ordenarCola([...ids, ...almacen.cola.slice(limiteCola).map((j) => j.id)]).catch((e) => ui.error(e))}
              >
                {#snippet acciones(juego)}
                  <button class="boton boton--acento boton--pequeno boton--icono" title="Empezar a jugarlo" aria-label="Empezar {juego.nombre}"
                    onclick={() => empezar(juego.id)}><Play size={15} /></button>
                {/snippet}
              </ListaOrdenable>
            {:else}
              <Vacio compacto icono={Inbox} titulo="Lista al día" texto="No tienes juegos esperando. Cuando te apetezca algo nuevo, apúntalo aquí.">
                <button class="boton boton--pequeno" onclick={() => nuevoJuego({ estado: 'pendiente' })}><Plus size={16} /> Añadir pendiente</button>
              </Vacio>
            {/if}
          </section>
        {/if}

        {#if a.inicio_completados}
          <section class="panel">
            <TituloSeccion titulo="Últimos completados" detalle={almacen.completados.length ? `${almacen.completados.length} en total` : ''}>
              {#snippet accion()}
                {#if almacen.completados.length}
                  <button class="boton boton--fantasma boton--pequeno" onclick={() => ui.navegar('biblioteca', { estado: 'completado', orden: 'completados' })}>
                    Ver todos <ArrowRight size={15} />
                  </button>
                {/if}
              {/snippet}
            </TituloSeccion>
            {#if almacen.completados.length}
              <div class="rejilla-juegos rejilla-juegos--mini" class:rejilla-juegos--ancha={!ambas}>
                {#each almacen.completados.slice(0, ambas ? 8 : 12) as juego (juego.id)}
                  <TarjetaJuego {juego} estado={false} rapidas={false} ancho={320} meta={juego.plataforma ?? ''} />
                {/each}
              </div>
            {:else}
              <Vacio compacto icono={Trophy} titulo="Todavía ninguno" texto="Cuando termines un juego, pulsa «Terminado» y aparecerá aquí con su nota." />
            {/if}
          </section>
        {/if}
      </div>
    {/if}

    {#if a.inicio_actividad && actividad.length}
      <section class="panel">
        <TituloSeccion titulo="Actividad reciente">
          {#snippet accion()}
            <button class="boton boton--fantasma boton--pequeno" onclick={() => ui.navegar('estadisticas', { pestana: 'actividad' })}>
              <RotateCcwClock size={15} /> Ver tu historial
            </button>
          {/snippet}
        </TituloSeccion>
        <ul class="actividad">
          {#each actividad as evento (evento.id)}
            <LineaActividad {evento} />
          {/each}
        </ul>
      </section>
    {/if}
  {/if}
</div>
