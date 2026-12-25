# Fichas por técnica · reel DdwyJtRKnIk

Cuadros a 18 fps. Posiciones en fracción del cuadro (x del ancho, y del alto). Cada ficha dice con qué escena del plugin
`kit/fx/tp_tinta_particulas.py` se rehace. Los números son los del reel; las claves de cada escena, al día, están en el `SKILL.md` y en
`examples/tinta_particulas/build_edl.py` (la pieza actual ya no usa `revela`, `a`/`b` ni `tipo`, que eran de la versión anterior).

## 1 · Enjambre sobre foto de grano duro — `tp_enjambre` (0–41, 42 cuadros)
- Foto B/N de una figura de espaldas contra el cielo; contraste alto, grano de 2 px muy fuerte, tinte apenas rosado.
- Cámara: escala 1.00 → 1.15 lineal; el sujeto queda abajo a la derecha del centro.
- Enjambre: `n` 2300, sale de la cabeza (`emisor`), 3 anillos (0.42 / 0.68 / 1.0 del radio), radio 0.20 del ancho que se cierra 28 %, giro 0.085 rad/cuadro.
- Trazo fino `#873e4f`, 7 px, tipo `seis`, empieza en el cuadro 8, tarda 26, se arruga desde el 35.
- Texto gris: sans, 0.105 del alto, x 0.52, y 0.46, alfa 0.55, desde el cuadro 24 a 1.5 letras/cuadro.

## 2 · Tinta que crece — `tp_tinta` (42–88, 47 cuadros)
- Papel `#fdf9fc`. Fantasma punteado de la foto anterior (densidad 0.62 → 0.30).
- Brochazos (`trazos`): polilíneas suavizadas; inicio local 6, 9 y 12; duran 20, 18 y 8 cuadros; ancho 0.085 / 0.09 / 0.075.
  Filo dentado (ruido de 5 px a media resolución) y vetas de pincel seco en la punta.
- `revela`: segunda foto; lo que es más oscuro que su entorno sale en mancha sólida cerca de la tinta y en punteado alrededor.
- Texto a máquina: mayúsculas sans 0.043, x 0.60, y 0.50, desde el local 9, 1 letra/cuadro, cursor.
- Variante A' (443–467): `grano_total` 0.25 los primeros 25 cuadros.

## 3 · Disolución líquida — `tin: tp_liquido` (4 cuadros) + `tp_disolucion` (89–134)
- Transición: la escena anterior se desplaza (hasta 90 px) mientras funde a la nueva.
- `a` (foto oscura de árboles) → `b` (silueta rellena con nubes: `relleno`); desplazamiento vertical 150 px que se asienta en 24 cuadros.
- Texto blanco sans medium 0.05, centrado; ondula (26 × 34 px) y se asienta en 22 cuadros.
- `accent`: `invert_pure` en los cuadros locales 31 y 33 (120 y 122 del original).

## 4 · Bloque collage — `tp_collage` (135–172, 38 cuadros)
Orden de aparición (cuadro local) y posición de la esquina superior izquierda:

| Local | Elemento | Fuente y tamaño | x, y |
|---|---|---|---|
| 0 | PALABRA 1 (sans negrita) | `sans_b` 0.103 | 0.322, 0.395 |
| 0 | palabra en caligrafía, girada 6° | `script` 0.074 | 0.505, 0.385 |
| 0 | conector serif | `serif` 0.040 | 0.432, 0.548 |
| 0 | PALABRA 2 | `sans_b` 0.103 | 0.522, 0.523 |
| 2 | foto 1 (0.100 × 0.095) | — | 0.395, 0.612 |
| 2, 9, 24, 33 | rayitas que cruzan (5–9 cuadros) | — | — |
| 9 | foto 2 (0.100 × 0.088), sobre PALABRA 1 | — | 0.350, 0.325 |
| 11 | conector a mano | `mano` 0.030 | 0.575, 0.632 |
| 14 | PALABRA 2 repetida | `sans_b` 0.103 | 0.522, 0.658 |
| 14 | foto 3 (0.105 × 0.100), entra como paralelogramo 3 cuadros | — | 0.690, 0.490 |
| 22 | foto 4 (0.105 × 0.100) | — | 0.185, 0.485 |
| 30 | conector a mano | `mano` 0.030 | 0.575, 0.767 |
| 35 | PALABRA 2 repetida (tercera) | `sans_b` 0.103 | 0.522, 0.793 |
| 35 | palabra roja grande, girada 12° (variante A', cuadros 574–575) | `sans` 0.105, `#f80007` | 0.635, 0.60 |
| 36 | todo teñido (letras crema con mordidas rojas, fotos en duotono rojo) | — | — |
| 37 | blanco vacío | — | — |

Bloque: escala 1.00 → 1.05, deriva x 0.075 → 0; en A' girado 12° (`bloque.rot`).

## 5 · Golpe rojo (173–174) — plano normal con `look.stops` negro → rojo → rosa, 2 cuadros.

## 6 · Papel arrugado — `tp_papel` (175, 176, 177–178, 179–180)
- 175: negro, 2 hojas (0.15 y 0.19 del ancho) a la derecha + `rejilla` de la palabra roja (3 × 5, más viva a la derecha).
- 176: lo mismo sobre blanco, sin rejilla. 177–178: negro, 1 hoja grande (0.24) + 1 chica. 179–180: negro, 4 hojas encimadas.

## 7 · Garabato de tiza — `tp_tiza` (181–197) y como gráfico `tp_tiza`
- Negro; tipo `lazo`; banda 0.03 del alto; se dibuja en 17 cuadros; color `#ae1935`.
- 198–205: 4 planos de 2 cuadros, foto + tipo `espiral` completa (`frames` 1), 2.6 vueltas, radio 0.26.

## 8 · Forma roja recortada — `tp_recorte` (284–313, 30 cuadros)
- Foto oscura con tinte verde-gris; cruz `#c36c60` (barra 0.058 del ancho, 0.21 × 0.50) centrada arriba; salta cada 2 cuadros;
  `frente`: óvalo del sujeto que la tapa. Texto serif blanco 0.034 a máquina (0.8 letras/cuadro) a izquierda y derecha, y 0.50.

## 9 · Texto curvo → anillo — `tp_texto_curvo` (314–400, 87 cuadros)
- `size` 0.40, `cps` 0.5, `y` [0.70, 0.5], `dobla` [18, 56], `gira_desde` 52, `giro` 13°/cuadro, `onda_desde` 73, `fin` [81, 85], `radio` 0.47.
- Tira de miniaturas (0.125 × 0.075) pegada a la altura de la x; segunda pasada en alto contraste.

## Tabla de paridad

| Técnica | Estado | Nota |
|---|---|---|
| Cortes y duraciones | IGUAL | mismos cuadros (18 fps) |
| Grano duro + contraste de la foto B/N | CASI | la pintura tiene menos contraste de nubes que la foto original |
| Enjambre en vórtice | CASI | misma densidad, tamaño y giro; el original arranca con un penacho más desordenado |
| Trazo fino que se dibuja y se arruga | IGUAL | |
| Texto gris que se escribe | IGUAL | |
| Fantasma punteado | IGUAL | |
| Brochazos de tinta que crecen | CASI | forma, filo y ritmo iguales; faltan las grietas finas dentro del negro |
| Rostro revelado en manchas | CASI | salen manchas cerca de la tinta; el original muestra el rostro completo en alto contraste |
| Texto a máquina con cursor | IGUAL | |
| Fundido líquido + disolución | CASI | mismo tiempo y dirección; el original termina en un humo más denso |
| Texto ondulado + negativos 120/122 | IGUAL | |
| Bloque collage (orden, posiciones, deriva) | IGUAL | |
| Teñido rojo de salida (171) | CASI | |
| Golpe rojo, papeles arrugados | CASI | pliegues facetados por código; el original usa papel fotografiado |
| Garabato de tiza | IGUAL | |
| Cruz recortada | CASI | sujeto delante por óvalo, no por recorte real |
| Texto curvo → anillo → giro | IGUAL | |
| Ondas, jirones y puntos finales | CASI | |
