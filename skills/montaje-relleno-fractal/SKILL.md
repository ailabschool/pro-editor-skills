---
name: montaje-relleno-fractal
description: "Úsala para editar por código el efecto «relleno fractal en máscara»: un sujeto (iris de un ojo, silueta, persona, manos, alguien caminando) se rellena con texturas fractales psicodélicas que cambian cada cuadro en un ciclo de 9 estilos, con ritmo de prendido/apagado; incluye recorte automático con MediaPipe, encuadre por formato y biblioteca de texturas; funciona sobre tus tomas en 16:9, 9:16 y 3:2. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «relleno fractal en máscara»

![El ejemplo en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-relleno-fractal.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

**La idea**: el fondo y la persona son tomas filmadas; solo cambia el interior de la silueta, con una textura fractal distinta **cada cuadro**. Medido cuadro por cuadro en un reel de 8 s (6 escenas, 24 fps). Solo visual: el sonido va aparte.

**El ejemplo**: «¿Qué ves cuando cierras los ojos?» (15.5 s, 14 planos, nueve clips). Habla de los fosfenos, así que el relleno es el tema: primero intriga, a la mitad tiene nombre y al final, cuando abres los ojos, se apaga. Esa razón es lo que lo separa de una demostración: antes de usar el efecto, escribe qué significa.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: son clips de Mixkit y Coverr que se pueden usar en un video pero no repartir sueltos. Tráelos y córtalos con `python3 scripts/kit/material.py scripts/examples/relleno_fractal` (una vez, cerca de 400 MB de descarga).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/relleno_fractal`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). Ajusta el encuadre (`foco`, `en`, `zoom`) a tu toma. No cambies fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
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
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia del EDL: `references/EDL.md`) |
| Relleno en máscara (plugin) | `scripts/kit/fx/relleno_fractal.py`: escena `rf_toma` (toma filmada, la del ejemplo), `rf_escena` (fondos y sujetos generados), POST `relleno_mascara`, fondos y párpado |
| Biblioteca de texturas | `scripts/kit/fx/texturas_fractales.py`: `textura(nombre, t, size)`, `ESTILOS`; PNG listas en `scripts/examples/relleno_fractal/texturas/` |
| Modelos de recorte (MediaPipe) | `scripts/models/` (persona y cara/iris). El de multiclase y el de manos se bajan (abajo) |
| El ejemplo | `scripts/examples/relleno_fractal/build_edl.py`, `material.json` |
| Análisis cuadro a cuadro | `references/analisis.md` (192 cuadros: relleno sí/no y estilo), `references/escenas.md` (paridad), `references/texturas.md` |

```bash
pip install opencv-python numpy pillow mediapipe        # y ffmpeg en el PATH
# los modelos se toman de scripts/models solos (RF_MODELS=<carpeta> solo para usar otra)
cd <skill>/scripts/examples/relleno_fractal
python3 gen_texturas.py                                  # regenera texturas (ya vienen hechas)
python3 build_edl.py                                     # edl_169.json, edl_916.json y edl.json (3:2)
python3 ../../kit/proedit.py edl_169.json --sheet hoja.jpg --every 6 --escala 0.4
python3 ../../kit/proedit.py edl_169.json salida.mp4
```

## Las reglas medidas

1. **Una textura por cuadro** (a 24 fps), nunca dos seguidas iguales. Ciclo fijo de 9 estilos: mandala → marfil → cobre → abismo → cian → oro → lavanda → espiral → rosa. La fase del ciclo cambia en cada corte.
2. **El relleno reemplaza al sujeto**: plano, opaco, sin sombreado, borde duro (1–1.5 px). La textura es una composición radial centrada y escalada a la caja del sujeto; **no se mueve dentro** de la máscara aunque el sujeto se mueva.
3. **Ojo**: la textura va solo en el anillo del iris. La pupila queda negra, el brillo encima, el párpado tapa el borde superior y el anillo se oscurece hacia el limbo. El ojo arranca cerrado (0–2), medio abierto en 3 con el relleno ya puesto.
4. **Sobre fondo blanco** el borde se aclara con el color del fondo (envoltura de luz, 6–10 px).
5. **Ritmo de prendido/apagado** en la segunda mitad: primero todo encendido, luego cortes de 1 cuadro, luego apagados cada vez más largos. Medido en el halo: `111111111 0 1111 0 111 000 111 000`. En el campo: encendidos de 3–5 cuadros con apagados de 2, 2, 4, 4, 7, 8, 11, 13. El video termina con el sujeto normal.
6. **Escenas cortas**: 18–24 cuadros cada una (0.8–1 s); la última se estira (84 cuadros) mientras el efecto se apaga.
7. **Un destello** de 1 cuadro antes de la escena final: el primer cuadro de esa escena invertido con un estallido de luz al centro.
8. **Sujetos que funcionan**: siluetas legibles con forma clara (perfil de cabeza, mano con dedos abiertos, cuerpo entero caminando). Fondos simples: blanco, negro con estrellas, contraluz con halo, cielo liso.

## Escenas de la referencia (plantilla de 8 s)

| Cuadros | Escena | Máscara | Relleno |
|---|---|---|---|
| 0–18 | Ojo en macro que se abre | `iris` (face_landmarker) o `circulo` con pupila | siempre encendido |
| 19–37 | Perfil sobre blanco | `persona` o `umbral` | siempre, con envoltura de luz |
| 38–55 | Persona sentada en un cuarto | `persona` | siempre |
| 56–79 | Dos manos sobre negro con estrellas | manos (`piel` o hand landmarker) | siempre |
| 80–106 | Silueta de espaldas contra halo | `persona` | patrón del halo |
| 107 | Destello | — | — |
| 108–191 | Persona caminando en una llanura azul | `persona` | patrón del campo, termina apagado |

## Tu toma en el EDL: `rf_toma`

```json
{"scene": "rf_toma", "dur": 24, "src": "src/perfil.mp4", "in": 0.9,
 "mascara": {"modo": "umbral", "thr": 120, "inv": true, "mayor": 1, "zona": [0.43, 0, 1, 1], "cierra": 6},
 "encuadre": {"foco": [0.7, 0.55], "en": [0.6, 0.58], "zoom": [1.0, 1.04]},
 "fondo": "#fbf9fb", "sujeto": "#0a0a0c",
 "relleno": {"secuencia": ["R", "W", "-", "L"], "pluma": 1.0, "escala": 1.12}}
```

| Clave | Qué hace |
|---|---|
| `encuadre` | `foco`: punto de la toma que importa; `en`: dónde cae en el cuadro; `zoom`: 1 llena el cuadro. Con la toma completa nunca enseña su orilla; con `fondo`, los brazos y el busto siempre salen por abajo |
| `mascara` | Se calcula en la toma original y viaja con el encuadre, así que sirve para los dos formatos. `zona` descarta lo que no es el sujeto (un micrófono, un mueble); `afina` pega el borde al pelo |
| `fondo` + `sujeto` | Deja solo la silueta sobre un color liso o sobre `{"tipo": "estrellas"}`: es el perfil sobre blanco y las manos sobre negro |
| `color` | Etalonaje de la toma. No tiñe el relleno |
| `sombra` | Viñeta con centro libre: esconde el fondo claro de un macro |
| `invierte`, `destello` | El cuadro de corte antes de la última escena |

Qué máscara usar: **silueta sobre fondo claro** → `umbral` (la más limpia, sin modelo); **cara** → `multiclase` con `clases: [3]` y el pelo se queda real; **cuerpo a contraluz** → `multiclase` con todas las clases y `"aclara": 0.55` si la toma es casi negra (solo aclara para calcular la máscara); **ojo** → `ojo` con `cx`, `cy`, `r` y `pupila` medidos en la toma.

## En el EDL

Sobre cualquier plano de video (recorta cuadro por cuadro y guarda las máscaras en caché):

```json
{"src": "persona_caminando.mp4", "dur": 84, "look": "none",
 "post": [{"type": "relleno_mascara",
           "mascara": {"modo": "persona", "mayor": 1},
           "relleno": {"cuadros": 1, "fase": 3, "patron": "11110011100001111000011110000000111", "pluma": 1.2}}]}
```

Escena completa generada con fondo + sujeto recortado: `{"scene": "rf_escena", "fondo": {"tipo": "halo"}, "sujeto": {...}, "mascara": {...}, "relleno": {...}}`. Todas las opciones (máscaras, patrón, `secuencia` explícita por cuadro, limbo, brillos, borde, modo «sombreado») están documentadas al inicio de `scripts/kit/fx/relleno_fractal.py` y en `references/escenas.md`.

Máscaras disponibles: `persona`, `multiclase` (pelo/piel/ropa), `piel`, `iris`, `circulo`, `umbral`, `secuencia`/`video` precalculada. Modelos extra:
- multiclase: `https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite`
- manos: `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task`

## Flujo

1. Elige 4–6 tomas con sujeto de silueta clara (o graba: fondo liso, sujeto contrastado). El material decide el nivel: video real HD.
2. Recorta con la máscara que toque y revisa 4 cuadros de máscara (`--still`) antes de todo lo demás.
3. Arma el EDL con las duraciones de la plantilla, ciclo de 9 y los patrones de prendido/apagado.
4. Hoja de contacto **cada 1 cuadro** en las escenas con relleno (cada cuadro es distinto: la hoja a 12 fps engaña).
5. Render. El audio, aparte; el original pide un golpe por cuadro encendido o un pulso grave en cada apagado largo.

## Formatos: 16:9 y 9:16

Se compone aparte cada formato: en `build_edl.py`, `v(horizontal, vertical)` da el encuadre y el lugar del texto de cada uno. En vertical el ojo llena el ancho, las siluetas suben desde abajo y dejan el aire arriba para la frase.
- Cómo pedirlo: `python3 build_edl.py --formato 16:9` escribe `edl_169.json` (1920×1080) y `--formato 9:16` escribe `edl_916.json` (1080×1920); sin argumento sale el 3:2 medido (`edl.json`, 1620×1080). En un EDL propio basta `"w"`/`"h"` o `"formato": "9:16"`.
- Texto del ejemplo: Inter-Medium, 5 % del alto en 16:9 y 3.3 % en 9:16, una frase por plano, siempre en el aire del plano y nunca sobre el relleno (cambia cada cuadro y no se lee).
- En las escenas generadas (`rf_escena`) los tamaños son fracción del alto en horizontal y del ancho en vertical.
- `POST relleno_mascara` y las texturas no dependen del formato (la textura se ajusta a la caja de la máscara).

## Control de calidad

| Revisa | Debe dar |
|---|---|
| Ningún cuadro repite textura con el anterior | ciclo de 9, 1 cuadro |
| Borde de la máscara | duro y limpio; sin halos del fondo ni huecos en dedos/cabello |
| Ojo | pupila negra y brillo visibles por encima del relleno |
| Final | el sujeto termina sin relleno |
| Con referencia | HyperFrames `measure cuts` y `measure energy` (r > 0.8, desfase 0) |

## Piezas de AI Lab School

Úsalo como gancho de 1–2 s («así se ve tu cerebro cuando aprendes IA») o como momento visual dentro de un video más largo. Para un look de marca, agrega `"paleta": true` al `relleno` (recolorea cualquier textura en negro → naranja → blanco de AI Lab School; o pasa tu lista, p. ej. `["#050505","#ff7a1a","#ffffff"]`). Fuera del motor: `textura_paleta(nombre, colores, t, size)` en `scripts/kit/fx/texturas_fractales.py`, Montserrat en todo texto y sin título fuera del gancho.

## Qué lo echa a perder

- Un muñeco dibujado en lugar de una persona: el efecto vive del contraste entre lo filmado y lo imposible.
- Rellenar todo el tiempo. Deja planos limpios (la cara dormida, la nuca frente a la ventana) antes de encender.
- Una silueta con hueco o cortada a media muñeca: revisa la máscara a tamaño real con `--still`.
- Destellos: cambia 24 veces por segundo. Avisa a personas con epilepsia fotosensible en la descripción del video.

Personas, material y texturas del reel de referencia no se copian: las texturas son de código y los clips tienen licencia libre (`CREDITS.md`).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien un plano normal del mismo sujeto, sin efecto; después, fondo liso y poco texto: la vista viene saturada. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Definición.** Explica qué se está viendo: el efecto llama la atención, la definición la usa.
   ```json
   {"pieza": "definicion", "dur": 141, "palabra": "patrón", "clase": "sustantivo", "texto": "Forma que se *repite* a distinta escala hasta que deja de parecer casualidad.", "piel": "montaje-relleno-fractal"}
   ```
2. **Pregunta.** Un golpe de una frase con la palabra rellena, para que el efecto diga algo.
   ```json
   {"pieza": "pregunta", "dur": 55, "texto": "¿Lo ves *tú* o lo ve la máquina?", "piel": "montaje-relleno-fractal"}
   ```
3. **Capítulo.** Separa las partes del video con el mismo relleno.
   ```json
   {"pieza": "capitulo", "dur": 54, "numero": 2, "de": 3, "titulo": "Donde todo se *repite*", "etiqueta": "Parte", "piel": "montaje-relleno-fractal"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-relleno-fractal", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-relleno-fractal
python3 scripts/kit/bloques.py --combina montaje-relleno-fractal
```

- **Pega directo con**: `glitch-onirico-terminal`, `edit-motivacional-hud-palabras`, `frase-apilada-tipografias`, `ai-lab-school`, `montaje-biografia-texto-grande`.
- **Con puente**: `cinematographic-text`, `cinematic-text-behind-character`, `portal-iris-zoom`.
- **Evita juntarla con**: `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
