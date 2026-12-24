---
name: edit-motivacional-hud-palabras
description: Úsala para editar por código un edit motivacional cinematográfico con marco HUD de cámara y palabras rojas con resplandor que vuelan y se asientan dentro y fuera del marco, silueta rellena de color, persona en círculo sobre planos, rostro en rebanadas, túnel de cuadros y código verde; en 16:9 o 9:16, con versión AI Lab School. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Edit motivacional con marco HUD y palabras

Estilo medido cuadro por cuadro en un reel de referencia (30 s, 16:9, 24 fps, 8 técnicas) y reconstruido con el motor `proedit`.
La reconstrucción de 24.7 s mide en HyperFrames **r = 0.89 con desfase 0** y la misma cantidad de movimiento (×1.03) que el original. Solo visual.

**La idea**: una persona trabajando sola de noche, y encima una capa gráfica que dice lo que la mueve por dentro: palabras sueltas
(disciplina, enfoque, práctica) que llegan volando desde la cámara y se quedan flotando alrededor de un marco de cámara. Antes y después,
golpes cortos en los que su silueta se vuelve color plano, dibujo técnico, franjas o el centro de un túnel de imágenes.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/hud_motivacional`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin del estilo | `scripts/kit/fx/hm_hud_motivacional.py` (7 escenas + 1 transición) |
| Ejemplo completo, versión 9:16 y `--formato` | `scripts/examples/hud_motivacional/build_edl.py` → `edl.json`, `edl_ailab.json` (+ `edl_916.json`, `edl_ailab_169.json`) |
| Medidas del original | `references/analisis.md` (cortes, colores, paridad) y `references/escenas.md` (ficha por técnica) |

```bash
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
cd <skill>/scripts/examples/hud_motivacional
python3 build_edl.py 0.5                         # 0.5 = previsualización a 960×540; sin número = 1920×1080
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4
python3 build_edl.py && python3 ../../kit/proedit.py edl.json salida.mp4
python3 ../../kit/proedit.py edl_ailab.json ailab.mp4
```

## Reglas medidas

1. **Todo es corte seco.** Los golpes duran 1, 2, 3 o 6 cuadros; los planos largos (HUD, rebanadas, túnel) duran 3–5.5 s. No hay fundidos:
   los cambios se marcan con 1 cuadro blanco o con el recorte de la persona en blanco (1 cuadro).
2. **Marco HUD**: línea roja `#c93311` de 0.0024 del alto, proporción 1.78, centro (0.50, 0.495). Entra al 0.80 del ancho y se encoge con caída
   exponencial (τ ≈ 29 cuadros) hasta **0.621**, donde se queda quieto. El video va pegado adentro y oscuro.
3. **Etiquetas**: blancas, sans regular, alto de cifra 0.028, ancladas al marco: código de tiempo que corre y punto REC arriba a la izquierda;
   clip, tarjeta, formato y «FPS en vivo» (el número cambia) debajo. Dan credibilidad de cámara; nunca se animan.
4. **Palabras**: 8, sans negrita apretada, rojo `#ff1f1f` con doble resplandor. Altos finales entre 0.022 y 0.054: las chicas adentro del marco,
   las grandes (0.05) en las esquinas, dos por FUERA arriba y una cruzando el borde izquierdo.
5. **Llegada de las palabras**: cuatro ya están al inicio a doble tamaño y viajan ~84 cuadros hasta su sitio; cuatro entran una por una
   (cada 4–22 cuadros) enormes y desenfocadas desde una esquina, como si pasaran junto a la cámara, y se asientan en 28–70 cuadros.
6. **Destellos**: cuando todo está quieto, cada 2 cuadros una palabra distinta se pone blanca 2–3 cuadros (4–6 destellos seguidos).
7. **Salida**: se cortan palabras y etiquetas y el marco crece hasta salirse en 13 cuadros; el plano siguiente es «lo que había en la pantalla».
8. **Silueta de color**: rojo plano `#e63026`, sin sombra, 3 cuadros, con una palabra gótica negra recortada por el propio mate. Antes, el mate
   destella negro / blanco (1 cuadro cada uno) o se llena con otro clip (3 cuadros).
9. **Círculo**: disco de radio 0.36–0.40 del alto, verde `#46cf85`, blanco, amarillo `#fcde02` o cian `#00f9f7`; cambia de color, de fondo
   (planos ↔ pizarra) y de relleno (negro, blanco, boceto, foto B/N) cada 2 o 6 cuadros.
10. **Rebanadas**: 7 franjas horizontales, cada una el mismo plano ampliado ×2.4–×6 y corrido; regresan a ×1 en 18–40 cuadros con frenado.
    Luego 3 barras residuales claras de 10 cuadros.
11. **Túnel**: 22 cuadros con las imágenes diminutas y lejanas, lanzamiento en 9 cuadros, y vuelo con vaivén de ±7° y desenfoque al acercarse.
    La columna central queda libre para la cabeza. A los 2.4 s todo pasa a blanco y negro.
12. **Código**: el rostro en B/N con una caja fina sobre los ojos; el verde entra a parpadeos (6 verdes, 4 B/N, 4 de ruido, 12 verdes, 3 quemados)
    con renglones monoespaciados espejeados.

## Técnicas → escena del plugin

| Técnica | En el EDL (`"scene": ...`) | Claves principales |
|---|---|---|
| Silueta con relleno por golpes, palabra gótica | `hm_silueta` | `fondo`, `persona {src, matte, h, x, y}`, `tono`, `eventos [[a, b, modo, extra, palabra?]]`, `palabra {t, font, size, x, y}` |
| Silueta negra sobre cielo, estela y luna | `hm_silueta` | `fijo: "negro"`, `estela {x0, x1, y, v}`, `cerros`, `eco {frames, dx}` |
| Persona en círculo sobre planos / pizarra | `hm_circulo` | `fondo` planos·pizarra·blanco, `disco {color, r, x, y, estilo}`, `relleno` negro·blanco·gris·boceto·bn·fondo |
| Marco HUD + palabras | `hm_hud` | `interior`, `ancho [a, b]`, `aspecto`, `palabras [{t, x, y, size, in, sale, desde, viaje, curva}]`, `destellos`, `etiquetas`, `intro`, `zoom` |
| Calendario, pared roja, banda de luz, llama | `hm_calendario` | `cal {dias, inicio, n, titulo}`, `banda`, `persona`, `llama {x, y, w, h, viento}` |
| Losetas 3×3 | `"tin": {"type": "hm_losetas", "frames": 11}` | `cols`, `rows`, `orden` |
| Rostro en rebanadas | `hm_rebanadas` | `base`, `foco [x, y]`, `rebanadas` (tabla `REBANADAS` por defecto), `desfase` |
| Túnel de cuadros | `hm_tunel` | `tarjetas [rutas]`, `persona`, `arranque`, `atras`, `vel`, `cols`, `filas`, `capas`, `hueco`, `bn_desde` |
| Rostro B/N + código | `hm_cara_codigo` | `caja {x, y, w, h}`, `verde [[a, b]]`, `ruido`, `quemado`, `codigo [líneas]`, `espejo` |
| Barrido, desenfoque radial, desenfoque | cualquier escena `hm_` | `hm_mblur`, `hm_zblur`, `hm_blur`, `hm_fx_frames [a, b]` |

Las posiciones son fracciones del cuadro; los tamaños, fracciones del alto. `persona.cover: true` coloca a la persona igual que su plano de fondo
(mismas `s`, `x`, `y`), para que el mate caiga exacto.

### El marco HUD, mínimo

```json
{"scene": "hm_hud", "dur": 133, "interior": {"src": "src/camisa.mp4", "look": {"stops": [[0, "#030202"], [0.7, "#b5632a"], [1, "#ffe2b0"]]}},
 "ancho": [0.7676, 0.6213], "intro": 17, "zoom": 13, "color_marco": "#c93311", "color": "#ff1f1f", "font": "bold",
 "palabras": [
   {"t": "enfoque", "x": 0.533, "y": 0.567, "size": 0.026, "in": 0, "sale": 17, "desde": [0.67, 0.32, 0.07], "viaje": 84, "curva": "s"},
   {"t": "constancia", "x": 0.741, "y": 0.755, "size": 0.051, "in": 21, "desde": [1.02, 1.02, 0.30], "viaje": 55},
   {"t": "disciplina", "x": 0.813, "y": 0.135, "size": 0.053, "in": 17, "desde": [0.10, -0.02, 0.30], "viaje": 68, "curva": "s"}],
 "destellos": [[71, 1, 3], [73, 2, 2]],
 "etiquetas": {"tc": [3, 57, 54, 0], "rec": 27, "clip": "CLASE 07", "tarjeta": ["25", "min"], "formato": "IA · 4K", "vivo": "Vista en vivo:"}}
```

`desde` = [x, y, alto] al aparecer; `in` = cuadro en que aparece; `sale` = cuadro en que empieza a viajar; `viaje` = cuadros hasta su sitio.
Una palabra que entra «desde la cámara» parte fuera del cuadro (x o y < 0 o > 1) con alto 0.12–0.30.

## Receta

1. **Material**: una persona trabajando (plano medio, oscuro), un retrato frontal quieto y un perfil, cada uno con su mate (video en gris,
   p. ej. MediaPipe selfie_segmenter), un cielo, fuego y 12–16 imágenes verticales para el túnel. Todo propio o de dominio público.
2. **Palabras**: 8 de una o dos palabras, en minúsculas, sin puntuación. Mezcla valores (disciplina, paciencia) y frases de dos palabras
   (paso a paso, tu ritmo). La de la silueta es una sola, corta (3–5 letras), en gótica.
3. Copia `build_edl.py`, cambia rutas y textos del dict `T`, y ajusta a tu material: `x`, `y`, `s` de `cara` (el rostro debe quedar al centro, y ≈ 0.40),
   la `caja` de los ojos y `zona` del mate si entra otra persona a cuadro.
4. Previsualiza con `build_edl.py 0.5` y `--sheet`; revisa en una hoja el tramo del HUD cada 3 cuadros.
5. Render final a 1920×1080 (≈ 3.5 min para 25 s en 2 núcleos).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

```bash
python3 build_edl.py                  # edl.json (reconstrucción 16:9) y edl_ailab.json (AI Lab School 9:16)
python3 build_edl.py --formato 9:16   # edl_916.json        (la reconstrucción recompuesta a 1080×1920)
python3 build_edl.py --formato 16:9   # edl_ailab_169.json  (AI Lab School recompuesta a 1920×1080)
```

En un EDL a mano pon `"w"`/`"h"` (o `"formato"`) y usa las medidas de su columna. En este plugin los tamaños (`size`, `h`
de la persona, `r` del disco) van en fracción del ALTO, así que un EDL 16:9 puesto en 9:16 sale al doble: no lo estires,
usa `reel(T, vertical=True)` / `ailab(horizontal=True)`, que ya traen estos valores:

| Valor | 16:9 | 9:16 |
|---|---|---|
| Marco HUD `ancho` [inicio, final], `aspecto`, `centro` | [.7676, .6213], 1.78, [.501, .495] | [.92, .84], 0.8 (de pie), [.5, .47] |
| Palabras asentadas `size` chicas / grandes | .022–.031 / .050–.054 | .015–.019 / .028–.030, x entre .22 y .70 |
| Rótulos `etq_size`; textos | .028; «Vista en vivo:» | .0125; «En vivo:» (cortos, caben bajo el marco) |
| Persona `h` (silueta / círculo), disco `r` | 1.5 / 1.25, .365–.40 | .62 / .56, .185–.20 al centro |
| Palabra gótica `size`, `x`, `y` | .12, .215, .80 | .07, .50, .74 |
| Calendario `w`×`h`; llama `w`×`h`; persona `h` | .37×.50; .42×.50; 1.05 | .64×.30; .26×.30; .60 |
| Túnel `cols`×`filas`, `paso_x`/`paso_y`, `alto` | 9×5, .78/.9, .56 | 7×9, 1.0/.55, .30 (+ `hueco` .22, `cy` .42) |
| Rostro `s`; caja de ojos `w`×`h`; `cod_size` | 1.55 (2.3 en código); .20×.075; .030 | 1.0 (1.5); .36×.045; .014 |
| Títulos de marca `size` (gancho / CTA) | .088 a la derecha (x .66) / .088 y .052 | .052 centrados arriba / .050 y .030 |

Los rótulos del HUD nunca pasan de 0.031 del ancho del marco, para que sigan al marco angosto del 9:16.

## QA

- Ninguna palabra final se encima con otra ni con las etiquetas; las dos de arriba quedan entre el código de tiempo y el borde del marco.
- En el último cuadro antes de la salida el marco mide 0.62 del ancho y no se mueve.
- El mate no trae pedazos de otra persona (usa `zona`) y la palabra gótica se lee completa dentro de la silueta.
- El rostro queda al centro en rebanadas, túnel y código (mismo `cara` para los tres); la caja cae sobre los ojos.
- Los golpes de 1 cuadro (blanco, mate blanco) existen: revisa cuadro por cuadro en los cortes.
- Rostros de archivo se mueven: usa `speed` 0.1 en los planos de rebanadas y túnel para que el rostro no se salga del centro.

## Versión AI Lab School (9:16)

`edl_ailab.json` (1080×1920, 16 s) ya la trae hecha:

- Montserrat (`font: "mont"`, etiquetas `montm`), naranja `#ff7a1a` para marco, palabras, disco y relleno de silueta; negro y blanco para lo demás.
- **Título en pantalla solo en el gancho** («Aprender IA / no es talento», primeros 36 cuadros). Después solo las palabras del HUD.
- Marco vertical: `aspecto` 0.8, `ancho` [0.92, 0.84], centro (0.5, 0.47); tamaños de palabra 0.015–0.030 y `etq_size` 0.0125.
- **Un solo empuje** en todo el video (la salida del HUD). Calendario y fogata se omiten; el código va virado a naranja (`tono_codigo`, `color_codigo`).
- Cierre: tarjeta negra con «Comenta «IA»» en naranja, «y sígueme para más» en blanco y «AI LAB SCHOOL» abajo.

## Límites

- El material del ejemplo es archivo en blanco y negro virado; con material moderno en color quita los `look` y deja solo `gain`.
- La llama del calendario es dibujada por código (estilizada). El fuego real del ejemplo se usa a cuadro completo y dentro de la silueta.
- La caja de los ojos va por coordenadas fijas; si el rostro se mueve mucho, saca la posición con MediaPipe face_landmarker y pásala por plano.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la persona dentro del marco, sin palabras; después, la silueta sola un segundo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Cuenta regresiva o marca personal.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 100, "sufijo": "", "texto": "días *seguidos*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "edit-motivacional-hud-palabras"}
   ```
2. **Pregunta.** La orden, en rojo.
   ```json
   {"pieza": "pregunta", "dur": 42, "texto": "¿Vas a *parar*?", "piel": "edit-motivacional-hud-palabras"}
   ```
3. **Cierre.** Remate con el marco puesto.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "Sigue *corriendo*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "edit-motivacional-hud-palabras"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "edit-motivacional-hud-palabras", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua edit-motivacional-hud-palabras
python3 scripts/kit/bloques.py --combina edit-motivacional-hud-palabras
```

- **Pega directo con**: `montaje-relleno-fractal`, `glitch-onirico-terminal`, `ai-lab-school`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`.
- **Con puente**: `kinetic-typography-video-ensayo`, `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`.
- **Evita juntarla con**: `montaje-collage-papel`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
