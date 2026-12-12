# Medidas de las referencias (F1)

Carpetas: `references/motivacionales/F1-imagen-quieta-frase/` (efecto principal, variante silueta y tutorial de CapCut;
cada una con `edl.json`, `techniques.json` y `diagnostico.md`).

## Efecto principal (4:3, 1440×1080, 24p en 60p, 12.53 s)

| evento | t (s) | medición |
|---|---|---|
| texto «start small» | 0.000 | ya visible en el cuadro 0 |
| cambio 1 | 0.733 | clic (transiente 2–16 kHz) en 0.75 |
| cambio 2 | 1.567 | clic en 1.58 |
| cambio 3 | 2.467 | clic en 2.47 + el agudo cae de 65 a 23 dB en 80 ms → casi silencio (−27 dBFS RMS) |
| cambio 4 (caída) | 3.383 | entran graves (<150 Hz) y cuerpo de la música en 3.37 |
| salida de la lista | 4.317 | fundido de 1–2 cuadros a 60 fps |
| remate centrado | 4.900 | acorde nuevo en 4.85 |
| sale el remate | 7.717 | corte |
| fin | 12.533 | acordes cada ~1.6 s (6.45, 8.0, 9.6, 11.2) |

- Intervalos entre palabras: 0.83 / 0.90 / 0.92 / 0.93 s → pulso ≈ 0.87 s (≈69–72 bpm).
- Respiro lista→remate: 0.58 s ≈ ¾ de pulso. Remate: 2.82 s ≈ 3.25 pulsos. Cola: 4.82 s.
- Texto: palabra fija x = 584–585 px (40.6% del ancho) en todas las palabras; remate centrado en x = 727 (50.5%).
  Caja de texto y = 510–555 px (línea base 51.4% de la altura); alto de ascendente 45 px = 4.2% de la altura.
- Cámara: escala 1.0000 ±0.0003, desplazamiento < 0.4 px en 12 s (trípode). Grade constante.
- Color: muro #C59E64, negros #010A1A, pista #022C3C. Audio: −14.8 LUFS, pico +1.1 dBFS (clipeado), LRA 4.3.

## Variante silueta (16:9, 1920×1080, 29.97 fps, 8.78 s)

| evento | t (s) | ventana (fracciones x0–x1, y0–y1) | contenido |
|---|---|---|---|
| golpe 1 | 1.935 | 0.41–0.59, 0–1 (columna) | versión natural desaturada |
| golpe 2 | 2.102 | 0.15–0.85, 0.53–1 (banda baja) | negativo de la natural |
| golpe 3 | 2.269 | 0.32–0.86, 0.06–0.61 (bloque arriba-der.) | natural |
| cambio completo | 2.436 | — | natural |
| corte a plano general | 4.071 | — | silencio de 0.15 s antes |
| golpe 1 | 7.007 | 0.33–0.71, 0.42–0.60 | rojo |
| golpe 2 | 7.241 | 0.14–0.86, 0.65–0.89 | rojo oscuro |
| golpe 3 | 7.407 | 0–1, 0.42–0.83 (banda completa) | rojo |
| cambio completo | 7.574 | — | rojo |

- Cada ventana: 5 cuadros (0.167 s), la primera de la 2.ª transición 7 cuadros. Rectángulos duros, sin pluma ni borde.
- Audio: golpes tartamudeados en 1.91/2.07/2.23/2.39 y 7.06/7.22/7.38/7.54 s (≈25 ms antes de cada ventana);
  barrido de pasa-bajos tras cada cambio; silencios de ~0.15 s en 3.9 y 4.9 s. −14.1 LUFS, pico −3.7 dBFS.
- Look rojo: media del cuadro (R,G,B) ≈ (106, 8, 11); sujeto 0,0,0; viñeta fuerte; halo claro detrás de la figura.

## Tutorial (9:16, 127 s, sin voz)

Ver pasos en `SKILL.md` → «Cómo hacerlo en CapCut». Orden de capas: clip natural · color sólido (mezcla oscurecer) ·
silueta (quitar fondo + curva a 0) · trozos del clip natural con máscara rectangular/espejo (uno con filtro negativo).
