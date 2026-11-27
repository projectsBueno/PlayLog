<!-- Un número que "cuenta" desde 0 hasta su valor (o desde el valor anterior al nuevo). -->
<script lang="ts">
  import { Tween } from 'svelte/motion';
  import { cubicOut } from 'svelte/easing';
  import { dur } from '../lib/movimiento.svelte';

  let { valor, decimales = 0 }: { valor: number; decimales?: number } = $props();

  const animado = new Tween(0, { duration: 900, easing: cubicOut });
  $effect(() => {
    animado.set(valor, { duration: dur(900) });
  });
  const texto = $derived(animado.current.toLocaleString('es-ES', { maximumFractionDigits: decimales, minimumFractionDigits: 0 }));
</script>

{texto}
