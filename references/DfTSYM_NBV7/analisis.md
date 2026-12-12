# Análisis cuadro a cuadro — reel DfTSYM_NBV7 (tramo 0–7.75 s)

Fuente: Instagram DfTSYM_NBV7, 88.4 s, 1080×1920 vertical, 24 fps. Por pedido del usuario solo se estudian **dos técnicas**
de los primeros 186 cuadros (0–7.75 s); el resto del reel (terciopelo rojo, palabras en mayúsculas, cierre con app) queda fuera.
Medido con: diferencia de cuadros a 108×192 (cortes y apariciones), diferencia a 540×960 + componentes conexas (rectángulos de
cada tarjeta), MediaPipe face_landmarker (posición y tamaño de cada cara), perfiles de filas (texto) y HyperFrames 0.10.36.
Coordenadas en fracción del cuadro (x de izquierda, y de arriba). Cuadros en índice 0.

## Mapa del tramo

| Cuadros | s | Qué es |
|---|---|---|
| 0–4 | 0.00–0.21 | Cabeza parlante (plano medio, sentado en sofá frente a librero). Ya está la primera palabra serif «Hay». |
| 5–42 | 0.21–1.79 | **Técnica 1**: ráfaga de 15 imágenes con la cara en el mismo punto (match cut por cara) + texto serif fijo a dos columnas. |
| 43–123 | 1.79–5.17 | **Técnica 2a**: cabeza parlante (plano más abierto) + 16 tarjetas que entran cada 2 cuadros en la mitad inferior. |
| 124–185 | 5.17–7.75 | **Técnica 2b**: collage sobre negro: 6 recortes de una misma pintura + frase serif que se arma palabra por palabra. |

## Técnica 1 — ráfaga de match cuts por cara con texto encima

**Ritmo** (imagen → cuadros que vive; las imágenes son de 12 fps: cada una se repite 2 cuadros):
`3, 2, 3, 2, 3, 2, 3, 2, 2, 3, 2, 3, 2, 1, 5` = 38 cuadros, 15 imágenes en 1.58 s (**9.5 imágenes/s**).
La última se queda 5 cuadros y corta en seco a la cabeza parlante (cuadro 43).

**Cuadros fantasma** (mezcla ~50/50 de dos imágenes vecinas con un leve desplazamiento/zoom): 7, 12, 17, 22, 27, 33–34, 37, 38–39.
Uno cada ~5 cuadros; son el «pegamento» que hace que la ráfaga se sienta fluida y no estroboscópica.

**Cara alineada** (MediaPipe en las 15 imágenes; punto medio de los ojos, alto frente[10]→barbilla[152]):

| | media | desviación | rango |
|---|---|---|---|
| ojos x | 0.490 | 0.03 | 0.45–0.57 |
| ojos y | 0.288 | 0.010 | 0.274–0.304 |
| alto de cara | 0.155 H | 0.015 | 0.135–0.190 |
| giro de la cara | sin enderezar | — | −12° … +12° |

La cabeza parlante de los cuadros 0–4 tiene los ojos en (0.52, 0.30) y alto 0.146: **la ráfaga se alinea a la cara del
presentador** y la conserva. No se endereza el giro de cada retrato (se ve natural).

**Imagen como tarjeta**: cada retrato no llena el cuadro; queda como un rectángulo alrededor de la cara, de 0.72–1.0 de ancho y de
y≈0.10–0.14 a y≈0.72–0.85, con borde suave (~8 px). Fuera de la tarjeta se ve **la imagen anterior entera, con desenfoque de giro +
zoom** centrado en la cara (espiral), y debajo la de antes (realimentación). Las imágenes tienen grano fuerte y nitidez alta.
Mezcla: pinturas al óleo, fotos en blanco y negro (imágenes 2 y 7), una máscara muy clara (imagen 9): **alternan claro/oscuro y
color/BN** para que cada corte salte.

**Texto**: serif condensada (la más cercana libre es **Instrument Serif**), blanca pura, sin sombra, 6 palabras que entran en seco
en posiciones fijas y no se mueven aunque cambie la imagen. Lectura alternada izquierda/derecha:

| palabra | entra (cuadro) | columna | línea |
|---|---|---|---|
| Hay | 0 (sobre la cabeza parlante) | izquierda | 1 |
| tantas | 5 | derecha | 1 |
| personas | 14 | izquierda | 2 |
| que | 23 | derecha | 2 |
| quiero | 25 | izquierda | 3 |
| ser | 32 | derecha | 3 |
| (todo se borra) | 39 | | |

Columna izquierda alineada a la izquierda en x = 0.124; derecha alineada a la derecha en x = 0.870. Línea base 1 en y = 0.480,
paso entre líneas 0.058 H (interlineado 0.91 em, muy cerrado). Altura de mayúscula 86 px = 0.045 H → cuerpo ≈ 0.064 H.
El texto ocupa la franja del pecho, debajo de la barbilla (y 0.40): nunca tapa la cara.

## Técnica 2a — ráfaga de tarjetas sobre la cabeza parlante

Una tarjeta nueva **cada 2 cuadros (12 por segundo)**, en **corte seco** (sin escala, sin desliz, sin fundido), sin borde ni sombra,
siempre ENCIMA de las anteriores. 16 tarjetas en 31 cuadros (1.3 s); a partir del cuadro 74 la composición se queda fija hasta el
corte (2 s más) mientras sigue el subtítulo. Zona: y 0.50–1.0, x 0–1 (la mitad inferior; la cara queda libre arriba).

Rectángulos medidos (cuadro local desde 43; x, y, w, h):

| f | x | y | w | h | | f | x | y | w | h |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | .000 | .520 | .245 | .195 | | 16 | .024 | .752 | .346 | .248 |
| 2 | .063 | .697 | .274 | .205 | | 18 | .094 | .539 | .296 | .249 |
| 4 | .281 | .535 | .259 | .188 | | 20 | .374 | .751 | .339 | .249 |
| 6 | .296 | .829 | .272 | .171 | | 22 | .456 | .501 | .326 | .276 |
| 8 | .424 | .615 | .244 | .236 | | 24 | .657 | .678 | .343 | .299 |
| 10 | .659 | .524 | .230 | .170 | | 26 | .581 | .499 | .419 | .281 |
| 12 | .722 | .624 | .278 | .188 | | 28 | .322 | .683 | .356 | .298 |
| 14 | .609 | .760 | .272 | .194 | | 30 | .000 | .507 | .456 | .245 |

- **Dos fases**: 8 tarjetas chicas (≈0.26×0.19, área 0.05, fotos en blanco y negro) y luego 8 grandes (≈0.36×0.27, área 0.10,
  color) que tapan casi por completo a las chicas. Composición final: 6 tarjetas grandes visibles casi en mosaico de 2×3 con
  restos de las chicas en las rendijas.
- Cada tarjeta nueva cae lejos de la anterior (salta de lado a lado): izquierda-abajo, centro, centro-abajo, derecha…
- Cuadros sin tarjeta nueva: solo se mueve la persona (diferencia 0.2–1.3).

**Subtítulo**: sans tipo Helvética Medium (Inter Medium), negro (#0b0b0b), 1–2 líneas centradas en x = 0.26 (a la izquierda de la
cabeza), línea base 1 en y = 0.418, paso 0.0234 H, cuerpo ≈ 0.023 H. Cambia por frase: cuadros 39 (ya sobre la última imagen de la
ráfaga), 74 y 94. 2–4 palabras por línea.

## Técnica 2b — collage sobre negro

6 tarjetas que son **recortes de una misma pintura** a distinto zoom (detalle, plano medio, general). Entran en 4 golpes en 5 cuadros:
f0 (1), f1 (1), f2 (2 a la vez), f4 (2 a la vez); luego quietas 57 cuadros. Corte seco, sin borde ni sombra.
Las de f2 entran **DETRÁS** de las existentes (capas hacia dentro); las de f4 encima.

| f | x | y | w | h | capa |
|---|---|---|---|---|---|
| 0 | .324 | .395 | .352 | .225 | 3 |
| 1 | .620 | .592 | .307 | .141 | 4 |
| 2 | .096 | .266 | .300 | .215 | 1 (detrás) |
| 2 | .126 | .705 | .717 | .215 | 0 (detrás) |
| 4 | .180 | .180 | .663 | .120 | 5 |
| 4 | .644 | .026 | .258 | .182 | 6 |

Frase serif blanca en 3 líneas alineadas a la izquierda en x = 0.12, línea base 1 en y ≈ 0.648, paso ≈ 0.036 H, cuerpo ≈ 0.034 H,
espacio entre palabras ancho (≈0.4 em, como texto justificado). Palabras en los cuadros locales 0, 5, 14, 25, 33, 39, 46
(≈3 palabras/s). El texto va encima de las tarjetas.

## Color

Cabeza parlante: luz natural cálida, sin grano, sin viñeta. Ráfaga: tonos de óleo oscuros y cálidos con grano fuerte.
HyperFrames look del tramo: luma 77, contraste 52.6, saturación 0.225, calidez 16.6.

## Paridad (reconstrucción `examples/tarjetas_cabeza`, mismo tramo de 186 cuadros)

HyperFrames: energía **r = 0.911, lag 0 s**, mean_ratio 0.80, peak_ratio 0.76. Look: luma 0.99, contraste 0.94, saturación 0.98,
calidez +4.1, `same_look: true`. Cortes duros (HyperFrames) en 43 y 124 en los dos. Diferencia por cuadro: los 46 eventos del
original (>4) caen en el mismo cuadro en la reconstrucción.

| Técnica | Estado | Nota |
|---|---|---|
| Ritmo de la ráfaga (15 imágenes, 3-2-3-2…, cortes en los mismos cuadros) | IGUAL | r por cuadro 0.76 |
| Cara alineada al mismo punto y tamaño (MediaPipe + semejanza) | IGUAL | ojos (0.49, 0.288), alto 0.155 |
| Imagen como tarjeta + fondo = imagen anterior girada/ampliada | CASI | la espiral del original es más marcada y sus fuentes más variadas; energía de la ráfaga 13.5 vs 19.5 |
| Cuadros fantasma 50/50 | IGUAL | mismos cuadros |
| Texto serif fijo a dos columnas, palabra por palabra | IGUAL | Instrument Serif, mismas posiciones y cuadros |
| Tarjetas cada 2 cuadros en seco, 2 fases, mismas posiciones | IGUAL | r por cuadro 0.79 |
| Composición final que se queda | IGUAL | |
| Subtítulo sans negro junto a la cabeza | IGUAL | Inter Medium en lugar de Helvética |
| Collage negro: recortes de una pintura, capas detrás/encima, frase serif | IGUAL | r por cuadro 0.99 |
| Persona | sustituida | clip PD de los años 20 (blanco y negro, más suave que el original) |
