---
name: montaje-biografia-texto-grande
description: "Úsala para editar por código una mini-biografía (16:9 o 9:16) con texto sans negrita enorme y apretado: palabras gigantes con tu foto en azul, recortes que entran uno por palabra, texto detrás del sujeto, fotos en marco sobre negro, nombre junto al sujeto, bloques gris→blanco, barra de carga retro, sitio web antiguo, tomas filmadas de hoy con rótulo centrado, mano con celular en croma, cursor y cierre negro. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «biografía con texto grande»

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: `bt_flecha` ya solo pone la etiqueta (usa `bt_etiqueta`). Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Referencia medida: Instagram DfnpMzdP3nC (54.1 s, 16:9, 24 fps). Mediciones en `references/analisis.md`, una ficha por técnica
en `references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4) + plugin `scripts/kit/fx/bt_biografia_texto.py`.
Ejemplo con todas las técnicas: `scripts/examples/biografia_texto/` (24 s, 579 cuadros, 21 planos; `--ailab` para la versión AI Lab School):
la vida de la computadora, desde que nació con 27 toneladas hasta que cabe en tu mano, con archivo, película a color y tomas de hoy.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Baja las tomas de hoy** (una sola vez, con internet): `python3 scripts/kit/material.py scripts/examples/biografia_texto`. Son de Mixkit: gratis para usarse en un video, pero no se pueden repartir sueltas. El archivo (NASA, Ejército de EE. UU., Prelinger) ya viene en `src/`, con su crédito en `CREDITS.md`.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/biografia_texto`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un archivo que no está | Corre el paso 2, o pon el tuyo con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | Con `mascara: "persona"`, falta MediaPipe o su modelo; con un PNG, el mate no es de esa foto | `pip install mediapipe` y corre una vez con internet; o haz el mate con `kit/mate_foto.py` |
| El texto blanco se pierde sobre una zona clara | La foto manda más que la letra | `"velo": {"lado": "abajo", "hasta": 0.55, "fuerza": 0.7}` en `bt_foto` |
| El brazo o el objeto recortado termina en un corte recto | La foto original acababa ahí | Gíralo o bájalo hasta que ese corte quede fuera del cuadro |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no improvisar)
- **Todo entra por corte seco.** Sin disolvencias ni destellos. Lo único que se mueve entre planos es un marco que se desliza.
- **Ritmo:** planos de 0.5–3 s (media ≈ 0.9 s); el gancho son 9 cuadros de destellos de 1–3 cuadros y luego una palabra gigante
  por golpe cada 2–10 cuadros. El ejemplo abre directo con la primera palabra sobre la foto en azul: ese cuadro es la miniatura.
- **Tipografía:** una sola familia grotesca negrita, tracking muy negativo (las letras casi se tocan), interlínea 0.75–0.89 em.
  Inter Bold con tracking −0.075 (gigantes) y −0.06 (bloques). Blanco puro sobre imagen o negro; negro #0b0b0b sobre blanco.
- **Tamaños (fracción del alto):** palabra gigante 0.48 de alto de mayúscula, cifra 0.55 → 0.667 (hasta 0.85 del ancho);
  detrás del sujeto em 0.368; bloques em 0.092–0.115; rótulo de cierre em 0.054.
- **Bloques alineados a la izquierda**, de 2–4 renglones, pegados al borde (x 0.08–0.21), nunca centrados salvo el cierre.
- **Gris → blanco:** el bloque entero funde en **16 cuadros** con ease-out (no hay barrido por palabra en el original).
- **Palabra por palabra:** en seco, una cada **5–7 cuadros** (≈ 4.3 palabras/s); el bloque puede cruzar un corte sin moverse.
- **Fotos:** marco 0.63 × 0.75 del cuadro sobre negro #020001, giro ±1°, esquinas de 10 px, estático. Si entra deslizando:
  24 cuadros, **lineal**, 55 px por cuadro, se detiene en seco.
- **Nombre junto al sujeto:** etiqueta en sans negrita (em 0.092) que aparece con el corte. El reel medido la acompañaba con una flecha a mano; aquí no se dibuja (regla de la casa: sin rayas para marcar).
- **Texto detrás del sujeto:** 3 palabras (una por renglón) que entran en los cuadros 4, 8 y 16; el sujeto a la derecha.
- **Barra de carga:** +10.8 % cada 2 cuadros, 18 cuadros en total; corta antes de llegar a 100.
- **Un color que regresa:** el azul #0d37f6 llena el cuadro solo 6 cuadros, en el gancho; después es una franja de 7 a 30 % del ancho (`franja` en `bt_recorte`) y el botón. Lo demás es archivo cálido, noche azul, negro o blanco.
- **Archivo y presente:** la primera mitad es archivo; de la barra de carga en adelante, tomas filmadas de manos y gente, a 14–32 cuadros cada una.
- **Rótulo centrado** (em 0.085), en el tercio de abajo con `velo` para no cruzar caras, que encadena una frase: un pedazo de 2–4 palabras por plano, cambia con el corte.
- **Acabado limpio:** sin grano, viñeta ni aberración. Archivo cálido; entrevistas oscuras con dominante violeta; pantallas azul noche.

## Técnicas → función / EDL
| Técnica | EDL |
|---|---|
| Palabra gigante + tu foto en azul en las tiras y al fondo | `{"scene":"bt_palabra_gigante","foto":"src/..","foco":[x,y],"estados":[{f,texto,alto,x,y,tiras:[[x,ancho(,y,alto)]],lleno}]}`; por estado `"plano":true` usa el plano por código |
| Destellos de planos técnicos antes de la palabra | `bt_palabra_gigante` + `"destellos":[{f,estilo:"blanco"|"sepia"|"cian"|"negro"}]` |
| Recortes que entran uno por palabra, texto detrás, plano azul | `{"scene":"bt_recorte","src":..,"mates":[{"mate":"src/a.png","f":4},..],"foto_caja":[x,y,ancho],"size":.27,"lineas":[{f,texto,x,y}]}` |
| Palabras enormes detrás del sujeto (MediaPipe, o `"mascara":"src/mate.png"`) | `{"scene":"bt_detras","src":..,"caja":[.081,0,.917,1],"size":.368,"paso":.275,"x":.135,"y0":.354,"lineas":[{f,texto}]}` |
| Foto/video en marco sobre negro | `{"scene":"bt_foto","src":..,"caja":[x,y,w,h],"rz":-0.5}` |
| Marco que entra deslizando | `bt_foto` + `"entra":{"tipo":"desliza","dx":-0.692,"cuadros":24,"curva":"linear"}` (o `"tipo":"escala"`) |
| Foto a pantalla con lados desenfocados | `bt_foto` + `"pantalla":true,"foco":{"x":.5,"w":.22,"blur":12}` |
| Sombra en degradado para que se lea el texto | `bt_foto` + `"velo":{"lado":"abajo"|"arriba"|"izq"|"der","hasta":.55,"fuerza":.7}` |
| Nombre o dato junto al sujeto | GFX `{"type":"bt_etiqueta","de":[x,y],"a":[x,y],"etiqueta":"..","et_x":..,"et_y":..}` (`de` y `a` solo sitúan la etiqueta si no das `et_x`, `et_y`) |
| Bloque gris → blanco (fundido medido) | GFX `{"type":"bt_bloque","modo":"fade","cuadros":16,"lineas":[..],"x":.081,"y":.612,"size":.112,"paso":.10}` |
| Bloque palabra por palabra | GFX `bt_bloque` `"modo":"palabras","cuadros_palabra":[3,8,15,..]` (o `"ritmo":6`; `"ritmo":0` = todo con el corte) |
| Karaoke real gris → blanco por palabra (variante) | GFX `bt_bloque` `"modo":"karaoke","ritmo":6,"sube":3,"gris":.45` |
| Palabra clave de color | cualquier `bt_bloque` + `"resalta":{"palabra":"#ff7a1a"}` |
| Barra de carga retro | `{"scene":"bt_carga","dur":18,"texto":"CARGANDO"}` |
| Sitio web antiguo a pantalla / en ventana | `{"scene":"bt_sitio","estilo":"tienda"|"portal"|"panel","titulo":..,"secciones":[{titulo,renglones,nota}],"fotos":[..],"zoom_pagina":1.25}` (+ `"caja"` para ventana, `"src"` captura propia; `panel` usa `campos`) |
| Objeto recortado o logotipo sobre blanco + remate | `{"scene":"bt_logo","src":"src/objeto.png"}` (PNG con alfa) o `"forma":"chispa"|"nodo"` + `bt_bloque` negro en modo `palabras` |
| Mano filmada sobre verde, con tu foto en la pantalla azul del celular | `{"scene":"bt_croma","src":"src/mano_celular.mp4","flip":true,"alto":1.02,"x":.735,"y":.5,"ancla":[.62,.5],"pantalla":{"src":"src/eniac.jpg","recorte":[.4,.46,1.0]}}` |
| Video a pantalla con texto encima | `{"scene":"bt_foto","src":"src/clip.mp4","in":0.4,"pantalla":true,"look_foto":{"contraste":1.28,"pivote":52,"sat":.95}}` |
| Azul solo en una franja | `bt_recorte` + `"franja":[.66,.27]` |
| Botón + cursor con clic | `{"scene":"bt_boton","texto":..,"cursor":{"puntos":[[f,x,y],..],"mano_desde":2,"clic":10}}`; GFX `bt_cursor` sobre cualquier plano |
| Cierre negro | `{"scene":"bt_cierre","textos":[{f,texto,color}]}` |

Todo plano lleva `"look":"none"` y `"finish":LIMPIO` (si no, el motor aplica `teal` y grano). Un bloque que cruza cortes va en
`"gfx"` de la raíz con `start` en cuadros del video.

## Receta
1. Guion → 10–14 golpes de biografía: dato gigante, quién es (nombre y edad junto al sujeto), de dónde viene (2 fotos en marco), frase de
   4 palabras con recortes, espera (barra de carga), giro (marco deslizando + edad), logro (bloque + palabras detrás del sujeto), su época
   (sitios web), cambio (palabra por palabra en dos planos), hoy (objeto sobre blanco), acción (botón), cierre con pregunta.
   Un truco que funciona: el objeto del final trae adentro la foto del principio.
2. Por golpe escribe el texto en 1–4 renglones de 1–3 palabras; marca la palabra clave.
3. Copia `scripts/examples/biografia_texto/build_edl.py` y cambia fuentes, textos y cuadros (los tiempos del ejemplo son los medidos).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still N out.png` por cada técnica; luego
   `nice python3 ../../kit/proedit.py edl.json out.mp4`.
5. Material: dominio público con licencia explícita (archive.org Prelinger con `licenseurl`, NASA, Met Open Access) o dibujado
   por código. Anota todo en `CREDITS.md`. Sitios, logotipos y botones siempre propios o genéricos: nunca capturas con marca.
6. Mates: `python3 scripts/kit/mate_foto.py foto.jpg src/mate.png --ver revision.jpg` y corrige con `--mas`, `--menos` y `--poli`. Para `bt_recorte`
   guarda un PNG por persona u objeto, todos del tamaño de la misma foto. Con `"mascara": "persona"`, `bt_detras` recorta solo con MediaPipe
   (`selfie_segmenter.tflite`: lo busca en `PROEDIT_MODELS`, `scripts/models/` o lo descarga).

## QA
- Stills de cada bloque: letras casi tocándose, alineado a la izquierda, ninguna línea fuera del marco de la foto.
- Palabra gigante: una sola palabra visible, entre x 0.07 y 0.93; tira azul distinta en cada estado.
- `bt_recorte`: cada palabra llega en el mismo cuadro que su recorte; el último recorte cabe completo en el cuadro.
- `bt_detras`: se leen las tres palabras aunque el sujeto las tape en parte (mínimo la mitad de cada una visible).
- Marco deslizando: avanza lo mismo en cada cuadro y no rebota; la etiqueta aparece antes de que se detenga.
- Bloque `fade`: en el cuadro 4 se ve gris translúcido, en el 16 blanco pleno.
- `npx hyperframes measure cuts` del resultado: ningún fundido entre planos; `measure look --compare` contra la referencia.
- Nada de personas reales reconocibles, marcas ni capturas de sitios ajenos.
- Datos: cada cifra con su fuente en `CREDITS.md`. Personas reales sin nombre ni palabras inventadas en su boca.

## Versión AI Lab School
- `python3 build_edl.py --ailab`: **Montserrat ExtraBold apretada** (tracking −0.06 en gigantes, −0.045 en bloques, cuerpo 10 % menor
  porque es más ancha), blanco / negro y **naranja #ff7a1a** solo en etiquetas (nombre, número) y en la palabra clave
  (`"resalta"`), botón y barra de carga naranjas.
- **Título en pantalla solo en el gancho** (la palabra/cifra gigante); después, solo bloques y etiquetas.
- **Sin zooms de golpe:** solo un empuje lento dentro de cada foto; cortes secos.
- En vertical 9:16: `python3 build_edl.py --ailab --formato 9:16` (ver «Formatos: 16:9 y 9:16»).
- **Cierre:** `bt_cierre` con la pregunta y, por corte, «Comenta APRENDER y síguenos» en naranja.

## Limitaciones conocidas
- El original usa una grotesca comercial más estrecha; con Inter/Montserrat el plugin condensa la cifra gigante para que quepa.
- Las fotos de 1946–69 son en blanco y negro (teñidas en cálido); el reel usa fotos familiares a color de una sola persona. Con las tuyas a color pon `look_foto` en `none`.
- Sitios y cielo son ilustración por código, menos ricos que las capturas reales del original.
- La flecha del original no se reproduce: va solo la etiqueta.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-biografia-texto-grande.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

Arriba, seis momentos del ejemplo en 16:9; abajo, seis en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- `python3 build_edl.py [--ailab]` → `edl.json` / `edl_ailab.json` (1920×1080, lo medido). `python3 build_edl.py [--ailab] --formato 9:16` → `edl_916.json` / `edl_ailab_916.json` (1080×1920). En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`.
- **Los tamaños no se cambian.** `size`, `alto`, `paso`, grosores y radios son fracción del alto en 16:9 y del LADO CORTO en 9:16 y 1:1: un bloque `size` 0.092 mide 99 px de em en los dos. Las posiciones (`x`, `y`, `caja`, `de`, `a`) siguen siendo fracción del cuadro y sí se rehacen.
- Fuera de 16:9 el plugin protege solo: la palabra gigante se reduce entera (no se condensa) hasta 0.85 del ancho (≈ 0.20 del alto para una cifra de 4 dígitos) y nunca sale del área segura; bloques, texto detrás del sujeto, cierre y botón se reducen si un renglón no cabe (borde derecho en x 0.93).
- **Composición 9:16 del ejemplo** (función `F(horizontal, vertical)` de `build_edl.py`):
  - fotos en marco apaisado arriba, `caja` [0.06, 0.15, 0.88, 0.36]; el bloque va DEBAJO del marco (x 0.06, y 0.60), no encima; la foto que desliza entra con `dx` −0.95;
  - recortes a cuadro lleno: las cuatro palabras en columna arriba a la izquierda, la franja azul a la derecha y el grupo abajo;
  - texto detrás del astronauta: se encuadra a la persona en la mitad DERECHA y la frase queda arriba a la izquierda (x 0.07, y0 0.215);
  - etiqueta de nombre: `de` [0.36, 0.68] → `a` [0.50, 0.50]; etiqueta de edad bajo el marco: `de` [0.30, 0.655] → `a` [0.50, 0.52];
  - barra de carga de 0.10 a 0.90 del ancho centrada en y 0.45 (`"y"` la mueve), misma celda de 24 px;
  - sitio a pantalla con `zoom_pagina` 2.0 (una columna, sin menú); ventanas [0.06, 0.15, 0.88, 0.42] con la frase debajo (y 0.675);
  - mano sobre blanco: texto arriba (y 0.235) y el celular abajo, `alto` 1.05 en (0.56, 0.705); botón apaisado con el cursor llegando a (0.80, 0.435).
- Todo el texto queda entre y 0.13 y 0.76 (área segura de Reels); la palabra gigante va centrada en y 0.50.

## Qué cambió (diciembre de 2026)
- Diez tomas filmadas: película a color de 1956 y del Apolo 15, y siete de hoy con manos y gente. Antes casi todo era foto fija en blanco y negro.
- Letra a la medida del reel: los bloques bajaron de 0.118–0.165 a 0.092 del alto; el texto detrás del astronauta, de 0.36 a 0.2 en dos renglones.
- El azul dejó de llenar el cuadro dos segundos: ahora es una franja.
- Más cortes: 21 planos en 24 s. El remate ya no es una foto pegada: es una mano filmada (`bt_croma`).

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
