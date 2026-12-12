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
