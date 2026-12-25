---
name: cabeza-parlante-texto-lateral-tv
description: "Úsala para editar por código un video-ensayo de cabeza parlante en estudio oscuro: palabras grandes gris translúcido en el espacio libre, bloque blanco a dos tamaños, cortes a tomas filmadas con destello, subtítulo chico que cruza los cortes y una tele antigua que cambia de canal con la persona recortada delante y se apaga al final; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Cabeza parlante con texto lateral y TV antigua (video-ensayo)

Referencia medida: Instagram Dfa75PJgdta (29.2 s, 1916×1078, 23.976 fps). Mediciones en `references/analisis.md`,
una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4). Plugin nuevo: `scripts/kit/fx/tl_texto_lateral_tv.py`.
Reutiliza `cc_cabeza` y `cc_texto` de `scripts/kit/fx/cc_cabeza_cortes.py` (skill hermana `montaje-cabeza-parlante-cortes`:
úsala si además quieres grabados, mapas, artículo web, chat o celular como apoyos).
Ejemplo: `scripts/examples/texto_lateral_tv/` — «Tu cabeza cambia de canal» (22.5 s, 28 planos; en 16:9 y 9:16, y con la marca AI Lab School).

![16:9 arriba, 9:16 abajo](formatos.jpg)

Solo cubre lo visual. No copies personas, películas, logotipos ni textos del reel de referencia.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: corre `python3 scripts/kit/material.py scripts/examples/texto_lateral_tv`. Baja 22 clips de Mixkit, los corta al segundo exacto y arma `src/set_tele.png` (unos 5 minutos). No vienen en el paquete porque su licencia deja usarlos dentro de un video, también comercial, pero no repartirlos sueltos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/texto_lateral_tv`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia los planos y textos de las secciones 1 a 10 y los clips de `material.json`. No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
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

**Estructura.** Cuatro tipos de plano que se alternan: estudio oscuro (15 % del tiempo), película de apoyo (39 %),
cámara web (24 %) y TV antigua con la persona delante (23 %). Plano medio 1.08 s, mediana 0.75 s; apoyos 0.17–1.3 s;
ráfaga de 6 apoyos de 4–12 cuadros a mitad del video; los planos largos son la TV (6.7 s) y el cierre a cámara (5.8 s).

**Cortes.** Todo entra por corte seco. Solo 3 cortes a película llevan destello: cuadro 0 quemado a blanco (luma ×2),
cuadro 1 con +7 %. Un cuadro negro antes del primer plano de cámara web. Sin disolvencias ni zooms de transición.

**Texto lateral gris (estudio).**
- Va en la pared libre, al lado contrario de la persona. No la toca (≥ 0.03 W de aire); no necesita máscara.
- #acc7db al 50 % (se lee #63717d sobre pared #1a1b20). Inter 600, tracking −0.055.
- 0.152 H para la frase del gancho; 0.18–0.187 H para una palabra sola. Centro x 0.258–0.283, y 0.315–0.375.
- 1–3 palabras que se sustituyen por corte seco en el mismo punto; 5–11 cuadros cada una (3.4 por segundo en el gancho).
- Al cortar, sigue 1 cuadro sobre el plano nuevo: blanco opaco si hay destello, gris al 22–25 % si el plano es oscuro.
- Una «palabra» puede ser un rótulo a color del mismo alto (una vez por video).

**Bloque blanco en negrita.** Centrado en x 0.477. Palabra grande 0.177 H (y 0.335, Inter 700) y línea chica arriba
0.085 H (y 0.24, Inter 600). Orden: frase grande → palabra grande (+8 cuadros) → palabras chicas una por una (+13, +21),
cada una en su sitio final. Primer cuadro de cada palabra al 50 %. No se mueve al cambiar de ángulo.

**Subtítulo blanco.** 1–3 palabras, corte seco, centrado, cruza cortes. Tres tamaños: 0.043 H al centro (cámara web
plano medio y película, 16 cuadros por frase), 0.054 H encima del televisor en (0.411, 0.371) (10.7 cuadros por frase),
0.092 H al centro sobre la cara en el primer plano (17 cuadros por frase).

**TV antigua.** Pantalla principal de 0.187 W × 0.30 H con centro en (0.415, 0.60), forma de superelipse, halo blanco
suave, imagen plana (sin barril ni líneas visibles). Contenido de colores planos a 12 fps que cambia por corte cada
0.4–2.3 s. El cuarto (otros 4 televisores apagados, mesa oscura) empuja lento +4 %/s con pivote (0.446, 0.495).
La persona va recortada, grande, abajo a la derecha, y no escala. El subtítulo queda fijo sobre el televisor.

**Look.** Estudio: luma 33, saturación 0.33, pared lisa. Película nocturna: luma 16. Cámara web: luma 145, calidez +45
(el plano más claro). TV: luma 62, contraste alto. Sin grano, sin bloom, viñeta ≤ 0.12.

## Lo que hace que parezca filmado y no armado

1. **La metáfora manda sobre el adorno.** La tele está porque el guion dice «tu cabeza prende la tele»: cada frase es un canal, entre canal y canal hay 2 cuadros de estática, y el video termina cuando se apaga. Si tu guion no pide una tele, usa solo el resto.
2. **La misma persona en tres encuadres del mismo rodaje**: general callada, media hablando y cercana. El plano general callado sirve de miniatura y de respiro.
3. **Dos mundos de luz**: el estudio tibio (`luz`) y la noche fría, casi sin color (`noche`, `cama`). Nada en medio.
4. **El espacio libre se fabrica con sombra, no con recorte.** `tl_set` corre la toma a un lado y la funde a pared oscura: la persona conserva su fondo real y el texto tiene dónde vivir.
5. **La tele es de verdad.** `tl_tv` con `"set"` usa un cuadro filmado del set, conserva el reflejo del vidrio encima del canal y le echa luz de la pantalla a la cara (`luz_tele`).
6. **La acción cae en la palabra**: «Apagas la luz» y la lámpara se apaga a media toma. Busca el segundo exacto del clip.

## Técnicas → función / EDL

| Técnica | EDL |
|---|---|
| Persona filmada, corrida a un lado y con pared oscura para el texto | `{"scene":"tl_set","src":..,"in":..,"box":[.738,.5,1.0],"funde":{"izq":.30,"hueco":0},"pared":"#0d0f14"}`; en vertical `box` [.24,.625,.75] y `funde` {"arr":.15} |
| Etalonar cada plano | `"post":[{"type":"cc_etalon","pre":true,"exp":..,"temp":..,"contraste":..,"cae":[x,y,r,f]}]` (claves en `montaje-cabeza-parlante-cortes`) |
| Tele de verdad que cambia de canal | `{"scene":"tl_tv","set":{"img":"src/set_tele.png","pantalla":[x0,y0,x1,y1],"reflejo":.14,"apagada":.36,"luz":1.18},"tv":[.262,.585,.235],"pantallas":[{"src":..,"in":..,"at":..}]}` |
| Estática entre canales | un elemento de `pantallas` con el clip de estática, 2 cuadros antes de cada canal |
| La tele se apaga | último elemento `{"apaga":true,"at":14}`: raya, punto y nada en 9 cuadros |
| Persona recortada delante de la tele | `"persona":{"src":..,"color":"natural","recorte":[.36,0,1,1],"recorte_pluma":.16,"luz_tele":.55,"box":[..]}` |
| Persona en blanco y negro sobre pared dibujada | `{"scene":"tl_estudio","src":..,"in":0.6,"box":[.71,.53,1.25],"mesa":.80}` (`"color":"natural"` si el material es a color; `recorte` para dejar fuera a otra persona; `matte` si ya tienes la máscara) |
| Texto lateral gris que se sustituye | GFX global `tl_lateral` con `items:[{t,at,until}]`, `x`, `y`, `size` |
| Cola de 1 cuadro sobre el plano siguiente | en el último item: `"cola":[1,"#ffffff",1.0]` (destello) o `[1,"#acc7db",.22]` (plano oscuro) |
| Rótulo a color en lugar de palabra | item `{"marca":"la IA","at":9,"until":17}` |
| Texto detrás de la persona (opcional) | `"detras": true` en `tl_lateral` o en el item |
| Bloque blanco a dos tamaños | GFX global `tl_bloque` con `lineas:[{size,y,peso,palabras:[[texto,at],..],until}]`, `until`, `cola:[1,.5]` |
| Corte a película con destello | plano normal + `"post":[{"type":"tl_destello","start":0,"dur":2,"pre":true,"fuerza":.24}]` |
| Ráfaga de acción | planos de 4–12 cuadros con `cam` y `fx.mblur` .004–.02 |
| Cuadro negro | `{"src":"black","dur":1,"clean":true}` |
| Subtítulo blanco (3 tamaños) | GFX global `cc_texto` con `items:[{t,at,until,x,y,size,kind:"bold",tracking:-0.05}]` |
| TV antigua dibujada por código (sin `set`) | `{"scene":"tl_tv","tv":[.415,.60,.187],"cam_s":[1,1.21],"pivote":[.446,.495],"pantallas":[{src,in,at,paleta}],"persona":{src,in,box}}` |
| Cartel de colores planos en la TV | `"paleta":["#1d3b8f","#e2382d","#f2b632","#f4ead2"]` en el elemento de `pantallas` |
| Tarjeta dibujada en la TV | `{"color":"#e2382d","at":105,"texto":"IA","texto_size":.52}` |
| CRT más marcado | `"scan":.25,"curva":.05` en `tl_tv` (el original no los muestra) |
| Cámara web | `{"scene":"cc_cabeza","src":..,"s":1.45,"oy":.16,"blur":.004}`; primer plano `s` 2.0 |

Todo plano lleva `"look":"none"` salvo que quieras virarlo (el motor aplica `teal` si falta). Los textos van en `"gfx"`
de la raíz del EDL (con `start` en cuadros del video) para que crucen los cortes.

## Receta

1. Escribe el guion en frases de 1 a 3 palabras: una pregunta que le duela a quien mira, una causa en una imagen, tres o cuatro canales concretos y con humor, y una sola acción al final.
2. Consigue a la persona en 2 o 3 encuadres y las tomas de apoyo. Graba también la tele o el objeto solo, sin nadie delante, 3 segundos: de ahí sale el `set`. Si alguien lo tapa, `hacer_set.py` muestra cómo reconstruir un mueble simétrico.
3. Copia `scripts/examples/texto_lateral_tv/build_edl.py`. Ayudas: `toma()`, `en_set()`, `tele()`, `lateral()`, `sub()`; las medidas de cada formato están en `L`.
4. Para el `set`: abre la imagen y anota las orillas de la pantalla en fracción (`pantalla`: [x0, y0, x1, y1]). El motor escala la imagen para que caiga en `tv`.
5. Revisa con `python3 scripts/kit/proedit.py edl.json --sheet hoja.jpg --every 12`, en los dos formatos. Luego el render completo.
6. Anota autor y licencia de todo en `CREDITS.md`.

**Material.** Mixkit tiene dos licencias y hay que mirar la ficha de cada clip: con *Stock Video Free License* puedes usarlo en redes de empresa, YouTube y anuncios; con *Stock Video Restricted License* (los que solo existen en 720p) solo en proyectos personales. Todos los clips del ejemplo son de la primera.

Requisitos: Python 3, `opencv-python`, `numpy`, `Pillow`, `mediapipe` (recorta a la persona delante de la tele; el modelo se baja solo la primera vez) y `ffmpeg`.

## QA

- Lateral gris: still de cada frase; el texto no toca a la persona y deja ≥ 0.03 W de aire. Si no cabe, baja `size`
  o usa `detras: true`.
- Cola: el cuadro del corte muestra el texto sobre el plano nuevo y el cuadro siguiente ya no.
- Bloque: la línea chica queda centrada sobre la palabra grande cuando están todas las palabras.
- Recorte de la persona: sin halo claro en el contorno (sube `encoge` de 3 a 5) y sin huecos (prueba otro tramo del clip).
- TV: el subtítulo no pisa la pantalla al final del empuje; ningún canal deja ver la orilla de otro; la mano que entra a medias se funde (`recorte_pluma`).
- `tl_set`: la orilla del fundido no debe cruzar una lámpara ni una cara; si la cruza, usa `hueco`.
- Medidas del ejemplo contra el reel (mismo medidor): cortes por segundo 1.5 contra 1.1; movimiento 6.8 contra 5.4; luz 58 contra 73; contraste 49 contra 42.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cabeza-parlante-texto-lateral-tv.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- **Cómo pedirlo** (`build_edl.py`): sin argumentos → `edl.json` (16:9, lo medido); `--formato 9:16` → `edl_916.json`;
  `--ailab` → `edl_ailab_9x16.json` (9:16); `--ailab --formato 16:9` → `edl_ailab_169.json`.
  El formato elige la tabla de medidas `L`; la marca solo cambia fuente, acento y CTA.
- **Aquí casi todo es posición explícita** (dónde está la persona, dónde queda pared libre), así que cambiar solo
  `"w"`/`"h"` de un EDL ya hecho NO recompone: genera el otro formato con `--formato`.
- **16:9:** en el plano general el texto va en la cortina, entre la persona y la lámpara (x 0.566, y 0.255, 0.128 H); en
  `tl_set`, en la pared oscura de la izquierda (x 0.215, y 0.40, 0.124 H); bloque blanco en x 0.215 (0.078 / 0.152 H);
  tele a la izquierda en (0.262, 0.585) ancho 0.235 con la persona a la derecha (`box` 0.70, 0.5, 1.0).
- **9:16:** no hay «lado»: el texto sube a la pared libre de arriba (x 0.5, y 0.15–0.185, 0.060–0.066 H); bloque en
  y 0.150 / 0.200 (0.034 / 0.074 H); la tele va arriba al centro (0.5, 0.315, ancho 0.50), con la persona debajo
  (`box` 0.44, 0.755, 0.60) y el subtítulo sobre la tele en y 0.158.
- **Valores por defecto del plugin** (si el EDL no los trae) siguen esas dos tablas según el formato del cuadro, y el
  texto nunca se sale: `tl_lateral` y `tl_bloque` encogen la palabra o la línea a 0.94 del ancho y la recorren hacia dentro.
- Subtítulo pequeño y etalonaje son `cc_texto` y `cc_etalon` (skill `montaje-cabeza-parlante-cortes`).

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab_9x16.json`; con `--formato 16:9`, `edl_ailab_169.json`. Mismos planos; cambia:
- **Montserrat** en todo (`"fuente":"Montserrat"` en `tl_lateral` y `tl_bloque`, `kind:"montserrat"` en `cc_texto`), a 0.86 del tamaño porque es más ancha.
- Negro, blanco y una sola palabra en **naranja #ff7a1a**.
- Cierre con llamado de **comentar y seguir** en el plano a cámara («Comenta» → «DORMIR» en naranja → «y sígueme.»), y después la tele se apaga.

## Limitaciones conocidas

- La persona del ejemplo no dice el guion: es material de archivo y sus labios no coinciden con la voz. Con tu grabación, usa el audio de la toma.
- `src/set_tele.png` es una reconstrucción: la mitad izquierda del mueble es espejo de la derecha. Se nota si alargas el plano sin nadie delante.
- El recorte depende de MediaPipe: con fondos del mismo tono que la ropa puede comerse un hombro; un micrófono pegado al cuerpo se pierde.
- En 9:16 los clips apaisados se amplían 1.8×: menos nítidos que material grabado en vertical.
- `tl_estudio` (persona en blanco y negro sobre pared dibujada) y el cuarto de teles dibujado siguen en el plugin, pero se ven como ilustración: prefiere `tl_set` y `"set"`.

## Qué cambió
Ejemplo nuevo: antes, un actor de 1947 en blanco y negro y una tele dibujada; ahora, una persona filmada en tres encuadres, una noche filmada y una tele de consola real. Nuevos en el plugin: escena `tl_set`, `"set"`, `"apaga"`, `look` por canal, `luz_tele` y `recorte_pluma`.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la idea dicha a cámara; después, la persona en otra posición del cuadro. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** La frase del autor que estás explicando.
   ```json
   {"pieza": "cita", "dur": 96, "texto": "El hábito no se *decide*. Se repite.", "autor": "Autor citado", "cargo": "libro, año", "piel": "cabeza-parlante-texto-lateral-tv"}
   ```
2. **Capítulo.** Las partes del ensayo.
   ```json
   {"pieza": "capitulo", "dur": 54, "numero": 2, "de": 4, "titulo": "La *práctica*", "etiqueta": "Parte", "piel": "cabeza-parlante-texto-lateral-tv"}
   ```
3. **Barras.** La evidencia: barras sobre el mismo estudio oscuro.
   ```json
   {"pieza": "barras", "dur": 84, "titulo": "Qué lo hace *durar*", "items": [{"texto": "Repetir", "valor": 58, "sufijo": " %", "clave": true}, {"texto": "Ganas", "valor": 24, "sufijo": " %"}, {"texto": "Talento", "valor": 18, "sufijo": " %"}], "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "cabeza-parlante-texto-lateral-tv"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "cabeza-parlante-texto-lateral-tv", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua cabeza-parlante-texto-lateral-tv
python3 scripts/kit/bloques.py --combina cabeza-parlante-texto-lateral-tv
```

- **Pega directo con**: `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`, `cinematic-journal-handwriting`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte`.
- **Con puente**: `montaje-biografia-texto-grande`, `motion-tipografia-retro-editorial`, `comparativa-boceto-final`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
