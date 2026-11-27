<!--
  Personalizar: estilo, tema, color, imagen de fondo, qué se ve en Inicio y otras opciones.
  Todo se guarda en el servidor, así es igual en todos tus aparatos.
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Check, ChevronDown, House, Image, Minus, Monitor, Moon, Palette, Plus, RotateCcw, Settings2, Sun, Target } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import Segmentado from '../componentes/Segmentado.svelte';
  import Interruptor from '../componentes/Interruptor.svelte';
  import ElegirImagen from '../componentes/ElegirImagen.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { cambiarAspecto } from '../lib/acciones';
  import type { Ajustes } from '../tipos';

  let { idModal, seccion = '' }: { idModal: number; seccion?: string } = $props();
  const a = $derived(almacen.ajustes);
  const temaVisto = $derived(document.documentElement.dataset.tema ?? 'oscuro');

  async function guardar(cambios: Partial<Ajustes>) {
    try {
      await almacen.cambiarAjustes(cambios);
    } catch (error) {
      ui.error(error);
    }
  }

  // Los deslizadores guardan un momento después de soltarlos (para no hacer 50 peticiones)
  let temporizadores: Record<string, ReturnType<typeof setTimeout>> = {};
  function guardarLuego(cambios: Partial<Ajustes>) {
    Object.assign(almacen.ajustes, cambios);
    const clave = Object.keys(cambios).join();
    clearTimeout(temporizadores[clave]);
    temporizadores[clave] = setTimeout(() => guardar(cambios), 400);
  }

  async function restablecer() {
    const ok = await ui.confirmar({ titulo: '¿Volver a los ajustes de fábrica?', texto: 'Estilo, tema, colores, fondo y opciones de Inicio volverán a como venían. Tus juegos no se tocan.', boton: 'Restablecer' });
    if (!ok) return;
    try {
      await almacen.restablecerAjustes();
      ui.avisar('Ajustes restablecidos');
    } catch (error) {
      ui.error(error);
    }
  }

  onMount(() => {
    if (seccion) document.getElementById(`personalizar-${seccion}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
</script>

<Modal {idModal} titulo="Personalizar" ancho="media" clase="modal--personalizar">
  <div class="personalizar">
    <section>
      <h3 class="personalizar__titulo"><Palette size={17} /> Estilo</h3>
      <div class="estilos">
        {#each Object.entries(almacen.catalogo.estilos) as [clave, estilo] (clave)}
          <button class="estilo" aria-pressed={a.estilo === clave} onclick={(e) => cambiarAspecto({ estilo: clave }, e)}>
            <span class="muestra-estilo" data-muestra={clave} data-muestra-tema={temaVisto}>
              <i></i><i></i><i></i><b></b>
            </span>
            <span class="estilo__nombre">{estilo.nombre}{#if a.estilo === clave}<Check size={15} />{/if}</span>
            <small>{temaVisto === 'claro' ? estilo.claro : estilo.oscuro}</small>
          </button>
        {/each}
      </div>
    </section>

    <section>
      <h3 class="personalizar__titulo"><Moon size={17} /> Tema</h3>
      <Segmentado bloque valor={a.tema} etiqueta="Tema"
        opciones={[{ valor: 'oscuro', texto: 'Oscuro', icono: Moon }, { valor: 'claro', texto: 'Claro', icono: Sun }, { valor: 'sistema', texto: 'Automático', icono: Monitor }]}
        alCambiar={(v, e) => cambiarAspecto({ tema: v }, e)} />
      {#if a.tema === 'sistema'}<p class="texto-tenue pequeno" style="margin-top: 8px">Sigue el modo claro u oscuro de tu móvil u ordenador.</p>{/if}
    </section>

    {#if a.estilo === 'moderno'}
      <section>
        <h3 class="personalizar__titulo">Color de acento</h3>
        <div class="acentos">
          {#each Object.entries(almacen.catalogo.acentos) as [clave, acento] (clave)}
            <button class="acento" style:--muestra={acento.color} aria-pressed={a.acento === clave} title={acento.nombre}
              onclick={(e) => cambiarAspecto({ acento: clave }, e)}>
              <span>{#if a.acento === clave}<Check size={16} strokeWidth={3} />{/if}</span>{acento.nombre}
            </button>
          {/each}
        </div>
      </section>
    {:else}
      <p class="texto-tenue pequeno">En el estilo {almacen.catalogo.estilos[a.estilo]?.nombre} los colores van de serie: {temaVisto === 'claro' ? almacen.catalogo.estilos[a.estilo]?.claro : almacen.catalogo.estilos[a.estilo]?.oscuro}</p>
    {/if}

    <section>
      <h3 class="personalizar__titulo"><Image size={17} /> Imagen de fondo</h3>
      <ElegirImagen ruta={a.fondo_imagen} tipo="fondos" forma="ancha" alCambiar={(ruta) => guardar({ fondo_imagen: ruta })} />
      {#if a.fondo_imagen}
        <div class="personalizar__deslizadores">
          <label class="campo">
            <span class="campo__etiqueta">Oscurecer: {a.fondo_oscurecer} %</span>
            <input type="range" min="0" max="95" step="5" value={a.fondo_oscurecer} style:--relleno="{(a.fondo_oscurecer / 95) * 100}%"
              oninput={(e) => guardarLuego({ fondo_oscurecer: Number(e.currentTarget.value) })} />
          </label>
          <label class="campo">
            <span class="campo__etiqueta">Desenfoque: {a.fondo_desenfoque} px</span>
            <input type="range" min="0" max="30" step="1" value={a.fondo_desenfoque} style:--relleno="{(a.fondo_desenfoque / 30) * 100}%"
              oninput={(e) => guardarLuego({ fondo_desenfoque: Number(e.currentTarget.value) })} />
          </label>
        </div>
      {/if}
    </section>

    <section>
      <h3 class="personalizar__titulo"><House size={17} /> Página de Inicio</h3>
      <div class="pila" style="--hueco: 8px">
        <Interruptor activo={a.inicio_marcador} texto="Cifras" ayuda="Completados, nota media, esperando turno…" alCambiar={(v) => guardar({ inicio_marcador: v })} />
        <Interruptor activo={a.inicio_cola} texto="Tu cola" ayuda="Tus pendientes en orden." alCambiar={(v) => guardar({ inicio_cola: v })} />
        <Interruptor activo={a.inicio_completados} texto="Últimos completados" alCambiar={(v) => guardar({ inicio_completados: v })} />
        <Interruptor activo={a.inicio_actividad} texto="Actividad reciente" ayuda="Lo último que has hecho." alCambiar={(v) => guardar({ inicio_actividad: v })} />
      </div>
    </section>

    <section id="personalizar-reto">
      <h3 class="personalizar__titulo"><Target size={17} /> Reto anual</h3>
      <p class="texto-tenue pequeno" style="margin-bottom: 10px">¿Cuántos juegos quieres completar este año? Pon 0 para no tener reto.</p>
      <div class="contador-numero">
        <button class="boton boton--icono" aria-label="Uno menos" onclick={() => guardarLuego({ reto_anual: Math.max(0, a.reto_anual - 1) })}><Minus size={17} /></button>
        <input class="entrada" type="number" min="0" max="999" value={a.reto_anual} aria-label="Juegos del reto"
          onchange={(e) => guardar({ reto_anual: Math.max(0, Math.min(999, Number(e.currentTarget.value) || 0)) })} />
        <button class="boton boton--icono" aria-label="Uno más" onclick={() => guardarLuego({ reto_anual: Math.min(999, a.reto_anual + 1) })}><Plus size={17} /></button>
      </div>
    </section>

    <section>
      <h3 class="personalizar__titulo"><Settings2 size={17} /> Más opciones</h3>
      <div class="pila" style="--hueco: 14px">
        <div class="campo">
          <span class="campo__etiqueta">Tamaño de las portadas</span>
          <Segmentado valor={a.tamano_portadas} etiqueta="Tamaño de las portadas"
            opciones={Object.entries(almacen.catalogo.tamanos_portada).map(([valor, texto]) => ({ valor, texto }))}
            alCambiar={(v) => guardar({ tamano_portadas: v })} />
        </div>
        <Interruptor activo={a.animaciones} texto="Animaciones y transiciones" ayuda="Apágalas si tu móvil va justo o prefieres que todo sea instantáneo."
          alCambiar={(v) => guardar({ animaciones: v })} />
        <label class="campo">
          <span class="campo__etiqueta">Al abrir Playlog, ir a</span>
          <span class="selector">
            <select class="entrada" value={a.pagina_inicial} onchange={(e) => guardar({ pagina_inicial: e.currentTarget.value })}>
              {#each Object.entries(almacen.catalogo.paginas) as [clave, nombre] (clave)}<option value={clave}>{nombre}</option>{/each}
            </select><ChevronDown size={16} />
          </span>
        </label>
      </div>
    </section>
  </div>
  {#snippet pie()}
    <button class="boton boton--fantasma" onclick={restablecer} style="margin-right:auto"><RotateCcw size={16} /> Restablecer</button>
    <span class="texto-tenue pequeno solo-escritorio">Playlog {almacen.app.version}</span>
    <button class="boton boton--primario" onclick={() => ui.cerrar(idModal)}>Hecho</button>
  {/snippet}
</Modal>
