# Fichas por técnica — «B-roll de viaje con una palabra al centro»

## 1. Gancho «nota de rescate» (`pv_nota`)
- Plano fijo de paisaje, 3.3–4.2 s (80–101 cuadros). El bloque vive SOLO en este plano y se va con el corte.
- Palabras entran enteras, una por cuadro de voz (≈ 3/s); sin animación de entrada.
- Tamaños por rol: palabra función 0.017–0.032 de alto de x (superíndice o chica), normal 0.037–0.055, fuerte 0.065–0.083.
- Cascada apretada: la siguiente palabra pegada a la tinta de la anterior (+0.008…+0.02) o bajando medio renglón;
  renglones que casi se tocan. Bloque dentro de x 0.06–0.93, y 0.07–0.80.
- Versión blanca (DdNV): sombra σ 0.011 del cuadro, opacidad 0.25. Versión negra (Df_H): #0b0d0c sin sombra, sobre cielo claro.
- Palabra clave opcional que **cicla 6 tipografías cada 2 cuadros** (sans → rótulo → píxel → símbolos → losa → itálica).
- EDL: `gfx` del plano 1 → `{"type":"pv_nota","over_finish":true,"color":"#fff","font":"sans_xb","tracking":-0.065,
  "shadow":[0.011,0.25],"cycle_frames":2,"words":[{"w":"nadie","f":2,"x":0.094,"y":0.212,"xh":0.055}, {"w":"nace","f":12,"x":"+0.008",...}, {"w":"IA","cycle":true,...}]}`

## 2. Palabra centrada (`pv_palabra`, gráfico global)
- UNA palabra, minúsculas, centrada por tinta en x 0.5; banda del alto de x centrada en y 0.502–0.509; alto de x 0.051–0.058.
- Inter 800, tracking −0.06/−0.065, blanco puro dibujado después del etalonaje.
- Corte seco cada 2–27 cuadros (mediana 5–6); 2.9–3.5 palabras/s; nunca queda la pantalla sin palabra.
- Los cortes de plano caen en el cuadro de un cambio de palabra.
- EDL raíz: `{"type":"pv_palabra","over_finish":true,"start":80,"dur":244,"words":[[0,"alguien"],[5,"está"],...],
  "xh":0.058,"y":0.502,"font":"sans_xb","tracking":-0.065,"shadow":[0.011,0.25]}`

## 3. Planos de viaje
- 2.2–5.5 s (mediana 3.5 s). Paisaje amplio (cañón, montaña, río, lago), personas pequeñas o de espaldas, POV de pies,
  espejo del auto, ala de avión. Mayoría fijos; 3–4 por reel en mano con desenfoque de movimiento.
- Cierre: repetir el plano del gancho (sin nota) para que el bucle empate.
- EDL: plano normal con `"look":"none","clean":true` y `"post":[{"type":"pv_pelicula",...}]`; en mano: `"shake":3–14, "mblur":0.7`.

## 4. Look de película (`pv_pelicula`)
- Curva por canal (match): p2/p50/p98 del plano → colores medidos de sombras/medios/altas (tabla en analisis.md).
- Sombras verde-cian, altas crema que no llegan a blanco, negros levantados en planos claros.
- Suavizado σ 0.6 px, halación naranja en altas 0.16, bloom 0.1, viñeta 0.14, grano 0.012 (casi invisible).
- Destello de luz opcional: `"leak":{"start":20,"dur":40,"color":"#ffb060","x":0.95,"y":0.1,"amt":0.55}`.
