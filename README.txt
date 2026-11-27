==============================================================
  PLAYLOG - Tu biblioteca personal de videojuegos
==============================================================


QUÉ ES
------
Playlog es una aplicación para llevar el control de tus
videojuegos: los que estás jugando, los que tienes pendientes
y los que ya has terminado (con tu nota y tu opinión).

También puedes:
  - Organizar tus juegos en sagas y en listas.
  - Ordenar tu cola de pendientes arrastrando.
  - Ver estadísticas e historial de lo que juegas.
  - Elegir al azar a qué jugar.
  - Rellenar las fichas automáticamente con Wikidata.
  - Hacer copias de seguridad.
  - Cambiar entre 6 estilos visuales, en modo claro u oscuro.

La aplicación esta pensada para ejecutarse principalmente en un ordenador,
la idea principal es tenerlo en un servidor a parte ejecutandose y usar
herrameintas como Tailscale para conectarse. Aún así esto no es obligatorio,
el usuario puede descargarse las cosas en su ordenador y ejecutar la app 
cada vez que quiera usarla, los datos se guardan sin problema, ya que todo 
en local.


INSTALACIÓN
-----------
Solo necesitas Python 3.11 o más nuevo:

La primera vez tarda un minuto en prepararse. Después se abre
en el navegador, en la dirección http://localhost:8000

No cierres la ventana negra mientras uses la app: es el
servidor.


USARLA DESDE EL MÓVIL
---------------------
1. Conecta el móvil al mismo wifi que el ordenador.
2. En Playlog, ve a "Datos > Conectar el móvil" y escanea el
   código QR.
3. Opcional: añádela a la pantalla de inicio para tenerla
   como una app.

Para usarla también fuera de casa, instala Tailscale
(https://tailscale.com) en el ordenador y en el móvil. Los
pasos están en README.md.


CON QUÉ ESTÁ HECHA
------------------
  Servidor (guarda y gestiona los datos):
    - Python
    - FastAPI: crea la API web.
    - SQLite: la base de datos, un solo archivo.
    - Pillow: procesa las carátulas.

  Interfaz (lo que ves y tocas):
    - Svelte 5 con TypeScript: pantallas y animaciones.
    - Vite: compila la interfaz.
    - CSS: los estilos visuales.

  Otros:
    - PWA: para instalarla en el móvil como una app.
    - pytest: pruebas automáticas.

La interfaz ya va compilada (carpeta playlog/web), así que no
hace falta instalar nada más para usarla.

Para más detalles (cómo funciona por dentro, cómo modificarla
y solución de problemas), lee especificaciones.md.