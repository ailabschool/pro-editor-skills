# Parámetros del proyecto JSON (`plantillas/montaje.py`)

Orden de prioridad: valores base → preset → tu JSON (lo tuyo gana). Las rutas relativas se resuelven desde la carpeta del JSON.

## General

| Clave | Por defecto | Qué hace |
|---|---|---|
| `preset` | `film_your_life` | `film_your_life`, `recap_meses`, `dia_timestamps`, `hopecore_cine`, `notas_celular` |
| `medios` | `"material/"` | carpeta (recursiva) o lista `[{"ruta","texto","periodo","inicio","pulsos","foco","acercar","alto_pct","h":{},"v":{}}]` |
| `orden` | `nombre` | `nombre` (orden natural), `fecha` (EXIF/fecha del archivo), `aleatorio` (con `semilla`), `lista` |
| `musica` | — | cualquier formato que lea ffmpeg (mp3, m4a, wav) |
| `musica_inicio` | 0 | segundo de la canción donde empieza el reel |
| `alinear_inicio` | `compas` | `compas` (siguiente 1), `golpe` (siguiente golpe), `no` |
| `bpm` | null | fuerza el tempo si el detector duda |
| `duracion` | null | máximo en segundos (si no, lo que alcancen los medios o la canción) |
| `salida` | `salida.mp4` | también escribe `<salida>_plan.json` |
| `ancho`, `alto`, `fps` | 1080, 1920, 30 | |
| `fondo` | `[0,0,0]` | color de fondo RGB |

## `area`
- `{"tipo":"completa"}` 9:16 a sangre (recorta al centro).
- `{"tipo":"banda","aspect":1.333,"y":0.5}` banda horizontal sobre el fondo (4:3 = 1.333, 16:9 = 1.778, 2.35:1).
- `{"tipo":"tarjeta","ancho_pct":0.72}` tarjeta central (recap).
- `{"tipo":"mosaico","aspect":1.333}` collage que crece (notas).

## `ritmo`
| Clave | Por defecto | Qué hace |
|---|---|---|
| `pulso_min_s`, `pulso_max_s` | 0.28, 0.75 | rango del pulso efectivo (duplica o subdivide golpes) |
| `patron` | `[1,1,2,1,1,1,2]` | duraciones en pulsos, cíclicas |
| `arranque_pulsos` | `[]` | duraciones forzadas de los primeros planos |
| `energia` | true | golpe fuerte −1 pulso, golpe flojo +1 pulso |
| `min_plano_s`, `max_plano_s` | 0.25, 3.5 | límites en segundos |
| `adelanto_cuadros` | 0 | corta N cuadros antes del golpe |
| `lectura_s_por_caracter` | 0.055 | tiempo mínimo de un texto nuevo = 0.6 + n × esto |

## `movimiento`, `transiciones`, `look`
- `movimiento.zoom` `[1.0,1.06]` (Ken Burns en fotos), `movimiento.paneo` 0.03.
- `transiciones.golpe_zoom` 0–0.06 (escala extra al cortar en golpe fuerte), `flash_en_compas` true/false (destello blanco de 2 cuadros en cada 1).
- `look.grano` 0–0.12, `vineta` 0–0.5, `calidez` −0.1–0.1, `contraste` 0.9–1.15, `saturacion` 0–1.2, `negros` 0–20 (de 255), `halo` 0–0.3, `temblor_px` 0–1.5.

## Textos
- `textos`: capas fijas `{"texto","fuente","alto_pct","x","y","color","sombra","caja","t0","t1","relativo_area","ocultar_en_chat","ocultar_en_cierre"}`.
  Fuentes: `sans`, `sans_bold`, `sans_light` (Inter), `serif`, `serif_italica` (Crimson Text), `mono` (Anonymous Pro), `mano` (Caveat), o una ruta a .ttf/.otf.
  `caja`: `{"color":[255,255,255],"radio":0.25,"opacidad":1}`.
- `texto_por_medio.estilo`: `maquina` (etiqueta tecleada; `cps`, `y`, `alto_pct`), `hora` (blanca abajo a la izquierda; `x_h`, `y_h`, `x_v`, `y_v`, `sombra_suave`), `subtitulo` (trozos con `|`; `color`, `y`, `y_en_area`, `fuente`), `grande` (centrado, sans light), `null`.
- `tablero` (recap): `titulo` [2 líneas], `anio`, `periodos` [...], `alto_pct`.
- `chat` (notas): `lineas` [{"de":"yo|app","texto"}], `pulsos_por_linea`, `cps`, `alto_pct`, `salto`.
- `espejo_desde` (notas): fracción del montaje en que el mosaico pasa a caleidoscopio.

## `cierre`
`{"tipo":"foto_grupal|tablero","medio":"ruta","inicio":0,"pulsos":6,"zoom":[1.0,1.07],"texto":"...","fuente":"serif_italica","alto_pct":2.6,"y":0.2,"pregunta":"...","pregunta_y":0.83,"pregunta_alto_pct":2.1,"fundido_negro_s":0}`

## `voz` y `mezcla`
- `voz`: `{"ruta":"voz.wav","estilo":"normal|nota_celular","inicio":0.0}` (ducking automático por sidechain).
- `mezcla`: `{"lufs":-14,"tp":-1.0,"fade_out_s":0.8,"musica_db":0}`.

## Banderas de línea de comandos
`--solo-plan`, `--hoja hoja.jpg`, `--previa` (540×960), `--salida a.mp4`, `--crf 17`, `--conservar-mudo`, `--solo-mezcla`.
