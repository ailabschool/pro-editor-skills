# Análisis · DeRmDLWoYI6 (cuaderno + mapa mental dibujado)

Referencia: reel de Instagram DeRmDLWoYI6 · 1916×1078 · 30 fps · 342 cuadros (11.4 s). Solo lo visual.
Medido cuadro a cuadro (diferencia media entre cuadros a 160×90, cajas de texto por umbral de color a resolución completa).

## Estructura (cuadros, base 0)

| Tramo | Cuadros | Dur. | Qué es |
|---|---|---|---|
| Gancho | 0–68 | 69 | Escritorio en penumbra cálida, mano que gira un portaminas; frase serif espaciada, una palabra por corte |
| Mapa mental | 69–180 | 112 | 17 fotos FIJAS de la misma hoja (diferencia entre cuadros = 0.0 dentro de cada foto) |
| Dibujo | 181–220 | 40 | Lápiz dibujando en cámara rápida, vista rasante, fondo desenfocado |
| Ojo | 221–239 | 19 | Macro de ojo cerrado; se abre en el cuadro 231 (10.º del plano), en 2 cuadros |
| Hoja arrugada | 240–341 | 102 | Cenital: dos manos hacen bola la hoja (240–262), la lanzan a la derecha (264–290) y queda el dibujo del cuaderno |

Todos los cortes son secos. No hay transiciones, zooms ni movimientos de cámara añadidos en edición.

## Gancho: frase serif espaciada

- Tipografía: serif de alto contraste (tipo Didone / Playfair Display), MAYÚSCULAS, blanco puro #ffffff, sin sombra ni contorno.
- **Alto de mayúscula: 0.186 del alto del cuadro** (200 px de 1078). Centro de la palabra: x 0.497, y 0.473. La posición no cambia.
- Una palabra (o dos cortas) a la vez, corte seco, sin animación de entrada. Cuadros de entrada y duración:

| Palabra (original) | Entra | Dura | Ancho (fracción del cuadro) | Tracking equivalente en Playfair |
|---|---|---|---|---|
| 1 | 3 | 9 | 0.642 | 0.49 em |
| 2 | 12 | 6 | 0.382 | 0.29 em |
| 3 | 18 | 6 | 0.545 | 0.29 em |
| 4 (dos palabras) | 24 | 12 | 0.684 | 0.54 em |
| 5 | 36 | 5 | 0.446 | ~0 em |
| 6 | 41 | 5 | 0.446 | 0.29 em |
| 7 (dos palabras, la última) | 46 | 23 | 0.847 (tope) | se encoge: alto 0.169 |

  Los primeros 3 cuadros van sin texto. Ritmo: 5–12 cuadros por palabra (≈4.3 palabras/s) y la última se queda 23.
  El tracking **cambia por palabra** (0 a 0.54 em): las cortas se abren mucho, y si la palabra no cabe en 0.847 del ancho
  se encoge entera (alto 0.186 → 0.169).
- **Capas**: el texto va DETRÁS del portaminas y de los objetos más cercanos a cámara (un muñeco en primer plano) y
  DELANTE de la mano y del fondo. Es un recorte a mano de los objetos cercanos, no un recorte de persona.
- Cadencia de la toma: la diferencia entre cuadros repite alto-medio-bajo cada 3 cuadros (material de ~20 fps en 30).

## Mapa mental

- 17 fotos; duraciones en cuadros: **6, 6, 9, 6, 5, 7, 7, 5, 9, 6, 6, 6, 9, 6, 6, 8, 5** (media 6.6 = 0.22 s).
- Cada foto muestra UNA palabra nueva (a veces en dos renglones) más o menos centrada, con las líneas curvas que la unen a
  otras. Las líneas y palabras NO se animan: aparecen ya escritas en la foto siguiente (stop-motion de fotos).
- Entre fotos cambian encuadre, giro (hasta ±8°) y dirección de la luz; unas muestran el espiral (izquierda), otras el borde
  derecho o inferior del bloc y la mesa oscura. Las últimas 3 abren el encuadre y dejan ver 4–7 palabras.
- Letra: manuscrita fina de bolígrafo negro; alto de mayúscula ≈ 0.065 del alto del cuadro en los acercamientos.
  Trazo de 4–6 px (0.0025–0.003 del ancho). Líneas curvas de un solo gesto, sin tocar las palabras.
- Tachados: desde la foto 12 aparecen palabras anteriores tachadas (1–2 rayas horizontales); en las dos últimas hay garabato
  apretado encima. Progresión: 1 → 1 → 1 → 1 → 4 → 4 → 5 tachadas visibles.
- Papel: acuarela con grano en relieve, color medio #c9a088; luz rasante cálida desde arriba-izquierda:
  esquina clara #e8c1a0–#f9e0c7, esquina oscura #5a3c34–#784d46. Luma p5/p50/p95 ≈ 72/132/201.

## Dibujo, ojo y hoja arrugada

- Dibujo (40 cuadros): plano rasante, hoja con garabatos de rizos; la mano tiembla por la cámara rápida (dif. 0.2–0.9).
  Fondo oscuro con juguetes desenfocados; foco en la punta.
- Ojo (19): cerrado 10 cuadros, abre en 2, abierto 7. Mitad izquierda en negro (cabello), piel naranja saturada.
- Hoja arrugada (102): bola terminada en el cuadro 22 del plano; sale entre 24 y 50 con barrido; el dibujo queda limpio.
  La toma va a ~20 fps (un cuadro repetido de cada 3).
- **Palabra final**: serif amarilla **#fdcd0a**, alto de mayúscula 0.187, ancho 0.355, centro (0.50, 0.476), tracking ~0;
  entra por corte en el cuadro 291 (51 del plano), dura **21 cuadros** y sale por corte; quedan 30 cuadros de dibujo solo.

## Etalonaje

Cálido y oscuro: negros casi puros (p1 ≈ 0–4), altas luces crema, dominante naranja-rosa; viñeta fuerte por la propia luz
(una lámpara). Grano fino. Sin aberración cromática ni resplandor.

## Paridad (reconstrucción `examples/cuaderno_mapa`)

Ver tabla al final (se llena tras el render): `Paridad medida`.

### Paridad medida

HyperFrames 0.10.36 sobre el video completo (342 cuadros, original vs `reconstruccion.mp4`):

| Medida | Valor |
|---|---|
| Cortes | 20 de 20 en el mismo cuadro (69, 75, 81, 90, 96, 101, 108, 115, 120, 129, 135, 141, 147, 156, 162, 168, 176, 181, 221, 240) |
| `measure energy` | r = 0.905, desfase 0 s, peak_ratio 0.99, mean_ratio 0.77 |
| `measure look` | same_look: true · luma 0.98 · contraste 0.80 · saturación 1.16 · calidez +4.5 |

| Técnica | Estado | Nota |
|---|---|---|
| Ritmo de palabras del gancho (cuadros de entrada y duración) | IGUAL | 3, 12, 18, 24, 36, 41, 46 |
| Tamaño y posición de la frase (alto 0.186, centro 0.497/0.473, tope 0.847) | IGUAL | |
| Tipografía serif espaciada | CASI | Playfair Display en lugar de la serif del original; el ejemplo usa tracking fijo 0.40 (el original varía 0–0.54 por palabra; la escena acepta tracking por palabra) |
| Texto entre capas (detrás del lápiz, delante del fondo) | CASI | Lápiz por código delante + máscara de brillo/zona para la mano; el original recorta a mano lápiz y muñeco |
| Toma del gancho (mano girando un portaminas, color) | FALTA | Sustituida por una toma de dominio público de 1947 en blanco y negro teñida; no hay mano que gire el lápiz |
| Mapa: 17 fotos fijas, duraciones, una palabra por foto | IGUAL | |
| Mapa: papel con grano, luz rasante, espiral, borde y mesa | CASI | Grano algo más grueso y regular; el espiral es esquemático |
| Letra manuscrita y líneas curvas | CASI | Fuente Shadows Into Light (regular, no temblorosa); curvas Bézier con temblor |
| Tachados y garabatos acumulativos | IGUAL | |
| Dibujo en cámara rápida | CASI | Garabato, perspectiva y desenfoque por código; la mano es una silueta |
| Ojo que se abre (10 cerrado, 2 abre, 7 abierto) | CASI | Tiempos iguales; el párpado por código es plano y el ojo es una miniatura pintada |
| Hoja que se hace bola y sale (22 + 24 cuadros) | CASI | Deformación y pliegues por código; faltan las dos manos |
| Dibujo revelado | IGUAL (sustituido) | Retrato CC0 pasado a lápiz en lugar del personaje con derechos |
| Palabra final de color (cuadro 51, 21 cuadros, corte) | IGUAL | #fdcd0a, alto 0.187 |
| Etalonaje cálido, viñeta, grano | CASI | Falta 20 % de contraste global; saturación 16 % arriba |
