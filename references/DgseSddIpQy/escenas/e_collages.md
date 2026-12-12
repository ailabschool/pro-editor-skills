# Grupo e_collages — tramo 30.000–45.958 s (cuadros 720–1102, 383 f)

Plugin: `kit/fx/e_collages.py`. EDL: `examples/paridad/e_collages/build_edl.py` -> `edl.json` (cuadro local N = f720+N).
Comparaciones: `/home/claude/work/paridad/e_collages/cmp_{muro,tel,teal,trip,horse}.jpg`. Render: `.../e_collages/e_collages.mp4`.
Material: generado por código + clips de dominio público de `/home/claude/demo/src` (no se bajó nada extra). Las "cabezas"
son bustos sin rostro generados; las marcas son texto propio ("AI LAB", "MODELO-5", "Modelo 5.5", "ai lab").

## Lista de planos (duraciones = original)
| local | abs | f | plano | cómo |
|---|---|---|---|---|
| 0 | 720 | 5 | cola del presentador (60) | clip de relleno, look night |
| 5 | 725 | 33 | escenario abierto (61) | clip de relleno |
| 38 | 758 | 1 | blanco | `accent ["white"]` |
| 39 | 759 | 25 | **muro 3D de tarjetas** (62) | `scene muro_tarjetas` |
| 64 | 784 | 16 | **mano con teléfono** (63) | `scene telefono_mano` |
| 80 | 800 | 14 | **teléfono macro** (64) | `scene telefono_macro` |
| 94 | 814 | 1 | blanco | accent |
| 95 | 815 | 16 | teléfono 2.ª toma (65), 1 f negativo | `telefono_macro` + `tin invert 1` |
| 111 | 831 | 34 | martillo (66) | relleno |
| 145 | 865 | 11 | marco de madera (67) | relleno + `tin blurfade 4` |
| 156 | 876 | 20 | taller (68) | relleno |
| 176 | 896 | 2 | blanco + negativo del saliente | mismo clip, `accent ["white","invert"]` |
| 178 | 898 | 48 | entrevista (69) | relleno |
| 226 | 946 | 53 | **muro duotono + cabezas** (70) | `scene muro_duotono` |
| 279 | 999 | 14 | mismo collage, fondo cortado (71) | `muro_duotono` seed nuevo, `bg_s .652`, `i0 53` |
| 293 | 1013 | 3 | **negativo -> gris -> negro** | `scene neg_gris_negro` |
| 296 | 1016 | 24 | **tríptico de marcas** (72) | `scene triptico` |
| 320 | 1040 | 16 | **tarjeta caballo + HUD** (73) | `scene caballo_hud` |
| 336 | 1056 | 19 | **siluetas + pixelado** (74) | `scene siluetas` + `tout pixel` |
| 355 | 1075 | 28 | manos (75, hasta f1102) | relleno con gain 0.75->1.2 |

## Escenas

### 1. Muro 3D de tarjetas — 31.625–32.667 s (f759–783, 25 f)
- Qué se ve: una pintura grande sola sobre negro (#0B0A0C) con otra asomando arriba a la derecha; la cámara retrocede y
  aparecen ~25 tarjetas de varios tamaños en una rejilla suelta; dos tarjetas cercanas pasan desenfocadas por la izquierda.
- Técnica: cámara en perspectiva real. Cada tarjeta tiene (x, y, ancho, profundidad d). Escala en pantalla = 1/(D+d−1)
  con D = 1/z(i); z sigue la curva medida `WALL_CURVE`. Las tarjetas con d<0.8 llevan desenfoque gaussiano proporcional
  (profundidad de campo) y todo el cuadro lleva `zoom_blur` cuando la escala cae >3 %/f. La rejilla se filtra para que a
  z=1 solo se vean la principal y la de arriba a la derecha (como el original).
  `{"scene":"muro_tarjetas","dur":25,"seed":7,"look":"none"}`
- Medido: principal 826 px -> ~180 px (1 -> 0.22); 1, .97, .93, .9, .86, .83, .79, .75, .72 (8 f casi quietos), luego
  .62, .49, .43, .37, .31, .27, .245, .23, .225, .22 (asentado en f18). Principal en x 0.28–0.72 W, y 0.25–1.0 H al inicio.
- Paridad: **CASI**. Encuadre, curva, tamaños y desenfoques coinciden; cambia el contenido (archivo teñido en vez de
  pinturas/fotos a color) y la densidad final es algo mayor que la del original.

### 2. Teléfonos — 32.667–34.625 s (f784–830)
- 63 (16 f): mano con teléfono vertical inclinado ~12°, pantalla blanca con orbe azul, fondo cálido desenfocado, empuje
  +0.28 %/f. Técnica: todo dibujado (rectángulos redondeados, orbe por degradado radial, mano con elipses difuminadas).
- 64 (14 f) y 65 (16 f): pantalla con retícula de fotos en perspectiva fuerte (`getPerspectiveTransform`), banda nítida con
  `PE.tilt_dof` que se desplaza (reenfoque), scroll vertical, dedo desenfocado arriba a la derecha; 65 alejamiento 1 -> 0.973
  y 1 f negativo de entrada.
  `{"scene":"telefono_macro","dur":16,"seed":9,"scroll":9,"s0":1.0,"s1":0.973,"focus":[0.55,0.5],"tin":{"type":"invert","frames":1}}`
- Paridad: 63 **FALTA** (la mano dibujada se ve plana/caricaturesca; haría falta material real de una mano o un render 3D).
  64/65 **CASI** (perspectiva, DOF, scroll y negativo iguales; la inclinación del original es más lateral y más desenfocada).

### 3. Muro duotono con cabezas — 39.417–42.208 s (f946–1012, 53 + 14 f)
- Qué se ve: retícula irregular de capturas de interfaz en duotono azul petróleo que se aleja; cabezas recortadas en gris
  suben desde abajo una tras otra hasta formar una fila de 5 con la del centro más grande.
- Técnica: lienzo de capturas falsas (`_fake_ui`: títulos serif/sans, renglones, avatares, cajas) de 1.9 × 1.75 el cuadro,
  mapa de degradado `DUO`, líneas de 5 px al 92 %. Cámara: `s *= 1 − 0.04·0.94^n`, ancla fija en (0.42, 0.40) del cuadro
  (el punto del lienzo bajo el ancla no se mueve). Cabezas: bustos generados `_bust` (alfa duro, contraste 1.2, halo
  oscuro), entrada expo-out (0.38^j de 0.9 H, ~1/3 H el primer cuadro), desenfoque vertical 15 px -> 1 px en 5 f, barra de
  corte horizontal desplazada 4 % W en el primer cuadro, crecimiento +0.7 %/f. Glitch: separación R/B ±4 px + 3–8 bloques
  de 10–60 px desplazados ±30 px (algunos teñidos de azul) en los cuadros 38–42 y en 71 cuadros 4–10.
  `{"scene":"muro_duotono","dur":53,"seed":21,"glitch":[[38,42]]}` y `{"scene":"muro_duotono","dur":14,"seed":34,"i0":53,"bg_s":0.652,"dark":0.82,"glitch":[[4,10]]}`
- Medido: paleta #010206 -> #032527 -> #296B6A -> #4F968E -> #B1AFA0; escala 1 -> 0.652 en 52 f; entradas de cabezas en
  los cuadros 9 (centro), 15 (der.), 21 (izq.), 30 y 38 (extremos).
- Paridad: **CASI**. Movimiento, paleta, barrido, tiempos de entrada y glitch iguales. Las cabezas son maniquíes sin rostro
  (por regla: nada de personas reconocibles) y las capturas son más grandes/legibles que el original en f946.

### 4. Negativo -> gris -> negro — 42.208–42.333 s (f1013–1015, 3 f)
- f0 = negativo del último cuadro del plano 71 (el teal pasa a salmón y los bustos a claro), f1 = #CBC7C8 plano (cae
  "cada"), f2 = #03070B con viñeta elíptica tenue. `{"scene":"neg_gris_negro","dur":3,"prev":M71,"prev_i":13}`
- Paridad: **IGUAL** (en color y cadencia; cambia solo el contenido del negativo).

### 5. Tríptico de marcas — 42.333–43.333 s (f1016–1039, 24 f)
- Arriba: logotipo cromado "AI LAB" en itálica con órbita azul petróleo y estrella naranja; entra deslizando con el borde
  derecho medido (57, 420, 653, 843, 981, 1097, 1193, 1271, 1335, 1384, 1420, 1448, 1464, 1472, 1475 px) y `dir_blur`
  = 0.35·velocidad mientras va a >100 px/f. Medio: "Modelo 5.5" serif crema #D5D0C5, mayúscula 72 px, base y 574, entra en
  el cuadro 11 doble (±10 px) y borroso, nítido en 13, con renglón fantasma al 10 %. Abajo: letrero LED de puntos "ai lab"
  sobre piedra con postes claros, entra de golpe en el cuadro 16. Salida: barrido horizontal 2 f (40 px/f, corre 12 px/f).
  El subtítulo baja a y 0.62. `{"scene":"triptico","dur":24,"name":"Modelo 5.5"}`
- Paridad: **IGUAL/CASI** (composición, curvas y entradas iguales; el logotipo propio es menos detallado que el original).

### 6. Tarjeta con caballo y HUD — 43.333–44.000 s (f1040–1055, 16 f)
- Tarjeta x 570–1705 px (59 % W), y 0.17–1.0 H, escala 1 -> 1.14, tiembla ±10–35 px por cuadro; 2 f iniciales de
  columnas estiradas + desgarro de filas; fondo: el mismo material muy desenfocado y mapeado a #1D2731. HUD con PIL:
  caja carmesí 2 px, 3 cajas menores, 5–8 cuadritos huecos, etiquetas mono "x: N  y: N" nuevas cada cuadro (#9CC4C6),
  2 arcos punteados (8/8 px) con chevrón. `{"scene":"caballo_hud","dur":16,"in":1.5}`
- Paridad: **CASI**. Encuadre, temblor, HUD y barrido de entrada iguales; el material disponible es un noticiero de rodeo
  (no un caballo aislado corriendo), así que el sujeto no se lee igual.

### 7. Siluetas con pixelado — 44.000–44.792 s (f1056–1074, 19 f)
- Mapa granate #550C27 -> naranja #935428 -> crema #D8C49A sobre la luma umbralizada suave del clip, polvo abajo, brillo
  suave. Tartamudeo del núcleo (`tout pixel`) en los cuadros 14–18: mosaico 128 -> negativo con desenfoque -> 50 % ->
  mosaico 16 -> limpio. `{"scene":"siluetas","dur":19,"in":3.0,"tout":{"type":"pixel"}}`
- Paridad: color y pixelado **IGUAL**; forma **FALTA**: el clip de rodeo no da siluetas de manada limpias. Haría falta un
  clip de dominio público de caballos corriendo de perfil o siluetas generadas.

### Planos de relleno (60, 61, 66–69, 75)
Fuera del encargo de collages: se rellenan con clips de archivo, looks del núcleo y la cámara medida, para que el tramo
tenga la duración exacta. Paridad **FALTA** (otro material); duraciones, cortes y acentos sí son iguales.

## Números de paridad (HyperFrames measure)
`npx hyperframes measure cuts` (tiempos locales, s; original = abs − 30):
- Original: 0.208, 2.667, 3.333, 4.625, 6.000/6.125, 6.500, 9.417, 13.333, 14.000, 14.583 (pixelado), 14.792; destellos 1.583, 3.917, 7.333, 12.208.
- Nuestra: 0.208, 2.667, 3.333, 4.625, 6.083, 6.500, 9.417, 11.625, 14.792; destellos 1.583, 3.917, 7.333, 12.208.
- Coinciden 7 cortes al cuadro y los 4 destellos. No se detectan en la nuestra 13.333 y 14.000 (tarjeta HUD y siluetas
  salen del mismo clip de rodeo, el cambio de imagen es menor) y sí aparece 11.625 (corte del fondo 70->71, que en el
  original es solo del fondo y el detector no marca).

`npx hyperframes measure look` 30–45.958 s vs. nuestra (32 cuadros): luma 51.9 vs 52.8 (×1.02), contraste 38.8 vs 33.1
(×0.85), saturación 0.487 vs 0.399 (×0.82), cuota BN 0.06 vs 0.34, calidez 0.4 vs −1.0; veredicto `same_look: true`.
Lo que falta: más saturación y calidez (el material de relleno y las tarjetas son archivo BN teñido; el original usa
fotos a color en el muro y planos cálidos de piel). No se corrió `energy`/`curve` por tiempo.

## Técnicas reutilizables
| nombre corto | para qué sirve | tipo | función |
|---|---|---|---|
| muro-3d-perspectiva | retroceso de cámara sobre tarjetas en varias profundidades con DOF y paralaje reales | SHOT | `muro_tarjetas` |
| curva-por-tabla | reproducir una curva medida cuadro a cuadro (lista de escalas) | patrón | `WALL_CURVE` |
| capturas-falsas | interfaces de texto/botones generadas como material de collage | helper | `_fake_ui`, `_screens` |
| duotono-alejamiento-ancla | muro duotono que se aleja con s*=1−a·r^n y ancla fija | SHOT | `muro_duotono` |
| recorte-sube-con-corte | figura recortada que sube con desenfoque vertical y barra de corte el primer cuadro | patrón | `muro_duotono` (bloque cabezas) |
| glitch-rgb-bloques | separación R/B local + bloques desplazados teñidos | patrón | `muro_duotono` (glitch) |
| busto-maniqui | figura de cabeza y hombros sin rostro para no usar personas reales | helper | `_bust` |
| negativo-gris-negro | acento de 3 f entre bloques | SHOT | `neg_gris_negro` |
| franjas-de-marca | tríptico: deslizamiento medido + texto doble borroso + corte seco + barrido de salida | SHOT | `triptico` |
| led-matriz | letrero de puntos sobre textura | helper | `_band_led` |
| tarjeta-hud-rastreo | tarjeta que tiembla con HUD que cambia cada cuadro | SHOT | `caballo_hud` |
| silueta-gradiente | mapa de degradado de 3 tintas sobre luma umbralizada | SHOT | `siluetas` |
| telefono-macro | retícula de fotos en perspectiva con tilt-DOF y scroll | SHOT | `telefono_macro` |
