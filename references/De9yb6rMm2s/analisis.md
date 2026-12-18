# Análisis medido · De9yb6rMm2s (video-ensayo de perfil biográfico)

Fuente: reel de Instagram De9yb6rMm2s · 82.7 s · 1916×1078 (16:9) · 23.976 fps · 1982 cuadros. Solo se midió lo visual.
Nada del original se reutiliza (personas, noticieros, marcas, logo, textos): ver `examples/perfil_biografico/CREDITS.md`.

## 1. Ritmo y cortes (HyperFrames `measure cuts`)

| Dato | Valor |
|---|---|
| Planos detectados | 127 en 70.9 s de montaje (los últimos 11.8 s son logo + negro) |
| Duración mediana / media del plano | 0.38 s (9 cuadros) / 0.65 s |
| Planos de 2 cuadros (0.08 s) | 22: destellos, negativos y cuadros oscuros de solo subtítulo |
| Plano más largo del montaje | 5.3 s (cabeza parlante 14.5–19.9 s, con subtítulo bajo) |
| Ráfagas | billetes: 28 encuadres de 2 cuadros seguidos (57.77–59.85 s, 12 cortes/s); armas/vehículos: 5 planos de 5 cuadros (56.7–57.6 s) |
| Tipo de corte | seco en >95 %; 13 destellos (blanco o quemado de 1 cuadro); barridos borrosos de 1–2 cuadros al entrar a los marcos |
| Cierre | 69.82 s logo gigante (26 cuadros) → corte a logo chico (52 cuadros) → fundido 20 cuadros → negro 8.7 s |

Estructura: gancho de tarjetas (0–2 s) → título de lugar grande (2–2.5) → título rojo gigante (3.4–4.3) → mosaico (4.9–5.8) →
ráfagas de archivo con subtítulo (6–10) → marco con haz de luz y nombre (9.9–11.5) → diálogo de mesa con subtítulo bajo (14–27) →
virado verde (26.7–27.4) → fotocopia ruidosa (28.5–29.9) → marco otra vez (29.9–30.9) → inserts (reloj, ojo 38.3, negro con halo) →
noticiero/entrevistas (40–44.8) → palabra sola sobre blanco (45.8–46.7) → mapas/visión nocturna (46.7–50) → mosaico 2×2 (50.5–51.3) →
collage verde (51.3–52.5) → verde claro (52.5–53) → montaje militar (53–57.7) → billetes (57.8–59.9) → mesa (60–63.6) →
carta con título rojo (63.6–64.9) → pantalla de tubo (64.9–66.1) → rostros con luces (66.1–69.8) → logo.

## 2. Subtítulo

| Parámetro | Medida |
|---|---|
| Tipografía | sans geométrica negrita muy cerrada (equivalente libre: Inter Bold, tracking −0.055 em) |
| Tamaño | em ≈ 0.079 del alto (ascendente 62 px de 1078 = 0.0575); frase de 2 palabras ≈ 0.18–0.24 del ancho |
| Posición | centrado en (0.500, 0.471); en los planos de diálogo de mesa baja a y ≈ 0.65 para no tapar la cara |
| Palabras en pantalla | 1–3 (nunca más); la frase se arma palabra por palabra («He» → «He spends») y se reemplaza entera al cambiar |
| Cadencia | 2.2–2.6 cambios por segundo; cambia con la voz, no con el corte: cruza los cortes sin moverse |
| Entrada / salida | corte seco, sin animación ni fundido |
| Color | blanco puro; negro (#0a0a0a) sin halo sobre fondos claros (billetes, entrevista blanca) |
| Sombra | no hay sombra dura; sí un halo blanco: corto (σ ≈ 0.013 del alto) + luz ancha (σ ≈ 0.08 del alto) que sobre negro se lee como un foco (nivel ≈ 120/255 junto a la letra, ≈ 50 a 0.2 del alto) |
| Borde | ligeramente irregular (tinta gastada), se nota en ampliación |
| Variantes | cursiva serif fina mezclada con la negrita en citas («_How is this_ possible», «and **MOXIE**»); palabra clave GRANDE ×2.3–2.5 con halo fuerte («nominated??», «INFACT», «nobody», nombre del lugar) |
| Cuadros de solo subtítulo | 2–5 cuadros de negro (o gris muy oscuro con grano) con la palabra y su halo, usados como parpadeo |

## 3. Tratamientos de color (hex medidos)

| Tratamiento | Dónde | Paradas sobre la luminancia |
|---|---|---|
| Negativo cian | 4.63–4.80 s (4 cuadros) | negativo del plano + #021d03 → #0b6f7a → #35c8d2 → #c9f4f2 → #ffffff |
| Rojo oscuro | 8.0–8.7, 9.5–9.9 s | #000000 → #310000 → #6b0001 (medios) → #e2141a → rosa en altas luces |
| Verde oscuro | 26.7–27.4, 51.4–51.9 s | #000a00 / #001700 → #06420f → #1f9a3a → #8fa18b |
| Verde claro (lavado) | 52.55–53.0 s | #12a03a → #66dc82 → #befdcd → blanco |
| Bar cálido oscuro | mesa 14–27, 60–63 s | negros aplastados, rojos de fondo, piel cálida |
| Fotocopia B/N | 28.5–29.9 s | umbral con ruido; media 195, desviación 69 en los cuadros quemados; fondo oscuro #1b171d |
| Tubo cian | 64.9–66.1 s | baja resolución, #9fd9dc con franjas verticales de fósforo |
| Global (`measure look`) | todo | luma 101.8 · contraste 63.7 · saturación 0.40 · calidez +14.7 |

## 4. Marco con haz de luz (9.93–11.5 y 29.9–30.9 s)

- Fondo blanco puro con **dos cuñas de sombra grises fijas** (no se mueven: el «barrido» es un haz diagonal quieto): gris 103 con grano σ 5.5,
  borde suave ≈ 0.006–0.008 del ancho. Cuña superior: por encima de la recta (0.209, 0.04) → (0.95, 0.269). Cuña inferior: por debajo de (0.05, 0.603) → (0.333, 0.96).
- Foto/video: rectángulo final x 0.20–0.80, y 0.22–0.825 (60 % × 60 %). Llega a 1.18× y se asienta en 8 cuadros (ease-out); después encoge 1.5 % (0.608 → 0.598 del ancho).
- Sin borde propio: el «marco blanco» es el fondo. Grano sobre la foto.
- Antes: ráfaga de 4 fotos chicas (0.19 → 0.22 del ancho) con **cuatro esquinas cuadradas** (0.005 del ancho) tipo manijas de selección, 3 cuadros cada una; las dos primeras sobre el blanco con haz, las dos siguientes sobre negro con resplandor cálido y esquinas blancas; termina con 1 cuadro de barrido borroso.

## 5. Otras escenas

| Escena | Medidas |
|---|---|
| Gancho de tarjetas (0–2 s) | 9 fotos como tarjetas envejecidas (borde crema, orilla gastada), 2 columnas de 0.5 del ancho; una nueva cada ~5.4 cuadros alternando columna; entra desde abajo en ~7 cuadros con desenfoque y tapa la anterior; blanco de 1 cuadro en el cuadro 28 |
| Título rojo gigante (3.38–4.30 s) | palabra condensada roja #f0121a de 0.84 del ancho × 0.50 del alto sobre plano oscuro, sombra negra, crece ~3 % |
| Mosaico (4.92–5.84 s) | 3×2 clips, se destapan 1 cada 2 cuadros sobre blanco; palabra grande con halo encima |
| Palabra sobre blanco (45.84–46.67 s) | 7 cuadros: silueta negra que llena el cuadro y se encoge a 0.11 del ancho en (0.70, 0.67); palabra negra em 0.172 del alto (12 letras = 0.47 del ancho) centrada en (0.50, 0.44), borde gastado con motas; la figura sigue alejándose; últimos 7 cuadros con franjas de video B/N barridas |
| Ojo macro (38.29–38.70 s) | 10 cuadros, iris centrado, saturación alta, empuje leve |
| Collage verde (51.34–52.51 s) | fondo #6c9071 con círculo y mano/ala de sombra (#53825c); personas recortadas en B/N de alto contraste con grano; cambian por corte cada 6–9 cuadros; los dos primeros recortes sobre retrato virado a verde oscuro |
| Billetes (57.77–59.85 s) | 28 encuadres de 2 cuadros; papel #fdfde0 quemado sobre tela azul-negra #070001; esquina con cifra grande; subtítulo negro |
| Carta + título (63.60–64.86 s) | madera roja veteada a ~58° (#571d11–#60150a); carta 0.195 × 0.50 girada −8° en (0.345, 0.50); título rojo #e8101c de 0.37 del ancho × 0.25 del alto con resplandor; deriva 0.03 a la izquierda en 30 cuadros |
| Logo (69.82–73.9 s) | figuras de luz blanco cálido #f3f1eb sobre #07080f con grano; 26 cuadros a 2.7× con franja vertical de luz que cruza y cámara que se aleja; corte seco a tamaño final (≈0.50 del alto); respiración del halo; fundido de 20 cuadros |

## 6. Transiciones

Corte seco como norma. Además: blanco de 1 cuadro, negativo de 2–4 cuadros, cuadro negro con subtítulo, barrido borroso de 1 cuadro (zoom/dir blur) al entrar o salir de los marcos, losetas blancas que tapan/destapan (2.0 y 4.9 s), franjas barridas al salir de la palabra sobre blanco.

## 7. Paridad (reconstrucción de 24.1 s vs. los mismos tramos del original)

HyperFrames 0.10.36 sobre `ref_tramos.mp4` (25 tramos del original pegados en el mismo orden y con la misma duración) y `reconstruccion.mp4`:

| Medida | Original | Reconstrucción | Lectura |
|---|---|---|---|
| energy r / lag | — | r = 0.67 · lag 0 s | misma acción al mismo tiempo |
| mean_ratio / peak_ratio | 1 | 0.90 / 1.06 | misma cantidad de movimiento |
| cortes detectados | 47 | 46 | — |
| luma | 101.8 | 92.2 (×0.91) | — |
| contraste | 63.7 | 57.2 (×0.90) | — |
| saturación | 0.397 | 0.368 (×0.93) | el archivo de 1947 es B/N |
| same_look | — | true | — |

| Técnica | Estado | Nota |
|---|---|---|
| Subtítulo 1–3 palabras con halo, corte seco, cruza cortes | IGUAL | |
| Subtítulo bajo con cursiva serif + negrita | IGUAL | Instrument Serif Italic + Inter Bold |
| Palabra clave grande con halo | IGUAL | |
| Subtítulo negro sobre claro | IGUAL | |
| Gancho de columnas de tarjetas | CASI | el original mezcla recortes de foto actual a color; aquí retratos CC0 |
| Título rojo gigante | IGUAL | Anton (OFL) en lugar de la condensada del original |
| Negativo cian / rojo / verde / verde claro | IGUAL | paradas medidas |
| Mosaico que se destapa | IGUAL | |
| Marco con haz de luz + ráfaga de fotos con esquinas | IGUAL | geometría medida |
| Fotocopia ruidosa alternada con oscuro | IGUAL | |
| Ojo macro | CASI | se usa una miniatura de ojo de museo (B/N virada), no un macro a color |
| Palabra sobre blanco con figura | IGUAL | figura = avión de papel dibujado (o cualquier matte) |
| Collage verde | CASI | los mattes automáticos incluyen el escritorio; la mano de sombra es dibujada |
| Billetes cada 2 cuadros | CASI | billete ficticio propio, menos grabado fino que uno real |
| Carta + título rojo | IGUAL | carta de diseño propio |
| Pantalla de tubo | IGUAL | |
| Logo de rombos de luz | IGUAL | marca propia (tres rombos en escalera), misma coreografía |
| Cuernos dibujados sobre una persona (34.3–35.1 s), nombre en cursiva gruesa (8.0 s), cintillos de noticiero | FALTA (a propósito) | son contenido del original, no técnica reutilizable |
