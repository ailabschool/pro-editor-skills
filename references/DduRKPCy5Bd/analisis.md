# Análisis · DduRKPCy5Bd (edit de cómic, 16:9)

Archivo: 1920×1080, 24 fps, 1450 cuadros (60.4 s). 27 cortes detectados por HyperFrames; entre 4.1 s y 38.2 s no hay
cortes de plano: es animación continua (página de cómic, tarjeta, letras, visor, láseres, palabra).

## Estructura medida (cuadros a 24 fps)

| Tramo | Cuadros | Qué pasa | Cadencia |
|---|---|---|---|
| Apertura de periódicos | 0–99 | 4 planos de 24, 26, 21 y 28 c; páginas en 3D con luz cálida que quema por la derecha | 24 fps |
| Emblema sobre negro | 99–180 | Se enciende entre 104 y 130; halo azul petróleo `#36718a`, núcleo `#ebeeed` | Casi quieto (dif. media 2.4) |
| Página de cómic | 180–372 | Viñeta enmarcada 186–212; látigo 213–218; viñetas inclinadas con cajas cada 11–13 c | Imagen interior a doses |
| Página que gira sobre rojo | 372–506 | Gira y aterriza en ≈26 c; luego deriva | 24 fps |
| Letras gigantes | 528–693 | Bloques de 3 líneas con video dentro; bloque nuevo cada ≈34 c | A doses exactos (un cambio cada 2 c de 531 a 673) |
| Ojos que se abren | 693–800 | Crecen de 701 a 725; líneas de fondo desde 717 | 3 cuadros de cambio + 1 fijo |
| Láseres | 800–860 | Una línea gira de casi vertical (800) a horizontal (836) | A doses |
| Palabra con barrido | 860–916 | Pasa en color 866–884, solo líneas 884–892, pasa quemada en blanco 893–902 | 24 fps |
| Retratos con tinte | 916–1039 | Cortes en 916, 941, 965, 989, 1013, 1037: uno cada 24–25 c | 24 fps |
| Glitch verde/amarillo | 1039–1088 | Fallas en 1049–1054, 1069 y 1084–1088 | 24 fps |
| Mosaico | 1088–1175 | Gira y se aleja; entra con 1 c de falla | 24 fps |
| Título detrás | 1175–1327 | Planos de 32, 32, 19, 37 y 32 c; el fondo cambia de azul a rojo en 1288 | 24 fps |
| Cierre | 1327–1450 | Logotipo sobre periódicos; se aleja y oscurece | 24 fps |

## Colores medidos (mediana de 12×12 px)

| Elemento | Hex |
|---|---|
| Rojo plano, centro / esquinas | `#e62b22` / `#a72423` |
| Papel de la página de cómic | `#fdf6c7` |
| Caja de texto (ámbar) y su tinta | `#f6a31c` aprox. / `#3f1e21` |
| Emblema: núcleo / halo / fondo | `#ebeeed` / `#36718a` / `#000406` |
| Retrato azul: luces / sombras | `#0e11d0` / `#070749` |
| Retrato rojo | `#e71c10` |
| Amarillo | `#d2d217`; glitch: verde `#0d9d0f`, amarillo `#f7e215` |
| Título morado / piso / fondo | `#795ed4` / `#fff9fe` / `#080523` |

## Tipografías

| En el original | Libre usada | Licencia |
|---|---|---|
| Condensada pesada (letras gigantes, título) | Anton | OFL (`kit/fonts/ce/Anton-OFL.txt`) |
| Rótulo a mano en mayúsculas (cajas, etiquetas) | Bangers | OFL (`kit/fonts/ce/Bangers-OFL.txt`) |
| Palabra ancha «tecno» | Montserrat Black con tracking 0.04 | OFL |

## Reconstrucción

`examples/comic_edit/build_edl.py`: 605 cuadros (25.2 s) con 13 tramos que respetan su duración original.
Tramos del original usados: 0–50, 104–140, 192–264, 380–416, 528–600, 697–733, 800–836, 866–902, 916–989,
1039–1088, 1088–1124, 1258–1295, 1327–1363.

## Paridad

HyperFrames 0.10.36, los mismos tramos del original pegados (`ref_tramos.mp4`) contra `reconstruccion.mp4`:

| Medida | Valor | Lectura |
|---|---|---|
| energy r | 0.644 | Misma acción en el mismo momento |
| lag | 0 s | — |
| peak_ratio | 0.82 | — |
| mean_ratio | 0.70 | Se mueve 30 % menos (ver abajo) |
| luma | 92.2 → 99.8 (×1.08) | — |
| contraste | 51.8 → 47.8 (×0.92) | — |
| saturación | 0.628 → 0.597 (×0.95) | — |
| calidez | 61.8 → 68.6 (+6.8) | — |
| same_look | true | — |
| Cortes | 24, 50, 86, 158, 194, 266, 302, 399, 423, 447, 532, 569 en ambos | Coinciden |

Movimiento por tramo (diferencia media entre cuadros, original / mío): periódicos 11.1 / 12.3 y 14.9 / 11.1 ·
emblema 2.4 / 4.9 · página 30.6 / 21.8 · tarjeta 12.3 / 7.9 · letras 7.7 / 4.3 · visor 1.4 / 1.1 · láser 3.1 / 1.9 ·
palabra 13.9 / 15.5 · retratos 10.1 / 5.7, 8.7 / 6.3, 24.1 / 15.6 · glitch 12.0 / 11.0 · mosaico 13.5 / 10.7 ·
título 11.2 / 9.9 · cierre 10.9 / 8.8.

| Técnica | Estado | Nota |
|---|---|---|
| Apertura con periódicos en luz cálida | CASI | Misma luz y giro 3D; el original apila 2–3 páginas y un mapa de fondo, aquí va una página por plano |
| Emblema que se enciende sobre negro | IGUAL | Emblema propio |
| Recortes con contorno grueso sobre trama y papel | IGUAL | — |
| Cajas de texto ámbar inclinadas | IGUAL | — |
| Tarjeta / página que gira | IGUAL | — |
| Fondo rojo plano con líneas | IGUAL (sustituido) | Estallido de rayos en vez de telaraña |
| Letras gigantes con video dentro, inclinadas y apiladas | CASI | Mismo bloque, volteo y cadencia a doses; el video de archivo se mueve menos dentro de las letras |
| Ojos / visor que se abre | IGUAL (sustituido) | Lentes geométricas propias |
| Láseres que barren | IGUAL | — |
| Palabra con barrido de luz | CASI | Dos pasadas y quemado; al original se le suman ramas eléctricas pegadas a la palabra |
| Retratos con tinte plano y etiqueta | CASI | Mismo tinte, sombra desplazada, etiqueta y tiempos; las personas son de película en blanco y negro, no a color |
| Glitch verde/amarillo con aspas | IGUAL | — |
| Mosaico de fotos | IGUAL (sustituido) | Vitral de celdas en vez de telaraña |
| Título detrás de la persona con degradado | IGUAL | — |
| Cierre con logotipo sobre periódicos | IGUAL | Logotipo propio |

Lo que queda CASI y por qué: el material de sustitución es película de oficina de 1947 en blanco y negro, mucho más
quieta que las escenas de acción del original; por eso `mean_ratio` da 0.70 y los retratos y las viñetas se mueven
menos. Con metraje propio más movido y a color esos tramos suben solos. No falta ninguna técnica.
