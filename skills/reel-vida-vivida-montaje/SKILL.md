---
name: reel-vida-vivida-montaje
description: Úsala para editar un montaje vertical u horizontal de vida vivida (recap, vlog, film your life, día con horas, hopecore, notas del celular) con fotos y clips propios cortados al golpe de cualquier canción. Necesita Python (OpenCV, NumPy, Pillow) y ffmpeg; trae sus fuentes y plantilla de ejemplo.
---

# Montaje «vida vivida» al ritmo de la canción

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Fuentes**: vienen dentro de la skill (`assets/fonts/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **El material del ejemplo se baja con un comando**: `python3 scripts/material.py plantillas/ejemplos`. Son 21 tomas de Mixkit; su licencia deja usarlas dentro de un video, también comercial, pero no repartirlas sueltas, por eso no vienen aquí. El script las corta igual que el original y comprueba tamaño, duración e imagen (`--ver` solo revisa). Si falta una, `montaje.py` se detiene y dice cómo traerla. La pista de ritmo del ejemplo se genera sola.

Convierte una carpeta de fotos y clips del usuario + cualquier canción en un reel 9:16 cuyos cortes caen en los golpes de la pista. Detecta el tempo y los golpes, arma una EDL (plan de planos) sobre esa rejilla, aplica un preset de look y de texto y entrega el MP4 mezclado a −14 LUFS.

Referencias analizadas: `references/motivacionales/F5-vida-vivida/` (F5-01 a F5-15; cada carpeta trae `edl.json`, `techniques.json` y `diagnostico.md`). Resumen y mediciones en `referencias/analisis-referencias.md`.

## Ejemplos visuales

<p><img src="ejemplos/prueba.webp" width="200" alt="día con horas"> <img src="ejemplos/preset_dia.webp" width="200" alt="filma tu vida"> <img src="ejemplos/preset_hope.webp" width="200" alt="hopecore"> <img src="ejemplos/preset_notas.webp" width="200" alt="notas del celular"> <img src="ejemplos/preset_recap.webp" width="200" alt="recap por meses"></p>

El ejemplo de la skill, tal como sale. Cuadrícula de control: [`cuadricula.jpg`](ejemplos/cuadricula.jpg).

## Cuándo usarla y cuándo no

- **Sí:** recap del año o de un viaje, «un día conmigo», «un outfit para todo el día», montaje UGC de portafolio, «filma tu vida», video de comunidad que cierra con foto grupal, ensayo personal con nota de voz, hopecore con voz y subtítulos.
- **Sí:** cuando el usuario trae su propio material y una canción y quiere que «corte al ritmo».
- **No:** comercial deportivo de tensión con cortes de 2–4 cuadros y efectos de sonido (familia F8), animación, texto como imagen principal (F2), un solo plano con frase (F1). Tampoco para material de terceros con derechos (clips de películas, música que no se puede usar en la plataforma).

## El ejemplo: «El mejor día del año» (21 tomas, 120 bpm)

Un solo día, el mismo grupo, la misma casa: de la ventana de la mañana a la fogata. Nadie mira a cámara y nadie posa.

| Segundos | Letra | Tomas |
|---|---|---|
| 0–1.5 | el mejor día del año | grupo |
| 1.5–3 | no lo publicó nadie. | terraza |
| 3–5.5 | 8:12 · nadie puso alarma | ventana, espejo |
| 5.5–8.5 | 10:05 · ganó el perro | pasos, perro, miran |
| 8.5–11 | 12:40 · un balón, cero reglas | balon, mano |
| 11–14 | 2:30 · brindamos por nada | brindis, copa, platica |
| 14–16.5 | 5:50 · una vuelta sin rumbo | sol, reflejo |
| 16.5–19.5 | 8:20 · alguien prendió el fuego | lena, manos, chispa |
| 19.5–23 | 11:47 · nadie se quería ir | taza, bombon, humo |
| 23–final | todos se acuerdan. | fuego, con fundido a negro |

**Por qué se sostiene:** abre con una contradicción («el mejor día del año / no lo publicó nadie») y cierra contestándola. Las horas dicen algo que la imagen no dice («nadie puso alarma», no «desayuno»). La luz cuenta el paso del tiempo: blanca, verde, contraluz, fuego.

**Cómo juntar un día así con lo tuyo:** 12 a 21 clips de 2 a 4 s, de las mismas personas y con la misma ropa por bloque; una acción por clip; al menos uno de espaldas, uno de manos y uno abierto; y luz que cambie.

## Lo que enseñan las referencias (medido, no supuesto)

1. **Hay dos ritmos distintos y conviene elegir uno a propósito.**
   - **Rejilla («film your life», F5-09):** 42 planos en 18 s, mediana 0.33 s; las duraciones son múltiplos de un pulso de ~0.3 s (corchea de una canción de ~100 bpm). El pulso de cortes es estadísticamente real (R = 0.63 contra 0.47 al azar). Aquí cada corte cae en golpe o medio golpe.
   - **Sensación (UGC, vlog, recap: F5-01, 02, 03, 04, 05):** planos de 0.3–1.5 s que siguen el pico de acción del clip (chorro, salpicadura, paso) o la lectura del texto. Medido contra los golpes, no se distinguen del azar. Se siente «a ritmo» porque la densidad de cortes sigue la energía de la canción, no porque cada corte esté en el bombo.
   - Esta skill corta **siempre en la rejilla** (golpe, medio golpe o múltiplos) pero varía la duración por energía y por lectura, que es lo que da la sensación orgánica sin perder sincronía.
2. **Planos lentos, golpe exacto:** cuando los planos duran 3–4 golpes (F5-07, 95 bpm) los cortes sí se alinean a la negra (R = 0.85). Con planos largos, un corte fuera de golpe se nota mucho más.
3. **El texto manda la duración.** En «día con horas» (F5-03) la etiqueta se teclea a ~30 caracteres/s y se queda mientras dure la actividad; debajo se cortan 2–5 clips. Nunca se corta antes de que se pueda leer.
4. **Cierre con comunidad o con pregunta.** La foto grupal abre y cierra (F5-05, sujetalibros); la pregunta al público vuelve en el último cuadro o en el pie de foto (F5-14, F5-02).
5. **El formato es parte del mensaje:** banda 4:3 o 2.35:1 sobre negro = «película» (F5-08, F5-09); tablero blanco con casillas = «calendario» (F5-02); chat en mono sobre negro = «celular» (F5-11).

## Flujo rápido

```bash
cd plantillas
python3 ../scripts/material.py ejemplos            # trae las tomas del ejemplo y las comprueba
python3 montaje.py ejemplos/dia_timestamps.json --hoja hoja.jpg   # un cuadro por plano, para revisar encuadres
python3 montaje.py ejemplos/dia_timestamps.json --formato 16:9    # el ejemplo completo

cp ejemplos/dia_timestamps.json mi_reel.json      # edita medios, musica, textos
python3 montaje.py mi_reel.json --solo-plan        # revisa mi_reel_plan.json (EDL con tiempos y cuadros)
python3 montaje.py mi_reel.json --previa           # 540x960 para revisar ritmo y textos (agrega --formato 16:9 para horizontal)
python3 montaje.py mi_reel.json                    # 1080x1920 final, mezclado y sin metadatos
python3 ../scripts/qa.py salida.mp4 --plan salida_plan.json --hoja cuadricula.jpg
```

Dependencias: Python 3, numpy, OpenCV (`cv2`), Pillow, ffmpeg/ffprobe. **No necesita librosa** (en esta máquina `librosa.beat.beat_track` se cae por numba; `scripts/beats.py` hace lo mismo en numpy puro y está calibrado a ±10 ms).

Material del usuario: una carpeta con `.jpg/.png/.webp` y `.mp4/.mov/.webm`. Opcional `medios.json` dentro de la carpeta: `{"IMG_0012.jpg": {"texto": "7:00 am – correr", "periodo": "enero – febrero", "inicio": 1.5}}`. Las subcarpetas cuentan como periodos (recap). Orden: `nombre`, `fecha` (EXIF o fecha del archivo), `aleatorio` o `lista`.

## Cómo se asignan los planos a los golpes

1. `beats.py` calcula la envolvente de ataques (flujo espectral mel), el tempo (autocorrelación con preferencia ~120 bpm), los golpes (programación dinámica de Ellis, refinados al pico con interpolación) y el **1 del compás** (graves fuertes + cambio de acorde). Completa la rejilla hacia el inicio y el final.
2. `alinear_inicio: "compas"` mueve `musica_inicio` al siguiente 1 del compás: el video arranca en el golpe fuerte.
3. **Pulso efectivo:** si el golpe dura menos de `pulso_min_s` se toma cada 2 golpes; si dura más de `pulso_max_s` se subdivide en medios golpes exactos. Así un mismo preset funciona a 70 o a 170 bpm.
4. Cada medio recibe `patron[i]` pulsos (cíclico). Con `energia: true`, un golpe fuerte (percentil 80) quita un pulso y uno flojo (percentil 33) suma uno. `arranque_pulsos` fija los primeros planos (p. ej. `[4,4,4,2]` para un arranque lento de hopecore).
5. Si el medio trae texto nuevo, el plano se alarga **a pulsos enteros** hasta cubrir `0.6 s + 0.055 s × caracteres`. Los clips no se estiran más allá de lo que duran.
6. El cierre entra en un 1 de compás (alarga el último plano hasta 3 pulsos si hace falta) y termina en otro 1.
7. Cada tiempo se convierte a cuadro con `round(t × fps)`. `adelanto_cuadros: 1` corta un cuadro antes del golpe (útil si en pantalla de celular se siente tarde; las referencias lentas cortan incluso ~6 cuadros antes, en la anticipación).

El resultado es `<salida>_plan.json`: tempo, pulso, inicio de la música y, por plano, `inicio`, `fin`, `f0`, `f1`, pulsos, si cae en compás o en golpe fuerte, ruta del medio y texto. Es la EDL editable: puedes corregirla a mano y volver a renderizar.

**Un plano a tu gusto:** cada medio acepta `pulsos` (duración fija en golpes), `inicio`, `foco` `[x, y]` (qué queda en cuadro al recortar), `acercar`, `alto_pct` y `h`/`v` con lo que cambia por formato: `{"ruta": "clips/03.mp4", "pulsos": 2, "texto": "10:05 · ganó el perro", "v": {"foco": [0.52, 0.5]}}`. Los clips se leen en flujo, así que un montaje largo no llena la memoria.

## Presets (estructura segundo a segundo)

Duraciones a 96–120 bpm; con otro tempo se reescalan solas porque todo está en pulsos.

### `film_your_life` (referencias F5-08, F5-09)
- 0–1.2 s: dos planos de 2 pulsos (establecer), rótulo fijo mínimo al centro («filma tu vida.»).
- 1.2 s–final−3 s: patrón `[1,1,1,2,1,1,2,1,1,3]` en pulsos de 0.27–0.62 s (corchea a medio tiempo); golpe de zoom de 4 % en golpes fuertes.
- Cierre: foto grupal 6–8 pulsos con empuje 1.00→1.07 y pregunta en caja blanca en el negro inferior.
- Look: banda 4:3 sobre negro, grano 8.5 %, negros +10, calidez +6 %, halación 18 %, viñeta 35 %, temblor de gate 0.7 px.

### `recap_meses` (F5-02)
- Fondo blanco #FAFAF8, título irónico en dos líneas mono (izquierda/derecha), año al centro, 6 casillas etiquetadas (2×3).
- 1 foto por golpe (0.45–0.75 s), entra grande con escala 0.9→1.0 en 4 cuadros y la etiqueta del periodo en sans light 3 %.
- Al cambiar de periodo, la última foto del anterior se queda en su casilla. Cierre: 4 pulsos con el tablero completo.
- Periodos por subcarpeta, por `periodo` en `medios.json` o por la lista `tablero.periodos` (meses, bimestres, ciudades, capítulos).

### `dia_timestamps` (F5-03, F5-04)
- 0–2.5 s: gancho con número tecleado («Un solo outfit para 10 cosas…»).
- Cada actividad: etiqueta blanca redondeada, texto negro sans 1.45 %, y = 78 %, tecleada a 32 caracteres/s; se mantiene mientras los medios consecutivos tengan el mismo `texto`.
- Dos estilos de letra en `texto_por_medio.estilo`: `maquina` (la caja blanca de arriba) y `hora` (el del ejemplo: blanca, chica, abajo a la izquierda, con una sombra ancha y difusa; 2.6 en horizontal y 3.3 en vertical; 3.4 y 4.1 para abrir y cerrar).
- Planos de 2–4 golpes (el texto alarga). Último bloque: recompensa («tiempo para mí») sobre plano quieto.

### `hopecore_cine` (F5-12, F5-15)
- Banda 16:9. Arranque lento `[4,4,4,2]` pulsos, luego `[2,2,1,1,2,1,1,1]` que acelera hacia el pico.
- Subtítulo amarillo #FFE146 sans 1.9 % centrado en la banda, 1–4 palabras; varios trozos por plano con `|` en el texto.
- Voz en off opcional con ducking; cierre con gesto amplio o foto grupal y frase serif itálica arriba de la banda.

### `notas_celular` (F5-11)
- 0–6 s aprox.: chat en mono sobre negro, una línea cada 2 pulsos, usuario en #EBEBEB y respuesta en #ECD65C, cursor «_» parpadeando a 2.2 Hz.
- Montaje: mosaico 4:3 que agrega una tesela por pulso sobre rejilla 4×4 con jitter; desde el 55 % del montaje se vuelve caleidoscopio (el cuadro sumado con sus reflejos).
- Subtítulos mono amarillos a y = 82 %; grano 11 %, saturación 0.85. Voz con estilo `nota_celular` (paso banda 300–3400 Hz + compresión) para que suene a nota de voz.

### Cierres (cualquier preset)
- `{"tipo":"foto_grupal","medio":"...","pulsos":6-8,"texto":"...","pregunta":"..."}`: foto final con empuje lento; la pregunta entra al 35 % del cierre en caja blanca.
- `{"tipo":"tablero","pulsos":4}`: solo recap.
- `fundido_negro_s`: fundido final (0.3–0.6 s) si la canción no termina en golpe.

## Parámetros principales

| Parámetro | Rango útil | Nota |
|---|---|---|
| Duración | 9–25 s (recap/film), 25–60 s (día, ensayo) | `duracion` es máximo; si faltan medios, termina antes |
| Pulso efectivo | 0.27–0.75 s | `ritmo.pulso_min_s` / `pulso_max_s` |
| Plano | 0.25–3.5 s | `min_plano_s` / `max_plano_s` |
| Texto | 1.4–2 % de la altura (rótulos), 3 % (etiqueta grande) | mínimo legible en celular: 1.4 % (27 px a 1920) |
| Grano | 0.02 (limpio) – 0.11 (nota de celular) | gaussiano por cuadro, 6 texturas en ciclo |
| Bandas | 4:3 (1080×810), 16:9 (1080×608), 2.35:1 (1080×460) | `area.aspect` |

Todas las claves están en `referencias/parametros.md`.

## Guion y texto en pantalla

Antes de editar, escribe el guion con la skill **`guion-reels-motivacionales`** (`02-skills/guion-reels-motivacionales/SKILL.md`): ficha de una línea (para quién), gancho de 0–3 s en tres canales, reenganche y remate ganado. Para este formato:

```
GANCHO (cuadro 0):   <promesa con número o POV de identidad, ≤ 10 palabras>
                      ej. "Un solo outfit para 10 cosas distintas" / "POV: cambiaste de círculo"
HILO:                <qué se repite en todos los planos: outfit, persona, color, casilla, chat>
BLOQUES:             <hora/periodo + actividad, 2–6 palabras cada uno>
GIRO (60–75 %):      <el momento que cambia el tono: infancia, recompensa, foto grupal>
CIERRE:              <pregunta al público ≤ 9 palabras o frase serif ≤ 5 palabras>
PIE DE FOTO:         <repite la pregunta + invitación a etiquetar a alguien>
```

Reglas: primera palabra legible en el cuadro 0; un rótulo fijo no compite con subtítulos; nunca copies letras de canciones ni monólogos de películas en pantalla.

## Receta de sonido

- **Música:** la del usuario. Elige el tramo con `musica_inicio` (el estribillo suele estar entre 30 y 60 s); `alinear_inicio: "compas"` lo ajusta al 1. Si la canción tiene intro sin batería, empieza después o fuerza `bpm`.
- **Voz (opcional):** `voz.ruta`; ducking por sidechain (umbral 0.03, ratio 6, ataque 20 ms, liberación 350 ms) ≈ 6–8 dB bajo la voz. Estilo `nota_celular` para ensayos íntimos. Sin créditos de voz: deja el texto en pantalla y la pista como marcador.
- **Silencios:** no hay; si quieres un respiro, usa un plano de 4 pulsos en la parte floja de la canción (la energía ya lo hace).
- **Mezcla:** fundido de entrada 30 ms, de salida 0.8 s; `loudnorm` en dos pasadas a −14 LUFS integrados, limitador a 192 kHz y comprobación del pico verdadero después del AAC (el AAC sube ~1 dB; el script baja el techo y repite hasta quedar ≤ −1 dBTP).

## Implementación

```
plantillas/montaje.py          motor: medios -> golpes -> plan (EDL) -> render (numpy/OpenCV/PIL -> ffmpeg) -> mezcla
plantillas/ejemplos/*.json     un proyecto por preset
scripts/beats.py               golpes, tempo, compás (numpy puro); CLI: python3 beats.py cancion.mp3 --json golpes.json
scripts/material.py            baja, corta y comprueba el material del ejemplo
scripts/qa.py                  resolución, LUFS/pico, cuadrícula, cortes del MP4 contra los golpes del audio final
scripts/musica_prueba.py       pista de prueba con tempo conocido y verdad de golpes (.golpes.json)
scripts/mezcla.sh              rehace solo audio y entrega con el mudo guardado
assets/fonts/Caveat.ttf        manuscrita (OFL) para textos a mano
```

Editar sin tocar código: todo va en el JSON. Para un estilo nuevo, copia un bloque de `PRESETS` en `montaje.py` (área, ritmo, look, textos) y dale nombre.

Tiempo de render en 2 núcleos sin GPU: ~4–5 s de CPU por segundo de video a 1080×1920 (17.5 s de reel = 78 s de CPU, ~4 min de reloj con la máquina compartida); `--previa` ≈ 4× más rápido.

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/reel-vida-vivida-montaje.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Seis momentos de «El mejor día del año»: arriba en 16:9, abajo en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080×1920. Horizontal 1920×1080: `python3 montaje.py mi_reel.json --formato 16:9` (también `1:1`, `4:5`, `ANCHOxALTO`; combina con `--previa`, que rinde a 960×540), o en el JSON `"formato": "16:9"` o `"ancho": 1920, "alto": 1080`. El plan de cortes no depende del formato.

| Preset | 9:16 | 16:9 |
|---|---|---|
| `dia_timestamps` | clip a cuadro completo, etiqueta en `y` 0.78 | igual, recortado a 16:9 |
| `film_your_life` | banda 4:3 de 1080×810 | 4:3 de 1440×1080 centrado, barras a los lados |
| `hopecore_cine` | banda 16:9 de 1080×608 | llena el cuadro |
| `recap_meses` | tarjeta 777×583, tablero 2 columnas × 3 filas | tarjeta 890×668, tablero 3 × 2 centrado |
| `notas_celular` | chat + mosaico 4:3 de 1080×810 | chat igual, mosaico 1440×1080 centrado |

- **Texto:** `alto_pct` se mide contra el lado corto × 16/9, así la letra es la misma (1.45 % → 28 px; mínimo legible 1.4 %).
- **Material:** en 16:9 las fotos verticales pierden arriba y abajo al cubrir el área; mezcla material horizontal o usa `film_your_life` (4:3).
- **QA:** `qa.py` acepta 1080×1920 y 1920×1080; para una previa usa `--res 960x540`.

En vertical, texto entre 13 % y 76 % del alto (zona libre de Reels/TikTok): la etiqueta en 0.78 y la pregunta del cierre en 0.83 siguen a las referencias; súbelas a ≤ 0.74 si deben leerse con la interfaz encima.

## Lista de verificación final

- [ ] `qa.py` sin fallas: 1080×1920 (o 1920×1080), 30 fps, −14 ±1 LUFS, pico ≤ −1 dBTP.
- [ ] `cortes_en_rejilla_pct` ≥ 90 % y `error_max_ms` ≤ 33 (con `--golpes` si la música tiene tempo conocido).
- [ ] `cortes_no_planeados` vacío; si no, el clip trae empalmes propios: cambia su `inicio` o recórtalo.
- [ ] Primera palabra legible en el cuadro 0; ningún texto dura menos de su tiempo de lectura.
- [ ] Caras y texto dentro de la zona segura (márgenes 6 % laterales, 12 % abajo por la interfaz).
- [ ] El cierre cae en un 1 de compás y la música no se corta en seco.
- [ ] Cuadrícula revisada a ojo (exposición pareja, sin planos negros, texto sobre fondos que lo dejen leer).
- [ ] Sin letras de canción ni clips con derechos en pantalla.

## Errores conocidos y cómo se resolvieron

- **librosa se cae (segfault en numba)** → `beats.py` en numpy puro, calibrado con clics y con `musica_prueba.py` (error medio ~5 ms, máximo 10 ms).
- **El primer golpe se perdía** (la DP empieza tarde) → se completa la rejilla hacia atrás y hacia delante.
- **El 1 del compás caía en la tarola** → se decide con graves + cambio de acorde, no con la energía total.
- **Pico verdadero +1.9 dBTP tras el AAC** → limitador a 192 kHz + bucle que mide el MP4 final.
- **QA marcaba cortes «fuera de golpe»** que eran empalmes dentro de los clips caseros → `qa.py --plan` los separa como `cortes_no_planeados`.
- **Mosaico vacío y espejo que borraba media imagen** → una tesela por pulso sobre rejilla con jitter y caleidoscopio por «aclarar» (máximo de los reflejos).
- **Mosaico/tablero:** cada tesela cambia solo una parte del cuadro; mide con `qa.py --umbral 0.012`.
- Tempos dudosos (swing, baladas sin batería): fuerza `bpm` y revisa `--solo-plan`; si el detector duplica o divide el tempo, el pulso efectivo lo corrige solo.

## Entrega

`montaje.py` ya entrega H.264 (`-preset veryfast -crf 20`, yuv420p), AAC 192 kbps, `+faststart`, sin metadatos (`-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`). Entrega también el `_plan.json` si alguien va a reeditar.
