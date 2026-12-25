---
name: montaje-documental-hipercorte
description: Úsala para editar por código un video con montaje de documental de hipercorte (archivo y stock en cortes de medio segundo, subtítulo mínimo palabra por palabra, destellos y negativos de 1 cuadro, retícula de losetas, campo 3D de fórmulas, collages, giros, match cuts, pantalla virtual 3D, HUD, cierre de marca), en 16:9 o 9:16, de guion o voz a MP4. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Montaje documental de hipercorte

Estilo medido cuadro por cuadro en un reel de referencia (16:9, 75.7 s, 137 planos) y reconstruido escena por escena; el kit lo compone también en 9:16. La reconstrucción, medida con HyperFrames contra el original, coincide en movimiento (r = 0.919, desfase 0), luma (×0.99), saturación (×0.99) y contraste (×0.88). Solo lo visual: voz, música y efectos de sonido llegan hechos o se hacen con otras skills.

Todo se edita con el motor de esta skill: un EDL en JSON → MP4.

```bash
K=<carpeta de esta skill>/scripts/kit
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
python3 $K/proedit.py edl.json --sheet hoja.jpg --every 4    # hoja de contacto (segundos)
python3 $K/proedit.py edl.json --still 120 cuadro.png        # un cuadro a tamaño real
python3 $K/proedit.py edl.json salida.mp4                    # render (~25 cuadros/s en 2 núcleos)
```

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene en el paquete. Si faltara algo, `python3 scripts/kit/material.py scripts/examples/demo-hipercorte` lo regenera o lo vuelve a bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/demo-hipercorte`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué leer según la tarea

| Necesito… | Lee |
|---|---|
| Escribir el EDL (planos, cámara, looks, transiciones, gráficos, subtítulo, plugins) | `references/EDL.md` |
| Una escena concreta (apertura con campo 3D de fórmulas, tarjeta CRT, zambullida con contador, tarjetas sobre túnel, split-flap, marca con puntos, símbolo que gira, pantalla virtual 3D, muro de tarjetas, muro duotono con recortes, match cut de círculos, tarjeta con esquinas, HUD, tablero, cierre) | `references/catalogo-escenas.md`, y el detalle del tramo en `references/escenas/<tramo>.md` |
| El subtítulo que se arma palabra por palabra y la línea de énfasis | `references/subtitulo.md` |
| Destellos, negativos, losetas 8×4, empujes, ráfagas, tinta, pixelado | `references/transiciones.md` |
| Color por plano, duotonos, viñeta, acabado | `references/look-y-acabado.md` |
| Cámara sobre fotos y capturas, tarjetas inclinadas, muro, pantalla partida, ventana 4:3 | `references/camara-y-tarjetas.md` |
| Contador, fechas gigantes, marca que se arma, título de una palabra, HUD, barras, cierre | `references/graficos.md` |
| Línea de tiempo completa del original, paleta y ritmo medidos | `references/referencia-DgseSddIpQy.md` |
| Un ejemplo que funciona | `scripts/examples/demo-hipercorte/build_edl.py` («El espejo de oro», 25 s, gente filmada) y `scripts/examples/paridad/<tramo>/build_edl.py` (las 75.7 s, escena por escena) |

## Escenas que se llenan con tu material

El ejemplo «El espejo de oro» (25 s, 33 planos, 16:9 y 9:16) mezcla gente filmada (técnicos, sala de control, un aplauso real) con imágenes modernas a color. Estas son las piezas; cópialas de `build_edl.py` y cambia `src`, textos e `in`:

| Escena | Qué hace | Claves que vas a tocar |
|---|---|---|
| `ap_tarjeta` + `src` | Gancho: tu clip en una tarjeta luminosa que crece sobre un campo 3D de cifras. `desde: 13` hace que el primer cuadro ya sirva de miniatura | `src`, `in`, `foco` [x, y], `zoom`, `dentro` (look), `titulo` [chica, grande, chica], `titulo_escala`, `corre` (tarjeta a la derecha), `campo` (tus cifras), `detras` (imagen borrosa de fondo) |
| `ap_zambullida` + `src` | Sigue la tarjeta y cae hacia un punto con giro, vetas de luz y partículas | las mismas y `punto` [x, y]; `in` = donde quedó la tarjeta |
| gfx `contador_relieve` | Cifra gigante que nace girada y cruza el corte | `de`, `a`, `cuadros`, `persp`, `sufijo`, `alto`, `x`, `y` |
| gfx `titulo_apertura` | El título del gancho en blanco puro, encima del acabado (`over_finish`) | `titulo` [chica, GRANDE, chica], `escala`, `separa` (baja la tercera si toca una j, g o p) |
| gfx `sombra_texto` | Baja la luz de la toma solo detrás del renglón, sin caja | `fuerza` .3–.55, `w`, `h`, `x`, `y` |
| escena `bt_flap` | Tablero de fechas casi negro: el subtítulo cae en el hueco entre mes y día | `valores` ["ENE 03", …], `condensa` .42, `hueco` [752, 1158] |
| `panal` | Retícula de hexágonos de luz que converge sobre tu imagen | `src`, `luz`, `reticula`, `color` |
| `tarjetas_tunel` | Tres clips inclinados sobre un túnel; la cámara empuja hacia el último | `srcs` [{`src`, `in`, `look`, `foco`, `zoom`}], `empuja`, `colores` |
| `foto_viva` | Una foto fija que parece toma: cámara 2.5D por capas, humo o gas que fluye, chispas | `src`, `s`, `x`, `y`, `amp`, `mov`, `flujo`, `chispas`, `respira`; usa `<foto>_prof.jpg` |
| `rastreo_puntos` | N puntos de rastreo reales, pegados a lo que se mueve en la toma | `src`, `n`, `llena`, `etiquetas`, `look_toma`, `fondo` |
| `ocular_propio` | Match cut de círculos: una imagen por cuadro en la misma apertura | `discos` [{`src`, `c` [x, y], `r`, `in`}], `diam`, `giro` |
| `muro_tarjetas` + `srcs` | Muro de imágenes con retroceso 1 → 0.22, cada una con su color | `srcs` (ruta o [ruta, segundo, look]), `seed` |
| post `termico` | Paleta de cámara térmica sobre el plano | `sube`, `mezcla` |

**Mapa de profundidad para `foto_viva`**: imagen gris del mismo encuadre (claro = cerca), 420–480 px de lado. Sale de cualquier modelo de profundidad (los del ejemplo, con MiDaS small) o la pintas a mano con tres grises: fondo, medio, frente. Sin mapa usa una rampa vertical, que sirve para paisajes.

## La gramática en 12 reglas

1. **Corte seco siempre.** Plano típico 12–16 cuadros (0.5–0.7 s). Corridas de 5–9. Un plano largo (25–50 cuadros) cada ~10 s, y ese plano se mueve.
2. **Una imagen por idea de la voz.** Cada sustantivo o verbo fuerte tiene su plano literal: «millón» → billete, «el mundo» → Tierra.
3. **Subtítulo mínimo**: una línea al centro, 1–4 palabras, aparece palabra por palabra sin animación, cada palabra en su posición final.
4. **Cada frase nueva arranca en un corte o en un recurso** (±1 cuadro).
5. **Un recurso cada 1.5–3 s**: blanco + negativo, negativo, losetas, empuje, pixelado, tarjeta, ráfaga, match cut. Nunca el mismo dos veces seguidas.
6. **El video real no se mueve**; se mueven fotos, capturas y gráficos (cámara virtual, tarjetas, giros).
7. **Color por plano** sobre base azul petróleo y crema, negros aplastados, luces topadas, viñeta fuerte. Acabado de partida: `{"vignette": 0.5, "grain": 0.035, "contrast": 1.35, "saturation": 1.12}`.
8. **Respiro antes del golpe**: 20 cuadros oscuros y quietos antes de un empuje; tarjeta negra de 26 cuadros para la frase clave.
9. **Números y fechas son tipografía gigante** (contador al 27 % del alto, tablero de fechas al 60 %).
10. **Las capturas de pantalla van en 3D**: inclinadas, con foco selectivo, y la cámara empuja hacia la que importa.
11. **Una sola línea de énfasis** por video: crece 1 → 1.62× sobre negro y se suelta con blanco + negativo.
12. **Cierre**: plano largo (40 cuadros) con la llamada a la acción, baja de luz, la marca entra cruzando un corte y todo funde a negro.

## Curva de ritmo (plantilla de 60–75 s)

| Tramo | Qué pasa | Escenas del catálogo |
|---|---|---|
| 0–3 s | Gancho: tarjeta luminosa que crece sobre campo 3D de fórmulas + título a la izquierda, zambullida y contador | `ap_tarjeta`, `ap_zambullida`, `ap_reticula` |
| 3–9 s | Planteamiento: tarjetas inclinadas sobre túnel, captura completa, fechas gigantes, marca con puntos, símbolo que gira | `bt_*` |
| 9–16 s | Aceleración: corrida de 6–9 cuadros → losetas → respiro oscuro → zambullida → ráfaga de 16 cuadros → tinta | `humo`, `tierra`, `rafaga`, `tiza`, `formulas` |
| 16–30 s | Desarrollo: marca que se decodifica, pantalla virtual 3D, ventana 4:3, HUD | `tarjeta_marca`, `pantalla_virtual`, `ventana_losetas`, `ajedrez` |
| 30–45 s | Piezas grandes: muro de tarjetas, muro duotono con recortes, franjas de marca, siluetas + pixelado | `muro_tarjetas`, `muro_duotono`, `triptico`, `siluetas` |
| 45–60 s | Contraste: pantalla partida, billete que gira, título de una palabra, match cut de círculos, tarjeta con esquinas | `fm_*` |
| 60–75 s | Remate: insertos, cohetes, tarjeta negra de énfasis, HUD, tablero, llamada a la acción, cierre de marca | `g_cierre` |

Para piezas de 20–30 s: gancho, aceleración, una pieza grande, énfasis y cierre. Sirve igual en 16:9 y en 9:16: ver «Formatos» abajo.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-documental-hipercorte.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El motor y las siete familias de escenas (`a_`…`g_`) componen en horizontal y en vertical; el reel de referencia es 16:9 y ese camino no cambia.

- **Pedir el formato:** `"w": 1920, "h": 1080` o `"w": 1080, "h": 1920` en el EDL (o `"formato": "16:9" | "9:16"`). En los ejemplos: `python3 build_edl.py --formato 9:16` escribe `edl_916.json` (sin argumento, el `edl.json` 16:9 de siempre); `examples/paridad/unir.py --formato 9:16` une los siete tramos verticales.
- **Subtítulo y títulos** son fracción del alto: en 9:16 `caption_style.size` 0.036 (≈69 px, igual que en 16:9 sobre el lado corto), `max_w` 0.86 y títulos a la mitad. Una frase que no cabe se parte en renglones; un título que no cabe se reduce.
- **Qué se recompone solo en vertical:** losetas 8×4 → 4×8; pantalla partida y tablero de fechas apilados (arriba/abajo); ventana 4:3 → 4:5 de 0.85 del ancho (`ventana_losetas` pasa a 3:4 con losetas 3×4); tarjetas sobre túnel en zigzag vertical; tarjeta CRT arriba con el título debajo; cabezas del muro duotono apoyadas abajo; franjas del tríptico de 0.36 del ancho; marca de cierre centrada a escala uniforme.
- **Medidas en 9:16:** contador 0.3 del ancho de alto de cifra, palabra de marca ≤ 0.88 del ancho, título de una palabra ≤ 0.88 del ancho, tarjetas flotantes 0.62–0.72 del ancho, texto dentro de x 0.07–0.93 e y 0.13–0.76 (área segura de Reels/TikTok/Shorts).
- **Material 16:9 en vertical:** se recorta al centro; multiplica `cam.x` por 3.16 para conservar el sujeto (lo hace `examples/paridad/_formato.py`).
- **Revisa siempre** una hoja de contacto del formato que entregas: `proedit.py edl_916.json --sheet hoja.jpg --every 12`.

## Flujo de trabajo

1. **Guion a frases**: parte el texto en frases de 1–4 palabras. Marca la frase clave (énfasis) y la llamada a la acción.
2. **Tiempos**: con voz, alinea palabras y pásalas a cuadros (`round(t*24)`). Sin voz, 5–8 cuadros por palabra y 2–4 de aire entre frases.
3. **Lista de planos**: una fila por idea — material literal, duración, escena o fuente, look, cámara, recurso de entrada. Revisa contra las reglas 1, 5 y 8.
4. **Material**: fotos y video reales en HD y a color, con licencia clara (stock, dominio público, material propio). **Es lo que más decide el nivel**: con archivo de 480p o imágenes dibujadas por código la escena queda «casi».
5. **EDL**: escribe un `build_edl.py` como los de `scripts/examples/` (los subtítulos se anclan al plano donde arrancan). Copia las escenas del catálogo y cambia material y textos; deja duración, cámara y transición.
6. **Revisión rápida**: `--sheet` cada 4 cuadros y `--still` de 8 cuadros clave. Corrige antes de renderizar.
7. **Render** y audio aparte con ffmpeg.
8. **Control de calidad** (abajo) y entrega.

## Errores comunes

| Se ve así | Es por esto | Corrígelo así |
|---|---|---|
| Oscuro y vacío | Material de archivo, un solo elemento chico sobre negro | Llena el cuadro: `detras` en la tarjeta, `panal` sobre una imagen, foto a sangre; deja en negro solo la frase clave |
| La foto se «derrite» | `flujo` con `zona: "todo"` y `amp` arriba de 0.03, o con edificios y rostros | Baja `amp` a 0.02, usa `zona: "claro"` para humo y fuego, o quita `flujo` |
| Bordes que se estiran en `foto_viva` | `amp` mayor a 0.1 o mapa de profundidad con cortes duros | `amp` 0.03–0.09; el mapa se suaviza solo si mide 420–480 px |
| El subtítulo se pierde | Cae sobre lo más claro de la toma | Mueve el encuadre (`x`, `y`) para que la parte oscura quede al centro, o `fx.gain` 0.6–0.8 |
| El título tapa la tarjeta | Título largo en 16:9 | `corre` 0.06–0.1 y `titulo_escala` 1.0–1.4 |
| Los puntos de rastreo flotan | El plano corta dentro de `rastreo_puntos` | Un solo clip continuo por escena |

## Control de calidad

| Revisa | Cómo | Debe dar |
|---|---|---|
| Ritmo | Lista de `dur` del EDL | Mediana 12–16; ningún plano fijo de más de 30 sin moverse |
| Recursos | Cuenta acentos y transiciones | Uno cada 36–72 cuadros, sin repetir consecutivos |
| Subtítulo | Hoja de contacto | ≤4 palabras; la primera no se mueve al llegar las demás |
| Color | 8 cuadros a tamaño real | Negros casi puros, material sin blancos quemados, viñeta visible |
| Material real | Mira los planos de video | Sin zoom ni paneo añadidos |
| Paridad con una referencia (si la hay) | `npx hyperframes measure energy ref.mp4 mio.mp4` y `npx hyperframes measure look ref.mp4 --compare mio.mp4` | Movimiento r > 0.8 con desfase 0; contraste y saturación ×0.9–1.1 |

## Piezas de AI Lab School

- Subtítulo del estilo: `{"weight": "Inter-Medium", "size": 0.064, "tracking": -0.03, "shadow": 0}`. Si la pieza es institucional, Montserrat `Medium` con las mismas medidas.
- Marca en naranja, negro y blanco: look `ailab` en planos de acento y naranja `#ff7a1a` en puntos, barras y cierre (`logo_cierre` ya usa la marca propia).
- El título en pantalla va solo en el gancho; sin golpes de zoom repetidos (la zambullida 1–2 veces por video).
- Llamada a la acción: comentar y seguir la cuenta.
- Noticias y tendencias: material real de la noticia en las tarjetas inclinadas y cifras como contador o barras.

## Escenas nuevas

Si una escena que necesitas no está en el catálogo, escríbela como plugin en `scripts/kit/fx/<nombre>.py` (plantilla `_ejemplo.py`, registros `SHOTS`, `GFX`, `TRANS`, `POST`; ver `references/EDL.md`) y agrégala a `references/catalogo-escenas.md`. Para sacar las escenas de otro video de referencia, usa la skill `ingenieria-inversa-video-a-skill`.

## Lo que no se copia

Personas, marcas, logotipos, textos y el material del video de referencia. Se reutiliza la gramática: ritmo, recursos, tamaños, curvas y paleta.

## Material de los ejemplos

- `scripts/examples/demo-hipercorte/src`: clips de gente trabajando y fotos modernas (NASA, dominio público; ESA/Webb, CC BY 4.0). Autor, licencia y enlace de cada uno en su `CREDITS.md`.
- `clip_*`, `still_*` y `extra/` dentro de `examples/demo-hipercorte/src` (solo en el repositorio; el paquete `.skill` no los trae por peso): archivo de los 40 y 50 con que se midió la paridad. Esos EDL lo nombran como `/home/claude/demo/src/…`; el motor lo encuentra solo, o en la carpeta que pongas en `PROEDIT_MEDIA`. `scripts/examples/paridad/c_dinero_tierra/gen_assets.py` genera sus imágenes.
- **Qué material elegir**: a color, 1080p, con una luz clara y un solo sujeto. Es lo que más cambia el resultado. Una foto grande con `foto_viva` le gana a un clip viejo de 480p.

## Qué cambió (25 dic 2026)

- **Gente filmada.** Donde había oro plano y nebulosas fijas ahora hay técnicos, manos con guantes, la sala de control y el aplauso real del 8 de enero de 2022. Regla: por cada dos imágenes del tema, una persona haciendo algo.
- **La letra del reel.** Subtítulo en `Inter-Medium`, `tracking` −0.03, `shadow` 0; la palabra sola mide 0.15 del alto, no 0.235.
- **La fecha es oscura** (`bt_flap`) y la frase cae en el hueco, nunca encima de un número.
- **Subtítulo sobre dorado o cielo claro**: `sombra_texto` detrás del renglón; no le pongas sombra a la letra.
- **Un solo etalonado**: el contraste va en el `gamma` de cada look; `finish.contrast` alto tiñe los negros de café.
- **Lo que sigue por debajo del reel**: allá hay rostros de frente en entrevista propia; aquí las personas salen de lado, de espaldas o con cubrebocas.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una portada o un gancho de una frase; después, algo lento: cita, cabeza parlante o una toma larga. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Deja respirar una ráfaga: una sola cifra quieta después de 15 cortes pega más que otro corte.
   ```json
   {"pieza": "dato", "dur": 54, "valor": 200, "sufijo": "", "texto": "planos en *cincuenta* segundos", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "montaje-documental-hipercorte"}
   ```
2. **Línea de tiempo.** Ubica al que mira en el tiempo antes de volver a acelerar.
   ```json
   {"pieza": "linea", "dur": 192, "hitos": [{"cuando": "1956", "texto": "Le ponen nombre a la *inteligencia artificial*"}, {"cuando": "1997", "texto": "Una máquina gana al campeón de ajedrez"}, {"cuando": "2022", "texto": "Cualquiera puede *platicar* con una"}], "piel": "montaje-documental-hipercorte"}
   ```
3. **Pregunta.** Cierra una secuencia y abre la siguiente con la pregunta que el montaje dejó en el aire.
   ```json
   {"pieza": "pregunta", "dur": 48, "texto": "¿Y quién *decide* ahora?", "piel": "montaje-documental-hipercorte"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-documental-hipercorte", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-documental-hipercorte
python3 scripts/kit/bloques.py --combina montaje-documental-hipercorte
```

- **Pega directo con**: `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `siluetas-alto-contraste`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`.
- **Con puente**: `montaje-biografia-texto-grande`, `siluetas-tipografia-experimental`, `motion-tipografia-retro-editorial`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
