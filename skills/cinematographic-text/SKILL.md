---
name: cinematographic-text
description: Úsala para poner por código texto cinematográfico tipo neón sobre un video vertical u horizontal (9:16 o 16:9), con golpes de una palabra grande, bloque compuesto (serif cursiva chica + sans grande) que se arma palabra por palabra, frase serif con acentos en negrita cursiva y subtítulo pequeño con resplandor medido. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Texto cinematográfico (neón) por código

Reproduce la tipografía del reel de referencia DgNl2dyTFm7 con el motor `proedit` (EDL JSON → MP4) y el plugin `ct_`. Solo es la capa de TEXTO: el fondo es cualquier montaje (material propio, dominio público o `ct_fondo`). Nunca uses la película, los personajes ni los textos del reel original.

Archivos: `scripts/kit/proedit.py` (motor), `scripts/kit/fx/ct_texto_cinematografico.py` (plugin), `scripts/kit/fonts/ct/` (Barlow Condensed, Barlow Semi Condensed, Fraunces; OFL), `scripts/examples/cinematographic_text/` (ejemplo de 15 s), `references/analisis.md` (medidas y paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md` (referencia del motor).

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
3. Copia `scripts/examples/cinematographic_text/build_edl.py`, cambia `PIEZAS`, `SUBS` y `SHOTS` (haz que cada pieza empiece en un corte del fondo).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 80 still.png`; revisa 1 still por pieza y luego `python3 ../../kit/proedit.py edl.json out.mp4` una sola vez (≈7 cuadros/s).
5. El fondo debe ser oscuro o saturado bajo el texto; sobre fondos claros el amarillo sigue leyendo por la sombra, el blanco no.

## QA

- Cada palabra en el cuadro previsto y ninguna se recorre al entrar la siguiente.
- Renglones de 2–4 palabras; nada pasa de 0.67 del ancho; bloque dentro de 0.39–0.61 H.
- Acentos en cursiva solo en palabras con carga, máximo 2 por renglón.
- El resplandor no tapa caras ni se corta en el borde de la caja (si la pieza es muy ancha, baja `alto`).
- Ortografía con acentos y signos de apertura (¿ ¡). Zona segura de reels: nada importante debajo de y 0.80.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json` con `estilos` de marca:
- Golpes y palabras grandes en **Montserrat Black**; golpes naranja `#ff7a1a` con resplandor naranja, palabras grandes blancas con resplandor cálido.
- Renglones chicos en Montserrat SemiBold blanco; acentos en **serif cursiva** (Fraunces Italic) naranja `#ff7a1a`.
- Fondo negro o material oscuro; blanco para el texto corrido.
- **Título solo en el gancho** (golpes + bloque); después solo el sub pequeño blanco con sombra. Sin zooms repetidos en el fondo (`cam.s` casi fijo).
- Cierre: último sub con el CTA de comentar y seguir (p. ej. «Comenta AGENTE y síguenos»).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- Nativo 9:16 (`"w": 1080, "h": 1920`): `python3 build_edl.py [--ailab]` → `edl.json` / `edl_ailab.json`, tal como se midió.
- Horizontal 16:9: `python3 build_edl.py --formato 16:9 [--ailab]` → `edl_169.json` / `edl_ailab_169.json` (`"w": 1920, "h": 1080`). En un EDL propio basta cambiar `w`/`h` (o `"formato": "16:9"`); las piezas no se tocan.
- Todas las alturas de `ESTILOS`, los huecos, el resplandor y la sombra se miden contra un alto de referencia: en vertical es el alto del cuadro; en 16:9 y 1:1 es lado corto × 16/9. Así la letra mide lo mismo respecto al lado corto: golpe 130 px de mayúscula, grande 117 px, serif 56 px, sub 35 px, tanto en 1080×1920 como en 1920×1080.
- Composición: golpes, bloque y frase siguen centrados (y ≈ 0.50). El subtítulo pequeño va a y = 0.681 en 9:16 (libra el pie de Reels), a 0.855 en 16:9 y a 0.79 en 1:1. Se cambia con `"centros": {"sub": 0.8}` en el gráfico o `"y"` en la pieza.
- Si la línea más ancha de una pieza no cabe (94 % del ancho en 9:16, área segura en los demás), la pieza entera se reduce sola; aun así parte las frases en renglones de 2–4 palabras en vertical.
- El fondo `ct_fondo` y los planos de material se adaptan solos (recorte `cover`). Verifica con `--still` un golpe, el bloque completo, la frase más larga y un subtítulo en cada formato.
