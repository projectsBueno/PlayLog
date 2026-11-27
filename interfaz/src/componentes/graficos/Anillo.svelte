<!-- Anillo de progreso (el reto anual): se rellena dando la vuelta al aparecer. -->
<script lang="ts">
  import { onMount } from 'svelte';
  import NumeroAnimado from '../NumeroAnimado.svelte';

  let { valor, objetivo, tamano = 150 }: { valor: number; objetivo: number; tamano?: number } = $props();
  const R = 62;
  const C = 2 * Math.PI * R;
  const fraccion = $derived(objetivo ? Math.min(1, valor / objetivo) : 0);
  let visible = $state(false);
  onMount(() => requestAnimationFrame(() => (visible = true)));
  const id = `anillo-${Math.random().toString(36).slice(2, 7)}`;
</script>

<svg class="anillo" viewBox="0 0 150 150" width={tamano} height={tamano} role="img" aria-label="{valor} de {objetivo}">
  <defs>
    <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" style="stop-color: var(--logo-1, #FFC857)" />
      <stop offset="1" style="stop-color: var(--logo-3, #FF5D8F)" />
    </linearGradient>
  </defs>
  <circle cx="75" cy="75" r={R} fill="none" stroke="rgb(var(--capa) / .08)" stroke-width="12" />
  <circle cx="75" cy="75" r={R} fill="none" stroke="url(#{id})" stroke-width="12" stroke-linecap="round"
    stroke-dasharray={C} stroke-dashoffset={visible ? C * (1 - fraccion) : C} transform="rotate(-90 75 75)" class="anillo__progreso" />
  <text x="75" y="76" text-anchor="middle" class="anillo__numero"><NumeroAnimado {valor} /></text>
  <text x="75" y="98" text-anchor="middle" class="anillo__rotulo">de {objetivo}</text>
</svg>
