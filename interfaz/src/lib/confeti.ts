// Confeti para celebrar un juego completado.
//
// Se dibuja en un <canvas> (un lienzo donde se pinta con JavaScript) que se pone encima de todo
// durante un par de segundos. Cada trocito de papel tiene posición, velocidad, giro y color, y en
// cada fotograma (requestAnimationFrame, ~60 veces por segundo) se mueve un poco y cae por la gravedad.

import { preferencias } from './movimiento.svelte';

interface Papel {
  x: number;
  y: number;
  vx: number;
  vy: number;
  giro: number;
  vGiro: number;
  ancho: number;
  alto: number;
  color: string;
  vida: number;
}

const COLORES = ['#FFC857', '#FF9A4D', '#FF5D8F', '#3DDBB4', '#7AA7FF', '#B79CFF', '#ffffff'];

export function lanzarConfeti(origen?: { x: number; y: number }, colores: string[] = COLORES, cantidad = 140) {
  if (!preferencias.movimiento) return;
  const lienzo = document.createElement('canvas');
  const escala = window.devicePixelRatio || 1;
  lienzo.width = innerWidth * escala;
  lienzo.height = innerHeight * escala;
  Object.assign(lienzo.style, { position: 'fixed', inset: '0', width: '100%', height: '100%', pointerEvents: 'none', zIndex: '9999' });
  document.body.appendChild(lienzo);
  const ctx = lienzo.getContext('2d')!;
  ctx.scale(escala, escala);

  const x0 = origen?.x ?? innerWidth / 2;
  const y0 = origen?.y ?? innerHeight / 2;
  const papeles: Papel[] = Array.from({ length: cantidad }, () => {
    const angulo = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.1;
    const velocidad = 6 + Math.random() * 9;
    return {
      x: x0, y: y0,
      vx: Math.cos(angulo) * velocidad, vy: Math.sin(angulo) * velocidad,
      giro: Math.random() * Math.PI, vGiro: (Math.random() - 0.5) * 0.4,
      ancho: 6 + Math.random() * 6, alto: 3 + Math.random() * 5,
      color: colores[Math.floor(Math.random() * colores.length)],
      vida: 1,
    };
  });

  let anterior = performance.now();
  function fotograma(ahora: number) {
    const dt = Math.min(2, (ahora - anterior) / 16.7);
    anterior = ahora;
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    let vivos = 0;
    for (const p of papeles) {
      p.vy += 0.32 * dt;           // gravedad
      p.vx *= 0.985;               // rozamiento del aire
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.giro += p.vGiro * dt;
      p.vida -= 0.006 * dt;
      if (p.vida <= 0 || p.y > innerHeight + 20) continue;
      vivos++;
      ctx.save();
      ctx.globalAlpha = Math.min(1, p.vida * 2);
      ctx.translate(p.x, p.y);
      ctx.rotate(p.giro);
      ctx.scale(1, Math.cos(p.giro * 2));   // parece que el papel da vueltas
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.ancho / 2, -p.alto / 2, p.ancho, p.alto);
      ctx.restore();
    }
    if (vivos) requestAnimationFrame(fotograma);
    else lienzo.remove();
  }
  requestAnimationFrame(fotograma);
}
