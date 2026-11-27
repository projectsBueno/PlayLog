# 🎮 Playlog 4

Tu biblioteca personal de videojuegos: lo que estás jugando, lo que te queda pendiente y lo que ya
has terminado. Funciona en el ordenador **y en el móvil**, con seis estilos visuales, animaciones y
todo guardado en tu propio ordenador.

> **Arrancar en Windows:** doble clic en **`iniciar.bat`**. La primera vez tarda un minuto en
> prepararse; después, un par de segundos. Se abre sola en el navegador.

---

## Índice

1. [Qué ha cambiado respecto a Playlog 3](#1-qué-ha-cambiado-respecto-a-playlog-3)
2. [Ponerla en marcha](#2-ponerla-en-marcha)
3. [Usarla desde el móvil](#3-usarla-desde-el-móvil)
4. [Dónde se guardan tus datos](#4-dónde-se-guardan-tus-datos)
5. [Lo que puedes hacer](#5-lo-que-puedes-hacer)
6. [Cómo está hecha (la lección)](#6-cómo-está-hecha-la-lección)
7. [Qué hay en cada carpeta](#7-qué-hay-en-cada-carpeta)
8. [Cambiar la interfaz](#8-cambiar-la-interfaz)
9. [Pruebas automáticas](#9-pruebas-automáticas)
10. [Problemas frecuentes](#10-problemas-frecuentes)
11. [Ejercicios para seguir aprendiendo](#11-ejercicios-para-seguir-aprendiendo)

---

## 1. Qué ha cambiado respecto a Playlog 3

Playlog 3 estaba hecha con **Streamlit**. Streamlit es fantástico para empezar, pero tiene un límite
de fábrica: **cada vez que pulsas algo, vuelve a ejecutar todo el programa de arriba abajo** y
redibuja la página entera. Eso impide:

- animaciones y transiciones de verdad (la página "parpadea" en cada clic),
- arrastrar y soltar (para ordenar tu cola),
- que el móvil se sienta como una app (gestos, hojas que suben desde abajo, botón Atrás...),
- que dos aparatos vean los cambios del otro al momento.

Por eso Playlog 4 está construida como las aplicaciones web profesionales, en **dos piezas**:

| Pieza | Tecnología | Lenguaje | Qué hace |
|---|---|---|---|
| **Servidor** (la cocina) | FastAPI + SQLite | Python | Guarda los datos, procesa las imágenes, hace las copias de seguridad |
| **Interfaz** (el comedor) | Svelte 5 + Vite | TypeScript, HTML y CSS | Lo que ves y tocas: páginas, animaciones, ventanas |

Python sigue siendo el corazón: **todo lo que se guarda pasa por Python**. La interfaz solo pide y
enseña. Se mantienen todos los datos de antes (nombre, compañía, año, nota, categorías, portada,
notas, plataforma, estado, favorito), las sagas, las listas y los seis estilos (Moderno, Medieval,
Galáctico, Cyberpunk, Arcade y Synthwave), cada uno en claro y oscuro.

---

## 2. Ponerla en marcha

### Lo único que necesitas: Python 3.11 o más nuevo

Si no lo tienes, descárgalo de <https://www.python.org/downloads/>. Al instalarlo, **marca la casilla
"Add python.exe to PATH"**.

> No necesitas Node.js ni nada más: la interfaz ya va compilada dentro de `playlog/web/`.

### Windows

Doble clic en **`iniciar.bat`**. Verás una ventana negra como esta:

```
  Playlog 4.0.0
  Tus datos se guardan en: C:\Users\tu-nombre\AppData\Local\Playlog\datos

  En este ordenador:   http://localhost:8000
  Desde el móvil:      http://192.168.1.35:8000   (conectado al mismo wifi)

  Para pararlo, cierra esta ventana o pulsa Ctrl+C.
```

- **No cierres esa ventana** mientras uses Playlog: es el servidor. Si la cierras, se apaga.
- La primera vez, Windows puede preguntar si permites que Python use la red. Marca
  **"Redes privadas"** y acepta: si no, el móvil no podrá conectarse.

¿Qué hace `iniciar.bat` por dentro? (Ábrelo con el Bloc de notas, está comentado.)

1. Busca Python.
2. Crea un **entorno virtual** (una carpeta con las librerías de Playlog) en
   `%LOCALAPPDATA%\Playlog\entorno`. Va **fuera** del proyecto a propósito: tu proyecto está en
   Google Drive y no queremos que sincronice miles de archivos de librerías.
3. Instala las librerías de `requirements.txt` (solo si han cambiado).
4. Ejecuta `python -m playlog`.

### Linux o Mac

```bash
./iniciar.sh
```

### Opciones

Puedes añadirlas detrás: `iniciar.bat --puerto 8080`

| Opción | Qué hace |
|---|---|
| `--puerto 8080` | Usar otro puerto (si el 8000 está ocupado) |
| `--sin-navegador` | No abrir el navegador al arrancar |
| `--solo-este-equipo` | Nadie más de tu red puede entrar (el móvil tampoco) |

Para dejar estos ajustes fijos, o ponerle **contraseña**, copia `playlog.toml.ejemplo` como
`playlog.toml` y edítalo (está explicado dentro).

---

## 3. Usarla desde el móvil

1. El móvil tiene que estar **en el mismo wifi** que el ordenador.
2. En Playlog (en el ordenador) ve a **Datos → Conectar el móvil** y apunta la cámara al código QR.
   También vale escribir la dirección que sale en la ventana negra (`http://192.168...:8000`).
3. Para tenerla como una app:
   - **iPhone (Safari):** Compartir → *Añadir a pantalla de inicio*. Se abre a pantalla completa.
   - **Android (Chrome):** menú ⋮ → *Añadir a pantalla de inicio*.

### Sobre "instalarla de verdad" en Android (https)

Los navegadores solo dejan instalar una web como app completa (sin barra del navegador, con accesos
directos al mantener pulsado el icono) si la dirección es **segura**: `https://`. La dirección de tu
wifi (`http://192.168...`) no lo es, así que en Android el icono funciona pero se abre en Chrome.

Si quieres la experiencia completa, la forma más sencilla y gratuita es **Tailscale**
(<https://tailscale.com>), una red privada entre tus aparatos:

1. Instálalo en el ordenador y en el móvil, con la misma cuenta.
2. En su panel web (*DNS*), deja activados **MagicDNS** y **HTTPS Certificates**.
3. En el ordenador, abre una consola y ejecuta `tailscale serve --bg 8000`.

Te dará una dirección del tipo `https://tu-ordenador.tu-red.ts.net` que solo funciona en tus
aparatos, desde la que Android sí la instala como app y que además **funciona fuera de casa**
(con datos móviles). Para quitarlo: `tailscale serve --https=443 off`.

---

## 4. Dónde se guardan tus datos

Todo está en **una carpeta de datos**: la base de datos (`playlog.db`), las portadas, las imágenes
de sagas y fondos, y las copias de seguridad. La ruta sale en la ventana negra al arrancar.

### ¿Por qué no dentro del proyecto?

Tu proyecto está en **Google Drive** (`I:\Mi unidad\...`). Una base de datos SQLite **no debe vivir
en una carpeta que se sincroniza**: Drive copia el archivo mientras se está escribiendo, lo bloquea o
crea "copias en conflicto", y la base de datos se puede estropear. Por eso Playlog lo detecta solo
(Google Drive, OneDrive, Dropbox, iCloud) y guarda los datos en tu ordenador:

| Sistema | Carpeta |
|---|---|
| Windows | `C:\Users\<tú>\AppData\Local\Playlog\datos` |
| Mac | `~/Library/Application Support/Playlog/datos` |
| Linux | `~/.local/share/playlog/datos` |

Si el proyecto **no** está en una nube, los datos van a `datos/` dentro del proyecto. Y si quieres
elegir tú la carpeta, ponla en `playlog.toml` (`[datos] carpeta = "..."`) o en la variable de entorno
`PLAYLOG_DATOS`.

### Copias de seguridad

- **Automáticas:** una al día, al arrancar. Se guardan las 10 últimas.
- **Manuales:** Datos → Copias de seguridad → *Crear*. Hazlo antes de importar o hacer cambios gordos.
- **Copia completa (.zip):** base de datos + todas las imágenes. Es lo que necesitas para llevarte
  Playlog a otro ordenador. **Guarda una de vez en cuando en Google Drive**: así tienes la copia en
  la nube sin el riesgo de sincronizar la base de datos en uso.
- **Restaurar:** desde la misma pantalla, eligiendo una copia o subiendo un `.zip` / `.db`.

### ¿Y mis juegos de Playlog 3?

Empiezas de cero, como pediste. Pero si algún día quieres recuperarlos: Datos → Copias de seguridad
→ *Restaurar desde un archivo* y elige el `juegos.db` de Playlog 3 (antes se hace una copia de lo
actual). Se convierte solo al formato nuevo. Para las portadas, copia la carpeta `images` de
Playlog 3 dentro de la carpeta de datos.

---

## 5. Lo que puedes hacer

- **Inicio:** lo que estás jugando (con su animación), tu cola de pendientes que se ordena
  **arrastrando**, los últimos completados, tu reto del año y tu actividad reciente.
- **Biblioteca:** buscar, filtrar (estado, plataforma, categoría, nota mínima, saga, lista y favoritos),
  9 formas de ordenar, tres vistas (portadas, lista y **tabla editable**) y **selección múltiple**
  para cambiar estado, plataforma o categorías de muchos juegos a la vez.
- **Ficha de un juego:** su portada "vuela" desde la rejilla, cambias el estado de un toque y ves su
  historia (cuándo lo añadiste, empezaste, terminaste...).
- **Terminar un juego:** le pones nota con un deslizador y cuentas qué te pareció. Confeti incluido.
- **¿A qué juego ahora?:** un sorteo con ruleta entre tus pendientes (con filtros).
- **Rellenar con Wikidata:** escribe el nombre y se completan año, compañía, categorías y plataforma.
- **Sagas** (con su progreso y "el siguiente que te toca") y **Listas** (ordenables).
- **Estadísticas:** tu ritmo mes a mes, cómo valoras, dónde juegas, tus géneros, por épocas... y tu
  **historial** completo.
- **Datos:** exportar a CSV (Excel) o JSON, importar, copias, papelera (con recuperar), añadir
  muchos juegos de golpe, mantenimiento (fichas incompletas, limpieza de imágenes) y conectar el móvil.
- **Personalizar** (pulsa en el logo PLAYLOG): estilo, tema claro/oscuro/automático, color, imagen de
  fondo, tamaño de portadas, animaciones on/off y qué se ve en Inicio.
- **Sincronizada:** si cambias algo en el móvil, el ordenador lo ve solo en unos segundos (y al revés).
- **Deshacer:** borrar o cambiar de estado muestra un aviso con *Deshacer*.

### Atajos de teclado (en el ordenador)

| Tecla | Acción |
|---|---|
| `Ctrl` + `K` (o `/`) | Buscar juegos, ir a páginas o ejecutar acciones |
| `N` | Añadir un juego |
| `R` | ¿A qué juego ahora? (sorteo) |
| `G` y luego `I` `B` `S` `L` `E` `D` | Ir a Inicio, Biblioteca, Sagas, Listas, Estadísticas o Datos |
| `?` | Ver todos los atajos |
| `Ctrl` + `Intro` | Guardar el formulario de un juego |
| `Esc` | Cerrar la ventana |
| `Mayús` + clic | En modo selección, marcar varios juegos seguidos |

---

## 6. Cómo está hecha (la lección)

### 6.1 La idea general: cocina y comedor

Imagina un restaurante:

- **La cocina (Python, `playlog/`)** guarda los ingredientes (la base de datos SQLite) y prepara
  los platos. No sabe nada de cómo se ve el comedor.
- **El comedor (Svelte, `interfaz/`)** es lo que ve el cliente. Cuando quiere algo, se lo pide a la
  cocina por la **ventanilla**: la **API**.
- **La API** son direcciones como `/api/juegos`. El comedor pide, la cocina responde con **JSON**
  (texto con forma de diccionario de Python).

```
 Móvil / ordenador                            Tu ordenador
┌──────────────────────┐   HTTP + JSON   ┌───────────────────────────────┐
│  Interfaz (Svelte)   │ ──────────────▶ │  Servidor (FastAPI, Python)   │
│  páginas, animaciones│ ◀────────────── │  api/ → nucleo/ → SQLite      │
└──────────────────────┘                 └───────────────────────────────┘
```

Por ejemplo, al marcar un juego como terminado:

1. Pulsas *¡Completado!* → la interfaz cambia el juego **en pantalla al instante** (a esto se le
   llama "actualización optimista": no espera a la cocina para que todo se sienta rápido).
2. A la vez envía `POST /api/juegos/12/completar` con `{"valoracion": 8.5}`.
3. FastAPI recibe la petición en `playlog/api/juegos.py`, **Pydantic** comprueba que la nota está
   entre 0 y 10 (`api/esquemas.py`) y llama a `nucleo/juegos.py`, que guarda en SQLite y apunta
   el momento en el historial (`nucleo/actividad.py`).
4. Si algo fallara, la interfaz deshace el cambio y te enseña el mensaje de error.

### 6.2 El servidor por dentro (`playlog/`)

Está separado en **capas**, una idea básica de la programación profesional:

| Carpeta | Responsabilidad | Ejemplo |
|---|---|---|
| `api/` | Recibir peticiones y devolver respuestas | `@router.post("/juegos")` |
| `nucleo/` | Las reglas: qué se puede hacer y cómo se guarda | `juegos.crear(datos)` |
| `config.py` | Listas y ajustes (estados, plataformas, categorías...) | `PLATAFORMAS = [...]` |

Así, si mañana quisieras otra interfaz (una app de escritorio, un bot de Telegram...), el `nucleo`
serviría igual. Cosas que merece la pena leer despacio:

- **`nucleo/basedatos.py`:** cómo se crean las tablas y cómo se **migra** una base de datos vieja al
  formato nuevo (`PRAGMA user_version` guarda la versión del esquema).
- **`nucleo/imagenes.py`:** con **Pillow** cada portada se guarda en WEBP, se generan miniaturas de
  varios tamaños (el móvil descarga las pequeñas) y se calcula el color dominante.
- **`servidor.py`:** une todo: la API, las imágenes, la interfaz y la contraseña opcional.

Con el servidor en marcha, abre **<http://localhost:8000/api/docs>**: FastAPI genera sola una
página donde puedes ver y **probar** todas las ventanillas de la API.

### 6.3 La interfaz por dentro (`interfaz/src/`)

Svelte es un "compilador": escribes componentes (`.svelte`) que mezclan HTML, código y estilo, y él
los convierte en JavaScript muy ligero. La idea clave son las **runas**, que hacen la página
*reactiva* (se redibuja sola cuando cambian los datos):

```svelte
<script lang="ts">
  let nota = $state(7.5);                          // un dato que puede cambiar
  const texto = $derived(nota >= 9 ? '¡Obra maestra!' : 'Bueno');   // se recalcula solo
</script>

<input type="range" min="0" max="10" step="0.1" bind:value={nota} />
<p>{nota}: {texto}</p>
```

Al mover el deslizador cambia `nota`, `texto` se recalcula y el `<p>` se redibuja. **Solo ese
`<p>`**, no la página entera: esa es la gran diferencia con Streamlit.

Archivos para empezar a curiosear:

| Archivo | Qué es |
|---|---|
| `lib/estado.svelte.ts` | El **almacén**: todos los juegos, sagas y listas en memoria, y las acciones (crear, completar...) |
| `lib/api.ts` | Cómo se habla con el servidor (`fetch`) |
| `lib/rutas.svelte.ts` | Cambiar de página sin recargar (lo que se llama una *SPA*) |
| `lib/ui.svelte.ts` | Ventanas, avisos y menús; el botón Atrás del móvil cierra la ventana abierta |
| `componentes/TarjetaJuego.svelte` | La tarjeta de un juego en la rejilla |
| `paginas/Inicio.svelte` | La página de inicio |

### 6.4 Los estilos: variables CSS

Todos los componentes se pintan con **variables**: `var(--acento)`, `var(--superficie)`,
`var(--fuente-titulos)`... Cada estilo (`estilos/temas/medieval.css`, etc.) solo cambia el valor de
esas variables y añade unos pocos adornos. Cuando eliges "Synthwave", la app pone
`data-estilo="synthwave"` en la etiqueta `<html>` y se activan sus reglas. Por eso cambiar de estilo
es instantáneo y no hay que tocar ni un componente.

### 6.5 Las animaciones

- **Transiciones de Svelte** (`transition:fly`, `animate:flip`): lo que aparece, desaparece o cambia
  de sitio (por ejemplo, al reordenar la cola).
- **View Transitions** (una función moderna del navegador): el deslizamiento entre páginas, el círculo
  que se abre al cambiar de tema y la portada que viaja hasta la ficha.
- Regla de oro para el móvil: solo se animan `transform` y `opacity` (la tarjeta gráfica lo hace sin
  esfuerzo), y lo único que se mueve sin parar es "Jugando ahora". Si tu móvil pide "reducir
  movimiento", o apagas las animaciones en Personalizar, todo pasa a ser instantáneo.

### 6.6 La sincronización entre aparatos

Cada cambio sube un contador de versión en el servidor. La interfaz pregunta cada 15 segundos
(`GET /api/version`) y, si la versión no es la que conoce, vuelve a pedir los datos. Además, cada
respuesta de la API lleva la versión en una cabecera (`X-Playlog-Version`), así la interfaz sabe qué
cambios ha hecho ella misma y no recarga por nada.

---

## 7. Qué hay en cada carpeta

```
playlog4/
├── iniciar.bat / iniciar.sh     ← arrancar
├── requirements.txt             ← librerías de Python
├── playlog.toml.ejemplo         ← ajustes opcionales (puerto, contraseña, carpeta de datos)
├── playlog/                     ← EL SERVIDOR (Python)
│   ├── __main__.py              ← lo que se ejecuta con "python -m playlog"
│   ├── config.py                ← estados, plataformas, categorías, estilos... (¡empieza aquí!)
│   ├── servidor.py              ← une API + imágenes + interfaz
│   ├── api/                     ← las "ventanillas" (juegos, colecciones, datos, general)
│   ├── nucleo/                  ← las reglas y la base de datos
│   └── web/                     ← la interfaz YA COMPILADA (no se edita a mano)
├── interfaz/                    ← EL CÓDIGO DE LA INTERFAZ (Svelte + TypeScript)
│   ├── src/
│   │   ├── App.svelte           ← la app entera
│   │   ├── paginas/             ← Inicio, Biblioteca, Sagas, Listas, Estadísticas, Datos
│   │   ├── dialogos/            ← ventanas: ficha, formulario, completar, sorteo...
│   │   ├── componentes/         ← piezas reutilizables: tarjetas, gráficos, menús...
│   │   ├── lib/                 ← lógica: almacén, API, rutas, acciones, formatos...
│   │   └── estilos/             ← CSS: base, componentes, páginas, animaciones y temas/
│   └── public/                  ← tipografías, iconos, manifest (app instalable) y service worker
└── pruebas/                     ← pruebas automáticas (pytest)
```

---

## 8. Cambiar la interfaz

Para tocar la parte de Python **no necesitas nada más**: editas, cierras la ventana negra y vuelves a
arrancar. Para tocar la interfaz (`interfaz/src/`) hay que **compilarla**, y para eso necesitas
**Node.js** (versión LTS, <https://nodejs.org>).

```bash
cd interfaz
npm install          # solo la primera vez: descarga Svelte, Vite...
npm run dev          # modo desarrollo
```

En modo desarrollo abre **<http://localhost:5173>** (con Playlog arrancado a la vez en el 8000): cada
vez que guardes un archivo, el navegador se actualiza **al instante**, sin recargar. Cuando te guste:

```bash
npm run check        # busca errores de tipos (TypeScript) y de accesibilidad
npm run build        # compila y deja el resultado en playlog/web/
```

> Consejo: haz los cambios con el proyecto **fuera de Google Drive** (por ejemplo en `C:\Proyectos`):
> la carpeta `node_modules` tiene miles de archivos y Drive sufre sincronizándolos.

---

## 9. Pruebas automáticas

Las pruebas son pequeños programas que comprueban que todo sigue funcionando: crean juegos en una
base de datos temporal, los completan, los borran, migran una base de datos de Playlog 3...

```bash
pip install -r requirements-pruebas.txt
python -m pytest
```

Si sale `32 passed`, todo está en orden. Ejecútalas siempre después de cambiar algo en Python.

---

## 10. Problemas frecuentes

**La página sale en blanco o con el aspecto antiguo.**
Recarga forzando: `Ctrl` + `F5` en el ordenador. En el móvil, cierra la pestaña y vuelve a abrirla.

**El móvil no conecta.**
1. ¿Está en el mismo wifi (no en datos móviles)?
2. ¿Aceptaste el aviso del Firewall de Windows? Si no: *Panel de control → Firewall de Windows
   Defender → Permitir una aplicación* y marca Python en "Privada".
3. La IP del ordenador puede cambiar al reiniciar el router: mira la nueva en la ventana negra.

**"El puerto lo está usando otro programa".**
Si es otro Playlog ya abierto, no pasa nada: `iniciar.bat` lo detecta y solo te abre el navegador.
Si es otro programa, arranca Playlog en otro puerto: `iniciar.bat --puerto 8080`.

**"Wikidata no responde".**
Es un servicio público y a veces va lento. Espera un minuto y vuelve a probar.

**Me he equivocado y he borrado algo.**
Mira primero el aviso de *Deshacer*. Si ya pasó: **Datos → Papelera**. Y si no está ahí, restaura
una copia de seguridad (antes de hacerlo, Playlog guarda una copia del estado actual).

---

## 11. Ejercicios para seguir aprendiendo

Ordenados de más fácil a más difícil. Para los tres primeros solo hace falta Python.

1. **Añade una plataforma** (por ejemplo "Steam Deck") en `playlog/config.py` → `PLATAFORMAS`.
   Reinicia: aparece sola en el formulario, en los filtros y en las estadísticas. ¿Por qué?
   (Pista: busca `/api/arranque`.)
2. **Añade una categoría** ("Visual novel") en `CATEGORIAS`. Lo mismo.
3. **Una ventanilla nueva en la API:** crea `GET /api/juegos/aleatorio` en `playlog/api/juegos.py`
   que devuelva un juego pendiente al azar (`import random`). Pruébala en `/api/docs`.
4. **Cambia un color** del estilo Moderno en `interfaz/src/estilos/base.css` (busca `--acento`),
   compila con `npm run build` y mira el resultado.
5. **Una cifra nueva en Estadísticas:** "año con más juegos". Mira cómo se calculan las otras en
   `interfaz/src/paginas/Estadisticas.svelte` (con `$derived`).
6. **Tu propio estilo:** copia `estilos/temas/synthwave.css`, cambia `synthwave` por el nombre
   nuevo y pon tus colores. Después añádelo en `config.py` → `ESTILOS` y en `src/main.ts`, y dale
   una miniatura en `estilos/paginas.css` (busca `data-muestra="synthwave"`).

¡A jugar! 🕹️
