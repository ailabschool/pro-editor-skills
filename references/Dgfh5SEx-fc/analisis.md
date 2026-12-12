# Análisis — Instagram Dgfh5SEx-fc («papel rojo y negro»)

Archivo: 65.73 s, 1440×1080 (4:3), 30 fps, 1972 cuadros. Solo se analiza lo visual.

## Qué es
Explicativo dibujado sobre papel arrugado gris-azulado, con una luz que se mueve, en dos tintas: rojo carmesí y negro
(más blanco para ojos y tiza, y un acento dorado mínimo en el personaje). Alterna tres «mesas»: papel, rojo pleno y blanco.
Todo parece hecho a mano y filmado: líneas de plumón que se trazan solas, letra de marcador que aparece en stop-motion,
recortes negros de personajes, tiras de papel con palabras, una mano real detrás del papel y un plumón en macro.

## Cortes y ritmo (HyperFrames `measure cuts`)
- 57 planos en 65.7 s. Duración mediana 0.77 s, media 1.15 s, mínimo 0.07 s (destellos), máximo 6.93 s (ventana con diagrama).
- Todos los cortes son secos. No hay disolvencias. Los «destellos» son 1–2 cuadros en negativo o de otro fondo (25.2, 27.8, 29.5, 33.8, 63.7 s).
- Cortes del tramo inicial (cuadros): 46 (entra la mano; no es corte real), 108, 130, 151, 229, 251, 259, 283, 306, 330, 362, 438, 449.
- Los diagramas duran 0.73–1.07 s cada uno (23, 24 y 32 cuadros); la tabla 2.53 s; el recorte sobre rojo 0.27 s (8 cuadros).

## Cadencias medidas (diferencia cuadro a cuadro a 320×240)
| Elemento | Medición | Regla |
|---|---|---|
| Letra de marcador (0–46) | 19 cambios en 46 cuadros, intervalos de 2 y 3 cuadros (media 2.39) | Stop-motion a 12 fps: pasos de 2.5 cuadros |
| Palabra completa | 4–5 pasos: fragmentos → entera (1–2 pasos) → fragmentos | ≈ 2.9 palabras por segundo, una sola en pantalla |
| Personaje recortado (757–851) | 52 cambios en 94 cuadros, intervalos de 1, 2 y 3 (media 1.8) | Pose nueva cada 2 cuadros (15 fps) con remates de 1 |
| Trazo rojo (151–175) | Avanza todos los cuadros (≈ 8 px por cuadro a 1440 de ancho), sin pasos | El trazo corre a 30 fps, continuo |
| Línea ya dibujada | Diferencia media 0.72/255 por cuadro en un plano fijo (286–305) | No hay hervor: la tinta queda quieta; solo cambian luz y grano |
| Renglones de la columna | Cuadros 180, 190, 195, 200, 207, 210 | Un renglón cada 5–10 cuadros; entra desenfocado 2 cuadros |
| Palabras de la tabla | 371, 374, 377, 378, 390, 395, 402, 417, 425 | Una celda cada 3–15 cuadros, al ritmo de la voz |
| Tiza sobre negro (438–449) | Sube de brillo en 5 pasos de 2–3 cuadros | Línea doble que tiembla en cada paso |
| Tiras de papel (539–626) | Se quitan en 575–585, entran en 587 y 600 | Entran y salen en 2 pasos de 12 fps |

## Luz sobre el papel
Mapa de luminancia (8×6) del plano 151–229: arriba-izquierda 150–165, abajo-derecha 81–95 (de 255). Es una sombra suave que
entra por una esquina (≈ 40 % más oscura) y deriva despacio: 3–10 niveles en 30 cuadros. Cada plano trae la sombra en otro
ángulo (en 290 casi plana, en 340 al centro, en 160 abajo a la derecha). Bajo la punta del plumón hay una sombra corta.
En los primeros 3.6 s el papel está más arrugado (pliegues visibles); después casi liso con fibra y motas rojas.

## Colores (mediana de píxeles, cv2)
| Uso | Hex medido | Hex usado en el albedo (antes de la luz) |
|---|---|---|
| Papel, zona clara | #9caaa7 – #9eb0af | #9eafac |
| Papel, mediana | #8e9e9b – #97a9a8 | (luz) |
| Papel en sombra | #5c5757 – #778582 | (luz) |
| Tinta roja de trazo | #740b0f mediana, #901f2a zonas claras | #8f0d14 |
| Rojo pleno | #940507 (8.4 s), #a11916 – #9b1512 (25–28 s) | #9e1513 |
| Negro de marcador y recortes | #0c1616, #0d0d0d – #10100f | #0e1112 / #111111 |
| Fondo blanco | #d3d3d3 mediana, #e7e5e3 claro | #dcdbdc |
| Fondo negro de tiza | #101010 | #111111 |
| Título sobre rojo | negro rojizo | #1c0608 |

## Tipografías
| En el reel | Medida | Sustituto libre |
|---|---|---|
| Sans geométrica negrita en mayúsculas (columna, títulos, etiquetas) | Columna: altura de mayúscula 0.11 del alto, interlínea 0.145, x = 0.565 (alineada a la izquierda). Etiqueta: mayúscula ≈ 0.02. Título: a todo lo ancho (0.02–0.98), centro y = 0.075 | Montserrat Bold / ExtraBold, tracking −0.03 a −0.05 |
| Marcador negro grueso en mayúsculas | «PEOPLE» ocupa 0.70 del ancho; mayúscula 0.17 del alto; centro (0.5, 0.47) | Permanent Marker (Apache 2.0), engordada 4.5 % |
| Letra a mano minúscula | Dos renglones centrados, altura x ≈ 0.05 | Gochi Hand (OFL) |

## Grosor de línea
Vista completa de diagrama: 16–26 px a 1080 de alto (≈ 0.016). Vista media (retícula): ≈ 40 px (0.036). Macro: 0.035–0.04 con escala 2.5–2.7.
El borde es irregular: el grosor respira ±30 % a lo largo del arco y hay engrosamientos en los cruces.

## Marco
El video trae esquinas redondeadas (radio ≈ 0.012 del alto) con un filete naranja de ≈ 3 px. Es del formato de publicación; opción `borde`.

## Paridad (reconstrucción de 24.07 s: tramos A 0–14.97 s, B 25.17–28.37 s, C 37.53–39.03 s, D 17.97–20.87 s, E libre)
HyperFrames, original (mismos tramos) contra reconstrucción:

| Medida | Valor | Lectura |
|---|---|---|
| `measure energy` r | 0.803 | misma acción en el mismo momento (≥ 0.75) |
| lag | 0 s | sin desfase |
| mean_ratio / peak_ratio | 0.80 / 1.12 | se mueve lo mismo (0.8–1.25) |
| `measure look` luma | 122.1 → 127.6 (×1.05) | |
| contraste | 35.2 → 33.3 (×0.95) | |
| saturación | 0.227 → 0.244 (×1.07) | |
| calidez | 13 → 14.1 (+1.1) | `same_look: true` |
| `measure cuts`, tramo A | original 108, 130, 151, 229, 251, 259, 283, 306, 330, 362, 438 · reconstrucción 108, 130, 151, 229, 251, 259, 283, 306, 330, 362, 438 | 11 de 11 cortes en el mismo cuadro (el «corte» 46 del original es la mano que entra) |

El tramo E se comparó contra 50.8–52.3 s del original solo como referencia de aspecto: sus tiempos no están medidos.


| Técnica | Estado | Nota |
|---|---|---|
| Papel con fibra, grano y luz que deriva | CASI | Mismo nivel y deriva; faltan pliegues duros y motas de tinta del papel filmado |
| Letra de marcador en stop-motion (12 fps) | CASI | Misma cadencia y lugar; los fragmentos son pedazos por ruido, no trazos parciales reales |
| Sombra de mano tras el papel | CASI | Silueta generada (palma + 5 dedos); sin el detalle de piel al trasluz |
| Trazo rojo que se dibuja solo, borde de pincel, punta húmeda | IGUAL | Revelado por longitud de arco a 30 fps, grosor que respira, sombra de la punta |
| Macros de trazo | IGUAL | Escala 2.5–2.7 del mismo dibujo |
| Columna apilada roja | IGUAL | Mismos cuadros de entrada, tamaño, interlínea y posición |
| Desfile vertical de rótulos con barrido | IGUAL | 11 cuadros de frenado, barrido vertical 0.06 → 0 |
| Recorte sobre rojo pleno (poses de 2 cuadros) | CASI | Misma técnica y ritmo; personaje propio (no se copia el del reel) |
| Plumón en macro | CASI | Sustituto generado, sin mano real ni profundidad de campo óptica |
| Diagramas con etiqueta chica | IGUAL | Tres diagramas de 23/24/32 cuadros; el de la cara se cambió por una cabeza de robot propia |
| Tabla 3×3 que se llena | IGUAL | Mismos cuadros por palabra |
| Tiza sobre negro | CASI | Línea doble y brillo por pasos; textura de tiza más regular |
| Personaje que entra en stop-motion + negativo de 1 cuadro | CASI | Entrada enorme → asentado, parpadeo, guiño; menos poses dibujadas que el original |
| Título a todo lo ancho por palabras | IGUAL | Cuadros 52 y 57 del plano |
| Fondo blanco con patrón y frase | CASI | El patrón no se anima |
| Palabras sobre tiras de papel | CASI | Entran/salen por pasos; falta la mano que las quita |
| Palabra con aberración cromática + subrayado | CASI | Tramo libre, sin tiempos medidos |
| Ventana de navegador con diagrama, boceto a lápiz, andamios, mano que escribe | FALTA | No reconstruidos: ver escenas.md (se arman con `trazo`/`mano`/`etiqueta`; el boceto pide una imagen PD) |
