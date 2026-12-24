---
name: siluetas-alto-contraste
description: "Úsala para editar por código un «edit» de siluetas en alto contraste: blanco y negro 1‑bit con punteado y resplandor, cortes de 6–16 cuadros, sacudidas y contador; o la silueta negra sobre rojo que alterna con el plano a color, con ventanas rectangulares que cambian por corte; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Siluetas de alto contraste

Dos técnicas del mismo tipo de «edit» estilizado, medidas en tres referencias y reconstruidas con el motor `proedit`. Solo visual.

- **A · Edit 1‑bit** (reel de 8.9 s medido cuadro a cuadro): todo es blanco puro o negro puro; los grises se vuelven punteado; los
  blancos brillan; los cortes van al ritmo; la imagen vive en una franja horizontal dentro del cuadro vertical (en 16:9 llena el cuadro).
- **B · Silueta roja** (tutorial de CapCut): un sólido rojo multiplicado sobre el plano, la persona recortada y llevada a negro con la
  curva, y el corte alterna rápido entre el plano a color y la silueta; a veces una máscara revela la silueta por partes; un sol detrás.

- **C · Reel de la silueta roja con ventanas** (reel de 8.8 s, 263 cuadros a 29.97 fps, medido cuadro a cuadro): es B terminada. El rojo
  es un solo canal con curva, el plano natural es un cielo azul con la persona casi negra, y entre los dos estados pasan tres
  ventanas rectangulares quietas de 5–7 cuadros cada una. Es el perfil `"perfil": "reel"` (escena `sa_silueta_reel`).

La reconstrucción de A mide en HyperFrames **r = 0.946 con desfase 0**, luma 0.98 y contraste 1.00 contra el original.
La de C mide **r = 0.994 con desfase 0**; luma 0.94–0.99, contraste 0.94–1.00 y `same_look` en los cuatro tramos; los 9 cortes caen en el mismo cuadro.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/siluetas_contraste`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/siluetas_contraste`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
- `scripts/kit/proedit.py` — motor (EDL JSON → MP4). Referencia: `references/EDL.md`.
- `scripts/kit/fx/sa_siluetas_contraste.py` — plugin con todas las escenas `sa_*`.
- `scripts/examples/siluetas_contraste/` — `build_edl.py` (edit 1‑bit completo, 223 cuadros a 25 fps), `build_edl_roja.py`
  (demo de silueta roja de 6 s; con `ailab` sale la versión de marca), `hacer_matte.py`, `src/` (archivo de dominio público, 1.8 MB), `CREDITS.md`.
- `scripts/examples/siluetas_contraste/build_edl_reel.py` — el reel C completo (263 cuadros, 1920×1080); con `ailab` y/o `vertical` salen las variantes.
  Usa `src/cielo_liso.jpg` y `src/cielo_nubes.jpg` (fotos de dominio público) y una persona dibujada por código.
- `scripts/models/selfie_segmenter.tflite` — recorte de persona (MediaPipe).
- `references/analisis.md` y `escenas.md` (mediciones y ficha por técnica de A), `notas_tutorial.md` (pasos y valores de B),
  `analisis_reel_roja.md` y `escenas_reel_roja.md` (mediciones, tabla de paridad y fichas de C).

## Reglas medidas — A · Edit 1‑bit
1. **Franja**: la imagen ocupa y = 31.7 %–68.3 % del alto (1080×704 en 1080×1920, ≈ 3:2). Arriba y abajo, negro puro. Sin texto.
2. **Umbral**: 38 % de negro puro y 31 % de blanco puro en promedio; el resto es punteado de ~1 px, no gris liso. El punteado es
   fijo (no hierve). Nunca dejes un plano en gris medio: cada plano se decide «casi negro» o «casi blanco».
3. **Contraste entre planos**: alterna planos oscuros (60–77 % negro) con planos claros (45–96 % blanco). El golpe del corte viene de ahí.
4. **Resplandor**: halo de 2.8 % del ancho solo alrededor de lo blanco; el halo también se puntea.
5. **Ritmo**: cortes secos. Arranque con planos de 12–17 cuadros (0.5–0.7 s a 25 fps); después ráfaga de 6–8 cuadros (0.24–0.32 s)
   con uno o dos respiros de 9–14. Media: 9.3 cuadros. Nada de disolvencias.
6. **Un cuadro = una imagen** en los momentos de alarma: letreros que se multiplican (7 cuadros, 7 acomodos), dígitos del contador
   que cambian cada cuadro, estrobo cuadro sí / cuadro no.
7. **Sacudida**: los planos quietos están quietos (0 px). El movimiento es a pasos: 1.5–2 px cada 2–3 cuadros, ±1–3 px por cuadro en
   el contador, y un golpe de 52 px vertical + 41 px horizontal que regresa en 2 pasos. No uses sacudida continua en todo.
8. **Bucle**: el último cuadro repite el primero (tarjeta blanca).

## Reglas medidas — B · Silueta roja
1. Capas, de abajo hacia arriba: plano a color → sólido rojo (#e60000, opacidad 100, mezcla que multiplica) → la misma toma con el
   fondo quitado y la curva bajada a (255, 0): persona negra pura.
2. **Alternancia**: piezas de ~0.17 s (4 cuadros a 24 fps) en ráfagas de 3–5 cambios; entre ráfagas, tramos de 1–3.5 s en un solo estado.
3. **Máscara**: franja vertical del 15–20 % del ancho, rectángulo de ~60 % × 20 % que crece, o borde lineal que barre; la silueta
   solo aparece dentro de la máscara y el resto sigue a color.
4. **Sol**: círculo de ~15 % del ancho detrás de la persona (nunca encima), arriba a un lado.
5. El sujeto necesita un contorno legible (perfil, brazos abiertos, sombrero, capa): si la silueta no se entiende en negro, cambia de toma.

## Reglas medidas — C · Reel de la silueta roja con ventanas
1. **Rojo de un solo canal**: tono 0°, saturación 100 %, verde y azul en 0. No es un sólido multiplicado: es la luminancia del plano
   natural pasada por una curva exponencial, **R = exp(2.663 + 0.0139·Y)** en el plano abierto y **exp(3.181 + 0.0113·Y)** en el
   cerrado (cada 15 niveles de luminancia el rojo sube ×1.23). Mediana **#a30000** (cerrado) y **#960000** (abierto); solo el 5 % del
   cuadro pasa de R = 250 y ahí vira a rosa (#fe0025). Viñeta 0.124 en el abierto. Sin sol ni resplandor añadido.
2. **Persona**: negro puro en el rojo; en el natural, casi negra (#02000b, p95 #100d25). Ocupa 34–35 % del cuadro en el plano
   cerrado y 8.8 % en el abierto.
3. **Plano natural**: cielo **#96a9d7** (cerrado, S 78/255, muy desenfocado) o **#9ea8bb** (abierto, S 41/255). Percentiles de
   luminancia 1·5·25·50·75·95·99: 73·96·156·169·178·186·192 y 65·95·135·167·193·207·212. Sin grano, sin viñeta, cámara fija.
4. **Las ventanas no se mueven**: cada rectángulo aparece en su sitio, dura **5 cuadros (0.17 s; la primera del plano 2, 7)** y la
   siguiente lo reemplaza por corte. Siempre son **tres seguidas y luego el cuadro completo**, y cada una cubre más área
   (18 → 34 → 31 → 100 % y 7 → 18 → 41 → 100 %). Bordes duros.
5. **Posiciones (x0, y0, x1, y1 en fracción del cuadro)**. De rojo a natural: `.4094, 0, .5906, 1` (franja vertical, «claro») →
   `.1458, .5231, .8542, 1` (abajo, «negativo») → `.3172, .0583, .8635, .6231` (arriba a la derecha, natural al 90 %).
   De natural a rojo: `.3245, .4139, .7083, .6056` (sobre la cabeza) → `.1396, .6296, .8615, .8759` (sobre los brazos, con filo negro
   de 4→8 px arriba) → `0, .4213, 1, .8315` (franja completa). El rojo de las ventanas va al 93 %.
6. **Acabados de revelado**: «claro» = persona recortada sobre #fcfcfc; «negativo» = luminancia invertida con el tono
   conservado (persona casi blanca, cielo #122165); «color» = natural.
7. **Tiempos**: plano cerrado `58 · 5 · 5 · 5 · 49` cuadros (rojo, tres ventanas, natural) → corte seco → plano abierto
   `88 · 7 · 5 · 5 · 36` (natural, tres ventanas rojas, rojo). El movimiento lo pone la persona (cabeza que sube 17.8 % del alto
   frenando; brazos de 52° a 0°), no la cámara.

## Técnicas → escena y claves
| Técnica | Escena / clave | Ejemplo mínimo |
|---|---|---|
| Material real a 1 bit | `sa_plano` | `{"scene":"sa_plano","dur":14,"src":"src/tierra.mp4","in":0.2,"niveles":[0.43,0.24],"clean":true,"look":"none"}` |
| Niveles automáticos (% de negro y de blanco) | `niveles: [negro, blanco]` | `[0.6, 0.1]` plano oscuro · `[0.15, 0.5]` plano claro |
| Umbral manual, punteado y resplandor | `umbral` | `{"contraste":1.9,"pivote":118,"bloom":0.55,"radio":0.028,"grano":1,"suave":0.55}` |
| Sacudida a pasos / deriva / golpe | `sacudida` | `{"px":2,"cada":3}` · `{"deriva":[0,0.6],"cada":3}` · `{"golpes":[[7,0,52,2],[9,41,48,2]]}` |
| Estrobo | `estrobo` | `{"cada":1,"gain":0.35}` |
| Franja (letterbox vertical) | `banda` | `[0.3167,0.6833]` (por defecto) |
| Tarjeta blanca de arranque/bucle | `sa_blanco` | `{"scene":"sa_blanco","dur":7}` |
| Figura de brazos abiertos | `sa_figura` | `modo`: `cruz` · `busto` · `lejos` |
| Contador digital | `sa_contador` | `{"base":"0:15","base2":"0:14","baja":13,"rz":17,"escala":0.82}` |
| Letreros que se multiplican | `sa_letreros` | `{"palabra":"ALERTA","cuenta":[2,2,2,4,5,5,8],"rz":-68}` |
| Remolino / rayos | `sa_espiral` | `{"brazos":5}` · `{"modo":"rayos"}` |
| Ojo | `sa_ojo` | |
| Esfera de retícula | `sa_esfera` | |
| Silueta negra sobre color | `sa_silueta_roja` | `{"src":…,"matte":…,"rojo":"#e60000","sol":{"x":0.7,"y":0.24,"r":0.15},"patron":[…]}` |
| Alternancia color / silueta | `patron` | `[[30,"color"],[4,"silueta"],[4,"color"],[4,"silueta"]]` |
| Máscara que barre | 3.er elemento de la pieza | `{"tipo":"lineal","de":0,"a":1}` · `{"tipo":"franja","de":0.5,"a":0.5,"ancho":0.2}` · `{"tipo":"rect","x":0.5,"y":0.56,"w":0.6,"h":0.2}` |
| Reel medido (rojo de un canal, natural, ventanas) | `sa_silueta_reel` (o `"perfil": "reel"`) | `{"scene":"sa_silueta_reel","src":"src/cielo_nubes.jpg","figura":{"modo":"abierto"},"patron":[…]}` |
| Curva y viñeta del rojo | `curva`, `vineta`, `rojo`, `tope` | `[2.663, 0.0139]` · `0.124` · `"#ff0000"` · `"#fe0025"` |
| Plano natural por mapa de degradado | `natural`, `suave`, `recorte`, `flip_v` | `{"mapa":"cielo_gris"}` · `{"mapa":"cielo_azul"}` · `false` (deja el material) |
| Ventana fija por esquinas | 3.er elemento de la pieza | `{"tipo":"rect","x0":.3245,"y0":.4139,"x1":.7083,"y1":.6056}` |
| Otro acabado dentro de la ventana | `dentro`, `gain`, `filo` | `{"tipo":"rect",…,"dentro":"claro"}` · `"negativo"` · `"color"` · `"silueta"` |
| Persona dibujada por código | `figura` | `{"modo":"busto","sube":[[0,.178],[57,0]]}` · `{"modo":"abierto","brazos":[[0,52],[140,0]]}` |
| Palabra del gancho / CTA | gfx `sa_texto` | `{"type":"sa_texto","text":"APRENDE","size":0.075,"weight":"Black","y":0.2,"start":0,"dur":30,"pop":5}` |

En todas las escenas `sa_*`: `"clean": true` y `"look": "none"` (el acabado del motor mancharía el blanco y el negro puros). No uses las
claves `hold` ni `step` en estos planos; la cámara de una fuente va en `camara` (no en `cam`).

## Receta
1. **Lista de planos** con su duración en cuadros (copia el patrón de `build_edl.py` o usa 12–16 al inicio y 6–8 después). Decide para
   cada uno si es oscuro o claro y altérnalos.
2. **Material**: archivo de dominio público con formas grandes y fondo limpio (cielos, máquinas, multitudes, personas a contraluz).
   Para lo que no exista en archivo (contador, letreros, figura, ojo, espiral) usa las escenas por código con **tu propio texto**.
3. `cd scripts/examples/siluetas_contraste && python3 build_edl.py` → `edl.json`.
4. **Stills primero**: `python3 ../../kit/proedit.py edl.json --still 40 /tmp/s.png` y hoja: `--sheet /tmp/h.jpg --every 5`.
   Ajusta `niveles` hasta que cada plano tenga la proporción de negro/blanco que quieres.
5. Render: `python3 ../../kit/proedit.py edl.json salida.mp4 --crf 14` (el punteado pide CRF bajo; con CRF alto se empasta).
6. **Silueta roja**: hornea la máscara una vez (`SA_MODELOS=../../models python3 hacer_matte.py src/clip.mp4 src/clip_matte.mp4`,
   necesita `mediapipe`), escribe el `patron` y renderiza `edl_roja.json`. Sin `matte`, la escena calcula la máscara en vivo.

7. **Reel C**: `python3 build_edl_reel.py && python3 ../../kit/proedit.py edl_reel.json salida.mp4 --crf 15`. Para tu propia toma:
   quita `figura`, pon tu clip en `src`, su máscara en `matte` y `"natural": false` si ya viene con el color que quieres (o deja el
   mapa para llevarlo a la paleta medida). Cambia el orden y la posición de las ventanas, pero conserva la regla: tres ventanas
   quietas de 5 cuadros, cada una más grande, y después el cuadro completo.

## QA
- Histograma dentro de la franja: negro puro 35–45 %, blanco puro 28–42 %. Si los medios pasan de 35 %, el plano se ve gris: sube el contraste o usa `niveles`.
- Ningún plano de material real dura más de 17 cuadros en A; los cortes caen en el cuadro exacto de la lista.
- Barras negras en 0 (sin grano ni viñeta): revisa que el plano tenga `clean`.
- El punteado no debe hervir en planos quietos (compara dos cuadros seguidos).
- En B: la persona es negro puro (0) y el sol queda detrás de ella; revisa un cuadro de cada tipo de máscara; el borde del recorte no debe parpadear.
- En C: canal verde en 0 en el rojo; mediana del rojo entre #8b0000 y #a30000; ninguna ventana se mueve dentro de sus 5 cuadros;
  los cortes caen en 58·63·68·73·122·210·217·222·227 si rehaces el reel; el cielo natural queda en #96a9d7 o #9ea8bb (±6 por canal).
- HyperFrames: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (r ≥ 0.9, lag 0) y `measure look REF.mp4 --compare TUYO.mp4` (luma y contraste 0.9–1.1).
- Nada con derechos: ni fotogramas de los reels de referencia ni personajes de animación. Todo el material en `CREDITS.md`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

A y B se midieron en vertical (1080×1920) y C en horizontal (1920×1080); las tres familias salen en los dos formatos.

- **A · Edit 1‑bit**: `python3 build_edl.py --formato 16:9` escribe `edl_169.json` (sin argumento, el `edl.json` vertical de siempre). En vertical la imagen vive en la franja y 31.7 %–68.3 %; en 16:9 **llena el cuadro** (el plugin elige la franja si el plano no trae `"banda"`; en 1:1 deja una franja 1.534:1 centrada). El tablero del contador conserva su proporción medida y queda centrado. Mismos cortes, sacudidas y umbrales.
- **B · Silueta roja**: `python3 build_edl_roja.py [ailab] --formato 16:9` escribe `edl_roja_169.json` / `edl_ailab_169.json`: `"banda": [0, 1]` (plano a cuadro completo), sol con `r` 0.11 (0.15 en vertical) y las mismas máscaras en fracción del cuadro.
- **C · Reel con ventanas**: `python3 build_edl_reel.py --formato 9:16` equivale a `vertical` (`edl_reel_vertical.json`, `edl_reel_ailab_vertical.json`); `--formato 16:9` o nada, el horizontal. En vertical la figura se recorta de la fuente (`recorte`) y las ventanas se recalculan.
- **Texto (`sa_texto`)**: `size` es fracción del alto. En 16:9 usa 0.12 para la palabra del gancho (y 0.12) y 0.05 para el cierre (y 0.88); en vertical 0.075 (y 0.20) y 0.03. Ningún texto pasa del 90 % del ancho. En vertical deja el cierre arriba de y 0.76 si lo vas a publicar en Reels/TikTok/Shorts.
- En un EDL propio basta `"w"`/`"h"` (o `"formato": "9:16"`); quita `"banda"` de los planos A para que el plugin la elija.

## Versión AI Lab School
- **Color**: rojo → **naranja #ff7a1a** (`"rojo": "#ff7a1a"`), sol en naranja claro `#ffb37a`; el resto negro y blanco. En A se queda en blanco y negro puro.
- **Tipografía**: Montserrat Black. **Una sola palabra** en el gancho (primeros 30 cuadros, `sa_texto` con `pop` de 5 cuadros); después, sin título en pantalla.
- **Sin zooms repetidos**: la cámara casi no se mueve (1.0→1.05 en todo el plano); el ritmo lo dan la alternancia y los cortes.
- **Cierre**: placa naranja con texto negro, «Comenta IA y síguenos» (comentar y seguir), últimos 36 cuadros.
- Textos de ejemplo sobre IA y aprendizaje: contador «TIEMPO RESTANTE», letreros «ALERTA», gancho «APRENDE».
- Listo para usar: `python3 build_edl_roja.py ailab && python3 ../../kit/proedit.py edl_ailab.json salida.mp4`.
- Reel C de marca: `python3 build_edl_reel.py ailab vertical && python3 ../../kit/proedit.py edl_reel_ailab_vertical.json salida.mp4`
  (naranja #ff7a1a con tope #ffd9a8, «APRENDE» solo en los primeros 58 cuadros, CTA en los últimos 36, cámara fija).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la misma acción a color, sin efecto; después, el plano a color: el contraste es el remate. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** La cuenta que el edit estaba marcando.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 27, "sufijo": "", "texto": "caídas. *Ninguna* de más", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "siluetas-alto-contraste"}
   ```
2. **Pregunta.** Una frase con falla, y se corta.
   ```json
   {"pieza": "pregunta", "dur": 36, "texto": "¿Otra *vez*?", "piel": "siluetas-alto-contraste"}
   ```
3. **Puente sin palabra.** Pasa del blanco y negro al rojo con una mancha.
   ```json
   {"puente": "", "dur": 12, "piel": "siluetas-alto-contraste"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "siluetas-alto-contraste", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua siluetas-alto-contraste
python3 scripts/kit/bloques.py --combina siluetas-alto-contraste
```

- **Pega directo con**: `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `tinta-particulas-tipografia`, `frase-apilada-tipografias`, `montaje-palabra-centrada-viaje`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
