<!--
  Vista Tabla de la Biblioteca: como una hoja de cálculo. Cada celda se guarda sola al cambiarla
  (al salir de la casilla o pulsar Enter), y se marca en verde un momento para confirmarlo.
-->
<script lang="ts">
  import { Heart } from '@lucide/svelte';
  import Portada from './Portada.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { ui } from '../lib/ui.svelte';
  import { abrirFicha } from '../lib/acciones';
  import type { DatosJuego, Juego } from '../tipos';

  let { juegos }: { juegos: Juego[] } = $props();
  let guardada = $state<string | null>(null);

  async function guardar(juego: Juego, campo: keyof DatosJuego, valor: unknown, celda: string) {
    if ((juego as unknown as Record<string, unknown>)[campo] === valor) return;
    try {
      if (campo === 'estado') await almacen.cambiarEstado(juego.id, String(valor));
      else await almacen.editarJuego(juego.id, { [campo]: valor } as Partial<DatosJuego>);
      guardada = celda;
      setTimeout(() => guardada === celda && (guardada = null), 900);
    } catch (error) {
      ui.error(error);
    }
  }

  function texto(valor: string) {
    return valor.trim() || null;
  }
  function numeroO(valor: string, decimal = false) {
    if (!valor.trim()) return null;
    const n = decimal ? Number(valor.replace(',', '.')) : parseInt(valor, 10);
    return Number.isFinite(n) ? n : null;
  }
  function enter(evento: KeyboardEvent) {
    if (evento.key === 'Enter') (evento.currentTarget as HTMLElement).blur();
  }
</script>

<div class="tabla-contenedor">
  <table class="tabla-juegos">
    <thead>
      <tr>
        <th class="tabla-juegos__mini"><span class="solo-lector">Portada</span></th>
        <th>Nombre</th><th>Estado</th><th>Plataforma</th><th>Año</th><th>Compañía</th><th>Nota</th><th><span class="solo-lector">Favorito</span>♥</th>
      </tr>
    </thead>
    <tbody>
      {#each juegos as juego (juego.id)}
        {@const plataformas = juego.plataforma && !almacen.catalogo.plataformas.includes(juego.plataforma)
          ? [...almacen.catalogo.plataformas, juego.plataforma] : almacen.catalogo.plataformas}
        <tr>
          <td class="tabla-juegos__mini">
            <button onclick={() => abrirFicha(juego.id)} aria-label="Abrir {juego.nombre}"><Portada {juego} ancho={160} /></button>
          </td>
          <td class:guardada={guardada === `${juego.id}-nombre`}>
            <input class="celda celda--nombre" value={juego.nombre} aria-label="Nombre" onkeydown={enter}
              onchange={(e) => { const v = e.currentTarget.value.trim(); if (v) guardar(juego, 'nombre', v, `${juego.id}-nombre`); else e.currentTarget.value = juego.nombre; }} />
          </td>
          <td class:guardada={guardada === `${juego.id}-estado`}>
            <select class="celda" value={juego.estado} aria-label="Estado" style:color={almacen.estado(juego.estado).color}
              onchange={(e) => guardar(juego, 'estado', e.currentTarget.value, `${juego.id}-estado`)}>
              {#each Object.entries(almacen.catalogo.estados) as [clave, info] (clave)}
                <option value={clave}>{info.nombre}</option>
              {/each}
            </select>
          </td>
          <td class:guardada={guardada === `${juego.id}-plataforma`}>
            <select class="celda" value={juego.plataforma ?? ''} aria-label="Plataforma"
              onchange={(e) => guardar(juego, 'plataforma', texto(e.currentTarget.value), `${juego.id}-plataforma`)}>
              <option value="">—</option>
              {#each plataformas as p (p)}<option value={p}>{p}</option>{/each}
            </select>
          </td>
          <td class:guardada={guardada === `${juego.id}-anio`}>
            <input class="celda celda--corta" inputmode="numeric" value={juego.anio ?? ''} aria-label="Año" onkeydown={enter}
              onchange={(e) => guardar(juego, 'anio', numeroO(e.currentTarget.value), `${juego.id}-anio`)} />
          </td>
          <td class:guardada={guardada === `${juego.id}-compania`}>
            <input class="celda" value={juego.compania ?? ''} aria-label="Compañía" onkeydown={enter}
              onchange={(e) => guardar(juego, 'compania', texto(e.currentTarget.value), `${juego.id}-compania`)} />
          </td>
          <td class:guardada={guardada === `${juego.id}-valoracion`}>
            <input class="celda celda--corta" inputmode="decimal" value={juego.valoracion ?? ''} aria-label="Nota" onkeydown={enter}
              onchange={(e) => {
                const v = numeroO(e.currentTarget.value, true);
                if (v !== null && (v < 0 || v > 10)) { ui.avisar('La nota va de 0 a 10', { tipo: 'error' }); e.currentTarget.value = String(juego.valoracion ?? ''); return; }
                guardar(juego, 'valoracion', v, `${juego.id}-valoracion`);
              }} />
          </td>
          <td>
            <button class="celda-fav" class:activo={juego.favorito} aria-label="Favorito" aria-pressed={juego.favorito}
              onclick={() => guardar(juego, 'favorito', !juego.favorito, `${juego.id}-fav`)}>
              <Heart size={17} fill={juego.favorito ? 'currentColor' : 'none'} />
            </button>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>
