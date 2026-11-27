<!--
  Añadir o editar un juego. Arriba, un buscador de Wikidata: al elegir un resultado se rellenan
  los campos que estén vacíos (lo que ya hayas escrito no se toca) y se iluminan un momento.
-->
<script lang="ts">
  import { untrack } from 'svelte';
  import { slide, fade } from 'svelte/transition';
  import { ChevronDown, CircleExclamationPoint, Heart, Save, Search, Sparkles, X } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import ElegirImagen from '../componentes/ElegirImagen.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { api } from '../lib/api';
  import { dur } from '../lib/movimiento.svelte';
  import { icono } from '../lib/iconos';
  import { abrirFicha } from '../lib/acciones';
  import { normalizar, numero } from '../lib/formato';
  import type { DatosJuego, FichaWikidata } from '../tipos';

  let { idModal, id, inicial = {} }: { idModal: number; id?: number; inicial?: Partial<DatosJuego> } = $props();

  // La ventana se abre para un juego concreto: sus datos se leen UNA vez, al abrirla ("untrack" = sin seguir cambios)
  const existente = untrack(() => (id ? almacen.porId.get(id) : undefined));
  const editando = !!existente;
  const desde = untrack(() => inicial);

  let datos = $state<DatosJuego>({
    nombre: existente?.nombre ?? desde.nombre ?? '',
    estado: existente?.estado ?? desde.estado ?? 'pendiente',
    plataforma: existente?.plataforma ?? desde.plataforma ?? null,
    compania: existente?.compania ?? null,
    anio: existente?.anio ?? null,
    categorias: [...(existente?.categorias ?? [])],
    valoracion: existente?.valoracion ?? null,
    favorito: existente?.favorito ?? false,
    descripcion: existente?.descripcion ?? null,
    foto: existente?.foto ?? null,
  });
  let conNota = $state(datos.valoracion !== null);
  let notaTemporal = $state(datos.valoracion ?? 7.5);
  let guardando = $state(false);
  let error = $state('');
  let iluminados = $state<string[]>([]);

  const plataformas = $derived(datos.plataforma && !almacen.catalogo.plataformas.includes(datos.plataforma)
    ? [...almacen.catalogo.plataformas, datos.plataforma] : almacen.catalogo.plataformas);
  const categorias = $derived([...almacen.catalogo.categorias, ...datos.categorias.filter((c) => !almacen.catalogo.categorias.includes(c))]);

  // Aviso si ya tienes un juego con ese nombre
  const duplicados = $derived.by(() => {
    const n = normalizar(datos.nombre);
    if (n.length < 2) return [];
    return almacen.juegos.filter((j) => j.id !== id && normalizar(j.nombre) === n);
  });

  // --- Wikidata ---
  let buscarAbierto = $state(!editando);
  let consulta = $state(editando ? (existente?.nombre ?? '') : '');
  let resultados = $state<FichaWikidata[]>([]);
  let buscando = $state(false);
  let errorWikidata = $state('');
  let temporizador: ReturnType<typeof setTimeout>;
  let ultimaBusqueda = 0;

  function alEscribirConsulta(valor: string) {
    consulta = valor;
    clearTimeout(temporizador);
    if (valor.trim().length < 3) {
      resultados = [];
      return;
    }
    temporizador = setTimeout(() => buscarWikidata(valor.trim()), 450);
  }

  async function buscarWikidata(texto: string) {
    const numeroBusqueda = ++ultimaBusqueda;
    buscando = true;
    errorWikidata = '';
    try {
      const r = await api.get<FichaWikidata[]>(`/api/wikidata?q=${encodeURIComponent(texto)}&limite=6`);
      if (numeroBusqueda === ultimaBusqueda) resultados = r;
    } catch (e) {
      if (numeroBusqueda === ultimaBusqueda) errorWikidata = e instanceof Error ? e.message : String(e);
    } finally {
      if (numeroBusqueda === ultimaBusqueda) buscando = false;
    }
  }

  function aplicarFicha(ficha: FichaWikidata) {
    const rellenados: string[] = [];
    if (!datos.nombre.trim()) { datos.nombre = ficha.nombre; rellenados.push('nombre'); }
    if (!datos.anio && ficha.anio) { datos.anio = ficha.anio; rellenados.push('anio'); }
    if (!datos.compania && ficha.compania) { datos.compania = ficha.compania; rellenados.push('compania'); }
    if (!datos.categorias.length && ficha.categorias.length) { datos.categorias = [...ficha.categorias]; rellenados.push('categorias'); }
    if (!datos.plataforma && ficha.plataformas.length === 1) { datos.plataforma = ficha.plataformas[0]; rellenados.push('plataforma'); }
    resultados = [];
    buscarAbierto = false;
    iluminados = rellenados;
    setTimeout(() => (iluminados = []), 1600);
    ui.avisar(rellenados.length ? `Rellenado con Wikidata: ${rellenados.length} ${rellenados.length === 1 ? 'campo' : 'campos'}` : 'Tu ficha ya tenía esos datos', { icono: 'sparkles', tipo: 'info' });
  }

  function alternarCategoria(c: string) {
    datos.categorias = datos.categorias.includes(c) ? datos.categorias.filter((x) => x !== c) : [...datos.categorias, c];
  }

  async function guardar(evento?: Event) {
    evento?.preventDefault();
    error = '';
    if (!datos.nombre.trim()) {
      error = 'El juego necesita un nombre.';
      return;
    }
    if (datos.anio && (datos.anio < almacen.catalogo.limites.anio_minimo || datos.anio > almacen.catalogo.limites.anio_maximo)) {
      error = `El año tiene que estar entre ${almacen.catalogo.limites.anio_minimo} y ${almacen.catalogo.limites.anio_maximo}.`;
      return;
    }
    guardando = true;
    const envio: DatosJuego = { ...datos, nombre: datos.nombre.trim(), valoracion: conNota ? Number(notaTemporal) : null,
      anio: datos.anio ? Number(datos.anio) : null,
      compania: datos.compania?.trim() || null, descripcion: datos.descripcion?.trim() || null };
    try {
      if (editando && id) {
        const { estado, ...resto } = envio;
        await almacen.editarJuego(id, resto);
        if (estado !== existente?.estado) await almacen.cambiarEstado(id, estado);
        await ui.cerrar(idModal);
        ui.avisar('Cambios guardados');
      } else {
        const juego = await almacen.crearJuego(envio);
        await ui.cerrar(idModal);
        ui.avisar(`«${juego.nombre}» añadido a ${almacen.estado(juego.estado).plural.toLowerCase()}`, {
          accion: { texto: 'Ver ficha', hacer: () => abrirFicha(juego.id) },
        });
      }
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
    } finally {
      guardando = false;
    }
  }

  let formulario: HTMLFormElement | undefined = $state();
  function teclas(evento: KeyboardEvent) {
    // Ctrl + Intro (o Cmd + Intro en Mac) guarda, si estás escribiendo dentro de este formulario
    if ((evento.ctrlKey || evento.metaKey) && evento.key === 'Enter' && formulario?.contains(evento.target as Node)) guardar(evento);
  }
</script>

<svelte:window onkeydown={teclas} />

<Modal {idModal} titulo={editando ? 'Editar ficha' : 'Añadir juego'} ancho="ancha" clase="modal--formulario">
  <form class="formulario-juego" onsubmit={guardar} bind:this={formulario} id="formulario-juego-{idModal}">
    <!-- Buscador de Wikidata -->
    <div class="wikidata" class:wikidata--abierto={buscarAbierto}>
      <button type="button" class="wikidata__cabecera" onclick={() => (buscarAbierto = !buscarAbierto)} aria-expanded={buscarAbierto}>
        <Sparkles size={17} />
        <span><b>Rellenar con Wikidata</b> <small>Busca el juego y se completan solos el año, la compañía, las categorías…</small></span>
        <ChevronDown size={17} />
      </button>
      {#if buscarAbierto}
        <div class="wikidata__cuerpo" transition:slide={{ duration: dur(240) }}>
          <div class="buscador">
            <Search size={18} />
            <input class="entrada" type="search" placeholder="Escribe el nombre del juego…" value={consulta}
              oninput={(e) => alEscribirConsulta(e.currentTarget.value)}
              onkeydown={(e) => { if (e.key === 'Enter') { e.preventDefault(); if (consulta.trim().length >= 2) buscarWikidata(consulta.trim()); } }} />
          </div>
          {#if buscando}
            <div class="wikidata__resultados">{#each Array(3) as _}<div class="esqueleto" style="height: 52px"></div>{/each}</div>
          {:else if errorWikidata}
            <p class="campo__error">{errorWikidata}</p>
          {:else if resultados.length}
            <div class="wikidata__resultados" in:fade={{ duration: dur(160) }}>
              {#each resultados as r (r.id)}
                <button type="button" class="resultado-wikidata" onclick={() => aplicarFicha(r)}>
                  <b>{r.nombre}{#if r.anio}<span class="texto-acento"> · {r.anio}</span>{/if}</b>
                  <small>{[r.desarrolladoras.slice(0, 2).join(', '), r.plataformas_originales.slice(0, 4).join(', ')].filter(Boolean).join(' — ') || r.descripcion}</small>
                </button>
              {/each}
            </div>
          {:else if consulta.trim().length >= 3}
            <p class="texto-tenue pequeno">Sin resultados para «{consulta}».</p>
          {/if}
        </div>
      {/if}
    </div>

    <div class="formulario-juego__cuerpo">
      <div class="formulario-juego__imagen">
        <ElegirImagen bind:ruta={datos.foto} nombre={datos.nombre} />
      </div>

      <div class="formulario-juego__campos">
        <label class="campo" class:iluminado={iluminados.includes('nombre')}>
          <span class="campo__etiqueta">Nombre *</span>
          <input class="entrada entrada--grande" bind:value={datos.nombre} maxlength={almacen.catalogo.limites.nombre}
            placeholder="Ej.: Hollow Knight: Silksong" required />
          {#if duplicados.length}
            <span class="aviso-campo" transition:slide={{ duration: dur(180) }}>
              <CircleExclamationPoint size={15} /> Ya tienes «{duplicados[0].nombre}»{duplicados[0].plataforma ? ` en ${duplicados[0].plataforma}` : ''}.
              Puedes guardarlo igualmente (por ejemplo, si es otra plataforma).
            </span>
          {/if}
        </label>

        <div class="campo">
          <span class="campo__etiqueta">Estado</span>
          <div class="pildoras">
            {#each Object.entries(almacen.catalogo.estados) as [clave, info] (clave)}
              {@const Icono = icono(info.icono)}
              <button type="button" class="chip chip--pequeno" style:--color={info.color} aria-pressed={datos.estado === clave}
                title={info.ayuda} onclick={() => (datos.estado = clave)}><Icono size={14} /> {info.nombre}</button>
            {/each}
          </div>
        </div>

        <div class="formulario-juego__fila">
          <label class="campo" class:iluminado={iluminados.includes('plataforma')}>
            <span class="campo__etiqueta">Plataforma</span>
            <span class="selector">
              <select class="entrada" bind:value={datos.plataforma}>
                <option value={null}>Sin indicar</option>
                {#each plataformas as p (p)}<option value={p}>{p}</option>{/each}
              </select><ChevronDown size={16} />
            </span>
          </label>
          <label class="campo" class:iluminado={iluminados.includes('anio')}>
            <span class="campo__etiqueta">Año de lanzamiento</span>
            <input class="entrada" type="number" inputmode="numeric" min={almacen.catalogo.limites.anio_minimo} max={almacen.catalogo.limites.anio_maximo}
              bind:value={datos.anio} placeholder="2024" />
          </label>
        </div>

        <label class="campo" class:iluminado={iluminados.includes('compania')}>
          <span class="campo__etiqueta">Compañía</span>
          <input class="entrada" bind:value={datos.compania} maxlength="120" placeholder="Quién lo ha hecho (desarrolladora o editora)" />
        </label>

        <div class="campo" class:iluminado={iluminados.includes('categorias')}>
          <span class="campo__etiqueta">Categorías</span>
          <div class="pildoras">
            {#each categorias as c (c)}
              <button type="button" class="chip chip--pequeno" aria-pressed={datos.categorias.includes(c)} onclick={() => alternarCategoria(c)}>{c}</button>
            {/each}
          </div>
        </div>

        <div class="campo">
          <div class="fila fila--entre">
            <span class="campo__etiqueta">Tu valoración</span>
            <label class="interruptor" style="min-height: 0">
              <input type="checkbox" bind:checked={conNota} />
              <span class="interruptor__pista" aria-hidden="true"></span>
              <span class="interruptor__texto pequeno">{conNota ? 'Con nota' : 'Sin nota'}</span>
            </label>
          </div>
          {#if conNota}
            <div class="control-nota" transition:slide={{ duration: dur(200) }}>
              <span class="control-nota__numero">{numero(notaTemporal)}</span>
              <input type="range" min="0" max="10" step="0.5" bind:value={notaTemporal} style:--relleno="{notaTemporal * 10}%" aria-label="Valoración" />
            </div>
          {/if}
        </div>

        <label class="campo">
          <span class="campo__etiqueta">Tus notas</span>
          <textarea class="entrada" bind:value={datos.descripcion} rows="3" maxlength={almacen.catalogo.limites.notas}
            placeholder="Qué te ha parecido, trucos, con quién lo juegas…"></textarea>
        </label>

        <button type="button" class="boton boton--pequeno" class:boton--acento={datos.favorito} style="justify-self:start"
          aria-pressed={datos.favorito} onclick={() => (datos.favorito = !datos.favorito)}>
          <Heart size={16} fill={datos.favorito ? 'currentColor' : 'none'} /> {datos.favorito ? 'Es uno de tus favoritos' : 'Marcar como favorito'}
        </button>
      </div>
    </div>
    {#if error}<p class="campo__error temblar" role="alert">{error}</p>{/if}
  </form>

  {#snippet pie()}
    <span class="texto-tenue pequeno solo-escritorio" style="margin-right:auto">Ctrl + Enter para guardar</span>
    <button class="boton boton--fantasma" type="button" onclick={() => ui.cerrar(idModal)}><X size={17} /> Cancelar</button>
    <button class="boton boton--primario" class:cargando={guardando} type="submit" form="formulario-juego-{idModal}">
      <Save size={17} /> {editando ? 'Guardar cambios' : 'Añadir a la biblioteca'}
    </button>
  {/snippet}
</Modal>
