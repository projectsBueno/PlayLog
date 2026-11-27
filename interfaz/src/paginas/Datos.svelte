<!-- DATOS: exportar, importar, copias de seguridad, papelera, mantenimiento, añadir en bloque y conectar el móvil. -->
<script lang="ts">
  import { fade } from 'svelte/transition';
  import { ArrowLeftRight, DatabaseBackup, ListPlus, Smartphone, Trash, Wrench } from '@lucide/svelte';
  import Cabecera from '../componentes/Cabecera.svelte';
  import Pestanas from '../componentes/Pestanas.svelte';
  import ExportarImportar from './datos/ExportarImportar.svelte';
  import Copias from './datos/Copias.svelte';
  import Papelera from './datos/Papelera.svelte';
  import Mantenimiento from './datos/Mantenimiento.svelte';
  import Bloque from './datos/Bloque.svelte';
  import Conectar from './datos/Conectar.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { rutas } from '../lib/rutas.svelte';
  import { dur } from '../lib/movimiento.svelte';

  type Pestana = 'importar' | 'copias' | 'papelera' | 'mantenimiento' | 'bloque' | 'movil';
  const VALIDAS: Pestana[] = ['importar', 'copias', 'papelera', 'mantenimiento', 'bloque', 'movil'];
  const pestana = $derived((VALIDAS as string[]).includes(rutas.consulta.get('pestana') ?? '') ? (rutas.consulta.get('pestana') as Pestana) : 'importar');
</script>

<Cabecera titulo="Tus datos" antetitulo="Copias, importación y papelera"
  texto="Todo se guarda en el ordenador donde se ejecuta Playlog. Aquí puedes sacarlo, copiarlo, recuperar lo borrado o cargar juegos en bloque." />

<Pestanas
  pestanas={[
    { valor: 'importar', texto: 'Exportar e importar', icono: ArrowLeftRight },
    { valor: 'copias', texto: 'Copias de seguridad', icono: DatabaseBackup },
    { valor: 'papelera', texto: 'Papelera', icono: Trash, cuenta: almacen.papelera },
    { valor: 'mantenimiento', texto: 'Mantenimiento', icono: Wrench },
    { valor: 'bloque', texto: 'Añadir en bloque', icono: ListPlus },
    { valor: 'movil', texto: 'Conectar el móvil', icono: Smartphone },
  ]}
  valor={pestana}
  alCambiar={(v) => rutas.ponerConsulta({ pestana: v === 'importar' ? null : v })}
/>

<div class="seccion" style="margin-top: 24px">
  {#key pestana}
    <div in:fade={{ duration: dur(200) }}>
      {#if pestana === 'importar'}<ExportarImportar />
      {:else if pestana === 'copias'}<Copias />
      {:else if pestana === 'papelera'}<Papelera />
      {:else if pestana === 'mantenimiento'}<Mantenimiento />
      {:else if pestana === 'bloque'}<Bloque />
      {:else}<Conectar />{/if}
    </div>
  {/key}
</div>
