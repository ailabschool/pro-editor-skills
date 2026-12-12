# Análisis: «B-roll de viaje con una palabra al centro»

Referencias (mismo estilo, medidas juntas): Instagram **DdNV-5dRAqI** (49.8 s) y **Df_HqhsOl46** (51.3 s).
Ambas 1080×1080, 24 fps. Medido cuadro a cuadro con OpenCV (`an/scan.py`, `hook.py`, `shadow.py`, `pct.py`, `motion.py`)
y HyperFrames 0.10.36 (`measure cuts|energy|look`). Solo lo visual.

## Estructura (las dos piezas)
1. **Gancho «nota de rescate»** (DdNV 0–3.333 s = 80 cuadros; Df_H 0–4.208 s = 101 cuadros): un solo plano fijo de
   paisaje con un bloque de texto arriba a la izquierda que se arma palabra por palabra.
2. **Palabra centrada**: el resto del video, UNA palabra a la vez al centro, cambiando en seco al ritmo de la voz, sobre
   planos de paisaje/viaje.
3. **Cierre en bucle**: el último plano es el MISMO plano del gancho (DdNV 46.42–49.8 s = plano 1; Df_H 47.83–51.3 s = plano 1),
   ya sin la nota: el reel cierra donde empezó para que el loop no se note.

## Cortes (HyperFrames + diferencia de cuadros, idénticos)
| Reel | Inicios de plano (s) | Duración de planos (s) |
|---|---|---|
| DdNV | 0 · 3.333 · 5.708 · 9.25 · 12.75 · 15.0 · 18.917 · 22.208 · 27.625 · 31.75 · 36.875 · 40.875 · 43.042* · 46.417 | 3.33 · 2.38 · 3.54 · 3.50 · 2.25 · 3.92 · 3.29 · 5.42 · 4.13 · 5.13 · 4.00 · 2.17 · 3.38 · 3.39 |
| Df_H | 0 · 4.208 · 8.708 · 13.917 · 17.875 · 21.208 · 26.208 · 29.292 · 32.542 · 35.375 · 38.542 · 43.125 · 47.833 | 4.21 · 4.50 · 5.21 · 3.96 · 3.33 · 5.00 · 3.08 · 3.25 · 2.83 · 3.17 · 4.58 · 4.71 · 3.50 |

\*43.042 lo pierde HyperFrames (plano en mano muy movido → pies POV); sí sale en la diferencia de cuadros.
- **Planos de 2.2–5.5 s, mediana ≈ 3.5 s** (no 1–3 s): el ritmo lo lleva la palabra, no el corte.
- **Todos los cortes son secos** y caen **en el mismo cuadro que un cambio de palabra** (cortar sobre la palabra).
- Sin transiciones, sin destellos de corte, sin zooms de montaje.

## Palabra centrada (medida en 1100+ cuadros)
| Medida | DdNV | Df_H |
|---|---|---|
| Palabras por segundo (promedio tras el gancho) | 3.3–3.5 | 2.9 |
| Cuadros por palabra: mediana / rango | 5 (0.21 s) / 2–25 | 6 (0.25 s) / 2–27 |
| Histograma (cuadros) | moda en 3–5; 70 % entre 3 y 8 | moda en 3–4; 70 % entre 2 y 9 |
| Entrada / salida | corte seco (aparece completa en 1 cuadro, sin fundido ni escala) | igual |
| Huecos sin palabra | ninguno (siempre hay una palabra) | 1 cuadro tras el gancho (cuadro 101) |
| Alto de x | 0.058 del cuadro (63 px) | 0.051 (55 px) |
| Centro vertical de la banda de x | y = 0.502 | y = 0.509 |
| Centro horizontal | 0.50 (centrado por tinta) | 0.50 |
| Tipografía | grotesca neo-Helvética Bold muy apretada → **Inter 800 (ExtraBold), tracking −0.065 em** | más pesada → Inter 800, −0.06 |
| Color | blanco puro #ffffff (sobre el etalonaje) | #ffffff |
| Sombra | muy suave: ~5 % de oscurecimiento a 3–6 px que se apaga hacia 50 px → σ ≈ 0.011 del cuadro, opacidad 0.25 | casi nula (σ 0.011, op 0.12) |
| Palabra larga | «recommended» llega a 0.65 del ancho; no se reduce | igual |
Siempre minúsculas, sin puntuación (salvo apóstrofos).

## Gancho «nota de rescate»
### DdNV (blanco con sombra suave)
Palabras en orden y cuadro de entrada: 2 · 12 · 16 · 23 · 26 · 30 · 43 · 49 · 55 (≈ 3 palabras/s, siguiendo la voz).
Cada palabra aparece entera en 1 cuadro; el bloque desaparece con el corte (cuadro 80).
| # | x (izq. tinta) | y (línea base) | alto de x | rol |
|---|---|---|---|---|
| 1 | 0.094 | 0.212 | 0.055 | arranque, chica-mediana |
| 2 | pegada a la 1 (+0.008) | 0.279 | 0.083 | grande, baja medio renglón |
| 3 | 0.370 | 0.357 | 0.070 | grande |
| 4 | 0.740 | 0.449 | 0.032 | chica (palabra función) |
| 5 | 0.787 | 0.519 | 0.042 | chica |
| 6 | 0.523 | 0.602 | 0.072 | **palabra clave: cicla tipografías** |
| 7 | 0.528 | 0.653 | 0.032 | chica |
| 8 | 0.463 | 0.722 | 0.046 | mediana |
| 9 | 0.407 | 0.796 | 0.058 | remate |
Composición en **cascada**: cada palabra arranca cerca de donde terminó la anterior y baja; renglones que se tocan
(interlineado negativo), el bloque va de x 0.09 a 0.93 y de y 0.15 a 0.80.

**Ciclo de tipografías de la palabra clave** (cuadros 30–79): cambia cada **2 cuadros**, periodo **12 cuadros (0.5 s)**,
siempre en este orden: sans bold → rótulo geométrico → mono de píxel → símbolos (≉✱∗·✕⌋♪) → serif de losa → itálica gruesa.
Equivalentes libres: Inter 800 · Righteous · VT323 · DejaVu Sans (símbolos) · Alfa Slab One · Alfa Slab One inclinada 0.28.

### Df_H (negro sobre cielo claro, sin sombra)
Entradas: 0 · 5 · 6 · 16 · 26 · 37 · 41 · 44 · 51 · 56 · 69 · 70 · 72; completo en 3.0 s y quieto 1.2 s hasta el corte.
Renglones (y = línea base): 0.120 · 0.222 · 0.306 · 0.420; palabras normales con alto de x 0.037–0.042, grandes 0.050–0.065,
**superíndices** 0.017–0.023 colocados arriba del renglón («a», «was», «on the») y separados 0.015–0.02 de la anterior.
Color #0b0d0c, Inter 900 con tracking −0.075 (letras que se tocan). Funciona porque el tercio superior es cielo claro.

## Etalonaje (por plano; p2 / p50 / p98 por canal, sin la banda del texto)
| Reel · plano | p2 | p50 | p98 | Luma | Sat (HSV) |
|---|---|---|---|---|---|
| DdNV 1 (gancho, cañón) | #191f03 | #b18f3f | #eed088 | 126 | 161 |
| DdNV 2 (en mano, desierto) | #0f1303 | #c0873d | #eedcb7 | 108 | 165 |
| DdNV 3 (cañón, personas de espaldas) | #193208 | #756942 | #daddb9 | 97 | 124 |
| DdNV 4 (calle, verde pálido) | #426027 | #b3c382 | #e8e6c2 | 182 | 89 |
| DdNV 5 (pies POV) | #00362c | #979d65 | #c3d3ad | 152 | 91 |
| Df_H 1 (gancho, montaña y cielo) | #020908 | #568489 | #bfd4c5 | 95 | 171 |
| Df_H 2 (cascada) | #09271e | #7c7d46 | #d9d0b7 | 99 | 109 |
| Df_H 3 (rocas, oscuro) | #07100b | #4f5144 | #8d8774 | 79 | 62 |
| Df_H 4 (lago) | #000c0a | #3f4a41 | #949280 | 67 | 87 |
Rasgos comunes: **sombras verde-cian** (G > R, B), **altas crema/amarillo pálido** que no llegan a 255 (p99 165–226),
negros levantados en los planos claros (p1 hasta 65–93), medios amarillo-verdosos; contraste moderado; G−(R+B)/2 = +10…+40.
Material suave (poco detalle fino), sin grano visible (la compresión lo borró), halación leve en altas, viñeta muy leve.
Destellos de luz / orbes verdes y desenfoque de movimiento vienen del propio material (lente y cámara en mano).
HyperFrames `look` del original: DdNV luma 138.6, contraste 53, saturación 0.413, calidez 51.1;
Df_H luma 104.9, contraste 44, saturación 0.339, calidez −0.3.

## Cámara
Mayoría de planos **fijos** (jitter < 0.2 px/cuadro): gancho y cierre siempre fijos. 3–4 planos por reel **en mano**
(jitter 55–77, deriva de 3–9 px/cuadro a 1080) con desenfoque de movimiento; paneos lentos de ~3 px/cuadro.

## Reconstrucción y paridad
Ejemplo `examples/palabra_viaje/` (dos EDL con los tiempos exactos: gancho + ~10 s).
| Medida HyperFrames | DdNV (0–13.5 s) | Df_H (0–14.4 s) |
|---|---|---|
| Cortes | 0 · 3.333 · 5.708 · 9.25 · 12.75 = original | 0 · 4.208 · 8.708 · 13.917 = original |
| energy r / lag | 0.778 / 0 s | 0.973 / 0 s |
| energy mean_ratio | 0.72 | 1.77 |
| look luma / contraste / saturación | 0.96 / 0.98 / 1.03 | 0.95 / 0.95 / 0.91 |
| calidez (diferencia) | −1.0 | +6.5 |
| same_look | true | true |

| Técnica | Estado | Nota |
|---|---|---|
| Cortes en el cuadro exacto y sobre la palabra | IGUAL | |
| Palabra centrada: tamaño, posición, ritmo, corte seco | IGUAL | tiempos copiados del original |
| Tipografía de la palabra | CASI | Inter 800 −0.065 vs Helvetica Neue Bold; Inter es un poco más ancha |
| Sombra suave | IGUAL | |
| Gancho: entrada palabra a palabra, tamaños y posiciones | IGUAL | |
| Gancho: ciclo de 6 tipografías cada 2 cuadros | IGUAL | tipografías libres equivalentes, no las mismas |
| Gancho negro con superíndices (Df_H) | CASI | el cielo del material NPS es menos limpio que el del original |
| Etalonaje (sombras verdes, altas crema, negros levantados) | IGUAL | curva por canal a los p2/p50/p98 medidos |
| Halación / suavizado / viñeta / grano leve | IGUAL | |
| Cámara en mano + desenfoque de movimiento | CASI | sintética (suma de senos); DdNV energy 0.72: el material en mano del original se mueve más |
| Destello de luz | CASI | fuga radial sintética; en el original viene del lente |
| Movimiento total Df_H | CASI | mean_ratio 1.77: las nubes en timelapse se mueven más que las rocas del original |
| Personas de espaldas / POV / espejo del auto | FALTA (a propósito) | no se copian personas; se sustituye por paisaje NPS |
