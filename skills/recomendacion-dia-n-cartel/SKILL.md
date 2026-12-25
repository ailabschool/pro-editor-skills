---
name: recomendacion-dia-n-cartel
description: Úsala para editar por código un reel «recomendación del día N» (película, libro, herramienta), con gancho en ráfaga de planos de 3 cuadros y título palabra por corte, tarjeta «DÍA N» sobre retícula, tarjeta con cartel y fotogramas con subtítulo serif amarillo por bloques; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Reel «recomendación del día N» con tarjeta y cartel

Estilo medido cuadro por cuadro en el reel de Instagram DPr3iaLjNdA (1080×1920, 24 fps, 93.6 s) y reconstruido con el
motor `proedit` + el plugin `rd_recomendacion_dia`. La reconstrucción (23.4 s) corta en los mismos cuadros que el original
y HyperFrames mide movimiento r = 0.81 con desfase 0 (mean_ratio 0.92). Solo visual: la voz y la música van aparte.

**La idea**: una serie diaria («día 6 de recomendar…»). Tres segundos de imágenes de la obra a toda velocidad con una
promesa grande, una tarjeta que dice qué día es y de qué serie, el cartel de la obra, y después la obra misma a pantalla
completa mientras un subtítulo pequeño va diciendo la frase de la voz. El subtítulo es chico a propósito: manda la imagen.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/recomendacion_dia`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
- `scripts/kit/proedit.py` (motor EDL → MP4), `scripts/kit/fx/rd_recomendacion_dia.py` (plugin), `scripts/kit/fonts/`
  (Montserrat y `rd/`: Roboto Serif 75/460, Fraunces Italic, Anton, todas OFL).
- `scripts/examples/recomendacion_dia/`: `build_edl.py` (genera `edl.json` y `edl_ailab.json`), `hacer_cartel.py` (dibuja el
  cartel por código), `src/` (12 tramos + la ráfaga de una película de dominio público, 4 MB) y `CREDITS.md`.
- `references/analisis.md` (todas las medidas y la tabla de paridad), `references/escenas.md` (ficha por técnica con sus
  parámetros), `references/EDL.md` (formato del motor).

## Reglas medidas (no las cambies sin motivo)

**Estructura** (cuadros a 24 fps)
1. **Gancho, 0–75**: 25 planos de **3 cuadros** cada uno, todos de escenas distintas. El título se arma una palabra por corte.
2. **Segunda frase, 75–139**: dos planos (23 y 41 cuadros) con una frase de dos líneas.
3. **Tarjeta «DÍA N», 42 cuadros.** A partir de aquí ya no hay título, solo subtítulo.
4. 6–10 planos de la obra, luego la **tarjeta del cartel, 108 cuadros**, luego el resto de planos.
5. Cierre: repite el plano de la segunda frase del gancho para que el bucle empate.

**Cortes**: todos secos. Planos del cuerpo de **1.0–1.6 s (mediana 31 cuadros)**, entre 0.5 y 3.9 s. Solo las dos tarjetas
entran con fuga de luz (10 y 8 cuadros); salen por corte.

**Reencuadre**: recorte 9:16 a todo el alto del material apaisado, movido en horizontal (`cam.x`) para centrar al sujeto.
3 de cada 4 planos sin movimiento añadido; el resto, empuje lineal lento de **0.12 % por cuadro** (×1.03–1.09 por plano).
Sin etalonaje: `look: "none"` y acabado neutro.

**Título del gancho** (bloque centrado en y = 0.50)
- Línea 1: serif regular 0.027 H, amarillo #fbfa4e, 5–7 palabras, con **una palabra clave en negrita cursiva** al final.
- Línea 2: en el ejemplo, la misma serif a 0.036 H con la palabra clave en negrita cursiva (`"estilo": "serif2"`). El reel usa ahí
  una sans Black en mayúsculas de 0.0625 H (`"estilo": "grande"`, 0.8–0.9 del ancho): sigue disponible, pero solo si tu imagen aguanta
  un letrero encima; en serif chica manda la película.
- Línea 3: serif 0.023 H, 2 palabras.
- Resplandor amarillo #f2e500; sin caja ni contorno. Interlínea 0.93.
- Cada palabra entra por corte en un múltiplo de 3 cuadros, **ya en su posición final**. Cadencia del original:
  3 · 6 · 9 · 12 · 15 · 21 | 39 · 48 | 63 · 66. Segunda frase (0.036 H): 81 · 84 · 87 · 90 · 98 | 112 · 118 · 122.

**Tarjeta «DÍA N»**: fondo #1a1919, retícula cuadrada gris #363535 de 2 px cuyo paso va de 0.050 a 0.080 del ancho; texto
ultracondensado morado #ae74f8 que crece de 0.37 a 0.77 del ancho en 41 cuadros; etiqueta blanca serif encima, de
0.545 × ese ancho; todo **a doses** (12 imágenes por segundo); la retícula crece menos que el texto (paralaje).

**Tarjeta del cartel**: misma retícula (paso 0.053 → 0.056); cartel **2:3** que crece ×1.13 en 96 cuadros, lineal, a doses;
sombra suave, sin borde. En el reel va de 0.616 a 0.70 del ancho y el subtítulo cae encima; aquí, en vertical, va de 0.565 a 0.64 con
centro en y 0.44: termina en y 0.71 y el subtítulo (0.74) se lee sobre la retícula, nunca sobre el cartel.

**Subtítulo**: serif regular **0.022 H (42 px)**, amarillo **#f6d310**, sombra suave y ancha casi negra (0.30 del cuerpo; en el
reel es fina, pero sobre dibujos claros se pierde), una línea centrada en
**y = 0.74**. Por bloques: la frase corta completa (2–6 palabras, típico 4), **≈ 1 bloque por segundo**, corte seco. Los
bloques siguen a la voz, no a los cortes. Desde la primera tarjeta nunca hay un cuadro sin subtítulo.

## Técnicas → cómo se hacen

| Técnica | Pieza | Dónde |
|---|---|---|
| Ráfaga de 3 cuadros | 25 planos normales `dur: 3` | `build_edl.py`, bloque 1 |
| Título palabra por corte | GFX `rd_titulo` | `escenas.md` §2 |
| Tarjeta «DÍA N» | SHOT `rd_tarjeta_dia` | `escenas.md` §3 |
| Tarjeta del cartel | SHOT `rd_tarjeta_cartel` + `hacer_cartel.py` | `escenas.md` §4 |
| Subtítulo por bloques | GFX `rd_subtitulos` | `escenas.md` §5 |
| Fotograma 9:16 con o sin empuje | plano normal con `cam.x` y `cam.s` | `escenas.md` §6 |
| Fuga de luz suelta | POST `rd_fuga` | `escenas.md` §7 |

## Receta
1. **Material**: una sola obra con muchas imágenes distintas (película, grabación de pantalla de la herramienta, páginas del
   libro). Necesitas ~25 momentos para la ráfaga y 10–50 tramos de 1–2 s. Con película, usa solo dominio público o material
   con permiso, y anótalo en `CREDITS.md`. Recorta cada tramo con ffmpeg (ver `CREDITS.md` para el tratamiento) o deja el
   archivo apaisado completo y mueve `cam.x`.
2. **Guion en bloques**: escribe la voz y pártela en frases de 2–6 palabras. Con la voz grabada, saca los tiempos por palabra
   (faster-whisper) y pon cada bloque en el cuadro de su primera palabra.
3. **Título**: frase 1 en tres líneas (promesa · dos palabras grandes · remate) y frase 2 en dos líneas (el «pero»).
   Marca una palabra clave por línea serif.
4. **Cartel**: el mejor cartel es un cuadro de la obra a sangre con el título en serif: `python3 hacer_cartel.py` (cambia el clip, el
   cuadro y los dos textos de `cartel_pelicula`) o usa una imagen 2:3 propia.
5. **EDL**: copia `scripts/examples/recomendacion_dia/`, edita las listas de `build_edl.py` y corre
   `python3 hacer_cartel.py && python3 build_edl.py`.
6. **Revisa con cuadros sueltos** antes de renderizar: `python3 ../../kit/proedit.py edl.json --still 70 t.png` (título
   completo), `--still 160` (tarjeta), `--still 420` (cartel), y una hoja de la entrada de cada tarjeta:
   `--sheet h.jpg --range 136:152 --every 1`.
7. **Render**: `python3 ../../kit/proedit.py edl.json salida.mp4` (≈ 1 min por 23 s en 2 núcleos). Añade la voz y la música aparte.

## QA
- La ráfaga corta cada 3 cuadros exactos y no repite escena; ninguna palabra del título entra fuera de un corte.
- El título no pasa de 0.75 del ancho y no lleva mayúsculas pesadas encima de la película.
- El subtítulo cabe en una línea (≤ 0.75 del ancho), no tapa caras y no coincide con texto del cartel.
- La tarjeta del día sale por corte con el texto a ≈ 0.77 del ancho; el cartel vertical termina a ≈ 0.64, arriba del subtítulo.
- En los cuadros 2–3 de la fuga fuerte el cartel apenas se ve y en el cuadro 8 ya está limpio.
- Ningún plano del cuerpo dura menos de 12 cuadros ni más de 94; no más de 1 de cada 4 lleva empuje.
- Compara con la referencia: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (objetivo r ≥ 0.75, mean_ratio 0.8–1.25).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/recomendacion-dia-n-cartel.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- **Cómo pedirlo:** `python3 build_edl.py` → `edl.json` y `edl_ailab.json` (1080×1920, lo medido);
  `python3 build_edl.py --formato 16:9` → `edl_169.json` y `edl_ailab_169.json` (1920×1080). A mano: `"w"`/`"h"`.
- **Texto** (`rd_titulo`, `rd_subtitulos`): los `tam` no cambian; fuera de vertical se miden con lado corto × 16/9, así
  que en 1920×1080 dan los mismos píxeles que en 1080×1920 (serif 52 px, grande 120 px, subtítulo 42 px).
  El subtítulo baja de y 0.74 a **y 0.84** si no le pones `y`.
- **Tarjeta «DÍA N»:** `ancho` y `paso` de la retícula se multiplican por el lado corto (no por el ancho) y el centro
  sube a y 0.45: el texto llega a 832 px de ancho × ~680 de alto y deja libre el subtítulo.
- **Tarjeta del cartel:** el cartel 2:3 se ajusta al ALTO (llega al 70 % al final del empuje; `"alto"` lo cambia) y se
  centra en y 0.41, con el subtítulo debajo en vez de encima del cartel.
- **Planos de película:** en 16:9 el material apaisado entra completo: `cam.x` a 0 (lo hace `a_169`); en 9:16 sigue
  siendo el reencuadre lateral. Títulos del gancho en y 0.46 y CTA en y 0.36.

## Versión AI Lab School
`build_edl.py` genera también `edl_ailab.json` (vertical 9:16) con estos cambios:
- **Tipografía**: todo Montserrat (SemiBold para líneas y subtítulo, ExtraBold Italic para la palabra clave, Black para la
  línea grande y el «DÍA N», sin estirar).
- **Color**: naranja **#ff7a1a**, negro y blanco. Línea grande y «DÍA N» en naranja; lo demás en blanco con sombra negra;
  retícula #262626 sobre #0b0b0b; cartel en naranja/negro/blanco (`python3 hacer_cartel.py ailab`) con borde naranja de 3 px.
- **Título en pantalla solo en el gancho** (las dos frases de los primeros 5.8 s); después solo subtítulo blanco 0.021 H.
- **Sin zooms repetidos**: un único empuje en toda la pieza; los demás planos van fijos. Las tarjetas conservan su crecimiento.
- **Cierre**: último bloque de subtítulo con la llamada a la acción («Comenta CLASE y síguenos») y la marca en la línea
  grande naranja durante el último plano.
- Tema sugerido: «Día N · herramientas de IA», una herramienta o recurso por día, con grabación de pantalla o material
  de dominio público como imagen.

## Límites
- La fuga de luz es sintética (mancha y velo con la envolvente medida); la del original es una textura de película con
  rayones. Si tienes un clip de fuga real con licencia, ponlo en modo pantalla y quita `fuga` de la tarjeta.
- La fuente ultracondensada del original no es libre; se usa Anton estirada ×1.45.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la ráfaga del gancho; después, el cartel completo, quieto, un segundo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** Por qué verla, en tres golpes.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Tres *razones*", "puntos": ["Dura 90 minutos", "No explica de más", "El final"], "piel": "recomendacion-dia-n-cartel"}
   ```
2. **Dato.** La calificación, en grande.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 9.1, "sufijo": "", "texto": "de *diez*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "decimales": 1, "piel": "recomendacion-dia-n-cartel"}
   ```
3. **Cierre.** Qué sigue mañana.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "Mañana, día *dos*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "recomendacion-dia-n-cartel"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "recomendacion-dia-n-cartel", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua recomendacion-dia-n-cartel
python3 scripts/kit/bloques.py --combina recomendacion-dia-n-cartel
```

- **Pega directo con**: `transicion-rectangulos-revelado`, `ai-lab-school`, `subtitulado-luminoso`, `ojo-pez-texto-curvo`, `kinetic-typography-video-ensayo`.
- **Con puente**: `ensayo-visual-objetos-tipografia`, `cinematic-journal-handwriting`, `tecleo-matriz-de-puntos`.
- **Evita juntarla con**: `tinta-particulas-tipografia`, `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
