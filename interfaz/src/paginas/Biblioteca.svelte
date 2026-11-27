<!--
  BIBLIOTECA: todos tus juegos, con buscador, filtros, orden, tres formas de verlos
  (portadas, lista y tabla editable) y selección múltiple para cambiar muchos a la vez.
-->
<script lang="ts">
  import { flip } from 'svelte/animate';
  import { fade, fly, scale, slide } from 'svelte/transition';
  import { SvelteSet } from 'svelte/reactivity';
  import {
    ChevronDown, Funnel, FunnelX, Heart, LayoutGrid, Library, List, ListPlus, Plus, Rows3, Search, SquareCheck, Table, Trash, X,
    Monitor, Tag,
  } from '@lucide/svelte';
  import Cabecera from '../componentes/Cabecera.svelte';
  import TarjetaJuego from '../componentes/TarjetaJuego.svelte';
  import FilaJuego from '../componentes/FilaJuego.svelte';
  import TablaJuegos from '../componentes/TablaJuegos.svelte';
  import ChipEstado from '../componentes/ChipEstado.svelte';
  import Segmentado from '../componentes/Segmentado.svelte';
  import Desplegable from '../componentes/Desplegable.svelte';
  import Interruptor from '../componentes/Interruptor.svelte';
  import Vacio from '../componentes/Vacio.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { rutas } from '../lib/rutas.svelte';
  import { ui } from '../lib/ui.svelte';
  import { dur } from '../lib/movimiento.svelte';
  import { anadirALista, nuevoJuego } from '../lib/acciones';
  import { icono } from '../lib/iconos';
  import { numero, plural } from '../lib/formato';
  import { aConsulta, aplicarFiltros, filtrosActivos, leerFiltros, letraDe, ORDENES, type Filtros, type Vista } from '../lib/filtros';

  const filtros = $derived(leerFiltros(rutas.consulta));
  function poner(cambios: Partial<Filtros>) {
    rutas.ponerConsulta(aConsulta({ ...filtros, ...cambios }));
  }

  // Buscador: se escribe en local y se pasa a la dirección un instante después (así va fluido)
  let texto = $state(leerFiltros(rutas.consulta).q);
  let temporizador: ReturnType<typeof setTimeout>;
  function buscar(valor: string) {
    texto = valor;
    clearTimeout(temporizador);
    temporizador = setTimeout(() => poner({ q: valor.trim() }), 140);
  }

  let verFiltros = $state(filtrosActivos(leerFiltros(rutas.consulta)) > 0);

  const resultado = $derived(aplicarFiltros(almacen.juegos, filtros, almacen.sagas, almacen.listas, { completadosEn: almacen.completadosEn }));
  const cuentas = $derived.by(() => {
    const c: Record<string, number> = {};
    for (const j of almacen.juegos) c[j.estado] = (c[j.estado] ?? 0) + 1;
    return c;
  });
  const activos = $derived(filtrosActivos(filtros));
  const hayFiltros = $derived(activos > 0 || !!filtros.q || filtros.estado !== 'todos');
  const animar = $derived(resultado.length <= 160);   // con muchísimos juegos, sin animación de recolocar (más fluido)

  // Rejilla agrupada por letra cuando se ordena por nombre. Solo compensa con bibliotecas grandes:
  // con pocos juegos por letra, cada letra ocuparía una fila casi vacía y la página sería eterna.
  type Elemento = { clave: string; letra?: string; cuenta?: number; juego?: (typeof resultado)[number] };
  const elementos = $derived.by((): Elemento[] => {
    const sueltos = () => resultado.map((j) => ({ clave: `j${j.id}`, juego: j }));
    if (!ORDENES[filtros.orden]?.porLetra || filtros.q || resultado.length < 40) return sueltos();
    const cuentaLetra: Record<string, number> = {};
    for (const j of resultado) cuentaLetra[letraDe(j.nombre)] = (cuentaLetra[letraDe(j.nombre)] ?? 0) + 1;
    if (resultado.length / Object.keys(cuentaLetra).length < 3) return sueltos();
    const lista: Elemento[] = [];
    let actual = '';
    for (const j of resultado) {
      const letra = letraDe(j.nombre);
      if (letra !== actual) {
        actual = letra;
        lista.push({ clave: `l${letra}`, letra, cuenta: cuentaLetra[letra] });
      }
      lista.push({ clave: `j${j.id}`, juego: j });
    }
    return lista;
  });

  // --- Selección múltiple ---
  let seleccionando = $state(false);
  const seleccion = new SvelteSet<number>();
  let ultimo: number | null = null;

  function seleccionar(id: number, evento: MouseEvent) {
    if (evento.shiftKey && ultimo !== null) {
      const ids = resultado.map((j) => j.id);
      const [a, b] = [ids.indexOf(ultimo), ids.indexOf(id)].sort((x, y) => x - y);
      ids.slice(a, b + 1).forEach((i) => seleccion.add(i));
    } else if (seleccion.has(id)) seleccion.delete(id);
    else seleccion.add(id);
    ultimo = id;
  }

  function terminarSeleccion() {
    seleccionando = false;
    seleccion.clear();
  }

  async function enLote(accion: string, valor?: unknown, texto?: string) {
    const ids = [...seleccion];
    if (!ids.length) return;
    if (accion === 'papelera') {
      const ok = await ui.confirmar({ titulo: `¿Enviar ${plural(ids.length, 'juego', 'juegos')} a la papelera?`,
        texto: 'Podrás recuperarlos desde Datos → Papelera.', boton: 'Enviar a la papelera', peligro: true });
      if (!ok) return;
    }
    try {
      await almacen.lote(ids, accion, valor);
      ui.avisar(texto ?? `${plural(ids.length, 'juego actualizado', 'juegos actualizados')}`);
      terminarSeleccion();
    } catch (error) {
      ui.error(error);
    }
  }

  function quitarFiltros() {
    texto = '';
    rutas.ponerConsulta(aConsulta({ ...leerFiltros(new URLSearchParams()), vista: filtros.vista, orden: filtros.orden }));
  }

  function alternarEn(listaActual: string[], valor: string) {
    return listaActual.includes(valor) ? listaActual.filter((v) => v !== valor) : [...listaActual, valor];
  }

  const VISTAS = [
    { valor: 'portadas' as Vista, texto: 'Portadas', icono: LayoutGrid, soloIcono: true },
    { valor: 'lista' as Vista, texto: 'Lista', icono: List, soloIcono: true },
    { valor: 'tabla' as Vista, texto: 'Tabla editable', icono: Table, soloIcono: true },
  ];

  const nombreSaga = $derived(filtros.saga ? almacen.sagas.find((s) => s.id === filtros.saga)?.nombre : null);
  const nombreLista = $derived(filtros.lista ? almacen.listas.find((l) => l.id === filtros.lista)?.nombre : null);
</script>

<div class="biblioteca">
  <Cabecera titulo="Biblioteca" antetitulo="Tu colección"
    texto={almacen.juegos.length ? `${plural(almacen.juegos.length, 'juego', 'juegos')} entre jugados, en marcha y pendientes.` : ''}>
    {#snippet acciones()}
      <button class="boton boton--primario solo-escritorio" onclick={() => nuevoJuego()}><Plus size={18} strokeWidth={2.5} /> Añadir juego</button>
    {/snippet}
  </Cabecera>

  {#if !almacen.juegos.length}
    <Vacio icono={Library} titulo="Aquí irán tus juegos" texto="Añade tu primer juego o importa una lista desde Datos.">
      <button class="boton boton--primario" onclick={() => nuevoJuego()}><Plus size={18} /> Añadir juego</button>
    </Vacio>
  {:else}
    <!-- Barra de herramientas -->
    <div class="herramientas">
      <div class="buscador herramientas__buscar">
        <Search size={18} />
        <input class="entrada" type="search" placeholder="Buscar por nombre, compañía, plataforma o notas" value={texto}
          oninput={(e) => buscar(e.currentTarget.value)} aria-label="Buscar en la biblioteca" />
        {#if texto}
          <button class="boton boton--fantasma boton--icono boton--pequeno buscador__limpiar" aria-label="Borrar búsqueda" onclick={() => buscar('')}>
            <X size={16} />
          </button>
        {/if}
      </div>
      <div class="selector herramientas__orden">
        <select class="entrada" value={filtros.orden} onchange={(e) => poner({ orden: e.currentTarget.value })} aria-label="Ordenar por">
          {#each Object.entries(ORDENES) as [clave, orden] (clave)}<option value={clave}>{orden.texto}</option>{/each}
        </select>
        <ChevronDown size={16} />
      </div>
      <button class="boton" class:boton--acento={verFiltros || activos > 0} aria-expanded={verFiltros} onclick={() => (verFiltros = !verFiltros)}>
        <Funnel size={17} /> Filtros {#if activos}<span class="contador">{activos}</span>{/if}
      </button>
      <Segmentado opciones={VISTAS} valor={filtros.vista} alCambiar={(v) => poner({ vista: v })} etiqueta="Vista" />
      <button class="boton" class:boton--acento={seleccionando} onclick={() => (seleccionando ? terminarSeleccion() : (seleccionando = true))}
        aria-pressed={seleccionando} title="Seleccionar varios juegos">
        <SquareCheck size={17} /> <span class="solo-escritorio">{seleccionando ? 'Listo' : 'Seleccionar'}</span>
      </button>
    </div>

    <!-- Panel de filtros -->
    {#if verFiltros}
      <div class="panel panel-filtros" transition:slide={{ duration: dur(280) }}>
        <div class="panel-filtros__grupo">
          <span class="campo__etiqueta"><Monitor size={15} /> Plataforma</span>
          <div class="pildoras">
            {#each almacen.plataformasUsadas as p (p)}
              <button class="chip chip--pequeno" aria-pressed={filtros.plataformas.includes(p)}
                onclick={() => poner({ plataformas: alternarEn(filtros.plataformas, p) })}>{p}</button>
            {:else}<span class="texto-tenue pequeno">Aún no has indicado ninguna plataforma.</span>{/each}
          </div>
        </div>
        <div class="panel-filtros__grupo">
          <span class="campo__etiqueta"><Tag size={15} /> Categoría</span>
          <div class="pildoras">
            {#each almacen.categoriasUsadas as c (c)}
              <button class="chip chip--pequeno" aria-pressed={filtros.categorias.includes(c)}
                onclick={() => poner({ categorias: alternarEn(filtros.categorias, c) })}>{c}</button>
            {:else}<span class="texto-tenue pequeno">Aún no has puesto categorías.</span>{/each}
          </div>
        </div>
        <div class="panel-filtros__fila">
          <label class="campo">
            <span class="campo__etiqueta">Saga</span>
            <span class="selector">
              <select class="entrada" value={filtros.saga ?? ''} onchange={(e) => poner({ saga: Number(e.currentTarget.value) || null })}>
                <option value="">Todas</option>
                {#each almacen.sagas as s (s.id)}<option value={s.id}>{s.nombre}</option>{/each}
              </select><ChevronDown size={16} />
            </span>
          </label>
          <label class="campo">
            <span class="campo__etiqueta">Lista</span>
            <span class="selector">
              <select class="entrada" value={filtros.lista ?? ''} onchange={(e) => poner({ lista: Number(e.currentTarget.value) || null })}>
                <option value="">Todas</option>
                {#each almacen.listas as l (l.id)}<option value={l.id}>{l.nombre}</option>{/each}
              </select><ChevronDown size={16} />
            </span>
          </label>
          <label class="campo">
            <span class="campo__etiqueta">Valoración mínima: <b class="texto-acento">{filtros.nota ? numero(filtros.nota) : 'cualquiera'}</b></span>
            <input type="range" min="0" max="10" step="0.5" value={filtros.nota} style:--relleno="{filtros.nota * 10}%"
              oninput={(e) => poner({ nota: Number(e.currentTarget.value) })} />
          </label>
          <div class="campo" style="align-content:end">
            <Interruptor activo={filtros.favoritos} texto="Solo favoritos" alCambiar={(v) => poner({ favoritos: v })} />
          </div>
        </div>
      </div>
    {/if}

    <!-- Estados -->
    <div class="pildoras pildoras--desliza estados-biblioteca" role="group" aria-label="Filtrar por estado">
      <button class="chip" aria-pressed={filtros.estado === 'todos'} onclick={() => poner({ estado: 'todos' })}>
        Todos <span class="chip__cuenta">{almacen.juegos.length}</span>
      </button>
      {#each Object.entries(almacen.catalogo.estados) as [clave, info] (clave)}
        {@const Icono = icono(info.icono)}
        <button class="chip" style:--color={info.color} aria-pressed={filtros.estado === clave}
          onclick={() => poner({ estado: filtros.estado === clave ? 'todos' : clave })}>
          <Icono size={15} /> {info.plural} <span class="chip__cuenta">{cuentas[clave] ?? 0}</span>
        </button>
      {/each}
    </div>

    <!-- Filtros puestos -->
    {#if hayFiltros}
      <div class="filtros-puestos" transition:slide={{ duration: dur(200) }}>
        <span class="texto-suave pequeno">{plural(resultado.length, 'juego', 'juegos')} de {almacen.juegos.length}</span>
        {#each filtros.plataformas as p (p)}
          <span class="chip chip--pequeno chip--activo" transition:scale={{ duration: dur(160) }}>{p}
            <button class="chip__quitar" aria-label="Quitar {p}" onclick={() => poner({ plataformas: filtros.plataformas.filter((x) => x !== p) })}><X size={12} /></button></span>
        {/each}
        {#each filtros.categorias as c (c)}
          <span class="chip chip--pequeno chip--activo" transition:scale={{ duration: dur(160) }}>{c}
            <button class="chip__quitar" aria-label="Quitar {c}" onclick={() => poner({ categorias: filtros.categorias.filter((x) => x !== c) })}><X size={12} /></button></span>
        {/each}
        {#if nombreSaga}<span class="chip chip--pequeno chip--activo">Saga: {nombreSaga}<button class="chip__quitar" aria-label="Quitar saga" onclick={() => poner({ saga: null })}><X size={12} /></button></span>{/if}
        {#if nombreLista}<span class="chip chip--pequeno chip--activo">Lista: {nombreLista}<button class="chip__quitar" aria-label="Quitar lista" onclick={() => poner({ lista: null })}><X size={12} /></button></span>{/if}
        {#if filtros.nota}<span class="chip chip--pequeno chip--activo">Nota ≥ {numero(filtros.nota)}<button class="chip__quitar" aria-label="Quitar nota mínima" onclick={() => poner({ nota: 0 })}><X size={12} /></button></span>{/if}
        {#if filtros.favoritos}<span class="chip chip--pequeno chip--activo"><Heart size={13} /> Favoritos<button class="chip__quitar" aria-label="Quitar favoritos" onclick={() => poner({ favoritos: false })}><X size={12} /></button></span>{/if}
        <button class="boton boton--fantasma boton--pequeno" onclick={quitarFiltros}><FunnelX size={15} /> Quitar filtros</button>
      </div>
    {/if}

    <!-- Resultados -->
    {#if !resultado.length}
      <Vacio icono={Search} titulo="Ningún juego coincide" texto="Prueba con otra búsqueda o quita algún filtro.">
        <button class="boton" onclick={quitarFiltros}><FunnelX size={17} /> Quitar filtros</button>
      </Vacio>
    {:else if filtros.vista === 'portadas'}
      <div class="rejilla-juegos" in:fade={{ duration: dur(200) }}>
        {#each elementos as el (el.clave)}
          <div class:grupo-letra={!!el.letra} class="celda-rejilla" animate:flip={{ duration: animar ? dur(320) : 0 }}
            in:scale={{ start: 0.94, duration: animar ? dur(260) : 0 }} out:fade={{ duration: animar ? dur(140) : 0 }}>
            {#if el.letra}
              {el.letra}<small>{el.cuenta}</small>
            {:else if el.juego}
              <TarjetaJuego juego={el.juego} {seleccionando} seleccionado={seleccion.has(el.juego.id)} onseleccionar={seleccionar}
                ancho={almacen.ajustes.tamano_portadas === 'grande' ? 480 : 320} />
            {/if}
          </div>
        {/each}
      </div>
    {:else if filtros.vista === 'lista'}
      <div class="panel panel--sin-relleno">
        <div class="filas">
          {#each resultado as juego (juego.id)}
            <div animate:flip={{ duration: animar ? dur(280) : 0 }} in:fade={{ duration: animar ? dur(180) : 0 }} class="fila-seleccionable"
              class:fila-seleccionable--marcada={seleccion.has(juego.id)}>
              {#if seleccionando}
                <button class="marca-fila" aria-pressed={seleccion.has(juego.id)} aria-label="Marcar {juego.nombre}"
                  onclick={(e) => seleccionar(juego.id, e)}><SquareCheck size={18} /></button>
              {/if}
              <FilaJuego {juego} onabrir={seleccionando ? () => seleccionar(juego.id, new MouseEvent('click')) : undefined}>
                {#snippet extra()}
                  <ChipEstado estado={juego.estado} />
                  {#if juego.favorito}<Heart size={15} fill="#FF5D8F" color="#FF5D8F" />{/if}
                  <span class="fila-juego__nota">{juego.valoracion !== null ? numero(juego.valoracion) : ''}</span>
                {/snippet}
              </FilaJuego>
            </div>
          {/each}
        </div>
      </div>
    {:else}
      <TablaJuegos juegos={resultado} />
    {/if}
  {/if}
</div>

<!-- Barra de acciones de la selección múltiple -->
{#if seleccionando}
  <div class="barra-seleccion" transition:fly={{ y: 80, duration: dur(320) }} role="toolbar" aria-label="Acciones para los juegos marcados">
    <span class="barra-seleccion__cuenta"><b>{seleccion.size}</b> {seleccion.size === 1 ? 'marcado' : 'marcados'}</span>
    <button class="boton boton--fantasma boton--pequeno" onclick={() => (seleccion.size === resultado.length ? seleccion.clear() : resultado.forEach((j) => seleccion.add(j.id)))}>
      {seleccion.size === resultado.length ? 'Ninguno' : 'Todos'}
    </button>
    <span class="barra-seleccion__separador"></span>
    <Desplegable clase="boton boton--pequeno" desactivado={!seleccion.size} titulo="Cambiar estado">
      {#snippet boton()}<Rows3 size={16} /> Estado <ChevronDown size={14} />{/snippet}
      {#snippet children(cerrar)}
        {#each Object.entries(almacen.catalogo.estados) as [clave, info] (clave)}
          <button class="menu-flotante__opcion" onclick={() => { cerrar(); enLote('estado', clave, `${plural(seleccion.size, 'juego', 'juegos')} → ${info.nombre}`); }}>
            <span class="punto" style:background={info.color}></span>{info.nombre}
          </button>
        {/each}
      {/snippet}
    </Desplegable>
    <Desplegable clase="boton boton--pequeno" desactivado={!seleccion.size} titulo="Poner plataforma">
      {#snippet boton()}<Monitor size={16} /> <span class="solo-escritorio">Plataforma</span> <ChevronDown size={14} />{/snippet}
      {#snippet children(cerrar)}
        {#each almacen.catalogo.plataformas as p (p)}
          <button class="menu-flotante__opcion" onclick={() => { cerrar(); enLote('plataforma', p); }}>{p}</button>
        {/each}
      {/snippet}
    </Desplegable>
    <Desplegable clase="boton boton--pequeno" desactivado={!seleccion.size} titulo="Añadir categoría">
      {#snippet boton()}<Tag size={16} /> <span class="solo-escritorio">Categoría</span> <ChevronDown size={14} />{/snippet}
      {#snippet children(cerrar)}
        {#each almacen.catalogo.categorias as c (c)}
          <button class="menu-flotante__opcion" onclick={() => { cerrar(); enLote('categoria', c, `Categoría «${c}» añadida`); }}>{c}</button>
        {/each}
      {/snippet}
    </Desplegable>
    <button class="boton boton--pequeno" disabled={!seleccion.size} onclick={() => enLote('favorito', true, 'Marcados como favoritos')} title="Marcar como favoritos">
      <Heart size={16} /><span class="solo-escritorio">Favoritos</span>
    </button>
    <button class="boton boton--pequeno" disabled={!seleccion.size} onclick={() => anadirALista([...seleccion])} title="Añadir a una lista">
      <ListPlus size={16} /><span class="solo-escritorio">A una lista</span>
    </button>
    <button class="boton boton--pequeno boton--peligro" disabled={!seleccion.size} onclick={() => enLote('papelera', undefined, 'Enviados a la papelera')} title="Enviar a la papelera">
      <Trash size={16} />
    </button>
    <button class="boton boton--fantasma boton--pequeno boton--icono" aria-label="Terminar selección" onclick={terminarSeleccion}><X size={18} /></button>
  </div>
{/if}
