<script lang="ts">
  import Modal from '../componentes/Modal.svelte';
  import { ENLACES } from '../lib/navegacion';

  let { idModal }: { idModal: number } = $props();
  const mac = /Mac|iPhone|iPad/.test(navigator.platform);
  const atajos = [
    { teclas: [mac ? '⌘' : 'Ctrl', 'K'], texto: 'Buscar o ir a cualquier sitio' },
    { teclas: ['/'], texto: 'Buscar' },
    { teclas: ['N'], texto: 'Añadir un juego' },
    { teclas: ['R'], texto: 'Elegir por mí (sorteo)' },
    ...ENLACES.map((e) => ({ teclas: ['G', e.atajo.toUpperCase()], texto: `Ir a ${e.texto}` })),
    { teclas: ['Esc'], texto: 'Cerrar la ventana abierta' },
    { teclas: ['?'], texto: 'Ver estos atajos' },
  ];
</script>

<Modal {idModal} titulo="Atajos de teclado" ancho="normal">
  <ul class="atajos">
    {#each atajos as a (a.texto)}
      <li><span>{a.texto}</span><span class="atajos__teclas">{#each a.teclas as t, i (i)}{#if i}<small>luego</small>{/if}<kbd>{t}</kbd>{/each}</span></li>
    {/each}
  </ul>
  <p class="texto-tenue pequeno" style="margin-top: 14px">En la Biblioteca, en modo selección, mantén Mayús para marcar varios juegos seguidos.</p>
</Modal>
