// Instalar Playlog como app (PWA).
//
// Chrome y Edge avisan con el evento "beforeinstallprompt" cuando una web se puede instalar.
// Lo guardamos para enseñar nuestro propio botón "Instalar" en el momento que queramos.

interface EventoInstalar extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

class Instalacion {
  disponible = $state(false);
  instalada = $state(matchMedia('(display-mode: standalone)').matches || (navigator as { standalone?: boolean }).standalone === true);
  private evento: EventoInstalar | null = null;

  constructor() {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      this.evento = e as EventoInstalar;
      this.disponible = true;
    });
    window.addEventListener('appinstalled', () => {
      this.disponible = false;
      this.instalada = true;
    });
  }

  async instalar() {
    if (!this.evento) return;
    await this.evento.prompt();
    const { outcome } = await this.evento.userChoice;
    if (outcome === 'accepted') this.disponible = false;
    this.evento = null;
  }
}

export const instalacion = new Instalacion();
