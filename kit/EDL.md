# EDL de proedit

Un EDL es un JSON con esta forma. Los tiempos van en **cuadros** (24 por segundo salvo que se cambie `fps`).

```json
{ "w": 1920, "h": 1080, "fps": 24,
  "finish": { "vignette": 0.5, "grain": 0.035, "bloom": 0.25, "soft": 0.5, "ca": 0.0022, "cap": 0.84, "scanlines": 0 },
  "caption_style": { "size": 0.064, "weight": "SemiBold", "color": "#ecf5fa", "tracking": -0.03, "x": 0.5, "y": 0.505 },
  "shots": [ ... ], "captions": [ ... ], "gfx": [ ... ] }
```

**Formato.** En lugar de `w`/`h` puedes poner `"formato": "16:9"` · `"9:16"` · `"1:1"` · `"4:5"` (1920×1080, 1080×1920, 1080×1080, 1080×1350). El motor y las escenas de plugin componen en horizontal y en vertical. Lo que debes saber al escribir un EDL vertical:

- `caption_style.size` y `title.size` son fracción del **alto**: en 9:16 usa 0.036 para el subtítulo (es el valor por defecto si no pones `size`) y títulos a la mitad. Un `title` que no cabe en el ancho se reduce solo (`"max_w": 0.94`; `"fit": false` lo deja salirse).
- El resto de los gráficos (`counter`, `flip`, `wordbuild`, `dotmatrix`, `scramble`, `bigtype`, `sting`, `image`, `corners`, `telemetry`, `textfield`) se mide sobre el **lado corto**: el mismo `size` se ve igual en los dos formatos y nunca pasa del ancho.
- Se recomponen solos en vertical: `flip` (paneles apilados), `split` (filas en lugar de columnas; `"split_dir": "cols"|"rows"` lo fuerza), retículas `tiles` / `tiles_in` / `glitch` / `grid` (8×4 → 4×8; `"fijo": true` las deja), `window` (si no cabe a lo ancho queda al 94 % del ancho con su proporción; en 9:16 queda mejor `{"ar": 0.8, "h": 0.6}`), `wall` (tarjetas más anchas) y `counter` (la etiqueta baja si no cabe a la derecha).
- Posiciones (`x`, `y`, `cards.x`, `bars.x0`…) siguen siendo fracción del cuadro: en vertical ponlas dentro del área segura de Reels/TikTok/Shorts (x 0.07–0.93, y 0.13–0.76). `cam.x` es fracción del ancho del cuadro: con material 16:9 en 9:16 multiplícala por 3.16 para conservar el encuadre.

## Vista previa y velocidad

| Quiero | Comando |
|---|---|
| Ver toda la pieza de un vistazo | `python3 kit/proedit.py edl.json --sheet hoja.jpg --every 12 --escala 0.4` |
| Revisar el ritmo | `python3 kit/proedit.py edl.json previa.mp4 --escala 0.4` |
| Ver uno o varios cuadros a tamaño real | `python3 kit/proedit.py edl.json --still 37 a.png --still 120 b.png` |
| Un tramo | agrega `--range 120:200` |
| El video final | `python3 kit/proedit.py edl.json salida.mp4` (una sola vez, al final) |

`--escala 0.4` dibuja todo al 40 % del tamaño con el mismo encuadre: sirve para composición, texto y ritmo. El grano, el foco y las líneas finas se juzgan a tamaño real con `--still`. La primera vista guarda en la carpeta temporal del sistema (`proedit_previa`, 1.5 GB como máximo) los cuadros que leyó de cada clip; las siguientes ya no lo decodifican y tardan una fracción. Se reconoce el clip por su contenido, así que cambiarlo por otro con el mismo nombre no confunde a nadie, y el render final nunca usa esa copia. El video va más rápido si tu clip mide lo que se va a ver (1080p) y no 4K: cada cuadro se decodifica entero aunque salga chico.

En un plugin, para no volver lento el render: mezcla con `PE.mezcla(a, b, mascara)` y promedia con `PE.promedio(imgs)` (enteros, 3 veces más rápido que en flotante), pega texto con `PE.blit`, lee video con `R.source(ruta).frame(segundo)` y guarda lo que no cambia de un cuadro a otro. Los desenfoques grandes, los fondos de color liso y los giros sin perspectiva ya van por el camino corto; `PROEDIT_EXACTO=1` en el entorno lo apaga si quieres comparar.

## Plano (`shots[]`)

| Clave | Qué hace |
|---|---|
| `src` | Ruta a video o imagen (relativa al EDL). `"black"` + `color` para un fondo liso. |
| `dur` | Duración en cuadros. Obligatoria. |
| `in`, `speed`, `flip`, `fit` | Segundo de entrada en la fuente, velocidad, espejo, `cover`/`contain`. |
| `cam` | `{ "s":[1,1.06], "x":[0,0], "y":[0,0], "rz":[0,0], "rx":[0,0], "ry":[0,0], "ease":"linear" }`. Escala, posición (fracción del cuadro), giro en grados; `rx`/`ry` inclinan en 3D. Curvas: `linear in out inout in_expo out_expo`. Si la escala por cuadro pasa de ±3 % se añade solo el desenfoque radial. |
| `look` | Nombre de look o dict (ver abajo). Por defecto `teal`. |
| `fx` | `dof {strength,axis,focus,width}` · `mblur` (fracción del ancho) + `mblur_ang` · `zblur` · `rblur` (grados) · `barrel` 0.15 · `gain [a,b]` · `blowout N` · `matte [[x,y],...]` · `iris [r0,r1]` · `scan 0.08` · `vsmear [a,b]` · `mirror` · `invert true|[a,b]` · `inv_head N` / `inv_tail N` · `flicker [lookA, lookB]`. |
| `step` / `hold` | `step: 4` repite 1 de cada 4 cuadros (~18 fps). `hold: 2` deja cada imagen 2 cuadros (12 fps). |
| `accent` | Lista por cuadro desde el inicio del plano: `"white"`, `"invert"`, `"grey"`, `"black"`. Ej. `["white","invert"]`. |
| `tin` | Transición de entrada (tabla abajo). |
| `tout` | Salida: `zoom`, `ink`, `fadeout {to}`, `pixel`, `tiles_in`. |
| `cards` | Tarjetas flotantes: `{src,w,x,y,rz,rx,ry,s,start,look,pop,border,shadow}`. |
| `split` | Lista de sub-planos para pantalla partida; `gap`. En vertical se apilan en filas (`split_dir`). |
| `burst` + `tags` | Un clip por cuadro; etiqueta mono centrada por clip. `burst_hold`. |
| `wall` | Muro de tarjetas con retroceso: `{srcs,n,frames,s:[1,0.22]}`. |
| `window` | Ventana sobre negro: `{ar:1.333,h:0.84,feather,grid:[4,3]}`. Si no cabe a lo ancho se ajusta al 94 % del ancho. |
| `gfx` | Gráficos del plano (`start` y `dur` relativos al plano). |
| `clean` | `true` = sin acabado (tarjetas negras de marca). |

### Transiciones de entrada (`tin.type`)

| Tipo | Parámetros | Notas |
|---|---|---|
| `tiles` | `frames`, `mode`: `cream` · `black` · `swap` · `read`; `cols` 8, `rows` 4, `color`, `alpha`, `open0`, `seams` | `read` necesita `window.grid`. |
| `zoom` | `frames`, `amt`, `blur` | Aterrizaje de un empuje; pon `tout.zoom` en el plano anterior. |
| `flash` | `frames`, `full`, `color` | Destello con caída. Para el blanco seco usa `accent`. |
| `dip`, `fade` | `frames` | Raros en este estilo. |
| `blurfade` | `frames` 4 | Disolvencia con desenfoque. |
| `streak` | `frames` 1, `px` 150 | Barrido horizontal de 1 cuadro. |
| `glitch` | `frames`, `cols`, `rows`, `shift` | Bloques. |
| `slide` | `frames` 8, `px` 170 | Entrada lateral con ease-out. |
| `rgb`, `invert` | `frames`, `px` | Separación de canales que decae / negativo del material. |

## Looks

`teal` · `cream` · `night` · `amber` · `green` · `rocket` · `maroon` · `tealwall` · `bw` · `sepia` · `ailab` · `none`.
Look propio: `{"stops":[[0,"#000"],[0.5,"#296b6a"],[1,"#b1afa0"]],"mix":1,"gamma":1}` o silueta a dos tintas
`{"poster":{"thr":0.5,"soft":0.04,"lo":"#550c27","hi":"#d8c49a"}}`.

## Gráficos (`gfx[].type`)

`title` · `counter` · `bigtype` · `flip` · `wordbuild` · `dotmatrix` · `scramble` · `bars` · `hud` · `corners` · `grid` ·
`boxes` · `telemetry` · `textfield` · `image` · `sting` · `band`. Comunes: `x`, `y` (0–1), `start`, `dur`, `fade_in`,
`fade_out`, `opacity`. Los globales (`"gfx"` en la raíz) usan `start` en cuadros del video y cruzan cortes.

## Subtítulo (`captions[]`)

```json
{"f": 100, "w": "La", "new": true}, {"f": 106, "w": "IA"}, {"f": 114, "w": "tardó"},
{"f": 300, "w": "nunca", "new": true, "grow": [1, 1.62]}, {"f": 340, "clear": true}
```
`new` abre frase (borra la anterior en el mismo cuadro). `grow` hace crecer la frase entera. `big`, `x`, `y` por frase.
Si la frase completa (con su `grow`) pasa de `caption_style.max_w` (0.9 del ancho; en 9:16 usa 0.86) se parte en renglones centrados y cada palabra aparece en su lugar final; una palabra sola que no cabe se reduce. `"wrap": false` en `caption_style` lo desactiva. Pasa sobre todo en vertical: frases de 2–3 palabras caben en un renglón.

## Escenas de plugin (`kit/fx/*.py`)

Cada archivo de `kit/fx/` (los que empiezan con `_` no se cargan) puede registrar:

| Registro | Firma | Cómo se usa en el EDL |
|---|---|---|
| `SHOTS` | `fn(R, s, i, k) -> cuadro BGR` | plano `{"scene": "nombre", "dur": N, ...}`; sobre él aplican `look`, `cam`, `fx` (`dof`, `gain`, `blowout`, `matte`, `inv_head`, `inv_tail`, `invert`), `cards`, `gfx`, `post`, `accent`, `tin`, `tout` |
| `GFX` | `fn(frame, g, lf, W, H, seed, R)` | `{"type": "nombre", ...}` en `gfx` del plano o global |
| `TRANS` | `fn(A, B, i, n, p, seed) -> cuadro` | `"tin": {"type": "nombre", "frames": n}` |
| `POST` | `fn(frame, p, i, s, R) -> cuadro` | `"post": [{"type": "nombre", "start": 0, "dur": 4, "pre": false}]`; `pre: true` corre antes de los gráficos |

El cargador inyecta `PE` (este módulo) con los helpers: `grade`, `text_rgba`, `blit`, `zoom_blur`, `rot_blur`, `dir_blur`, `tilt_dof`, `quad`, `warp`, `EASE`, `font`, `hex2bgr`…
Toda escena debe componer en 16:9 y en 9:16. Helpers de formato: `PE.fmt(W, H)` → `"h"` (W/H ≥ 1.2), `"v"` (≤ 0.85) o `"c"`; `PE.corto(W, H)` (lado corto: mide ahí el texto); `PE.area_segura(W, H)` → `(x0, y0, x1, y1)` en fracción (en vertical deja libre la interfaz de la app); `PE.fit_w(rgba, maxw, maxh=None)` reduce un texto o tarjeta que no cabe; `PE.grid_fmt(cols, rows, W, H)` voltea una retícula en vertical; `PE.FORMATOS`. Ramifica con `PE.fmt` y deja intacto el camino del formato en que se midió la escena.
En el plano de una escena no uses claves llamadas `hold` ni `step` para tus parámetros. Plantilla: `kit/fx/_ejemplo.py`.
Catálogo de escenas existentes: `skills/escenas-hipercorte-catalogo`.

## Escenas que se llenan con tu material (`fv_foto_viva`, `a_apertura`)

| Pieza | Claves |
|---|---|
| escena `foto_viva` | `src`, `prof` (por omisión `<foto>_prof.jpg`), `s`, `x`, `y`, `mov`, `amp`, `ease`, `flujo` {`dir`, `amp`, `vel`, `desde`, `hasta`, `zona`, `lejos`}, `chispas` {`n`, `color`, `sube`, `viento`}, `respira`, `foco` + `desenfoque` |
| escena `rastreo_puntos` | `src`, `in`, `cam`, `n`, `llena`, `etiquetas` (número o lista), `look_toma`, `fondo`, `color`, `acento` |
| escena `panal` | `src`, `luz`, `reticula`, `color`, `chispas` |
| escena `ocular_propio` | `discos` [{`src`, `in`, `c`, `r`, `look`}], `diam`, `giro`, `cada` |
| escena `tarjetas_tunel` | `srcs` [{`src`, `in`, `look`, `foco`, `zoom`}], `empuja`, `llega`, `colores` |
| escenas `ap_tarjeta`, `ap_zambullida` con `src` | `foco`, `zoom`, `dentro`, `detras`, `campo`, `titulo`, `titulo_escala`, `corre`, `desde` · `punto`, `giro` |
| escena `muro_tarjetas` con `srcs` | lista de rutas o de [ruta, segundo, look] |
| gfx `contador_relieve` | `de`, `a`, `cuadros`, `persp`, `sufijo`, `sufijo_en`, `alto`, `x`, `y`, `formato` |
| post `termico` | `sube`, `base`, `mezcla` |

## Monocromo con un solo color (`mo_monocromo`)
Para tomas que se quedan en su lugar real. Si quieres recortar a la persona y dibujar el fondo, usa `mo_grafico` (abajo).

| Pieza | Claves |
|---|---|
| escena `mo_toma` | `src`, `in`, `speed` o `vel` [[cuadro, x]…], `foco`, `foco_claves`, `zoom`, `tono` (`sepia`, `bn`, `crema`), `niveles` [negro, blanco, gamma, curva], `pesos` [B,G,R], `mate` + `fondo` (`blanco`, `negro`), `color` {`h`, `ancho`, `suave`, `sat`, `val`, `viva`, `zonas` [[x,y,r]], `sigue`, `sin`, `min_area`, `de`, `hasta`, o `roto` [[s, polígono…]] + `tinta`, `sat_min`}, `sacude`, `estela` {`n`, `paso`, `alfa`}, `estira` |
| tin `mo_latigo` | `frames`, `dir` (1, −1), `eje` (`x`, `y`) |
| gfx `mo_frase` | `t` (`\n` parte renglones), `x`, `y`, `size` (lado corto), `tinta`, `sombra`, `fuente`, `entra` |

## Deporte como gráfico (`mo_grafico`)
Armada en `examples/monocromo_acento/build_edl.py`. El mate (persona arriba, objeto abajo) sale de `hacer_matte.py`.

| Pieza | Claves |
|---|---|
| escena `mo_figura` | `src`, `mate`, `fondo` (`blanco`, `negro`, `estudio`, `toma`, {`cancha`, `vacio`}), `alto` [de, a] (alto de la toma en cuadros), `foco` (punto de la toma) + `en` (dónde cae), `in`+`speed`, `vel` o `trozos` [[s, cuadros, velocidad]], `niveles` [negro, blanco, gamma, relieve], `rojo` [[cuadro, 0..1]], `persona` (0 = solo el objeto), `tinta` (cuerpo en rojo), `recuadro` [de, hasta], `recuadro_inv`, `halo`, `luz` [x, y, radio], `liso` + `letras` + `rueda` (borra letreros del balón y le dibuja costuras), `funde`, `apaga` [[y0, y1, tope, x0, x1]], `tiembla`, `estira` + `estira_hasta` |
| escena `mo_cancha` | `cancha` {`de`, `mira`, `fov`, `gira`, `forma` (`plano`, `disco`, `rampa`), `radio`, `sube_en`, `curva`, `piso`}, `vacio`, `empuje`, `borroso`, `raya` (0..1), `raya_en` |
| escena `mo_puntos` | lo de `mo_figura` para el lugar, `sale`, `rojo` 0..1, `fondo` (`blanco`, `negro`), `paso` |
| escena `mo_cuero` | `rojo`, `luz` (grados), `giro`, `costura` [x, ángulo], `poro`, `semilla`, `empuje` |
| escena `mo_cenital` | `src`, `placa` (la misma toma vacía), `fondo` {`cancha`}, `balon` [[s, x, y, r]], `recuadro`, `gira`, `gira_mas`, `alto`, `foco`, `en`, `trozos` |

## Mundos de color (`mu_mundos`)
Armada en `examples/mundos_color/build_edl.py`. Para igualar y medir: `python3 kit/igualar_color.py`.

| Pieza | Claves |
|---|---|
| escena `mu_toma` | `src`, `in`, `speed`, `foco`, `foco_fin`, `zoom`, `espejo`, `mundo` (`desierto`, `ciudad`, `montana`, `camino`), `grado` {`luz`, `tono`, `croma`, `halo`}, `fuerza`, `piel`, `halo`, `borra` [[s, x, y, medio ancho, medio alto]] (funde un letrero), `alisa` 3–6 (quita cuadritos de compresión antes de abrir la luz) |
| tin `mu_empate` | `frames`, `a` [x, y] de la forma que sale, `b` de la que entra, `z` cuánto se entra |

## Cámara, datos y óptica del documental (`ht_hipercorte_tecnicas`)
Armadas en `examples/hipercorte_tecnicas/build_edl.py`.

| Pieza | Claves |
|---|---|
| escena `ht_documento` | `src`, `claves` [{`f`, `c`, `a`, `rx`, `ry`, `rz`, `en`, `ease`}], `look_doc`, `desenfoque`, `nitido`, `q_foco`, `obturador`, `luz` {`r`, `min`, `en`}, `ruta` {`p`, `f`, `color`, `grosor`, `ease`}, `pulsos`, `notas`, `resalta` {`caja`, `f`, `resto`} |
| escena `ht_tarjetas` | `tarjetas` [{`src`, `in`, `look`, `p`, `w`, `r`, `foco`, `zoom`}], `claves` [{`f`, `p`, `rz`, `z`, `ease`}], `fondo` {`src`, `in`, `look`, `luz`, `px`} |
| escena `ht_encoge` | `tomas` [{`src`, `in`, `look`, `foco`, `zoom`, `f`}], `ancho`, `ar`, `cuadros`, `desde`, `deriva`, `esquinas`, `al_reves` |
| escena `ht_rastreo` | `src`, `in`, `cam`, `look_toma`, `objetos` [{`p`, `f`, `n`, `b`}], `une`, `color`, `relleno` |
| gfx `ht_horizonte` | `valores`, `y`, `x0`, `x1`, `alto`, `color`, `clave`, `entra`, `reflejo`, `ancho`, `max`, `marca` |
| gfx `ht_tablero` | `valores` [[izq, der]…], `per`, `luz` |
| gfx `ht_mono` | `lineas`, `x`, `y`, `size`, `alfa`, `lado`, `cps` |
| post `ht_franjas` | `looks`, `luces`, `claves` [{`f`, `w`, `ease`}], `dir` (el plano va con `"look": "none"`) |
| post `ht_lente`, `ht_sombra`, `ht_apoyo` | óptica (`borde`, `desde`, `hasta`, `px`, `halo`); orilla oscura (`de`, `y`, `suave`, `min`); caída de luz bajo el texto (`x`, `y`, `w`, `h`, `luz`). Con `"pre": true` van antes del texto |

## Opciones añadidas tras la prueba de paridad

| Opción | Dónde | Qué hace |
|---|---|---|
| `"weight": "Inter-Medium"` | `caption_style`, `title` | Inter (OFL, `kit/fonts/Inter-var.ttf`), la más cercana al subtítulo del original. También acepta la ruta a cualquier `.ttf`. Subtítulo del original: `{"size": 0.064, "weight": "Inter-Medium", "color": "#ffffff", "tracking": -0.02, "shadow": 0}` |
| `finish.contrast`, `finish.pivot`, `finish.saturation` | `finish` | Contraste alrededor del gris medio y saturación. HyperFrames midió que faltaban: usa `contrast` 1.2, `saturation` 1.12 como punto de partida |
| `"finish": {...}` en un plano | plano | Acabado propio de ese plano (al unir tramos con acabados distintos) |
| `"over_finish": true` | gráfico | Se dibuja después del acabado: llega a blanco puro (títulos grandes, logotipos) |
| `"accent": ["invert_pure"]` | plano | Negativo puro 255 − x (el `invert` normal es levantado ×0.85 + 40) |
| `{"f": N, "clear": true, "fade_out": 6}` | `captions` | La frase se desvanece en 6 cuadros en lugar de cortarse |
| `tin.slide` + `window` | plano | Ahora se desliza la ventana completa, no la imagen dentro de ella |
| `"skip": N` | plano | Salta los primeros N cuadros del plano (al empalmar tramos que comparten un cuadro) |
| `PROEDIT_MEDIA` | variable de entorno | Carpeta del material en tu máquina; reescribe las rutas `/home/claude/demo/src/...` de los ejemplos |

## Bloques (`kit/bloques.py` y `kit/fx/bl_bloques.py`)
Un `montaje.json` (lista de bloques) se convierte en EDL con `python3 kit/bloques.py montaje.json --formato 16:9|9:16|1:1|4:5`. También puedes escribir las piezas a mano en un EDL:

| Escena | Claves |
|---|---|
| `bl_dato` | `valor`, `desde`, `decimales`, `prefijo`, `sufijo`, `texto`, `etiqueta`, `fuente`, `forma` (`pila`, `lado`, `fila`, `esquinas`), `grafica` (`barra`, `anillo`, `puntos`), `de`, `relleno` (`relieve`, `toma`) |
| `bl_comparacion` | `a`, `b` {`valor`, `prefijo`, `sufijo`, `texto`, `toma`}, `cuando` (0–1), `modo` (`barras`), `titulo`, `fuente`. Con `toma` en cada lado, el cuadro se parte en dos tomas |
| `bl_barras` · `bl_linea` | `titulo`, `items` [{`texto`, `valor`, `sufijo`, `clave`, `toma`}], `de`, `ancho` · `hitos` [{`cuando`, `texto`, `toma`}], `altura` |
| `bl_cita` · `bl_pregunta` | `texto`, `autor`, `cargo`, `comillas` · `texto`, `etiqueta`, `respuesta`, `cuando`, `toma_respuesta`, `lugar_respuesta` |
| `bl_lista` · `bl_definicion` · `bl_capitulo` | `titulo`, `puntos` ["…" o {`texto`, `toma`}], `cierra_junto` · `palabra`, `silabas`, `clase`, `texto`, `nota` · `numero`, `de`, `titulo`, `etiqueta` |
| `bl_tarjeta` · `bl_cierre` | `imagen`, `titulo`, `pie`, `lado`, `proporcion`, `marco` · `texto`, `marca`, `cuenta`, `logo` |
| `bl_puente` | `texto`, `forma` (`disolver`, `luz`, `negro`, `barras`, `circulo`, `ventanas`, `rasgado`, `tinta`), `color`; con `"clean": true`. Los planos vecinos siguen corriendo por debajo |
| `bl_anidado` | `edl`, `de`, `a`, `velocidad`: el EDL de otra skill como un solo plano; con `"clean": true` |
| `gfx` `bl_rotulo` · `bl_ficha` | `nombre`, `cargo`, `lado` · `valor`, `sufijo`, `texto`, `esquina` (`ad`, `ai`, `bd`, `bi`). Van sin caja; `"placa": true` la pone |
| `post` `bl_apaga` | `tono` (`azul`, `verde`… o grados), `cuanto` (0–1), `"pre": true`: baja un solo color de un plano |

Todas piden `"piel"` (nombre en `kit/pieles.json`, o `{"como": "...", "acento": "#..."}`); o pon `"piel_edl"` una vez arriba en el EDL. Con `"acabado": true` y `"clean": true` usan el acabado de su piel. Comunes a todas:

| Clave | Qué hace |
|---|---|
| `toma` | Tu video o foto de fondo: `{"src", "in", "cam", "look", "luz", "desenfoque", "desde", "en", "apaga"}`. Se ve nítida unos cuadros, sale de foco, baja a `luz` (0–1) y le cede el cuadro al texto. En las pieles de papel queda impresa en la hoja |
| `lugar`, `alinea` | `izq`, `centro`, `der`, `abajo-izq`, `arriba-der`… · `l`, `c`, `r` |
| `tam` | Multiplica el tamaño medido en el reel (1.0). Casi nunca hace falta |
| `golpes` | Cuadros en que entra cada palabra, punto, renglón o hito |
| `espera` | Cuadros de toma limpia antes del texto (5; en un gancho, 0) |

En los textos, `*palabra*` es énfasis y `|` salto de renglón.

## Relieve de puntos (`np_nube_puntos`)

| Pieza | Claves |
|---|---|
| escena `np_relieve` | `src`, `in`, `horizonte`, `piso`, `columnas`, `umbral_col`, `mate` (`persona`), `cajas`, `prof`, `yaw`, `pitch`, `acerca`, `ancho`, `cy`, `foco`, `aspecto` (`_v` para 9:16), `arma`, `deshace` [ini, fin], `celda`, `sombra`, `luz`, `luz_suj`, `sigue` [[s, x0, y0, x1, y1]], `nitido`, `relleno` (`renglon`), `despega`, `desnivel`, `rollo`, `ondas`, `curva`, `ladrillo`, `junta`, `foco_fin`, `rodea` [[cuadro, yaw, pitch, acerca, cx, cy, ladeo]] |

## Datamosh (`dm_datamosh`)

| Pieza | Claves |
|---|---|
| escena `dm_ruptura` | `tomas` {nombre: {`src`, `in`, `dur`, `c`, `c_fin`, `zoom`, `c_v`, `zoom_v`, `vel`}}, `golpes` [[cuadro, toma, modo, toma equivocada, picadura]] (`resta`, `canal`, `pliega`, `negativo`, `claro`, `ocre`, `toma`), `luz` [cuadros], `arrastre`, `parches`, `nucleo`, `raspa`, `macro`, `semilla` |
| escena `dm_toma` | `src`, `in`, `de` {`src`, `t`, `foco`}, `funde`, `animo` [[ini, fin, fuerza]], `arrastre`, `deriva` [dx, dy], `residuo`, `bloque`, `bandas`, `foco`, `foco_v`, `zoom`, `semilla` |
## Visor de videocámara y franjas de una misma toma
Armadas en `examples/visor_camara` y `examples/franjas`.

| Pieza | Claves |
|---|---|
| escena `vc_visor` | `placa` {`src`, `pantalla` (4 esquinas), `silueta` (polígonos), `encuadre`}, `pantalla` {`src`, `in`, `c`, `c_v`, `zoom`, `tinte`, `osd`, `reloj`, `modo`, `cambios`}, `fondo` {`src`, `c`, `zoom`, `luz`, `tinte`, `desenfoque`}, `sale` {`en`, `dur`, `vuelve`}, `falla`, `g0` |
| escena `fr_corte` | `a` y `de` (tomas: `src`, `in`, `vel`, `mate`, `c`, `c_v`, `zoom`, `zoom_v`, `sigue_v`, `expo`, `cont`, `calor`, `sat`, `dorar`, `fondo`, `cielo`), `sujeto` (cuadro en que entra la figura), `todo` (cuadro a pantalla completa), `marco` / `marco_v`, `piezas` [{`en`, `fin`, `caja`, `caja_v`, `n`, `n_v`, `eje`, `cada`, `orden`, `hueco`, `cierra`, `escala`}] |
| escena `vc_cinta` | `placa` {`src` PNG con transparencia, `vidrio`}, `camara` {`x`, `y`, `alto`, `giro`}, `fondo` {`src`, `c`, `c_v`, `zoom`, `zoom_v`, `luz`, `sat`, `tono`, `giro`, `latigo`}, `pantalla` {…, `modo` `video`·`azul`·`negro`·`noche`, `menu`, `resta`, `sin_datos`}, `golpes` [[de, a, fuerza]], `negativo`, `bloques`, `parte`, `aplasta`, `quema`, `titulo`, `bateria`, `ventanas`, `aviso` |
| escena `fr_franjas` | `modo` (`abre`, `tiras`, `sujeto`, `ventana`, `suelta`), `a` y `de` (tomas: `src`, `in`, `mate`, `expo`, `c`, `c_v`, `zoom`, `zoom_v`), `eje`, `n`, `cada`, `cierra`, `marcos` [{`en`, `fin`, `caja`, `zoom`, `foco`}], `apaga` {`en`, `queda`, `sube_v`} |
## Osciloscopio con mensaje (`os_osciloscopio`)
Armado en `examples/osciloscopio/build_edl.py`.

| Pieza | Claves |
|---|---|
| escena `os_escena` | `foto`, `pantallas` [{`x`, `y`, `w`, `h` en pixeles de la foto, `forma` rect·redonda, `figuras`?}], `mira`, `encuadre` / `encuadre_v` {`de` [x, y, alto de pantalla], `a`}, `figuras` [{`f` (cuadro del video), `tipo` punto·onda·lissajous·texto·trazo, `cambio`, `dibuja`, `t`, `trazos`}], `desde`, `focos`, `revelado`, `persistencia`, `color_haz` |
| escena `os_rack` | `src` (toma con cámara fija), `panel` y `vidrio` (4 esquinas ↖ ↗ ↘ ↙ en pixeles de la toma), `aparatos` [{`in`, `x`, `y`, `esc`, `cola`, `memoria`, `luz`, `techo`, `mesa`}], `figuras` [{`f`, `tipo` punto·trazo·texto·xy, `vel` (vueltas/s), `luz`, `deforma`, `mosaico`, `baila`, `cambio`}], `cuarto`, `encuadre` / `encuadre_v`, `deriva`, `mano`, `desenfoques`, `leds`, `cables`, `letrero`, `res` |

## Frase en tubo CRT (`tc_frase_tubo`)
Armado en `examples/frase_tubo/build_edl.py`.

| Pieza | Claves |
|---|---|
| escena `tc_tubo` | `frases` [{`f`, `fin`, `t` (renglones de [palabra, cuadro]; «+» pega a la anterior), `ancho` / `ancho_v` / `ancho_h` (del bloque, fracción del cuadro), `alto_h`, `tam` (reparto por renglón o `ajusta`), `pesos` (`n` negra, `f` fina), `brinco` [[escala, dx, dy, fina, tracking]], `y`, `golpes`, `rebanadas`, `ensancha`, `fino`}], `gags` [{`tipo` anzuelo·sol, `f`, `n`, `palabra`, `src`, `espera`}], `fondos` [{`f`, `n`, `src`, `in`, `luz`, `gamma`, `zoom`, `foco`, `foco_v`, `entra`}], `estatica` [[cuadro, duración]], `parpadeos`, `apaga`, `tubo_h` / `tubo_v`, `separacion`, `desde` |
| escena `fo_monitor` | monitor de fósforo ámbar a puro código (skill `monitor-fosforo-ambar`): `figuras` [{`src`, `f`, `fin`, `modo` lleno·trama·contorno·lineas, `x`, `y`, `alto`, `giro`, `mov` [[cuadro, x, y, alto, giro]], `suave`, `entra` sube·chispas·estira, `n_entra`, `sale` baja·chispas, `n_sale`, `poses`, `cada`, `invertir`, `v` {valores en vertical}}], `textos` [{`t`, `f`, `fin`, `tam` g·c, `x`, `y`, `alinea` i·c·d, `cpc`, `sep`, `interlinea`, `sale` disuelve, `v`}], `adornos` [{`tipo` anillos·arcos·haz·mira, `f`, `fin`, `x`, `y`, `r`, `mov`}], `destellos` [[cuadro, duración, cola]], `fallas` [[cuadro, duración]], `apaga`, `n_apaga`, `apaga_en`, `paleta` ambar·verde·blanco, `fantasma`, `parpadeo`, `filas`, `tubo_h`, `tubo_v`. Posiciones de 0 a 1 dentro de la pantalla; todo se compone en una rejilla de celdas |
| escena `fo_cine` | video en barras de fósforo a cuadro completo (skill `video-en-barras-de-fosforo`): `tarjetas` [{`f`, `fin`, `entra` enciende·barrido·rueda·corte, `n_entra`, `figura` {`src`, `mate`, `in`, `x`, `y`, `alto`, `deriva`, `gamma`, `nitidez`, `niveles`, `recorte`, `ovalo`}, `palabras` [{`t`, `x`, `y`, `alto`, `alinea`, `f`, `n_entra`}], `rotulos` [{`t`, `x`, `y`, `f`, `cpc`, `escala`}]}], `camaras` [{`f`, `de` {`dist`, `giro`, `altura`, `mx`, `my`, `apertura`, `foco`, `fx`, `fy`, `focal`, `ladeo`}, `a` {…}, `suave`}], `quema`, `n_quema`, `paleta`; `v` en figura, palabra y rótulo para vertical. La pantalla llena el cuadro siempre: si una toma dejaría ver la orilla, se acerca y se endereza sola |
## Texto hecho de código (`co_texto_codigo`)
Armado en `examples/texto_codigo/build_edl.py`; la tabla completa está en `skills/texto-hecho-de-codigo/SKILL.md`. Usa el atlas y la lluvia de `ea_analogico`.

| Pieza | Claves |
|---|---|
| gfx `co_lluvia` · `co_viva` | `texto`, `color`, `solido`, `modo`; `cuaja`, `dur_cuaja`, `sale` · `entra`, `dur_entra` |
| gfx `co_descifra` | `texto` + `tiempos` o `voz` {`archivo`, `de`, `a`}, `clave`, `cuerpo`, `alinea` |
| gfx `co_vuelve` | `pasos` [{`texto`, `en`, …}], `dur_cambio`, `signos`, `caos` |
| gfx `co_consola` | `lineas` [[`$`·`>`·`!`, texto, cuadro]], `remate` {`texto`, `en`, `dur`} |
| post `co_persona` | `modo` dentro·delante·detras, `mate`, `resuelve`, `texto`, `en`, `funde` |
| tin `co_cortina` | `forma` lluvia·centro·ruido·palabra, `color` (o `toma`) |

`"capas": true` en `tin`: una transición de plugin recibe los dos planos ya con sus gráficos y efectos (en `co_cortina` viene puesto).
## Palabra que cicla tipografías (`ci_ciclo_neon`)
Armado en `examples/ciclo_neon/build_edl.py`; la tabla completa está en `skills/palabra-ciclo-tipografias-neon/SKILL.md`. Usa el resplandor de `co_texto_codigo`.

| Pieza | Claves |
|---|---|
| gfx `ci_ciclo` | `palabras` [[palabra, cuadro]] (o `texto` + `tiempos`, o `voz`), `fuentes`, `cada`, `dura`, `queda`, `pixela`, `guiones`, `negativo`, `remate`, `acumula`, `rueda`, `por_letra`, `rotulo`, `velo`, `reticula` |
| post `ci_negativo` | `en` [cuadros], `dur` |
| raíz del EDL `negativos` | 0 a 3: cuántos negativos por segundo se permiten en todo el video (3 si no se pone) |
## Rotoscopia con garabato (`gb_garabato`) y pila de fotos (`pf_pila`)
Armadas en `examples/rotoscopia_garabato/build_edl.py` y `examples/pila_fotos/build_edl.py`.

| Pieza | Claves |
|---|---|
| escena `gb_toma` | `src`, `in`, `cada` (cuadros por dibujo), `copia` (`cian` · `magenta` · `noche` · `quemada`), `cx`, `cx_v`, `cy`, `zoom`, `papel`, `trazos` [{`t`: `contorno` · `zigzag` · `eco` · `velocidad` · `ojos` · `rayos` · `puntos` · `alas` · `nudo` · `marco` · `palabra`, `desde`, `hasta`, `color`, `grosor`, `alfa`, `punta`, `atras`}], `recuadros`, `recuadros_v` |
| escena `gb_mundos` | `mundos` {nombre: {`src`, `in`, `vel`, `foco`, `zoom`, `tinta`, `niveles`, `barrido`, `fondo` (`papel` · `rayos` · toma), `disco`, `figuras`, `fotos`, `placa`, `dibujos` [{`t`: `rayones` · `rafagas` · `boca` · `manos` · `halo` · `ondas` · `corona` · `llamas` · `confeti` · `estallido` · `cable` · `cerco` · `aro` · `marco_mano` · `tacha`, `solo`, `de`}]}}, `orden` (nombres separados por espacio, uno por dibujo), `cada`; `_v` para la versión vertical |
| escena `pf_pila` | `items` [{`src`, `in`, `x`, `y`, `w`, `ar`, `cx`, `cy`, `zoom`, `giro`, `revela`, `piso`}] (el primero es el que se queda), `empieza`, `cada`, `quieto`, `retiro` (`inverso` · `como_llegaron`), `salida`, `caida`, `sombra` {`alfa`, `dy`, `suave`}, `acerca`, `acerca_dur`, `fundido` |
| escena `pf_pila` | `items` [{`src` o `papel`, `in`, `x`, `y`, `w`, `ar`, `cx`, `cy`, `zoom`, `giro`, `trata` {`tipo` `fotocopia`·`umbral`·`trama`·`tinta`·`color`, `tinta`, `medio`, `papel`, `corte`, `negativo`, `corrida`}, `formas`, `letras`}], `queda` (−1 = la última), `centro`, `empieza`, `cada`, `quieto`, `retiro` (`cerco` · `inverso` · `como_llegaron` · lista), `salida`, `caida`, `sombra`, `acerca`, `gira`, `fundido` |


## Retratos de personaje (`pj_personajes`)

Trece escenas para retratos narrados. Todas piden `"clean": true` para que papel y negro salgan planos, y aceptan `piel` (`noche`, `papel`, `hielo`, `sol`) o `fondo`, `tinta` y `acento`. Guía: skill `retrato-de-personaje`; revisión de lectura: `python3 kit/retrato.py edl.json`.

| Dónde | Claves |
|---|---|
| escena `pj_marco` | `src` o `srcs` + `cambia`, `lados` [{`lado`, `t`, `en`, `acento`, `barre`}], `remate` {`t`, `en`}, `proporcion`, `lado`, `x`, `y` |
| escena `pj_escalera` | `items` [{`src`, `t`, `en`, `t_en`, `voz` (`fuerte` · `suave` · `acento`), `lado`, `escala`}], `borde` |
| escena `pj_franjas` | `items` [{`src`, `t`, `en`, `cada`, `acento`}], `ocupa`, `alto`, `apaga` |
| escena `pj_casillas` | `titulo`, `items` ×4 [{`src`, `antes`, `t`, `en`, `acento`}], `barre` |
| escena `pj_muro` | `palabra`, `ventanas` [{`src`, `en`, `x`, `y`, `w`}], `alterna`, `pie` |
| escena `pj_corrido` | `filas` [{`t`, `en`, `acento`, `src`, `x`, `v_en`}], `vel` |
| escena `pj_cargos` | `src` o `srcs` (la foto cambia mientras rueda), `rotulo`, `lista`, `marca`, `alto`, `reposo` |
| escena `pj_titular` | `planos` [{`src`, `in`, `foco`, `zoom`, `dur`, `vira`, `luz`, `mascara`}] que cambian solos, `texto` con marcas, `tiempos` o `cada`, `plantilla` (`abajo` · `arriba` · `centro` · `detras` · `banda` · `bandabaja` · `ventana` · `ventanabaja` · `lomo` · `estirado`), `vira` (`umbral` · `umbralrojo` · `duo` · `noche` · `tubo` o un look del motor), `entra` (`barrido` · `foco` · `sube` · `parpadeo`), `cam` por plano (`entra` · `sale` · `izq` · `der` · `sube` · `quieta`), `brillo`, `sombra`, `luz`, `vela`, `degrade`, `escalon`, `giro`, `borde`, `caja`, `caja_toma`, `lomo` {`t`, `en`}, `relleno`, `obra` |
| escena `pj_mosaico` | `planos`, `texto` con marcas en la franja, `reticula` [columnas, filas], `franja`, `llena`, `vira` |
| escena `pj_pila` | `fotos` [{`src`, `en`}], `texto` con marcas, `tinte`, `ancho`, `giro`, `vira` |
| escena `pj_cargos` | además: `vivo` true (la toma va grande y cambia con cada renglón; el renglón que toca crece y los demás se apagan), `tiempos` [cuadro de cada renglón] |
| escena `pj_casillas` | además: `entran` true (las casillas suben una por una), `deriva` true (empuje lento de todo el cuadro) |
| escena `pj_rafaga` | `palabras` [{`t`, `en`, `acento`}] (una enorme por golpe, cada una con otra toma), `planos`, `luz`, `y`, `alto`, `alarga`, `brillo` |
| escena `pj_firma` | `src`, `silencio`, `frase`, `tiempos`, `apilada`, `y` (sin raya debajo) |
| escena `pj_posdata` | `ah`, `teclea`, `cambio`, `red`, `cuenta`, `enlace`, `promesa`, `miniaturas` |

**Marcas del `texto`** (en `pj_titular`, `pj_mosaico` y `pj_pila`). `/` baja de renglón; cada palabra entra en su cuadro de `tiempos`.

| Marca | Cómo sale | Marca | Cómo sale |
|---|---|---|---|
| `*palabra*` | letra fuerte del personaje, llena el ancho | `_palabra_` | en color de acento (se combina: `_*palabra*_`) |
| `~palabra~` | tiza, se escribe sola | `^palabra^` | detrás de la figura; el plano necesita `mascara` |
| `#palabra#` | gótica | `-palabra-` | se apaga a gris (lo que se desmiente); nunca se tacha |
| `[palabra]` | solo contorno | | |
| `{palabra}` | rellena con una toma | `%palabra%` | cambia de claro a oscuro según lo que tiene detrás |
| `+palabra+` | chica y firme | `` `palabra` `` | máquina |

**Prohibido marcar con rayas** (ver `docs/REGLAS-VISUALES.md`): no hay subrayado ni tachado, y `python3 kit/sin_rayas.py` lo revisa.

Si la figura taparía más de un tercio de una palabra con `^`, la palabra pasa al frente sola, porque detrás no se leería.
