---
name: portal-iris-zoom
description: "Úsala para editar por código el efecto “portal en el iris”: zoom a un ojo macro hasta que la pupila se vuelve una ventana circular a otra imagen, la ventana crece, corta a una ráfaga de planos de 2 cuadros en positivo/negativo y regresa a la pupila; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Portal en el iris (zoom a la pupila)

Reconstruye el reel de referencia DfSJ2P5hE-3 (7.3 s, 175 cuadros a 23.976 fps) con el motor `proedit`.
Solo lo visual. Mediciones completas en `references/analisis.md`; fichas por técnica en `references/escenas.md`;
claves generales del EDL en `references/EDL.md`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/portal_iris`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hace el efecto (reglas medidas)

1. **Látigo**: arranca en piel (sobre la ceja) y baja al ojo en 4 cuadros con desenfoque vertical; cada cuadro recorre
   la mitad del anterior (1.2 → 0.62 → 0.30 → 0.08 altos de cuadro).
2. **Espera**: 15 cuadros de ojo macro quieto (respira +1 %). Pupila en (0.464 W, 0.445 H), radio 0.117 H; iris 0.455 H.
3. **Parpadeo**: la pupila se pone blanca · negra · blanca, 1 cuadro cada una.
4. **La pupila es la ventana**: mismo centro y mismo radio. El ojo se escala anclado en la pupila; no hay un círculo
   aparte. Borde duro, sin aro ni brillo, apenas irregular (±2 %).
5. **Empuje**: 6 cuadros lentos (+1 %/cuadro) y luego el radio crece +0.0235 H por cuadro (lineal en radio) hasta 0.76 H.
6. **Corte**: la ventana no llega a llenar el cuadro; en 0.76 H se corta a cuadro completo. El contenido ya estaba
   en su lugar, así que el corte no salta.
7. **Ráfaga**: cada imagen dura **2 cuadros**; cada motivo **6 cuadros** = positivo · negativo (o gris oscuro) · positivo.
   Cortes secos. A veces un salto de escala de 5–25 % entre estados. Casi todo en blanco y negro; color solo de acento.
8. **Regreso**: el contenido reaparece como ventana en 0.82 H y encoge −0.0185 H por cuadro; en la pupila normal el
   retroceso acelera 4 cuadros y frena en seco. Espera de 10 cuadros y látigo de vuelta a la piel.

## Técnica → cómo se pide

Todo es una escena: `{"scene": "ip_portal", "dur": 175, ...}` (plugin `scripts/kit/fx/ip_portal_iris.py`).

| Técnica | Clave del plano |
|---|---|
| Ojo macro por código | `"ojo": {}` (opciones: `cx`, `cy`, `r_pupila`, `r_iris`, `iris`, `iris_claro`, `piel`, `esclera`) |
| Ojo desde una foto | `"ojo": {"src": "src/ojo.jpg", "centro": [x, y], "r_pupila": r}` |
| Zoom anclado en la pupila | `"radio": [[cuadro, r/H], ...]` (escala = r / 0.117) |
| Látigo | `"pan": [[cuadro, altos], ...]`; `"obturador": 0.5` |
| Ventana en la pupila | `"ventana": [desde, hasta]`, `"dentado": 0.018`, `"escala_contenido": 0.6`, `"r_lleno": 0.78` |
| Cuadro completo | `"lleno": [desde, hasta]` |
| Qué se ve | `"contenido": [[cuadro, {"gen": ..., "var": "pos|neg|gris|osc|negc", "z": 1, "blur": 0, "mezcla": [item, a], "bulto": r}], ...]` |
| Aro de color (opcional) | `"borde": {"color": "#ff7a1a", "px": 0.007, "brillo": 0.5}` |

Generadores (`gen`): `blanco`, `negro`, `marmol`, `nube`, `venas`, `multitud`, `ojo_ascii`, `ojo_puntos`, `malla`,
`manos_lineas`, `figura_ondas`, `tunel`, `termico`, `rayosx`, `imagen` (archivo con `recorte`, `inv`, `espejo`,
`duotono`, `acentos`). Para un motivo nuevo añade una función `g_nombre(W, H, it)` al diccionario `GEN`.

## Receta

1. Copia `scripts/examples/portal_iris/` y edita `build_edl.py`: las tablas `RADIO` y `PAN` ya traen los valores
   medidos; cambia solo la lista `C` (contenido). `tres(f, item)` crea un motivo de 6 cuadros.
2. Para otra duración conserva las pendientes (+0.0235 H y −0.0185 H por cuadro) y la cadencia de 2 cuadros; alarga
   la ráfaga añadiendo motivos, no estirando cada uno.
3. Material propio: imágenes de dominio público o CC0 con `gen: "imagen"`; anótalas en `CREDITS.md`.
4. Prueba con cuadros sueltos antes del render:
   `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 44 cuadro.png`
5. Render: `python3 ../../kit/proedit.py edl.json salida.mp4` (175 cuadros en 1080p tardan 1–2 min; la placa del ojo
   se genera una vez, ≈10 s, y queda en la carpeta temporal).

## QA

- La pupila/ventana no se mueve del punto (0.464, 0.445) durante el zoom.
- Ninguna imagen de la ráfaga dura más de 2 cuadros iguales; ningún motivo más de 7.
- El corte a cuadro completo (y el de regreso) no cambia la posición del contenido.
- Blancos y negros puros en la ráfaga: `finish` con `vignette` 0, `bloom` 0, `cap` 1.
- Con HyperFrames: `measure energy REF.mp4 TUYO.mp4` debe dar r ≥ 0.9 y lag 0 (la reconstrucción da r 0.927,
  mean_ratio 1.05; look: luma ×1.10, contraste ×0.93, saturación ×1.21).
- Nada de fotogramas, personas ni marcas del reel original.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Medido en 16:9 (1920×1080); el mismo EDL sale en vertical 9:16 (1080×1920) sin cambiar `radio` ni `pan`.

- **Cómo pedirlo**: `python3 build_edl.py --formato 9:16` (o con `--ailab`) escribe `edl_916.json` / `edl_ailab_916.json`; sin argumento escribe los 16:9 de siempre. En un EDL propio: `"w": 1080, "h": 1920` o `"formato": "9:16"`.
- **Unidad**: en 16:9 `radio`, `pan` y `borde.px` van en altos de cuadro; en vertical (y 1:1) el plugin los mide contra el **lado corto** (el ancho, 1080). El iris (0.455) llena el ancho igual que en 16:9 llena el alto, y la ventana con `radio` 0.78 cubre todo el ancho y el 88 % del alto antes del corte a cuadro completo.
- **Ojo**: es el mismo ojo 16:9 visto por una ventana vertical; la placa se dibuja con más piel arriba (ceja) y abajo (párpado inferior y mejilla). La pupila queda en x 46 %, y 44.5 % del cuadro. Con foto (`ojo.src`) la escala también sigue al lado corto: usa una foto con piel suficiente arriba y abajo.
- **Ráfaga a cuadro completo**: `manos_lineas` y `termico` se giran 90° (una mano entra por arriba y otra por abajo); `ojo_puntos` y `ojo_ascii` se dibujan apaisados y centrados sobre negro; las imágenes (`imagen`) se recortan a cubrir: revisa que el `recorte` deje el motivo al centro.
- **Texto** (solo versión de marca): el título del motor va en fracción del alto; en vertical usa `size` 0.085 y `y` 0.70 (dentro del área segura, 13 %–76 %).

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json`:

- Aro del portal naranja **#ff7a1a** (`borde` con `px` 0.007 y `brillo` 0.5); resto en negro y blanco.
- **Una sola palabra** en Montserrat Black, blanca, solo en el gancho (cuadros 8–22, durante la espera), abajo al
  centro. Ningún texto durante el zoom ni la ráfaga.
- Un solo empuje y un solo regreso: no repitas el zoom dentro de la misma pieza.
- Motivos de la ráfaga sobre IA y aprendizaje (redes, mallas, datos, manos, figura) en blanco y negro con acento naranja.
- Cierre fuera de este efecto: tarjeta negra con el llamado a comentar y seguir.

## Límites

- El ojo generado tiene la forma, el color y el encuadre del original pero es menos fotográfico; para más realismo
  usa una foto macro CC0 con `ojo.src`.
- Los motivos del ejemplo sustituyen a los del reel (grabados CC0 del Cleveland Museum y gráficos por código).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien un plano cerrado de la cara, para que el ojo ya esté ahí; después, la imagen que estaba dentro de la pupila, a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** Antes de entrar a la pupila: la pregunta.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿Qué *ves* cuando miras?", "piel": "portal-iris-zoom"}
   ```
2. **Dato.** Al salir, dale un segundo quieto con una sola cifra.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 3, "sufijo": "", "texto": "segundos sin *parpadear*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "portal-iris-zoom"}
   ```
3. **Puente sin palabra.** Encadena otro ojo: el círculo tapa y destapa.
   ```json
   {"puente": "", "dur": 14, "piel": "portal-iris-zoom"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "portal-iris-zoom", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua portal-iris-zoom
python3 scripts/kit/bloques.py --combina portal-iris-zoom
```

- **Pega directo con**: `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `cinematographic-text`.
- **Con puente**: `montaje-relleno-fractal`, `glitch-onirico-terminal`, `subtitulado-luminoso`.
- **Evita juntarla con**: `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
