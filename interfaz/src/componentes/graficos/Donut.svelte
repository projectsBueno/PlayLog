<!--
  Gráfico de rosquilla. Cada porción es un círculo con un trazo discontinuo: "stroke-dasharray"
  dibuja solo un trozo del borde, y "stroke-dashoffset" lo coloca en su sitio alrededor del círculo.
-->
<script lang="ts">
  import { onMount } from 'svelte';
  import NumeroAnimado from '../NumeroAnimado.svelte';

  interface Dato { etiqueta: string; valor: number; color: string }
  let { datos, rotulo = 'juegos' }: { datos: Dato[]; rotulo?: string } = $props();

  const R = 70;
  const C = 2 * Math.PI * R;
  const total = $derived(datos.reduce((s, d) => s + d.valor, 0));
  const porciones = $derived.by(() => {
    let acumulado = 0;
    return datos.filter((d) => d.valor > 0).map((d) => {
      const largo = total ? (d.valor / total) * C : 0;
      const p = { ...d, largo, inicio: acumulado, porcentaje: total ? Math.round((100 * d.valor) / total) : 0 };
      acumulado += largo;
      return p;
    });
  });

  let visible = $state(false);
  let resaltada = $state<string | null>(null);
  onMount(() => requestAnimationFrame(() => (visible = true)));
</script>

<div class="donut">
  <svg viewBox="0 0 180 180" class="donut__svg" role="img" aria-label="Reparto por estado">
    <circle cx="90" cy="90" r={R} fill="none" stroke="rgb(var(--capa) / .07)" stroke-width="22" />
    {#each porciones as p (p.etiqueta)}
      <circle
        cx="90" cy="90" r={R} fill="none" stroke={p.color} stroke-width={resaltada === p.etiqueta ? 28 : 22}
        stroke-dasharray="{visible ? Math.max(0, p.largo - 2) : 0} {C}"
        stroke-dashoffset={-p.inicio}
        transform="rotate(-90 90 90)"
        class="donut__porcion"
        style:opacity={resaltada && resaltada !== p.etiqueta ? 0.35 : 1}
        role="presentation"
        onpointerenter={() => (resaltada = p.etiqueta)}
        onpointerleave={() => (resaltada = null)}
      ><title>{p.etiqueta}: {p.valor}</title></circle>
    {/each}
    <text x="90" y="86" text-anchor="middle" class="donut__total"><NumeroAnimado valor={total} /></text>
    <text x="90" y="108" text-anchor="middle" class="donut__rotulo">{rotulo}</text>
  </svg>
  <ul class="leyenda">
    {#each porciones as p (p.etiqueta)}
      <li class:apagada={resaltada && resaltada !== p.etiqueta} onpointerenter={() => (resaltada = p.etiqueta)} onpointerleave={() => (resaltada = null)}>
        <i style:background={p.color}></i><span>{p.etiqueta}</span><b>{p.valor}</b><small>{p.porcentaje} %</small>
      </li>
    {/each}
  </ul>
</div>
