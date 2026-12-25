# Análisis · Instagram DgrNN8aPHGM → skill `kinetic-typography-video-ensayo`

Referencia: 61.2 s, 1920×1080, 24 fps (1 469 cuadros). Video-ensayo de noticias de videojuegos con tipografía cinética sobre negro y sobre metraje.
El metraje del original (juegos, películas, logotipos) **no se usa**: se sustituye por archivo de dominio público y gráficos por código. Solo se analizó lo visual.

## Cortes y ritmo (HyperFrames `measure cuts`)

- 66 planos en 61.2 s; mediana 0.69 s; el más corto 1 cuadro, el más largo 7 s (el tramo de paneles, que por dentro corta cada 10–22 cuadros).
- 24 destellos (negativos de 1–2 cuadros) y 3 movimientos rápidos marcados como «no corte».
- Fondo de la cifra gigante (ref 121–180): 22 planos de 1–5 cuadros (3,2,3,2,3,3,2,3,2,2,3,2,5,3,3,4,3,2,3,2,3,1).
- Recortes de periódico (ref 39–70): cambia de recorte cada 2 cuadros; el fondo cambia entre papel y negro en los cuadros 1, 3, 9, 14, 16, 22 y 29 del tramo.

## Palabras

- Cuadros entre palabras de una fila: 2–8 (ej. «was» 0, «a» 2, «broken» 8, «slideshow» 16; «On» 0, «launch» 6, «day» 14; «in» 0, «its» 5, «very» 9). Entre 3 y 5 palabras por segundo.
- Como máximo 4 palabras chicas a la vez; cada frase ocupa una fila y se cambia en seco por la siguiente.
- Entrada: 3 cuadros (atenuada y desenfocada → 80 % → nítida). Sin escala ni rebote. Las palabras gigantes entran con 2 cuadros de mosaico o estiradas en vertical (×3.2 → 1 en 6 cuadros).

## Posiciones y tamaños medidos (fracción del cuadro)

| Elemento | Medida |
|---|---|
| Fila centrada sobre negro (t 3.0 s) | chica x 0.232–0.292 · cifra 0.364–0.652 · chica 0.709–0.805; centro y 0.495; alto de línea de la cifra 0.105 |
| Fila en cuartos sobre metraje (t 17.0 s) | centros x 0.25 / 0.50 / 0.75, y 0.50 |
| Fila bajo el panel (t 41.5 s) | y 0.915; bordes izquierdos 0.033 · 0.29 · 0.533 y última palabra hasta 0.967; con 3 palabras: 0.033 · centro 0.5 · 0.967 |
| Panel único | x 0.033–0.967, y 0.057–0.83, radio ≈ 0.012 del ancho |
| Tres paneles (t 49.5 s) | x 0.033–0.335 · 0.349–0.651 · 0.665–0.967 |
| Etiqueta HUD | tamaño ≈ 0.028, a 0.022 del borde del panel, y = borde superior + 0.058 |
| Cifra sobre metraje (t 7.0 s) | x 0.032–0.964; alto de mayúscula ≈ 0.30; palabra chica arriba y 0.19–0.29, abajo 0.71–0.81 |
| Cifra en el panel (t 43.5 s) | x 0.108–0.967, y 0.238–0.759 (alto de mayúscula ≈ 0.41); palabras chicas debajo en y 0.707, x 0.108 / 0.34 / 0.52 / 0.715 |
| Cifra en panel angosto (t 49.5 s) | x 0.724–0.911, alto ≈ 0.20, centro y 0.47 |
| Texto de terminal (t 12.5 s) | bloque x 0.363–0.643, alto 0.069, centrado |
| Texto detrás de la persona | alto de mayúscula ≈ 0.20, tercio superior (y 0.05–0.30) |

## Tipografía

| Uso en el original | Tipografía libre usada (OFL) |
|---|---|
| Palabras chicas y cifras: grotesca apretada (tipo Neue Haas / Helvetica Now Display), tracking negativo | Inter variable, eje óptico 32 (Inter Display), Medium y SemiBold, tracking −0.055 a −0.065 em |
| Dígitos «4.7»: sans ancha | Archivo variable, ancho 125, peso 800 |
| Titular de noticia: sans condensada negra | Archivo variable, ancho 62, peso 800–900 |
| Texto de terminal: mono con aire de píxel | IBM Plex Mono Medium |
| Recortes de periódico: serif y sans mezcladas | PT Serif Regular/Bold + Inter |

Inter Tight daría un ajuste algo más apretado que Inter con tracking negativo; no se descargó porque Inter (eje óptico 32) ya está en el kit y la diferencia es de ±2 % de ancho.

## Color, grano, viñeta

- Negro del fondo: BGR (11, 8, 7) = `#07080b`, **desviación estándar 0** en centro, bordes y esquinas → sin grano y sin viñeta sobre negro.
- Blanco del texto ≈ `#f6f5f0`. Papel `#efede8`–`#f1efea` con viñeta marcada en los recortes de periódico.
- Fondo del texto circular y del titular: azul noche ≈ `#151b21` (centro BGR 33/27/21, esquina 27/22/18: viñeta leve).
- Verde de la gráfica ≈ `#19e34a` con brillo; rojo de la caída ≈ `#ff2a2a`. Contornos de recorte: amarillo `#ffc21a` / `#ffe21a`, azul `#2aa7e8` (en el plano aéreo).
- Metraje: los fondos bajo cifras van oscurecidos y casi sin color; los paneles viejos pasan a blanco y negro atenuado.
- HyperFrames `measure look` del tramo de paridad de la referencia: luma 76.5, contraste 53.8, saturación 0.264, parte en blanco y negro 0.22.

## Movimiento

- Texto circular: giro ≈ 1–1.3° por cuadro (estimado en 22 cuadros), la cámara se aleja (escala ≈ 2.1 → 1.45), plano inclinado.
- Titular: llega de primer plano a tarjeta chica en ≈ 7 cuadros (out-expo), reposo de 3, empuje acelerado de 9 cuadros al titular y deriva con giro.
- Paneles: entrada lateral de 8 cuadros con frenado fuerte (out-expo).
- Logotipo: de punto a tamaño final en 6 cuadros con giro de −18° a 0°.

## Qué se reconstruyó

> Esta sección y la de paridad describen la **primera** reconstrucción (archivo de los 50, mismos cuadros del reel). El ejemplo actual, «Dieciséis amaneceres»
> (723 cuadros, 30.1 s, material moderno de la NASA a color), usa las mismas composiciones y medidas pero otros tiempos. Medido a 160 px de ancho en 723 cuadros:
> cambio medio por cuadro 14.7 (reel: 19.5 en su primera mitad, 10.7 en la segunda), luz media 70 (64), saturación media 80 (72), saltos fuertes 91 (128 y 96).

`examples/tipografia_cinetica/build_edl.py` → 556 cuadros (23.2 s) con 13 tramos que respetan los tiempos del original:
ref 39–120, 121–179, 226–285, 286–365, 392–441, 680–699, 974–1045, 1164–1199, 1260–1281, 1282–1322, 1326–1343, 1344–1359.
Texto propio en español sobre una noticia de IA; **cifras inventadas, solo de ejemplo**.

## Paridad

HyperFrames 0.10.36, referencia = los mismos tramos del original unidos (`ref_tramos.mp4`) contra `reconstruccion.mp4`:

| Medida | Valor | Lectura |
|---|---|---|
| `measure energy` r | **0.899** | misma acción en el mismo momento |
| lag | **0 s** | sin desfase |
| mean_ratio | **0.91** | se mueve casi lo mismo (0.8–1.25 = igual) |
| peak_ratio | 1.05 | |
| `measure look` | luma 1.01 · contraste 0.91 · saturación 1.25 · calidez +5.5 · `same_look: true` | el archivo teñido da algo más de color que el metraje de juego |
| `measure cuts` | 35 planos en la referencia, 23 en la reconstrucción | los 22 cortes del fondo de la cifra son entre dos clips grises parecidos y el detector no los separa todos |

Correlación de energía cuadro a cuadro por tramo (diferencia media entre cuadros a 160×90; r · energía ref / nuestra):
resalte 0.97 · 37/46 — fila centrada 0.99 · 43/47 — texto detrás 0.94 · 30/27 — cifra 0.84 · 15/17 — iconos y gráfica **0.17** · 26/12 — terminal y sprite 0.99 · 17/17 —
fila + fecha detrás 0.90 · 32/21 — logotipo 0.98 · 33/25 — panel 0.96 · 5/5 — tres paneles 0.96 · 7/4 — circular 0.91 · 13/7 — titular 0.79 · 25/31 — fila de cuatro 0.81 · 17/9 — video en letras 0.71 · 16/38.

Primera pasada (antes de calcar los cuadros de negativos, los cortes del fondo y las claves de cámara): r 0.39, mean_ratio 0.73.

| Técnica | Paridad | Nota |
|---|---|---|
| Palabra por golpe al centro sobre negro | IGUAL | tiempos, tamaño y entrada medidos |
| Fila centrada con tamaños mezclados | IGUAL | r de energía del tramo ≈ 0.99 |
| Fila en cuartos sobre metraje | IGUAL | posiciones 0.25/0.5/0.75; se añadió `sombra` opcional para metraje claro |
| Fila justificada bajo el panel | IGUAL | márgenes 0.033/0.967, extremos atenuados |
| Cifra gigante (glifo a glifo, unidad estirada, empuje final) | IGUAL | cortes del fondo medidos cuadro a cuadro; nuestro texto es más largo y la cifra queda ≈ 15 % más chica |
| Frase de periódico con palabra resaltada | CASI | alternancia papel/negro y caja letra a letra iguales; el original usa 6–7 recortes reales de prensa, aquí son frases compuestas por código |
| Texto detrás de la persona (caja + contorno + palabra gigante) | CASI | misma construcción; el mate de MediaPipe sobre película de 1950 es más blando y la persona ocupa más cuadro que en el original (plano medio en lugar de plano entero) |
| Fecha gigante detrás con trama | CASI | igual que la anterior; la trama es más fina que la del original |
| Video dentro de las letras | IGUAL | entrada raya → borroso → nítido, borde pixelado, negativo; falta la persona saliendo de las letras (se admite `matte`, no se usó en el ejemplo) |
| Texto circular | CASI | giro, inclinación y desenfoque; el original parece 3D real con más paralaje entre anillos |
| Titular en perspectiva | CASI | cámara en 5 claves; el desenfoque de bordes es más simple que el del original |
| Palabra resaltada con caja dentro del titular | IGUAL | caja negra, letras claras |
| Texto de terminal con corchetes y palabra de color | CASI | IBM Plex Mono en lugar de la mono con aire de píxel del original |
| Falla digital (barras, bloques, negativos) | CASI | negativos en los mismos cuadros; la distribución de bloques es aleatoria, no calcada |
| Gráfica verde que se dibuja y cae en rojo | IGUAL | |
| Cuadrícula de iconos en cascada | CASI | cascada 1 por cuadro y dispersión; el original tiene portadas con ligera perspectiva 3D y más movimiento (energía media 25.6 contra ≈ 11) |
| Sprite con estela de colores | CASI | sprite genérico de puntos; el original usa dos ilustraciones de píxel más detalladas |
| Paneles lado a lado con HUD | IGUAL | r de energía ≈ 0.93–0.96 |
| Logotipo que se arma | CASI | monograma genérico; faltan el cursor y el estallido de ventanas que siguen en el original |
| Barra de progreso de color | FALTA medir | `kt_barra` existe y se usa en el cierre AI Lab, pero no se midió cuadro a cuadro contra el original (≈ t 35.6 s) ni entra en el tramo de paridad |
| Etalonaje | CASI | ver números: nuestro material de archivo en blanco y negro teñido da más calidez y saturación que el metraje de juego del original |

No reconstruido (fuera de los ~23 s elegidos): apertura con logotipo del juego (marca), nube de ventanas de navegador, lluvia de iconos sobre papel, pantallas de código «SYSTEM CRASH», plano final.
