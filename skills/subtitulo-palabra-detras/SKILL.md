---
name: subtitulo-palabra-detras
description: "Úsala para poner por código un subtítulo de UNA palabra en mayúsculas al centro que cambia con cada palabra de la voz (palabras.json de faster-whisper) y parece ir detrás del sujeto: fusión diferencia medida o máscara real de la persona con MediaPipe, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtítulo «palabra detrás»

Efecto de texto medido cuadro a cuadro en un reel de referencia (29 s, 1916×1078, 30 fps, gimnasio en penumbra) y
reconstruido con paridad: mismos cuadros de entrada y salida, misma geometría, mismo look en la banda del texto. Solo visual.

**La idea**: una sola palabra grande, gris claro metálico, en el centro; cambia en seco con cada palabra hablada. Sobre el
fondo oscuro se lee clara; donde pasa por encima del sujeto iluminado se oscurece y se tiñe, y el ojo lee «la persona va
delante». **En el original no hay recorte de persona**: es el modo de fusión **Diferencia al 83.5 %**. La skill hace eso
(fiel) y además el «detrás» de verdad con máscara MediaPipe (Versión AI Lab School).

**v2 (dic 2026) — el texto igual al original.** Se volvió a medir la letra cuadro a cuadro y a 3×: ahora usa la grotesca
tipo Helvetica Black del reel (**Overused Grotesk wght 900**, OFL), su degradado real (banda clara arriba, filo brillante
abajo), el bisel oscuro de 2–3 px abajo y a la derecha, el borde blando, una textura lisa con pocas marcas y la regla de
los acentos (la palabra con tilde baja 14 px). `"estilo": "original"` ya da la v2; la v1 sigue en `"estilo": "original_v1"`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/palabra_detras`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/pd_palabra_detras.py`: GFX/POST `pd_palabra`, escena `pd_plano` |
| Tipografía del reel | `scripts/kit/fonts/pd/OverusedGrotesk-VF.ttf` (OFL 1.1, `OverusedGrotesk-OFL.txt`) |
| Modelo de recorte | `scripts/models/selfie_segmenter.tflite` (si falta se baja solo) |
| Ejemplo (fiel y AI Lab, cada uno en 16:9 y 9:16) | `scripts/examples/palabra_detras/build_edl.py` |
| Mediciones y fichas | `references/analisis.md`, `references/escenas.md`, `references/tiempos_palabras.txt` |

```bash
pip install opencv-python numpy pillow mediapipe          # y ffmpeg en el PATH
cd scripts/examples/palabra_detras
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 120 prueba.png
python3 ../../kit/proedit.py edl.json salida.mp4                     # fiel, 1920x1080, 15.3 s
python3 build_edl.py ailab && python3 ../../kit/proedit.py edl_ailab.json ailab.mp4   # vertical AI Lab
```

## Reglas medidas (no las cambies sin motivo)

| Regla | Valor (v2) |
|---|---|
| Palabras en pantalla | **1**, en MAYÚSCULAS con tildes; nunca dos a la vez; no hay ningún otro texto en el reel |
| Tipografía | grotesca negra tipo Helvetica Black (R de pata vertical, G con espolón, S de remates horizontales) → **Overused Grotesk wght 900** (OFL, `kit/fonts/pd/`). Ancho medido igual ±1 % (VINCULANTE 1138 px contra 1140) |
| Alto de mayúscula | **0.116 H** (125 px a 1078) en 16:9, fijo para todas las palabras (no se ajusta al ancho); 0.052 H en 9:16 |
| Posición | centro de la tinta x 0.500 · mayúscula de 457.5 a 582.6 px de 1078 → **y 0.4831** en el EDL |
| Acentos | la palabra con tilde **baja 14 px** (0.39 de lo que sube el acento, `"centrado": "reel"`); el acento mide 27 px (0.82 del de la fuente, `"acento": 0.82`) |
| Tracking | **−0.015 em** · ancho máximo 0.94 W (si no cabe, se reduce) |
| Fusión | **diferencia, opacidad 0.835** (pendiente −0.67 de la luma del texto contra la del fondo); color `#dbd5d7` × perfil |
| Degradado vertical (`"perfil": "reel"`) | 1.13 en el borde → **1.17 al 4 %** → 1.06 al 14 % → **1.0 meseta** (20–55 %) → 0.97 al 70–78 % → 1.09 al 90 % → **1.30 en el filo de abajo**; sobre negro: 203 / 174 / 168 / 228 de luma. El acento toma el valor de arriba (sale claro) |
| Bisel | filo **oscuro de 2–3 px** en los bordes que miran abajo (−27 % a 2 px) y a la derecha (−12 %), salvo en la línea base; arriba e izquierda solo antialias |
| Borde | blando, 0.6 px (a 1 px del borde 121 de 174; a 2 px 168) |
| Textura (`"textura_tipo": "reel"`) | lisa: vetas verticales suaves, manchas amplias ±2 %, rayones cortos de 1 px (3 de 10 con filo claro), muescas gruesas cortas, motas; ≈ **1.1 %** de la letra 25+ más oscura. Fija para cada palabra, distinta entre palabras |
| Sombra / resplandor | **ninguno** (el anillo de 4–14 px fuera de la letra tiene la luma del fondo) |
| Entrada / salida | **corte seco** de 1 cuadro: la luma del primer cuadro es la del cuadro medio; sin fundido, escala, desenfoque ni movimiento |
| Ritmo | lo dicta la voz: media 0.36 s por palabra, 2.77 palabras/s con voz; 1–3 letras ≈ 5 cuadros, ≥ 7 letras ≈ 17 |
| Pausas | sin texto mientras no hay voz (huecos de 4–71 cuadros) |
| Cámara | fija en pantalla: **no** sigue el movimiento de cámara |
| Cortes | la palabra **cruza los cortes**; cambia con la voz, no con el montaje |
| Delante / detrás | ninguna palabra va delante de verdad ni detrás de verdad: todo lo claro (piel, sudadera, mancuerna, piso iluminado) la oscurece por la fusión |
| Material | fondo oscuro + sujeto claro al centro, a la altura de la palabra (cabeza/hombros). Si el material es claro: escena `pd_plano` (`fondo` 0.3, `sujeto` 1.2) |

## Técnicas → función / EDL

| Técnica | EDL |
|---|---|
| Palabra por golpe sincronizada a la voz | gfx global `{"type": "pd_palabra", "start": 0, "dur": TOTAL, "palabras_json": "palabras.json"}` |
| «Detrás» por fusión (fiel, v2) | `"estilo": "original"` (por defecto, alias `"reel"`): `"fusion": "diferencia", "opacidad": 0.835` y todo lo de la tabla de arriba |
| Render anterior a dic 2026 | `"estilo": "original_v1"` (Inter Black, opacidad 0.86, rayones) |
| Detrás de verdad (máscara) | `"detras": "persona"` (todas) o `"cercana"` (solo la mancha más grande); `"mascara": {"umbral": .5, "rampa": .25, "suaviza": .004, "dilata": 0}`; `"max_tapado": 0.3` |
| Palabra clave en color | `"claves": ["agentes"]`, `"color_clave": "#ff7a1a"`, o `"clave": true` / `"color"` en la palabra |
| Fondo oscuro, sujeto con luz | plano `{"scene": "pd_plano", "src": ..., "fondo": .3, "sujeto": 1.2, "look": {...}}` |
| Solo en un plano | `"post": [{"type": "pd_palabra", "palabras": [...]}]` (tiempos en segundos del video completo) |
| Otros ajustes | `fuente` (`overused_black`, `inter_black`, `montserrat_black`, `montserrat_extrabold` o ruta .ttf), `alto`, `x`, `y`, `centrado` (`reel`/`mayuscula`/`tinta`), `centrado_peso`, `acento`, `tracking`, `ancho_max`, `color`, `perfil` (`reel`/`metal`/`plano`/lista), `textura` 0–1.5, `textura_tipo` (`reel`/`rayones`), `suavizado` (px), `bisel` (`{"dx","dy","fuerza","blur"}` o `null`), `une_huecos` (s), `adelanto` (s), `desde` (cuadros) |

### Entrada de palabras

Lista de `{"w", "s", "e"}` en segundos — lo que da faster-whisper con `word_timestamps=True`:

```python
segs, _ = model.transcribe("voz.wav", word_timestamps=True, language="es")
json.dump([{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words], open("palabras.json", "w"), ensure_ascii=False)
```

También acepta la salida cruda (`segments[].words[]` con `word/start/end`). El plugin quita espacios y puntuación, pasa a
mayúsculas y nunca deja dos palabras juntas. Con voz real usa `"une_huecos": 0.25` (whisper deja micro-huecos que el
original no tiene) y deja que las pausas largas queden sin texto.

## Receta

1. Voz → `palabras.json` (faster-whisper). Revisa nombres propios y siglas a mano.
2. Material: planos con sujeto al centro; corta donde quieras (la palabra no depende de los cortes).
3. EDL: `finish` neutro (`{"vignette":0,"grain":0,"bloom":0,"soft":0,"ca":0,"cap":1}`) para que el gris del texto no se
   ensucie; un gfx global `pd_palabra` de `start` 0 y `dur` = total.
4. `--still` en 3 cuadros: palabra sobre fondo oscuro, palabra sobre el sujeto, palabra más larga. Luego render.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

`pd_palabra` y `pd_plano` leen el formato del cuadro: basta poner `"w"`/`"h"` (o `"formato": "9:16"`) en el EDL. Los
dos estilos del ejemplo existen en los dos formatos:

```bash
python3 build_edl.py                        # fiel 16:9          -> edl.json
python3 build_edl.py --formato 9:16         # fiel 9:16          -> edl_916.json
python3 build_edl.py ailab                  # AI Lab 9:16        -> edl_ailab.json
python3 build_edl.py ailab --formato 16:9   # AI Lab 16:9        -> edl_ailab_169.json
```

| | 16:9 (1920×1080) | 9:16 (1080×1920) |
|---|---|---|
| `original` | alto 0.116 H (125 px), centro y 0.483, ancho máx. 0.94 W | alto 0.052 H (100 px), centro y 0.45, ancho máx. **0.86 W** |
| `ailab` | alto 0.105 H, centro y 0.47, ancho máx. 0.90 W | alto 0.058 H, centro y 0.30 (cabeza), ancho máx. 0.86 W |

- En 9:16 el ancho máximo es 0.86 W (área segura de Reels: 0.07–0.93): una palabra larga («TRANSFORMANDO») se reduce
  entera y ya no toca los bordes. En 4:5 la letra mide lo mismo que en 9:16 (0.0925 del ancho); en 1:1 usa la regla 16:9.
- Lo único que cambia el ejemplo entre formatos es el encuadre de los planos: en 9:16 `cam` sin zoom (el recorte ya
  acerca al sujeto y lo deja al centro, a la altura de la palabra); en 16:9, los `cam` del original.
- Cualquier valor (`alto`, `y`, `ancho_max`) puesto en el gfx manda sobre el del formato.

## Control de calidad

- [ ] La palabra cambia en el cuadro en que empieza la palabra hablada (±1 cuadro) y desaparece en las pausas.
- [ ] Alto de mayúscula 0.116 H (16:9): una palabra de 6 letras mide ≈ 0.38 W de ancho; con tilde, la mayúscula baja 14 px (a 1080).
- [ ] Sobre negro: banda clara arriba, filo brillante abajo, bisel oscuro abajo/derecha; pocas marcas, sin vetas que se vean de lejos.
- [ ] Sobre el sujeto claro la palabra se oscurece (fiel) o queda detrás (AI Lab), pero siempre se lee.
- [ ] Sin fundidos, sin zoom, sin sombra; la palabra no se mueve con la cámara.
- [ ] Ninguna palabra pasa de 0.94 W (16:9) / 0.86 W (9:16).
- [ ] Medir con HyperFrames contra la referencia: `measure cuts` (mismos cortes), `measure energy` (lag 0),
      `measure look --compare` sobre la banda del texto (`crop=W:0.28H:0:0.36H`) → `same_look: true`.

## Versión AI Lab School

- **Tipografía**: Montserrat Black (o ExtraBold con `"fuente": "montserrat_extrabold"`), blanca `#ffffff`, sin textura
  ni degradado (`"estilo": "ailab"`).
- **Palabra clave en naranja `#ff7a1a`**: `"claves": [...]` (1 de cada 6–10 palabras como máximo: la que carga la idea).
- **Detrás del sujeto de verdad**: `"detras": "cercana"` (máscara MediaPipe de la persona más cercana) con
  `"max_tapado": 0.3`: si la cabeza tapara más del 30 % de la tinta, lo que sobra queda translúcido y la palabra se lee.
- **Vertical 9:16**: alto 0.058 H, centro y 0.30 (a la altura de la cabeza, detrás de ella), ancho máximo 0.86 W.
- **Se alimenta del `palabras.json` de la voz** (faster-whisper) con `"une_huecos": 0.25`.
- Fondo negro / blanco / naranja de marca; título en pantalla solo en el gancho (los primeros 3 s) y después solo la
  palabra; sin zooms repetidos (cámara fija o un solo empuje lento); cierre con CTA de comentar y seguir.

```json
{"type": "pd_palabra", "start": 0, "dur": 900, "palabras_json": "palabras.json", "estilo": "ailab",
 "claves": ["agentes", "IA"], "une_huecos": 0.25}
```

## Paridad v2 con el original (detalle en `references/analisis.md` §7)

| Técnica | Estado |
|---|---|
| Una palabra centrada que cambia con la voz, corte seco, fija en pantalla, cruza cortes | IGUAL |
| Fusión diferencia («detrás» del sujeto claro) | IGUAL (0.835 medido con 17 pares de cuadros) |
| Forma de la letra (R, G, S, C, M), grosor, ancho de palabra | IGUAL a la vista (anchos ±1.5 %) — es otra fuente libre, no la comercial |
| Tamaño, posición, tracking, bajada por acento | IGUAL (±0.1 px en la mayúscula; tilde baja 14 px) |
| Degradado (banda clara arriba, filo brillante abajo), color, borde blando, bisel | IGUAL (±3 de luma por fila) |
| Textura | CASI: mismo carácter (lisa, pocas marcas), patrón procedural |
| `measure look` en la banda del texto | same_look true (luma 1.10, contraste 0.98) |

## Límites conocidos

- La tipografía del original es comercial (tipo Helvetica Black); Overused Grotesk Black es la libre más parecida
  (IoU 0.78 contra 0.75 de Inter Black en 8 palabras con el mismo método; 0.89–0.92 en las palabras de fondo limpio).
- La textura es procedural: mismo carácter (lisa, pocas marcas), no el mismo patrón. Parte de las vetas y rayas que se
  ven en el original son el fondo asomando por la fusión diferencia, y eso sale solo con tu material.
- La máscara MediaPipe es de persona: objetos (barras, mancuernas) no van delante. Para eso basta la fusión diferencia.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien persona sentada, con aire a los lados; después, otra escala de la misma persona. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** La frase completa, ya sin la persona.
   ```json
   {"pieza": "cita", "dur": 72, "texto": "Se gana en *silencio*.", "autor": "Tu nombre", "cargo": "", "piel": "subtitulo-palabra-detras"}
   ```
2. **Dato.** El dato detrás del que venía hablando.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 5, "sufijo": "", "texto": "de la *mañana*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "subtitulo-palabra-detras"}
   ```
3. **Puente «después».** Disolvencia al siguiente plano con una palabra.
   ```json
   {"puente": "después", "dur": 16, "piel": "subtitulo-palabra-detras"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "subtitulo-palabra-detras", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua subtitulo-palabra-detras
python3 scripts/kit/bloques.py --combina subtitulo-palabra-detras
```

- **Pega directo con**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `edit-motivacional-palabra-gotica`, `frase-apilada-tipografias`, `subtitulo-repartido-en-pantalla`.
- **Con puente**: `ai-lab-school`, `subtitulado-luminoso`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
