# EDL de proedit

Un EDL es un JSON con esta forma. Los tiempos van en **cuadros** (24 por segundo salvo que se cambie `fps`).

```json
{ "w": 1920, "h": 1080, "fps": 24,
  "finish": { "vignette": 0.5, "grain": 0.035, "bloom": 0.25, "soft": 0.5, "ca": 0.0022, "cap": 0.84, "scanlines": 0 },
  "caption_style": { "size": 0.064, "weight": "SemiBold", "color": "#ecf5fa", "tracking": -0.03, "x": 0.5, "y": 0.505 },
  "shots": [ ... ], "captions": [ ... ], "gfx": [ ... ] }
```

En vertical (`"w":1080,"h":1920`) usa `caption_style.size` 0.036 y títulos a la mitad de tamaño: los tamaños son fracción del alto.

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
| `split` | Lista de sub-planos para pantalla partida; `gap`. |
| `burst` + `tags` | Un clip por cuadro; etiqueta mono centrada por clip. `burst_hold`. |
| `wall` | Muro de tarjetas con retroceso: `{srcs,n,frames,s:[1,0.22]}`. |
| `window` | Ventana sobre negro: `{ar:1.333,h:0.84,feather,grid:[4,3]}`. |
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

## Escenas de plugin (`scripts/kit/fx/*.py`)

Cada archivo de `scripts/kit/fx/` (los que empiezan con `_` no se cargan) puede registrar:

| Registro | Firma | Cómo se usa en el EDL |
|---|---|---|
| `SHOTS` | `fn(R, s, i, k) -> cuadro BGR` | plano `{"scene": "nombre", "dur": N, ...}`; sobre él aplican `look`, `cam`, `fx` (`dof`, `gain`, `blowout`, `matte`, `inv_head`, `inv_tail`, `invert`), `cards`, `gfx`, `post`, `accent`, `tin`, `tout` |
| `GFX` | `fn(frame, g, lf, W, H, seed, R)` | `{"type": "nombre", ...}` en `gfx` del plano o global |
| `TRANS` | `fn(A, B, i, n, p, seed) -> cuadro` | `"tin": {"type": "nombre", "frames": n}` |
| `POST` | `fn(frame, p, i, s, R) -> cuadro` | `"post": [{"type": "nombre", "start": 0, "dur": 4, "pre": false}]`; `pre: true` corre antes de los gráficos |

El cargador inyecta `PE` (este módulo) con los helpers: `grade`, `text_rgba`, `blit`, `zoom_blur`, `rot_blur`, `dir_blur`, `tilt_dof`, `quad`, `warp`, `EASE`, `font`, `hex2bgr`…
En el plano de una escena no uses claves llamadas `hold` ni `step` para tus parámetros. Plantilla: `scripts/kit/fx/_ejemplo.py`.
Catálogo de escenas existentes: `references/catalogo-escenas.md`.

## Opciones añadidas tras la prueba de paridad

| Opción | Dónde | Qué hace |
|---|---|---|
| `"weight": "Inter-Medium"` | `caption_style`, `title` | Inter (OFL, `scripts/kit/fonts/Inter-var.ttf`), la más cercana al subtítulo del original. También acepta la ruta a cualquier `.ttf`. Subtítulo del original: `{"size": 0.064, "weight": "Inter-Medium", "color": "#ffffff", "tracking": -0.02, "shadow": 0}` |
| `finish.contrast`, `finish.pivot`, `finish.saturation` | `finish` | Contraste alrededor del gris medio y saturación. HyperFrames midió que faltaban: usa `contrast` 1.2, `saturation` 1.12 como punto de partida |
| `"finish": {...}` en un plano | plano | Acabado propio de ese plano (al unir tramos con acabados distintos) |
| `"over_finish": true` | gráfico | Se dibuja después del acabado: llega a blanco puro (títulos grandes, logotipos) |
| `"accent": ["invert_pure"]` | plano | Negativo puro 255 − x (el `invert` normal es levantado ×0.85 + 40) |
| `{"f": N, "clear": true, "fade_out": 6}` | `captions` | La frase se desvanece en 6 cuadros en lugar de cortarse |
| `tin.slide` + `window` | plano | Ahora se desliza la ventana completa, no la imagen dentro de ella |
| `"skip": N` | plano | Salta los primeros N cuadros del plano (al empalmar tramos que comparten un cuadro) |
| `PROEDIT_MEDIA` | variable de entorno | Carpeta del material en tu máquina; reescribe las rutas `/home/claude/demo/src/...` de los ejemplos |
