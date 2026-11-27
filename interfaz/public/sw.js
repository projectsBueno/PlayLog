// =====================================================================
// SERVICE WORKER de Playlog
// ---------------------------------------------------------------------
// Un "service worker" es un pequeño programa que el navegador guarda y que se coloca entre
// la app y la red. Sirve para dos cosas:
//   1. Poder INSTALAR Playlog como una app (icono en el móvil, ventana propia).
//   2. Que la app se abra al instante y aunque el ordenador esté apagado (enseñará un aviso
//      de "no puedo cargar tu biblioteca" en vez de una página de error del navegador).
// Los datos (/api/...) NUNCA se guardan aquí: siempre se piden al servidor, así no ves datos viejos.
// Solo funciona en conexiones seguras (https://... o http://localhost).
// =====================================================================

const VERSION = 'playlog-4.0.0';               // al cambiarla, se borra la caché anterior
const CACHE_APP = `${VERSION}-app`;
const CACHE_PORTADAS = 'playlog-portadas';      // las portadas no cambian nunca de nombre: se conservan
const MAX_PORTADAS = 900;

self.addEventListener('install', (evento) => {
  evento.waitUntil(
    caches.open(CACHE_APP)
      .then((cache) => cache.addAll(['/', '/manifest.webmanifest', '/iconos/icono.svg', '/iconos/icono-192.png']))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener('activate', (evento) => {
  evento.waitUntil((async () => {
    for (const nombre of await caches.keys()) {
      if (nombre.startsWith('playlog-') && nombre !== CACHE_APP && nombre !== CACHE_PORTADAS) await caches.delete(nombre);
    }
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (evento) => {
  const peticion = evento.request;
  if (peticion.method !== 'GET') return;
  const url = new URL(peticion.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/api/')) return;                 // datos: siempre de la red

  if (peticion.mode === 'navigate') {                            // la página: red primero, copia si no hay red
    evento.respondWith(redPrimero(peticion));
  } else if (url.pathname.startsWith('/media/')) {               // portadas e imágenes
    evento.respondWith(cachePrimero(peticion, CACHE_PORTADAS, MAX_PORTADAS));
  } else if (/^\/(assets|fuentes|iconos|decoracion)\//.test(url.pathname)) {
    evento.respondWith(cachePrimero(peticion, CACHE_APP));
  }
});

async function redPrimero(peticion) {
  const cache = await caches.open(CACHE_APP);
  try {
    const respuesta = await fetch(peticion);
    if (respuesta.ok) cache.put('/', respuesta.clone());          // todas las páginas son la misma (index.html)
    return respuesta;
  } catch {
    return (await cache.match('/')) || Response.error();
  }
}

async function cachePrimero(peticion, nombreCache, maximo = 0) {
  const cache = await caches.open(nombreCache);
  const guardada = await cache.match(peticion);
  if (guardada) return guardada;
  const respuesta = await fetch(peticion);
  if (respuesta.ok && respuesta.type === 'basic') {
    await cache.put(peticion, respuesta.clone());
    if (maximo) recortar(cache, maximo);
  }
  return respuesta;
}

async function recortar(cache, maximo) {
  const claves = await cache.keys();
  for (let i = 0; i < claves.length - maximo; i++) await cache.delete(claves[i]);   // las más antiguas primero
}
