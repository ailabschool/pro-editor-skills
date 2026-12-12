# a_apertura: 0.000–4.167 s (cuadros 0–99)

Plugin: `kit/fx/a_apertura.py` · EDL: `examples/paridad/a_apertura/build_edl.py` → `edl.json` · Créditos: `examples/paridad/a_apertura/CREDITS.md`
Comparaciones: `/home/claude/work/paridad/a_apertura/cmp_tarjeta.jpg`, `cmp_zambullida.jpg`, `cmp_reticula.jpg` · Script de comparación: `/home/claude/work/paridad/a_apertura/cmp.sh nombre f1 f2 …`

EDL completo (100 f = 48 + 24 + 27 + 1, iguales al original):
```json
"finish": {"vignette":0.62,"grain":0.035,"bloom":0.3,"soft":0.45,"ca":0.0022,"cap":1.0},
"shots": [
 {"scene":"ap_tarjeta","dur":48,"look":"none"},
 {"scene":"ap_zambullida","dur":24,"look":"none"},
 {"scene":"ap_reticula","dur":27,"look":"none"},
 {"src":"black","color":"#ffffff","dur":1,"clean":true}]
```
`cap` = 1.0 porque cada escena topa su propio material (0.86–0.92) y así el título queda en blanco puro, como en el original.

## Escena 1: tarjeta CRT sobre campo 3D de fórmulas (0.000–1.958 s, f0–47, 48 f)
**Qué se ve:** una tarjeta luminosa tipo pantalla con un retrato del s. XIX coloreado a mano sobre apuntes matemáticos; crece sobre un fondo negro azulado lleno de fórmulas y números que vienen hacia la cámara en varias profundidades. Título de tres piezas a la izquierda, subtítulo apilado junto a la cara y glitch del parche de la cara.
**Técnica (`ap_tarjeta`):**
- Campo 3D real (`draw_field`): 64 fórmulas y números + 260 motas en coordenadas de mundo (X, Y, Z). La cámara avanza 0.055 unidades por cuadro (`VZ`), la escala es FOC/Z (FOC = 980 px), y el desenfoque gaussiano es ∝ |1/Z − 1/ZF| (foco ZF = 2.6). Los ítems de lejos van en #3A5A6A al 30 %, los de cerca en cian #9CCFE0 al 100 % con halo. Cuando un ítem cruza el plano cercano reaparece al fondo. Así se ven 2–3 capas con paralaje y fórmulas gigantes desenfocadas que pasan junto a la cámara.
- Tarjeta (`draw_card`): afín de 2400×1600 px a pantalla con el ancho por cuadro de la tabla medida `_CARD_W` (383→407→527→663→774→866→958→1010→1046→1062→1070→1141→1264 px en f0…f47: ease-in-out y luego acelera hacia el punch-in), centro con `_CARD_CX`/`_CARD_CY`, halo blanco de 30–50 px, altas lavadas y separación R/B de 2 px.
- Retrato (`portrait`): miniatura anónima de dominio público (Met Open Access 437664) ampliada 6.2x, con mapa de degradado (sombras azul-negro, medios #AA9D88, altas crema), nitidez y grano, fundida con un óvalo suave sobre un fondo generado de apuntes manuscritos (420 fórmulas, ejes y curvas en rosa-durazno/lavanda con rayas azul frío).
- Título (`title_layers`/`draw_title`): Inter Display. Pieza chica "El" (altura de mayúscula ~45 px), grande "Teorema" (152 px de cuerpo, interletrado −3.5 %, borde x = 92, línea base y = 680) y chica "Imposible" alineada al borde derecho de la grande y montada sobre ella. Aparecen en f2/f4/f14 y se quitan en f36.
- Subtítulo apilado (`draw_stack`): "resistió / por / casi" en f36/f44/f48, x = 1297/1916, tope y = 430, interlineado 60 px, fijo a pantalla. Se va en f52.
- Glitch de cara (`crt_content`): en f8–9, 18, 26 y 30–32 se levanta una franja de ojos o de frente, se desplaza 12–30 px y se quema a blanco.

**Paridad: CASI.** Encuadre, tamaños y curva de la tarjeta, posición del título y del subtítulo y campo 3D coinciden (cmp_tarjeta). Diferencias: la cara queda ~1.2x más grande que en el original; las fórmulas usan una serif itálica limpia en vez de trazo de gis manuscrito; el retrato es una miniatura de ~1800 (otra época y otro estilo de foto) y se nota la ampliación desde 543 px.

## Escena 2: zambullida al ojo con contador (2.000–2.958 s, f48–71, 24 f)
**Técnica (`ap_zambullida`):** continúa la misma composición (en f48 la tarjeta aún muestra sus bordes). Escala acumulada con las razones medidas por cuadro: 1.14 (punch-in seco en f48, sin desenfoque), 1.07, 1.09, 1.10, 1.10, 1.12, 1.13, 1.14, 1.15, 1.19, 1.24, 1.34, 1.39 y luego 1.39 saturado. Giro antihorario cuya velocidad crece +1°/f hasta 8°/f en f57 (+0.4°/f después). El ojo migra al centro con ease-out en 8 f. Desde f61 hay zoom infinito en bucle: dos copias del retrato separadas por un factor 2.2 alrededor del ojo, y la grande se desvanece al crecer. Desenfoque radial `PE.zoom_blur(min((r−1)·0.45, 0.2))` y rotacional `PE.rot_blur(0.45·°/f)`. Piel cálida y lavada. Motas teal/naranjas que salen del centro desde f59. Contador en relieve (`emboss_number`: bisel por gradiente de Sobel y sombra suave) dibujado con `PE.quad` en perspectiva (rx 12°, ry −18°, rz −16° que se endereza hacia el corte) desde f58 con los valores medidos 23, 37, 42 … 83, 86, 90.
**Paridad: CASI.** Curvas de escala y giro, tiempos del contador y del corte: iguales. Diferencias: en el tramo del bucle el original conserva más contraste (pelo y ceja oscuros alrededor del ojo); el mío queda más lavado y difuso. El objetivo del zoom cae algo al centro de la cara en vez de justo en la pupila.

## Escena 3: retícula conformal y contador plano (3.000–4.083 s, f72–98, 27 f) + blanco (f99)
**Técnica (`ap_reticula`):** retícula generada (`polar_grid`): las dos familias de círculos tangentes al origen (imagen de la rejilla cartesiana bajo w = 1/z, 40 por lado), círculos polares, radios, eje horizontal brillante y números serif (−4…5, 2i, −2i, 3i, −3i). Origen en x = 880/1916 y una unidad = 190 px, como en el original. Nudo de círculos a la derecha. Nebulosa por fBm (sombras #00080F, medios #061926, acentos naranjas). Empuje del fondo de 1.005/f y de la retícula de 1.008/f. 260 vetas cortas naranjas y cian que salen hacia afuera y se apagan entre f72 y f80. Contador plano de 93 a 167 (+4.625/f, quieto desde f88) con la cifra de 294/1078 H centrada en (895, 515), y sufijo "años" en f86. El cuadro 99 es un plano blanco limpio de 1 f.
**Paridad: CASI.** Composición, escala de ejes, contador y tiempos: iguales. Diferencias: las líneas de la retícula del original son algo más cálidas y densas al centro; las vetas del original son más abundantes; el bisel del contador es ligeramente distinto.

## Números de paridad (HyperFrames measure, original 0–4.167 s vs mío)
| medida | valor | lectura |
|---|---|---|
| look global | luma 0.92 · contraste 0.88 · saturación 1.06 · calidez +8.4 · same_look = **true** | mismo look |
| look 0–2 s | luma 0.80 · contraste 0.90 · saturación 1.02 · calidez +3.5 | el mío algo más oscuro |
| look 2–3 s | luma 1.07 · contraste 0.87 · saturación 1.11 · calidez +28 | la zambullida sale más cálida (anaranjada) |
| look 3–4.1 s | luma 0.83 · contraste 0.86 · saturación 1.11 · calidez −1.5 | ok |
| energía | r = 0.858 · lag 0 s · peak_ratio 0.89 · mean_ratio 0.66 | se mueve en los mismos momentos; un poco menos de movimiento promedio |
| cortes (mío) | f72 (3.000 s), f99 (4.125 s) | iguales a la tabla de la síntesis. El detector, en el original, solo marca f102 dentro de este rango: el corte f48 es un punch-in dentro del mismo still y el f72 cruza con el contador |

(Medido antes de cambiar el retrato a la foto real; el cambio afecta sobre todo a 0–2.5 s.)

## Técnicas reutilizables (para skills)
| nombre corto | para qué sirve | tipo de plugin | función |
|---|---|---|---|
| campo-3d-formulas | fórmulas y números que vienen hacia la cámara con perspectiva real, paralaje y desenfoque por profundidad | helper / SHOT | `draw_field`, `field_items` |
| tarjeta-crt | tarjeta luminosa con halo, altas lavadas, R/B y curva de ancho por tabla | helper | `draw_card`, `card_M` |
| glitch-parche-cara | franja de ojos o frente desplazada y quemada 1–2 f | helper | `crt_content` |
| titulo-3-piezas | lockup chica/grande/chica alineado a la izquierda con apariciones secas | helper | `title_layers`, `draw_title` |
| subtitulo-apilado | palabras apiladas en vertical, fijas a pantalla junto a la cara | helper | `draw_stack` |
| zambullida-exponencial | empuje por razones medidas + giro acelerado + bucle infinito + desenfoque radial/rotacional | SHOT | `ap_zambullida`, `_cum_scale`, `_ang` |
| contador-relieve | cifras grises con bisel y sombra, planas o en perspectiva, que cruzan cortes por cuadro global | helper | `emboss_number`, `draw_counter`, `counter_value` |
| reticula-conformal | rejilla w = 1/z + polar con números de ejes, sobre nebulosa | helper / SHOT | `polar_grid`, `nebula`, `ap_reticula` |
| vetas-salientes | partículas cortas que salen del centro y se apagan | dentro de SHOT | `ap_reticula`, `ap_zambullida` |
| retrato-pd-coloreado | foto de dominio público → coloreado a mano con mapa de degradado + óvalo sobre apuntes | helper | `portrait` |
