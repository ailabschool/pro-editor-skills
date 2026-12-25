---
name: edit-motivacional-palabra-gotica
description: "Úsala para editar por código un edit motivacional (9:16 o 16:9) de planos filmados y oscuros de 0.3–1.5 s con subtítulo de frase en sans negrita y una palabra en letra gótica blanca que se repite como estribillo y al final cambia, con fugas de luz a blanco, barras de falla, umbral con grano y libro resaltado. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Edit motivacional con palabra gótica

Técnica medida cuadro por cuadro en un reel de referencia (72.1 s, 1080×1920, 29.97 fps) y llevada a una pieza propia de 25 s: **«mañana.»**,
sobre la llamada que uno siempre deja para después.

**La idea manda.** Una sola palabra gótica que se repite como estribillo y al final **cambia**: «¿A quién le debes una llamada?» *mañana.*
«Saliste tarde.» *mañana.* «Estás cansado.» *mañana.* «Y no sabes ni qué decirle.» *mañana.* «Un día por fin marcas. Suena. Suena. Suena. Y ya no
hay quien conteste.» **hoy.** «Hoy todavía contesta. Deja este video.» *Márcale antes de que sea mañana.*

Archivos: `scripts/kit/fx/mg_palabra_gotica.py` (plugin), `scripts/examples/palabra_gotica/` (ejemplo), `references/analisis.md` y
`references/escenas.md` (mediciones del reel), `references/EDL.md`. Sin voz ni música: van aparte.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/palabra_gotica`. Son 25 cortes de Mixkit: se pueden usar dentro de un video, pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/palabra_gotica`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no las cambies sin motivo)

1. **Corte seco siempre.** 2.7 cambios de imagen por segundo. Planos de 0.27–1.11 s (mediana 0.52 s). Solo 2–3 planos
   largos (2–4 s) en todo el video, y son tomas aéreas tranquilas a la mitad.
2. **Oscuro.** Luminancia media 76/255; uno de cada cuatro cuadros por debajo de 40. Cada plano lleva su propio look
   (azul noche, verde visión nocturna, ámbar, verde azulado, monocromo) y grano de película.
3. **Subtítulo = frase completa**, no palabra por palabra. Sans negrita blanca (Inter Bold), tamaño 0.0305 del alto,
   interlínea 1.11, centrado en x 0.50 / **y 0.747**, renglones de máximo 0.64 del ancho, 1–5 renglones (lo normal 2–3),
   sombra suave, sin caja. Aparece de golpe y **se queda mientras cambian los planos** (2–6 s por frase; 2.7 palabras
   por segundo, hasta 4 en frases largas).
4. **Palabra gótica**: blanca, minúsculas, con **punto final**, una sola palabra de 4–8 letras. Ancho de tinta
   0.62–0.79 del ancho del cuadro (alto 0.11–0.15 del alto). Centro en y 0.50, o y 0.667 si el sujeto está arriba.
   **Entra y sale por corte, quieta: sin fundido, sin escala, sin temblor.** Dura 28–30 cuadros (≈1 s). Mientras está,
   no hay subtítulo. Tres palabras clave en 72 s (una cada ~10–20 s), cada una repite la última palabra de la frase anterior.
5. **Frases góticas** (más chicas): pregunta de apertura sobre negro #151311 (ancho 0.855, 29 cuadros, justo después del
   gancho de 2.4 s); dos palabras que se repiten 4 veces cada 63 cuadros (2.1 s) durante 22–24 cuadros; frase de
   3 palabras con punto sobre plano en blanco y negro (45 cuadros); cierre de 3–4 renglones sobre negro #1a1714
   (81 cuadros, interlínea 1.08, ancho 0.78).
6. **Fugas de luz**: 3–4 cuadros de degradado de color con grano → 2–8 cuadros de blanco #f5f8f0 → 1–2 de color →
   siguiente plano. Úsalas para separar bloques (5 en 72 s), no en cada corte.
7. **Falla digital**: una sola vez. Barras verticales de colores en el tercio inferior durante ~22 cuadros, 3 cuadros
   quemados a blanco y 1 con separación RGB. Un cuadro de estática de TV y 5 de pantalla CRT como golpes sueltos.
8. **Series a 10 fps** (3 cuadros por imagen): páginas de libro con la misma frase resaltada en amarillo siempre en el
   mismo punto (21 páginas en 2.1 s) y fotocopias/negativos de umbral. Son el único momento «rápido»; después viene
   una frase gótica o el cierre.

## Técnicas → función

| Técnica | Tipo | Nombre | Parámetros clave |
|---|---|---|---|
| Palabra / frase gótica | GFX | `mg_gotica` | `text` (str o lista), `w` (ancho de tinta) o `size`, `y`, `color`, `font` (`cook`, `maguntia`, `pirata`), `leading` |
| Subtítulo de frase | GFX global | `mg_sub` | `text`, `start`, `dur`, `weight` (`Inter-Bold`, `SemiBold`…), `size`, `y`, `maxw` |
| Fuga de luz / blanco / líder | escena | `mg_fuga` | `cuadros` (presets o paradas), `lider`, `grano` |
| Pantalla CRT | escena | `mg_crt` | `text`, `fondo`, `color` |
| Libro con resaltado | escena | `mg_libro` | `frase`, `paso` (3), `hx`, `hy`, `color` |
| Destello turquesa con marco | POST | `mg_marco` | `on`, `color`, `mezcla` |
| Barras de falla | POST | `mg_barras` | `y0`, `blanco`, `rgb`, `on`, `paleta` |
| Estática de TV | POST | `mg_estatica` | `on`, `mezcla` |
| Umbral con grano | POST | `mg_umbral` | `thr`, `grano`, `suave`, `neg`, `cada` |
| Parpadeo de exposición | POST | `mg_parpadeo` | `patron` |
| Pasos de 3 cuadros | motor | `"hold": 3` | |
| Caleidoscopio | motor | `"fx": {"mirror": "quad"}` | + `mg_umbral` con `suave` |
| Look por plano | motor | `"look": {"stops": […]}` | paradas en `build_edl.py` |

Pon `"over_finish": true` en `mg_gotica` y `mg_sub` para que el blanco quede puro, y `"pre": true` en los POST de
imagen para que no toquen el texto.

## Receta

1. **Guion**: 8–12 frases cortas (5–14 palabras) y 3 palabras clave. Cada palabra clave es la última palabra de su
   frase, en imperativo o sustantivo («aprende.», «empieza.», «hoy.»). Una pregunta de 3–4 palabras para la apertura
   y un cierre de 3–4 renglones.
2. **Material**: filmado, de noche, con personas. Busca primero **un rodaje** que cargue la historia (aquí, una mujer en una cabina telefónica bajo
   la lluvia, 11 tomas) y completa con tomas sueltas de la misma gama (tráfico, insomnio, una ventana). Sin marcas ni caras conocidas. Si salen coches, un barrido corto (`fx: {"mblur": .016, "mblur_ang": 82}`) deja ilegibles placas y escudos.
   Con licencia comprobada por clip: en Mixkit, los que solo existen en 720p son de uso personal. Anótalo en `CREDITS.md`.
3. **EDL**: copia `scripts/examples/palabra_gotica/build_edl.py`. Estructura que funciona:
   gancho 2.5 s (un rostro + destellos + pregunta) → palabra gótica sobre negro 1 s → 3 pretextos (3 planos de ~0.4 s con la misma frase, y la
   palabra gótica 0.8 s sobre un plano fijo) → fuga a blanco → la consecuencia, más lenta → **un segundo sin texto** → falla → la palabra que
   cambia, más grande → luz → cierre de 3 renglones sobre negro.
4. **Tiempos**: fija primero los cuadros de las frases (con la voz, si la hay) y pon cada palabra gótica justo cuando
   termina su frase, 28–30 cuadros, sin subtítulo encima.
5. **Stills**: `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 446 f.png`. Revisa los cuadros
   de cada palabra gótica, una fuga, la falla y el libro. Ajusta `fx.gain` de cada plano hasta su luminancia.
6. **Render**: `python3 ../../kit/proedit.py edl.json salida.mp4` (≈4 cuadros por segundo en 2 núcleos).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/edit-motivacional-palabra-gotica.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

El estilo se midió en vertical (1080×1920) y ese camino no cambia. Para horizontal pon `"w": 1920, "h": 1080` (o
`"formato": "16:9"`) en el EDL, o corre `python3 build_edl.py [--ailab] --formato 16:9` (escribe `edl_169.json` /
`edl_ailab_169.json`; sin argumento o con `--formato 9:16` sale el nativo).

- **Unidad de tamaños**: en vertical es el alto; en 16:9 y 1:1 es `lado corto × 16/9`. Así `mg_sub` (0.0305) mide los
  mismos 58 px que en vertical (0.054 del alto en 1920×1080), igual que el texto del libro (48 px), la letra del CRT y
  el `size` de `mg_gotica`.
- **Subtítulo**: en 16:9 baja a y = 0.80 (en vertical 0.747, dentro del área segura) y se parte a 0.64 del ancho
  (1229 px): frases de hasta ~40 caracteres caben en un renglón.
- **Palabra gótica**: `"w"` sigue siendo fracción del ancho (la palabra llena el cuadro), pero en 16:9 el bloque se
  limita a 0.94 del ancho y a `"maxh"` del alto (0.8 por defecto): una frase de 3–4 renglones ya no se sale.
  Cierre del ejemplo 16:9: 4 renglones con `maxh` 0.84; versión AI Lab con 3 renglones en y 0.41 (`maxh` 0.56) y CTA en y 0.83.
- **Líder de película** (`mg_fuga`): conserva su proporción (0.81 de ancho por alto) en vez de estirarse.
- Fugas, barras, estática, umbral, parpadeo y marco se miden en fracciones del cuadro y sirven igual en los dos.
- **Palabra del estribillo**: crece en cada vuelta. En vertical `w` .70 → .80 → .88 → .93; en horizontal .34 → .42 → .50 → .60. Las dos primeras van en y .50 y las dos últimas en y .66: la última pesa más que la primera (`VUELTAS` en `build_edl.py`).
- **Encuadre**: `V(clip, dur, cx=.42)` dice qué parte de la toma queda al centro en vertical. Revisa cada plano: la cara o la mano, nunca el hombro.
- Si la palabra cae sobre un rostro, bájala a y .665 (vertical) o pásala a un lado, `x` .27 (horizontal).

## QA

- La palabra gótica mide lo mismo en su primer y último cuadro (no se anima) y no hay subtítulo debajo.
- Ningún renglón de subtítulo pasa de 0.64 del ancho ni la frase de 5 renglones; el bloque queda centrado en y 0.747.
- Los cuadros de blanco son parejos (sin viñeta): las escenas `mg_fuga` van con `"clean": true`.
- Los negros de tarjeta son #151311 / #1a1714, no 0.
- Con el plano congelado se lee la palabra a tamaño de celular; si el fondo es claro, baja `fx.gain` del plano.
- HyperFrames contra tu referencia: `energy r` ≥ 0.75 con desfase 0 y `same_look: true`.
- Créditos completos y ningún fotograma, marca o persona de la referencia.

## Límites conocidos

- UnifrakturCook es más gruesa y con mayúsculas menos ornamentadas que la gótica del reel (que no es libre). Para
  frases largas con mayúsculas prueba `"font": "maguntia"`.
- Las fugas, la falla y el CRT son generados: tienen el color, orden y duración medidos, pero no el polvo ni las
  rayas de una película real.
- El movimiento depende del material: con archivo estático `mean_ratio` baja a ~0.7. Usa clips con cámara en mano o
  aérea para igualar.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json`:

- Palabra clave gótica en **naranja #ff7a1a** (o blanca); frases góticas largas y cierre en blanco. Fondo negro.
- Subtítulo en **Montserrat SemiBold**, tamaño 0.0285, blanco.
- Corte de 14 s: gancho, dos pretextos, «hoy.» y cierre «Márcale hoy.» con «Comenta «IA» y síguenos: AI Lab School».
- Sin zooms repetidos: empuje lento de 1.00 → 1.05; el ritmo lo dan los cortes.

## Qué cambió en esta versión

- Ejemplo nuevo, filmado, a color y con historia; antes era archivo de los años cuarenta y cincuenta, grabados y pinturas.
- La palabra gótica pasó de adorno a estribillo: se repite cuatro veces, cada vez más grande, y a la quinta cambia.
- El gancho son dos planos con la misma pregunta: la cara detrás del vidrio y, a los 1.4 s, la mano en el teléfono.
- La falla usa los colores del rodaje (`paleta`), no un arcoíris.
- El material de la versión anterior sigue en `src/` porque es de dominio público; el EDL ya no lo usa. `mg_libro` y `mg_crt` siguen en el plugin.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien planos oscuros de medio segundo; después, un plano largo a contraluz, sin texto. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** La pregunta que incomoda, con la palabra gótica.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿A qué le tienes *miedo*?", "piel": "edit-motivacional-palabra-gotica"}
   ```
2. **Lista.** Las reglas, una por golpe.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Sin *excusas*", "puntos": ["Levántate", "Hazlo mal", "Vuelve mañana"], "piel": "edit-motivacional-palabra-gotica"}
   ```
3. **Cierre.** Frase final y fuga de luz.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "Empieza *hoy*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "edit-motivacional-palabra-gotica"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "edit-motivacional-palabra-gotica", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua edit-motivacional-palabra-gotica
python3 scripts/kit/bloques.py --combina edit-motivacional-palabra-gotica
```

- **Pega directo con**: `ensayo-cinematico-titular-gotico`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `cinematographic-text`.
- **Con puente**: `siluetas-tipografia-experimental`, `ai-lab-school`, `montaje-palabra-centrada-viaje`.
- **Evita juntarla con**: `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
