# De7QfA0T7fO — análisis medido (edit 1‑bit de alto contraste)

Fuente: reel de Instagram De7QfA0T7fO. 8.92 s, 1080×1920, 25 fps, 223 cuadros. Solo se analizó lo visual. El material del
original (animación con derechos) **no** se reutiliza: aquí solo hay números. Scripts de medición: `work/De7QfA0T7fO/m/`.

## Formato
- Cuadro vertical negro; la imagen vive en una **franja horizontal centrada**: y = 608–1311 de 1920 (704 px; 31.7 %–68.3 % del alto;
  proporción 1.534:1 ≈ 3:2). Arriba y abajo: negro puro (36.7 % de imagen, 63.3 % de barras).
- Sin texto añadido, sin subtítulo, sin color (saturación ≈ 0 en todos los cuadros).

## Cortes (cuadro inicial → duración en cuadros)
`0→7 · 7→12 · 19→15 · 34→16 · 50→14 · 64→17 · 81→14 · 95→14 · 109→7 · 116→7 · 123→6 · 129→8 · 137→6 · 143→8 · 151→14 · 165→7 · 172→7 · 179→7 · 186→9 · 195→6 · 201→7 · 208→8 · 216→6 · 222→1`

- 24 planos en 223 cuadros: media 9.3 cuadros (0.37 s). Primera mitad (0–108): 12–17 cuadros (0.5–0.7 s). Segunda mitad: 6–8 cuadros
  (0.24–0.32 s), con dos respiros de 14 (ojo) y 9 (estrobo).
- Todos los cortes son **secos** (sin disolvencias ni destellos). El último cuadro (222) repite el plano 0: el reel hace bucle.
- Dentro del plano 109–115 la imagen cambia **cada cuadro** (7 acomodos distintos de letreros; van de ~2 a ~8 letreros visibles).
- Plano 186–194: **estrobo** cuadro sí / cuadro no (blanco 21.8 % ↔ 19.7 %, negro 54 % ↔ 65 %: desaparece el dibujo fino y el resplandor).

## Umbral (histograma dentro de la franja)
| | negro puro (≤16) | sombras 17–60 | medios 61–194 | luces 195–238 | blanco puro (≥239) |
|---|---|---|---|---|---|
| Promedio del reel | 38.0 % | 8.9 % | 13.4 % | 8.3 % | 31.4 % |

- El 69 % de los píxeles es negro o blanco puro. Los «medios» no son gris liso: son **punteado 1‑bit** (tramado de difusión de error,
  punto de ~1 px a 1080 de ancho) que la compresión promedia. Autocorrelación horizontal del punteado: 0.58 a 1 px, 0.44–0.5 de 2 a 7 px.
- El punteado es **fijo** entre cuadros de un plano quieto (diferencia media 1.9/255): no hierve.
- Por plano (negro % / blanco %): 0: 2/96 · 7: 77/15 · 19: 58/9 · 34: 31/44 · 50: 17/54 · 64: 31/31 · 81: 18/45 · 95: 21/7 · 109: 63/25 ·
  116: 19/11 · 123: 66/6 · 129: 20/29 · 137: 31/35 · 143: 28/49 · 151: 8/78 · 165: 64/6 · 172: 43/24 · 179: 44/31 · 186: 57/20 · 195: 74/7 ·
  201: 46/20 · 208: 77/7 · 216: 37/36. Alterna planos «casi negros» y «casi blancos»: de ahí el golpe en cada corte.

## Resplandor (bloom)
- Alrededor de las formas blancas hay un halo que se convierte en punteado: ~30 px de alcance a 1080 de ancho (2.8 % del ancho).
- Solo nace de lo que ya es blanco (no levanta los negros lejanos: el negro puro se mantiene en 38 %).

## Sacudida y movimiento
- Planos quietos: 0 px (correlación de fase 0.97–1.0).
- Animación «a treses»: en el plano 34–49 la imagen sube 1.5–2.2 px cada 3 cuadros (cuadros 36, 40, 43, 46, 49).
- Plano 64–80: deriva vertical de −0.3 a −3 px por paso, cada 2–3 cuadros.
- Contador (19–33): vibración de ±1–3 px en x/y cada cuadro + los dígitos cambian cada cuadro (diferencia media 10–23/255).
- Golpe de cámara (plano 50–63): quieto 7 cuadros y luego saltos de 52 px en vertical (cuadro 57), 41 px en horizontal (59) y
  regreso en dos pasos de −13 y −12 px (62–63). Es 4.8 % del ancho / 7.4 % del alto de la franja.
- Plano 172–178: temblor de 1.3–1.4 px cada 2 cuadros.

## Paridad (reconstrucción `examples/siluetas_contraste/`, 223 cuadros)
HyperFrames 0.10.36: **energy r = 0.946, lag 0 s, peak_ratio 1.03, mean_ratio 1.10** · look: luma 0.98, contraste 1.00
(47.8/85.9 vs 46.8/85.8), ambos 100 % blanco y negro. Cortes detectados: 28 de 29 en los mismos cuadros.
Histograma: blanco 40.8 % (ref 31.7), negro 41.4 % (ref 38.0); correlación por cuadro del % de blanco 0.92 y del % de negro 0.87.

| Técnica | Estado | Nota |
|---|---|---|
| Franja centrada con barras negras | IGUAL | mismos píxeles (608–1311) |
| Cortes cuadro a cuadro (24 planos) | IGUAL | misma lista de duraciones |
| Umbral blanco/negro por plano | CASI | los niveles automáticos dejan menos medios (17.7 % vs 30.4 %); baja el objetivo de `niveles` para más punteado |
| Punteado 1‑bit fijo | CASI | ruido azul por umbral en vez de difusión de error: mismo grano, sin los «gusanos» del original |
| Resplandor de los blancos | IGUAL | 2.8 % del ancho, solo sobre blancos |
| Contador digital | IGUAL (técnica) | 7 segmentos por código, textos propios |
| Letreros que se multiplican | IGUAL (técnica) | palabra propia «ALERTA», 7 acomodos, uno por cuadro |
| Espiral, ojo, esfera, figuras | CASI | dibujados por código, más simples que la ilustración del original (a propósito: no se copia) |
| Sacudidas y golpes | CASI | mismos valores; el golpe del cuadro 57 no llega a contarse como «salto» porque el plano sustituto es más uniforme |
| Estrobo | IGUAL | cuadro sí / cuadro no |
| Bucle (último cuadro = primero) | IGUAL | |
