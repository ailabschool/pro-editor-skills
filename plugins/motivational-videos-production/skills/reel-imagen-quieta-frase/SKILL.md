---
name: reel-imagen-quieta-frase
description: Úsala para producir reels de imagen casi quieta con una frase breve (luz moteada, agua, atardecer, Super 8, banda entre barras, marco), con grano y música, desde cero y con cualquier tema. Necesita Python (OpenCV, NumPy, Pillow, SciPy) y ffmpeg; trae sus fuentes y plantilla de ejemplo.
---

# Reel · imagen casi quieta + frase breve

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow scipy` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **Baja el material del ejemplo**: `python3 scripts/bajar_material.py`. Son cuatro clips de Coverr y una foto de Unsplash; su licencia deja usarlos dentro de un video (también comercial), pero no repartir los clips sueltos, así que **no vienen en el repo**: el script los baja de su fuente, los corta igual y comprueba con una huella que sean la misma toma (`--ver` solo revisa). Créditos en `assets/CREDITOS.md`.

## El ejemplo: cuatro piezas de una sola imagen

| Imagen | Primer renglón (desde el cuadro 0) | El que le da la vuelta |
|---|---|---|
| Sol en el piso y unos pies que no van a ningún lado | «hoy no hice nada.» | «la tarde se hizo sola.» |
| Lluvia en la ventana, edificios grises | «que llueva.» | «hoy no me espera nadie.» |
| Un árbol reflejado en el agua al anochecer | «no es que el agua calme.» | «es que no te pide nada.» |
| Camino de terracería desde el volante, de noche | «antes me dormía en el coche / y despertaba en mi cama.» | «ahora manejo yo.» |

**Lo que hace que funcione, y lo que lo echa a perder:**
- **La toma hace el trabajo.** Busca una sola fuente de luz, dos tercios del cuadro vacíos y un movimiento que no dependa de la cámara: gotas, reflejo, faros. Un degradado o un paisaje dibujado por código arruina el formato; `gen:` quedó solo para probar tiempos.
- **Dos tiempos.** El primer renglón solo ya se entiende; el segundo entra a los 1.75–2 s y lo cambia. Modo de texto `renglones`.
- **Misma letra en todas:** serif, `tam` 0.030 en vertical (58 px: la mayúscula mide 2 % del alto) y 0.029 en horizontal, crema `#F6F0E4`. Más chica no se lee en el celular; más grande ya es letrero. Va en la zona lisa de la toma: si cae entre ramas u orillas, muévela (`x`, `y`) antes que ponerle sombra.
- **Una sola intención de color** para tomas de distinto origen: look `penumbra` y solo se mueve `gain` por plano.
- **24 cuadros por segundo** si las tomas son de 24.

La imagen casi no se mueve y una frase corta le da sentido. El espectador se queda por la textura (luz, grano, agua) y comparte por la frase («esto soy yo», «esto es para ti»). Esta skill cubre todas las sub-variantes de la familia F1 con una sola plantilla por código (Python + ffmpeg).

Referencias analizadas: `references/motivacionales/F1-imagen-quieta-frase/` (cada carpeta trae `diagnostico.md`, `edl.json`, `techniques.json`). Mapa de referencias → presets en `referencias/subvariantes.md`.

## Cuándo usarla y cuándo no

- **Sí:** frase motivacional, de gratitud, de calma o de identidad sobre 1–8 planos contemplativos; reels de 7–15 s que se ven en loop; piezas de 25–65 s con voz en off y subtítulos sobre paisajes; cuentas «aesthetic», hopecore suave, marcas que quieren calma (café, yoga, pilates, libros, viajes).
- **Sí:** cuando solo tienes 3–6 tomas lentas (con una basta).
- **No:** montajes de vida con muchas personas y ritmo de canción (familia F5), texto como protagonista editorial sobre color sólido (F2), comerciales deportivos de corte rápido (F8), el efecto «just start» (skill `efecto-just-start`).
- **Frontera:** el ensayo de 60–80 s con voz y ~1 corte por segundo (referencias `(referencias de la familia)`) se parece pero pertenece a F5; aquí solo se cubre con el preset `podcast-broll` o `palabra-voz` si la imagen sigue casi quieta.

## Guion primero

Antes de tocar la línea de tiempo pasa por la skill **`guion-reels-motivacionales`** (`02-skills/guion-reels-motivacionales/SKILL.md`): ficha de una línea (para quién, momento identificable, a quién se lo mandarían), gancho legible en el cuadro 0 y remate ganado. Para esta familia aplica sobre todo: máximo 7 palabras visibles en los primeros 2 s, y si no hay voz, la frase completa debe leerse en ≤ 40 % de la duración.

Plantillas de frase propias de la familia (detalle y ejemplos en `referencias/guion-y-texto.md`):

| Tipo | Forma | Ejemplo original | Ref. |
|---|---|---|---|
| Gusto personal | «fan de cuando…» / «lo que sea que se llame esto» | «fan de la luz que llega a las cinco» | F1-03, F1-04 |
| Confesión antes/ahora | «a veces olvido que ya…» | «a veces olvido que hoy vivo lo que antes pedía» | F1-08 |
| Pregunta partida | mitad A en plano A · mitad B en plano B | «¿cuentas los días nublados… / …o las veces que salió el sol?» | F1-02 |
| Palabra + definición | «aprendí una palabra» → palabra, origen, significado | «sobremesa: el tiempo que se queda uno a platicar» | F1-06 |
| Cumplido directo | «por si nadie te lo dijo hoy…» | «por si nadie te lo dijo: se nota cuánto lo intentas» | F1-09 |
| Letanía de gratitud | 12–18 frases que empiezan igual, de lo pequeño a lo grande | «agradece el café caliente / la llamada que no esperabas / …» | F1-07 |
| Concepto nombrado | afirmación → «existe un concepto llamado…» → explicación | — | F1-13 |
| Tarjeta negra | frase incompleta en negro → imágenes → orden final en negro | «y la vida dijo…» … «despierta.» | F1-11 |

## Sub-variantes (presets)

Todas están en `plantillas/presets.json`; un proyecto escoge una con `"preset"` y pisa lo que quiera.

| Preset | Formato | Texto | Ritmo | Look | Sonido |
|---|---|---|---|---|---|
| `vertical-frase-fija` | 9:16 completo | 1 frase fija, serif 1.7–2 % alto, tercio superior | 3–7 planos de 1.2–3 s o toma única | moteado / limpio | piano suave + hojas |
| `banda-horizontal` | banda 4:3 o 16:9 centrada (barras negras arriba y abajo) | sans/serif 1.5–4 % dentro de la banda | 2–7 planos de 3–8 s | dorado | pad |
| `super8-relampago` | ventanilla 5:4 de esquinas redondeadas | 1 frase fija diminuta (máquina, tracking +6) | 30–40 planos de 4–8 cuadros, loop | super8 | pad grave + proyector |
| `cuadrado-palabra-montaje` | cuadrado 1:1 al 65 % | palabra por palabra, serif display 4.5 % | frase 2.8 s → 25 planos de 0.2–0.6 s | noche-azul | susurro + subida de música |
| `gratitud-voz-subtitulos` | ventanilla 4:3 sepia | subtítulos amarillos 1.5 % abajo | planos de 3–8 s | sepia | voz + piano |
| `palabra-voz` | banda 16:9 | una palabra a la vez al centro | toma única 30–60 s | limpio | voz + pad |
| `cinetico-voz` | banda 4:3 | palabras que se suman en su lugar, casual amarilla | planos de 3–4 s | limpio | voz + pad |
| `tarjeta-negra-voz` | banda 16:9 + negros | subtítulo temático (pixel, máquina) | 4 s negro · 5×5.5 s · 8 s negro | limpio | voz + piano |
| `podcast-broll` | banda 16:9 | subtítulo en caja translúcida | clip hablado 5–10 s → b-roll 1.5–5 s | dorado | voz + piano |
| `palabra-definicion` | banda 4:3 | línea → título-definición → nada | 15 planos de 0.4–2 s | dorado | pad en oleadas |
| `orbita-cumplido` | banda 16:9 | palabras alrededor del sujeto | toma única 10–12 s | 16mm | voz + pad |
| `franjas-apiladas` | 2–3 franjas 2.39:1 | serif itálica centrada | 3–6 s por franja | dorado | pad |
| `ambiente-sin-texto` | banda 5:4 | ninguno (la frase va en el pie) | 6–7 planos fijos de ~3 s | moteado | campanitas + hojas |

## Estructura temporal tipo

**Corta (8–12 s, sin voz) — la más común:**

| Segundo | Qué pasa |
|---|---|
| 0.0 | Frase completa ya legible (o primera palabra si es palabra-por-palabra). Imagen con textura viva: luz que se mueve, agua, grano. Nada de negro ni logo. |
| 0–3 | Primer plano sostenido (≥ 1.5 s) para leer. Si hay montaje, empieza después de la lectura. |
| 3–8 | 2–6 planos que «prueban» la frase, de lo cercano a lo abierto (pared → ventana → calle → mar). |
| últimos 1.5–3 s | Plano más abierto o más cálido = remate visual. La música baja o se queda en cola. |
| fin | Corte que empate con el cuadro 0 (loop) o fundido corto. |

**Larga (25–65 s, con voz):** gancho hablado + subtítulo (0–3 s) → idea en 3 bloques de 8–15 s con un plano por frase → giro o reenganche antes de ~25 s («pero…», «imagina…», palabra grande) → remate en el plano más abierto → 3–8 s de cola sin texto o tarjeta negra.

## Parámetros

- **Lienzo:** 1080×1920 (o 1920×1080 con `--formato 16:9`), 24 fps con tomas de cine, 30 fps con celular.
- **Duración:** 8–12 s (frase fija), 10–25 s (contemplativo o sin texto), 25–65 s (voz).
- **Planos:** toma única, 1.2–3 s (vertical), 3–8 s (banda/voz), 4–8 cuadros (Super 8 relámpago).
- **Cámara:** quieta o deriva casi imperceptible: zoom 1.00→1.03–1.06 en todo el plano, pan ≤ 1 % del cuadro. Nunca movimientos rápidos salvo una salida en látigo final.
- **Formato:** banda 4:3 = 1080×810 centrada; 16:9 = 1080×608; marco Super 8 = 950×760 con radio ~5 % y borde suave; cuadrado = 700×700.
- **Tipografía (fracción de la altura del lienzo):** frase fija serif/sans 1.6–2.2 %; manuscrita 2.5 %; palabra-por-palabra 3–4.5 %; subtítulos 1.3–1.5 %; título 4 %. Minúsculas casi siempre. Una sola familia tipográfica por video (dos si una es título).
- **Color de texto:** blanco #FFFFFF al 90 %, crema #F3E6C4 / #F4F1EA, amarillo #F2E04B / #EDE35A (subtítulos y manuscrita sobre oscuro). Sombra suave (blur 4–6 px, 30–50 %) en vez de contorno.
- **Posición:** dentro de la zona segura de Reels (y 10–78 %, x 6–88 %). En banda, el texto va dentro de la banda; en vertical, tercio superior o centro sobre zona en sombra.
- **Espacio negativo:** el texto vive donde la imagen está vacía (pared, cielo, agua, negro). Si el fondo es claro, mueve el texto a la zona en sombra antes que agrandar la sombra.
- **Grano/look:** ver tabla de looks y `referencias/recetas-grano-color.md`.

## Looks (grano y gradación por código)

`scripts/look.py` trae los presets como diccionarios editables (y su equivalente rápido solo-ffmpeg en `ffmpeg_look()`):

| Look | Para | Claves |
|---|---|---|
| `limpio` | celular bien expuesto | grano 0.012, viñeta 10 % |
| `moteado` | luz de hojas en pared (komorebi) | crema en altas, sombras gris azulado, grano fino |
| `dorado` | luz de tarde, figuras de espaldas | negros +3.5 %, sombras #1F3338, altas #FFDB9E, halación 10 %, grano 0.03 |
| `penumbra` | noche o una sola luz (el del ejemplo) | negros de verdad, altas tibias, viñeta 34 %, grano 0.022–0.028 |
| `16mm` | intermedio cinematográfico | grano 0.045 (1.4 px), halación 18 %, weave 0.8 px |
| `super8` | casero vintage | grano 0.065 (1.8 px), halación roja 28 %, flicker 3.5 %, weave 1.6 px, polvo, desenfoque 0.6 |
| `sepia` | proyector antiguo | saturación 0.62, viñeta 45 % |
| `noche-azul` | película expirada, siluetas | sombras #0A1F61, altas #FFB873, grano 0.07 (2 px) |
| `turquesa` | paisaje saturado | saturación 1.25, contraste 1.15 |
| `digicam` | cámara compacta | sobreexpuesto, ruido de color, halación blanca |

El grano se aplica más fuerte en medios tonos (como la película), se recicla de un banco de 16 cuadros (barato en CPU) y se voltea al azar para que no se note el ciclo.

## Receta de sonido

1. **Cama:** una sola pieza tranquila, sin percusión marcada (pad de 4 acordes de 4 s, piano disperso a 56–62 BPM o campanitas pentatónicas). Generada por `scripts/audio.py` o archivo propio/licenciado (`"tipo": "archivo"`).
2. **Ambiente (opcional):** hojas, agua, viento o traqueteo de proyector a −20/−28 dB bajo la música. Une imagen y sonido («las hojas suenan»).
3. **Voz (si el preset la usa):** pista propia en `audio.voz.archivo`. Sin archivo, el campo queda como marcador y el render sale sin voz. Ducking automático de 8–9 dB a la música mientras hay voz.
4. **Eventos:** como máximo 1–2: subida de la música al terminar la frase (`"subida": {"t": 2.8, "db": 8}`), un soplo de aire en un corte, un golpe grave suave en el remate. Nada de whooshes en cada corte.
5. **Silencios:** 0.2–0.5 s antes de la frase final en piezas con voz; en piezas sin voz, la música nunca se corta en seco (cola ≥ 1.2 s).
6. **Cortes:** en piezas lentas, al tiempo fuerte cada 2 beats; en Super 8 relámpago, a corcheas; con voz, en las pausas.
7. **Mezcla final:** `loudnorm` en dos pasadas a **−14 LUFS integrados, pico real ≤ −1 dBTP, LRA 11** (lo hace `render.py`; `qa.py` lo verifica). 48 kHz, AAC 192 kb/s.

## Implementación por código

```
plantillas/presets.json          sub-variantes (formato, look, estilo de texto, audio)
plantillas/ejemplo_vertical.json las cuatro piezas filmadas, 9:16 y 16:9
plantillas/material.json         de dónde sale cada toma, qué trozo y su huella
scripts/bajar_material.py        baja, corta y comprueba ese material
plantillas/ejemplo_banda.json    banda 4:3 · pregunta partida · foto de una pared con "viento" que mece la sombra
plantillas/ejemplo_super8.json   ventanilla Super 8 · montaje relámpago con las mismas tomas
scripts/render.py                proyecto JSON → MP4 final (video + audio −14 LUFS, sin metadatos)
scripts/look.py                  gradación + grano + halación + flicker + weave + polvo
scripts/gen.py                   placas por código: moteado, contraluz, agua, atardecer, noche, bruma, negro
scripts/texto.py                 modos de texto: fija, renglones, secuencial, palabra, cinetico, subtitulos, orbita, tecleo
scripts/audio.py                 pad, piano, campanas, ambientes, sfx, ducking, loudnorm 2 pasadas
scripts/grade_video.py           aplica un look a tus clips reales (cuadro a cuadro o --rapido con ffmpeg)
scripts/qa.py                    revisa formato, LUFS, pico, metadatos, zonas seguras y saca cuadrícula
```

Flujo:

```bash
cd mi-proyecto/
cp -r <skill>/plantillas/ejemplo_vertical.json proyecto.json   # edita frase, planos, preset (rutas relativas al JSON)
python3 <skill>/scripts/render.py proyecto.json --borrador --hoja hoja.jpg --cada 2   # hoja de cuadros; repítela con --formato 16:9
python3 <skill>/scripts/render.py proyecto.json --borrador     # 540×960 para revisar encuadre y tiempos (--formato 16:9 → 960×540)
python3 <skill>/scripts/render.py proyecto.json                # final 1080×1920 (o --formato 16:9 → 1920×1080)
python3 <skill>/scripts/qa.py salida.mp4 --cuadricula cuadricula.jpg
```

Proyecto mínimo:

```json
{
 "preset": "vertical-frase-fija",
 "salida": "reel.mp4",
 "planos": [
  {"fuente": "clips/ventana.mp4", "desde": 1.5, "dur": 5.0, "look": {"base": "penumbra", "gain": 0.8},
   "mov": {"zoom": [1.0, 1.03]}, "vertical": {"centro": [0.35, 0.5]}}
 ],
 "texto": [{"modo": "renglones", "t0": 0, "t1": 5, "renglones": [{"texto": "lo que pasa."}, {"texto": "lo que significa.", "t0": 1.8}], "estilo": {"y": 0.2}}],
 "audio": {"musica": {"tipo": "piano"}, "ambiente": {"tipo": "hojas"}}
}
```

- `fuente`: `gen:<generador>` (con `params` y `seed`), imagen (se cubre el área y se mueve con `mov`) o video (`desde` en s).
- `centro` `[x, y]` (0 a 1): qué parte de la toma se queda al recortar. Ponlo dentro de `"vertical": {…}` u `"horizontal": {…}`: cualquier clave ahí dentro pisa a la general solo en ese formato (también en los textos).
- `viento` (5–9, solo fotos): mece la imagen con ondas lentas. Sirve para sombras de hojas sobre una pared lisa; con objetos sólidos en cuadro se nota el truco.
- `transicion`: `corte` (por defecto, la de casi todas las referencias), `fundido` o `negro` (`trans_dur`, 0.35 s).
- Franjas apiladas: en cada plano pon `"capas": [{"fuente": …}, {"fuente": …}, {"fuente": …}]` (una por franja).
- Texto palabra-por-palabra con voz real: transcribe con faster-whisper (`word_timestamps=True`) y pasa `"tiempos": [["palabra", ini, fin], …]`.
- Para metraje real con look de película: `grade_video.py clip.mp4 clip_s8.mp4 --look super8` y luego úsalo como `fuente`.
- Rendimiento: ~0.15–0.5 s por cuadro a 1080×1920 en 2 núcleos; usa `--borrador` mientras iteras y `nice -n 10` en máquinas compartidas.

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16, con su propio encuadre. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto el lienzo es 1080×1920. Horizontal 1920×1080: `python3 scripts/render.py proyecto.json --formato 16:9` (también `1:1`, `4:5`, `ANCHOxALTO`), o en el proyecto `"lienzo": "16:9"` o `"W": 1920, "H": 1080`. `--borrador` rinde a la mitad en cualquiera.

Ojo: `"formato": {"tipo": ...}` sigue siendo el **área de la imagen** (vertical, banda, marco, cuadrado, franjas), no el lienzo. En horizontal cada área se rehace:

| Área | 9:16 | 16:9 |
|---|---|---|
| `vertical` | cuadro completo | cuadro completo (encuadra con `mov.pan` si el sujeto se corta) |
| `banda` 16:9 | 1080×608 entre barras | llena el cuadro |
| `banda` 4:3 / 5:4 | 1080×810 / 1080×864 | 1440×1080 / 1350×1080 con barras a los lados |
| `marco` Super 8 | 950×760 | 88 % del alto (1188×950) |
| `cuadrado` | 700×700 | 65 % del alto (702×702) |
| `franjas` | 3 franjas 2.39:1 apiladas | 3 columnas lado a lado (80 % del alto) |

- **Texto:** `tam` se mide contra el lado corto × 16/9, así la letra es la misma (0.02 → 38 px). El texto que en vertical caía en las barras (p. ej. subtítulos con `y` > 1 respecto a la banda) se mete al cuadro con 3 % de margen.
- **QA:** `qa.py` acepta 1080×1920 y 1920×1080 (`--res` para otra). Las zonas seguras de Reels (texto entre 13 % y 76 % del alto) solo se exigen en vertical.

## Lista de verificación final

- [ ] La frase se lee completa en el cuadro 0 (o la primera palabra, si es palabra-por-palabra) y cabe en ≤ 7 palabras visibles en los primeros 2 s.
- [ ] Sabes a quién se lo mandaría alguien (ficha de `guion-reels-motivacionales`).
- [ ] El primer plano dura ≥ 1.5 s si la frase es larga; tiempo de lectura × 2.5 ≤ duración total.
- [ ] Texto dentro de zona segura (qa.py) y sobre zona oscura o con sombra; contraste suficiente en el peor cuadro.
- [ ] Una sola familia tipográfica; tamaños dentro de los rangos; minúsculas consistentes.
- [ ] Cámara quieta o deriva ≤ 6 %; nada de movimientos bruscos.
- [ ] Grano visible a tamaño de teléfono pero sin «hervir» en cielos lisos (baja `grano` si el cielo es >30 % del cuadro).
- [ ] Último plano empata con el primero (loop) o tiene cola ≥ 1.2 s.
- [ ] −14 LUFS ±1, pico ≤ −1 dBTP, música sin corte seco.
- [ ] 1080×1920 (o 1920×1080), 24 o 30 fps, yuv420p, H.264 CRF 20, AAC 192 kb/s; sin metadatos (`qa.py` OK).
- [ ] Nada de letras de canciones, frases largas de terceros, voces de entrevistas sin licencia ni tomas ajenas.

## Errores conocidos

- **Texto blanco sobre pared clara:** se pierde. Mueve la frase a la sombra (en `gen:moteado`, la ventana de luz va de y 22 % a 92 %; el texto a y 14 % cae en sombra) o usa crema con sombra al 45 %.
- **Frase fija sobre planos de distinta luz:** un texto que se lee en la pared se pierde en el cielo del plano siguiente. `render.py` mide el contraste bajo cada texto al aparecer y al inicio de cada plano, y escribe `AVISO: contraste bajo…` (qa.py lo cuenta como falla). Arregla el plano (cielo más oscuro, sol más abajo) o mueve el texto; no subas la sombra al 80 %.
- **Texto en la línea de horizonte u orilla:** en `gen:atardecer` la orilla está en y = horizonte + 0.2; pon subtítulos en y ≥ 0.85 del área (sobre la orilla negra) o en el cielo alto.
- **Grano que parpadea en bloques:** pasa si el banco de grano es muy chico o si `grano_px` < 0.8 a baja resolución; deja 16 cuadros y ≥ 1.0 px.
- **Halación que lava todo:** con fondos muy claros (contraluz) baja `halacion` a ≤ 0.1.
- **La banda «baila» en el feed:** en vertical el archivo final siempre es 1080×1920 con la banda dentro; no subas el 4:3 suelto si quieres controlar dónde caen las barras y el texto.
- **loudnorm de una pasada** deja picos > −1 dBTP con pads largos: usa siempre las dos pasadas (ya implementado) y revisa con qa.py.
- **x264 escribe su configuración en el flujo (SEI):** `render.py` la quita con `filter_units=remove_types=6`; si exportas con otro programa, repite ese paso.
- **Voz sin archivo:** el render no falla, sale sin voz. Revisa que `audio.voz.archivo` exista antes del render final.
- **Montaje relámpago con tomas de 1 cuadro:** se siente glitch, no Super 8. Mínimo 4 cuadros por plano.
- **Repetir una referencia tal cual** (la misma frase, la misma canción): no. Copia estructura, ritmo y look; escribe tu frase.

## Entrega

- Archivo: `nombre.mp4`, 1080×1920 (o 1920×1080), 24 o 30 fps, H.264 yuv420p `-preset veryfast -crf 20`, AAC 192 kb/s 48 kHz.
- Sin metadatos: `-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact` y sin SEI de x264 (ya en `render.py`).
- Junto al video: `cuadricula.jpg` (qa.py) y el `proyecto.json` usado, para poder repetir o versionar.
- El pie de foto lleva la versión larga de la idea (las referencias ponen ahí el poema, la definición o los créditos de tomas ajenas).
