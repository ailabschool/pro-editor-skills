---
name: ojo-pez-texto-curvo
description: Úsala para editar por código el efecto «ojo de pez con texto curvo», con un plano que se abomba de tarjeta a disco con viñeta y aro de luz, palabras en arco sobre el borde (blancas con una clave de color) que entran una por una, fichas 1·2·3 sobre bokeh, gancho cómic y subtítulo de una palabra; en 16:9, 9:16 o el 4:3 del original. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Ojo de pez con texto curvo

Efecto medido cuadro a cuadro en un reel de referencia (51.7 s, 1440×1080, 30 fps) y reconstruido en el motor `proedit`
(EDL JSON → MP4). Solo visual: no hace voz ni audio. Paridad medida con HyperFrames sobre 20.8 s: **r = 0.883, desfase 0,
9 de 9 cortes en el mismo cuadro**.

**La idea**: el plano no ocupa el cuadro; vive dentro de una **tarjeta** sobre fondo casi negro y, cuando la voz lo pide,
se **abomba** hasta ser un **disco** (ojo de pez) con la persona al centro. El texto no va debajo: **se curva sobre el
borde del disco**, palabra por palabra, blanco con resplandor y una sola palabra clave de color.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/ojo_pez`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Motor de edición | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/fe_ojo_pez_texto_curvo.py` (la cabecera documenta todas las claves) |
| Ejemplo 4:3 fiel, 16:9, 9:16 y AI Lab School (9:16 y 16:9) | `scripts/examples/ojo_pez/build_edl.py` |
| Mattes de persona | `scripts/examples/ojo_pez/hacer_mattes.py` (MediaPipe; modelo en `scripts/models/`) |
| Mediciones y fichas por escena | `references/analisis.md`, `references/escenas.md` |

```bash
pip install opencv-python numpy pillow          # mediapipe solo para generar mattes nuevos; ffmpeg en el PATH
cd scripts/examples/ojo_pez
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 160 prueba.png
python3 ../../kit/proedit.py edl.json salida.mp4                       # 1440×1080, 20.8 s (~4 min en 2 núcleos)
python3 build_edl.py --vertical && python3 ../../kit/proedit.py edl_vertical.json ailab.mp4   # 9:16 AI Lab School
python3 build_edl.py --previa && python3 ../../kit/proedit.py edl_previa.json previa.mp4      # media resolución, 45 s
```

## Reglas medidas (U = lado corto del cuadro; cuadros a 30 fps)

| Regla | Valor |
|---|---|
| Fondo de la lente | casi negro cálido `#0d0b09` con halo café tenue alrededor |
| Tarjeta | 1.12 × 0.86 U, centro (0.46, 0.48), esquinas redondas, abombado 0.16; asienta de ×1.10 a ×1.0 en 12 cuadros |
| Disco | título 0.72 × 0.65 U · sección 0.88 × 0.72 U · «creciente» 0.86 → 1.05 U en 83 cuadros. Elíptico, no círculo |
| Tarjeta → disco | **20 cuadros**; `forma` 14 → 4 → 2.3 y `fuerza` 0.16 → 1.0 a la vez que encoge |
| Abombado | `fuerza` 1.0 = ojo de pez (centro ×1.4, borde comprimido ×4); 1.4 = extremo. Sujeto **al centro** (`foco`) |
| Viñeta y pluma | viñeta 0.5–0.7 desde el 58 % del radio; borde con pluma 0.04–0.05 (tarjeta 0.012) |
| Aro de luz | arco blanco fino con halo, centrado en −58° (arriba a la derecha) |
| Rejilla | meridianos de 1 px al 22 %, curvados con la lente |
| Aberración cromática | 0 → 0.03 solo cuando el disco crece |
| Tipografía | grotesca negrita apretada: **Inter Bold**, tracking −0.035 em |
| Color | blanco + **una** clave `#f5d92e` por frase; resplandor del mismo color (0.011 U) |
| Arco sobre el borde | px 0.082–0.088 U, radio ×1.02–1.09 del disco, centrado en −80° a −93°; puede rodear hasta 185° |
| Arco interior | px 0.055 U, radio ×0.78, `lado: "abajo"`, centro 97° |
| Arcos junto a la cabeza | px 0.046 U; un mismo círculo, palabras centradas en −127° y −50° |
| Entrada de palabra | 4 cuadros (desenfoque + empuje hacia fuera); 2–6 cuadros entre palabras, 10–20 antes de la última |
| Línea centrada | px 0.055 U sobre el sujeto; bloques apilados px 0.058 U, interlínea 0.8 em |
| Fichas | 0.15 U, separación 0.27 U, sobre bokeh café (`#1c140c` → `#6c5733`); activa: ámbar + borde + halo |
| Flecha | 0.004 U, se dibuja en 14 cuadros, punta al final |
| Látigo de cámara | 6 cuadros a 38° y ×1.45 con desenfoque de giro; el ícono de guardar rebota 0.2 → 1.3 → 1.0 en 9 cuadros |
| Glitch de entrada | 2 cuadros: desenfoque radial + cruz de líneas, oscuro o en negativo blanco |
| Subtítulo de una palabra | px 0.05 U en (0.5, 0.66), blanca con halo oscuro, clave de color; cambia cada 5–10 cuadros |

## Técnicas → escena / EDL

| Técnica | Cómo |
|---|---|
| Plano dentro de tarjeta o disco | `{"scene": "fe_lente", "src": …, "foco": [.42,.5], "ancho": …, "alto": …, "forma": 2, "fuerza": 1, "vineta": .6, "aro": .9}` |
| Tarjeta que se abomba | mismas claves animadas: `"forma": [[0,14],[36,14],[46,4,"in"],[56,2.3,"out"]]`, `"fuerza": [[0,.16],[36,.16],[56,1]]` |
| Disco que crece | `"ancho": [[0,.86],[28,.87,"lin"],[58,1.02],[83,1.05,"lin"]]`, `"fuerza": [[0,1],[83,1.4]]`, `"ca": [[0,0],[70,.03]]` |
| Texto en arco que sigue al disco | bloque `{"tipo": "arco", "lado": "arriba", "radio": 1.03, "centro": -90, "px": .085, "palabras": [{"w": "Así", "f": 0}, {"w": "aprende", "f": 12, "clave": true}]}` |
| Arco libre (cabeza, silueta) | el mismo bloque con `cx, cy, rx, ry` en fracción del cuadro |
| Línea centrada / bloque apilado | `{"tipo": "linea", …}` · `{"tipo": "apilado", "inter": .8, "palabras": [{"w", "f", "l", "dx"}]}` |
| Fichas 1·2·3, flecha, guardar, látigo | `{"scene": "fe_tres", "fichas": {...}, "activa": 2, "flecha": {...}, "icono": {...}, "camara": {...}}` |
| Gancho de rayos cómic | `{"scene": "fe_comic", "fondo": "rayos" \| "bn" \| "negro", "figura": {"modo": "recorte" \| "silueta", …}, "tarjetas": [...]}` |
| Persona a cámara con arcos | `{"scene": "fe_cabeza", "latigo": 4, "textos": [arco, arco]}` |
| Interfaz genérica con subtítulo | `{"scene": "fe_pantalla", "busca": "…", "camara": {...}, "subtitulo": [{"w", "f", "clave"}]}` |
| Subtítulo o texto sobre material propio | gráficos `fe_palabra` y `fe_texto` sobre cualquier plano |

Valores animables: número fijo o `[[cuadro, valor, curva], …]` (`lin`, `in`, `out`, `inout`, `back`). La cámara de estas
escenas va en `"camara"`, no en `"cam"`. Pon siempre `"look": "none"` y el `finish` del ejemplo (sin viñeta ni tope de luces).

## Receta

1. **Guion en bloques**: cada frase es un bloque de 3–6 palabras con una clave. Decide dónde vive: arco sobre el disco
   (idea principal), línea centrada (instrucción), apilado (matiz) o subtítulo de una palabra (demostración en pantalla).
2. **Tiempos**: con voz, toma el cuadro de inicio de cada palabra (faster-whisper → `f = round(s × 30)`). Sin voz, usa los
   intervalos medidos de `references/analisis.md`.
3. **Material**: un plano con la persona al centro y aire alrededor; ajusta `foco` y `zoom`. Para recorte o silueta genera el
   matte con `hacer_mattes.py`.
4. **Estructura** (la del original): gancho cómic → título en el disco → «hay N formas» con fichas → por cada forma, plano
   de ficha activa (26–29 cuadros) + lente con su texto → persona a cámara con arcos → demostración en pantalla → cierre.
5. Copia `build_edl.py`, cambia textos, `src` y cuadros. Revisa con `--previa` y stills antes del render final.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

`--formato` elige la composición (`4:3` nativo por defecto, `16:9`, `9:16`) y `--vertical` (o `--ailab`) la marca AI Lab School:

```bash
python3 build_edl.py                              # original 4:3 (1440×1080) -> edl.json
python3 build_edl.py --formato 16:9               # original 1920×1080       -> edl_169.json
python3 build_edl.py --formato 9:16               # original 1080×1920       -> edl_916.json
python3 build_edl.py --vertical                   # AI Lab School 9:16        -> edl_vertical.json
python3 build_edl.py --vertical --formato 16:9    # AI Lab School 16:9        -> edl_ailab_169.json
```

En un EDL a mano pon `"w"`/`"h"` (o `"formato"`) y coloca con estas medidas (tamaños en U = lado corto; `x` en fracción del ancho):

- **16:9**: el disco y las fichas siguen midiendo en U, así que lo que los rodea se acerca al centro: `x' = .5 + (x − .5)·.75`
  para los bloques apilados junto al disco. Tarjeta que se abomba con `cy: .50` y disco final `.88 × .68` U (en 4:3 `.48` y
  `.88 × .72`) para que el arco de arriba (`radio: 1.09`) no toque el borde. El látigo de «3 formas» y el paso entre fichas se
  calculan con el `W`/`H` reales (`build_edl.py` lo hace); un EDL 4:3 estirado a 16:9 deja las fichas corridas.
- **9:16**: disco centrado arriba (`cx: .5, cy: .42`, `.86 × .78` U), figura del gancho más chica (`alto: .60`), miniaturas
  en dos filas arriba, textos del gancho entre y .30 y .64, bloque de «3 formas» con `"sale": 64`, interfaz con
  `zoom` 1.35→1.0 (en horizontal 3.2→1.7) y subtítulo en `sub_y: .60`.

## QA

- El arco no debe tapar la cara: si la frase es larga, sube `radio` o baja `px` hasta que ocupe menos de 190°.
- Ninguna palabra cortada por el borde del cuadro (revisa el primer y el último glifo del arco).
- Una sola palabra clave por frase; nunca dos colores de acento.
- Durante el morph la persona sigue al centro (mismo `foco` antes y después).
- Still del cuadro siguiente a cada entrada (+4 cuadros): la palabra debe estar nítida.
- Tras el látigo, los bloques con `rot` igual a la rotación final de cámara se leen derechos.
- Material ajeno: nunca la persona, marca o interfaz del reel de referencia (ver `CREDITS.md`).

## Versión AI Lab School (9:16)

`python3 build_edl.py --vertical` → 1080×1920, `"estilo": "ailab"` en todos los planos:

- **Montserrat ExtraBold** (tracking −0.03), blanco + **naranja `#ff7a1a`** sobre negro `#0a0a0a`; rayos naranjas, silueta negra.
- Disco y tarjeta centrados arriba (cy 0.42) para dejar libre la zona de la interfaz; tarjeta 0.94 × 0.72 U, disco 0.84 × 0.70 U.
- **Título en pantalla solo en el gancho**; después, solo arcos, líneas y subtítulo de una palabra.
- **Sin zooms repetidos**: un único golpe de zoom (el del gancho) y un único látigo (el de guardar).
- Cierre añadido: persona a cámara con subtítulo palabra por palabra «Comenta «IA» y síguenos en AI Lab School».
- En vertical el bloque apilado de «3 formas» sale antes del látigo (`"sale": 64`) para no cruzarse con la flecha.

## Límites conocidos

- Las letras recortadas tipo revista del original no están aquí (usa la skill `comic-edit`).
- El abombado es un modelo polinómico ajustado a ojo; reproduce tamaños y curvatura, no una lente concreta.
- El ejemplo usa película de 1947 en blanco y negro: con material a color el parecido de look sube sin tocar nada.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el plano normal, que luego se abomba; después, un plano plano (sin lente), para que el efecto cuente. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** Tres fichas, tres puntos.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Ojo con *esto*", "puntos": ["La luz", "El encuadre", "El ritmo"], "piel": "ojo-pez-texto-curvo"}
   ```
2. **Pregunta.** Una pregunta antes de abombar el plano.
   ```json
   {"pieza": "pregunta", "dur": 48, "texto": "¿Listo para *entrar*?", "piel": "ojo-pez-texto-curvo"}
   ```
3. **Puente sin palabra.** El círculo cierra y abre el siguiente plano.
   ```json
   {"puente": "", "dur": 12, "piel": "ojo-pez-texto-curvo"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "ojo-pez-texto-curvo", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua ojo-pez-texto-curvo
python3 scripts/kit/bloques.py --combina ojo-pez-texto-curvo
```

- **Pega directo con**: `subtitulo-repartido-en-pantalla`, `cinematographic-text`, `portal-iris-zoom`, `recomendacion-dia-n-cartel`, `montaje-tarjetas-apiladas`.
- **Con puente**: `montaje-biografia-texto-grande`, `motion-tipografia-retro-editorial`, `siluetas-tipografia-experimental`.
- **Evita juntarla con**: `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
