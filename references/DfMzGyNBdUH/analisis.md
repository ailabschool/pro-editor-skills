# Análisis del reel DfMzGyNBdUH — «Storyboard vs Final Video»

Archivo: 12.8 s · 320 cuadros · 1080×1920 · 25 fps. Solo se midió lo visual. Medido cuadro a cuadro con OpenCV
(rectángulos, diferencias por zona) y HyperFrames 0.10.36 (`measure cuts | energy | look`).

## 1. Composición (fija todo el video)

| Elemento | Píxeles (1080×1920) | Fracción del cuadro |
|---|---|---|
| Tarjeta del boceto (izquierda, blanca, sin borde ni sombra) | x 32, y 697, 422×681 | x .0296 · y .3630 · w .3907 · h .3547 |
| Tarjeta del final (derecha, filo blanco de 2 px, sin sombra) | x 482, y 454, 571×924 | x .4463 · y .2365 · w .5287 · h .4813 |
| Separación entre tarjetas | 28 px | .026 del ancho |
| Borde inferior | las dos terminan en y ≈ 1378 | .718 del alto (alineadas por abajo) |
| Proporción de las tarjetas | 0.62 las dos (≈ 9:14.5) | el final es 1.35× el boceto |
| Etiqueta «Storyboard» | 315 px de ancho, mayúscula de 38 px, centro x 230, base 29 px arriba de la tarjeta | tamaño .0307 del alto |
| Etiqueta «Final Video» | 370 px de ancho, mayúscula de 47 px, centro x 757, base 29 px arriba de la tarjeta | tamaño .0380 del alto |

- Tipografía de las etiquetas: **Pixelify Sans Regular** (Google Fonts, OFL), blanca `#ffffff`, tracking ≈ +0.045 em, sin
  sombra. Cada etiqueta va centrada sobre su tarjeta (corrida ~10 px a la izquierda).
- Fondo: negro `#090909` con una captura de un panel de capas de un editor a ~11 % de opacidad (filas cada 27 px:
  número, cuadrito de color, nombre de capa, iconos y números a la derecha); se apaga hacia la derecha y hacia arriba/abajo.
  El percentil 99 de luminancia del fondo es 33/255: se intuye, no se lee. Sin grano y sin movimiento (diferencia entre
  cuadros = 0.00 después de la entrada).
- Debajo de las tarjetas queda vacío el 28 % inferior del cuadro (zona de la interfaz de la app).

## 2. Entrada (única animación de las tarjetas)

Todo el cuadro (fondo, tarjetas, etiquetas) hace un **zoom-out de 18 cuadros** con centro en el centro del cuadro,
de escala 1.33 a 1.00, con frenado exponencial (cada cuadro queda ~82 % del sobrante anterior):

`1.330 1.229 1.182 1.150 1.125 1.103 1.084 1.069 1.057 1.046 1.037 1.029 1.022 1.016 1.012 1.007 1.004 1.002 → 1.0`

Durante la entrada ya corre el contenido (la palabra de colores y el primer corte). Después las tarjetas **no se mueven
nunca**: no hay rebote, deslizamiento ni fundido entre pares.

## 3. Pares y cortes (cuadros a 25 fps)

| Par | Boceto entra | Final entra | Dura | Sub-cortes del final | Qué pasa dentro del final |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 13 | color nuevo cada 1–2 cuadros | palabra chica → grande; blanco, amarillo, azul, verde, magenta, fondo blanco |
| 2 | 15 | 13 | 31 | — | objeto 3D con tarjetas que saltan alrededor; empuje |
| 3 | 45 | 44 | 43 | 68 (salto a encuadre cerrado) | mano con carta; en 68 entra palabra serif cursiva con arco punteado |
| 4 | 87 | 87 | 22 | — | monitor con barra de progreso que avanza; empuje lento |
| 5 | 109 | 109 | 34 | 110, 112, 113 (estallido), 114 | 5 cuadros de estallido de cómic con paleta nueva, luego imágenes que salen volando |
| 6 | 143 | 143 | 36 | 162 | primer plano 19 cuadros → botón que se oprime 17 cuadros |
| 7 | 179 | 179 | 66 | 203, 223 (cambios de encuadre) | 3 encuadres del mismo set; cada uno llega desenfocado y se asienta (ease-out); palabra sans cursiva por encuadre |
| 8 | 244 | 245 | 39 | — | objeto casi quieto (diferencia ≈ 1/255 por cuadro) sobre degradado ámbar |
| 9 | 284 | 284 | 36 | — | icono de píxeles sube y crece en 20 cuadros; palabra con el corte, remate ~8 cuadros después; quieto desde 306 |

- **Transición entre pares: corte seco** en las dos tarjetas a la vez. El boceto se desfasa a veces 1–2 cuadros
  (+2 en el par 2, +1 en el 3, −1 en el 8): es descuido del original, no un efecto; se puede reproducir con `fb`.
- **El boceto es una imagen fija por par** (diferencia 0.0 dentro del par) y corresponde al momento clave del final
  (match de composición), aunque el final tenga varios sub-planos.
- Duración media por par: 35 cuadros (1.42 s); mínimo 13 (gancho), máximo 66.
- **Cadencia del final: 20 fps dentro de 25.** En la tarjeta derecha se repite 1 de cada 5 cuadros (los cuadros
  ≡ 1 mod 5 tienen diferencia 0). El gancho y el estallido van cuadro por cuadro.

## 4. Estilo del boceto

Papel blanco puro; contorno negro de grosor medio (≈ 2 px en 422 de ancho); sombreado gris con rayas diagonales a ~45°;
rayitas diagonales tenues y dispersas en el papel vacío; los planos de solo texto llevan filas de guiones/cuadritos
«texto por definir» arriba y abajo y la palabra en contorno. El boceto es blanco aunque el final sea negro, rojo o azul.

## 5. Paridad de la reconstrucción (`examples/boceto_final`, 320 cuadros)

HyperFrames, original vs reconstrucción completa:

| Medida | Valor |
|---|---|
| `measure energy` r | **0.836** (lag 0 s) |
| peak_ratio / mean_ratio | 1.06 / 0.78 |
| `measure cuts` | 10 de 10 cortes del original en el mismo cuadro (12, 44, 87, 109, 114, 143, 162, 179, 245, 284) + 203 y 223 (en el original son cambios de encuadre con desenfoque que el detector no cuenta) |
| `measure look` | luma 60.6 → 67.0 (×1.11) · contraste 82.5 → 88.7 (×1.08) · saturación 0.133 → 0.093 (×0.70) · calidez −0.3 → 6.8 |

| Técnica | Estado | Nota |
|---|---|---|
| Posición y tamaño de las dos tarjetas | IGUAL | mismas cajas en píxeles |
| Etiquetas (fuente, tamaño, color, posición) | IGUAL | misma fuente (Pixelify Sans); texto propio en español |
| Fondo negro con panel de capas tenue | CASI | panel generado por código con nombres propios; misma opacidad y paso de filas, no es una captura real |
| Filo de 2 px del final, boceto sin borde | IGUAL | |
| Entrada: zoom-out de 18 cuadros | IGUAL | tabla de escalas medida |
| Cortes secos de los pares y desfases del boceto | IGUAL | mismos cuadros |
| Cadencia 20 fps dentro de 25 | IGUAL | |
| Gancho de palabra con colores por cuadro | IGUAL | |
| Estallido de 5 cuadros + imágenes que vuelan | CASI | vuelo en 2.5D (escala, giro, desenfoque), sin perspectiva 3D real ni reflejos |
| Botón que se oprime | CASI | yema generada (cápsula con degradado), no un dedo filmado |
| Tres encuadres que se asientan con palabra | CASI | sobre archivo 2D con desenfoque de llegada; el original es una escena 3D con cámara real |
| Objeto casi quieto sobre degradado | IGUAL | |
| Cierre con icono de píxeles y remate | IGUAL | icono propio |
| Boceto a lápiz | CASI | generado por código desde el final (bordes + rayado); los del original están dibujados/generados aparte con más oficio: contorno más limpio y sombreado más fino |
| Saturación global | CASI | ×0.70: depende del material (el original usa rojos y azules plenos; aquí archivo y pintura) |
