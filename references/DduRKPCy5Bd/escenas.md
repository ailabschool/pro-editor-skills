# Escenas del montaje estilo cómic (DduRKPCy5Bd) → plugin `ce_comic.py`

Tiempos en cuadros a 24 fps. «Ref.» = cuadros del reel original; «EDL» = cuadros del ejemplo (`build_edl.py`).
Los sujetos del original (personaje, periódico, emblema, telaraña) NO se reproducen: ver la columna «Sustitución».

| # | Escena | Ref. | EDL | Qué se ve y cómo se mueve | Sustitución |
|---|---|---|---|---|---|
| 1 | `ce_periodicos` | 0–50 | 0–50 | Dos planos (24 + 26 c). Página en 3D (`rx` 20–24°, `rz` ±6–15°) que crece 30 % y deriva 7 % del ancho; luz cálida que sube desde la derecha hasta quemar; lado opuesto en negro; desenfoque arriba y abajo | Periódico «LA GACETA IA» |
| 2 | `ce_emblema` | 104–140 | 50–86 | Negro. Halo `#36718a` que crece en 24 c con núcleo casi blanco abajo del emblema; emblema en silueta negra; polvo fino; empuje 6 % | Hexágono con rayo |
| 3 | `ce_pagina` | 192–264 | 86–158 | Viñeta enmarcada de frente (0–20 c) con fondo azul en trama y recorte con contorno rojo; látigo de 6 c; viñetas inclinadas (`rz` 7–12°, `rx` 14°) con trama gris de 13 px, recortes con contorno rojo o azul y cajas ámbar que rebotan en 5 c (c. 33, 44, 57); segundo látigo en c. 54–60 | Película de 1947 + matte |
| 4 | `ce_tarjeta_gira` | 380–416 | 158–194 | Rojo plano. La página entra girando desde arriba a la derecha (`rz` −118° → −6°) en 26 c con ease-out y desenfoque de giro, y sigue derivando 4° | Periódico propio |
| 5 | `ce_tipo_video` | 528–600 | 194–266 | Bloque de 3 líneas justificadas con video dentro; sube en 10 c, aguanta, se voltea (`ry` 150–160°, 70–75 % de opacidad) cuando entra el segundo bloque inclinado; tercer bloque teñido de azul al final. Todo a doses. Rayos de luz detrás desde el c. 34 | Estallido en vez de telaraña |
| 6 | `ce_visor` | 697–733 | 266–302 | Dos lentes que nacen al 55 % en rojo oscuro, crecen a 100 % en 26 c, núcleo blanco que se abre 25 → 100 % con resplandor; rayos desde el c. 18 | Lentes geométricas |
| 7 | `ce_laser` | 800–836 | 302–338 | Línea blanca quebrada que gira de −80° a −4° en 34 c; forma nueva cada 2 c; resplandor rosa de 12 y 36 px | — |
| 8 | `ce_palabra_luz` | 866–902 | 338–374 | Palabra de 42 % del alto que cruza completa en 19 c (relleno `#4fb0b5`, borde `#3b3fd0`), 8 c solo de láseres, y vuelve quemada en blanco con resplandor en los últimos 9 c | Palabra propia |
| 9 | `ce_retrato` ×3 | 916–989 | 374–447 | 25 + 24 + 24 c. Fondo en tinte plano con trama de 9 px (rojo, azul, blanco y negro); sombra de la silueta desplazada en color contrario; etiqueta de nombre en el c. 5; entrada de 6 c y salida de 4–5 c con desenfoque; disolvencia en bloques en c. 11–14 del primero | Película de 1947, nombres ficticios |
| 10 | `ce_glitch` | 1039–1088 | 447–496 | Fondo a dos tintas verde `#12c416` / `#041a06` con trama de 7 px; figura oscura; aspas amarillas con borde rojo que crecen desde el centro en 7 c (c. 12); etiqueta que pasa de «XXXX» al texto letra por letra (c. 24–36); bandas de falla en c. 10–16, 29–32, 44–49 | — |
| 11 | `ce_mosaico` | 1088–1124 | 496–532 | Vitral de 22 celdas con fotos, bordes blancos rasgados de 9 px; gira 7° → −8° y se aleja 1.08 → 0.82; fuga de luz azul a la derecha; 2 c de falla al entrar | Celdas Voronoi en vez de telaraña |
| 12 | `ce_titulo_detras` | 1258–1295 | 532–569 | Título de 27 % del alto con degradado `#b9a4ff → #5a3fd0` DETRÁS de la persona; fondo `#0a0626 → #1b1170` con piso de luz en trama; el texto entra desenfocado en 6 c; en el c. 28 destello y fondo rojo/rosa | Película de 1947 + matte |
| 13 | `ce_cierre` | 1327–1363 | 569–605 | Collage de 11 páginas a ±40° con luz cálida, tarjeta de papel rasgado con el logotipo (color + sombra dura desplazada) y emblema; se aleja 10 % con ease-out | Logotipo propio |

## Funciones base (`ce_base.py`)

| Función | Para qué |
|---|---|
| `papel(W, H, color, seed, fibra, arrugas)` | Papel con fibra; `arrugas` > 0 lo faceta como papel arrugado |
| `trama(gris, celda, ang)` / `comic_bn` / `tinte_plano` | Semitono: máscara de puntos, foto a dos tintas, tinte de color plano |
| `rayado(tono, paso, ang, fase)` | Rayado a pluma; líneas más gruesas donde el tono es mayor |
| `contorno(mask, px)` / `desplaza` / `limpia_matte` | Contorno grueso de un recorte, sombra desplazada, matte limpio (se queda con la mancha mayor) |
| `caja_texto(lineas, px, fill, …)` / `pon_caja` | Caja de texto de cómic con borde, sombra dura y giro |
| `fondo_plano(W, H, color)` | Fondo plano con esquinas oscurecidas |
| `rayos_estallido(…)` / `linea_laser` / `luz_lineas` | Estallido de cómic, línea eléctrica y su composición como luz |
| `emblema_mask(size)` / `emblema_pts` | Emblema propio |
| `periodico(cabecera, titular, foto, …)` | Página de periódico inventada |
| `bloque_tipo(lineas, ancho, fnt)` | Líneas apiladas justificadas (máscara) |
| `quad3d` / `warp_capa` / `over` / `pega` / `brillo` | Proyección 3D de una capa, composición uint8 y resplandor a 1/4 de resolución |
