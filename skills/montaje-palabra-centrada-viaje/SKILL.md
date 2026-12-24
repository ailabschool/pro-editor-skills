---
name: montaje-palabra-centrada-viaje
description: "Úsala para editar por código un reel «B-roll de viaje con una palabra al centro»: gancho de 3–4 s con bloque de palabras apretadas de tamaños y tipografías mezcladas, luego una sola palabra blanca centrada al ritmo de la voz sobre paisajes con etalonaje de película; en 1:1, 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «palabra centrada sobre B-roll de viaje»

Estilo medido cuadro por cuadro en dos reels de Instagram (DdNV-5dRAqI y Df_HqhsOl46, 1080×1080, 24 fps, ~50 s) y
reconstruido con el motor `proedit` + el plugin `pv_palabra_viaje`. La reconstrucción corta en los mismos cuadros que el
original, pone cada palabra en el mismo cuadro y mide `same_look: true` en HyperFrames (luma 0.95–0.96, contraste 0.95–0.98,
saturación 0.91–1.03; movimiento r 0.78 / 0.97 con desfase 0). Solo visual: la voz y la música van aparte.

**La idea**: un texto reflexivo leído en voz baja; la pantalla no compite con la voz: muestra una sola palabra, la que se
está diciendo, encima de paisajes tranquilos con color de película. Los primeros 3–4 s enganchan con una «nota de rescate»
(palabras recortadas de distintos tamaños y tipografías) que se arma al ritmo de la primera frase.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/palabra_viaje`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
- `scripts/kit/proedit.py` (motor EDL → MP4), `scripts/kit/fx/pv_palabra_viaje.py` (plugin), `scripts/kit/fonts/` (Inter,
  PT Serif y `pv/`: Righteous, VT323, Alfa Slab One, IBM Plex Mono —OFL— y DejaVu Sans).
- `scripts/examples/palabra_viaje/`: `build_edl.py` (genera `edl_DdNV.json` y `edl_Df_H.json` con los tiempos exactos del
  original), `src/` (9 tramos NPS de dominio público, 3 MB) y `CREDITS.md`.
- `references/analisis.md` (todas las medidas y la tabla de paridad), `references/escenas.md` (ficha por técnica),
  `references/EDL.md` (formato del motor).

## Reglas medidas (no las cambies sin motivo)
**Estructura**
1. Gancho: 1 plano fijo de 3.3–4.2 s (80–101 cuadros) con la nota; la nota se va con el primer corte.
2. Resto: palabra centrada sobre planos de **2.2–5.5 s (mediana 3.5 s)**. Cortes secos, sin transiciones ni zooms de montaje.
3. **Cada corte cae en el cuadro de un cambio de palabra.**
4. Cierre: repite el plano del gancho (sin texto) para que el bucle empate.

**Palabra centrada** (`pv_palabra`)
- 2.9–3.5 palabras/s; cada palabra dura **2–27 cuadros, mediana 5–6** (la duración la manda la voz: alinea a la
  transcripción por palabra). Aparece y se va en seco; nunca queda la pantalla vacía.
- Minúsculas, sin puntuación. Inter 800, tracking −0.065 em, blanco #ffffff dibujado sobre el etalonaje (`over_finish`).
- Alto de x **0.058** del cuadro (cuadrado) con su banda centrada en **y 0.502**; centrada por tinta en x 0.5.
- Sombra casi invisible: σ 0.011 del cuadro, opacidad 0.25 (en material claro sube a 0.35; nunca contorno).
- Palabras larguísimas: se dejan hasta 0.86 del ancho; si pasan, se reducen.

**Gancho «nota de rescate»** (`pv_nota`)
- Entrada palabra por palabra en el cuadro en que se dice (≈ 3/s), sin animación.
- Tamaños por rol (alto de x): función 0.017–0.032 (o superíndice arriba del renglón), normal 0.037–0.055, fuerte 0.065–0.083.
- Cascada apretada: pegada a la tinta anterior con +0.008…+0.02 (`"x":"+0.01"`) o bajando medio renglón; renglones que
  casi se tocan; bloque en x 0.06–0.93, y 0.07–0.80. Tracking −0.065 (blanco, Inter 800) o −0.075 (negro, Inter 900).
- Blanco con sombra suave sobre material oscuro/medio; **negro #0b0d0c sin sombra** si el tercio superior es cielo claro.
- Opcional: una palabra clave que **cicla 6 tipografías cada 2 cuadros** (periodo 12): sans → rótulo (Righteous) →
  píxel (VT323) → símbolos (≉✱∗✕⌋♪) → losa (Alfa Slab One) → itálica gruesa. Solo una por nota.

**Look de película** (`pv_pelicula`, por plano)
- Curva por canal que lleva p2/p50/p98 del plano a los colores medidos: sombras verde-cian (p. ej. #193208, #09271e),
  medios amarillo-verdosos (#756942, #7c7d46), altas crema que no llegan a blanco (#daddb9, #d9d0b7). Tabla completa por
  plano en `references/analisis.md`.
- `soft` 0.6, `halation` 0.16, `bloom` 0.1, `vignette` 0.14, `grain` 0.012. `sat` 0.85–0.95 (ajusta con HyperFrames `look`).
- Planos en mano: `shake` 3–14 (px a 1080) + `mblur` 0.7–0.8; los demás fijos. Destello opcional `leak`.

## Técnicas → función / EDL
| Técnica | Dónde | Clave EDL |
|---|---|---|
| Nota de rescate (blanca o negra) | gfx del plano del gancho | `{"type":"pv_nota","over_finish":true,"words":[{"w","f","x","y","xh","font","cycle"}],"color","font","tracking","shadow","cycle_frames"}` |
| Palabra clave que cicla tipografías | palabra de `pv_nota` | `"cycle": true` (+ `"cycle":[...]` en el gfx para otro orden) |
| Acomodo automático de la nota | `pv_nota` sin x/y | `"layout":{"x0","y0","maxw","base","lead","gap"}` + por palabra `"s","br","sup","dx"` |
| Palabra centrada | gfx global | `{"type":"pv_palabra","over_finish":true,"start","dur","words":[[cuadro,"palabra"],...],"xh","y","font","tracking","shadow","max_w"}` |
| Etalonaje de película | post del plano | `{"type":"pv_pelicula","shadows","mids","highs","sat","soft","halation","bloom","vignette","grain"}` |
| Cámara en mano + desenfoque | post del plano | `"shake": 3–14, "mblur": 0.7` |
| Destello de luz | post del plano | `"leak":{"start","dur","color","x","y","amt"}` |
| Plano casi fijo con material que se mueve | plano | `"speed": 0.3` |
Tipografías por clave: `sans` (Inter 700), `sans_xb` (800), `sans_bk` (900), `display`, `pixel`, `mono`, `dingbat`, `slab`,
`italic`, `serif`. Planos: `"look":"none","clean":true` (el acabado lo hace `pv_pelicula`).

## Receta
1. **Texto y tiempos**: guion propio; voz grabada; transcripción con tiempos por palabra (ElevenLabs/Whisper) → cuadros
   a 24 fps. Gancho = primera frase (8–13 palabras, 3–4 s); el resto, una palabra por evento.
2. **Material**: 1 plano de paisaje por cada 3–4 s, en cuadrado. Dominio público (NPS en archive.org, `licenseurl`
   publicdomain; NASA; Prelinger). Sin personas identificables en primer plano. Recorta a 720×720, 24 fps, sin audio.
3. **Planos**: coloca los cortes en los cuadros donde cambia una palabra cercana a cada 3.5 s. Gancho y cierre fijos.
4. **Nota**: decide rol de cada palabra (función/normal/fuerte), x de inicio de renglón y `"+0.01"` para las pegadas;
   elige UNA palabra clave para `cycle` (opcional). Color según el cielo.
5. **Color**: por plano, `shadows/mids/highs` de la tabla (o mide tu referencia con p2/p50/p98 por canal).
6. Genera y prueba: `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 200 prueba.png`;
   render: `nice python3 ../../kit/proedit.py edl.json salida.mp4` (≈ 1 min por 14 s en 2 núcleos).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- Cómo pedirlo: `python3 build_edl.py --formato 16:9` → `edl_169.json` y `edl_Df_H_169.json` (1920×1080); `--formato 9:16` → `edl_916.json` y `edl_Df_H_916.json` (1080×1920); sin argumento, los 1:1 medidos. En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`. Las medidas (`x`, `y`, `xh`) no cambian.
- `pv_palabra`: el alto de x y la sombra son fracción del **lado corto** (0.058 → 63 px en los tres formatos); la palabra sigue al centro (`y` 0.502 del alto, dentro del área segura en vertical) y `max_w` la reduce si no cabe.
- `pv_nota`: el bloque del gancho se lee sobre un cuadrado de lado corto colocado en el cuadro con `"ancla": [ax, ay]` (0–1 del espacio sobrante; por defecto `[0.5, 0.42]`): centrado a lo ancho en 16:9 y, en 9:16, a todo el ancho y a 0.42 del alto sobrante.
- Ejemplo: el gancho negro sobre cielo (Df_H) usa `[0.12, 0.42]` en 16:9 (arriba a la izquierda) y `[0.5, 0.2]` en 9:16 (sube al cielo; empieza en ≈0.13 del alto, borde del área segura). Con texto oscuro revisa que el bloque caiga sobre la parte clara del plano.
- `pv_pelicula` no cambia: suavizado, halación y cámara en mano siguen midiéndose sobre el alto (en 9:16 el suavizado sale 1.8 veces más ancho en píxeles; baja `soft` a 0.35 si lo quieres igual que en 1:1).
- El B-roll se recorta a cubrir: elige planos con el sujeto al centro si vas a sacar los dos formatos.

## QA
- `npx hyperframes measure cuts salida.mp4`: cortes donde los pusiste y ninguno extra.
- `measure look REF --compare salida.mp4`: luma, contraste y saturación 0.9–1.1 y `same_look: true`.
- Stills: la palabra nunca toca los bordes, siempre legible (si el fondo es blanco, sube la sombra o elige otro plano);
  la nota no tapa el sujeto del plano; ningún cuadro sin palabra después del gancho.
- La palabra cambia en el mismo cuadro que el corte; ninguna palabra de 1 cuadro.

## Versión AI Lab School
- Tipografía: **Montserrat** ExtraBold/Black: en `pv_nota` y `pv_palabra` pon `"font": "Montserrat-ExtraBold.ttf"`
  (cualquier `.ttf` de `kit/fonts/` sirve como clave) y tracking −0.04 (Montserrat es más ancha que Inter).
- Colores: palabra blanca; **la palabra clave del gancho en naranja #ff7a1a** (`"color":"#ff7a1a"` en esa palabra) y, si
  quieres, 1 palabra clave del cuerpo cada ~10 s en naranja (`[cuadro, "palabra", "#ff7a1a"]`); negro solo para la nota
  sobre cielo claro.
- Título en pantalla solo en el gancho (la nota); el cuerpo es solo la palabra centrada.
- Sin zooms repetidos: planos fijos o en mano, nunca un empuje digital plano tras plano.
- Cierre: plano del gancho de vuelta y las últimas palabras como CTA: «comenta» «IA» «y» «sígueme» (una por evento),
  con «IA» en naranja.

## Errores ya vistos
- Mapa de degradado mezclado (`"match": false`) mata la saturación del material: usa la curva por canal (por defecto).
- Material aéreo de dron se mueve todo el tiempo y sube la energía al doble: usa `speed` 0.3 o elige planos de tripié.
- Grano > 0.02 y viñeta > 0.2 se ven «de filtro»: el original casi no tiene grano visible.
- La nota con x absolutas en todas las palabras deja huecos o encimadas al cambiar el texto: usa `"+0.01"` para las pegadas.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el bloque de palabras apretadas del gancho; después, otra toma larga: no le pongas dos piezas de texto seguidas. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** Dónde y cuándo: una línea de tiempo corta del recorrido.
   ```json
   {"pieza": "linea", "dur": 140, "hitos": [{"cuando": "Día 1", "texto": "Llegar *tarde* y sin mapa"}, {"cuando": "Día 4", "texto": "Caminar hasta que se acabó el camino"}, {"cuando": "Día 9", "texto": "No querer *volver*"}], "piel": "montaje-palabra-centrada-viaje"}
   ```
2. **Cita.** La frase que se queda del viaje, al centro.
   ```json
   {"pieza": "cita", "dur": 92, "texto": "No fui a *encontrarme*. Fui a perder el teléfono.", "autor": "Tu nombre", "cargo": "", "piel": "montaje-palabra-centrada-viaje"}
   ```
3. **Tarjeta.** Una foto fija con su pie, entre tanta toma en movimiento.
   ```json
   {"pieza": "tarjeta", "dur": 70, "imagen": "src/tu-foto.jpg", "titulo": "El último *día*", "pie": "Seis de la tarde, sin señal.", "piel": "montaje-palabra-centrada-viaje"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-palabra-centrada-viaje", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-palabra-centrada-viaje
python3 scripts/kit/bloques.py --combina montaje-palabra-centrada-viaje
```

- **Pega directo con**: `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`, `cabeza-parlante-texto-lateral-tv`, `ojo-pez-texto-curvo`, `portal-iris-zoom`.
- **Con puente**: `ai-lab-school`, `cinematographic-text`, `subtitulado-luminoso`.
- **Evita juntarla con**: `glitch-onirico-terminal`, `tinta-particulas-tipografia`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
