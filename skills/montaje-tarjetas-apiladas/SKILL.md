---
name: montaje-tarjetas-apiladas
description: "Úsala para editar por código un reel de persona sentada que cuenta algo (9:16 o 16:9) con tomas en movimiento que se acomodan sobre ella: gancho de 15 rostros con la cara en el mismo sitio y texto serif a dos columnas, pila de 16 tarjetas, una toma partida en ventanas sobre negro, lámina carmesí en zigzag y cartel de palabra gigante. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Persona que cuenta algo, con tarjetas que se apilan

Estilo medido cuadro por cuadro en un reel de referencia (Instagram DfTSYM_NBV7: 88.4 s, vertical, 24 cuadros/s) y puesto en una pieza propia de 21.6 s: **«El intento uno»**. *Todos ellos lo hicieron mal primero. Eso no sale en los videos: nadie sube el intento uno. Subimos el día en que por fin salió. Comparas tu día uno con su día mil. El pan que no subió, el acorde que zumbó, el golpe que no viste. Otra vez, otra vez. Primero van cien intentos malos. Empezar mal también es empezar. Hoy te toca el número uno.*

**La idea**: una persona filmada, quieta y cerca, es el ancla. Todo lo demás son **imágenes bien elegidas** que llegan en seco, se quedan y se van juntas. El texto es chico y con aire; una sola palabra crece, y solo una vez. Entre bloque y bloque hay descanso: negro, o un carmesí con cuerpo.

> **Aquí las tarjetas son clips que siguen corriendo**, no fotos: la guitarra suena, la masa cede, el guante pega mientras lees.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/tarjetas_cabeza`. Son 32 cortes de Mixkit con licencia «Free»; se pueden usar dentro de un video pero no redistribuir sueltos, por eso no vienen en el paquete. Tarda unos 10 minutos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/tarjetas_cabeza`. Debe terminar en «Todo listo».
4. **Con tu propio contenido**: copia `build_edl.py` y cambia clips, segundos de entrada y textos. No cambies los rectángulos de la pila ni los tamaños de letra: son las medidas del reel.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`. El MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| Un rostro del gancho sale descentrado | MediaPipe no encontró cara en ese segundo | Cambia `t`, o escribe ojos y alto a mano en `_cache_caras.json` |
| La cara de una tarjeta queda cortada | El recorte mira al centro de la toma | Mueve `rec = (u, v, zoom)` hacia la cara |
| Se ve como collage de fotos | Pusiste imágenes fijas o de estilos distintos | Usa clips con `"vivo": true` y el mismo `look` (`OFICIO` o `BN`) para todos |
| El texto no se lee junto a la cabeza | Cayó sobre el pelo, la ventana o la orilla oscura | Muévelo a la pared clara: `junto(..., x=, y=)`. Es negro y chico: necesita pared lisa detrás |
| El carmesí se ve plano o digital | Le pusiste un color parejo | Usa `tc_muro`: trae pelusa, manchas de desgaste y sombra; no lo cambies por un color liso |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/tc_tarjetas_cabeza.py` |
| Ejemplo (13 planos, 15 rostros y 29 tarjetas, 21.6 s, 24 cuadros/s) | `scripts/examples/tarjetas_cabeza/build_edl.py`; clips en `material.json`, licencias en `CREDITS.md` |
| Mediciones y fichas | `references/analisis.md`, `references/escenas.md` |
| Fuentes | Instrument Serif (OFL) para el serif, Inter para el texto chico |

```bash
cd scripts/examples/tarjetas_cabeza
python3 build_edl.py                          # vertical  -> edl.json
python3 build_edl.py --formato 16:9           # horizontal -> edl_169.json
python3 ../../kit/proedit.py edl.json --still 90 prueba.png
python3 ../../kit/proedit.py edl.json salida.mp4
```

Las caras ya detectadas se guardan en `_cache_caras.json` junto al EDL, así que el ejemplo corre sin volver a detectar. Con rostros nuevos el plugin usa `face_landmarker.task` (lo baja una vez: Google, Apache-2.0).

## Las escenas del ejemplo

| Seg. | Qué se ve | Texto | Con qué |
|---|---|---|---|
| 0–0.2 | La persona, a media frase | Todos | plano + `tc_palabras` global |
| 0.2–1.8 | 15 oficios, todos con la cara en el mismo punto | ellos / lo hicieron / mal / primero | escena `tc_rafaga_caras` |
| 1.8–4.9 | La persona; entran 16 tarjetas, una cada 2 cuadros: 8 en blanco y negro y 8 a color que las tapan | Eso no sale en los videos. · Nadie sube el intento uno. | `tc_tarjetas` + `tc_subtitulo` |
| 4.9–7.3 | Negro: una sola toma partida en seis ventanas que corren a la vez | Subimos el día en que por fin salió. | `tc_tarjetas` con `sincro` + `tc_palabras` `parrafo` |
| 7.3–9.7 | La persona y dos tarjetas lentas | Comparas tu día uno · con su día mil. | `tc_tarjetas` |
| 9.7–13.3 | Carmesí en zigzag: imagen y texto se alternan de lado | el pan que no subió · el acorde que zumbó · el golpe que no viste | escena `tc_muro` |
| 13.3–14.7 | Cuatro tomas a cuadro completo, 8 cuadros cada una | otra · vez · otra · vez | `lleno()` en `build_edl.py` |
| 14.7–16.8 | Cartel: una toma al centro y la palabra gigante que se releva | Primero van / CIEN · INTENTOS · MALOS. | `tc_palabras` `cartel` |
| 16.8–19.1 | Negro: tarjeta cuadrada y cursiva que se desborda | *Empezar mal también es empezar.* | `tc_palabras` `cursiva` |
| 19.1–21.6 | La persona, más cerca y sin nada encima | Hoy te toca el número uno. | funde a negro |

## Reglas

### Gancho: rostros con la cara en el mismo sitio
1. **Duraciones** `3,2,3,2,3,2,3,2,2,3,2,3,2,1,5` cuadros: 15 imágenes en 38 cuadros. La última se queda 5; elige para ella la más fuerte.
2. **Cara**: punto medio de los ojos en (0.50, 0.285) y alto frente→barbilla parecido al de la persona que habla (0.19 H en vertical): así la ráfaga «sale» de su cara. `enderezar` 0.35 corrige a medias la inclinación.
3. **Alterna** claro y oscuro, color y blanco y negro. Todas del mismo tono = los cortes no se ven.
4. **Texto**: serif condensada blanca, cuerpo 0.064 H, dos columnas a los lados del pecho. Las palabras entran en seco y no se mueven aunque cambie la imagen.

### Pila sobre la persona
5. **Una tarjeta cada 2 cuadros**, corte seco, sin borde, sin sombra y sin escala. 8 chicas en blanco y negro y 8 grandes a color que las tapan. La cara queda libre. Los rectángulos (`R` en `build_edl.py`) salen del reel.
6. **Pila lenta**: después del gancho, una tarjeta por idea, cada 1–2 s; se quedan y se vacían juntas.

### Sobre fondo
7. **Una toma, muchas ventanas**: seis recortes del mismo clip con `sincro`: todos corren al mismo tiempo, como si vieras un cuarto por seis huecos.
8. **Zigzag**: tres imágenes de 0.455 W alternando lado; cada texto se arma palabra por palabra **al lado** de su imagen, cuerpo 0.046 H con interlínea 0.049 H (medido en el reel), dos o tres palabras por renglón.
9. **Una sola palabra gigante en todo el video**, dentro del cartel, y se releva en seco cada 13–14 cuadros.

### Persona
10. **Persona real, en su sala, con luz de día.** Pared clara y lisa detrás, ropa neutra, y que gesticule. Encuadre fijo: sin acercamientos ni sacudidas; lo que se mueve son sus manos y las tarjetas. En la toma escogida deja libre un tercio de pared: ahí va el texto.
11. **Texto junto a la cabeza**: sans, **negro**, 0.0235 H, una o dos líneas centradas. Chico a propósito: es subtítulo, no cartel.
12. **Contraste de luz entre bloques**: sala clara → negro → sala clara → carmesí. Ese ir y venir es el ritmo cuando ya no hay ráfaga.
13. **Un solo revelado** para las tarjetas: `OFICIO` (cálido, negro limpio) y `BN`; la persona lleva el suyo, más natural. Es lo que hace que 29 clips de rodajes distintos parezcan de la misma mano.

## Técnicas → EDL

| Técnica | Cómo se pide |
|---|---|
| Ráfaga de rostros | plano `{"scene": "tc_rafaga_caras", "dur": 38, "imgs": [{"src": "src/clip.mp4", "t": 0.5}, …], "durs": […], "ojos": [0.5, 0.285], "alto_cara": 0.19, "enderezar": 0.35, "looks": […], "ventana": {…}}` (`imgs` acepta también fotos) |
| **Tarjeta viva** | GFX `tc_tarjetas`, cada tarjeta `{"src", "vivo": true, "f", "x", "y", "w", "h", "in", "recorte": [u, v, zoom], "look", "empuje": 0.035, "luz"}` |
| **Ventanas de una toma** | las mismas tarjetas con el mismo `src` e `in` y `"sincro": true` |
| Tarjetas repartidas solas | `{"type": "tc_tarjetas", "auto": {"srcs": […], "n": 16, "cada": 2, "zona": [0, 0.5, 1, 1], "evitar": [x0, y0, x1, y1]}}` (con fotos) |
| **Fondo con cuerpo** | plano `{"scene": "tc_muro", "dur": 86}` (terciopelo carmesí gastado; cambia con `color` y `orilla`) |
| Sombra hacia un lado (si tu fondo no es liso) | POST `{"type": "tc_piso", "pre": true, "y0": 0.53, "y1": 0.785}`; `lado`: `abajo`, `arriba`, `izq`, `der` |
| Texto a dos columnas | GFX global `{"type": "tc_palabras", "modo": "columnas", "over_finish": true, "palabras": [{"w", "f", "col", "lin"}]}` |
| Párrafo | `{"type": "tc_palabras", "modo": "parrafo", "lineas": [[["el", 3], ["pan", 6]], …], "x", "y0", "size", "paso", "cursiva"}` |
| **Palabra gigante** | `{"type": "tc_palabras", "modo": "cartel", "palabras": [["CIEN", 9, 22], …], "ancho": 0.62, "alto_max": 0.085, "y0"}` |
| Texto junto a la cabeza | `{"type": "tc_subtitulo", "frases": [{"t": "línea 1\nlínea 2", "f": 0, "hasta": 35}], "x", "y0", "size", "color"}` |

## Receta para un video nuevo

1. Graba o busca **a una persona sentada que gesticula**, con pared clara y lisa detrás y luz de ventana. Diez segundos de dos tomas del mismo rodaje bastan para 20 s.
2. Escribe 8–9 frases cortas que se lean como un solo párrafo. Decide cuál es la palabra gigante.
3. Junta 14 rostros concentrados en lo suyo (no sonriendo a cámara) y 14 tomas de manos trabajando.
4. Anota de cada clip el segundo bueno y a qué punto mira. Pasa todos por el mismo `look`.
5. Hoja de cuadros en los dos formatos; revisa que ninguna tarjeta tape la cara y que ningún texto caiga sobre ella.

## Errores comunes

- Persona sobre fondo negro, con luces de colores o en estudio: el reel funciona porque parece la sala de alguien.
- Tarjetas con marco blanco, sombra o rebote: el reel las pone en seco.
- Texto grande en cada escena: aquí el texto mide 2.5–4 % del alto, salvo una vez.
- Ráfaga pareja de principio a fin: después de los primeros 5 s manda una idea cada 2–3 s.
- Decir en pantalla algo como si lo dijera la persona filmada, o contar que un modelo de archivo «fracasó»: el texto es general y de quien narra.
- Usar clips de Mixkit que solo existen en 720p: casi siempre son de licencia restringida (uso personal).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-tarjetas-apiladas.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos en 16:9; abajo, los mismos en 9:16. Mismos cortes y tiempos; composición propia en cada uno.

- **Vertical**: la pila ocupa la mitad baja y la cara la alta; zigzag en tres filas; cartel de 0.70 W.
- **Horizontal**: la persona a cuadro completo con pared libre a su derecha para el texto; la pila se reparte a lo ancho sin tocar la cara; las dos tarjetas lentas van a la derecha; el zigzag se vuelve tres columnas a distinta altura con el texto abajo, arriba, abajo.
- Los tamaños de letra se miden sobre una caja 9:16 de alto 1.44 × lado corto; con `"base": "cuadro"` los rectángulos de las tarjetas son fracción del cuadro real.
- En vertical deja el texto entre `y` 0.13 y 0.76.

## Pieza completa (60–90 s)

El reel dura 88 s y la ráfaga es solo su arranque. Para una pieza larga, repite el ciclo **persona limpia → pila lenta → lámina o negro → persona**, con 3.6–4.7 s sin nada encima antes de la frase importante y al final.

## Qué cambió en esta versión

Antes el ejemplo usaba película de los años 20 y retratos pintados. Ahora es una persona filmada en su sala y 29 tomas modernas de gente aprendiendo un oficio. Son nuevos las tarjetas `vivo` y `sincro`, los rostros sacados de video, el terciopelo `tc_muro`, `tc_piso` y el modo `cartel`; el texto junto a la cabeza y el del zigzag van a la medida del reel. Lo que ya existía conserva sus valores por omisión.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien cabeza parlante o fondo negro; después, un plano fijo: la ráfaga necesita dónde aterrizar. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Después de la ráfaga de tarjetas, di cuántas fueron.
   ```json
   {"pieza": "dato", "dur": 54, "valor": 41, "sufijo": "", "texto": "portadas en *un* año", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "montaje-tarjetas-apiladas"}
   ```
2. **Tarjeta.** Una de las tarjetas se queda y se explica.
   ```json
   {"pieza": "tarjeta", "dur": 84, "imagen": "src/tu-foto.jpg", "titulo": "La que *quedó*", "pie": "Se eligió por la mirada, no por la luz.", "piel": "montaje-tarjetas-apiladas"}
   ```
3. **Cita.** Vuelve a la voz con una frase en la misma serif.
   ```json
   {"pieza": "cita", "dur": 99, "texto": "Una cara dice *antes* lo que el texto explica después.", "autor": "Tu nombre", "cargo": "", "piel": "montaje-tarjetas-apiladas"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-tarjetas-apiladas", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-tarjetas-apiladas
python3 scripts/kit/bloques.py --combina montaje-tarjetas-apiladas
```

- **Pega directo con**: `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `cinematographic-text`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `motion-tipografia-retro-editorial`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
