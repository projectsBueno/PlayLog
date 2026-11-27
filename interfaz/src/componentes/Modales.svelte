<!-- Dibuja las ventanas abiertas (una encima de otra), según lo que haya en ui.modales. -->
<script lang="ts">
  import type { Component } from 'svelte';
  import { ui, type TipoModal } from '../lib/ui.svelte';
  import FichaJuego from '../dialogos/FichaJuego.svelte';
  import FormularioJuego from '../dialogos/FormularioJuego.svelte';
  import Completar from '../dialogos/Completar.svelte';
  import Sorteo from '../dialogos/Sorteo.svelte';
  import FichaSaga from '../dialogos/FichaSaga.svelte';
  import FormularioSaga from '../dialogos/FormularioSaga.svelte';
  import FichaLista from '../dialogos/FichaLista.svelte';
  import FormularioLista from '../dialogos/FormularioLista.svelte';
  import Confirmar from '../dialogos/Confirmar.svelte';
  import Personalizar from '../dialogos/Personalizar.svelte';
  import ConectarModal from '../dialogos/ConectarModal.svelte';
  import Atajos from '../dialogos/Atajos.svelte';
  import PaletaComandos from '../dialogos/PaletaComandos.svelte';
  import Mas from '../dialogos/Mas.svelte';
  import AnadirALista from '../dialogos/AnadirALista.svelte';

  const COMPONENTES: Record<TipoModal, Component<any>> = {
    juego: FichaJuego,
    'formulario-juego': FormularioJuego,
    completar: Completar,
    sorteo: Sorteo,
    saga: FichaSaga,
    'formulario-saga': FormularioSaga,
    lista: FichaLista,
    'formulario-lista': FormularioLista,
    confirmar: Confirmar,
    personalizar: Personalizar,
    conectar: ConectarModal,
    atajos: Atajos,
    paleta: PaletaComandos,
    mas: Mas,
    'anadir-a-lista': AnadirALista,
  };
</script>

{#each ui.modales as modal (modal.id)}
  {@const Ventana = COMPONENTES[modal.tipo]}
  <Ventana idModal={modal.id} {...modal.props} />
{/each}
