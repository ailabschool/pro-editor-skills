---
name: motion-tipografia-retro-editorial
description: Úsala para editar por código un video de motion typography retro editorial, con tarjetas de color plano y textura de escaneo, texto redondeado que se arma palabra por palabra en esquinas opuestas, palabra clave dorada, línea, óvalo, corchetes e imágenes pop recortadas; en 4:3, 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Motion tipografía retro editorial

Estilo medido cuadro por cuadro del reel de Instagram Dgkd_jJS0pW (46.5 s, 4:3, 30 fps). Solo lo visual. Se reconstruye con
el motor `proedit` y el plugin `re_retro_editorial.py` (escena única `re_card`). Mediciones completas en
`references/analisis.md`; una ficha por técnica con su JSON en `references/escenas.md`; el motor en `references/EDL.md`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/retro_editorial`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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

1. **Todo cambio es corte seco.** Entre tarjetas y entre palabras. Cada palabra aparece entera en 1 cuadro y en su lugar
   final. Nada de fundidos, desliz ni rebote en el texto. El único fundido es la marca del cierre (10 cuadros).
2. **Una tarjeta = una idea**, 1.0–2.9 s (mediana 1.5 s). Una palabra cada 4–13 cuadros a 30 fps, al ritmo de la voz.
3. **Esquinas opuestas**: bloque chico arriba-izquierda (x 0.048, y 0.15–0.20, altura de mayúscula 0.043–0.061 del alto) y
   remate abajo-derecha alineado a la derecha (x 0.92–0.95, y 0.50–0.81). El centro queda vacío.
4. **Palabra clave**: dorada `#f2cc52`, altura 0.07–0.118, con una etiqueta blanca de 0.027–0.047 encima. Interlineado
   1.27 × en bloques chicos, 1.16 × en la palabra grande, 1.4 × entre etiqueta y palabra.
5. **Rojo `#d02022` siempre en cursiva** (12°) y solo sobre blanco, crema o negro liso.
6. **Empuje lento**: toda la tarjeta crece lineal 5.5 % en total (tope 3 %/s) y se reinicia en cada corte.
7. **Textura**: 48 líneas finas por alto (periodo alto/48, 2.4 px a 1080) que no se mueven; guías doradas apagadas en
   y 0.419 y 0.835 y pegadas a los bordes; grano fino. Rojo y crema: papel moteado sin líneas. Blanco y cierre: lisos.
8. **Fondos**: negro (la mayoría), azul rey `#0938c8` / `#1f29d6`, rojo `#d11d1a`, crema `#e9e0b1`, blanco. Alterna: nunca
   dos tarjetas de color seguidas del mismo color.
9. **Imágenes**: entran con la tarjeta; la foto pop sube en 9 cuadros y luego cambia de foto cada 3–5 cuadros; círculos y
   marcos de puntos cambian cada 3 cuadros. Una sola pieza de imagen por tarjeta (dos como máximo).
10. Tipografía: **Fredoka** (OFL) peso 540, ancho 102, mayúsculas, tracking 0.

## Técnicas → item de `re_card`

| Técnica | `type` | Claves principales |
|---|---|---|
| Bloque en esquina palabra por palabra | `block` | `x`, `y`, `align` l/r/c, `size`, `gap`, `lines` → `[[texto, cuadro, {color, italic}]]` |
| Etiqueta + palabra clave | `block` | líneas con `size` y `color` propios |
| Línea que une dos palabras | `link` | `x0`, `y0`, `x1`, `dur` 11 |
| Óvalo a mano | línea con `"oval": {"dur": 6}` o `oval` | se ajusta solo a la línea |
| Corchetes | línea con `"brackets": {}` o `brackets` | se ajustan solos |
| Destello | `sparkle` | `x`, `y`, `size`, `dur` 8 |
| Imagen pop con sombra desfasada | `pop_image` | `w`, `h`, `rz`, `rise`, `srcs`, `every`, `swap_from`, `shadow` |
| Recorte circular tipo lupa | `circle` | `r`, `srcs`, `every`, `slide` |
| Foto con marco de puntos | `dots_image` | `x0..y1`, `color`, `dot`, `srcs` |
| Calcomanía | `sticker` | `x`, `y`, `r` |
| Ilustración recortada con borde | `cutout` | `art: "bulb"` o `src` PNG con alfa, `paper`, `star` |
| Columna de iconos | `icons` | `x`, `r`, `pitch` |
| Tarjeta pop que cambia de paleta | `pop_tile` | `size`, `every`, `palettes` |
| Paréntesis, disco, cierre | `parens`, `disc`, `brand` | ver `references/escenas.md` |
| Fondo y textura | claves del plano | `bg`, `tex` vhs/paper/paint/none, `guides`, `push`, `face` |

Funciones Python reutilizables del plugin: `re_background`, `re_text`, `re_block`, `re_link`, `re_oval`, `re_brackets`,
`re_sparkle`, `re_pop_image`, `re_circle`, `re_dots_image`, `re_cutout`, `re_icons`, `re_pop_tile`, `re_brand`.

## Receta

1. Parte el guion en tarjetas de 1–3 s. A cada tarjeta dale: fondo, bloque de arranque (2–6 palabras) y remate (1–2
   palabras clave). Marca qué palabra lleva óvalo, corchetes, rojo o línea: una sola marca por tarjeta.
2. Saca los cuadros de cada palabra de la voz (cuadro = segundo × 30 − inicio de la tarjeta).
3. Copia `scripts/examples/retro_editorial/build_edl.py`, cambia textos, cuadros e imágenes y genera el EDL:
   `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 80 prueba.png`.
4. Revisa stills de cada tarjeta en su último cuadro (ahí el empuje es máximo) y luego renderiza una sola vez:
   `nice python3 ../../kit/proedit.py edl.json salida.mp4 --crf 20` (≈ 0.17 s por cuadro a 1440×1080).
5. Otros formatos: `--formato 16:9` o `--formato 9:16` (ver «Formatos: 16:9 y 9:16»).
6. Material: solo dominio público (Met Open Access, grabados, ilustración científica) o gráficos por código; anótalo en
   `CREDITS.md`. No uses fotos de actores, carteles ni marcas.

## QA

- Cada palabra aparece en un solo cuadro y no mueve a las demás.
- En el último cuadro de cada tarjeta ningún texto toca el borde (x ≥ 0.047 al inicio).
- Las líneas de escaneo se ven finas y parejas, sin muaré al reducir a 540 px.
- Óvalo y corchetes abrazan la palabra sin taparla; la línea no cruza letras.
- No hay dos destellos al mismo tiempo ni más de dos por tarjeta.
- Los círculos no usan imágenes casi negras.
- Comparación con HyperFrames contra el original: energy r ≥ 0.9 con lag 0; los cortes de tarjeta en el mismo cuadro.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json`:

- Tipografía Montserrat ExtraBold (`"face": "Montserrat-ExtraBold"`), mayúsculas.
- Naranja `#ff7a1a` en lugar del dorado y del rojo; fondos solo negro, blanco y naranja; guías y líneas se conservan.
- Fotos pop en blanco y negro con sombra naranja.
- El título grande en pantalla va solo en el gancho (primera tarjeta); después, bloques chicos y una palabra clave por tarjeta.
- Sin zooms repetidos: se conserva únicamente el empuje lento de 5.5 %; no añadas golpes de escala.
- Cierre: marca «AI LAB SCHOOL» pequeña centrada y debajo el CTA «COMENTA «PALABRA»» en naranja y «Y SÍGUENOS PARA MÁS» en
  blanco (`brand` con `cta`).
- Textos en español de México, sobre aprender IA.

## Límites conocidos

- Las tomas de producto con paneles de color del original (f880–1084) no están reconstruidas.
- Fredoka no trae cursiva: se inclina 12° por código. La J de la original lleva barra; la de Fredoka no.
- Ilustración, iconos, calcomanía y tarjeta pop son gráficos por código más simples que los del original; para más detalle
  pasa un PNG con alfa a `cutout` o fotos a `pop_image`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- `python3 build_edl.py [--ailab] --formato 4:3|16:9|9:16` → `edl.json` (4:3, nativo, sin argumento), `edl_169.json` (1920×1080), `edl_916.json` (1080×1920); con `--ailab`: `edl_ailab.json`, `edl_ailab_169.json`, `edl_ailab_916.json`. En un EDL propio basta `"w"`/`"h"` o `"formato"`; las piezas se escriben igual (x de ancho, y de alto, tamaños de alto 4:3).
- **16:9**: mismo EDL que 4:3. Los textos siguen en sus esquinas y miden lo mismo; fotos, marco de puntos y tarjetas conservan su proporción 4:3 (su ancho se mide sobre alto × 4/3, no se estiran).
- **9:16** (lo hace el plugin): x, y se llevan al área segura (y 0.10–0.82, x 0.035–0.965, también las guías); el texto se mide sobre el lado corto (cap 0.045 = 49 px, igual que en 4:3); fotos, círculos, ilustración, iconos y tarjeta pop sobre ancho × 3/4 (mismo tamaño relativo al ancho); las líneas de escaneo conservan su periodo; un bloque que no cabe hasta el margen se reduce solo. `"ajusta": false` en la tarjeta apaga todo esto.
- **9:16, lo que se retoca a mano** (`V(4:3, 9:16)` en `build_edl.py`), porque el texto crece respecto al ancho y dos piezas separadas ya no se tocan igual:
  - líneas que unen dos palabras: recoloca `x0`/`x1` al final real de la palabra (ej. 0.33 → 0.47);
  - bloque grande junto a otra pieza: baja `size` un 20–25 % (0.088 → 0.066, 0.105 → 0.082) o apila (texto chico en y 0.30, palabra con óvalo en y 0.47);
  - piezas pegadas a un bloque (punto final, «¡EH!», paréntesis): la distancia vertical se multiplica por 0.78 (y 0.676 → 0.6156);
  - columna de iconos entre los dos bloques (x 0.50) con el bloque de arriba en `size` 0.058.
- Verifica cada tarjeta con `--still` en el cuadro final de su texto: es donde se ven los choques.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien tarjeta de color plano; después, una imagen pop recortada. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** Índice de la pieza, como en una revista.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "En este *número*", "puntos": ["La idea", "El error", "La salida"], "piel": "motion-tipografia-retro-editorial"}
   ```
2. **Capítulo.** Separador con número grande y su barra de avance.
   ```json
   {"pieza": "capitulo", "dur": 54, "numero": 1, "de": 3, "titulo": "El *principio*", "etiqueta": "Parte", "piel": "motion-tipografia-retro-editorial"}
   ```
3. **Dato.** La cifra dorada sobre las mismas líneas.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 48, "sufijo": "", "texto": "páginas en *una* tarde", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "motion-tipografia-retro-editorial"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "motion-tipografia-retro-editorial", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua motion-tipografia-retro-editorial
python3 scripts/kit/bloques.py --combina motion-tipografia-retro-editorial
```

- **Pega directo con**: `montaje-palabra-centrada-viaje`, `ai-lab-school`, `subtitulado-luminoso`, `recomendacion-dia-n-cartel`, `subtitulo-repartido-en-pantalla`.
- **Con puente**: `siluetas-tipografia-experimental`, `transicion-rectangulos-revelado`, `cabeza-parlante-texto-lateral-tv`.
- **Evita juntarla con**: `montaje-collage-papel`, `tinta-particulas-tipografia`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
