---
name: montaje-tarjetas-apiladas
description: Úsala para editar por código una ráfaga de match cuts con la cara alineada (MediaPipe) y texto serif fijo a dos columnas, o una ráfaga de tarjetas que aparecen una tras otra en seco y se acomodan sobre la cabeza parlante o en collage sobre negro; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Ráfaga de match cuts por cara + ráfaga de tarjetas que se acomodan

Dos técnicas medidas cuadro por cuadro en los primeros 7.75 s de un reel vertical (1080×1920, 24 fps) y reconstruidas con
material CC0/PD. La reconstrucción da en HyperFrames **energía r = 0.911 con lag 0** y el mismo look (luma 0.99, contraste 0.94,
saturación 0.98); los 46 eventos visuales del original caen en el mismo cuadro. Solo visual.

1. **Ráfaga de match cuts por cara**: 15 retratos en 1.6 s, todos con los ojos en el mismo punto y la cara del mismo tamaño
   (el del presentador), mientras una frase serif blanca se arma palabra por palabra en posiciones FIJAS a los dos lados.
2. **Ráfaga de tarjetas**: 16 imágenes entran en seco cada 2 cuadros, cada una en otro lugar de la mitad inferior, se tapan y
   terminan en un mosaico que se queda mientras habla la cabeza parlante; variante sobre negro con recortes de una sola pintura.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/tarjetas_cabeza`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Motor (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin de las dos técnicas | `scripts/kit/fx/tc_tarjetas_cabeza.py`: escena `tc_rafaga_caras`, GFX `tc_tarjetas`, `tc_palabras`, `tc_subtitulo`, función `reparte()` |
| Ejemplo: los 186 cuadros del reel con sus tiempos exactos | `scripts/examples/tarjetas_cabeza/build_edl.py` (+ `--auto` para el reparto automático) |
| Mediciones y fichas | `references/analisis.md` (tablas de tiempos, posiciones, paridad), `references/escenas.md` |
| Fuentes | Instrument Serif (OFL) para el texto serif, Inter para el subtítulo, Montserrat para la versión AI Lab |

```bash
pip install opencv-python numpy pillow mediapipe          # y ffmpeg en el PATH
cd <skill>/scripts/examples/tarjetas_cabeza
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 30 s.png      # revisa stills primero
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4
nice python3 ../../kit/proedit.py edl.json salida.mp4                                # 186 cuadros ≈ 20 s de CPU
```
Las caras ya detectadas se guardan en `_cache_caras.json` junto al EDL (el ejemplo corre sin MediaPipe). Con imágenes nuevas el
plugin usa `face_landmarker.task` de `PROEDIT_MODELS`, de `scripts/models/` o lo baja una vez (Google, Apache-2.0).

## Reglas medidas

### Técnica 1 · match cuts por cara (cuadros 5–42 del reel)
1. **Ritmo**: imágenes de 12 fps; duraciones `3,2,3,2,3,2,3,2,2,3,2,3,2,1,5` cuadros = 15 imágenes en 38 cuadros (9.5/s). La
   última se queda 5 y corta en seco a la cabeza parlante.
2. **Cara**: punto medio de los ojos en **(0.49, 0.288)**, alto frente→barbilla **0.155 H** (±0.015). Es la cara del presentador:
   antes de la ráfaga sus ojos están en (0.52, 0.30) con alto 0.146. El giro de cada retrato NO se endereza (−12…+12°).
3. **Imagen como tarjeta**: el retrato ocupa un rectángulo de 0.72–1.0 de ancho, de y≈0.12 a y≈0.78 (±10 % por imagen), borde suave
   ~8 px. Fuera se ve la imagen anterior **entera**, girada ±10° y ampliada 12 % alrededor de la cara (espiral), y bajo ella la de
   antes. Grano 0.05, nitidez 0.6.
4. **Cuadros fantasma**: 50/50 con la imagen vecina (+4 % de zoom) en los cuadros locales 2, 7, 12, 17, 22, 28, 29, 32, 33, 34
   (uno cada ~5).
5. **Variedad**: alterna claro/oscuro y color/BN (en el reel la 2.ª y la 7.ª son fotos en BN). Todas del mismo tono = los cortes
   no se ven (la energía cae a la mitad).
6. **Texto**: serif condensada blanca pura (Instrument Serif), cuerpo 0.064 H, interlineado 0.058 H (0.91 em). Columna izquierda
   alineada a la izquierda en x 0.124; derecha alineada a la derecha en x 0.870; línea base 1 en y 0.480 (franja del pecho, bajo la
   barbilla). 6 palabras alternando izq/der en los cuadros **0, 5, 14, 23, 25, 32**; la primera ya aparece sobre la cabeza
   parlante; todo se borra en el 39. Las palabras entran en seco y no se mueven aunque cambie la imagen.

### Técnica 2 · ráfaga de tarjetas (cuadros 43–185 del reel)
7. **Ritmo**: una tarjeta nueva **cada 2 cuadros (12/s)**, corte seco (sin escala ni desliz), sin borde ni sombra. 16 tarjetas en
   1.3 s; luego la composición se queda fija ~2 s.
8. **Posiciones**: mitad inferior (y 0.50–1.0), la cara libre. Cada tarjeta cae lejos de la anterior. **Dos fases**: 8 chicas
   (0.26×0.19 del cuadro, BN) y 8 grandes (0.36×0.27, color) que las tapan; final ≈ mosaico 2×3 con restos de las chicas en las
   rendijas. Rectángulos exactos en `references/analisis.md`.
9. **Capas**: sobre la cabeza parlante cada nueva va encima. En el collage sobre negro el tercer golpe entra **detrás** (`z` menor).
10. **Collage sobre negro**: 6 recortes de UNA pintura a distinto zoom, en 4 golpes en 5 cuadros (1, 1, 2, 2) y quietos 57 cuadros.
    Frase serif blanca de 3 líneas: x 0.12, base y 0.648, paso 0.037, cuerpo 0.036, espacio ancho entre palabras (0.4 em),
    palabras en los cuadros 0, 5, 14, 25, 33, 39, 46 (~3/s), encima de las tarjetas.
11. **Subtítulo** de la cabeza parlante: sans Medium negra (#0b0b0b), cuerpo 0.023 H, 1–2 líneas de 2–4 palabras, centrada en
    x 0.26 (a la izquierda de la cabeza), base y 0.418, paso 0.0234; cambia por frase (cada 20–35 cuadros) y puede entrar ya sobre
    la última imagen de la ráfaga.

## Técnica → EDL

| Técnica | Cómo se pide |
|---|---|
| Ráfaga de caras | plano `{"scene":"tc_rafaga_caras","dur":38,"imgs":[...],"durs":[3,2,...],"ojos":[0.49,0.288],"alto_cara":0.155,"fantasma":[2,7,...],"fondo":{"giro":20,"zoom":0.12},"fondo_inicial":{"src":"cabeza.mp4","in":0.6},"ventana":{"ancho":0.82,"arriba":0.16,"abajo":0.48},"looks":[null,"bw"],"grano":0.05,"nitidez":0.6}` |
| Texto fijo a dos columnas | GFX global `{"type":"tc_palabras","modo":"columnas","start":0,"dur":39,"over_finish":true,"palabras":[{"w":"Con","f":0,"col":0,"lin":0},...],"x_izq":0.124,"x_der":0.870,"y0":0.480,"paso":0.0585,"size":0.064}` |
| Tarjetas en posiciones medidas | GFX del plano `{"type":"tc_tarjetas","tarjetas":[{"src","f","x","y","w","h","z","look":"bw","recorte":[cx,cy,zoom]}]}` |
| Tarjetas repartidas solas | `{"type":"tc_tarjetas","auto":{"srcs":[...],"n":16,"cada":2,"zona":[0,0.5,1,1],"evitar":[x0,y0,x1,y1],"tam":[[0.26,0.19],[0.37,0.27]],"fases":2,"looks":["bw",...]}}` |
| Collage sobre negro | plano `{"src":"black"}` + `tc_tarjetas` con la misma pintura y `recorte` distinto por tarjeta + `tc_palabras` `"modo":"parrafo","lineas":[[["Porque",0],["querer",5]],...]` |
| Subtítulo junto a la cabeza | GFX global `{"type":"tc_subtitulo","start":39,"frases":[{"t":"línea 1\nlínea 2","f":0,"hasta":35}],"x":0.26,"y0":0.418}` |
| Opcionales (no son del reel) | `tc_tarjetas`: `"entrada":"escala"`, `"borde":0.004`, `"sombra":0.006`; `tc_rafaga_caras`: `"enderezar":1` |

`reparte(n, zona, evitar, tam, semilla, fases)` también se puede importar en `build_edl.py` para fijar el reparto y retocarlo a mano.

## Receta

1. **Cabeza parlante** vertical u horizontal (plano medio, sentado). Mide sus ojos y alto de cara con MediaPipe (o usa los valores de la regla 2)
   y pásalos como `ojos`/`alto_cara`: así la ráfaga «sale» de su cara.
2. **Ráfaga**: 15 retratos de frente o 3/4 (Met / Cleveland CC0 / Rijksmuseum / Wikimedia PD), caras ≥ 120 px. Ordénalos
   alternando claro/oscuro; 2 en BN. Texto: frase propia de 6 palabras repartida izq/der.
3. **Pila**: 8 fotos BN + 8 color; rectángulos medidos (`PILA` del ejemplo) o `auto` con `evitar` = caja de la cara.
4. **Collage negro**: una pintura con varias zonas legibles y 6 `recorte` distintos (detalle con zoom 3–4, general con 1.2).
5. Stills en 0, 7, 20, 41, 58, 74, 126, 185; luego hoja de contacto; un solo render con `nice`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- Cómo pedirlo: `python3 build_edl.py` escribe el 9:16 medido (`edl.json`, 1080×1920) y `--formato 16:9` escribe `edl_169.json` (1920×1080). En un EDL propio: `"w"`/`"h"` o `"formato": "16:9"`.
- En horizontal los TAMAÑOS (alto de cara, ventana, letra, interlínea) se miden sobre una caja 9:16 de alto 1.44 × alto del cuadro (875×1555): la cara mide 0.155 × 1555 = 241 px y su tarjeta 717×995, entera dentro del cuadro. Las POSICIONES (`ojos`, `x_izq`, `x_der`, `y0`, `x`, `y`) siguen siendo fracción del cuadro.
- `tc_rafaga_caras` 16:9: `ojos [0.5, 0.30]`; el texto serif flanquea la tarjeta: `x_izq 0.215`, `x_der 0.785`, `y0 0.47` (letra 0.064 → 99 px).
- `tc_tarjetas` manuales (medidas en 9:16): fuera del 9:16 conservan su proporción — el centro queda en su fracción del cuadro y el tamaño sale de la caja 9:16 × `"escala"`. Con `"base": "cuadro"` (y siempre en `auto`) `x, y, w, h` son fracción del cuadro real.
- Pila sobre la cabeza en 16:9: usa `auto` con tarjetas verticales repartidas a lo ancho — `n 20`, `zona [0, .46, 1, 1]`, `evitar [.36, 0, .64, .56]`, `tam [[.125, .30], [.19, .44]]`.
- Collage negro en 16:9 (`base: "cuadro"`): `[.40,.30,.20,.40]`, `[.62,.58,.17,.25]`, `[.16,.10,.17,.38]`, `[.22,.72,.40,.25]`, `[.30,.08,.37,.21]`, `[.72,.06,.145,.32]`; párrafo en `x 0.07, y0 0.555`.
- `tc_subtitulo` 16:9: `x 0.2, y0 0.30, size 0.03, paso 0.03` (47 px; con 0.023 queda demasiado chico en un cuadro de 1920).

## Pieza completa: cabeza parlante con capítulos (60–90 s)

La referencia dura 88.5 s y la ráfaga es solo su arranque: a los 7.75 s baja de 12 imágenes por segundo a **una idea cada 3–12 s**. Estructura medida:

| Tramo | % de la pieza | Qué se ve | Con qué se arma |
|---|---|---|---|
| Gancho | 0–9 % | Match cuts, ráfaga de tarjetas y collage | las técnicas de esta skill |
| Contexto | 9–17 % | Presentador y 2 tarjetas que se suman | tarjetas con `f` propio, una cada 2–5 s |
| Problema | 17–32 % | Lámina de color con imágenes alternadas, una tarjeta, un plano a cuadro completo | `pc_zigzag`, `pc_tarjeta` (`portadas-y-cierres`) |
| Consecuencia | 32–50 % | Presentador con pila que crece de 1 a 3 y luego 3.6 s limpio | pila lenta |
| Giro | 50–62 % | Fondo negro o de color, palabra gigante que se releva | `pc_tarjeta`, `te_escalera` (`texto-y-escena`) |
| Solución | 62–88 % | Dos pilas sucesivas sobre el presentador | pila lenta |
| Prueba | 88–95 % | Recorrido de pantalla con una palabra por golpe | `is_trama` (`interfaz-simulada-recorrido`) |
| Cierre | 95–100 % | Presentador limpio, frase final | sin insertos |

- **Pila lenta**: 1–3 tarjetas de 28–55 % del ancho en la mitad baja; entran en seco al ritmo de la idea, se quedan y se vacían **juntas**.
- **Alterna** presentador y lámina a fondo pleno cada 4–15 s; el subtítulo cambia de color según el fondo.
- **Limpia antes del giro**: 3.6–4.7 s sin insertos antes de la frase importante y al final.

## QA

- Ojos de todas las caras en el mismo punto (hoja `--every 1` del tramo): si una salta, revisa `_cache_caras.json` (borra su
  entrada para volver a detectar) o cambia la imagen; sin cara detectada el plugin la centra sin alinear y lo avisa.
- Ningún texto encima de la cara; el serif de la ráfaga no se mueve entre cortes.
- La pila no tapa la cara; la composición final es legible (6 imágenes grandes, sin huecos grandes de fondo).
- HyperFrames: `measure energy REF.mp4 TUYO.mp4` (r ≥ 0.85, lag 0) y `measure look --compare`.
- Créditos de cada imagen en `CREDITS.md`; nada de fotogramas de películas con copyright ni personas reales del reel.

## Versión AI Lab School

- Texto de la ráfaga en **Montserrat** (`"fuente": "Montserrat-ExtraBold.ttf"` en `tc_palabras`), blanco con UNA palabra
  clave en naranja **#ff7a1a** (pon esa palabra en un `tc_palabras` aparte con `"color":"#ff7a1a"`). Es el único título en pantalla
  y solo va en el gancho.
- Retratos: pinturas y fotos PD de personas trabajando, aprendiendo, inventando; la última cara de la ráfaga corta al presentador
  (Hugo o Erick) con su cara en el mismo punto.
- Pila: capturas de herramientas de IA, cursos y resultados de alumnos (propias), fondo negro o la cabeza parlante; sin zooms
  repetidos (las tarjetas entran en seco).
- Subtítulo en Montserrat SemiBold negro o blanco según el fondo.
- Cierre: CTA de **comentar** una palabra clave y **seguir** la cuenta.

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
