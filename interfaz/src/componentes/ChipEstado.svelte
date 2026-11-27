<script lang="ts">
  import { almacen } from '../lib/estado.svelte';

  let { estado }: { estado: string } = $props();
  const info = $derived(almacen.estado(estado));
</script>

<span class="chip-estado" style:--estado={info.color}>{info.nombre}</span>
