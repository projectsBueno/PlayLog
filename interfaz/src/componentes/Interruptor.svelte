<script lang="ts">
  interface Props {
    activo: boolean;
    alCambiar: (valor: boolean) => void;
    texto: string;
    ayuda?: string;
    desactivado?: boolean;
  }
  let { activo, alCambiar, texto, ayuda = '', desactivado = false }: Props = $props();
</script>

<label class="interruptor">
  <input type="checkbox" role="switch" checked={activo} disabled={desactivado} onchange={(e) => alCambiar(e.currentTarget.checked)} />
  <span class="interruptor__pista" aria-hidden="true"></span>
  <span class="interruptor__texto">{texto}{#if ayuda}<small>{ayuda}</small>{/if}</span>
</label>
