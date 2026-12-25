---
name: montaje-tipografia-gigante
description: Úsala para editar por código un montaje cinematográfico rápido en tungsteno con palabras rojas gigantes que llenan el cuadro una por golpe, detalles macro (ojo con reflejo, manos, pantallas de editor), destellos quemados de 1 cuadro, negativos y barridos; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Montaje cinematográfico con tipografía gigante

Estilo medido cuadro por cuadro en un reel de referencia (12.44 s, 311 cuadros a 25 fps). El ejemplo, **«La que sí salió»** (14.6 s, 351 cuadros a 24 fps), usa esas medidas con tema, texto y material propios: una noche de grabación, un solo cuarto naranja filmado, un ojo real en macro y la frase «Nadie va a oír las cien tomas que tiraste. / Solo van a oír la que sí salió. / Otra vez.». Solo visual.

**La idea**: una ráfaga de planos de detalle cálidos (un corte cada ~4 cuadros) y, en el centro, una frase dicha **una palabra por golpe** en rojo puro que ocupa todo el alto del cuadro, encima de planos generales que cambian por debajo sin esperar a la palabra. Destellos quemados de 1 cuadro marcan los golpes.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: son 21 clips de Mixkit que no se pueden repartir sueltos; tráelos una vez con `python3 scripts/kit/material.py scripts/examples/tipografia_gigante` (necesita internet).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/tipografia_gigante`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| Plugin del estilo | `scripts/kit/fx/tg_tipografia_gigante.py` |
| Ejemplo completo (50 planos, 19 palabras) | `scripts/examples/tipografia_gigante/build_edl.py` (clips en `material.json`, licencias en `CREDITS.md`) |
| Medición y paridad | `references/analisis.md`, fichas por técnica en `references/escenas.md` |

```bash
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
cd <skill>/scripts/examples/tipografia_gigante
python3 ../../kit/material.py .                                  # una vez: baja los clips
python3 build_edl.py                                             # 3:2; --formato 16:9 o 9:16 para los otros
python3 ../../kit/proedit.py edl.json --still 100 prueba.png      # un cuadro
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4  # hoja de contacto
python3 ../../kit/proedit.py edl.json salida.mp4
```

## Reglas medidas

**Palabra gigante**
- Color **#FE0300** (rojo puro), opaco, sin sombra, sin mezcla; encima del acabado (`over_finish: true`): ni grano ni viñeta.
- Alto: línea de mayúsculas en y = 0.000, base en y = 0.992 → ocupa todo el alto. Centrada en x = 0.5.
- Ancho = ancho natural × 0.37 (Inter Bold, tracking −0.05 em): la letra queda ~2.8× más alta que ancha. Palabras de 5+ letras topan a **0.985 del ancho** y se aprietan más.
- **Una sola palabra en pantalla**, corte seco, **2–8 cuadros por palabra (media 4.6 = 5.4 palabras/s)**. Huecos de 1 cuadro sin texto entre frases; un hueco largo (~20 cuadros, 0.8 s) parte la frase en dos.
- El fondo corta **debajo** de la palabra (no sincronizar cortes con palabras) y la primera palabra entra sobre un destello quemado.
- Tildes, ¿ y Ñ caben: la palabra se encoge para que la tilde no se salga (`acentos: true`).

**Montaje**
- En el reel, un corte cada **4.3 cuadros** de media (0.17 s); en el ejemplo, cada 6.6. Planos de 1 cuadro para destellos, negativos y barridos; los más largos, 10–14 cuadros (ojo macro, cuarto) y un respiro de 24 cuadros sin texto.
- Orden: ráfaga de detalles (≈3 s) → frase en palabras gigantes (≈2 s) → respiro → segunda frase (≈2 s) → ráfaga (≈3.5 s) que acaba en el ojo en tres tonos → remate de dos palabras y la persona trabajando.
- **Un solo lugar.** El plano general fijo se corta sobre sí mismo (la misma cámara, la persona en otra posición): por eso la palabra puede cambiar encima sin marear. Un segundo lugar de otro color (la cabina verde) descansa el naranja.
- Cámara casi fija: empuje corto (1.05→1.16 en 5 cuadros) en un solo golpe; deriva ≤ 5 % en el ojo.

**Etalonaje** (sin el texto)
- Una sola luz. `TUNG` tiñe a **mezcla 0.5** la toma que ya se filmó con luz naranja (si la tuya es de día, no la salva: busca material de noche). `CABINA` baja a verde apagado el segundo cuarto.
- Ojo: `OJO_CAL` (mezcla 0.82) + `tg_lente` abierta (`r` 1.12, `soft` 0.85) convierten un macro de día en un ojo en penumbra. La función `ojo()` lo centra: dile dónde está el ojo en tu toma (`ex`, `ey`).
- Pantallas y perillas: `tg_lente` con `r` 0.86 y `soft` 0.34; más cerrada parece un catalejo.
- Un ojo en azul frío (b −16) contra los cálidos; B/N solo en 2 planos cortos.
- Acabado: viñeta 0.38, grano 0.045, ca 0.0012, cap 0.95, contraste 1.2 con pivote 40, saturación 1.05.

## Técnicas → función / EDL

| Técnica | Cómo | Duración |
|---|---|---|
| Palabra roja gigante | GFX global `{"type":"tg_palabra","w":"HOY","start":195,"dur":6,"color":"#fe0300","xscale":0.37,"tracking":-0.05,"over_finish":true}` | 2–8 cuadros |
| Destello quemado (rojo→amarillo→blanco) | plano de 1 cuadro + `post tg_pop` (ganancia B,G,R 2.6/4.2/6 en toma cálida; 4.5/6.5/8 en toma apagada) + `finish` con `cap 1` y sin viñeta (función `pop()`) | 1 cuadro |
| Negativo de alto contraste con bordes de color | `post tg_hicon` (`lo`, `hi`, `blue`, `px`, `lente`) + `look none` (helper `hicon()`) | 1–2 cuadros |
| Barrido con desenfoque / aberración | `post tg_latigo` (`amt` 0.1–0.25, `ang`, `ca` 0.02) o solo el primer cuadro con `start`/`dur` | 1–3 cuadros |
| Velo claro | `post tg_velo` (`a` 0.6) | 1 cuadro |
| Interfaces de editor dibujadas (si no tienes pantalla filmada) | escena `tg_ui` con `modo` timeline/nodos/dock/vectorscopio/rueda/ruedas/scopes/curva/herramientas/celular/celular_lista + `post tg_lente` + `fx.dof` + `cam.rx` (helper `ui()`) | 1–8 cuadros |
| Ojo macro filmado | `ojo(segundo, look, (s0, s1), ex, ey)` en `build_edl.py` | 2–14 cuadros |
| Ojo dibujado (solo si no consigues uno real; se nota) | escena `tg_ojo` (`ojo:{cx,cy,r_iris,reflejo,iris_bgr}`), tono con `look` | 2–14 cuadros |
| Portada de libro con un ojo | `post tg_portada` sobre un plano `tg_ojo` | 3 cuadros |
| Reloj sobre la mesa / noche con luces | escenas `tg_reloj`, `tg_noche` | 4–11 cuadros |
| Etalonaje por plano | looks `TUNG`, `CABINA`, `OJO_CAL`, `OJO_AZUL`, `BW` en `build_edl.py` + `fx.gain` | — |

## Receta para un video nuevo
1. Escribe la frase (8–25 palabras, propias). Palabras cortas en golpes de 3 cuadros, largas en 5–8; parte la frase con un hueco de ~20 cuadros.
2. Consigue **una serie del mismo rodaje**: un plano general fijo largo, 6–10 detalles (manos, objeto, pantalla), un retrato y un ojo en macro. Quince clips de sitios distintos se ven como catálogo.
3. Copia `build_edl.py`, cambia la tabla `P` (duración, plano) y `FRASE` (cuadro, duración, palabra). El `assert` comprueba el total.
4. Pon un destello `pop()` al entrar a la frase y otro en cada bloque de texto; en los golpes sueltos, blanco y negro de 4 cuadros en vez de quemado; 2–4 negativos `hicon()`; barridos en los cambios de bloque.
5. Revisa con `--still` y `--sheet` antes del render completo.

## Errores comunes
- Ojo o cuarto dibujados por código, o archivo en blanco y negro: matan el estilo, que vive de la luz filmada.
- Destello en todos los cortes: son 3 en 14 s, uno por entrada de frase, siempre de 1 cuadro. Avisa de luces intermitentes al publicar.
- Negros grises: si subes `gamma` de `TUNG` por encima de 1 se pierde a la persona; por debajo de 0.75 se lava.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-tipografia-gigante.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- Cómo pedirlo: `python3 build_edl.py --formato 16:9` → `edl_169.json` (1920×1080); `--formato 9:16` → `edl_916.json` (1080×1920); sin argumento, el 3:2 medido (`edl.json`, 1620×1080). En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`. La tabla de planos y las palabras son las mismas; en vertical, `v=dict(…)` cambia a tomas filmadas en vertical (`*_v.mp4`) o a otro encuadre.
- `tg_palabra` en horizontal llena el ALTO (como se midió). En vertical llena el ANCHO: las palabras cortas (2–4 letras) siguen ocupando todo el alto; las largas no se aplastan más que `xscale_min` (0.22): bajan de alto y quedan centradas (`APRENDES` ≈ 0.42 del alto, `USAR` ≈ 0.85). `"ancla_y": 0` las pega arriba, `1` abajo.
- Escenas generadas (`tg_ui`, `tg_reloj`, `tg_noche`): en vertical se dibujan sobre un lienzo 3:2 del alto del cuadro y se recorta la franja centrada en lo importante (el cabezal del timeline, el celular, el reloj…): un detalle macro sin deformar. `"foco_x": 0–1` en el plano elige otra franja.
- `tg_ojo`: en vertical el ojo se escala al ancho (≈0.94) y se recorta centrado; el reflejo de la pantalla sigue en el iris.
- `tg_lente`: en vertical el círculo se mide sobre 0.75 × ancho (casi toca los lados) en vez de sobre medio ancho.
- `tg_portada` y `tg_dobleexp`: en vertical la portada ocupa 0.07–0.93 del ancho y el título se reduce para caber en ella.
- En este estilo la palabra gigante NO respeta el área segura (llena el cuadro a propósito); no pongas texto pequeño importante arriba o abajo en vertical.

## QA
- Ninguna palabra con tilde cortada; rojo medido en pantalla ≈ (254, 3, 0) en RGB.
- Ninguna palabra dura menos de 2 ni más de 8 cuadros; nunca dos palabras a la vez.
- `npx hyperframes measure cuts|energy|look` contra la referencia: energía r ≥ 0.7 con lag 0; luma 0.85–1.15; `same_look: true`.
- Los destellos deben llegar a blanco (Y95 255): si salen naranjas, sube la ganancia de G/B o usa un plano más claro.
- Sin logotipos ni interfaces reales de marcas (las pantallas son dibujadas).

## Versión AI Lab School
- Tipografía **Montserrat ExtraBold/Black** en lugar de Inter (`palabra_mascara` acepta otra fuente cambiando `_inter` por `PE.font("ExtraBold", px)`; recalibra `xscale` con 3 palabras), en **naranja #ff7a1a** sobre planos negro/blanco; acentos en blanco.
- La frase gigante solo en el **gancho** (primeros 3–5 s); el resto, planos de detalle sin texto o con subtítulo pequeño.
- Sin zooms repetidos: un solo empuje por video; el resto, cortes secos.
- Etalonaje: tungsteno más neutro (look `ailab` del motor) y pantallas de herramientas de IA dibujadas (sin marcas).
- Cierre con CTA: “Comenta APRENDER y sígueme para más” en Montserrat, 2–3 s, sobre negro.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una toma quieta y oscura de dos segundos; después, silencio: negro, cita o plano fijo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Un dato con la misma letra que llenaba el cuadro.
   ```json
   {"pieza": "dato", "dur": 51, "valor": 3, "sufijo": "", "texto": "segundos para que se *queden*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "montaje-tipografia-gigante"}
   ```
2. **Comparación.** Dos golpes enfrentados: lo que era contra lo que es.
   ```json
   {"pieza": "comparacion", "dur": 72, "a": {"valor": 90, "sufijo": "", "texto": "tomas"}, "b": {"valor": 4, "sufijo": "", "texto": "sirven"}, "piel": "montaje-tipografia-gigante"}
   ```
3. **Cierre.** Remate en negro después del último destello.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "Ahora *tú*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "montaje-tipografia-gigante"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-tipografia-gigante", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-tipografia-gigante
python3 scripts/kit/bloques.py --combina montaje-tipografia-gigante
```

- **Pega directo con**: `montaje-documental-hipercorte`, `siluetas-alto-contraste`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `tinta-particulas-tipografia`, `frase-apilada-tipografias`, `montaje-palabra-centrada-viaje`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
