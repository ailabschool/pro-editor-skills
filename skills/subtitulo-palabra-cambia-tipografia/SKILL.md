---
name: subtitulo-palabra-cambia-tipografia
description: "Úsala para subtitular por código con el texto repartido en pantalla y, además, una palabra clave que de pronto cambia de tipografía muchas veces (cada 2 cuadros: sans, rótulo, píxel, símbolos, losa, itálica) mientras el resto queda quieto; desde palabras.json, en 16:9, 9:16 o 1:1. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtítulo con palabra que cambia de tipografía

El mismo subtítulo repartido de `subtitulo-repartido-en-pantalla` (bloque de palabras de tamaños mezclados que cae en
distintas partes del cuadro) más el gesto que lo hace reconocible: **una palabra clave parpadea entre tipografías** mientras
las demás no se mueven. Medido en el reel [DdNV-5dRAqI](https://www.instagram.com/reel/DdNV-5dRAqI/) (la palabra «music»,
cuadros 30–79) y reconstruido con el gráfico `sr_subtitulo` del plugin `sr_subtitulo_repartido`. Solo visual.

Lee primero `subtitulo-repartido-en-pantalla` para el acomodo, los tamaños y el EDL completo; aquí está solo lo del ciclo.
Si lo que buscas es una frase sobre fondo liso cuya ÚLTIMA palabra cicla tipografías, es `frase-apilada-tipografias`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/subtitulo_repartido`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay
- `scripts/kit/fx/sr_subtitulo_repartido.py` y `scripts/kit/fx/pv_palabra_viaje.py`; fuentes del ciclo en
  `scripts/kit/fonts/pv/` (Righteous, VT323, Alfa Slab One, IBM Plex Mono, DejaVu Sans).
- `scripts/examples/subtitulo_repartido/`: `edl_ciclo_169.json`, `edl_ciclo_916.json`, `edl_ailab_169.json`,
  `edl_ailab_916.json` (los genera `build_edl.py`).
- `references/subtitulo-repartido.md` con las medidas.

## Reglas medidas del ciclo
- **2 cuadros por tipografía** a 24 fps (12 cambios por segundo); 6 estados, periodo de 12 cuadros.
- Orden medido: sans negrita → rótulo geométrico → mono de píxel → símbolos (la palabra se vuelve ≉✱∗✕⌋♪) → serif de
  losa → itálica gruesa. El contraste entre estados vecinos es lo que se nota: nunca dos sans seguidas.
- El **borde izquierdo y la línea base no se mueven**; cambia el ancho. Por eso la palabra va sola en su renglón o
  con espacio reservado a la derecha (el plugin reserva el ancho mayor del ciclo).
- Empieza a ciclar en el cuadro en que se dice y sigue hasta que el bloque se va.
- **Una sola palabra por frase**, y no en todas las frases: 1 de cada 3–4 frases como máximo. Si todo parpadea, nada destaca.
- La palabra que cicla es la importante de la frase: va en tamaño fuerte (alto de x 0.065–0.083 del lado corto).

## EDL (lo que se añade al gráfico `sr_subtitulo`)
```json
{"type": "sr_subtitulo", "over_finish": true, "start": 0, "dur": 270, "palabras": "palabras.json",
 "modo": "alternar", "font": "sans_xb", "tracking": -0.065, "color": "auto",
 "cicla": ["IA", "aprende"], "cycle_frames": 2}
```
| Clave | Qué hace |
|---|---|
| `cicla` | Palabras que ciclan (se comparan sin mayúsculas ni puntuación). O `"cicla": true` en esa palabra de `palabras.json` si solo debe ciclar una de sus apariciones. |
| `cycle_frames` | Cuadros por tipografía (2). Con 3 se lee mejor en pantallas chicas; con 1 es estrobo, evítalo. |
| `ciclo` | Lista de tipografías en orden. Por defecto `["sans", "display", "pixel", "dingbat", "slab", "italic"]`. Acepta cualquier `.ttf` de `kit/fonts/`. |
| `cicla_dur` | Cuadros que dura el ciclo; después la palabra se asienta. 0 = cicla mientras esté en pantalla (lo medido). Con 24–36 es «de repente cambia y se queda». |
| `cicla_fin` | Tipografía en la que se asienta al terminar `cicla_dur` (por defecto, la del resto del texto). |

## Formatos: 16:9, 9:16 y 1:1

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
Igual que la skill base: cambia `"w"`/`"h"` o `"formato"` y el bloque se acomoda en el área segura de cada formato
(tabla en `subtitulo-repartido-en-pantalla`). El ciclo no depende del formato: los tamaños van en fracción del lado
corto. En 9:16 la palabra que cicla con la tipografía más ancha (píxel, losa) puede llegar al borde del área segura:
el plugin la reduce sola; si queda chica, acorta la palabra o baja `xh`.

## Receta
1. Arma el subtítulo repartido (skill base) y revisa que se lea sin el ciclo.
2. Elige las palabras que ciclan: el concepto del video (una marca, «IA», el verbo de la promesa). Escríbelas en `cicla`.
3. Mira 6 cuadros seguidos de una palabra que cicla (`--still` en f, f+2, f+4…): los seis estados deben verse distintos
   y ninguno debe encimarse con la palabra vecina.
4. Render y revisa en teléfono a velocidad normal: la palabra debe leerse en al menos dos de sus estados.

## QA
- Una palabra que cicla por frase, y frases sin ciclo entre una y otra.
- El borde izquierdo de la palabra no baila; la palabra siguiente no se mueve cuando cambia el ancho.
- El estado de símbolos dura solo `cycle_frames` cuadros (no se lee, es textura): si la palabra tiene 2 letras, quita
  `"dingbat"` del `ciclo`.
- Aviso de fotosensibilidad: 12 cambios por segundo en una palabra chica está bien; no lo apliques a texto que llene
  el cuadro.

## Versión AI Lab School
Texto en Montserrat ExtraBold blanco, la palabra que cicla en naranja #ff7a1a con este ciclo (Montserrat manda y las
otras dan el contraste):
`"ciclo": ["Montserrat-Black.ttf", "serif", "pixel", "Montserrat-BlackItalic.ttf", "slab", "mono"]`, `"color_fuerte": "#ff7a1a"`.
Ejemplos: `edl_ailab_169.json` y `edl_ailab_916.json`.

## Errores ya vistos
- Ciclar dos palabras de la misma frase: se pierde la jerarquía.
- Ciclo con tipografías parecidas (tres sans): no se percibe el cambio, solo un temblor.
- Palabra que cicla pegada a otra en el mismo renglón sin reservar ancho: se enciman en el estado más ancho.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien subtítulo repartido normal, para que el cambio sorprenda; después, un plano limpio sin texto, mínimo un segundo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** La palabra que cambia de letra es la respuesta: primero haz la pregunta.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿Qué quieres *aprender*?", "piel": "subtitulo-palabra-cambia-tipografia"}
   ```
2. **Lista.** Enumera las versiones de esa palabra: cada punto es una cara distinta.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Aprender es *probar*", "puntos": ["Hazlo mal", "Pregunta por qué", "Hazlo otra vez"], "piel": "subtitulo-palabra-cambia-tipografia"}
   ```
3. **Cierre.** Cierre donde la palabra clave vuelve a cambiar.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Comenta *IA*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "subtitulo-palabra-cambia-tipografia"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "subtitulo-palabra-cambia-tipografia", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua subtitulo-palabra-cambia-tipografia
python3 scripts/kit/bloques.py --combina subtitulo-palabra-cambia-tipografia
```

- **Pega directo con**: `montaje-tarjetas-apiladas`, `montaje-cabeza-parlante-cortes`, `cinematographic-text`, `montaje-documental-archivo-tipografico`, `portal-iris-zoom`.
- **Con puente**: `montaje-biografia-texto-grande`, `siluetas-tipografia-experimental`, `comparativa-boceto-final`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
