---
name: cinematographic-text
description: Úsala para poner por código texto cinematográfico tipo neón sobre un video vertical u horizontal (9:16 o 16:9), con golpes de una palabra grande, bloque compuesto (serif cursiva chica + sans grande) que se arma palabra por palabra, frase serif con acentos en negrita cursiva y subtítulo pequeño con resplandor medido. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Texto cinematográfico (neón) por código

Reproduce la tipografía del reel de referencia DgNl2dyTFm7 con el motor `proedit` (EDL JSON → MP4) y el plugin `ct_`. La capa de TEXTO está medida; el fondo lo pones tú, y **de él depende la mitad del resultado** (ver «El fondo: imagen con profundidad»). Nunca uses la película, los personajes ni los textos del reel original.

Archivos: `scripts/kit/proedit.py` (motor), `scripts/kit/fx/ct_texto_cinematografico.py` (plugin), `scripts/kit/fonts/ct/` (Barlow Condensed, Barlow Semi Condensed, Fraunces, Roboto Serif; OFL), `scripts/examples/cinematographic_text/` (ejemplo de 18 s: «La mayor migración animal»), `references/analisis.md` (medidas y paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md` (referencia del motor).

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/cinematographic_text`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (1080×1920, 24 fps; H = alto del cuadro)

1. **Todo entra por corte seco**: 0 cuadros de fundido, sin escala ni rebote. Cada palabra aparece en su **posición final** (la frase se maqueta completa desde el inicio; cada renglón va centrado con su ancho final).
2. **El texto no se mueve mientras el fondo corta.** Cada pieza nueva arranca en un corte del fondo; bajo el bloque ya completo el fondo puede cortar cada 3 cuadros.
3. **Gancho (primeros ~10 s) al centro del cuadro** (y 0.50); 3.4 palabras/s. Después, **subtítulo pequeño en y 0.68** el resto del video.
4. Cuatro piezas:
   - **Golpe**: una palabra en mayúsculas, sans condensada extra-negra, mayúscula de 0.068 H, amarillo `#fcff1e`. Dura 2–4 cuadros si es corta, 8–14 la última de la serie. La siguiente la sustituye.
   - **Bloque compuesto**: serif chica (ascendente 0.029 H) / PALABRA GRANDE blanca (0.061 H) / PALABRA GRANDE / serif chica. Ocupa 0.39–0.61 H y hasta 0.67 del ancho. 4–14 cuadros entre palabras; ya completo se queda ~15 cuadros.
   - **Frase neón**: 2–3 renglones de 2–4 palabras, serif amarilla `#f4fd34`, paso de línea 0.0375 H, ancho máximo 0.61. 2–9 cuadros entre palabras. Frases de 4 palabras van ×1.16.
   - **Sub pequeño**: frase completa de 3–5 palabras en un renglón, mayúscula 0.018 H, `#eff43e`, sombra negra apretada y sin resplandor. ~1.1 s por frase (16–36 cuadros).
5. **Acentos**: 1–2 palabras por renglón en negrita cursiva (la palabra con carga). Artículos y preposiciones en regular. Márcalas con `*asteriscos*`.
6. **Resplandor**: mezcla normal (no aditiva) hacia el color, alfa `0.42·e^(−d/14 px)` desde el borde de la letra (se apaga a ~60 px); debajo, sombra negra suave de 10–18 %. Núcleo plano, sin contorno. Sin oscurecer el resto del cuadro.
7. 5 cuadros sin texto antes de un remate (respiro) y nunca dos piezas del gancho a la vez (el sub pequeño sí puede entrar 4 cuadros antes de que salga la última frase).

## El fondo: imagen con profundidad

En la referencia cada plano es una ilustración con un sujeto, un color y luz propia. Un tinte plano de un solo color debajo de este texto se ve pobre, aunque la letra esté perfecta. Lo que se pide a cada plano:

1. **Un sujeto grande y claro**, cortado por la orilla si hace falta. En 9:16, entre medio cuadro y cuadro completo.
2. **Color de la toma, no pintado encima.** Los mapas del ejemplo (`PROF`, `VERDE`, `ROSA`, `BRASA`) van con `mix` de 0.16 a 0.62: hunden sombras y empujan un tono. Con `mix` 1 vuelves al tinte plano.
3. **Vecinos que contrastan**: rojo → azul → verde → violeta. Nunca dos planos seguidos del mismo color.
4. **Sombra detrás del texto.** El amarillo y el blanco van a la mitad del cuadro: encuadra para que ahí quede la parte media u oscura. Si hay un sol o una luz fuerte, mándala arriba o a un lado.
5. **Una foto también sirve** si se mueve con `foto_viva` (cámara 2.5D, `kit/fx/fv_foto_viva.py`): en el ejemplo lo son la aurora, el atardecer, la costa de noche y el amanecer.

El ayudante `enc(cx, cy, s0, s1, v=(cx, cy, s0, s1))` de `build_edl.py` encuadra por formato: dices qué punto de la toma va al centro (fracción 0–1) y con qué escala; `v` es el encuadre vertical, elegido aparte. No deja que la toma se salga del cuadro.

| Plano del ejemplo | Cuadros (9:16 y 16:9) | Qué lleva |
|---|---|---|
| ESTA / ES | 0–19 | medusa roja que llena el cuadro; corte al calamar |
| la *mayor* MIGRACIÓN ANIMAL del *planeta entero* | 20–86 | 3 planos de 12–18 cuadros y luego 7 de 3 cuadros bajo el bloque quieto |
| CADA NOCHE | 87–102 | aurora desde la Estación Espacial, foto viva |
| frases | 103–174 | calamar que sube, atardecer, cardumen, medusa |
| Y SI NO LA VISTE | 175–199 | un plano y alternancia de 2 cuadros |
| es porque *pasa* / *mientras* tú *duermes* | 200–247 | medusa rosa y costa de noche |
| cortinilla de serie | 248–311 | un casete real que flota casi a oscuras (`ct_casete`); solo su subtítulo |
| subtítulo pequeño | 312–431 | un plano por frase y fundido a negro |

## Técnicas → EDL

Un solo gráfico global: `{"type":"ct_texto","start":0,"dur":N,"piezas":[...],"over_finish":true}`. Los cuadros de cada palabra son relativos a `start`.

| Técnica | Pieza | Ayuda en `build_edl.py` |
|---|---|---|
| Golpe | `{"t":"golpe","fin":16,"lineas":[{"e":"golpe","p":[["ESTA",2]]}]}` | `golpes("ESTA ES", [2,16], 20)` |
| Bloque compuesto | `{"t":"bloque","fin":87,"lineas":[{"e":"serif","p":[["la",20],["*mayor*",24]]},{"e":"grande","p":[["VENTAJA",38]]},...]}` | `bloque(87, linea("serif","la *mayor*",[20,24]), linea("grande","VENTAJA",[38]), ...)` |
| Frase neón | `{"t":"frase","fin":175,"esc":1.0,"lineas":[{"e":"serif","p":[...]}]}` | `frase("cuando por *fin* / *aprendí* *a* usar *agentes* / de IA", [121,...], 175)` |
| Sub pequeño | `{"t":"sub","fin":279,"lineas":[{"e":"sub","p":[...mismo cuadro...]}]}` | `sub("Este es el episodio siete de", 243, 279)` |
| Fondo generado | plano `{"scene":"ct_fondo","dur":18,"paleta":[...],"semilla":1}` | `luces(18, semilla=1)` |

Opciones de `ct_texto`: `estilos` (sobrescribe por estilo: `fuente`, `acento`, `alto`, `color`, `color_acento`, `glow_color`, `glow:[a0,L]`, `sombra:[k,Ls]`, `track`), `huecos` (`"serif>grande": 0.013`), `centros` (`{"frase":0.4955}`), `entrada` (`corte` por defecto; `fundido` o `parpadeo` con `frames_entrada`). Por pieza: `y`, `x`, `esc`, `fade_out`. Por línea: `dx`, y cualquier clave de estilo. Fuentes disponibles: `sans_golpe`, `sans_bloque`, `serif`, `serif_it`, `serif_sub`, `mont_black`, `mont_bold`, `mont_semi`, o la ruta a un `.ttf`.

## Receta

1. Parte del guion (o de la voz ya alineada: cuadro = segundo × 24). Divide: gancho → golpes + un bloque + 1–3 frases; resto → subs de 3–5 palabras.
2. Asigna a cada palabra su cuadro. Sin voz, usa los del original: golpes 2–14 c, bloque 4–14 c entre palabras, frase 2–9 c.
3. Copia `scripts/examples/cinematographic_text/build_edl.py`, cambia `PIEZAS`, `SUBS` y la lista de `planos()` (haz que cada pieza empiece en un corte del fondo).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 80 still.png`; revisa 1 still por pieza y luego `python3 ../../kit/proedit.py edl.json out.mp4` una sola vez (≈7 cuadros/s).
5. El fondo debe ser oscuro o saturado bajo el texto. Sobre blanco puro (un sol, un cielo quemado) no lee ni el amarillo: mueve el encuadre.

## Pieza completa: episodio de serie (2 min y más)

La referencia no es solo su gancho: dura 133.5 s y cada tramo tiene un trabajo. Esta es la estructura medida; el gancho y el subtítulo salen de esta skill y el resto de las skills generales.

| Tramo | % de la pieza | Qué hace | Con qué se arma | Ritmo (planos por segundo, medido) |
|---|---|---|---|---|
| Gancho | 0–8 % | Texto neón grande sobre material muy cortado | las técnicas de arriba | un plano cada 0.6 s |
| Cortinilla de serie | 8–10 % | Objeto real recortado, con tu nombre en su etiqueta | `ct_casete` | 1 plano de 2.4 s |
| Promesa | 10–15 % | Un ejemplo por frase | receta `frases` (`recetas-de-ritmo-por-edl`) | un plano cada 0.9 s |
| Cortinilla del tema | 15–18 % | El mismo objeto, otra etiqueta | `ct_casete` | 1 plano de 3.3 s |
| Sinopsis | 18–46 % | Planos que ilustran cada frase; solo subtítulo chico | subtítulo de esta skill | un plano cada 0.9 s |
| Anécdota e impacto | 46–76 % | Baja la velocidad; vuelven planos del gancho | receta `rafaga` una vez | un plano cada 1.2–1.3 s |
| Lo que abrió | 76–86 % | Enumeración | `te_enumera` (`texto-y-escena`) | un plano cada 1 s |
| Vínculo y remate | 86–100 % | Regresa el plano inicial y termina en un plano general sin texto | receta `cierre` | termina con 4.6 s sin corte |

Entre tramos, una sola transición: `tg_fuga` de 10–12 cuadros (`transiciones-generales-por-codigo`). El subtítulo chico no cambia de estilo en toda la pieza.

## QA

- Cada palabra en el cuadro previsto y ninguna se recorre al entrar la siguiente.
- Renglones de 2–4 palabras; nada pasa de 0.67 del ancho; bloque dentro de 0.39–0.61 H.
- Acentos en cursiva solo en palabras con carga, máximo 2 por renglón.
- El resplandor no tapa caras ni se corta en el borde de la caja (si la pieza es muy ancha, baja `alto`).
- Mira la hoja sin leer el texto: ¿cada plano se entiende solo y tiene un color distinto al anterior?
- Ortografía con acentos y signos de apertura (¿ ¡). Zona segura de reels: nada importante debajo de y 0.80.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json` con `estilos` de marca:
- Golpes y palabras grandes en **Montserrat Black**; golpes naranja `#ff7a1a` con resplandor naranja, palabras grandes blancas con resplandor cálido.
- Renglones chicos en Montserrat SemiBold blanco; acentos en **serif cursiva** (Fraunces Italic) naranja `#ff7a1a`.
- Fondo negro o material oscuro; blanco para el texto corrido. El naranja no lee sobre rojo: la versión de marca del ejemplo cambia el primer plano por uno azul (`planos(ailab=True)`).
- **Título solo en el gancho** (golpes + bloque); después solo el sub pequeño blanco con sombra. Sin zooms repetidos en el fondo (`cam.s` casi fijo).
- Cierre: último sub con el CTA de comentar y seguir (en el ejemplo, «Comenta MAR y síguenos»).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cinematographic-text.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- Nativo 9:16 (`"w": 1080, "h": 1920`): `python3 build_edl.py [--ailab]` → `edl.json` / `edl_ailab.json`, tal como se midió.
- Horizontal 16:9: `python3 build_edl.py --formato 16:9 [--ailab]` → `edl_169.json` / `edl_ailab_169.json` (`"w": 1920, "h": 1080`). En un EDL propio basta cambiar `w`/`h` (o `"formato": "16:9"`); las piezas no se tocan.
- Todas las alturas de `ESTILOS`, los huecos, el resplandor y la sombra se miden contra un alto de referencia: en vertical es el alto del cuadro; en 16:9 y 1:1 es lado corto × 16/9. Así la letra mide lo mismo respecto al lado corto: golpe 130 px de mayúscula, grande 117 px, serif 56 px, sub 35 px, tanto en 1080×1920 como en 1920×1080.
- Composición: golpes, bloque y frase siguen centrados (y ≈ 0.50). El subtítulo pequeño va a y = 0.681 en 9:16 (libra el pie de Reels), a 0.855 en 16:9 y a 0.79 en 1:1. Se cambia con `"centros": {"sub": 0.8}` en el gráfico o `"y"` en la pieza.
- Si la línea más ancha de una pieza no cabe (94 % del ancho en 9:16, área segura en los demás), la pieza entera se reduce sola; aun así parte las frases en renglones de 2–4 palabras en vertical.
- El fondo `ct_fondo` y los planos de material se adaptan solos (recorte `cover`). Como cada plano tiene su encuadre por formato, revisa la hoja de los dos. Verifica con `--still` un golpe, el bloque completo, la frase más larga y un subtítulo en cada formato.

## Errores comunes

| Se ve así | Es por esto | Corrígelo así |
|---|---|---|
| Un color plano con letras encima | Toma sin sujeto o look con `mix` 1 | Cambia la toma; baja `mix` a 0.2–0.6 |
| El texto desaparece un momento | Una luz fuerte pasa por la mitad del cuadro | Cambia `cy` (o `y` en `foto_viva`) para mandarla arriba |
| En vertical el sujeto queda mocho | Se usó el encuadre horizontal | Da `v=(cx, cy, s0, s1)` propio |
| La cortinilla parece plantilla | Objeto dibujado, título grande, mucha luz | `ct_casete` con una foto recortada, sin título y casi a oscuras |
| Las letras del subtítulo chico se tocan | Serif de titular (trazos finos) a tamaño chico | `serif_sub` ya usa Roboto Serif condensada, `track` 0.004: no la aprietes |

## Qué cambió (25 dic 2026)

- Ejemplo nuevo con material moderno del mar profundo (NOAA) y de la noche vista desde la Estación Espacial (NASA). Antes, archivo de los 50 pintado de un solo color.
- Cortinilla con un casete de verdad: escena nueva `ct_casete` (`src` recorte PNG/WebP con transparencia, `luz`, `filo`, `fondo`, `otros`, `giro`, `ladeo`, `ancho`). `hacer_casete.py` recorta el tuyo y le pega la etiqueta. Adiós al título y a las dos fugas rosas.
- Subtítulo chico en una serif de texto condensada, como el reel; las letras ya no se tocan.
- Encuadre propio por formato (`enc`) y el primer cuadro ya trae texto e imagen.
- Medido contra los primeros 25 s del reel: movimiento por cuadro 8.6 (reel 7.7), luz media 52 (63), saturación 204 (139): va más saturado a propósito.
- **Lo que sigue por debajo del reel**: allá hay personajes con gesto en casi todos los planos; aquí son animales y paisajes, sin rostro humano. En vertical, varias tomas parten de video de 720p y se ven suaves de cerca.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una toma etalonada en un solo color; después, un corte a negro o a la misma toma sin texto. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** Una pregunta con la misma palabra encendida.
   ```json
   {"pieza": "pregunta", "dur": 60, "texto": "¿Qué harías con *dos horas* más?", "piel": "cinematographic-text"}
   ```
2. **Comparación.** Dos caminos, uno en la penumbra y otro prendido.
   ```json
   {"pieza": "comparacion", "dur": 84, "a": {"valor": 6, "sufijo": " h", "texto": "a mano"}, "b": {"valor": 40, "sufijo": " min", "texto": "con un agente"}, "piel": "cinematographic-text"}
   ```
3. **Cierre.** Cierre con el neón en la palabra que hay que comentar.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Comenta *AGENTE*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "cinematographic-text"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "cinematographic-text", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua cinematographic-text
python3 scripts/kit/bloques.py --combina cinematographic-text
```

- **Pega directo con**: `montaje-tarjetas-apiladas`, `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `montaje-relleno-fractal`, `montaje-palabra-centrada-viaje`, `subtitulado-luminoso`.
- **Evita juntarla con**: `montaje-collage-papel`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
