<script lang="ts">
  import Modal from '../componentes/Modal.svelte';
  import Conectar from '../paginas/datos/Conectar.svelte';

  let { idModal }: { idModal: number } = $props();
</script>

<Modal {idModal} titulo="Conectar otro aparato" ancho="media">
  <Conectar compacto />
</Modal>
