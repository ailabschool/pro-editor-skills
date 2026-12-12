# Análisis — reel DfuhFHFRuPM (edit motivacional con palabra gótica)

Fuente: Instagram DfuhFHFRuPM · 72.15 s · 1080×1920 · 29.97 fps (2161 cuadros). Solo se analizó la imagen.
Método: diferencia cuadro a cuadro a 108×192 (umbral adaptativo), hojas de contacto de los 2161 cuadros, cajas de
tinta a resolución completa (umbral blanco > 225) y HyperFrames 0.10.36 (`measure energy | look | cuts`).

## 1. Ritmo de corte

| Medida | Valor |
|---|---|
| Cambios de imagen detectados | 195 en 72.1 s (2.70 por segundo) |
| Planos «de verdad» (≥ 4 cuadros) | 78 · mediana 0.52 s · media 0.81 s · p25 0.27 s · p75 1.11 s · máx 4.17 s |
| Cambios de 3 cuadros (series a 10 fps) | 67 (páginas de libro 1409–1471; fotocopias 1946–2063; rostro de umbral 552–570) |
| Cambios de 1–2 cuadros (fugas, estática, falla) | 50 |
| Planos largos | solo las 3 tomas aéreas cenitales: 4.17 s, 4.10 s y 2.17 s (cuadros 1084–1397) |
| Bloques de corte parejo | 447–483: tres planos de 12 cuadros exactos (0.40 s) antes de la falla |
| Luminancia media | 76/255; 28 % de los cuadros por debajo de 40; 54 cuadros (2.5 %) en blanco de quemado |

Todo entra por **corte seco**. No hay disolvencias ni empujes de transición; las «transiciones» son cuadros insertados
(fuga de luz, blanco, estática, barras).

## 2. Texto

### Subtítulo (frase completa)
- Sans negrita blanca, centrada, **la frase entera aparece de golpe** (no palabra por palabra) y **cruza los cortes**.
- Tipografía: grotesca tipo Inter Bold. Con Inter Bold a 58–59 px el renglón medido (601 px) coincide.
- Tamaño de fuente 0.0305 del alto (≈ 58 px en 1920); altura de x+ascendentes 42–54 px; interlínea 65 px (1.11).
- Posición: bloque centrado en x 0.50, **y 0.747** (2 renglones: 0.730 y 0.764; 5 renglones: 0.682–0.811).
- Ancho máximo de renglón 0.59–0.64 del ancho; 1 a 5 renglones (lo más común 2–3); sin caja, sombra suave difusa.
- Ritmo (lectura de hojas, ±3 cuadros): frases de 2.1–5.9 s; 2.7 palabras/s en las frases normales
  (10 palabras en 3.7 s, 13 en 4.8 s, 11 en 4.0 s) y hasta 3.9–4.1 palabras/s en las largas (24 palabras en 5.9 s).
  Las preguntas de una palabra duran ~1.0–1.3 s.
- Se apaga mientras hay palabra gótica en pantalla. Sobre los cuadros de blanco casi desaparece (no se compensa).

### Palabra / frase gótica
| Uso | Cuadros | Duración | Ancho de tinta | Alto de tinta | Centro y | Fondo |
|---|---|---|---|---|---|---|
| Pregunta de apertura (4 palabras) | 73–101 | 29 c (0.97 s) | 0.855 | 0.062 | 0.500 | negro #151311 |
| Dos palabras repetidas ×4 | 138–160, 201–223, 264–286, 324–347 | 22–24 c, cada 63 c (2.1 s) | 0.644 | 0.0745 | 0.499 | sobre el plano |
| Palabra clave 1 («walk.») | 810–839 | 30 c (1.00 s) | 0.791 | 0.152 | **0.667** | bosque casi negro |
| Palabra clave 2 («rise.») | 1011–1038 | 28 c (0.93 s), cruza un corte | 0.618 | 0.109 | 0.520 | fuego |
| Palabra clave 3 («good.») | ~1170–1197 | ~28 c | 0.78 | 0.18 (con descendente) | 0.51 | toma aérea |
| Frase de 3 palabras con punto | 1472–1516 | 45 c (1.50 s) | 0.894 | 0.070 | 0.499 | nieve B/N |
| Cierre: 4 renglones | 2065–2145 | 81 c (2.70 s) | 0.78 (renglón mayor) | 0.05 por renglón, paso 0.07 | 0.498 | negro #1a1714 |

- Letra gótica tipo «Old English»; blanca pura, sin sombra ni contorno, minúsculas con **punto final** en las palabras clave.
- **Entra y sale por corte: caja de tinta idéntica en todos sus cuadros (sin fundido, sin escala, sin temblor).**
- Tipografía libre más cercana: **UnifrakturCook Bold** (OFL); alternativas UnifrakturMaguntia (más fina) y Pirata One.

## 3. Etalonaje por plano (ejemplos medidos, color medio BGR→hex)
| Plano | Look | Notas |
|---|---|---|
| 0–72 ciudad de noche | neón azul/magenta + destellos turquesa | destello = velo #6fd8d4 al ~58 % con marco de fotograma de esquinas redondeadas; cuadros 0–8, 25–26, 44, 55–60 |
| 102–128 | verde visión nocturna | negro → #0f5a14 → #37c23a → #c8ffb0, luminancia media 47 |
| 160–177 | ámbar oscuro | luminancia 32 |
| 201–223 | verde azulado muy oscuro | luminancia 24 |
| 517–569 | monocromo de umbral con grano | 2 tonos, grano 2–3 px; el rostro 552–569 avanza a pasos de 3 cuadros |
| 605–748 | azul noche profundo | #010308 → #0a2140 → #2f6f9a |
| 749–780 | pintura azul apagada con **parpadeo** | alterna claro/oscuro (×0.3) en tramos de 3, 5, 2, 4, 3, 3 cuadros |
| 861–915, 1800–1822 | caleidoscopio monocromo | espejo en 4, alto contraste, manchas suaves |
| 1583–1660, 1747–1799 | ámbar/naranja (sol) | |
| 1946–2063 | fotocopia/negativo a 10 fps | 38 imágenes de 3 cuadros |

Grano de película visible en todos los planos; viñeta leve. Los negros de las tarjetas de texto no son 0 (#151311, #1a1714).

## 4. Insertos de transición
| Inserto | Cuadros | Receta |
|---|---|---|
| Fuga de luz azul/naranja → blanco | 258–263 | 4 cuadros de degradado vertical con grano grueso + 2 de blanco #f5f8f0 |
| Blanco con líder rojo | 386–393 | 7 c de blanco + rectángulo redondeado rojo (x 0.22, y 0.485, 0.36×0.25) |
| Líder en contorno naranja sobre negro | 129–137 | 9 c |
| Fuga magenta → blanco → magenta | 840–852 | 3 c magenta + 8 c blanco + 2 c magenta |
| Fuga naranja doble | 1894–1921 | blanco 8 c, naranja 7 c, blanco 8 c, azul 4 c |
| Barras de falla | 471–493 | barras verticales de colores desde y 0.89 (luego 0.80 y 0.45), franja arcoíris encima; 3 c quemados a blanco; 1 c con separación RGB |
| Estática de TV a color | 604 | 1 cuadro |
| Pantalla CRT azul con letra enorme | 805–809 | 5 cuadros, el primero quemado; antecede a la palabra gigante |
| Libro con frase resaltada | 1408–1471 | 21 páginas × 3 cuadros; el resaltado amarillo cae siempre en ~(0.40, 0.55) |

## 5. Reconstrucción y paridad

`examples/palabra_gotica` reconstruye 23.3 s (700 cuadros a 30 fps) con cinco tramos y sus tiempos exactos:
A 0–264 · B 438–570 · C 760–866 · D 1400–1517 · E 2065–2146. Material de dominio público y texto propio.

HyperFrames (referencia recortada a los mismos tramos vs. reconstrucción):

| Medida | Valor | Lectura |
|---|---|---|
| energy r | **0.784** | misma acción en los mismos momentos |
| lag | **0 s** | |
| peak_ratio | 0.94 | |
| mean_ratio | 0.73 | la reconstrucción se mueve menos (0.8–1.25 sería igual): el material PD es más estático que el original |
| look luma | 70.1 vs 74.8 (×1.07) | |
| look contraste | 41.7 vs 43.8 (×1.05) | |
| look saturación | 0.424 vs 0.345 (×0.81) | |
| bw_share | 0.47 vs 0.62 | |
| warmth | −6.5 vs −5.6 | |
| same_look | **true** | |
| cuts (detector de HF) | 35 vs 29 | la diferencia son cortes internos del original dentro de un mismo «plano» (saltos en la apertura) |

| Técnica | Paridad | Nota |
|---|---|---|
| Palabra gótica gigante con punto, por corte | IGUAL | tamaños, y 0.667/0.5 y duración medidos; la fuente libre es algo más ancha que la original |
| Pregunta gótica sobre negro / cierre de 4 renglones | CASI | UnifrakturCook es más gruesa y sus mayúsculas menos ornamentadas que la «Old English» del reel |
| Palabra gótica repetida cada 2.1 s | IGUAL | |
| Subtítulo de frase completa | IGUAL | Inter Bold, tamaño, y 0.747, interlínea y cruce de cortes |
| Fugas de luz a blanco + líder | CASI | generadas por código: color, orden y duración iguales; falta la textura fina de película real (polvo, rayas) |
| Destello turquesa con marco | CASI | velo y marco iguales; el original además salta en el tiempo dentro del plano |
| Barras de falla digital | CASI | posición y colores; el original arrastra la imagen dentro de las barras |
| Estática de TV | no incluida en el tramo | función lista (`mg_estatica`), cuadro 604 queda fuera de los tramos elegidos |
| CRT azul con letra | CASI | sin el patrón de moiré del macro real |
| Umbral con grano / pasos de 3 cuadros | CASI | el grano depende de la resolución del material (el PD es de 480 px) |
| Parpadeo de exposición | IGUAL | |
| Caleidoscopio monocromo | CASI | espejo en 4 + umbral suave; el original es un caleidoscopio animado |
| Libro con frase resaltada (match cut) | IGUAL | páginas generadas con texto propio, resaltado anclado |
| Etalonaje por plano | IGUAL | same_look true; saturación 19 % menor |
| Cantidad de movimiento | CASI | mean_ratio 0.73 |
