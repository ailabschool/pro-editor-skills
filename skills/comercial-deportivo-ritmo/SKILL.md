---
name: comercial-deportivo-ritmo
description: "Úsala para editar un comercial deportivo o de gym de ritmo (10–60 s) con cualquier material y marca: cortes a una rejilla de beats o golpes, flashes, split, match cuts, diseño sonoro y tagline. Necesita Python (OpenCV, NumPy, Pillow, librosa, MediaPipe) y ffmpeg; trae sus fuentes y plantilla de ejemplo."
---

# Comercial deportivo de ritmo

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow librosa mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo); `librosa` saca los beats de la música y `mediapipe` recorta a la persona (baja su modelo la primera vez).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **El material del ejemplo se baja con un comando**: `python3 scripts/material.py plantillas`. Son 16 tomas de Mixkit; su licencia deja usarlas dentro de un video, también comercial, pero no repartirlas sueltas, por eso no vienen aquí. El script las corta igual que el original y comprueba tamaño, duración e imagen (`--ver` solo revisa). Si falta una, `planificar.py` se detiene y dice cómo traerla.

Formato de la familia F8: piezas de 10–60 s donde **el ritmo es el mensaje**. Planos muy cortos cortados a golpes de sonido, imagen oscura con un solo color de acento, efectos de golpe (destello, negativo, silueta blanca, barrido), poco texto y un remate con silencio + tagline. Sirve para marcas deportivas, gimnasios, estudios, eventos, atletas o clubes, con material propio, de archivo o generado.

Referencias analizadas: `references/motivacionales/F8-comercial-ritmo/` (12 videos con `edl.json`, `techniques.json`, `diagnostico.md`). Resumen con números en `referencias/analisis-F8.md`. Aquí se citan como F8-01…F8-12.

## Ejemplos visuales

<p><img src="ejemplos/prueba.webp" width="200" alt="prueba"> <img src="ejemplos/prueba_split.webp" width="200" alt="mitades con relevo"></p>

El ejemplo de la skill, tal como sale. Cuadrícula de control: [`cuadricula.jpg`](ejemplos/cuadricula.jpg).

## Cuándo usarla y cuándo no

- **Sí:** comercial, teaser, lanzamiento de producto deportivo, promo de gym/estudio/club, highlight de atleta, "template de disciplina" para redes, recap de evento deportivo con energía.
- **Sí:** cuando tienes clips sueltos de entrenamiento y quieres que "se vea de comercial" en 15 s.
- **No:** reels contemplativos de frase (F1/F2), vlogs (F5), tutoriales de ejercicio (necesitan planos largos y legibles), anuncios con precio/oferta (aquí no hay espacio para texto largo).

## Antes de editar: guion

El orden de las ideas lo decide `02-skills/guion-reels-motivacionales/SKILL.md` (ficha de una línea, gancho 0–3 s en tres canales, reenganche, remate que se gana). Para este formato el guion cabe en 4 líneas:

```
TENSIÓN (qué cuesta):      madrugar / el último round / la serie que nadie ve
METÁFORA o MOTIVO (opcional): caballo = potencia · sonido de tacos = advertencia · número que sube
FRASE RECURRENTE (≤3 palabras, minúsculas): "una más."
TAGLINE (≤5 palabras) + MARCA: "ENTRENA CUANDO NADIE MIRA." · KARVO
```
Si hay voz: frases de 2–5 palabras con 0.8–2 s de silencio entre ellas, voz grave (referencias F8-04, F8-06 y F8-02). Preguntas que escalan funcionan muy bien (F8-02).

## El ejemplo: «La bici no avanza» (21 s, 37 tomas)

Dos ciclistas de estudio, los dos en blanco y negro: ella siempre sobre negro, él siempre sobre blanco. Cada corte entre los dos voltea la luz de la pantalla entera; ese parpadeo hace el trabajo de los destellos y casi no hacen falta efectos. El único color es el rojo de la letra.

| Segundos | Sección | Corte cada | Imagen | Letra |
|---|---|---|---|---|
| 0–1.5 | gancho | — | la cara de ella, muy cerca | llevas una hora |
| 1.5–3 | lejos | — | ella entera, chica, en un cuarto negro | en el mismo lugar. |
| 3–4.5 | ráfaga | 0.125 s | 12 tomas: pie, rueda, puño, brazo | — |
| 4.5–6.5 | título | — | ella de perfil | **KM 0** detrás de ella, en rojo |
| 6.5–10.5 | desarrollo | 0.5 s | se alternan ella y él | km 4, 9, 13, 18, 22, 26, 30, 33 |
| 10.5–12.5 | respiro | — | él se limpia el sudor, cámara lenta | aquí se baja la mayoría. |
| 12.5–14.5 | clímax | 0.25 s | 8 tomas con barrido de movimiento | — |
| 14.5–16.5 | juntos | 0.5 s | pantalla partida con relevo; en vertical, uno arriba del otro | — |
| 16.5–17 | silencio | — | negro | — |
| 17–20 | tagline | 1 s | negro | LA BICI NO AVANZA. / TÚ SÍ. / KARVO |
| 20–21 | stinger | — | ella, manos en la cintura | — |

**La idea manda.** «No avanza» es un reclamo que se contesta solo en la penúltima tarjeta, y el contador da una razón para ver el siguiente corte. Escribe tu versión con otra contradicción de tu deporte (nadar y volver a la misma orilla, levantar algo para bajarlo).

## Estructura temporal (15–18 s, 120 bpm = un golpe cada 0.5 s)

| Tramo | Golpes | Corte cada | Qué pasa | Sonido |
|---|---|---|---|---|
| 0–1 s **pre** | 2 | — | negro o plano casi negro | **el sonido llega antes que la imagen**: SFX firma (chasquido) o primera palabra de la voz (F8-04) |
| 1–3 s **gancho** | 4 | ¼ golpe (4 cuadros) | ráfaga de 12–16 micro-planos, negativo cada 3 cortes (fast cut hook, F8-10) | bombo + impacto en cada negativo |
| 3–5 s **título** | 4 | 4 | un plano quieto con la palabra gigante detrás del sujeto (F8-12) | baja la intensidad: cambio de ritmo rápido → lento |
| 5–9 s **desarrollo** | 8 | 1 golpe | match cuts de movimiento, silueta blanca antes de algunos cortes, destello blanco | groove completo; tick grave en cada corte |
| 9–10.5 s **respiro** | 3 | 3 | un plano con speed ramp 1 → 0.3× (cámara lenta) | riser que acaba exacto en el siguiente golpe |
| 10.5–13.5 s **clímax** | 6 | ½ golpe | cortes de 0.25 s con motion blur, barridos, negativos, un split screen | todo arriba; whoosh que termina en cada barrido |
| 13.5–14 s **silencio** | 1 | — | negro | **silencio total** (fundido de 8 ms) |
| 14–16.5 s **tagline** | 5 | tarjetas | 2–3 tarjetas: tagline en dos partes + marca | sub drop + impacto + cola grave |
| 16.5–17.5 s **stinger** | 2 | 2 | un plano icónico después de la marca (F8-01) | cola, ayuda al loop |

Variantes:
- **Template disciplina (gym, 15 s, 160 bpm)** → `plantillas/preset_gym_disciplina.json`: título detrás del sujeto 3 s con fondo que estrobea a B/N, corte cada 2 golpes con silueta blanca antes de cada corte, clímax a 1 golpe, cierre con estrobo. Sin tagline (es plantilla para redes).
- **Mantra fijo (30 s, F8-08):** misma frase de 2 palabras fija al centro todo el video; primera mitad voz con negros de 0.8 s entre planos, segunda mitad beat.
- **Metáfora de producto (30 s, F8-01):** cada 3–4 planos de atleta, uno de metáfora (animal, máquina, manómetro); solo el producto lleva el color de acento; cierre en 3 tarjetas de texto rojo pequeño + stinger.
- **Sonido firma (60 s, F8-04):** un SFX corto se repite 4–6 veces y abre cada bloque; voz grave pausada; cortes siguen a la voz, no a un beat.
- **Luminoso colectivo (45 s, F8-05):** luz natural, plano/contraplano de dos atletas, el SFX diegético (pitidos de máquina) es el metrónomo que acelera. Usa `grade: ninguno` o `acento_modo: conservar` con saturación 0.8.
- **Densidad pura (12 s, F8-03):** 22 planos reales en 12 s (media 0.48 s, mínimo 4 cuadros), sin texto; respiro de 1.3 s antes del arranque y whip pans de 4 cuadros.

## Parámetros

- **Formato:** 1080×1920 o 1920×1080 (`--formato 16:9`), 30 fps (24 si el material es de cine). Banda 16:9 solo si el material es horizontal y no aguanta el recorte.
- **Duración por plano:** gancho 0.1–0.2 s; desarrollo 0.4–1.0 s; respiro 1.0–1.5 s (2.5–3× la media); clímax 0.08–0.3 s. Media total de las referencias: 0.48–0.82 s en las piezas "de ritmo", 1.2–2.4 s en las narradas.
- **Corte al golpe:** el corte cae en el golpe o **1 cuadro después**, nunca antes (mediana medida: +17 a +35 ms). Entre 36 y 54 % de los cortes de las piezas de ritmo caen a <120 ms de un golpe fuerte; el resto sigue a la voz o al movimiento.
- **Color:** negros aplastados (luma media 30–70/255), saturación 0–0.55 y **un solo acento** (rojo #E3131B, verde neón #39FF6A, naranja). Cuatro modos: `bn` (material filmado en blanco y negro o que quieres así: solo curva; el acento vive en la letra), `conservar` (material a color: solo sobrevive el tono del acento), `luz_lateral` (B/N o archivo: una luz del color del acento entra por un lado), `duotono`. Sombras teñidas (#0B1A1E teal / #0A1418).
- **Grano** 0.03–0.06, **viñeta** 0.35–0.5.
- **Tipografía:** título/tagline en sans condensada negra (Anton, OFL) en mayúsculas; frase recurrente y subtítulos en sans neutra (Inter Medium, OFL) en minúsculas. Tamaños: palabra detrás del sujeto 15–20 % del alto (o 90 % del ancho); frase recurrente 2.2–2.8 % del alto, centro exacto; tagline 4–6 % del alto (las marcas grandes la usan chica, a 2–3 %: en reels de cuentas pequeñas súbela).
- **Efectos (duración exacta):** destello blanco 2 cuadros (100 % y 50 %); negativo B/N 2–3 cuadros en el golpe; silueta blanca 3 cuadros **antes** del corte con glow; barrido 3 cuadros de salida + 4 de entrada con blur direccional 15–175 px; estrobo 6 cuadros; split en 3 franjas con línea de acento o tira de 3–4 paneles sobre blanco.

## Implementación por código

```
scripts/
  planificar.py   proyecto.json -> timeline.json (rejilla de bpm, lista de golpes o golpes detectados de tu pista;
                  elige clip y punto de entrada por energía de movimiento, match cuts por dirección del movimiento)
  render.py       timeline.json -> video sin audio (encuadre al sujeto, gradación, textos, efectos)
  sonido.py       timeline.json -> audio.wav (beat, SFX firma, ticks, impactos, whooshes, riser, silencio, remate, voz con ducking)
  material.py     baja, corta y comprueba el material del ejemplo
  mezclar.py      une, loudnorm 2 pasadas a -14 LUFS / -1 dBTP, sin metadatos
  qa.py           LUFS, metadatos, cortes reales vs. timeline (±1 cuadro), cortes sobre golpe, cuadrícula y hoja de planos
  analizar_referencia.py / hoja_cuadros.py   verificar cortes de una referencia cuadro a cuadro (destellos incluidos)
  bajar_modelo.sh segmentador de personas (MediaPipe, Apache 2.0) para silueta, título detrás y fondo estrobo
plantillas/
  proyecto_ejemplo.json       «La bici no avanza» (21 s, 120 bpm, 37 tomas)
  material.json               de dónde sale cada toma; la usa scripts/material.py
  proyecto_split_mitades.json split de dos mitades con relevo (6 s)
  preset_gym_disciplina.json  template de disciplina gym (15 s, 160 bpm)
```

Flujo:
```bash
pip install --break-system-packages mediapipe opencv-python numpy pillow   # una vez
sh scripts/bajar_modelo.sh                                                 # una vez
python3 scripts/material.py plantillas                                    # solo para el ejemplo
python3 scripts/planificar.py proyecto.json timeline.json
python3 scripts/render.py timeline.json hoja.jpg --hoja --escala 0.4      # un cuadro por plano: revisa aquí los encuadres
python3 scripts/render.py timeline.json video.mp4 --escala 0.5            # previa rápida
python3 scripts/sonido.py timeline.json audio.wav                         # o --pista tu_musica.wav
python3 scripts/render.py timeline.json video.mp4                         # final
python3 scripts/mezclar.py video.mp4 audio.wav final.mp4 --copiar-video
python3 scripts/qa.py final.mp4 --timeline timeline.json --grid cuadricula.jpg --hoja hoja.jpg
```

`proyecto.json` (lo editable):
```json
{"marca": {"nombre": "KARVO", "acento": "#E3131B"},
 "ritmo": {"bpm": 120}  |  {"golpes": [0.0, 0.41, 0.93, ...]}  |  {"audio": "mi_pista.wav"},
 "clips": [{"src": "material/box1.mp4", "in": 2, "out": 14, "etiqueta": "boxeo"}, {"carpeta": "material/gym"}],
 "estructura": [
  {"seccion": "pre", "beats": 2, "tipo": "negro", "sonido": "sfx_firma"},
  {"seccion": "gancho", "beats": 4, "corte": 0.25, "fx_cortes": ["flash_invertido"], "cada": 3, "etiqueta": "boxeo"},
  {"seccion": "titulo", "beats": 4, "corte": 4, "etiqueta": "retrato"},
  {"seccion": "desarrollo", "beats": 8, "corte": 1, "match": true, "fx_cortes": ["silueta", "flash_blanco"], "cada": 2},
  {"seccion": "respiro", "beats": 3, "corte": 3, "ramp": [1.0, 0.3, 0.3], "sonido": "riser", "intensidad": 0.3},
  {"seccion": "climax", "beats": 6, "corte": 0.5, "fx_cortes": ["flash_invertido","ninguno","barrido","ninguno"], "split_en": [5], "blur": true, "vel": 1.3},
  {"seccion": "silencio", "beats": 1, "tipo": "negro", "sonido": "silencio"},
  {"seccion": "tagline", "beats": 5, "tipo": "tagline", "tarjetas": ["ENTRENA CUANDO", "NADIE MIRA.", {"texto": "KARVO", "color": "#FFFFFF", "tracking": 0.25}]},
  {"seccion": "stinger", "beats": 2, "corte": 2}],
 "textos": [{"seccion": "titulo", "texto": "DISCIPLINA", "estilo": "titulo_detras", "y": "auto"},
            {"texto": "una más.", "estilo": "recurrente", "desde_seccion": "desarrollo", "hasta_seccion": "silencio"}],
 "estilo": {"acento_modo": "luz_lateral", "negro": 0.08, "gamma": 1.35, "contraste": 1.45, "grano": 0.05, "vineta": 0.5}}
```
**Montaje elegido a mano** (es lo que usa el ejemplo): en vez de dejar que el planificador escoja, da la lista de tomas. Debe haber una por corte.

```json
{"seccion": "climax", "beats": 4, "corte": 0.5, "vel": 1.25, "blur": true, "tomas": [
  ["ella_mano", 1.4, 0.45, 0.5, 1.15, {"fx": ["flash_invertido"], "v": {"x": 0.5}}],
  ["el_rueda", 1.6, 0.4, 0.5, 1.25]]}
```
Cada toma es `[clip, segundo, x, y, acercamiento, {opcional}]`; `x`, `y` = punto que queda al centro. En lo opcional van `fx`, `vel`, `empuje` y, dentro de `h` o `v`, lo que cambia en cada formato. Los textos también aceptan `h`/`v`, `x` (alinea a la izquierda desde ahí) y `color: "auto"` (blanco sobre toma oscura, negro sobre clara).

Claves por sección: `beats`, `corte` (en golpes), `tipo` (planos | negro | tagline), `fx_cortes` + `cada` (usa "ninguno" para dejar cortes limpios), `fx_entrada` (primer plano), `match`, `ramp`, `vel`, `blur`, `zoom`, `split_en` + `split` ({n, desfase, modo: franjas|tira}), `mitades` (split de dos mitades con relevo, ver abajo; `mitades_alto` 0.32 = banda 16:9), `fondo_estrobo`, `etiqueta` (qué clips usar), `quieto` (prefiere tramos tranquilos), `intensidad` (0–1, mueve la música), `sonido` (sfx_firma | riser | silencio | impacto | drone).
Estilos de texto: `recurrente`, `titulo_detras` (con `y: "auto"` busca la altura donde el sujeto tapa ~15 % de la palabra; `tapado` lo cambia), `golpe` (palabras separadas por `|`, una por tramo, con pop de 3 cuadros), `subtitulo`.

**Rejilla a una lista de golpes:** si tu música o tu voz ya existen, pon `"ritmo": {"audio": "pista.wav"}` (detecta golpes por flujo espectral) o pega a mano la lista en `golpes`; cada "beat" de la estructura pasa a ser "un golpe de la lista", aunque sean irregulares. Luego `sonido.py --pista pista.wav` para no generar música.

**Match cut de movimiento:** con `"match": true` el planificador elige, para cada plano, el tramo cuyo movimiento va en la misma dirección que el final del plano anterior, y el encuadre (9:16 o 16:9) se centra en el centroide del movimiento de cada plano: el sujeto queda en el mismo lugar de la pantalla y el gesto continúa a través del corte. Para un match exacto (una patada que termina en un balón) fija `in` a mano en ambos clips y revisa con `hoja_cuadros.py` cuadro a cuadro.

**Split screen de dos mitades con relevo (F8-09):** `"mitades": true` en una sección parte la pantalla en dos mitades verticales; en cada corte cambia **un solo lado** y el otro sigue corriendo con el plano anterior, alternando. Con `match: true` implícito, el gesto que sale por la costura lo continúa el clip del otro lado. Prueba: `skills/comercial-deportivo-ritmo/ejemplos/prueba_split.mp4`.

**Clips con cortes internos:** el análisis de movimiento marca los cortes que ya trae un clip (material editado o de archivo) y el planificador nunca elige un tramo que los cruce.

## Receta de sonido

1. **El sonido va primero:** 0.5–1.0 s de SFX o voz antes de la primera imagen reveladora. Un SFX firma corto (<120 ms) que se repite 4–6 veces se vuelve la marca sonora (F8-04).
2. **Rejilla:** bombo en cada golpe, clap en 2 y 4, hats a corcheas, sub en el 1. 120 bpm para comercial, 150–165 para template de gym.
3. **Cada corte suena:** tick grave en cortes simples, impacto (boom + crack) en destellos y negativos, whoosh que **termina** en el corte en los barridos, swell inverso de 180 ms antes de la silueta.
4. **Riser** durante el respiro, que acaba exacto en el golpe del clímax.
5. **Silencio total de 0.4–0.6 s** antes del remate (F8-02: 0.5 s en negro). Nada de cola de reverb: se corta.
6. **Remate:** impacto + sub drop en la primera tarjeta, cola grave bajo la marca.
7. **Voz (opcional):** grave, pausada; `sonido.voz` en el timeline mezcla y baja la música 6 dB debajo. Sin créditos: deja la pista como marcador y usa texto en pantalla.
8. **Mezcla final:** `mezclar.py` hace loudnorm de dos pasadas a −14 LUFS integrados con techo −1.5 dBTP y un limitador a −2 dBFS (los impactos son transitorios muy rápidos y el AAC los sube ~0.5 dB; sin limitador la prueba dio −0.5 dBTP), AAC 192k.

Nunca uses canciones comerciales ni discursos de terceros (las referencias los usan; tú no).

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/comercial-deportivo-ritmo.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Seis momentos de «La bici no avanza»: arriba en 16:9, abajo en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto sale vertical (1080×1920). Para horizontal (1920×1080) hay tres formas equivalentes:

```bash
python3 scripts/planificar.py proyecto.json timeline.json --formato 16:9   # queda escrito en el timeline
python3 scripts/render.py timeline.json video.mp4 --formato 16:9          # o al renderizar, sin replanificar
```
o en el proyecto: `"salida": {"ancho": 1920, "alto": 1080, "fps": 30}`. `--formato` acepta `9:16`, `16:9`, `1:1`, `4:5` o `ANCHOxALTO`.

Qué cambia en horizontal:
- **Texto:** los tamaños (`tam`) se miden contra el lado corto × 16/9, así la letra mide lo mismo que en vertical (frase recurrente ≈ 42 px, tagline ≈ 86 px de mayúscula a 1080 de alto) y nada pasa del 86–94 % del ancho.
- **Título detrás del sujeto:** tope de 27 % del alto y `y: "auto"` ya no lo deja salirse por arriba.
- **Split de franjas:** las 3 franjas apiladas pasan a 3 columnas lado a lado con la línea de acento vertical. `mitades` va lado a lado en horizontal y una arriba de otra en vertical, para que las caras quepan completas.
- **Subtítulo:** baja a `y` 0.86 (en vertical se queda en 0.78; para Reels súbelo a ≤ 0.74 si el texto es largo).
- **Encuadre:** el recorte sigue centrado en el sujeto (`sujeto_x`); con material 4:3 casi no se pierde imagen, así que `zoom` puede quedarse en 1.0.

En vertical deja el texto fuera del 13 % superior y del 24 % inferior (interfaz de Reels/TikTok). `qa.py` no revisa la resolución: confírmala con `ffprobe`.

## Lista de verificación final

- [ ] Primer sonido antes de la primera imagen reveladora; primer corte antes de 1.2 s.
- [ ] Hay un cambio de ritmo (ráfaga → plano quieto) en los primeros 5 s y un respiro antes del clímax.
- [ ] Un solo color de acento en todo el video (imagen, texto y gráficos).
- [ ] Palabra detrás del sujeto legible (que el sujeto tape 10–25 %, no más).
- [ ] Cortes en el golpe o 1 cuadro después: `qa.py` → "cortes sobre golpe" ≥ 70 % en secciones de beat.
- [ ] Ningún destello dura más de 3 cuadros; no más de un efecto cada 2 cortes fuera del clímax.
- [ ] Silencio real antes del tagline (medir en el WAV: −∞ dB) y tagline ≤ 5 palabras.
- [ ] −14 LUFS ±1, pico ≤ −1 dBTP, 1080×1920 (o 1920×1080), 30 fps, sin metadatos (`qa.py`).
- [ ] Revisar `cuadricula.jpg` y `hoja.jpg`: ningún plano sin sujeto, ningún encuadre vacío por el recorte.

## Qué lo echa a perder

- **Que no salga nadie.** Un comercial deportivo sin cuerpo no se sostiene: una o dos personas que se repitan valen más que diez deportes distintos.
- **Texto sobre la cara.** El contador va en una esquina; la cara es la razón de verlo.
- **Efecto en cada corte.** El ejemplo usa tres en 37 tomas (un destello, un negativo, un barrido).
- **Recortar a vertical sin mirar.** En 9:16 un primer plano horizontal se vuelve media cara: mueve `x` por toma y revisa con `--hoja`.
- Si el sujeto es claro sobre negro, `"mascara": "luz"` en `estilo` pone la palabra detrás sin MediaPipe.

## Errores conocidos

- **El detector automático de cortes falla con destellos, negativos y barridos** (los cuenta como cortes o los pierde). Verifica con la similitud antes/después (`analizar_referencia.py`) y una hoja de todos los cuadros (`hoja_cuadros.py video out.jpg 0 15 0.0334 15 110`). En la referencia de 23 planos el automático daba 22 cortes con 4 falsos.
- Si el material es horizontal 4:3 o 16:9, el recorte 9:16 deja al sujeto chico: usa `zoom` 1.2–1.5 en planos de detalle o la variante banda.
- La segmentación de personas falla con figuras muy pequeñas o de espaldas a contraluz: la silueta blanca sale parcial. Úsala en planos medios/cerrados.
- Archivo B/N + `conservar` no tiene acento que conservar: usa `luz_lateral` o `duotono`.
- Con material lento, un plano de ¼ de golpe (4 cuadros) parece congelado: sube `vel` a 1.3–1.6 o usa `blur`.
- El planificador elige tramos por energía de movimiento: a veces escoge público o cámara moviéndose sin atleta (en la prueba, 2 de 39 planos). Revisa `hoja.jpg` y fija `in` a mano o recorta `in/out` del clip.
- En `mitades` y `franjas` la gradación se aplica por panel: con `luz_lateral` cada mitad trae su propia luz. Si molesta, usa `conservar` o `duotono` en esa sección.
- Texto fijo (`recurrente`, `subtitulo`) se dibuja encima de destellos y barridos para que no se embarre; la palabra `titulo_detras` sí recibe los efectos.
- Render en CPU: ~1–2 s por cuadro de 1080×1920 con máquina cargada. Itera con `--escala 0.5` y `--desde/--hasta`.

## Entrega

H.264 `-preset veryfast -crf 20`, AAC 192k, 1080×1920 (o 1920×1080), 30 fps, `-map_metadata -1 -fflags +bitexact` (lo hace `mezclar.py`). Material y fuentes con licencia en `assets/CREDITOS.md` del proyecto.
