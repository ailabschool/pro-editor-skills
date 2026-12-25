---
name: documental-filosofia-grabado
description: Úsala para editar por código un mini-documental de filosofía o historia con grabados (título serif con manchas de tinta, foto convertida a grabado, espiral áurea, esculturas, fugas de luz, letras griegas doradas, emblema sobre grabado sepia y logo), en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Documental de filosofía con grabados

Estilo medido cuadro a cuadro en un reel de referencia (15.2 s, 455 cuadros, 16:9, 29.97 fps) y rehecho completo con
material de dominio público. Solo visual: no incluye voz ni música.

**La idea**: 64 planos en 15 segundos. Casi todo es corte seco de 1 a 4 cuadros sobre tres fondos (blanco roto, negro y
sepia), y cuatro planos largos dan el respiro: un grabado con etiqueta, una ventana de película, una escultura y el
cierre con emblema. El dibujo a línea (grabado, espiral áurea) es el hilo que une esculturas, pinturas y fotos.

**Lo que la levanta: dos esculturas filmadas, en color, entre los grabados.** En el ejemplo son un caballo dorado contra las nubes (17 cuadros) y una ninfa de bronce con corona dorada frente al río (59 cuadros, el plano más largo). El plano filmado va limpio: un grabado pegado encima se ve como calcomanía (la opción `grabado_encima` sigue ahí, para fondos lisos). Una foto fija con empuje no engaña a nadie: en la toma se mueven el agua y la luz. Van con `"tono": "museo"` (sombra café, luz crema, color contenido). Si puedes, filma las tuyas en un museo, desde abajo y con la cámara casi quieta.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: las láminas y pinturas vienen en `src/`; las tres tomas filmadas (Coverr, gratis pero no repartibles sueltas) se bajan y cortan con `python3 scripts/kit/material.py scripts/examples/filosofia_grabado`.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/filosofia_grabado`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas

1. **Ritmo**: duración mediana de plano 2 cuadros; 60 % de los planos dura ≤ 3 cuadros. Solo 4 planos pasan de 16 cuadros (18, 21, 60 y 121). Trabaja a 30 fps.
2. **Sin fundidos**: todo es corte. La única transición es la fuga de luz de 2 cuadros; después del humo oscuro van 3 cuadros de blanco.
3. **Blanco roto** `#fcf9fd`, crema `#fef7f2`, tinta `#0b0b0b`. Nunca blanco puro de fondo.
4. **Título**: serif romana en mayúsculas, dos líneas, chico: 0.22 del ancho y 0.11 del alto, al centro. Abre grande en caja (1 cuadro), caja negra (1 cuadro) y se queda chico.
5. **Manchas de tinta**: cambian por corte cada 3–4 cuadros, en bordes y esquinas; no se mueven ni se funden. Una salpicadura fuerte de 1–2 cuadros abre y cierra el tramo. Cierre con negativo-positivo-negativo-positivo (1-2-1-1 cuadros) a escala 1.3.
6. **Espiral áurea**: línea de 0.0016–0.0022 de `u` en láminas; en la ráfaga ocupa x 0.06–0.96, y 0.03–0.97 y alterna línea fina oscura con línea blanca con halo (0.004). Aparece completa; cambia de estilo por corte.
7. **Ráfaga de espiral**: 16 cuadros en 12 planos (2-1-2-1-2-2-1-1-1-1-1-1) con la espiral fija y el fondo cambiando.
8. **Grabado encima de la escultura**: alto 0.30, patrón 1-0-1-1-0 y queda; se completa en ~9 cuadros.
9. **Ventana de película**: 0.681 × 0.728 del cuadro sobre negro, borde duro.
10. **Cierre**: fondo/negro alternando 9 cuadros; emblema de 0.365 de alto que sube de 0.3 a 1 de opacidad en 30 cuadros; subtítulo chico (0.04) en y 0.947 que entra en 4 cuadros; 20 cuadros de negro; logo que entra a 1.145 y se asienta en 15 cuadros, y sale parpadeando.

`u = min(H, 1.15·W)`: los tamaños van en fracción de `u` y las posiciones en fracción del cuadro; la composición por formato está en «Formatos: 16:9 y 9:16».

## Técnicas → escena

| Técnica | Escena o parámetro | Claves principales |
|---|---|---|
| Título con manchas | `hf_titulo` | `lineas`, `tam`, `escala`, `caja`, `negativo`, `manchas` (semilla), `nivel` |
| Foto → grabado sobre papel | `hf_lamina` `modo: "grabado"` | `src`, `alto`, `lineas`, `zona`, `asentar` |
| Grabado real, hoja, lámina a cuadro | `hf_lamina` `modo: "tinta" \| "hoja" \| "lleno"` | `papel`, `dx`, `negativo`, `marca` |
| Espiral áurea | `espiral` dentro de `hf_lamina`/`hf_plano`, o gráfico `hf_espiral` | `caja` o `alto`, `vertical`, `flipx`, `estilo`, `grosor`, `dibujo` |
| Foto o video con look | `hf_plano` | `tono`, `zoom`, `foco`, `pasos`, `temblor`, `encaje`, `gain`, `sobre`, `desenfoque`, `rot` |
| Etiqueta chica | `hf_plano` `etiqueta` | `texto`, `x`, `y`, `tam` |
| Ventana sobre negro | `hf_plano` `ventana` | `w`, `h`, `cy` |
| Grabado que se dibuja encima | `hf_plano` `grabado_encima` | `src`, `x`, `y`, `alto`, `desde`, `patron`, `dibujo` |
| Fuga de luz | `hf_fuga` | `tipo`, `tinte`, `nivel`, `trazo` |
| Letras doradas | `hf_letras` | `filas`, `alto`, `oro` |
| Inscripción de piedra mezclada | `hf_plano` `inscripcion` | `desde`, `hasta`, `hasta_x`, `alpha` |
| Emblema + subtítulo | `hf_emblema` | `src`, `tono`, `diam`, `parpadeo`, `alpha`, `subs`, `sub` |
| Logo | `hf_logo` | `stops`, `escala`, `asienta`, `entra`, `parpadeo_fin`, `textos` |
| Blanco / negro | `hf_liso` | `color` |
| Manchas sobre cualquier plano | gráfico `hf_manchas` | `seed`, `cada`, `nivel` |

Looks de `tono`: `bn_duro`, `bn_pintura`, `bn_negro`, `bn_suave`, `calido`, `sepia`, `oscuro`, `nube`, `cosmos`, `ailab`. Detalle y ejemplos de JSON en `references/escenas.md`; tabla de planos y medidas en `references/analisis.md`; motor en `references/EDL.md`.

## Receta

1. Copia `scripts/` a tu carpeta de trabajo. Requiere python3, opencv-python, numpy, pillow y ffmpeg.
2. Reúne material de dominio público (The Met Open Access, NASA, archive.org) en `examples/<tu_video>/src/` y anótalo en `CREDITS.md`. Hacen falta: 1 busto o cabeza para convertir a grabado, 2–4 grabados reales, 4–6 esculturas, 2–3 pinturas, 1 clip de película, 1 foto de nubes o cielo y 1 grabado de ciudad o paisaje.
3. Edita `scripts/examples/filosofia_grabado/build_edl.py`: cambia las rutas, el texto (`TIT`, `SUBS`, `ETIQUETA`) y los `foco`/`zoom` de cada foto. Conserva las duraciones.
4. Genera y revisa cuadros sueltos antes de renderizar:
   ```
   cd scripts/examples/filosofia_grabado
   python3 build_edl.py            # 16:9 -> edl.json      (--hd para 1920x1080)
   python3 build_edl.py --ailab    # 9:16 -> edl_ailab.json
   python3 ../../kit/proedit.py edl.json --still 185 cuadro.png
   python3 ../../kit/proedit.py edl.json salida.mp4
   ```
   El render de 455 cuadros a 1280×720 tarda unos 25 s.
5. Para adaptar a una voz, alarga los planos largos (grabado con etiqueta, ventana, escultura, emblema) y deja las ráfagas con sus cuadros.

Notas de uso:
- En `hf_plano` y `hf_emblema` el look se llama `tono`. No uses `look`, `hold` ni `step` en estas escenas.
- Todas las escenas llevan `"clean": true` (el acabado del motor las ensuciaría).
- `modo: "grabado"` y `grabado_encima` recortan el sujeto con GrabCut la primera vez y guardan la máscara en `.hf_cache/` junto al EDL. Funcionan con fotos de estudio de fondo liso; si el recorte falla, pon `recorte: false` y usa `zona`.
- `encaje: "alto"` es para fotos verticales en cuadro horizontal: rellena los lados con la foto desenfocada.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/documental-filosofia-grabado.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Las dos variantes existen en los dos formatos; `--formato` elige la composición y `--ailab` la marca (son independientes):

```bash
python3 build_edl.py                          # base 16:9  -> edl.json            (1280×720, --hd 1920×1080)
python3 build_edl.py --formato 9:16           # base 9:16  -> edl_916.json        (720×1280, --hd 1080×1920)
python3 build_edl.py --ailab                  # AI Lab 9:16 -> edl_ailab.json
python3 build_edl.py --ailab --formato 16:9   # AI Lab 16:9 -> edl_ailab_169.json
```

En un EDL a mano pon `"w"`/`"h"` (o `"formato": "9:16"`) y usa las medidas de su columna; el motor no las cambia solo:

| Valor | 16:9 | 9:16 |
|---|---|---|
| Título `tam` (serif) y `escala` del cuadro 0 | `[.027, .054]`, 2.9 | `[.036, .072]`, 1.2 (ancho ≈ 0.85 W) |
| `caja_w` × `caja_h` (blanca / negra) | .80×.86 / .355×.38 | .9×.3 / .78×.16 |
| Ventana de película `w` × `h` | .681 × .728 | .9 × .3 (franja apaisada sobre negro) |
| Esculturas `encaje: "alto"`, `zoom` | 1.45–2.7 con empuje `[a, b]` | 1.1–2.3 fijo (sin empujes repetidos) |
| Espiral áurea | `caja: [.06, .03, .96, .97]` (apaisada) | `alto: .86, vertical: true` (de pie) |
| Primer plano de ojos `zoom` / etiqueta `x` | 4.2 / .22 | 2.6 / .30 |
| Subtítulo `tam`, `y` | .04, .947 | .05, .72 (área segura) |
| Logo `diam`, `cy`; rótulos AI Lab `y` | .646, .514; .775 y .865 | .56, .47; .66 y .72 |

El título nunca pasa del ancho del cuadro y el subtítulo y los rótulos del logo se reducen si no caben en 0.88 W.

## QA

- Cuenta los cortes: el tramo del título debe cambiar de manchas en los cuadros 3, 4, 8, 11, 15, 19 y 21.
- El título se lee en el cuadro 2 y no se mueve entre manchas.
- La espiral queda en el mismo lugar durante toda la ráfaga.
- El grabado encima cae sobre la cabeza de la escultura (ajusta `x`, `y` con `--still`).
- Ningún texto toca el borde; en 9:16 el subtítulo va en y ≤ 0.75.
- Revisa que no queden desnudos completos a cuadro si la marca no los quiere: sube `zoom` y baja `foco` en esculturas y láminas.
- Paridad lograda con el original: energía r 0.926 con desfase 0; luma 0.99 y contraste 1.09.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera el 9:16 (720×1280, `--hd` para 1080×1920) con estas reglas:

- Montserrat (Black en el título, Bold en subtítulo y marca); negro, blanco y naranja `#ff7a1a`.
- Papel blanco `#ffffff`; la espiral luminosa, el emblema y el logo van en naranja.
- El título en pantalla aparece solo en el gancho (cuadros 0–25).
- Sin zooms repetidos: en vertical todos los `zoom` son fijos; el movimiento viene de los cortes y del temblor.
- Subtítulo en y 0.72, dentro de la zona segura.
- Cierre con la marca «AI LAB SCHOOL» y la llamada «Comenta IDEA y síguenos»; cambia la palabra clave por la del video.
- Tema del texto: IA y aprendizaje, en español de México.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien un grabado completo, quieto; después, escultura o ruina en video. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Definición.** El concepto, como entrada de diccionario.
   ```json
   {"pieza": "definicion", "dur": 96, "palabra": "areté", "clase": "sustantivo, griego", "texto": "Ser *excelente* en lo que te toca ser.", "piel": "documental-filosofia-grabado"}
   ```
2. **Línea de tiempo.** La línea de los que lo pensaron.
   ```json
   {"pieza": "linea", "dur": 155, "hitos": [{"cuando": "399 a.C.", "texto": "Sócrates elige *quedarse*"}, {"cuando": "62", "texto": "Séneca se retira a *escribir*"}, {"cuando": "180", "texto": "Muere Marco Aurelio; queda su *cuaderno*"}], "piel": "documental-filosofia-grabado"}
   ```
3. **Cita.** La frase, dentro del marco dorado.
   ```json
   {"pieza": "cita", "dur": 96, "texto": "Primero *piensa*. Luego habla menos.", "autor": "Nombre del filósofo", "cargo": "obra", "piel": "documental-filosofia-grabado"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "documental-filosofia-grabado", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua documental-filosofia-grabado
python3 scripts/kit/bloques.py --combina documental-filosofia-grabado
```

- **Pega directo con**: `subtitulo-repartido-en-pantalla`, `montaje-tarjetas-apiladas`, `cinematographic-text`, `frase-apilada-tipografias`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `montaje-cabeza-parlante-cortes`, `montaje-biografia-texto-grande`, `kinetic-typography-video-ensayo`.
- **Evita juntarla con**: `tecleo-matriz-de-puntos`, `glitch-onirico-terminal`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
