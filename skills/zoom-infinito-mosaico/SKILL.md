---
name: zoom-infinito-mosaico
description: Úsala para editar por código un reel de «zoom infinito» (cada plano se encoge a foto chica dentro del siguiente, sin corte), mosaico de clips que se aleja y gira, texto grande palabra por palabra, ícono que sube, chat en pantalla dibujado y palabra gigante entre comillas; en 16:9, 9:16 o 4:3, con versión AI Lab School. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Zoom infinito + mosaico (persona a cámara, texto grande y demo en pantalla)

Formato medido cuadro por cuadro en un reel 4:3 de 23 s (1440×1080, 29.97 fps) y rehecho completo con un solo
rodaje (un fotógrafo en la selva) y una interfaz dibujada por código. La reconstrucción da en HyperFrames **energy r = 0.927 con lag 0**
y el mismo look global (`same_look: true`). Solo visual (sin voz ni audio).

La idea: una persona habla a cámara; su plano **se encoge hasta ser una foto chica dentro de un paisaje**, ese paisaje se
encoge dentro de otro, y así 4 veces sin un solo corte, hasta regresar a la persona. Después un mosaico de todos los
clips, una demo en pantalla y un CTA con una palabra gigante entre comillas.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: son clips de Mixkit que no se pueden redistribuir; bájalos con `python3 scripts/kit/material.py scripts/examples/zoom_infinito` (necesita internet y ffmpeg).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/zoom_infinito`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Motor (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/zi_zoom_infinito.py`: escenas `zi_zoom_infinito`, `zi_mosaico`, `zi_cabeza`, `zi_pantalla`; transiciones `zi_latigo`, `zi_bloques`, `zi_destello`; gráfico `zi_bloque` |
| Ejemplo: los 690 cuadros del reel con sus tiempos | `scripts/examples/zoom_infinito/build_edl.py` (`--ailab` para la versión de marca, `--formato 16:9|9:16` para el otro formato) |
| Mediciones y fichas | `references/analisis.md` (curvas, tabla de tiempos, texto, paridad), `references/escenas.md` (claves de cada escena) |

```bash
pip install opencv-python numpy pillow            # y ffmpeg en el PATH
cd <skill>/scripts/examples/zoom_infinito
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 30 s.png      # revisa stills primero
python3 ../../kit/proedit.py edl.json out.mp4                                         # ~3 min en 2 núcleos
python3 build_edl.py --ailab && python3 ../../kit/proedit.py edl_ailab.json ailab.mp4
```

## Reglas medidas (no las cambies sin motivo)

**Zoom infinito**
- Un nivel nuevo cada **24 cuadros (0.8 s)**: ~17 de movimiento y ~7 de pausa para leer.
- El movimiento va **a 12 fps** (patrón 2-3 cuadros), no fluido. El video de adentro también.
- Escala del plano que se encoge por paso: 1 → .688 → .465 → .332 → .251 → .202 → .174 → .161 → .159 → **.160**.
  Baja parejo en logaritmo y frena al final; rebasa apenas y regresa.
- El centro arranca **un paso tarde**: primero se encoge en su sitio, luego viaja a su esquina (.43, .68, .83, .92, .975, 1).
- La foto chica mide **0.15–0.16 del ancho**, sin borde ni sombra, y cae en una esquina distinta cada vez:
  (.25, .24) → (.26, .74) → (.84, .20) → (.80, .70). Nunca sobre el sujeto ni sobre el texto.
- El texto de cada nivel va **pegado a su plano**: llega enorme con él y se asienta; después se encoge con él.
- Dentro de la foto chica se sigue viendo la anterior (y la anterior a esa). El último nivel es otra vez la persona.

**Mosaico**
- Celdas de la misma proporción que el cuadro, radio 3.5 % del ancho de celda, hueco 3 %, fondo `#050505`.
- La celda central es el plano principal. Retrocede en **dos etapas**: 1 → 0.36 en 9 cuadros (se ven 3×3), pausa de
  ~22 cuadros, → 0.22 en 14 cuadros (5×5), deriva lenta a 0.20, y **regresa a 1.0 en 14 cuadros**.
- Gira despacio hasta −2.1° y vuelve a 0° antes de regresar. Va a 15 fps. Todas las celdas siguen corriendo.
- 8–13 clips distintos bastan; se repiten en diagonal.

**Material**
- Una sola persona y un solo lugar en todas las celdas: así el mosaico parece un día de trabajo y no un catálogo. La cara se ve en el
  primer cuadro y en el cierre; en medio puede estar trabajando.
- El plano principal cambia de toma en cada sección (`TOMAS` en `build_edl.py`), nunca a la mitad de una.
- Si unas tomas traen el cielo más azul o más luz que las demás, iguálalas con `"tono": [saturación, ganancia]` en el nivel o la celda
  (en el ejemplo, `[0.55, 0.84]` para las del mirador).
- Verde de la palabra gigante: en el reel mide (49, 170, 50) y pasa por ocre (231, 191, 24). Como el acabado sube saturación, se pide
  más apagado (`VERDE`: `#4b9440` → `#cf9d35` → `#4a9244`). Un verde puro se ve fosforescente.

**Texto**
- Grotesca Medium–SemiBold, blanco puro, tracking −0.055 em, sombra suave. Interlínea 0.80 en las pilas.
- Palabra por palabra **por corte**, cada 2 cuadros en el gancho; todas ocupan su lugar final desde el principio.
- Línea del gancho: ancho .56 del cuadro. Pila de 3 líneas: .28–.30. Título de una línea tras el mosaico: .757.
- Entre secciones: **una sola palabra chica al centro** (alto .044), ~3 por segundo.
- CTA: palabra gigante entre comillas (ancho .474, centro y .543), degradado de color con centro más claro, borde comido;
  encima una palabra serif chica (alto .036). Entra en 4 cuadros.
- Cierre: corte seco a encuadre 1.24 con una palabra de ancho .557.

**Lo demás**
- Entre secciones de persona: **látigo de 3 cuadros** (barrido horizontal). A la grabación: **bloques, 5 cuadros**.
  De la grabación a la persona: **destello de 5 cuadros** con fuga de luz.
- Ícono de app: .131 del ancho, sube desde abajo al centro en 22 cuadros con un cursor encima.
- Grabación de pantalla: cámara 1.0 → 1.45 → 1.4 → 1.0 con movimientos de 12–13 cuadros; la palabra del subtítulo se
  queda fija a la izquierda (x .03, y .50).

## Técnicas → función / EDL

| Técnica | Cómo |
|---|---|
| Zoom infinito | plano `{"scene": "zi_zoom_infinito", "niveles": [...]}`; cada nivel `{"src", "f", "caja": [cx, cy, s], "textos"}` |
| Encuadre que retrocede en el primer nivel | `"zoom": [1.28, 1.08], "zoom_f": [0, 13]` |
| Texto grande palabra por palabra | bloque `{"lineas": [[["así", 2], ["se", 4], ["aprende", 6]]], "ancho": 0.56, "x": 0.5, "y": 0.52}` |
| Pila de líneas | una línea por lista: `[[["un paso", 16]], [["dentro", 20]], [["de otro", 22]]]`, `"ancla": "l"` |
| Palabras separadas por el sujeto | `"espacio": 1.5` |
| Título de color con mezcla de tipografías | `"degradado": [[0, "#f3d21c"], [0.3, "#58c832"], [1, "#f0641e"]]` + `{"fuente": ...}` por palabra + `"desliza"` |
| Subtítulo de una palabra | bloque con `"una": true, "size": 0.044` |
| Mosaico | plano `{"scene": "zi_mosaico", "centro": {...}, "celdas": [...]}` (curva medida por defecto) |
| Persona con deriva de encuadre | plano `{"scene": "zi_cabeza", "src", "in", "zoom": [1.12, 1.0]}` |
| Ícono que sube / segundo ícono | `"iconos": [{"f": 13, "sube": 22, "glifo": "destello", "cursor": [13, 62]}, {"f": 79, "pop": 4, "glifo": "Ed"}]` |
| Palabra gigante entre comillas | `"gigante": {"t": "clase", "f": 45, "ancho": 0.474, "encima": {"t": "comenta", "f": 29}}` |
| Pilas a los lados que se desvanecen | dos bloques `"ancla": "l"` / `"r"` con `"sale": [23, 6]` |
| Chat en pantalla dibujado | plano `{"scene": "zi_pantalla", "saludo", "prompt", "pasos_txt", "camara", "t", "vista"}` |
| Resultado reproduciéndose en la demo | `"vista": {"caja": [...], "niveles": niveles}` |
| Látigo / bloques / destello | `"tin": {"type": "zi_latigo", "frames": 3}` · `zi_bloques` 5 · `zi_destello` 5 |
| Material más claro u oscuro sin tocar el texto | `"expo": [ganancia, gamma]` en el plano |
| Un bloque de texto sobre cualquier otro plano | gráfico `{"type": "zi_bloque", "bloque": {...}}` |

## Receta

1. **Material**: un clip de la persona a cámara que cubra todo el video (su tiempo corre con el del video: `in` =
   cuadro / fps) y 8–13 clips o fotos de apoyo de 3 s. Todo de la misma proporción o más ancho.
2. **Niveles**: 4 o 5. Para cada uno elige la esquina donde cae el anterior (zona lisa: cielo, pared, piso) y el texto
   (1–3 palabras por línea). Deja `f` cada 24 cuadros. El último nivel es la persona.
3. **Copia `build_edl.py`** y cambia textos, fuentes y `caja`. Escribe los tamaños con `ancho`, no con `size`.
4. **Stills** de un cuadro en pausa por nivel (f + 20) y de uno a media transición (f + 5): la foto chica no debe tapar
   cara ni texto, y el texto del nivel nuevo debe caber cuando ya aterrizó.
5. **Mosaico**: pon la persona en `centro` y los apoyos en `celdas`. No toques la curva.
6. **Demo en pantalla**: cambia `saludo`, `prompt`, `pasos_txt`, `archivos` y las palabras de la izquierda. Los tiempos
   de `t` siguen a la voz: mueve cada uno al cuadro en que se dice.
7. **CTA**: una palabra corta (4–6 letras) en `gigante.t`.
8. Render completo solo al final. Anota cada fuente en `CREDITS.md`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/zoom-infinito-mosaico.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

`--formato` elige la composición (`4:3` nativo por defecto, `16:9`, `9:16`) y `--ailab` la marca; son independientes:

```bash
python3 build_edl.py                          # réplica 4:3 (1440×1080)  -> edl.json
python3 build_edl.py --formato 16:9           # réplica 1920×1080        -> edl_169.json
python3 build_edl.py --formato 9:16           # réplica 1080×1920        -> edl_916.json
python3 build_edl.py --ailab                  # AI Lab School 9:16       -> edl_ailab.json
python3 build_edl.py --ailab --formato 16:9   # AI Lab School 16:9       -> edl_ailab_169.json
```

En un EDL a mano pon `"w"`/`"h"` (o `"formato"`). El plugin trabaja en fracciones (las `caja` del zoom, las celdas del
mosaico y las fotos anidadas toman la proporción del cuadro), así que solo cambian estos valores:

- **16:9**: los `ancho` de texto del 4:3 se multiplican por 0.75 (mismos px: «así se aprende» .56 → .42, título del mosaico
  .757 → .568, palabra gigante .474 → .356, cierre .557 → .418) y lo que va pegado a algo centrado conserva su distancia al
  centro (`x' = .5 + (x − .5)·.75`, p. ej. los dos íconos). Las pilas laterales siguen en los bordes (x .069 y .926); zooms,
  `size`, cámara y cajas de la interfaz quedan como en 4:3.
- **9:16**: textos por `ancho` .74–.86 (pilas .30), bloque lateral en x .10, serif en (.66, .40), `zoom` fijo [1.0, 1.0],
  subtítulo `size` .026, íconos `lado` .105/.10, interfaz `ui` 1.0 con `caja_chat` [.10, .20, .93, .78], subtítulo de la
  pantalla en y .86 y pilas del cierre en y .60.

## QA

- [ ] Cada transición del zoom dura 24 cuadros y hay pausa legible antes de la siguiente.
- [ ] La foto chica no cae sobre la cara, sobre el texto ni dos veces seguidas en la misma esquina.
- [ ] En la pausa se ven al menos dos fotos anidadas (la chica y otra dentro de ella).
- [ ] El texto de un nivel viaja con su plano (no queda flotando al encogerse).
- [ ] El mosaico regresa exactamente a la celda central y el giro está en 0° al regresar.
- [ ] Solo hay una palabra chica en pantalla a la vez y no tapa los ojos.
- [ ] La interfaz de la demo no muestra marcas, nombres ni logotipos reales.
- [ ] `measure energy` de HyperFrames contra el original r ≥ 0.85; `measure look` con `same_look: true`.

## Versión AI Lab School (9:16)

`python3 build_edl.py --ailab` genera `edl_ailab.json` (1080×1920) con las reglas de marca:

- **Montserrat**: ExtraBold en el texto grande, SemiBold en la palabra chica, Black en la palabra gigante y el cierre.
- **Naranja `#ff7a1a` / negro / blanco**: título del gancho en naranja, ícono naranja con destello blanco y segundo
  ícono negro, acento naranja en el chat, palabra gigante naranja, fuga de luz cálida en el destello.
- **Título en pantalla solo en el gancho**: los textos grandes viven en los 3.6 s del zoom infinito; el título que el
  original pone al regresar del mosaico se quita. Después solo la palabra chica y el CTA.
- **Sin zooms repetidos**: el zoom infinito es el único movimiento de escala de la persona; se quitan las derivas de
  encuadre de cada sección y el acercamiento del cierre (`zoom` [1.0, 1.0]).
- **CTA de comentar y seguir**: «comenta “clase”» y cierre de 1 s con «síguenos».
- Las celdas del mosaico y las fotos anidadas pasan a 9:16; los tamaños de texto van por `ancho` (.74–.86 del cuadro).
- Temas que funcionan: un proceso dentro de otro (prompt → borrador → revisión → entrega), niveles de un curso,
  antes y después de automatizar, herramientas del taller.

## Límites conocidos

- La curvatura de lente del mosaico lejano no está.
- El título de color mezcla tipografías por palabra o línea, no letra por letra.
- La palabra gigante aparece por erosión de la máscara; el original dibuja el trazo.
- La interfaz dibujada es más limpia y menos saturada que una grabación real (look de ese tramo: saturación ×0.6).
- La persona del ejemplo viene de un video 720p recortado: en 9:16 se ve suave. Con material propio en 1080p o más
  no pasa.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el plano que será la foto chica; después, deja correr el último plano dos segundos. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Cuántas fotos había en el mosaico.
   ```json
   {"pieza": "dato", "dur": 54, "valor": 35, "sufijo": "", "texto": "lugares, *un* zoom", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "zoom-infinito-mosaico"}
   ```
2. **Tarjeta.** Quédate en una sola.
   ```json
   {"pieza": "tarjeta", "dur": 63, "imagen": "src/tu-foto.jpg", "titulo": "*Este*", "pie": "De todos, el único al que volví.", "piel": "zoom-infinito-mosaico"}
   ```
3. **Puente «más lejos».** La palabra entre planos, tapando con el círculo.
   ```json
   {"puente": "más lejos", "dur": 18, "piel": "zoom-infinito-mosaico"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "zoom-infinito-mosaico", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua zoom-infinito-mosaico
python3 scripts/kit/bloques.py --combina zoom-infinito-mosaico
```

- **Pega directo con**: `subtitulo-repartido-en-pantalla`, `montaje-tarjetas-apiladas`, `cinematographic-text`, `portal-iris-zoom`, `ojo-pez-texto-curvo`.
- **Con puente**: `ai-lab-school`, `montaje-palabra-centrada-viaje`, `montaje-biografia-texto-grande`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
