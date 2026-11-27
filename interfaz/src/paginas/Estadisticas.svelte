<!--
  ESTADÍSTICAS: tu forma de jugar en cifras y gráficos, y tu historial (diario de actividad).
  Casi todo se calcula aquí mismo, en el navegador, a partir de tus juegos (ya están cargados).
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import { fade } from 'svelte/transition';
  import { ChartColumn, Lightbulb, RotateCcwClock, Target } from '@lucide/svelte';
  import Cabecera from '../componentes/Cabecera.svelte';
  import Marcador from '../componentes/Marcador.svelte';
  import Pestanas from '../componentes/Pestanas.svelte';
  import FilaJuego from '../componentes/FilaJuego.svelte';
  import LineaActividad from '../componentes/LineaActividad.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import Donut from '../componentes/graficos/Donut.svelte';
  import Barras from '../componentes/graficos/Barras.svelte';
  import BarrasH from '../componentes/graficos/BarrasH.svelte';
  import Anillo from '../componentes/graficos/Anillo.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { rutas } from '../lib/rutas.svelte';
  import { ui } from '../lib/ui.svelte';
  import { api } from '../lib/api';
  import { diasDesde, escapar, mayuscula, media, mesCorto, mesLargo, numero, plural } from '../lib/formato';
  import type { Evento, ResumenActividad } from '../tipos';

  const pestana = $derived(rutas.consulta.get('pestana') === 'actividad' ? 'actividad' : 'resumen');
  const juegos = $derived(almacen.juegos);
  const estados = $derived(almacen.catalogo.estados);

  // --- Cifras principales ---
  const completados = $derived(juegos.filter((j) => j.estado === 'completado').length);
  const abandonados = $derived(juegos.filter((j) => j.estado === 'abandonado').length);
  const tasa = $derived(completados + abandonados ? Math.round((100 * completados) / (completados + abandonados)) : null);
  const nota = $derived(media(juegos));

  // --- Gráficos ---
  const porEstado = $derived(Object.entries(estados).map(([clave, info]) => ({
    etiqueta: info.plural, valor: juegos.filter((j) => j.estado === clave).length, color: info.color,
  })));
  const notas = $derived(Array.from({ length: 11 }, (_, n) => ({
    etiqueta: String(n),
    valor: juegos.filter((j) => j.valoracion !== null && Math.min(10, Math.floor(j.valoracion)) === n).length,
  })));
  const hayNotas = $derived(juegos.some((j) => j.valoracion !== null));
  const plataformas = $derived.by(() => {
    const cuenta = new Map<string, number>();
    for (const j of juegos) if (j.plataforma) cuenta.set(j.plataforma, (cuenta.get(j.plataforma) ?? 0) + 1);
    return [...cuenta.entries()].sort((a, b) => b[1] - a[1]).map(([p, total]) => ({
      etiqueta: p, valor: total,
      partes: Object.entries(estados).map(([clave, info]) => ({
        etiqueta: info.plural, color: info.color, valor: juegos.filter((j) => j.plataforma === p && j.estado === clave).length,
      })),
    }));
  });
  const generos = $derived.by(() => {
    const cuenta = new Map<string, number>();
    for (const j of juegos) for (const c of j.categorias) cuenta.set(c, (cuenta.get(c) ?? 0) + 1);
    return [...cuenta.entries()].sort((a, b) => b[1] - a[1]).slice(0, 10).map(([c, v]) => ({ etiqueta: c, valor: v, color: 'linear-gradient(90deg, #3DDBB4, #22A6C9)' }));
  });
  const decadas = $derived.by(() => {
    const cuenta = new Map<number, number>();
    for (const j of juegos) if (j.anio) cuenta.set(Math.floor(j.anio / 10) * 10, (cuenta.get(Math.floor(j.anio / 10) * 10) ?? 0) + 1);
    return [...cuenta.entries()].sort((a, b) => a[0] - b[0]).map(([d, v]) => ({ etiqueta: d < 2000 ? `${String(d).slice(2)}s` : `${d}s`, valor: v }));
  });
  const masAntiguo = $derived(juegos.filter((j) => j.anio).sort((a, b) => (a.anio ?? 0) - (b.anio ?? 0))[0]);
  const mejores = $derived(juegos.filter((j) => j.valoracion !== null).sort((a, b) => (b.valoracion ?? 0) - (a.valoracion ?? 0) || Number(b.favorito) - Number(a.favorito)).slice(0, 6));
  const notaPlataforma = $derived.by(() => {
    const grupos = new Map<string, number[]>();
    for (const j of juegos) if (j.plataforma && j.valoracion !== null) grupos.set(j.plataforma, [...(grupos.get(j.plataforma) ?? []), j.valoracion]);
    return [...grupos.entries()].filter(([, n]) => n.length >= 2)
      .map(([p, n]) => ({ etiqueta: p, valor: Math.round((n.reduce((a, b) => a + b, 0) / n.length) * 10) / 10, maximo: 10, color: 'linear-gradient(90deg, #A9C6FF, #7AA7FF)' }))
      .sort((a, b) => b.valor - a.valor);
  });
  const sagas = $derived(almacen.sagas.map((s) => {
    const js = almacen.juegosDeSaga(s);
    const hechos = js.filter((j) => j.estado === 'completado').length;
    return { etiqueta: s.nombre, valor: hechos, maximo: js.length || 1, texto: `${hechos}/${js.length}`, total: js.length };
  }).filter((s) => s.total).sort((a, b) => b.valor / b.maximo - a.valor / a.maximo || b.total - a.total));

  // --- Curiosidades ---
  const curiosidades = $derived.by(() => {
    const lista: string[] = [];
    const plataforma = plataformas[0];
    if (plataforma) lista.push(`Tu plataforma principal es <b>${escapar(plataforma.etiqueta)}</b>, con ${plural(plataforma.valor, 'juego', 'juegos')}.`);
    const companias = new Map<string, number>();
    for (const j of juegos) if (j.compania) companias.set(j.compania, (companias.get(j.compania) ?? 0) + 1);
    const top = [...companias.entries()].sort((a, b) => b[1] - a[1])[0];
    if (top && top[1] > 1) lista.push(`La compañía que más aparece es <b>${escapar(top[0])}</b> (${top[1]} juegos).`);
    const antiguo = almacen.cola.slice().sort((a, b) => a.creado_en.localeCompare(b.creado_en))[0];
    if (antiguo) lista.push(`El pendiente que más lleva esperando es <b>${escapar(antiguo.nombre)}</b>: ${plural(diasDesde(antiguo.creado_en), 'día', 'días')}.`);
    const favoritos = juegos.filter((j) => j.favorito).length;
    if (favoritos) lista.push(`Tienes <b>${plural(favoritos, 'favorito', 'favoritos')}</b>.`);
    if (masAntiguo) lista.push(`Tu juego más antiguo es <b>${escapar(masAntiguo.nombre)}</b> (${masAntiguo.anio}).`);
    const sinPortada = juegos.filter((j) => !j.foto).length;
    if (sinPortada) lista.push(`${plural(sinPortada, 'juego no tiene', 'juegos no tienen')} portada todavía.`);
    return lista;
  });

  // --- Actividad (del servidor) ---
  let resumen = $state<ResumenActividad | null>(null);
  let eventos = $state<Evento[]>([]);
  let hayMas = $state(true);
  let cargandoMas = $state(false);
  let filtro = $state('todo');

  onMount(async () => {
    try {
      resumen = await api.get<ResumenActividad>('/api/actividad/resumen?meses=12');
    } catch {
      /* sin conexión */
    }
  });

  async function cargarEventos(reiniciar = false) {
    if (cargandoMas) return;
    cargandoMas = true;
    try {
      const antes = !reiniciar && eventos.length ? `&antes_de=${eventos[eventos.length - 1].id}` : '';
      const nuevos = await api.get<Evento[]>(`/api/actividad?limite=80${antes}`);
      eventos = reiniciar ? nuevos : [...eventos, ...nuevos];
      hayMas = nuevos.length === 80;
    } catch (error) {
      ui.error(error);
    } finally {
      cargandoMas = false;
    }
  }
  $effect(() => {
    if (pestana === 'actividad' && !eventos.length) cargarEventos(true);
  });

  const FILTROS_ACTIVIDAD: Record<string, { texto: string; vale: (e: Evento) => boolean }> = {
    todo: { texto: 'Todo', vale: () => true },
    completados: { texto: 'Completados', vale: (e) => e.tipo === 'estado' && e.datos.a === 'completado' },
    empezados: { texto: 'Empezados', vale: (e) => e.tipo === 'estado' && e.datos.a === 'jugando' },
    anadidos: { texto: 'Añadidos', vale: (e) => e.tipo === 'anadido' },
    otros: { texto: 'Otros', vale: (e) => !['anadido', 'estado'].includes(e.tipo) },
  };
  const porMes = $derived.by(() => {
    const grupos: { mes: string; eventos: Evento[] }[] = [];
    for (const e of eventos.filter(FILTROS_ACTIVIDAD[filtro].vale)) {
      const mes = e.creado_en.slice(0, 7);
      if (grupos.at(-1)?.mes !== mes) grupos.push({ mes, eventos: [] });
      grupos.at(-1)!.eventos.push(e);
    }
    return grupos;
  });

  const meses = $derived(resumen?.meses.map((m) => ({
    etiqueta: mesCorto(m.mes), valor: m.completados, destacado: m.mes === new Date().toISOString().slice(0, 7),
    detalle: `${mesLargo(m.mes)}: ${plural(m.completados, 'completado', 'completados')}, ${plural(m.empezados, 'empezado', 'empezados')}, ${plural(m.anadidos, 'añadido', 'añadidos')}`,
  })) ?? []);
  const hayRitmo = $derived(!!resumen?.meses.some((m) => m.completados || m.empezados));
  const reto = $derived(almacen.ajustes.reto_anual);
</script>

<Cabecera titulo="Estadísticas" antetitulo="Tu perfil de jugador" texto="Tu forma de jugar, en cifras." />

<Pestanas
  pestanas={[{ valor: 'resumen', texto: 'Resumen', icono: ChartColumn }, { valor: 'actividad', texto: 'Tu historial', icono: RotateCcwClock }]}
  valor={pestana}
  alCambiar={(v) => rutas.ponerConsulta({ pestana: v === 'resumen' ? null : v })}
/>

<div class="seccion" style="margin-top: 24px">
  {#if !juegos.length}
    <Vacio icono={ChartColumn} titulo="Aún no hay nada que contar" texto="Las estadísticas aparecerán en cuanto añadas tus primeros juegos." />
  {:else if pestana === 'resumen'}
    <div class="pila entrada-escalonada" style="--hueco: 20px" in:fade={{ duration: 160 }}>
      <Marcador cifras={[
        { valor: juegos.length, rotulo: 'juegos en la biblioteca' },
        { valor: completados, rotulo: 'completados' },
        { valor: tasa, rotulo: 'de los que empiezas, los acabas', sufijo: tasa === null ? '' : '%' },
        { valor: nota, rotulo: 'nota media', decimales: 1, destacada: true },
      ]} />

      <div class="dos-columnas">
        <section class="panel">
          <h3 class="panel__titulo">Tu ritmo</h3>
          <p class="panel__subtitulo">Juegos completados cada mes (desde que usas Playlog 4).</p>
          {#if hayRitmo}
            <Barras datos={meses} alto={150} />
          {:else}
            <p class="texto-suave">Aquí verás tu ritmo mes a mes: cada vez que termines un juego con «Terminado», sumará en su mes.</p>
          {/if}
        </section>
        <section class="panel panel-reto">
          <h3 class="panel__titulo"><Target size={18} /> Reto {resumen?.anio ?? new Date().getFullYear()}</h3>
          {#if reto > 0}
            <div class="panel-reto__contenido">
              <Anillo valor={resumen?.completados_este_anio ?? 0} objetivo={reto} />
              <p class="texto-suave">
                {#if (resumen?.completados_este_anio ?? 0) >= reto}¡Reto conseguido! 🏆{:else}Te faltan <b class="texto-acento">{reto - (resumen?.completados_este_anio ?? 0)}</b> para completar tu reto de este año.{/if}
              </p>
            </div>
          {:else}
            <p class="texto-suave" style="margin-bottom: 14px">Proponte cuántos juegos quieres terminar este año y sigue tu progreso aquí y en Inicio.</p>
            <button class="boton boton--acento" onclick={() => ui.abrir('personalizar', { seccion: 'reto' })}><Target size={17} /> Ponerme un reto</button>
          {/if}
        </section>
      </div>

      <div class="dos-columnas">
        <section class="panel">
          <h3 class="panel__titulo">Cómo está tu biblioteca</h3>
          <Donut datos={porEstado} />
        </section>
        <section class="panel">
          <h3 class="panel__titulo">Cómo valoras lo que juegas</h3>
          {#if hayNotas}<Barras datos={notas} />{:else}<p class="texto-suave">Valora algún juego para ver aquí el reparto de tus notas.</p>{/if}
        </section>
      </div>

      <div class="dos-columnas">
        <section class="panel">
          <h3 class="panel__titulo">Dónde juegas</h3>
          {#if plataformas.length}
            <BarrasH datos={plataformas} alClic={(p) => ui.navegar('biblioteca', { plataforma: p })} />
            <ul class="leyenda leyenda--fila">
              {#each Object.values(estados) as info (info.nombre)}<li><i style:background={info.color}></i><span>{info.plural}</span></li>{/each}
            </ul>
          {:else}<p class="texto-suave">Indica la plataforma de tus juegos para ver este reparto.</p>{/if}
        </section>
        <section class="panel">
          <h3 class="panel__titulo">Tus géneros</h3>
          {#if generos.length}<BarrasH datos={generos} alClic={(c) => ui.navegar('biblioteca', { categoria: c })} />
          {:else}<p class="texto-suave">Añade categorías a tus juegos para ver cuáles dominan.</p>{/if}
        </section>
      </div>

      <div class="dos-columnas">
        <section class="panel">
          <h3 class="panel__titulo">De qué época son tus juegos</h3>
          {#if decadas.length}
            <Barras datos={decadas} degradado="linear-gradient(180deg, #D9CCFF, #7A5CFF)" />
            {#if masAntiguo}<p class="texto-tenue pequeno" style="margin-top: 10px">El más antiguo: {masAntiguo.nombre} ({masAntiguo.anio}).</p>{/if}
          {:else}<p class="texto-suave">Indica el año de lanzamiento para ver esta línea de tiempo.</p>{/if}
        </section>
        <section class="panel">
          <h3 class="panel__titulo">Tus mejor valorados</h3>
          {#if mejores.length}
            <div class="filas">
              {#each mejores as juego, i (juego.id)}
                <FilaJuego {juego} posicion={i + 1}>{#snippet extra()}{numero(juego.valoracion)}{/snippet}</FilaJuego>
              {/each}
            </div>
          {:else}<p class="texto-suave">Aquí verás tu podio en cuanto valores algún juego.</p>{/if}
        </section>
      </div>

      <div class="dos-columnas">
        <section class="panel">
          <h3 class="panel__titulo">Nota media por plataforma</h3>
          {#if notaPlataforma.length}<BarrasH datos={notaPlataforma} decimales />
          {:else}<p class="texto-suave">Necesitas al menos dos juegos valorados en una plataforma.</p>{/if}
        </section>
        <section class="panel">
          <h3 class="panel__titulo">Progreso de tus sagas</h3>
          {#if sagas.length}<BarrasH datos={sagas} />
          {:else}<p class="texto-suave">Crea alguna saga para ver aquí cuánto llevas de cada una.</p>{/if}
        </section>
      </div>

      {#if curiosidades.length}
        <section class="panel">
          <h3 class="panel__titulo"><Lightbulb size={18} /> Curiosidades</h3>
          <ul class="curiosidades">
            {#each curiosidades as c (c)}<li>{@html c}</li>{/each}
          </ul>
        </section>
      {/if}
    </div>
  {:else}
    <div in:fade={{ duration: 160 }}>
      <div class="pildoras" style="margin-bottom: 20px">
        {#each Object.entries(FILTROS_ACTIVIDAD) as [clave, f] (clave)}
          <button class="chip chip--pequeno" aria-pressed={filtro === clave} onclick={() => (filtro = clave)}>{f.texto}</button>
        {/each}
      </div>
      {#if porMes.length}
        <div class="historial">
          {#each porMes as grupo (grupo.mes)}
            <section class="historial__mes">
              <h3 class="historial__titulo">{mayuscula(mesLargo(grupo.mes))} <small>{plural(grupo.eventos.length, 'momento', 'momentos')}</small></h3>
              <ul class="actividad actividad--linea-tiempo">
                {#each grupo.eventos as evento (evento.id)}<LineaActividad {evento} />{/each}
              </ul>
            </section>
          {/each}
        </div>
        {#if hayMas}
          <div class="fila" style="justify-content:center; margin-top: 20px">
            <button class="boton" class:cargando={cargandoMas} onclick={() => cargarEventos()}>Cargar más</button>
          </div>
        {/if}
      {:else if !cargandoMas}
        <Vacio icono={RotateCcwClock} titulo="Tu historial está en blanco"
          texto="A partir de ahora, cada juego que añadas, empieces o termines quedará apuntado aquí con su fecha." />
      {/if}
    </div>
  {/if}
</div>
