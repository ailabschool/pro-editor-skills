# Análisis · Dg229NFp1PX (loop cenital de héroe de cómic)

Archivo: 1080×1920, 30 fps, 302 cuadros (10.07 s), sin cortes de plano: un solo plano continuo con 2 cambios de paleta.

## Mediciones

| Qué | Valor | Cómo se midió |
|---|---|---|
| Ciclo | 100 cuadros = 3.33 s; 3 ciclos + 2 cuadros | Picos de diferencia entre cuadros en 101 y 200–202 (62.9 y 61.5 contra 20–40 del resto) |
| Cambio de paleta | Por corte seco, sin transición | Cuadros 100 y 200 |
| Cadencia | Movimiento continuo a 30 fps; la textura (rayado, tinta) cambia cada 2.5 cuadros = 12 fps | Picos de diferencia alternados cada 2 y 3 cuadros en todo el clip |
| Paleta 1 | fondo `#000000`, figura rojo, emblema gris claro, palabra 1 blanca, palabra 2 `#d31107` | Mediana de 12×12 px en las esquinas, cuadro 10 |
| Paleta 2 | fondo `#d31107`, figura azul, emblema rosa muy claro, palabras rosa | Cuadro 110 |
| Paleta 3 | fondo `#2806de`, figura blanca, emblema lavanda, palabras lavanda | Cuadros 210 y 290 |
| Cámara, inicio del ciclo | Cerca y de frente: cabeza de ≈40 % del ancho, arriba a la izquierda | Hoja de contacto, cuadros 0–20 |
| Cámara, mitad del ciclo | Lejos y por la espalda: figura de ≈30 % del alto, centrada en y ≈ 0.45 | Cuadros 40–80 |
| Giro | Una vuelta completa por ciclo; figura, emblema y texto giran juntos (es la cámara la que orbita) | La palabra 1 queda centrada en el cuadro 0 y la palabra 2 en el 50 |
| Texto curvo | 2 palabras, letras de 17–20 % del alto, abombadas en arco, pasan de derecha a izquierda; ≈15 cuadros sin texto entre una y otra | Hoja de contacto |
| Emblema | Bajo la figura, ocupa la mitad inferior del cuadro, en el color claro de la paleta | — |
| Tinta | Contorno negro grueso, sombras en negro pleno, rayado diagonal en sombras y bordes del emblema y del texto | Ampliaciones de los cuadros 2, 22, 62 |
| Papel arrugado | Pliegues visibles en los fondos rojo y azul; sobre negro no se ve | Cuadros 104, 150, 250 |

## Paridad

HyperFrames 0.10.36, original contra `rec_cenital.mp4` (los 10.07 s completos):

| Medida | Valor | Lectura |
|---|---|---|
| energy r | 0.648 | Misma acción |
| lag | 0 s | En tiempo |
| peak_ratio | 1.07 | Mismo pico (los dos cortes de paleta) |
| mean_ratio | 1.25 | En el límite alto de «misma cantidad de movimiento» (0.8–1.25) |
| luma | 80.7 → 91.0 (×1.13) | Algo más claro |
| contraste | 71.7 → 77.5 (×1.08) | — |
| saturación | 0.558 → 0.500 (×0.90) | — |
| same_look | true | — |

Movimiento por ciclo (diferencia media entre cuadros, mío / original): 26.0 / 18.9 · 21.5 / 18.8 · 25.3 / 24.1.

| Técnica | Estado | Nota |
|---|---|---|
| Ciclo de 100 cuadros y cambio de paleta por corte | IGUAL | Cuadros 100 y 200 |
| Tres paletas | IGUAL | Mismos hex de fondo; figura y emblema por muestreo |
| Órbita cenital que se aleja y regresa | CASI | Misma lógica y fases; el original inclina más la figura en el acercamiento (lente más angular) |
| Texto curvo gigante que se deforma en arco y rodea | IGUAL | Muro cilíndrico trazado por rayos; mismo sentido y tamaño |
| Emblema como sombra en el piso | CASI | Emblema propio (hexágono con rayo); el del original tiene patas largas y curvas que llenan más el cuadro |
| Trazo de tinta y rayado a pluma | CASI | Contorno por pieza y sombra rayada; el original está dibujado a mano con más líneas interiores |
| Textura a 12 fps sobre movimiento a 30 | IGUAL | `textura_fps` |
| Papel arrugado | IGUAL | Facetas de Voronoi con pendiente de luz |
| Personaje | SUSTITUIDO a propósito | Héroe propio con casco y visor; no se reproduce el del original |

Lo que queda CASI y por qué: la figura es un mini-render de esferas y cápsulas, así que su dibujo es más simple que el
entintado a mano del original (menos líneas interiores, sin escorzo exagerado de la cabeza). El primer ciclo sale 17
puntos de luma más claro porque el emblema propio es más macizo que el del original.
