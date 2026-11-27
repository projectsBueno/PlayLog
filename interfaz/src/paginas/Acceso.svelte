<!-- Pantalla de contraseña (solo si la has activado en playlog.toml). -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Lock, LogIn } from '@lucide/svelte';
  import Logo from '../componentes/Logo.svelte';
  import { almacen } from '../lib/estado.svelte';
  import { api } from '../lib/api';

  let contrasena = $state('');
  let error = $state('');
  let entrando = $state(false);
  let campo: HTMLInputElement | undefined = $state();

  async function entrar(evento: Event) {
    evento.preventDefault();
    entrando = true;
    error = '';
    try {
      await api.post('/api/sesion', { contrasena });
      await almacen.cargar();
    } catch (e) {
      error = e instanceof Error ? e.message : String(e);
      contrasena = '';
      campo?.focus();
    } finally {
      entrando = false;
    }
  }
  onMount(() => campo?.focus());
</script>

<main class="acceso">
  <form class="acceso__caja panel" onsubmit={entrar}>
    <Logo clase="acceso__logo" />
    <h1 class="acceso__titulo">{almacen.app.nombre}</h1>
    <p class="texto-suave">Escribe la contraseña para entrar en tu biblioteca.</p>
    <div class="buscador" class:temblar={!!error}>
      <Lock size={18} />
      <input bind:this={campo} class="entrada entrada--grande" type="password" placeholder="Contraseña" bind:value={contrasena}
        autocomplete="current-password" aria-label="Contraseña" />
    </div>
    {#if error}<p class="campo__error">{error}</p>{/if}
    <button class="boton boton--primario boton--grande boton--bloque" class:cargando={entrando} disabled={!contrasena}><LogIn size={18} /> Entrar</button>
  </form>
</main>
