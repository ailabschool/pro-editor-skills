# Encargo: PARIDAD escena por escena con el video original (solo lo visual)

Original: <trabajo>/ref.mp4 (<ancho>x<alto>, <fps> fps, <duración> s). <descripción de una línea del estilo>.
Ya existe un análisis medido: <repo>/references/<id>/SINTESIS.md y segmentos/seg*.md.
Recortes y mediciones previas: <trabajo>/zoom/seg1..5/. Hojas de contacto a 12 fps: <trabajo>/sheets/s_NN.jpg (hoja NN = (NN-1)*2.5 s a NN*2.5 s).

Motor: <repo>/kit/proedit.py (EDL JSON -> MP4). Lee kit/EDL.md completo antes de empezar.
El usuario revisó una demo y dice que NO está al mismo nivel que el original. Ejemplos que menciona:
el inicio juega con algo tipo 3D con números y fórmulas saliendo, texto en un punto específico de la pantalla,
una imagen con tratamiento de collage, giros de imágenes en el resto del video, match cuts, animaciones.
Tu trabajo: que CADA escena de tu tramo quede al mismo nivel visual que el original: mismo encuadre, posiciones,
tamaños, curvas de movimiento, duración en cuadros, color, texturas y transiciones. El CONTENIDO puede (y debe)
ser otro: no copies personas, marcas, logotipos ni textos. Usa texto en español de largo parecido y "AI LAB" donde haya marca.

## Reglas de trabajo
- NO edites kit/proedit.py (otros agentes trabajan en paralelo). Todo lo nuevo va en TU plugin kit/fx/<grupo>.py
  (ver kit/fx/_ejemplo.py: SHOTS = escenas generadas completas, GFX = gráficos, TRANS = transiciones, POST = efectos por plano).
  Un SHOT de plugin puede hacer cualquier cosa (3D falso, partículas, collage, máscaras); úsalo sin miedo.
  Usa los helpers del motor vía PE (PE.grade, PE.text_rgba, PE.blit, PE.zoom_blur, PE.rot_blur, PE.dir_blur, PE.quad, PE.warp, PE.EASE, PE.font...).
  Si de verdad necesitas un cambio en el núcleo, descríbelo en tu informe; no lo hagas.
- Tu EDL va en <repo>/examples/paridad/<grupo>/ con un build_edl.py que lo genera. Las rutas a material relativas a esa carpeta
  o absolutas a <material>/ (12 clips 640x480 de dominio público + 6 imágenes; ver CREDITS.md ahí).
  Puedes generar material por código (fórmulas, retículas, partículas, fluidos, texturas, interfaces falsas) y puedes bajar
  material de dominio público extra de archive.org (máx. 5 min en eso; guarda en <material>/extra/ y anótalo en
  <repo>/examples/paridad/<grupo>/CREDITS.md). Nada de imágenes de personas reales reconocibles.
- La duración de cada plano de tu EDL = la del original en cuadros (tabla en SINTESIS.md / segmentos). Tu EDL arranca en el primer plano de tu tramo.
- La CPU tiene 2 núcleos y hay 7 agentes: renderiza solo cuadros sueltos (--still) y tramos cortos (--range); nada de renders completos salvo uno final de tu tramo con `nice -n 10 ... --crf 23`.

## Método por escena
1. Saca 3-6 cuadros del original a tamaño real en momentos clave (inicio, medio, final, cada cuadro de una transición):
   ffmpeg -v error -ss <t> -i <trabajo>/ref.mp4 -frames:v 1 o.png
2. Constrúyela. 3. Saca los mismos cuadros de la tuya (--still N, N = cuadro local de tu EDL).
4. Arma una comparación lado a lado (original | tuya), 960 px cada una, con etiqueta de tiempo, en <trabajo>/paridad/<grupo>/cmp_<escena>.jpg,
   y míralas TÚ con Read. Corrige hasta que coincidan composición, escala, movimiento, color y textura. Ve detalles: grosor de líneas,
   desenfoques, viñeta, profundidad, dónde está el texto, cuántos elementos hay, velocidad de entrada.
5. Para movimiento, compara tiras de cuadros consecutivos (ffmpeg -frames:v 8 -vf tile=8x1) del original y tuyas.

## Entregables
1. kit/fx/<grupo>.py (documentado en español, cada función con docstring de qué escena replica y parámetros medidos).
2. examples/paridad/<grupo>/build_edl.py + edl.json + CREDITS.md si bajaste material.
3. <trabajo>/paridad/<grupo>/cmp_*.jpg y un render final <trabajo>/paridad/<grupo>/<grupo>.mp4.
4. <repo>/references/<id>/escenas/<grupo>.md EN ESPAÑOL: por escena -> tiempo y cuadros, qué se ve (descrito por tipo,
   sin nombres), técnica (cómo se hace por código, con el fragmento de EDL), parámetros medidos, y estado de paridad:
   IGUAL / CASI (qué falta y por qué: p. ej. solo cambia el contenido) / FALTA. Al final, lista de técnicas reutilizables
   (nombre corto, para qué sirve, tipo de plugin y nombre de función) para convertirlas en skills.
Mensaje final: rutas + tabla de paridad (escena | estado) + cambios de núcleo que pidas. Presupuesto: 35 minutos de reloj.

## ADDENDUM: HyperFrames and the reverse-engineering tool (use them)
- HyperFrames v0.10.36 is installed: `cd <hyperframes> && npx hyperframes <cmd>` (Chrome is at /usr/bin/google-chrome).
  * Measure PARITY with numbers, not just by eye, and put the numbers in your escenas/<grupo>.md:
    - `npx hyperframes measure look <trabajo>/ref.mp4 --from A --to B --compare yours.mp4 --compare-start 0`  (brightness, contrast, saturation, warmth)
    - `npx hyperframes measure energy <trabajo>/ref.mp4 yours.mp4 --start A --yours-start 0 --seconds D`  (whether both move at the same moments)
    - `npx hyperframes measure cuts yours.mp4 --json` against the original's cuts (exact cut timing)
    - `npx hyperframes measure curve ...` (each element's ease and duration), `measure ink ...` (text size and position)
    - `npx hyperframes measure frames ... --events` for strips around each event.
  * You can also BUILD a scene in HyperFrames (HTML + CSS 3D + GSAP) when it is easier than numpy, for example a real 3D field of
    formulas and numbers with perspective, typography that animates letter by letter, or fake interfaces. Render it
    (`npx hyperframes render`, see `--help`) to MP4 and use it as `src` in your EDL, so it goes through the engine's look and finish.
    Projects go in <repo>/examples/paridad/<grupo>/hf/. Keep renders short (CPU).
- Output of the reverse-engineering video tool (rea-video) for the original: <trabajo>/rea/ → read VIDEO.md,
  video/timeline.md and video/rhythm.md for your range; shots/shot_XXX.jpg has keyframes for each shot. Use it as a second
  reference next to the earlier analysis.

## Formatos
Tu plugin debe componer bien en 16:9 y en 9:16, no solo en el formato del video de referencia: tamaños en fracción del
lado corto (`PE.corto(W, H)`) o ajustados al ancho (`PE.fit_w`), texto dentro de `PE.area_segura(W, H)` y, si hay que
recolocar elementos, ramifica con `PE.fmt(W, H)`. La paridad se mide en el formato del original; en el otro formato
revisa una hoja de cuadros y confirma que nada se corta ni queda minúsculo.
