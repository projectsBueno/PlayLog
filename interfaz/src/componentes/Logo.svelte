<!-- El logotipo: un botón de "play" sobre un cuadrado con el degradado del estilo activo. -->
<script lang="ts">
  let { clase = 'marca__logo' }: { clase?: string } = $props();
  const id = `logo-${Math.random().toString(36).slice(2, 8)}`;
</script>

<svg class={clase} viewBox="0 0 32 32" aria-hidden="true">
  <defs>
    <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" style="stop-color: var(--logo-1, #FFC857)" />
      <stop offset=".55" style="stop-color: var(--logo-2, #FF9A4D)" />
      <stop offset="1" style="stop-color: var(--logo-3, #FF5D8F)" />
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="30" height="30" rx="9" fill="url(#{id})" />
  <rect x="1.5" y="1.5" width="29" height="29" rx="8.5" fill="none" stroke="rgb(255 255 255 / .35)" />
  <path d="M12.2 9.6v12.8a1.4 1.4 0 0 0 2.15 1.18l10.1-6.4a1.4 1.4 0 0 0 0-2.36l-10.1-6.4a1.4 1.4 0 0 0-2.15 1.18z"
    fill="var(--logo-figura, #1B1626)" />
  <circle cx="8.6" cy="16" r="1.6" fill="var(--logo-figura, #1B1626)" opacity=".85" />
</svg>
