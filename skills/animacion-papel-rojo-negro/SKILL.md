---
name: animacion-papel-rojo-negro
description: "Úsala para animar por código un explicativo dibujado sobre papel arrugado en solo rojo y negro: líneas de pincel que se trazan solas, letra a mano en stop-motion, columna de texto apilado, recortes negros animados por pasos, rojo pleno, tiza sobre negro y luz que se mueve sobre el papel; en 4:3, 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Animación «papel rojo y negro»

Referencia medida: Instagram Dgfh5SEx-fc (65.7 s, 1440×1080, 30 fps). Solo lo visual; sin voz ni audio.
**Qué trae el ejemplo:** «El imprevisto», 25 s. La tinta roja es el plan (líneas, reloj, escalera, la tabla de la semana) y la negra es lo que nadie
planeó: un gato de papel que pisa la tabla, tira la taza mirando a cámara y termina dormido en la única casilla libre. Historia, textos y personaje propios.

Todo se genera por código con el motor `proedit` y el plugin `scripts/kit/fx/pr_papel_rojo.py` (escena `pr_escena`).
No se usa material externo. Mediciones completas en `references/analisis.md`; una ficha por técnica en `references/escenas.md`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/papel_rojo`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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

1. **Dos tintas.** Rojo carmesí `#8f0d14` (trazos y texto) y negro `#0e1112` (marcador y recortes). Blanco solo en ojos y tiza. Un único acento chico (dorado `#f2a21b`) en el personaje. Nada más.
2. **Tres mesas.** Papel gris-azulado `#9eafac` (la mayoría), rojo pleno `#9e1513`, blanco `#dcdbdc`; negro `#111111` solo para la tiza. El cambio de mesa es siempre por corte seco.
3. **Luz.** Una sombra suave entra por una esquina (≈ 40 % más oscura) y deriva despacio (3–10 niveles en 1 s). Cambia de ángulo en cada plano (`luz.ang`, `luz.u0`). La tinta recibe la misma sombra: se pinta antes de la luz.
4. **El trazo corre continuo a 30 fps** (≈ 8 px por cuadro a 1440 de ancho), con punta húmeda oscura y sombra corta del plumón. Una vez dibujada, la línea no hierve: solo se mueven la luz y el grano.
5. **Grosor de línea: 1.8 % del alto, a la vista** (el reel mide de 1.6 a 1.9 %). En el EDL es `grosor` 0.0155, porque la orilla de tinta corrida suma lo demás; 0.030 solo en el macro. Más grueso se ve de caricatura: es el error que más delata la copia. La orilla va mordida y con charcos más claros (`rasgo` 1.0) y no hierve.
6. **La letra a mano va en stop-motion a 12 fps** (pasos de 2.5 cuadros): fragmentos → entera → fragmentos. Una palabra a la vez, 4–5 pasos por palabra (≈ 2.9 palabras por segundo), centrada en (0.5, 0.47), ancho 0.34–0.70.
7. **Los recortes cambian de pose cada 2 cuadros** (15 fps), con remates de 1 cuadro. Entrada: llena el cuadro → 1 cuadro en negativo → se asienta en 6–7 pasos.
8. **Todo el texto va a mano.** Una sans de imprenta junto al plumón se ve a computadora. Plumón grueso (`marcador`, que el plugin endereza y seca) para las palabras del gancho y el título; `mano` para columna, casillas, subtítulos y la frase final.
9. **Columna apilada:** alineada a la izquierda, un renglón nuevo cada 6–8 cuadros, 4 renglones de 1–2 palabras. **Etiquetas chicas:** `size` 0.034 (0.05 con la letra a mano) dentro o al lado del diagrama, 3–9 cuadros después del corte, sin tocar la línea.
10. **Título:** negro, nunca café sobre rojo; a todo lo ancho, entra palabra por palabra con 6 cuadros de separación. Ninguna gota de tinta (`salpica`) cae donde va la letra: sobre una A parece acento. Sin marco.
11. **Ritmo de montaje:** plano mediano 0.77 s (media 1.15 s). Diagramas 0.73–1.07 s cada uno; recorte sobre rojo 0.27 s; nada dura más de 3.2 s salvo un diagrama que se va completando (hasta 6.9 s). Todos los cortes son secos.
12. **Formato:** medido en 1440×1080 (4:3) a 30 fps; también sale en 16:9 y 9:16 (ver «Formatos: 16:9 y 9:16»).

## Técnicas → capa del plugin

Plano: `{"scene":"pr_escena","dur":N,"look":"none","fondo":"papel|rojo|blanco|negro|#hex","capas":[...],"luz":{...}}`.
Unidades: x = fracción del ancho; y y tamaños = fracción del alto; `f0`/`f1` = cuadros del plano.

| Técnica | Capa (`tipo`) | Claves principales |
|---|---|---|
| Línea que se traza sola con borde de pincel | `trazo` | `forma` (`reticula`, `reloj`, `escalera`, `aurea`, `rueda`, `tabla`, `red`, `robot`, `poli` + `pts`), `x`, `y`, `s`, `grosor`, `temblor`, `f0`/`f1`, `previos` (trazos ya hechos), `tiempos` [[t0,t1],…], `modo:"paralelo"`, `punta`, `desenfoque` |
| Macro de trazo | `trazo` | `s` 2.5–2.7 y `grosor` 0.034–0.04 |
| Tiza blanca sobre negro | `trazo` + `"tiza": true` | `brillo` (lista por paso), `tiza_color`; plano con `fondo:"negro"` |
| Letra a mano en stop-motion | `mano` | `t`, `font` (`marcador` = Permanent Marker, `mano` = Gochi Hand), `ancho`, `f0`/`f1`, `pasos_in`, `pasos_out`, `pedazo`, `engrosa`, `color` |
| Rótulos que desfilan con barrido | `mano` | `y` y `vblur` con claves [[cuadro, valor],…] |
| Palabra con aberración cromática | `mano` | `ca` 0.008 |
| Columna apilada | `columna` | `lines` [{"t","f"}], `x`, `y`, `pitch`, `size`, `color` |
| Etiqueta chica / título a todo lo ancho | `etiqueta` | `t`, `size`, `ancho`, `font`, `tracking`, `anchor`, `muestra` (primeras N letras), `entra` |
| Palabra sobre tira de papel | `cinta` | `t`, `ancho`, `color`, `papel`, `f0`/`f1` |
| **El gato** (recorte negro propio) | `gato` | `poses` [{`forma`: `sentado`, `camina`, `duerme`, `cabeza`, `pata`; `ojos`: `abiertos`, `platos`, `desden`, `linea`, `feliz`, `guino`, `dormido`; `mira` [x, y], `cola` −1…1, `cab` [dx, dy, giro], `pata` [x, y] (brazo que empuja), `s`, `rot`, `estira`}], `paso` 2, `acento` |
| Pata que se apoya detrás del papel | `sombra_pata` | `f0`, `x`, `y`, `s`, `op`, `entra` |
| Taza que se cae | `taza` | `x`, `y`, `rot` con claves [[cuadro, valor], …] |
| Huellas que se multiplican | `huellas` | `serie` [[cuadro, columnas], …], `hueco`, `hueco_alto` |
| Subtítulo que se escribe | `tecleo` | `t`, `f0`, `cada` (cuadros por palabra), `size`, `font` |
| Otro recorte: gota con antena | `personaje` | `poses` [{`s`,`dx`,`dy`,`rot`,`ojos`,`manos`,`boca`,`estira`}], `paso`, `acento`; ojos: `abiertos`, `linea`, `enojo`, `feliz`, `guino`, `sorpresa` |
| Sombra de mano tras el papel | `sombra_mano` | `f0`, `x`, `y`, `s`, `op`, `blur`, `entra` |
| Plumón en macro (sustituto generado) | `plumon` | `x`, `y`, `color` |
| Patrón de iconos sobre blanco | `patron` | `cols`, `rows`, `s`, `hueco` |
| Luz y papel | claves del plano | `luz` {`ang`,`fuerza`,`u0`,`suave`,`deriva`,`periodo`,`arruga`,`nivel`}, `grano`, `zoom` {`s`,`x`,`y`,`blur`}, `negativo` [cuadros], `borde` |

## Receta

1. Escribe el guion visual: una idea por plano, 0.7–1.1 s por diagrama, una sola palabra de marcador a la vez. Texto propio.
2. Copia `scripts/examples/papel_rojo/build_edl.py` y cambia textos, formas y tiempos. Cada corte del guion = un `shot(...)`.
3. Para un dibujo nuevo usa `forma:"poli"` con `pts` en coordenadas locales (1 = `s` del alto, origen en `x`,`y`); ordena los trazos como los dibujaría la mano y da `tiempos` a los que se trazan en vivo; los demás van en `previos`.
4. Personaje: es lo que se recuerda del video. Dale una sola intención (aquí: arruinar el plan sin culpa), que aparezca antes de verse (la sombra de la pata) y que cierre la idea. El gesto está en los ojos: `platos` al entrar, `desden` al romper. No copies los del reel ni personajes con derechos.
5. Valida con stills y hojas antes del render: `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 200 out.png` y `--sheet hoja.jpg --every 12`.
6. Render final una sola vez: `nice python3 ../../kit/proedit.py edl.json salida.mp4` (≈ 6–12 cuadros por segundo en 2 núcleos).
7. Si necesitas un boceto clásico o una foto, usa dominio público (Met Open Access, Wikimedia Commons) y anótalo en `CREDITS.md`.

## QA

- Cuenta colores: si aparece un tercer color (aparte del acento), quítalo.
- Revisa una hoja cada 12 cuadros: ningún plano de diagrama pasa de 1.1 s sin que entre algo (etiqueta, trazo o palabra).
- La letra de marcador debe verse entera al menos 1 paso (2–3 cuadros); si la palabra es larga, dale 2 pasos.
- La columna no debe tocar la línea vertical ni salirse: palabras de ≤ 6 letras o usa `ancho`.
- La sombra de la luz no debe tapar el texto: mueve `luz.u0` o baja `luz.fuerza`.
- Compara con la referencia si la tienes: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (r ≥ 0.75, lag 0) y `measure look REF.mp4 --compare TUYO.mp4` (`same_look: true`).

## Versión AI Lab School

- `python3 build_edl.py --ailab` genera `edl_ailab.json`: naranja `#ff7a1a` en lugar del rojo (trazos, texto y fondo pleno), negro y blanco iguales.
- El título aparece una vez, con el personaje; no hay título fijo.
- Sin zooms repetidos: usa el macro de trazo una sola vez por video; el resto son planos fijos con la luz en movimiento.
- Acento del personaje: blanco (`"acento": "#ffffff"`), no dorado, para quedarse en naranja / negro / blanco.
- Cierre: plano de papel con dos palabras de marcador, «COMENTA» y luego «SÍGUENOS», y debajo una etiqueta naranja con la palabra clave; sin logotipos animados.
- Español de México, frases de 1–2 palabras por renglón.

## Límites conocidos

- La mano real y el plumón filmado del reel no están: aquí la mano que dibuja es la línea que se traza (quedan `sombra_mano` y `plumon` como siluetas de apoyo, menos convincentes).
- No están hechas la ventana de navegador con diagrama de flujo, el boceto a lápiz ni los andamios; `references/escenas.md` §14 dice cómo armarlas con las capas existentes.
- Los fragmentos de la letra son pedazos por ruido, no trazos parciales reales.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/animacion-papel-rojo-negro.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- `python3 build_edl.py [--ailab] --formato 4:3|16:9|9:16` → `edl.json` (4:3, nativo, sin argumento), `edl_169.json` (1920×1080) o `edl_916.json` (1080×1920); con `--ailab`: `edl_ailab.json`, `edl_ailab_169.json`, `edl_ailab_916.json`. En un EDL propio basta `"w"`/`"h"` o `"formato"`.
- **Lienzo de diseño.** Cada escena se maqueta siempre en un lienzo 4:3 (x = fracción de su ancho; y y tamaños = fracción de su alto) que el plugin coloca dentro del cuadro: en 16:9 a todo el alto y centrado (1440×1080 dentro de 1920×1080); en 9:16 y 1:1 a todo el ancho y centrado en el área segura (1080×810 con centro en y 0.445). El papel, la luz, el grano, el borde y el patrón llenan el cuadro entero, y lo que se sale del lienzo (macros, líneas a sangre, el recorte que entra desde arriba) se dibuja hasta el borde real.
- `"lienzo": {"s": 1.1, "x": 0.5, "y": 0.44}` en la escena lo agranda o lo mueve. No pases de 1.1 si hay texto con `ancho` ≥ 0.8.
- **16:9**: la retícula y la mesa se alargan hasta la orilla, el título ocupa el ancho del lienzo y las dos frases de tiras van en renglones.
- **9:16, lo que sí se rehace** (ramas `V` de `build_edl.py`): retícula con líneas que cruzan de arriba abajo, reloj grande con sus rótulos arriba y abajo, escalera más empinada, tabla casi cuadrada, título en dos renglones sobre el gato, texto de la mesa **debajo** de la mesa, tiras y palabras apiladas en cuatro pisos y la tabla final de 2 × 3.
- En 9:16 una etiqueta de `size` 0.03 mide 24 px de alto: no bajes de 0.03 (0.038 en tablas).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una pregunta dicha en voz alta; después, tinta, collage o cuaderno: siguen siendo papel. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** Los pasos escritos con el mismo plumón.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Cómo se *hace*", "puntos": ["Dibuja el problema", "Tacha lo que sobra", "Prueba lo que queda"], "piel": "animacion-papel-rojo-negro"}
   ```
2. **Barras.** Barras pintadas a mano, para que el dato no rompa el dibujo.
   ```json
   {"pieza": "barras", "dur": 84, "titulo": "Dónde se va *el día*", "items": [{"texto": "Correo", "valor": 4, "sufijo": " h", "clave": true}, {"texto": "Juntas", "valor": 3, "sufijo": " h"}, {"texto": "Trabajo real", "valor": 1, "sufijo": " h"}], "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "animacion-papel-rojo-negro"}
   ```
3. **Puente «entonces».** La mancha de tinta cambia de hoja.
   ```json
   {"puente": "entonces", "dur": 18, "piel": "animacion-papel-rojo-negro"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "animacion-papel-rojo-negro", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua animacion-papel-rojo-negro
python3 scripts/kit/bloques.py --combina animacion-papel-rojo-negro
```

- **Pega directo con**: `cuaderno-mapa-mental-dibujado`, `tinta-particulas-tipografia`, `comic-edit`, `montaje-collage-papel`, `documental-filosofia-grabado`.
- **Con puente**: `montaje-documental-archivo-tipografico`, `video-ensayo-perfil-biografico`, `frase-apilada-tipografias`.
- **Evita juntarla con**: `comparativa-boceto-final`, `montaje-relleno-fractal`, `glitch-onirico-terminal`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
