---
name: montaje-biografia-texto-grande
description: "Úsala para editar por código una mini-biografía (16:9 o 9:16) con texto sans negrita enorme y apretado: palabras gigantes sobre plano azul, texto detrás del sujeto, fotos en marco sobre negro, flecha con nombre, bloques gris→blanco, barra de carga retro, sitio web antiguo, cursor y cierre negro. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «biografía con texto grande»

Referencia medida: Instagram DfnpMzdP3nC (54.1 s, 16:9, 24 fps). Mediciones en `references/analisis.md`, una ficha por técnica
en `references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4) + plugin `scripts/kit/fx/bt_biografia_texto.py`.
Ejemplo con todas las técnicas: `scripts/examples/biografia_texto/` (24.6 s, 16 planos; `--ailab` para la versión AI Lab School).

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/biografia_texto`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/biografia_texto`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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

## Reglas medidas (no improvisar)
- **Todo entra por corte seco.** Sin disolvencias ni destellos. Lo único que se mueve entre planos es un marco que se desliza.
- **Ritmo:** planos de 0.5–3 s (media ≈ 0.9 s); el gancho son 9 cuadros de destellos de 1–3 cuadros y luego una palabra gigante
  por golpe cada 2–10 cuadros.
- **Tipografía:** una sola familia grotesca negrita, tracking muy negativo (las letras casi se tocan), interlínea 0.75–0.89 em.
  Inter Bold con tracking −0.075 (gigantes) y −0.06 (bloques). Blanco puro sobre imagen o negro; negro #0b0b0b sobre blanco.
- **Tamaños (fracción del alto):** palabra gigante 0.48 de alto de mayúscula, cifra 0.55 → 0.667 (hasta 0.85 del ancho);
  detrás del sujeto em 0.368; bloques em 0.092–0.115; rótulo de cierre em 0.054.
- **Bloques alineados a la izquierda**, de 2–4 renglones, pegados al borde (x 0.08–0.21), nunca centrados salvo el cierre.
- **Gris → blanco:** el bloque entero funde en **16 cuadros** con ease-out (no hay barrido por palabra en el original).
- **Palabra por palabra:** en seco, una cada **5–7 cuadros** (≈ 4.3 palabras/s); el bloque puede cruzar un corte sin moverse.
- **Fotos:** marco 0.63 × 0.75 del cuadro sobre negro #020001, giro ±1°, esquinas de 10 px, estático. Si entra deslizando:
  24 cuadros, **lineal**, 55 px por cuadro, se detiene en seco.
- **Flecha:** blanca, grosor 0.02, curva de un cuarto de arco, punta abierta; aparece en 1–2 cuadros con su etiqueta (em 0.092).
- **Texto detrás del sujeto:** 3 palabras (una por renglón) que entran en los cuadros 4, 8 y 16; el sujeto a la derecha.
- **Barra de carga:** +10.8 % cada 2 cuadros, 18 cuadros en total; corta antes de llegar a 100.
- **Acabado limpio:** sin grano, viñeta ni aberración. Archivo cálido; entrevistas oscuras con dominante violeta; pantallas azul noche.

## Técnicas → función / EDL
| Técnica | EDL |
|---|---|
| Destellos de planos + palabra gigante + tiras azules | `{"scene":"bt_palabra_gigante","destellos":[{f,estilo}],"estados":[{f,texto,alto,x,y,tiras:[[x,ancho]],lleno}]}` |
| Palabras enormes detrás del sujeto (MediaPipe) | `{"scene":"bt_detras","src":..,"caja":[.081,0,.917,1],"size":.368,"paso":.275,"x":.135,"y0":.354,"lineas":[{f,texto}]}` |
| Foto/video en marco sobre negro | `{"scene":"bt_foto","src":..,"caja":[x,y,w,h],"rz":-0.5}` |
| Marco que entra deslizando | `bt_foto` + `"entra":{"tipo":"desliza","dx":-0.692,"cuadros":24,"curva":"linear"}` (o `"tipo":"escala"`) |
| Foto a pantalla con lados desenfocados | `bt_foto` + `"pantalla":true,"foco":{"x":.5,"w":.22,"blur":12}` |
| Flecha a mano + nombre / número en círculo | GFX `{"type":"bt_flecha","de":[x,y],"a":[x,y],"etiqueta":"..","et_x":..,"et_y":..,"trazo":2,"circulo":false}` |
| Bloque gris → blanco (fundido medido) | GFX `{"type":"bt_bloque","modo":"fade","cuadros":16,"lineas":[..],"x":.081,"y":.612,"size":.112,"paso":.10}` |
| Bloque palabra por palabra | GFX `bt_bloque` `"modo":"palabras","cuadros_palabra":[3,8,15,..]` (o `"ritmo":6`; `"ritmo":0` = todo con el corte) |
| Karaoke real gris → blanco por palabra (variante) | GFX `bt_bloque` `"modo":"karaoke","ritmo":6,"sube":3,"gris":.45` |
| Palabra clave de color | cualquier `bt_bloque` + `"resalta":{"palabra":"#ff7a1a"}` |
| Barra de carga retro | `{"scene":"bt_carga","dur":18,"texto":"CARGANDO"}` |
| Sitio web antiguo a pantalla / en ventana | `{"scene":"bt_sitio","estilo":"tienda"|"portal"|"panel","titulo":..}` (+ `"caja"` para ventana, `"src"` captura propia) |
| Logotipo genérico + cifra que se completa | `{"scene":"bt_logo","color":..,"forma":"chispa"|"nodo"}` + `bt_bloque` negro en modo `palabras` |
| Botón + cursor con clic | `{"scene":"bt_boton","texto":..,"cursor":{"puntos":[[f,x,y],..],"mano_desde":2,"clic":10}}`; GFX `bt_cursor` sobre cualquier plano |
| Cierre negro | `{"scene":"bt_cierre","textos":[{f,texto,color}]}` |

Todo plano lleva `"look":"none"` y `"finish":LIMPIO` (si no, el motor aplica `teal` y grano). Un bloque que cruza cortes va en
`"gfx"` de la raíz con `start` en cuadros del video.

## Receta
1. Guion → 10–14 golpes de biografía: año/dato gigante, quién es (flecha + nombre), de dónde viene (2 fotos en marco), frase de
   3 palabras detrás del sujeto, espera (barra de carga), cita (entrevista + bloque), giro (marco deslizando + número), lo que
   hizo (sitios web), decisión (palabra por palabra), resultado (logotipo + cifra), acción (botón + cursor), cierre.
2. Por golpe escribe el texto en 1–4 renglones de 1–3 palabras; marca la palabra clave.
3. Copia `scripts/examples/biografia_texto/build_edl.py` y cambia fuentes, textos y cuadros (los tiempos del ejemplo son los medidos).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still N out.png` por cada técnica; luego
   `nice python3 ../../kit/proedit.py edl.json out.mp4` (≈ 0.7 s por cuadro en 2 núcleos: 25 s de video ≈ 7 min).
5. Material: dominio público con licencia explícita (archive.org Prelinger con `licenseurl`, NASA, Met Open Access) o dibujado
   por código. Anota todo en `CREDITS.md`. Sitios, logotipos y botones siempre propios o genéricos: nunca capturas con marca.
6. `bt_detras` necesita `selfie_segmenter.tflite` (lo busca en `PROEDIT_MODELS`, `scripts/models/` o lo descarga) y `pip install mediapipe`.

## QA
- Stills de cada bloque: letras casi tocándose, alineado a la izquierda, ninguna línea fuera del marco de la foto.
- Palabra gigante: una sola palabra visible; la cifra final entre x 0.075 y 0.925; tira azul distinta en cada estado.
- `bt_detras`: se leen las tres palabras aunque el sujeto las tape en parte (mínimo la mitad de cada una visible).
- Marco deslizando: avanza lo mismo en cada cuadro y no rebota; la flecha aparece antes de que se detenga.
- Bloque `fade`: en el cuadro 4 se ve gris translúcido, en el 16 blanco pleno.
- `npx hyperframes measure cuts` del resultado: ningún fundido entre planos; `measure look --compare` contra la referencia.
- Nada de personas reales reconocibles, marcas ni capturas de sitios ajenos.
- Paridad del ejemplo contra el original: energy r 0.968, lag 0, 15/15 cortes de plano en el mismo cuadro; look distinto solo en
  saturación (×0.73) por usar archivo B/N teñido.

## Versión AI Lab School
- `python3 build_edl.py --ailab`: **Montserrat ExtraBold apretada** (tracking −0.06 en gigantes, −0.045 en bloques, cuerpo 10 % menor
  porque es más ancha), blanco / negro y **naranja #ff7a1a** solo en etiquetas (nombre, número) y en la palabra clave
  (`"resalta"`), logotipo y botón naranjas, barra de carga naranja.
- **Título en pantalla solo en el gancho** (la palabra/cifra gigante); después, solo bloques y etiquetas.
- **Sin zooms repetidos:** el empuje lento queda solo en el logotipo; fotos y marcos estáticos, cortes secos.
- En vertical 9:16: `python3 build_edl.py --ailab --formato 9:16` (ver «Formatos: 16:9 y 9:16»).
- **Cierre:** `bt_cierre` con «¿Quieres aprender IA desde cero?» y, por corte, «Comenta APRENDER y síguenos» en naranja.

## Limitaciones conocidas
- El original usa una grotesca comercial más estrecha; con Inter/Montserrat el plugin condensa la cifra gigante para que quepa.
- El archivo del ejemplo es B/N teñido en cálido (640×480); con fotos a color pon `look_foto` en `none`.
- Sitios, cielo y logotipo son ilustración por código (CASI en paridad con las capturas reales del original).
- La flecha del original aparece casi de golpe; `trazo` mayor que 2 es una variante, no lo medido.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- `python3 build_edl.py [--ailab]` → `edl.json` / `edl_ailab.json` (1920×1080, lo medido). `python3 build_edl.py [--ailab] --formato 9:16` → `edl_916.json` / `edl_ailab_916.json` (1080×1920). En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`.
- **Los tamaños no se cambian.** `size`, `alto`, `paso`, grosores y radios son fracción del alto en 16:9 y del LADO CORTO en 9:16 y 1:1: un bloque `size` 0.092 mide 99 px de em en los dos. Las posiciones (`x`, `y`, `caja`, `de`, `a`) siguen siendo fracción del cuadro y sí se rehacen.
- Fuera de 16:9 el plugin protege solo: la palabra gigante se reduce entera (no se condensa) hasta 0.85 del ancho (≈ 0.20 del alto para una cifra de 4 dígitos) y nunca sale del área segura; bloques, texto detrás del sujeto, cierre y botón se reducen si un renglón no cabe (borde derecho en x 0.93).
- **Composición 9:16 del ejemplo** (función `F(horizontal, vertical)` de `build_edl.py`):
  - fotos en marco apaisado arriba, `caja` [0.08, 0.15, 0.84, 0.42]; el bloque va DEBAJO del marco (x 0.08, y 0.635), no encima; la foto que desliza entra con `dx` −0.95;
  - texto detrás del sujeto con `caja` a pantalla [0, 0, 1, 1], x 0.07, y0 0.30 (tres renglones de ≈ 270 px de em);
  - flecha + nombre: `de` [0.30, 0.50] → `a` [0.45, 0.40]; flecha + número bajo el marco: `de` [0.30, 0.665] → `a` [0.47, 0.545], número en (0.25, 0.725);
  - barra de carga de 0.10 a 0.90 del ancho centrada en y 0.45 (`"y"` la mueve), misma celda de 24 px;
  - sitios en ventana: [0.12, 0.16, 0.76, 0.56] y [0.06, 0.20, 0.88, 0.44]; bloques sobre plano oscuro en x 0.08, y 0.36 / 0.60;
  - logotipo `alto` 0.72 en y 0.54 con la cifra ARRIBA (y 0.185), ya no encima del logotipo; botón apaisado [0.09, 0.385, 0.91, 0.512] con el cursor llegando a (0.50, 0.455).
- Todo el texto queda entre y 0.13 y 0.76 (área segura de Reels); la palabra gigante va centrada en y 0.50.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la persona de espaldas o en silueta; después, la persona hoy, en video, sin texto. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** La vida en tres fechas; la cámara recorre la línea.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "1984", "texto": "Nace *lejos* de todo"}, {"cuando": "2001", "texto": "La primera computadora de la casa"}, {"cuando": "2019", "texto": "Funda lo que hoy *usas*"}], "piel": "montaje-biografia-texto-grande"}
   ```
2. **Cita.** Una frase suya, con su retrato si lo tienes.
   ```json
   {"pieza": "cita", "dur": 130, "texto": "Yo no quería una empresa. Quería que *funcionara*.", "autor": "Nombre de la persona", "cargo": "entrevista, año", "piel": "montaje-biografia-texto-grande"}
   ```
3. **Dato.** El tamaño de lo que hizo, en una cifra.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 300, "sufijo": "", "texto": "personas *aprendieron* aquí", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "prefijo": "+", "piel": "montaje-biografia-texto-grande"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-biografia-texto-grande", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-biografia-texto-grande
python3 scripts/kit/bloques.py --combina montaje-biografia-texto-grande
```

- **Pega directo con**: `comparativa-boceto-final`, `frase-apilada-tipografias`, `subtitulo-palabra-detras`, `tecleo-matriz-de-puntos`, `montaje-relleno-fractal`.
- **Con puente**: `subtitulo-repartido-en-pantalla`, `montaje-cabeza-parlante-cortes`, `montaje-tarjetas-apiladas`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
