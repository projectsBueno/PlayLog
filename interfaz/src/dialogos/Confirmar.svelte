<!-- "¿Seguro que…?": se usa con  const ok = await ui.confirmar({...}) -->
<script lang="ts">
  import { onDestroy } from 'svelte';
  import { CircleExclamationPoint } from '@lucide/svelte';
  import Modal from '../componentes/Modal.svelte';
  import { ui } from '../lib/ui.svelte';

  interface Props {
    idModal: number;
    titulo: string;
    texto?: string;
    boton?: string;
    peligro?: boolean;
    resolver: (ok: boolean) => void;
  }
  let { idModal, titulo, texto = '', boton = 'Aceptar', peligro = false, resolver }: Props = $props();
  let respondido = false;

  async function responder(ok: boolean) {
    if (respondido) return;
    respondido = true;
    await ui.cerrar(idModal);
    resolver(ok);
  }

  // Si se cierra con Esc, tocando fuera o con "Atrás", cuenta como "no"
  onDestroy(() => {
    if (!respondido) resolver(false);
  });
</script>

<Modal {idModal} ancho="estrecha" etiqueta={titulo} alCerrar={() => responder(false)}>
  <div class="confirmar">
    <span class="confirmar__icono" class:peligro><CircleExclamationPoint size={26} /></span>
    <h2 class="confirmar__titulo">{titulo}</h2>
    {#if texto}<p class="texto-suave">{texto}</p>{/if}
  </div>
  {#snippet pie()}
    <button class="boton boton--fantasma" onclick={() => responder(false)}>Cancelar</button>
    <button class="boton {peligro ? 'boton--peligro-lleno' : 'boton--primario'}" onclick={() => responder(true)}>{boton}</button>
  {/snippet}
</Modal>
