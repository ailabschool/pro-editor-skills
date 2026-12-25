# Esquema del proyecto JSON (`ensayo.py`)

Posiciones en fracciones del escenario; tamaños de letra (`tam`, `tam_texto`, `clave.tam`) en fracción del **lado corto** del escenario, así el mismo JSON sirve en 4:3 y en 9:16. Tiempos en segundos absolutos. Rutas relativas al proyecto; acepta comodines (`material/comida*.jpg`, `material/f[1-4].jpg`).

```jsonc
{
  "lienzo": {"formato": "4:3_en_9:16" | "9:16" | "4:3", "w": 1080, "h": 1920, "fps": 30, "dur": "auto"},
  "words": "words.json",            // words@1: {"words":[{"w","start","end"}]}; sin él, las palabras se reparten parejo
  "adelanto": 0.0,                  // s que el texto se adelanta a la voz (0–0.03)
  "pre_escena": 0.08,               // s que la escena arranca antes de su primera palabra
  "paleta": {"amarillo": "#F5D157"},          // sobrescribe o agrega colores con nombre
  "fuentes": {"mi_fuente": "fonts/X.ttf"},    // alias extra
  "barras": {"arriba": "post 3/10", "abajo": "", "color_texto": "#8A8A8A"},   // sólo 4:3_en_9:16
  "vhs": {"scanlines": 0.16, "periodo": 0.021, "grosor": 0.0032, "deriva": 1.0, "grano": 0.02, "jitter": 0.04},
  "fuente_clave": "base",           // una sola familia para todo el texto
  "look_video": "eq=contrast=1.1:saturation=0.86",   // color de todas las tomas
  "empuje": 0.022,
  "tinta": 1.0,                     // 0–1.3: letra con orilla gastada y motas, como impresa
  "escala_texto": {"h": 1.17, "v": 1.05},   // tamaño general de la letra por formato
  "escenas": [ { ...escena... } ]
}
```

## Escena

| Clave | Valores |
|---|---|
| `layout` | `diagonal`, `centrado`, `papel`, `escalonado`, `media`, `tarjeta`, `circulo`, `columna`, `sticker`, `estampilla`, `vhs_pop`, `revelacion`, `lamina`, `voz_vertical`, `pleno`, `final` |
| `inicio`, `fin` | opcionales: si faltan se calculan con `words.json` (inicio = primera palabra − `pre_escena`; fin = inicio de la siguiente) |
| `sin_voz`, `dur`, `cola` | escena sin palabras de la voz (tarjeta final): dura `dur` y arranca `cola` s (0.7) después de la última palabra |
| `texto` | ` / ` = renglón, ` \| ` = grupo 2, `*clave*`, `_acento_`, `{g}` / `{gi}` / `{s}` / `{c}` = estilo de palabra |
| `fondo` | `{"tipo":"color","color":"negro"}` · `{"tipo":"papel","color":"crema","fuerza":9,"semilla":1}` · `{"tipo":"imagen","src":"…","intervalo":1.0,"zoom":1.06,"foco":[x,y],"filtro":{…}}` |
| `imagenes`, `intervalo`, `foco`, `filtro` | imagen o lista/comodín del inserto; cambia cada `intervalo` s (estrobo/ráfaga) |
| `entrada`, `dur_entrada` | `corte`, `iris`, `barrido` (`color_barrido`), `destello`, `fundido`, `negro` |
| `tam_texto`, `color_texto` | tamaño y color del texto base de la escena |
| `clave` | `{"tam":0.16,"color":"amarillo","fuente":"clave","mayus":true,"ciclo":{"variantes":["clave","serif_it","gotica"],"paso":0.27,"vueltas":1,"parar_en":-1}}` |
| `ovalo`, `corchetes`, `chispa` | adornos de la clave |
| `desde`, `foco_de`, `acercar`, `look` | si el inserto o el fondo es un clip: segundo inicial, encuadre por clip, recorte y filtro de color de ffmpeg |
| `borrar` | `{"clip": [x, y, ancho, alto]}` en píxeles del clip: tapa un logotipo o una marca |
| `h`, `v` | claves que solo valen en horizontal o en vertical |
| `empuje` | crecimiento lento de la tarjeta (0.022 por segundo) |
| `sin_vhs` | quita scanlines y grano en esa escena |

`filtro`: `{"bn":true, "contraste":1.2, "posterizar":3, "duotono":["#06123A","#3A6BFF"], "tinte":"#7A1E2C", "tinte_fuerza":0.6}`.

## Parámetros por layout

- `diagonal`: `reglas` (true).
- `centrado`: `parentesis`.
- `papel`: usa `fondo.tipo: papel`; conector rojo automático entre grupos.
- `escalonado`: `paso_escalon` (0.06), `interlineado` (0.12), `y` (0.44).
- `media`: `panel` (color del panel inclinado), `ancho_imagen` (0.42) / `alto_imagen` (0.48 en vertical), `contener` + `color_bloque` para producto recortado.
- `tarjeta`: `giro` (−6), `respaldo` (amarillo).
- `circulo`: `lado` (`izq`/`der`), `reglas`.
- `columna`: `velocidad` (0.12 del alto por s); `imagenes` = íconos.
- `sticker`: `giro`, `color_estallido`.
- `estampilla`: `lado` (`der`/`izq`), `color_borde`, `circulo_conector` (imagen del círculo con línea al texto).
- `vhs_pop`: `imagen_pop` (se posteriza y rota paleta cada `intervalo_pop` 0.12 s), `imagenes` (círculo que estroba).
- `revelacion`: `contener`, `color_imagen`, `color_bloque`.
- `lamina`: `etiqueta`, `color_etiqueta`, `titulo` (script).
- `voz_vertical`: `fondo` de imagen con `intervalo` ~1.0, `y_sub` (0.80), `fuente_sub` (`mono`), `color_clave`, `vineta` (0.5).
- `final`: `logo` (PNG o texto), `eslogan`, `ancho_logo` (0.42), `fundido` (0.4).

## Salidas

- `-o x.mp4`: video mudo (H.264 crf 18) para `mezcla.py`.
- `--cuadro T -o x.png`: un cuadro; `--escala 0.5` para previas.
- `--hoja hoja.jpg`: un cuadro por escena, con todo el texto ya puesto.
- `--borrador`: marcadores donde falte material (solo para maquetar).
- `--marcas marcas.json`: `{"dur", "escenas":[{inicio, fin, layout, entrada}], "claves":[t], "palabras":[t]}` para `sonido.py`.
- `--desde/--hasta`: renderiza un tramo.
