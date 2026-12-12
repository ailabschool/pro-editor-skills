# Grupo f_match_cuts: tramo 45.958–60.375 s (cuadros 1103–1448, 346 f)

Plugin: `kit/fx/f_match_cuts.py` · EDL: `examples/paridad/f_match_cuts/build_edl.py` → `edl.json` · Render: `/home/claude/work/paridad/f_match_cuts/f_match_cuts.mp4` · Comparaciones: `/home/claude/work/paridad/f_match_cuts/cmp_*.jpg` (script `cmp.py`).
Cuadro local = cuadro del original − 1103. Todo el material circular, los billetes, chips, rostros, maniquí y barras se dibuja por código; los planos de archivo salen de `/home/claude/demo/src` (no se bajó material extra, así que no hay CREDITS.md propio).

## Paridad medida con HyperFrames (tramo completo, original 45.958–60.375 contra el render)
| medida | resultado | lectura |
|---|---|---|
| `measure energy` | **r = 0.929, lag 0 s**, peak_ratio 1.05, mean_ratio 0.80 | se mueve en los mismos cuadros; un poco menos de movimiento medio (los planos generados son más quietos que el material real) |
| `measure look` | luma 39.8 vs 45.5 (×0.87), contraste 25.1 vs 37.9 (×0.66), saturación ×0.88, calidez −12.4 vs −11.2 | color y temperatura iguales; **falta contraste** (los planos generados tienen menos micro-detalle y el acabado `cap .84` topa altas) |
| `measure cuts` | 22 cortes detectados; 17 de 23 caen en el cuadro exacto (1, 11, 68, 89, 139, 150, 159, 184, 203, 219, 227, 249, 306, 311, 322, 329 …) | los no detectados o corridos son cortes tapados a propósito por un efecto (negativo 4 f del chip, rejilla 8×4, barrido del ocular, blanco+negativo) o de baja diferencia (billetes→maniquí, remolino→nubes) |
| `measure curve` | no se corrió por tiempo | la apertura del ocular usa los 12 diámetros medidos tal cual y la tarjeta la fórmula medida `0.47+0.53·0.6^f`, sin ajustar curva |

## Escenas
| # | tiempo (cuadros) | qué se ve | técnica | parámetros medidos | estado |
|---|---|---|---|---|---|
| 1 | 45.958–46.417 (1103–1113) | último cuadro del plano saliente en negativo + brazos robóticos de fábrica con 1 f negativo de entrada | `fx.invert` en un plano de 1 f + `fx.inv_head: 1`; el subtítulo queda blanco | negativo puro 255−x, luma ~33→~171; paleta #000D1B/#08516E/#337388 | CASI: el material de fábrica es más oscuro y menos nítido que el original |
| — | 46.417–47.125 (1114–1130) | horizonte nocturno con bokeh, deriva | `cam.s 1.12→1.14`, `fx.inv_tail: 1` | #00060E/#020B16/#1A4B60 | CASI (solo cambia el contenido) |
| — | 47.125–48.000 (1131–1151) | chip dorado en dedos azul petróleo, 12 fps, 4 f negativo de entrada | SHOT `fm_chip_hand` + `hold: 2` + POST `fm_inv {end:4}` | #00050B/#377188/#A7946F | CASI: el chip queda gris-teal, falta el dorado saturado del original |
| 2 | 47.792–48.167 (1147–1156) | retícula de losetas 8×4 crema que tapa el plano saliente hasta ~85 % y sale tras el corte | `tout: {"type":"tiles_in","frames":5}` en el chip + `tin: {"type":"tiles","mode":"cream","frames":5,"color":"#bbb9b3","open0":.3}` en la pantalla partida | cobertura 4→14→20→27 de 32; #BBB9B3; salida 55→0 % en 4–5 f | IGUAL (motor) |
| 3 | 48.000–48.750 (1152–1170) | pantalla partida de dos planos con divisor claro que deriva | SHOT `fm_split` (`a`, `b` = planos con su cámara y look) | divisor #A8BBA2 de 3–4 px con brillo, deriva `5·sin(0.45i)+2·sin(1.3i)` px (±5–7) | CASI: el contenido no son retratos (no se usan personas reconocibles) |
| 4 | 48.792–49.625 (1171–1191) | billete que GIRA con desenfoque de movimiento fuerte | SHOT `fm_spin_bill`: billete ficticio "AI LAB" dibujado, giro 7°/f sobre pivote fuera de centro, escala 2.6, `rot_blur 13°` + `dir_blur 40 px` a media resolución, mapa #3F4336/#757261/#A7A594 | | CASI: el original tiene franjas diagonales más marcadas (desenfoque lineal mayor) |
| 5 | 49.667–50.958 (1192–1223) | billetes contándose a 12 fps con parpadeo de duotono crema/amarillo ↔ cian por paso | SHOT `fm_bills_count` + `hold: 2`; 3 capas de billete con salto aleatorio por paso, franja negra superior variable; LUT alterna por paso | navy #001527 → #156583 → #9B8657 (pico #D8BC60) vs cian puro | CASI: el billete generado tiene menos detalle de grabado que el real |
| 6 | 51.000–52.583 (1224–1261) | maniquí sin rostro con punch-in; rostro de robot naranja; rostro de robot cian con banda de luz; TÍTULO GRANDE de una palabra que cruza el corte | SHOT `fm_mannequin {punch:11}` + `fm_robot {tone:"orange"}` + `fm_robot {tone:"cyan"}`; GFX global `fm_bigword {"text":"inteligencia","start":139,"dur":20}`; subtítulo con `clear` en 139 | punch ×1.13 en 51.458; banda: gaussiana y≈400, FWHM 260 px, #A3A39C en pantalla; título Bold, −4 %, línea base y 632 (58.6 % H), ~41 % W | CASI: rostros de robot esquemáticos; el título queda gris claro porque los GFX pasan por el acabado (`cap .84`), ver cambios de núcleo |
| — | 52.583–55.417 (1262–1329) | entrevista abierta / cerrada (punch ~1.9×), rejilla 8×4 hacia un plano 4:3 de acuario, sala 4:3 | planos de archivo + `window {ar:1.31,h:1}` + `tout tiles_in 6` / `tin tiles cream` | #040509/#06131A/#936F59; 4:3 de 1412 px | CASI (solo cambia el contenido) |
| — | 55.417–56.333 (1330–1351) | tabla con virutas en cámara lenta | archivo `speed .5` + `dof` | #0D1216/#6F5C4A/#B1A38B | CASI |
| 7 | 56.333–57.250 (1352–1373) | MATCH CUT DE CÍRCULOS: aro de ocular fijo, 12 imágenes circulares distintas de 1 f (órbitas, carta, plano azul, radar, ojo, sol grabado, reloj, hexagrama, rueda, plato, anillos armilares), la abertura se cierra; aterriza en la luna, se sostiene 6 f, baja inclinándose y se apaga; último cuadro: borde desenfocado del ocular que barre sobre el cielo | SHOT `fm_ocular` (dur 22) | Ø 1660, 1627, 1590, 1560, 1525, 1491, 1430, 1416, 1399, 1354, 1314, 1265 px en (962, 540); luna 6 f; bajada y 0→186→667 px con luma ×1, .55, .25; orilla cromática 2 px; cuadro 21 = barrido con cima en y≈130 | CASI: estructura, tamaños y tiempos iguales; los grabados del original tienen más textura de papel antiguo que los dibujos generados |
| 7b | 57.250–57.917 (1374–1389) | cielo teal con luna creciente y nubes (luna→luna) | SHOT `fm_moonsky` + TRANS `fm_edge_sweep {frames:1}` (cima del aro en y≈640) | #14485F→#2A82A2, nubes #C9BFB0, luna Ø≈0.19 H en (0.45 W, 0.36 H), empuje 1→1.025 | IGUAL en el barrido; CASI en el cielo (nubes de ruido, menos volumen) |
| 8 | 57.917–58.000 (1390–1391) | blanco + negativo | plano de 1 f `accent ["white"]` + `accent ["invert"]` en el primer cuadro de la oficina | #FCFCFD; negativo levantado con subtítulo invertido | IGUAL (motor) |
| 9 | 57.958–58.917 (1391–1413) | oficinas de noche con barrido vertical de luces, ENCOGER A TARJETA con 4 esquinas, cambio de contenido dentro de la tarjeta (chip cuadrado con trapecio leve) | SHOT `fm_card {content:"plate", shrink_at:10, smear:[[4,8],[15,18]]}` + `fm_card {content:"chip"}` | `s(f)=0.47+0.53·0.6^f` desde 58.375; tarjeta final ≈902×640; esquinas #C8C8C8 de 27 px a 12 px; fondo #06070C; luces estiradas hasta 300 px con envolvente .3/.7/1/.8/.3; chip 790×790, abajo +13 px | CASI: el material de ciudad tiene letreros en vez de ventanas regulares; el chip queda gris |
| 10 | 58.917–59.000 (1414–1415) | remolino/tinta de 2 cuadros | SHOT `fm_swirl`: ruido de baja frecuencia + remolino polar (ángulo ∝ r^−0.55) + `rot_blur 18°`; f0 verde-teal-crema, f1 rojo-rosa-teal | #4A252E/#6A4D58/#A1B0A0 | CASI: espiral más regular que el fluido real |
| — | 59.000–59.375 (1416–1424) | nubes de tormenta con disco de sol y HUD diminuto | SHOT `fm_clouds_sun` (archivo + mapa + sol + texto HUD) | #070D18/#0E273D/#874731 | CASI |
| 11 | 59.375–60.375 (1425–1448) | gráfica 3D de ~22 barras verdes, estática, en dos planos (auto + figura; azotea con empuje lento) | SHOT `fm_bars3d {plane:"a"}` (7 f) y `{plane:"b"}` (17 f) | #012936/#207469/#2A8977, líneas de barrido cada 5 px, empuje 1→1.02 | CASI: barras correctas en número, color y escala; las siluetas de primer plano son planas |

Fragmento de EDL (el ocular y el cielo):
```json
{"scene": "fm_ocular", "dur": 22},
{"scene": "fm_moonsky", "dur": 16, "tin": {"type": "fm_edge_sweep", "frames": 1}},
{"src": "black", "color": "#fcfcfd", "dur": 1, "accent": ["white"]},
{"scene": "fm_card", "content": "plate", "src": ".../clip_04_city_night.mp4", "in": 6.0, "dur": 18, "shrink_at": 10,
 "smear": [[4, 8], [15, 18]], "accent": ["invert"]},
{"scene": "fm_card", "content": "chip", "dur": 5}
```

## Técnicas reutilizables (para skills)
| nombre corto | para qué sirve | tipo | función |
|---|---|---|---|
| ocular-match-cut | ráfaga de imágenes circulares de 1 f dentro de un aro que se cierra y aterriza en la imagen clave | SHOT | `fm_ocular` (+ `_disc`, `_ring_layer`) |
| barrido-borde-ocular | salir de un ocular/lente bajando su borde desenfocado sobre el plano nuevo | TRANS | `fm_edge_sweep` |
| tarjeta-con-esquinas | encoger un plano a tarjeta con 4 marcas y cambiar el contenido dentro | SHOT | `fm_card` |
| luces-estiradas | barrido vertical de luces brillantes (3–5 f) | dentro de `fm_card` (parámetro `smear`) |
| pantalla-partida-viva | dos planos con divisor brillante que deriva | SHOT | `fm_split` |
| billete-giro | objeto plano que gira con desenfoque rotacional + lineal | SHOT | `fm_spin_bill` (+ `bill_texture`) |
| conteo-duotono | material a 12 fps con LUT que alterna por paso | SHOT | `fm_bills_count` |
| titulo-una-palabra | título grande Bold que cruza un corte y reemplaza al subtítulo | GFX | `fm_bigword` |
| banda-de-luz | gaussiana horizontal en modo pantalla sobre un rostro | dentro de `fm_robot` (`tone:"cyan"`) |
| remolino-2f | inserto abstracto de fluido para tapar un corte | SHOT | `fm_swirl` |
| barras-3d | gráfica de barras 3D en perspectiva, monocroma, con siluetas al frente | SHOT | `fm_bars3d` |
| negativo-en-escena | negativo solo del material en N cuadros de un SHOT generado | POST | `fm_inv` |

## Cambios de núcleo que convendría hacer (no hechos)
1. GFX por encima del acabado (`"over_finish": true`): hoy los GFX pasan por `cap .84`, por eso el título grande sale gris y no #FFFFFF.
2. `fx.inv_head` / `fx.invert` también para planos `scene` (hoy solo en planos de fuente; aquí se resolvió con el POST `fm_inv`).
3. Fuente de subtítulo configurable (Inter/SF): Montserrat es más ancha que la del original.
