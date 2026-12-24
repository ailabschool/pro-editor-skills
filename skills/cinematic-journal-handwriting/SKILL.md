---
name: cinematic-journal-handwriting
description: "Úsala para editar por código un reel tipo «diario cinematográfico» (9:16 o 16:9): etalonaje monocromo rojo-ámbar, una palabra roja en mayúsculas por golpe, frase en columna, letra manuscrita que se escribe sola, firma sobre negro, macros de hojas, látigos y fallas de color. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Diario cinematográfico con letra manuscrita

Estilo medido cuadro por cuadro en un reel de referencia (Instagram DXFPWGTkXUW: 40.6 s, 1080×1920, 29.97 fps, 37 planos) y reconstruido en 22.9 s (687 cuadros a 30 fps) con los tiempos exactos de 7 tramos. Solo visual. Paridad con HyperFrames: movimiento r 0.66 con desfase 0 (mean_ratio 0.88); look igual (luma 1.14, contraste 1.14, saturación 1.01, `same_look: true`); 19 de 24 cortes detectados a ±1 cuadro (los otros 5 están en el EDL pero son hoja contra hoja o negro de 2 cuadros).

**La idea**: planos oscuros de un solo color (rojo, ámbar) sobre el acto de escribir, y encima tres voces de texto que nunca se mezclan: **una palabra roja en mayúsculas** que cambia en cada corte, una **frase blanca en columna** que se arma de arriba abajo y **letra manuscrita blanca** que se escribe sola, siempre precedida por un garabato. Lo manuscrito va «a doses» (cambia cada 2 cuadros), lo que le da el temblor de animación a mano.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/diario_escritura`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/diario_escritura`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Plugin del estilo | `scripts/kit/fx/jw_diario_escritura.py` |
| Tipografías manuscritas (OFL) | `scripts/kit/fonts/jw/` (La Belle Aurore, Reenie Beanie, Mrs Saint Delafield) |
| Reconstrucción (25 planos, 7 tramos) | `scripts/examples/diario_escritura/build_edl.py` (material Prelinger en `src/`, créditos en `CREDITS.md`) |
| Medición y paridad | `references/analisis.md`; fichas por técnica en `references/escenas.md` |

```bash
pip install opencv-contrib-python numpy pillow scikit-image   # y ffmpeg en el PATH
cd <skill>/scripts/examples/diario_escritura
python3 build_edl.py                 # o: python3 build_edl.py --ailab
python3 ../../kit/proedit.py edl.json --still 80 prueba.png        # un cuadro
python3 ../../kit/proedit.py edl.json --range 455:500 tramo.mp4    # un tramo corto
python3 ../../kit/proedit.py edl.json salida.mp4                   # 3–15 min según la carga de la máquina
```
El esqueleto de la letra usa `cv2.ximgproc.thinning` (opencv-contrib) y, si no está, `skimage.morphology.skeletonize`.

## Reglas medidas

1. **30 fps; medido en vertical (también sale en 16:9).** Todo el montaje se cuenta en cuadros; el original es 29.97.
2. **Palabra roja**: MAYÚSCULAS, negrita, alto de mayúscula **0.0344 H** (66 px), centrada en (0.5, 0.5), **#f3380b** con halo propio. Una palabra por plano, cambia en el corte (28–56 cuadros por palabra). Dentro de un plano: 6–21 cuadros por palabra. Nunca dos palabras a la vez.
3. **Columna**: una palabra por renglón, alto 0.0208 H, primer renglón en y 0.084 y **paso 0.1385 H**; 7 renglones llenan el cuadro. Entradas: +33, +39, +45, +52, +62, +73, +79 cuadros; se va en el corte (+100). Plano largo y quieto debajo.
4. **Subtítulo blanco**: alto 0.024–0.027 H en y 0.666. O se acumula con el borde izquierdo fijo (+0, +10, +18, +25) o es una palabra sola de 8–19 cuadros.
5. **Manuscrita**: blanca, trazo de 3–4 px, ~20 letras por segundo; antes de cada palabra, 2–4 cuadros de garabato; sale con fundido de 6 cuadros o deshecha en garabatos (5 cuadros). Sobre el cuaderno: 0.63 W de ancho en y 0.34.
6. **A doses**: manuscrita, firma, garabatos y chispas cambian cada 2 cuadros. La palabra roja y la columna no tiemblan.
7. **Firma sobre negro texturizado** (#0c0c0c): garabato 4 → fina 15 → ráfaga de variantes de 2 cuadros (gruesa, gruesa con rojo, tenue, gruesa, media, gruesa, gigante) → fina 22 → palabras chicas de 6 cuadros.
8. **Color**: cada plano es de un solo tono. Rojo (negro → #8a1602 → #cf3a0a), ámbar (p50 #522202, p95 #c07a23), y de vez en cuando un plano natural frío o cálido para respirar. Sombras a negro. Halación rojo-naranja, grano, viñeta.
9. **Ritmo**: gancho de 4 cortes en 24 cuadros (8, 8, 2 de negro, 6), luego un plano largo (4 s) para la primera frase; ráfagas de hojas en látigo (9, 4, 2, 19 cuadros) entre bloques de texto.
10. **Transiciones**: corte seco, látigo de hoja, negro de 2–4 cuadros con la palabra ya puesta, tinta residual de 12 cuadros, falla de color de 1–3 cuadros. Sin disolvencias.

## Técnicas → función / EDL

| Técnica | En el EDL | Notas |
|---|---|---|
| Palabra roja por golpe | GFX `jw_palabra` `{"palabras": [[0, "DUDAS"]]}` | `color`, `cap`, `y`, `halo`; global en la raíz para cruzar cortes |
| Subtítulo que se acumula | GFX `jw_palabra` `"modo": "acumula"` | `""` en la lista vacía la frase |
| Columna vertical | GFX `jw_columna` `{"palabras": [...], "entradas": [...]}` | `y0`, `paso`, `cap` |
| Manuscrita que se escribe | GFX `jw_manuscrita` `{"texto", "fuente", "alto", "vel", "garabato"}` | `modo: "reemplaza"`, `subraya`, `tachar`, `fade_out`, `grosor` |
| Firma con variantes | GFX `jw_firma` sobre escena `jw_negro` | `guion: [[variante, cuadros], ...]` |
| Garabatos finos / gordos | GFX `jw_garabatos` | `region`, `n`, `gordo`, `color` |
| Chispas del cierre | GFX `jw_chispas` | `frames`, `n` |
| Cuaderno sobre rojo | escena `jw_cuaderno` | `zoom`, `destello`, `fondo` |
| Macro de hoja + látigo | escena `jw_hojas` | `latigo`, `latigo_ang`, `foco`, `texto`, `papel`, `tinta` |
| Tinta residual | GFX `jw_residuo` | `hoja`: parámetros del plano anterior |
| Número digital | escena `jw_velocimetro` | `valor`, `rotulo` |
| Barrido de barras | escena `jw_barras` | `colores`, `vel` |
| Viñeta elíptica | POST `jw_vineta` (`pre: true`) | `x`, `y`, `rx`, `ry` |
| Falla de color | POST `jw_falla` | `sec`: `estirado`, `falso`, `banda`, `rojo` |
| Halación | POST `jw_halacion` (`pre: true`) | `fuerza` 0.3 |
| Etalonaje | `look` del plano: dicts `ROJO`, `ROJO_OSC`, `AMBAR`, `FRIO`, `CALIDO` de `build_edl.py` | LUT sobre luminancia |

Desde Python: `escritura(texto, fuente, px)` devuelve la máscara y el mapa de orden; `dibuja_escritura(frame, E, cx, cy, p, color)` revela hasta la fracción `p`.

## Receta para un video nuevo

1. Escribe tres listas: 5–7 **palabras rojas** (emociones o conceptos, una por plano), una **frase de 7 palabras** para la columna y 2–4 **frases cortas manuscritas** (3–4 palabras; la última es el cierre).
2. Consigue 6–8 planos de manos escribiendo, libros, lámparas, teclas o siluetas (dominio público; en blanco y negro sirven: el etalonaje los unifica). Anótalos en `CREDITS.md`.
3. Copia `build_edl.py`, cambia textos y `src`. Mantén las duraciones por tramo; si alargas, repite el tramo 2 (palabra roja por corte).
4. Revisa con `--still` un cuadro por técnica; luego tramos con `--range`; el render completo, una sola vez.

## QA

- La palabra roja mide 66 px de alto de mayúscula a 1920 y cambia en el mismo cuadro del corte.
- En la columna caben los 7 renglones; el último queda en y ≈ 0.915.
- Ninguna palabra manuscrita aparece completa de golpe: antes hay garabato y luego avanza de izquierda a derecha.
- Pausa en dos cuadros seguidos de la firma: deben ser iguales por pares (a doses).
- El blanco del texto no se tiñe de rojo: la halación va con `pre: true`.
- Negros en negro: p5 de luminancia por debajo de 12 en los planos rojos.
- Ningún texto, persona ni marca del reel de referencia.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en vertical 9:16 (1080×1920); el plugin lo rehace en horizontal 16:9 (1920×1080).

- **Cómo pedirlo**: `python3 build_edl.py --formato 16:9` escribe `edl_169.json` (con `--ailab`, `edl_ailab_169.json`); sin argumento escribe el `edl.json` vertical de siempre. En un EDL propio: `"w": 1920, "h": 1080` o `"formato": "16:9"`.
- **Tamaños**: en vertical `cap`, `alto` y `renglon` son fracción del alto (1920). En horizontal el plugin los mide contra **1.5 × lado corto** (1620 px): la palabra roja (`cap` 0.0344) mide 56 px de mayúscula, la firma (`alto` 0.105) 170 px. No cambies los valores.
- **`jw_cuaderno`**: conserva su proporción (no se aplasta) y ocupa ~0.45 del alto (`alto_h` 1.8; y 0.28–0.72). La letra que iba encima y debajo del cuaderno se separa: manuscrita en `y` 0.17, subtítulo que se acumula en `y` 0.86, título de marca `size` 0.05 en `y` 0.075.
- **`jw_hojas`** y **`jw_residuo`**: la hoja apaisada lleva renglones ~3× más largos para que la tinta llene el ancho; el paneo sigue al tamaño de la letra.
- **`jw_columna`**: los 7 renglones caben igual (y 0.084 + 0.1385 por renglón). **`jw_velocimetro`**: cifra de 486 px con el rótulo 267 px arriba. **`jw_vineta`**: la elipse conserva su proporción 1.32:1 y cubre ~0.8 del alto. **`jw_garabatos`** y **`jw_chispas`**: los trazos conservan su tamaño; la región sigue al cuadro.
- En vertical deja la palabra roja en `y` 0.5 y el texto principal entre y 0.13 y 0.76 (área segura).

## Versión AI Lab School

`python3 build_edl.py --ailab` cambia: palabra y etalonaje al naranja **#ff7a1a** (negro y blanco para lo demás), Montserrat en toda la sans, **título en pantalla solo en el gancho** («TU DIARIO DE IA», 80 cuadros sobre el cuaderno), y cierre manuscrito con CTA de **comentar y seguir** («comenta diario / y síguenos...»). Reglas de marca: no repitas el empuje de cámara en planos seguidos (aquí solo el cuaderno lo lleva), una idea por palabra roja, texto en español de México.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien macro de papel, pluma o ventana; después, negro con la firma. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** La entrada del diario: una frase y la palabra a mano.
   ```json
   {"pieza": "cita", "dur": 84, "texto": "Hoy no salió. Igual *escribí*.", "autor": "martes", "cargo": "", "piel": "cinematic-journal-handwriting"}
   ```
2. **Tarjeta.** Una foto entre las páginas.
   ```json
   {"pieza": "tarjeta", "dur": 65, "imagen": "src/tu-foto.jpg", "titulo": "El *escritorio*", "pie": "Antes de que amaneciera.", "piel": "cinematic-journal-handwriting"}
   ```
3. **Línea de tiempo.** Días contados, con la misma tinta roja.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "Lunes", "texto": "Nada"}, {"cuando": "Jueves", "texto": "Una *página*"}, {"cuando": "Domingo", "texto": "Ya no paré"}], "piel": "cinematic-journal-handwriting"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "cinematic-journal-handwriting", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua cinematic-journal-handwriting
python3 scripts/kit/bloques.py --combina cinematic-journal-handwriting
```

- **Pega directo con**: `montaje-cabeza-parlante-cortes`, `cabeza-parlante-texto-lateral-tv`, `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
