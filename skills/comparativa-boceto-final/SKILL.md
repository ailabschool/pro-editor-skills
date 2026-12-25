---
name: comparativa-boceto-final
description: "Úsala para editar por código un reel «Boceto vs Video final»: dos tarjetas fijas sobre fondo oscuro (boceto a lápiz generado desde el plano y su versión final animada) que cambian juntas por corte seco, con etiquetas pixel, zoom-out de entrada y versión AI Lab School; en 9:16 (tarjetas verticales) o 16:9 (apaisadas). Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Comparativa «Boceto vs Video final» (storyboard ↔ plano terminado)

Formato medido cuadro por cuadro en un reel vertical de 12.8 s (1080×1920, 25 fps). A la izquierda una tarjeta chica blanca
con el **boceto a lápiz**; a la derecha una tarjeta 1.35× más grande con el **plano final**. Las dos cambian juntas, plano a
plano, por corte seco. El ejemplo, **«Primero fue un rayón»** (14 s, 349 cuadros), lo aplica a una banda de metales filmada a
contraluz: azul, magenta, naranja y rojo. Solo visual (sin voz ni audio).

**La gracia está en el final**: el boceto promete poco y la tarjeta de junto deslumbra. Si el final es un gráfico, una captura
o una toma gris, el formato se cae. Busca tomas de un solo sujeto, un color fuerte y una silueta que se entienda en chico.

El boceto **no se dibuja a mano**: `bf_boceto()` lo saca del propio plano final (bordes + sombreado rayado, blanco y negro).

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: son 13 clips de Mixkit que no se pueden repartir sueltos; tráelos una vez con `python3 scripts/kit/material.py scripts/examples/boceto_final` (necesita internet).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/boceto_final`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Plugin | `scripts/kit/fx/bf_boceto_final.py`: escena `bf_comparativa`, función `bf_boceto()`, gráfico `bf_boceto`, generadores del final |
| Ejemplo: 12 pares | `scripts/examples/boceto_final/build_edl.py` (`--ailab` para la versión de marca) |
| Mediciones y fichas | `references/analisis.md` (cajas, entrada, tabla de pares, paridad), `references/escenas.md` |
| Fuentes | Pixelify Sans (OFL, la del original) en `scripts/kit/fonts/bf/`, Instrument Serif, Montserrat |

```bash
pip install opencv-python numpy pillow            # y ffmpeg en el PATH
cd <skill>/scripts/examples/boceto_final
python3 ../../kit/material.py .                   # una vez: baja los clips
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 60 s.png     # revisa stills primero
python3 ../../kit/proedit.py edl.json out.mp4                                        # ~15 s de render
python3 build_edl.py --ailab && python3 ../../kit/proedit.py edl_ailab.json ailab.mp4
```

## Reglas medidas (no las cambies sin motivo)

**Composición (fracción del cuadro 1080×1920)**
- Boceto: x .0296, y .3630, ancho .3907, alto .3547 (422×681 px). Blanco, sin borde ni sombra.
- Final: x .4463, y .2365, ancho .5287, alto .4813 (571×924 px). Filo blanco de 2 px, sin sombra.
- Las dos tarjetas tienen proporción 0.62 y **terminan a la misma altura** (y = .718); 28 px entre ellas.
- El 28 % inferior del cuadro queda vacío (ahí cae la interfaz de la app) y el 24 % superior también.
- Etiquetas: Pixelify Sans Regular, blanco puro, tracking +0.045 em, sin sombra; tamaño .0307 del alto (boceto) y .0380
  (final); cada una centrada sobre su tarjeta, 29 px arriba.
- Fondo: `#090909` con un panel de capas de editor a ~11 % de opacidad (filas cada 27 px) que se apaga hacia la derecha.
  Quieto, sin grano. Se intuye, no se lee.

**Tiempo**
- Entrada: un solo zoom-out de **18 cuadros**, 1.33 → 1.0, de todo el cuadro, con frenado exponencial. Es la única
  animación del marco: después las tarjetas no se mueven, no rebotan y no se funden.
- Entre pares: **corte seco** en las dos tarjetas a la vez. (El original desfasa el boceto 1–2 cuadros en tres cortes;
  es opcional con `fb`.)
- 9 pares en 12.8 s: media de 35 cuadros (1.4 s) por par; gancho de 13 cuadros; el más largo 66.
- El boceto es **una imagen fija por par** aunque el final tenga 2–3 sub-planos; corresponde al momento clave del final.
- El final corre a **20 fps dentro de 25** (se repite 1 de cada 5 cuadros); el gancho y el estallido van cuadro por cuadro.

**Boceto**
- Papel blanco aunque el final sea negro o de color: la sombra se calcula contra el tono dominante del plano.
- Contorno negro ≈ 2 px (en 422 de ancho), sombreado con rayas a ~45° en tres niveles, rayitas tenues en el papel vacío.
- **Contraluz** (figura negra sobre color): `"boceto": {"silueta": true}` usa `bf_silueta()`: contorno a dos pasadas con temblor de mano, relleno de rayado denso y papel limpio. Si el piso es oscuro y se pega a los pies, da el corte de negro a mano (`"silueta": 34`).
- **Penumbra** (cara, metal): `"aclara": true` abre las sombras antes de sacar la línea.
- Las palabras (`textos`) se escriben aparte en gris sobre el boceto, no pasan por el filtro.
- Planos de solo texto: filas de guiones «por definir» arriba y abajo (`boceto.filas`).

## Técnicas → función / EDL

| Técnica | Cómo |
|---|---|
| Marco completo (fondo, tarjetas, etiquetas, entrada) | plano `{"scene": "bf_comparativa", "dur": N, "clean": true, "pares": [...]}` |
| Un par | `{"f": 44, "fb": 45, "clave": 30, "boceto": {...}, "planos": [...]}` |
| Plano → boceto | automático por par (`clave` = cuadro local del final); `bf_boceto(img, w, h, trazo, sombreado, rayado_fondo, detalle)` |
| Boceto de una silueta / de un plano oscuro | `"boceto": {"silueta": true}` / `"boceto": {"aclara": true, "detalle": 0.8}` |
| Boceto propio | `"boceto": {"src": "src/mi_boceto.png"}` (o `"convertir": true` para pasarlo por `bf_boceto`) |
| Final de material | plano `{"src": "src/clip.mp4", "dur": 31, "in": 1.9, "cam": {"s": [1, 1.16]}, "look": "none"}` |
| Salto a encuadre cerrado bajo el mismo boceto | dos planos seguidos del mismo `src` con `cam` distinta |
| Encuadre que llega desenfocado y se asienta | `"aterriza": 8` + `cam.ease: "out"` |
| Ráfaga (un color y su boceto cada 8 cuadros) | cinco pares seguidos de 8 cuadros |
| Palabra sobre el final (serif cursiva con arco punteado, o sans cursiva) | `"textos": [{"t": "Aire", "fuente": "serif", "size": .13, "x": .27, "y": .13, "arco": [.46, .34]}]` |
| Gancho: palabra que cambia de color por cuadro | `{"gen": "palabra", "dur": 13, "texto": "Aprende", "cadencia": 0}` |
| Interfaz con barra de progreso | `{"gen": "terminal", "dur": 22, "lineas": [...], "de": 40, "a": 62}` |
| Estallido de cómic de 5 cuadros | `{"gen": "estallido", "dur": 5, "cadencia": 0}` |
| Imágenes que salen volando | `{"gen": "vuelo", "dur": 29, "srcs": [...], "n": 14}` |
| Botón que se oprime | `{"gen": "boton", "dur": 17, "texto": "Empezar hoy"}` |
| Objeto casi quieto sobre degradado | `{"gen": "objeto", "dur": 39}` |
| Cierre con icono de píxeles y remate | `{"gen": "cierre", "dur": 36, "texto": "Sigue", "remate": "APRENDIENDO"}` |
| Antes/después dentro de otro video | gráfico `{"type": "bf_boceto", "caja": [x, y, w, h], "hasta": 0.5}` |
| Cambiar cajas, etiquetas, filo, fondo, entrada | claves `caja_boceto`, `caja_final`, `etiquetas`, `borde`, `fondo`, `entrada` de la escena |

## Receta

1. **Lista de pares**: 6–8 tomas **filmadas**, de preferencia del mismo rodaje y cada una con su color. Empieza con la más
   fuerte (es tu miniatura) y cierra con una tarjeta de texto que diga la idea. Los generadores (`palabra`, `terminal`,
   `estallido`, `boton`, `objeto`) siguen en el plugin, pero úsalos de uno en uno: varios seguidos se ven a plantilla.
2. **Copia `build_edl.py`** y cambia `pares`. Respeta el ritmo: 1–1.7 s por par, cortes secos, un par largo (2.5 s)
   con cambios de encuadre a la mitad.
3. **Elige `clave`** de cada par: el cuadro donde la composición se lee mejor (sujeto completo, texto ya puesto).
4. **Ajusta el boceto por par** si hace falta: `sombreado` 0.3–0.7, `detalle` 0.7–1 (menos = más limpio),
   `rayado_fondo` 0 en planos de texto, `filas` en planos de solo texto.
5. **Stills** de un cuadro por par (`--still`), luego el render completo.
6. Material: tomas con licencia clara; anota cada fuente en `CREDITS.md`.

## QA

- [ ] Las dos tarjetas terminan a la misma altura y nada toca el 28 % inferior.
- [ ] Boceto y final son **el mismo cuadro**: si el final cambia de sujeto, cambia de par. En primeros planos el boceto se vuelve manchas: usa como `clave` un plano abierto.
- [ ] El boceto de cada par se reconoce como el mismo encuadre que su final (pon los dos lado a lado en el still).
- [ ] El boceto es blanco: si salió gris o negro, baja `sombreado` o cambia `clave` a un cuadro con el fondo limpio.
- [ ] Los cortes del boceto y del final caen en el mismo cuadro (o con el desfase que pusiste a propósito).
- [ ] Solo hay una animación del marco (la entrada). Ninguna tarjeta se mueve después.
- [ ] El fondo se intuye pero no se lee; ninguna fila compite con las etiquetas.
- [ ] `measure cuts` de HyperFrames da los cortes en los cuadros de tu tabla; `measure energy` contra el original r ≥ 0.8 si usaste sus tiempos.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/comparativa-boceto-final.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- **Cómo pedirlo:** `python3 build_edl.py [--ailab]` → 1080×1920 (lo medido); agrega `--formato 16:9` →
  `edl_169.json` / `edl_ailab_169.json` (1920×1080). A mano basta cambiar `"w"`/`"h"`: el plugin recompone solo.
- **Composición 16:9:** las dos tarjetas pasan a apaisadas 16:9, lado a lado y con los bordes de abajo alineados:
  boceto `[0.025, 0.415, 0.40, 0.40]` (768×432 px) y final `[0.445, 0.28, 0.535, 0.535]` (1027×578 px). 1:1: tarjetas 4:5.
  Con `caja_boceto` / `caja_final` pones las tuyas.
- **Texto:** etiquetas, hueco, título y panel de capas se miden con lado corto × 16/9 (lo mismo que el alto en vertical):
  «Video final» sigue en 73 px. Si usas `titulo`, se sube encima del boceto; `titulo.x` lo mueve.
- **Dentro de la tarjeta apaisada** los generadores se recomponen: `terminal` conserva la forma de la ventana (alto 0.5
  de la tarjeta), `boton` y `cierre` usan el alto como referencia (icono + dos líneas caben), `estallido` y `vuelo` miden
  con el lado corto, y los `textos` sobre material usan `size` × lado corto (en `--formato 16:9` suben × 1.25).
- El material se recorta a la tarjeta (cover): la función `t()` del ejemplo recibe una toma y un encuadre para cada formato (`sax` / `sax_v`).

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json`: la misma pieza con dos cambios y nada más.

- **Filo naranja apagado `#e07a2a`** de 3 px en la tarjeta final.
- **Cierre en un renglón** serif chico: «Comenta "BOCETO" y síguenos».
- Sin título encima, sin otra tipografía y sin retícula: la marca se nota por el filo, no por llenar el cuadro.
- Temas que funcionan: prompt ↔ imagen generada, guion ↔ video, apunte de clase ↔ proyecto del alumno.

## Límites conocidos

- El boceto automático es más tosco que uno dibujado: contorno menos limpio y sombreado más plano. Si el video lo
  amerita, dibuja o genera los bocetos aparte y pásalos con `boceto.src`.
- `vuelo` es 2.5D (escala, giro y desenfoque), sin perspectiva 3D real.
- Los encuadres que «se asientan» son cámara 2D sobre el material; el original usa una escena 3D.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el resultado final, dos segundos, como gancho; después, el video final a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Comparación.** Cuánto tomó llegar del boceto al final.
   ```json
   {"pieza": "comparacion", "dur": 84, "a": {"valor": 3, "sufijo": " h", "texto": "a mano"}, "b": {"valor": 20, "sufijo": " min", "texto": "por código"}, "piel": "comparativa-boceto-final"}
   ```
2. **Lista.** El proceso en tres pasos.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Del boceto al *final*", "puntos": ["Dibuja feo", "Decide el ritmo", "Deja que renderice"], "piel": "comparativa-boceto-final"}
   ```
3. **Cierre.** Llamado con la caja azul.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Pide la *plantilla*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "comparativa-boceto-final"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "comparativa-boceto-final", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua comparativa-boceto-final
python3 scripts/kit/bloques.py --combina comparativa-boceto-final
```

- **Pega directo con**: `montaje-biografia-texto-grande`, `frase-apilada-tipografias`, `subtitulo-palabra-detras`, `tecleo-matriz-de-puntos`, `ai-lab-school`.
- **Con puente**: `subtitulo-repartido-en-pantalla`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
