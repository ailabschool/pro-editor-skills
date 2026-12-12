# DfHtML4IP_9 — «glitch onírico con terminal»: mediciones

Original: 43.5 s, 1080×1920, **60 fps** (2610 cuadros), VP9. Solo se midió lo visual. La reconstrucción va a 30 fps.
Método: decodificación completa a 270×480 (brillo, saturación y diferencia por cuadro), franja a resolución completa
(texto, plataforma, etiquetas) y hojas ampliadas de los momentos clave.

## Estructura
- **Franja**: la imagen ocupa solo de y = 566 a 1353 px (0.2948–0.7047 del alto): 1080×787, proporción 1.37:1
  (casi 4:3). Arriba y abajo, negro puro. Nada sale de la franja.
- **No hay «planos» ni pantallas negras con texto por separado: es un estrobo.** Periodo de 15 cuadros a 60 fps
  (0.25 s, 4 Hz): **8 cuadros de imagen (0.133 s) + 7 de negro (0.117 s)**, con fase de 4 cuadros (el primer destello
  va del cuadro 4 al 11). El 91.5 % de los 2610 cuadros cumple el modelo `(cuadro − 4) mod 15 < 8`.
- El texto, las etiquetas y la plataforma **nunca se apagan**: son lo único visible en los 7 cuadros negros.
- **Dentro de cada destello de 8 cuadros hay 3 exposiciones: 4 cuadros + 3 cuadros + 1 cuadro** (p. ej. brillo
  78 → 169 → 84). La segunda suele ser el negativo, la versión quemada, o la imagen siguiente moshada con la actual.
- Cada destello es una imagen distinta (a veces la misma repetida 2 destellos, la segunda en negativo o quemada).
  Son 170 destellos en 43.5 s.
- Excepciones medidas (el 8.5 % restante):

| Tiempo (s) | Cuadros@60 | Qué pasa |
|---|---|---|
| 7.57–8.20 | 454–492 | imagen sostenida 0.63 s (3 fotos seguidas sin negro) |
| 12.82–13.05 | 769–783 | destello largo de 14 cuadros |
| 19.57–20.32 | 1174–1219 | blanco total (brillo 234) y luego 0.62 s de negro con texto |
| 24.07–24.95 | 1444–1497 | blanco total 0.27 s, 5 cuadros de negro, imagen 0.53 s |
| 25.20–26.13 | 1512–1568 | negro largo con golpes blancos de 1–2 cuadros (25.42, 25.55, 26.83) |
| 28.13–28.82 | 1688–1729 | 0.68 s de negro entre dos golpes blancos de 4 cuadros |
| 33.07–34.70 | 1984–2082 | **sostenido de 1.63 s sin negro**: la imagen cambia cada 15 cuadros (barrido vertical, negativo desenfocado, blanco con barrido, umbral duro, foto con parpadeo) |
| 34.82–35.45 | 2089–2127 | destello de lente sobre negro y foto de 0.38 s |
| 42.4–43.5 | 2548–2610 | parpadeos de 1–2 cuadros y el contorno arcoíris que se derrite |

## Exposición
- Brillo medio de la franja en los destellos: de 14 a 245 (media 122; el 55 % de los cuadros del video tiene imagen). Reparto por cuadro:
  12 % muy oscuros (< 60), 28 % medios-bajos (60–110), 44 % brumosos (110–170), 12 % quemados (170–222),
  4 % blanco total (> 222, nivel 234–245).
- Los negros nunca son negros dentro de la imagen: piso levantado ~30 % del brillo medio (bruma), más halo.
- Negro entre destellos: brillo 2–5 (solo texto, etiquetas y plataforma).
- Viñeta fuerte en casi todas las fotos (esquinas ~45 % más oscuras); las quemadas casi no la llevan.

## Color
- Casi monocromo: saturación media (máx − mín de RGB) de 6 sobre 255 en los destellos.
- El color aparece solo como **filo de aberración rosa/verde** (el verde hacia un lado, rojo+azul hacia el otro,
  6–14 px a 1080 de ancho, estimado a ojo en hojas ampliadas) y como **anillos de falso color** rosa y menta en las
  altas luces (halos alrededor del sol o de un hueco). Solo 18 cuadros (los destellos de 6.57–7.2 s) pasan de saturación 20 (máx. 53).
- La plataforma es casi neutra en los negros (blanco, menta muy pálido, rosa muy pálido); el tinte se nota sobre las fotos.

## Fallas (por destello)
- **Bloques**: rectángulos alineados a retícula de ~16 px, 16–64 px de alto y 64–450 px de largo, corridos
  40–160 px en horizontal. Entre 0 y ~10 por destello.
- **Barrido vertical** (pixel drag): columnas que repiten un valor hacia abajo; domina en los cuadros blancos del
  sostenido (33.3–33.8 s).
- **Datamosh**: la segunda exposición del destello mezcla la foto siguiente deformada por los bordes de la actual.
- **Tirón**: una banda de 6–40 px de alto se corre ±30 px durante 1 cuadro (1 de cada 4 cuadros).
- **Halo**: altas luces desenfocadas (radio ~28 px) sumadas; en las fotos quemadas se come los bordes.
- **Umbral duro** a blanco y negro puros, 1 destello (34.23 s).
- **Líneas horizontales de ruido**: tramos de 1–2 px de alto y 20–260 px de largo, 0–5 por ciclo.
- Diferencia media entre cuadros consecutivos dentro de un destello: 5–9 (casi fija); el movimiento lo pone el estrobo.

## Texto «terminal»
- Columna fija en x = 562–715 px (0.520–0.662 del ancho), primer renglón en y = 119 px de la franja (0.151).
- **No es monoespaciada**: es una sans proporcional seminegra muy pequeña (con glifos griegos) con forma de código
  (sangrías de 4 espacios, renglones en blanco). Cuerpo ~7 px, interlínea 8.1 px (0.0075 del ancho), ≤ 40 caracteres
  por renglón. Sustituto libre: Inter SemiBold (igual de ancho). Si se quiere el aire de terminal: IBM Plex Mono Medium
  a 0.0062 (VT323 y JetBrains Mono quedan demasiado anchas para la columna).
- **Ritmo**: +3 renglones por ciclo de 0.25 s = **11.5 renglones/s** (~230 caracteres/s). Llega a 33–34 renglones y
  **se reinicia cada 2.875 s** (11–12 ciclos): unos 15 reinicios en 43.5 s. No se desplaza: se borra y vuelve a empezar.
- Blanco (~220) sobre lo oscuro; sobre las fotos quemadas se ve gris (resta), nunca desaparece.
- **Etiquetas**: pares numéricos «516.49 / 546.21» del mismo cuerpo, gris 45–165 (estimado), regados por toda la franja;
  cambian de lugar cada ciclo; la cantidad salta entre 0 (casi la mitad de los ciclos) y ~40.

## Plataforma
- Caja en x = 564–1002 px (0.522–0.928), y = 639–693 px de la franja (0.812–0.881). Mitad baja: losa de 28 px con
  rayado horizontal de 2 px; mitad alta: «relieve» de ruido que cambia cada ciclo. Resplandor ~9 px.
- A veces se reduce a una línea de 5 px (24–25 s, 28 s). Sobre las fotos se ve blanca con filo rosa.

## Contorno arcoíris (42.8–43.5 s)
- Forma de ojo de ~0.35 × 0.21 de la franja, centro (0.42, 0.42), relleno blanco-gris, resplandor ancho y filo de
  ~10 px que se abre en arcoíris (canales corridos ±12 px). En 0.6 s escurre hacia abajo por columnas y termina en
  manchas de color saturado sobre negro (último cuadro).

## Paridad de la reconstrucción (examples/glitch_terminal, 15.2 s a 30 fps)
Tramos del original: 0–8.2 s, 24.07–26.2 s, 33.07–35.47 s y 41.07–43.5 s, en ese orden.

Números (original remuestreado a 30 fps contra la reconstrucción, 455 cuadros):

| Medida | Original | Reconstrucción |
|---|---|---|
| HyperFrames `measure energy` | — | r = 0.875, desfase 0 s, peak_ratio 0.98, mean_ratio 0.91 |
| HyperFrames `measure look` | luma 23.5 · contraste 38.3 · bw_share 0.93 · saturación 0.017 | luma 23.8 · contraste 38.7 · bw_share 0.83 · saturación 0.238 (`same_look: false` solo por saturación) |
| Cuadros prendido/apagado iguales | — | 99.8 % (454 de 455) |
| Correlación del brillo por cuadro | — | r = 0.90 (tramos: 0.85 · 0.97 · 0.93 · 0.85) |
| Brillo medio de la franja (todos / prendidos) | 75.7 / 115.4 | 76.2 / 116.1 |
| Saturación media máx−mín (prendidos) | 6.1 | 6.1 |
| Diferencia media entre cuadros | 39.6 | 30.3 |

Sobre la saturación: HyperFrames da 14× más en la reconstrucción, pero medida directa por píxel (máx−mín de RGB, y
también S de HSV ponderada por brillo: 0.19 original contra 0.06) sale igual o menor. No pude reproducir su número;
la sospecha es que una de sus 30 muestras cae en el último cuadro (manchas arcoíris), que en la reconstrucción dura
más. Queda anotado como pendiente.

`measure cuts` no sirve aquí: con el estrobo todo cuadro es «corte» (detecta 5 en cada video, en sitios distintos).

| Técnica | Paridad | Nota |
|---|---|---|
| Franja 1080×787 | IGUAL | mismas filas |
| Estrobo 8/7 y excepciones | IGUAL | 99.8 % de cuadros; a 30 fps se pierden golpes de 1 cuadro@60 |
| Exposición 4+3+1 | IGUAL | brillo por destello tomado del original |
| Sobreexposición, bruma, negro, blanco total | IGUAL | brillo medio 116.1 contra 115.4 |
| Negativo, umbral duro | IGUAL | |
| Halo y viñeta | CASI | el original tiene bruma con más volumen (parece niebla 3D), aquí es halo plano |
| Aberración rosa/verde | CASI | misma saturación media; el original la concentra en filos y aquí va pareja en toda la foto |
| Anillos de falso color (6.6–7.2 s) | CASI | el original llega a un rosa pleno en toda la imagen; aquí quedan en rosa/menta sobre gris |
| Bloques, tirón, líneas de ruido | CASI | misma forma; la energía entre cuadros queda 23 % abajo |
| Barrido vertical | CASI | en el original parece ordenado por brillo (pixel sort); aquí es arrastre de columnas |
| Datamosh | CASI | es un remapeo por bordes, no vectores de movimiento reales: da la mancha, no el «arrastre» entre cuadros |
| Texto terminal (ritmo, reinicio, posición) | IGUAL | 11.5 renglones/s, reinicio a 2.875 s, misma columna |
| Tipografía del texto | CASI | Inter SemiBold en lugar de la sans original (no identificada) |
| Etiquetas numéricas | CASI | cantidad y gris estimados a ojo |
| Plataforma | CASI | misma caja, losa rayada y resplandor; el relieve del original parece un objeto 3D y aquí es un perfil de ruido |
| Contorno arcoíris derretido | CASI | mismo momento y lectura; la forma, el goteo y las manchas finales son más simples |
| Destello de lente | CASI | arco y bruma; sin los reflejos secundarios |
| Paisajes | (sustituidos) | el original usa imágenes generadas (ruinas, lobo, cuevas); aquí fotos de dominio público, fijas |
| Movimiento dentro de la foto | FALTA | en el original algunas fotos tienen deriva o hilos animados; aquí cada destello es una foto fija (hay `deriva` en px, sin usar en el ejemplo) |

