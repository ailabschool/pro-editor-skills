---
name: subtitulado-luminoso
description: "Úsala para poner por código la capa luminosa de un clip de podcast o entrevista desde el palabras.json de la voz: subtítulo palabra por palabra con halo, palabra clave neón gigante, pastel con porcentajes, guías, tarjetas, rótulo de nombre y logo, en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtitulado luminoso (capa gráfica de podcast)

Estilo medido cuadro por cuadro en un reel de referencia (clip de podcast, 41.7 s, 1080×1920, 30 fps) y reconstruido
con sus tiempos en un ejemplo propio de 18 s («Taller abierto»). La conductora está filmada (un tercio de la pieza, como en el reel) y la mesa general se arma por capas.
La idea: el fondo es gris oscuro y desaturado con viñeta fuerte, y **todo lo que importa brilla** encima: el
subtítulo blanco con halo, una palabra roja neón enorme cuando se dice la idea clave y gráficos blancos/rojos que
flotan en el tercio superior vacío del plano general.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/subtitulado_luminoso`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Plugin | `scripts/kit/fx/sl_subtitulado_luminoso.py`: GFX `sl_capa`, SHOTS `sl_estudio` y `sl_plato`, POST `sl_etalon`, `sl_destello` |
| Fuentes OFL | `scripts/kit/fonts/` (Inter, Montserrat) y `scripts/kit/fonts/sl/` (Fraunces Italic, IBM Plex Mono) |
| Ejemplo (18 s, 540 cuadros) | `scripts/examples/subtitulado_luminoso/build_edl.py`; los dos planos del estudio, en `estudio.py` |
| Armar el estudio con tus fotos | `scripts/examples/subtitulado_luminoso/hacer_estudio.py` |
| Versión AI Lab School (7 s, 9:16 y 16:9) | `scripts/examples/subtitulado_luminoso/build_edl_ailab.py` |
| Render con color exacto | `scripts/examples/subtitulado_luminoso/render.py` |
| Mediciones y paridad | `references/analisis.md`, fichas por técnica en `references/escenas.md` |

```bash
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
cd <skill>/scripts/examples/subtitulado_luminoso
python3 build_edl.py                                         # edl.json + palabras.json
python3 ../../kit/proedit.py edl.json --still 105 prueba.png # un cuadro
python3 render.py edl.json salida.mp4                        # video (≈2 min en 2 núcleos)
python3 build_edl_ailab.py && python3 render.py edl_ailab.json ailab.mp4
python3 build_edl_ailab.py 169 && python3 render.py edl_ailab_169.json ailab_169.mp4
```
Usa `render.py` y no `proedit.py edl.json out.mp4`: el motor codifica sin `-sws_flags accurate_rnd+full_chroma_int`
y mete un tinte verde de +3 en los grises, lo que en este estilo casi gris dobla la saturación medida.

## Reglas medidas (1080×1920; tamaños en fracción del ALTO, x del ancho)

**Subtítulo**
- Frases de 1 a 6 palabras (media 3), maquetadas completas y centradas desde la primera palabra. Cada palabra aparece
  EN SU LUGAR al decirse: fundido de **5 cuadros** con desenfoque de 0.0045 H a 0, sin escala. La frase se corta en
  seco cuando empieza la siguiente.
- Inter 600 a **0.0285 H** (55 px), blanco #f6f6f6, línea en **y 0.654** (plano general) o **0.71** (plano de la persona, debajo de la boca y del rótulo).
- Halo: `[[0.5, 0.004], [2.5, 0.022]]` (alfa 0.33 a 2 px, 0.19 a 10 px, 0.05 a 45 px).
- Acentos en serif cursiva negrita (Fraunces Italic 72/800) ×1.06. Palabra roja dentro del subtítulo: #ff2a2a con halo rojo.
- En el plano general sin gráfico la frase sube a **y 0.39–0.44** y va con el "mundo"; modos `repartida` (palabras en
  columnas iguales de 0.12 a 0.88 W) y `abierta` (espacios de 0.78 em).

**Palabra clave roja neón**
- Fraunces Italic 144/900 a **0.085–0.10 H**, núcleo **#fb0102**, halo #d80000 `[[0.45,0.004],[0.7,0.022],[0.9,0.06]]`.
- Entra de golpe con barrido horizontal (desenfoque direccional + franjas desplazadas) de **4 cuadros**, el cuadro
  de la palabra dicha; por palabras cada 5 cuadros. Sale en 2–5 cuadros. En y 0.41–0.43, delante de la frase alta.
- Va delante de las tarjetas de imagen (`z: 2`) o detrás de la tarjeta-documento (`detras: true`).

**Gráficos** (pastel #fc2e2f / blanco #f7f7f7, líneas 0.0026 H, etiquetas serif cursiva 0.0289 H)
- Pastel r **0.0885 H** en (0.519, 0.3035): disco gris que se aclara en 12 cuadros, sector rojo que barre en horario
  desde las 12 en 20 cuadros ease-out, "80%" a los 13 cuadros y "20%" a los 33. Halo rojo muy ancho `[[0.25,0.02],[1.0,0.09]]`.
  Porcentajes animados: 0.4 %/cuadro con `{v}` en la etiqueta.
- Guía en codo: se dibuja en 12–14 cuadros; etiqueta con desenfoque (lenta 18 cuadros o rápida 4).
- Tarjeta-documento: 0.474 W, arriba en 0.12–0.13 H, radio 0.016 H, rayado cada 4.5 px, fundido inferior desde 60 %,
  10 renglones #3b3b3b cada 0.028 H a 3.2 cuadros por renglón.
- Resaltado: caja #e73040 que barre en 11 cuadros detrás de una palabra serif cursiva blanca de 0.060 H.
- Tarjeta de video: 0.60 W, alto 0.34 H con fundido desde 48 %, radio 0.022 H, borde blanco que se dibuja en 10 cuadros.
- Logo luminoso: placa gris translúcida 0.80 W × 0.105 H con logotipo genérico + nombre en gris muy oscuro (4 cuadros).
- Rótulo: barra #e12326 de 8 px en x 0.203 de y 0.4625 a 0.588; mono mayúsculas a 0.0258 H (nombre) y 0.0172 H
  (cargo) en x 0.2565. El cargo se decodifica desde el cuadro 0 (9 cuadros), la barra nace en el 3 y crece en 5, el
  nombre empieza en el 5 (10 cuadros).

**Fondo y cámara**
- Plano general: dos personas chicas (0.15 H) ante una mesa larga, casi en silueta, sobre un ciclorama gris con el piso encendido
  (`sl_estudio`); tercio superior libre para gráficos. Si solo tienes un video, `sl_plato` lo pone chico abajo al centro.
- Plano medio: una persona de medio cuerpo que llena el cuadro, micrófono en primer término, fondo gris liso y clave baja.
- Etalonaje (`sl_etalon`, `pre: true`): saturación 0.45, ganancia 0.78, viñeta lateral 0.38, caída a negro de y 0.64 a 0.86.
- Cada plano general se ALEJA con ease-out (el original, 1.38→1.0 en 4.6 s; el ejemplo, 1.26→1.0) y los gráficos del mundo se
  alejan con él (`zoom` de la capa, un poco menos: 1.20→1.0); subtítulo bajo y rótulo quietos.
- Destello cálido en los cortes del plano general: 2 cuadros antes (0.045, 0.37) y 4 después (0.95, 0.90, 0.25, 0.08).

## El estudio: de dónde sale el fondo

La mitad de este estilo es una toma nítida de estudio. Tres caminos, del mejor al más rápido:

1. **Tu grabación** (el camino del ejemplo, función `persona` de `estudio.py`): fondo gris liso a 2–3 m, una luz grande de lado, la persona con ropa oscura. Va directo como plano (`src`) con `sl_etalon`.
2. **Fotos por capas** (`sl_estudio`, solo para la mesa general): recortes con transparencia que la escena ilumina, mueve por capas y apoya en su piso. Funciona con fotos de stock y no pide cámara.
3. **Un video cualquiera, chico** (`sl_plato`): sirve de apoyo; si el video es viejo o borroso, se nota.

```json
{"scene": "sl_estudio", "plano": "general", "dur": 138, "zoom": [1.26, 1.0], "piso": 0.612, "capas": [
  {"src": "src/izquierda.webp", "x": 0.225, "y": 0.618, "alto": 0.15, "vaiven": 0.5, "refleja": 0.5},
  {"src": "src/derecha.webp",   "x": 0.775, "y": 0.618, "alto": 0.15, "vaiven": 0.45, "refleja": 0.5},
  {"src": "src/mesa.webp",      "x": 0.5,   "y": 0.622, "alto": 0.13, "z": 0.55, "refleja": 0.4}]}
```

- `x`, `y`: dónde se apoya la base de la capa; `alto`: fracción del cuadro; `z` 0–1: cuánto se mueve con la cámara; `vaiven` grados y `respira` fracción: vida mínima (0.5° y 0.002; más se ve de títere); `luz`: ganancia de la capa; `refleja` 0–1: sombra en el piso.
- `zoom` va en la escena, no en `cam`: así cada capa se dibuja nítida a su tamaño. `plano: "medio"` cambia el fondo a gris liso; `lado` mueve la luz.
- `estudio.py` ya trae los encuadres `general` y `persona` (filmada), y `medio` con foto por si no tienes clip, para 9:16 y 16:9.
- **Con tus fotos**: pon `mesa.jpg` (dos personas sentadas de perfil) y `persona.jpg` (medio cuerpo) en una carpeta y corre `python3 hacer_estudio.py carpeta` (pide mediapipe). El contorno del micrófono y las patas de las sillas están trazados sobre las fotos del ejemplo: con otras hay que ajustarlos o dejar `micro.webp` como viene.
- **No pongas palabras en boca de nadie**: con fotos de stock la voz es fuera de cuadro y el rótulo nombra al programa, no a la persona.

## Técnica → función / EDL

| Técnica | En el EDL |
|---|---|
| Subtítulo desde la voz | `gfx: [{"type":"sl_capa","start":0,"dur":N,"palabras":"palabras.json","frases":[...],"cursiva":[i],"rojas":[i]}]` |
| Palabra clave neón | elemento `{"tipo":"clave","texto"|"palabras","f0","f1","x","y","alto","z"/"detras","contorno"}` |
| Pastel | `{"tipo":"pastel","f0","f1","x","y","r","rojo":[[cuadro,%,curva]],"etiquetas":[{"de","texto","f","dx","dy"}]}` |
| Guía en codo | `{"tipo":"guia","f0","dibujo","puntos","texto","f_texto","tx","ty"}` |
| Tarjeta-documento | `{"tipo":"documento","f0","x","y","w","h","lineas","f_lineas","cada","estilo":"papel"|"texto"}` |
| Resaltado | `{"tipo":"resaltado","texto","f0","x","y","alto","barrido"}` |
| Rótulo | `{"tipo":"rotulo","f0","f1","nombre","cargo","x","y0","y1","tx"}` |
| Tarjeta de video/foto | `{"tipo":"imagen","src","in","f0","f1","x","y","w","h","fundido"}` |
| Logo genérico | `{"tipo":"logo","texto","f0","f1","x","y","w","h"}` |
| Alejamiento del mundo | `"zoom":[{"f0","f1","s":[1.38,1.0]}]` en la capa + `"cam":{"s":[1.38,1.0],"ease":"out","auto_blur":false}` en el plano |
| Fichas de iconos detrás de la palabra clave | `{"tipo":"fichas","lista":["duda","lista","palomita"],"f0","f1","x","y","alto","separa","inclina","z":-1}`; iconos: `lapiz play chat codigo duda lista palomita` o 1–2 letras |
| Remate en cursiva grande que crece | frase con `"px": 0.047, "crece": [0.97, 1.05]` y todas sus palabras en `cursiva`; debajo, otra frase con `"px": 0.025` (pueden convivir) |
| Cierre | plano negro con `"tin": {"type":"tg_quemado","frames":7,"negativo":0}` y dos frases centradas |
| Estudio por capas | `{"scene":"sl_estudio","plano","zoom","capas"}` (arriba) |
| Plató, etalonaje, destello | `{"scene":"sl_plato","src"}`, `post: [{"type":"sl_etalon","pre":true}, {"type":"sl_destello","start","curva"}]` |

Los cuadros de los elementos son **globales** (la capa empieza en 0). `palabras` acepta la ruta a un JSON
`[{"w","s","e"}]` (faster-whisper con `word_timestamps=True`) o la lista directa; `t0` resta segundos y `f0` suma cuadros.
Sin `frases`, la capa corta sola cada 4 palabras o en pausas de más de 0.35 s.

## Receta
1. Transcribe la voz con faster-whisper y guarda `palabras.json`.
2. Elige qué planos son "generales" (`sl_plato` o tu material con `sl_etalon`) y cuáles "medios".
3. Divide en frases de 1–6 palabras (corta en la puntuación) y marca 1–2 acentos en cursiva por frase como máximo.
4. Una palabra clave neón por idea (cada 4–8 s), en el cuadro exacto en que se dice; nunca dos a la vez.
5. Pon los gráficos solo en planos generales, en el tercio superior, y que aparezcan 0.3–1 s ANTES de la palabra que
   explican (el pastel del original aparece a los 0.7 s y la guía con "humano" a 1.5 s).
6. Copia la cámara de cada plano general a `zoom` de la capa.
7. Revisa con stills (`--still N`) y renderiza con `render.py`.

## QA
- Ninguna palabra del subtítulo se mueve al entrar otra (la frase se maqueta completa).
- Halo del subtítulo visible pero sin lavar: a 20 px del borde el fondo sube ≈ +20 niveles.
- La palabra roja se lee: el núcleo #fb0102 destaca sobre el halo (si se ve un borrón, baja el primer término del halo).
- Las personas del plano general se leen como personas a tamaño de celular: cabeza, brazo en la mesa, silla.
- El fondo queda gris oscuro casi neutro (saturación HyperFrames ≈ 0.1) y negro abajo del subtítulo.
- Logos y nombres inventados; nada de marcas reales ni de las personas del original.
- Paridad con HyperFrames: `measure look REF --compare TUYO` (luma 0.98) y `measure energy` (r 0.76, lag 0).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulado-luminoso.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- **Cómo pedirlo:** `python3 build_edl.py` → `edl.json` (9:16, el medido); `python3 build_edl.py --formato 16:9` → `edl_169.json`.
  Marca: `build_edl_ailab.py` (9:16) y `build_edl_ailab.py 169` (16:9). `render.py` toma el tamaño del EDL (`"w"`/`"h"`).
- **Tamaños:** las medidas son fracción del ALTO de un 9:16. En horizontal `sl_capa` dibuja con unidad = alto × `"escala"`
  (1.6 en 16:9, 1.25 en 1:1 si no la pones; 1 en vertical): subtítulo 0.0285 → 49 px en 1080 de alto, misma lectura
  respecto al lado corto. `px`, `alto`, `r`, halos y grosores NO se cambian; las `x`/`y` siguen siendo fracción del cuadro.
  Un EDL que fija `estilo.sub_px` se toma como calibrado a mano (así está `edl_ailab_169.json`) y no se escala.
- **Composición 16:9** (función `a_169` de `build_edl.py` y `estudio.py`): la mesa va a la derecha (centro x 0.71, piso en y 0.74),
  la persona del plano medio también (x 0.80, el micrófono cruza hacia ella) y la zona de gráficos, que en vertical vive en el tercio
  de arriba (centro x 0.5, y 0.30), pasa a la izquierda con centro (0.27, 0.40): `x' = 0.27 + (x − 0.5)·0.506`,
  `y' = 0.40 + (y − 0.30)·1.6`, anchos de tarjeta × 0.506 y altos × 1.6. Subtítulo en y 0.86; frases «mundo» y
  «repartida» dentro de la zona de gráficos; rótulo abajo a la izquierda (x 0.06, barra y 0.50–0.70); remate a la izquierda (x 0.27, y 0.66).
- **Por defecto en 16:9** (sin tocar el EDL): `sl_plato` usa material 0.42 del ancho centrado en y 0.60 y piso en 0.74;
  `sl_etalon` oscurece de y 0.78 a 1.0; el subtítulo sin `y` cae en 0.84.
- Un EDL vertical renderizado tal cual a 1920×1080 se lee, pero conserva sus posiciones: pásalo por `a_169`.

## Versión AI Lab School
Preset `"preset": "ailab"` en la capa (ejemplo: `build_edl_ailab.py`, 7 s vertical; `169` para 16:9):
- Subtítulo en **Montserrat SemiBold** blanca con el mismo halo; acentos en **Montserrat ExtraBold Italic**.
- Palabra clave en **naranja #ff7a1a** neón (Montserrat Black Italic, halo #f05a00) en lugar de rojo.
- Pastel blanco/naranja, porcentajes naranja, rótulo con **barra naranja** y texto en Montserrat SemiBold.
- Se alimenta del `palabras.json` de la voz (en el ejemplo `palabras_ailab.json`, formato faster-whisper).
- Título en pantalla SOLO en el gancho (la palabra clave naranja de los primeros 1.5 s); un solo alejamiento (sin
  zooms repetidos); cierre con CTA de comentar y seguir ("Comenta IA y síguenos para aprender más", con "IA" en naranja).
- Paleta: naranja #ff7a1a, negro y blanco. En 16:9 sube el subtítulo a `sub_px` 0.042 y los gráficos van a la izquierda.

## Limitaciones conocidas
- La serif cursiva libre (Fraunces) es ~10 % más ancha que la del original a igual alto.
- **Alterna**: gráfico 1–3 s, persona 0.7–1.6 s. Que entre antes del segundo 3 y que cierre ella. Con luz `sl_etalon` (saturación .62, ganancia 1.0–1.2: que la cara se vea en celular; tercio de abajo en negro).
- Con fotos la persona respira y el micrófono se mueve por capas, pero **no habla ni gesticula**: el plano medio aguanta 1.5–2 s. Para planos más largos graba video.
- El recorte del pelo es bueno sobre gris oscuro; sobre un fondo claro se notaría la orilla.

## Errores comunes

| Se ve así | Es por esto | Corrígelo así |
|---|---|---|
| El plano general se siente vacío | Gráficos y mesa del mismo tamaño, o mesa muy chica | Personas a 0.15 H y un solo gráfico grande arriba (pastel r 0.0885, tarjeta 0.47–0.64 W) |
| Se ve la base cortada de la persona | `alto` chico: la foto termina antes del fundido a negro | En el plano medio la base debe quedar abajo de y 0.86 (9:16) o fuera del cuadro (16:9) |
| La persona parece títere | `vaiven` arriba de 1° o `respira` arriba de 0.004 | Baja los dos; en el medio, solo `respira` |
| No se distingue la «h» cursiva | Fraunces con el eje Wonky en 1 | Ya va en 0; no lo cambies |

## Qué cambió (25 dic 2026)

- Ejemplo nuevo: estudio nítido por capas en lugar de un inserto chico de archivo de los 50; guion nuevo con cierre.
- Nuevos: escena `sl_estudio`, `fichas` de iconos, frase que `crece`, cierre con quemado; destello con manchas naranjas y rojas; letra cursiva más legible.
- Medido contra el reel: luz media 43 (reel 44), movimiento por cuadro en la mediana 0.53 (0.53), cortes y destellos 20 en 18 s (15 en 20 s).
- El 80/20 se dice como consejo («Por cada hora de leer, practica cuatro.»), no como dato; el destello es rojo (`"tono": "rojo"` en `sl_destello`), sin amarillo.
- La conductora es una persona filmada en cuatro planos (entra al segundo 3, no al 4.6) y la tarjeta trae una toma, no una foto. Los clips se bajan con `material.py`.
- **Lo que sigue por debajo del reel**: allá la persona dice el texto y los labios coinciden; aquí escucha y la voz va fuera de cuadro.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la persona hablando, sin gráficos, dos segundos; después, regresa a la cara antes del siguiente gráfico. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** El dato que se dijo en la plática, a pantalla.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 38, "sufijo": "%", "texto": "ya cambió *cómo trabaja*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "grafica": "anillo", "piel": "subtitulado-luminoso"}
   ```
2. **Lista.** Las ideas del episodio, una por una.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Lo que *dijo*", "puntos": ["Empieza chico", "Mide todo", "Enseña a otro"], "piel": "subtitulado-luminoso"}
   ```
3. **Cierre.** Cierre del clip con el mismo resplandor.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Episodio *completo* en el perfil", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "subtitulado-luminoso"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "subtitulado-luminoso", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua subtitulado-luminoso
python3 scripts/kit/bloques.py --combina subtitulado-luminoso
```

- **Pega directo con**: `ai-lab-school`, `frase-apilada-tipografias`, `recomendacion-dia-n-cartel`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `montaje-palabra-centrada-viaje`, `subtitulo-palabra-detras`, `cinematographic-text`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
