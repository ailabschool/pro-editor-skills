---
name: montaje-relleno-fractal
description: "Úsala para editar por código el efecto «relleno fractal en máscara»: un sujeto (iris de un ojo, silueta, persona, manos, alguien caminando) se rellena con texturas fractales psicodélicas que cambian cada cuadro en un ciclo de 9 estilos, con ritmo de prendido/apagado; incluye recorte automático con MediaPipe, biblioteca de texturas y las 6 escenas de referencia; funciona en 16:9 y 9:16 (y el 3:2 de la referencia). Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «relleno fractal en máscara»

Estilo medido cuadro por cuadro en un reel de referencia (8 s, 1620×1080, 24 fps, 6 escenas) y reconstruido escena por escena. La reconstrucción mide igual que el original en HyperFrames: cortes en los mismos cuadros y movimiento r = 0.98 con desfase 0. Solo visual.

**La idea**: lo único que cambia en todo el video es el interior de una silueta. El fondo y el sujeto son material real; el sujeto se recorta y por dentro se ve una textura fractal distinta **cada cuadro**. Es un golpe visual enorme con muy poco: sirve como gancho, transición o momento «mente abierta» (IA, creatividad, ideas, sueños).

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/relleno_fractal`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia del EDL: `references/EDL.md`) |
| Relleno en máscara (plugin) | `scripts/kit/fx/relleno_fractal.py`: escena `rf_escena`, POST `relleno_mascara`, fondos y párpado |
| Biblioteca de texturas | `scripts/kit/fx/texturas_fractales.py`: `textura(nombre, t, size)`, `ESTILOS`; PNG listas en `scripts/examples/relleno_fractal/texturas/` |
| Modelos de recorte (MediaPipe) | `scripts/models/` (persona y cara/iris). El de multiclase y el de manos se bajan (abajo) |
| Las 6 escenas de referencia | `scripts/examples/relleno_fractal/build_edl.py` |
| Análisis cuadro a cuadro | `references/analisis.md` (192 cuadros: relleno sí/no y estilo), `references/escenas.md` (paridad), `references/texturas.md` |

```bash
pip install opencv-python numpy pillow mediapipe        # y ffmpeg en el PATH
# los modelos se toman de scripts/models solos (RF_MODELS=<carpeta> solo para usar otra)
cd <skill>/scripts/examples/relleno_fractal
python3 gen_texturas.py                                  # regenera texturas (ya vienen hechas)
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 2
python3 ../../kit/proedit.py edl.json salida.mp4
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

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- Cómo pedirlo: `python3 build_edl.py --formato 16:9` escribe `edl_169.json` (1920×1080) y `--formato 9:16` escribe `edl_916.json` (1080×1920); sin argumento sale el 3:2 medido (`edl.json`, 1620×1080). En un EDL propio basta `"w"`/`"h"` o `"formato": "9:16"`.
- Los tamaños (`sujeto.s`, `s` de las manos y del caminante, `r` del halo, brillo de las estrellas) son fracción del **alto en horizontal y del ancho en vertical**: el sujeto mide los mismos píxeles en los dos formatos en vez de salir al doble y cortado. Las posiciones `x`, `y` siguen siendo fracción del cuadro.
- El ojo generado (`fondo.tipo: "ojo"`) se dibuja en vertical sobre un lienzo más ancho, con el ojo a ~0.92 del ancho, y se recorta centrado en él: no se estira ni pierde los lagrimales.
- Medidas del 9:16 de ejemplo (recolocadas en `build_edl.py`, variable `V`): perfil `x .22, y .68, s 1.5`; cuarto `plate_cam s 1.5, x −1.06, y .1` (la persona al centro del recorte vertical); manos `s .30` y `.22` en `(.12, .70)` y `(.86, .24)`; halo `r .44` con silueta `s 1.35, y .76` (el busto sale por abajo); caminante `s .60 → .52`.
- En 16:9 valen las medidas del 3:2 sin cambios.
- Con material propio en vertical: encuadra con `plate_cam` para que el sujeto quede entero dentro del ancho y, si es una silueta recortada, baja `y` hasta que el corte del busto quede fuera del cuadro.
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

## Lo que no se copia

Personas, material ni texturas exactas del original: las texturas son generadas por código y el material es propio o de dominio público.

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
