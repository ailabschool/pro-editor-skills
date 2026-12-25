---
name: reel-texto-es-la-imagen
description: "Úsala para producir reels verticales u horizontales donde la frase es la imagen: serif sobre pared de color, texto escalonado, palabra por palabra con voz, palabra clave que cambia de fuente, collage 3x3 o díptico. Necesita Python (OpenCV, NumPy, Pillow) y ffmpeg; trae sus fuentes y plantilla de ejemplo."
---

# Reel «el texto es la imagen» (frase editorial)

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo); para sincronizar palabra por palabra con una voz agrega `faster-whisper` (baja su modelo la primera vez).
2. **Fuentes**: vienen dentro de la skill (`assets/fonts/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **El material lo pones tú**: esta skill no trae videos ni fotos de terceros. Lo que no encuentre lo marca en la salida (no lo inventa); revisa esos avisos antes del render final.

## Ejemplos visuales

Los ejemplos animados (WebP) y las cuadrículas de control de esta skill están en el repo `ailabschool/pro-editor-skills`, en `skills/reel-texto-es-la-imagen/ejemplos/`. No van dentro del plugin para que pese menos.

Un cuadro por preset de `plantillas/ejemplos/`:



Formato en el que la tipografía hace el trabajo de la imagen: una frase corta (pregunta, dilema, afirmación, cita) se arma palabra por palabra sobre un fondo sencillo, a tempo de la música o de la voz, y la foto o el video sólo acompañan. Se produce desde cero con el motor `plantillas/texto_imagen.py` (Python + Pillow + ffmpeg) a partir de un proyecto JSON.

Referencias analizadas: `references/motivacionales/F2-texto-es-la-imagen/` (10 videos, cada uno con `edl.json`, `techniques.json` y `diagnostico.md`). En esta skill se citan como F2-01…F2-10 (tabla en `referencias/mapa-referencias.md`).

## Cuándo usarla y cuándo no

Úsala cuando:
- El mensaje cabe en 1–4 frases cortas y la fuerza está en leerlas (dilema, indirecta, pregunta, afirmación de valía, cita, manifiesto).
- No hay material de video bueno, o hay una sola foto/objeto que sirve de lienzo.
- Hay una locución y quieres subtítulos-protagonista palabra por palabra.
- Quieres una pieza corta en loop (5–15 s) que se guarde o se reenvíe.

No la uses cuando:
- La historia depende de acción, personas o lugares en movimiento (usa la familia de montaje / vida vivida).
- El texto pasa de ~45 palabras sin voz: nadie lo lee. Divide en carrusel o usa crawl (preset 7) sólo para citas.
- Se necesita una figura o símbolo como protagonista (usa la familia de símbolo / match cut).

## Guion primero

Antes de maquetar, escribe el texto con la skill de guion: `../guion-reels-motivacionales/SKILL.md` (gancho 0–3 s, reenganche, identificable → compartible, estructura en 5 pasos). Reglas propias de este formato en `referencias/plantilla-texto.md`. Resumen:
- 4–8 palabras por bloque, 1–3 palabras por renglón, cortes de renglón por sentido («¿VALIÓ / LA PENA / INTENTARLO?»).
- Estructuras que funcionan: **dilema** (pregunta / matiz / contra-pregunta / matiz, F2-01), **tesis–razón–orden** (F2-02), **excusa confrontada** (F2-03), **afirmación con lista** (frase central + 8 complementos, F2-05), **preguntas-herramienta** (F2-08), **frase cortada + palabra clave** (F2-10).
- Una sola palabra clave por bloque, la que carga el sentido: se marca `*así*` y es la que cambia de fuente.

## Estructura temporal tipo

Pieza base de 8–15 s (sin voz) o lo que dure la locución (con voz):

| Tiempo | Qué pasa |
|---|---|
| 0.0 s | Ya hay una palabra en pantalla en el cuadro 0 (nunca negro vacío). |
| 0–3 s | Gancho: la pregunta o tesis se arma palabra por palabra, una cada corchea (0.28–0.30 s). Si el formato lleva parpadeo de fondo, empieza aquí. |
| 3–4 s | Bloque completo quieto 0.6–1.2 s para que se lea (o la palabra clave cambia de fuente 4–6 veces cada 0.2–0.27 s). |
| 4–10 s | Bloques 2 y 3 con la misma mecánica; alterna familia tipográfica (serif → sans) o fondo para marcar la contra. |
| último 1.5–3 s | Remate: palabra clave sola, collage lleno, o la pregunta abierta quieta. Que el último cuadro empate con el primero para el loop. |

Variantes (presets en `plantillas/ejemplos/`, cada uno renderiza solo):

1. **`01_pared_serif`** — foto con pared de color (o foto teñida) alternando con papel claro en cada palabra; serif negrita en mayúsculas arriba-izquierda; el color del texto se invierte con el fondo (blanco / carmesí). Segunda frase en sans sobre acuarela. (F2-01, F2-02)
2. **`02_negro_escalonado`** — negro, crema #F3E9D2, renglones escalonados a la derecha mezclando serif fina y grotesca negra; remate con palabra clave que cambia de fuente. (F2-03)
3. **`03_diptico_libreta`** — papel claro, frase repetida en renglones arriba y abajo, libreta de espiral al centro con dos fotos que cambian cada 4 cuadros alternadas; loop exacto. (F2-04)
4. **`04_collage_3x3`** — rejilla 3x3, centro negro con la frase base; las 8 celdas se encienden en espiral, una por tiempo musical, con un pie que completa la frase. (F2-05)
5. **`05_palabra_por_palabra_voz`** — negro, grotesca condensada en mayúsculas justificada; cada palabra entra cuando la voz la dice (lee `words.json`); la frase se corta y la palabra clave aparece sobre una imagen en tarjeta redondeada, ciclando fuentes. (F2-10)
6. **`06_papel_palabra_clave`** — papeles doblado/arrugado alternando, serif de libro grande, palabra clave con cambio de fuente e inserto «tarjeta sobre foto» al cerrar cada pregunta. (F2-08)
7. **`07_crawl_cita`** — cita larga que sube sobre imagen invertida/teñida. (F2-09)
8. **`08_pregunta_cine`** — pregunta de apertura con itálica + serif de cine, halo, grano, viñeta y parpadeo de proyector; luego palabras dispersas alrededor de un objeto. (F2-07)
9. **`09_tipeo_foto_pila`** — serif pequeña que se escribe con un retrato que salta al lado; después pila de fotos B/N que caen sobre papel con una palabra en itálica. (F2-06)

10. **`10_lo_harias_otra_vez`** — **la muestra de la skill**: una sola idea contada con cinco de estas maquetas a cuadro lleno en los dos formatos (17.7 s, 100 BPM): pared que alterna con pintura, frase sobre un incendio de Turner, collage 3x3 que completa «pero aprendiste…», negro escalonado y papel con palabra clave que cambia de letra y cierra sobre el cielo rojo de Church. **Dos familias en toda la pieza** (Playfair y Archivo Black) y pies con sombra (`velo` 0.8 en la rejilla). Empieza por aquí.

## Parámetros

- **En vertical, a cuadro lleno.** Una franja de 16:9 en medio de un cuadro negro se ve como video ajeno pegado: en 9:16 el marco es `completo` y la letra crece (serif negrita en mayúsculas 0.11 del ancho, serif de libro 0.18–0.20, condensada 0.20, una palabra sola 0.26). La `banda` queda para horizontal, donde llena el cuadro.
- **Lienzo**: 1080x1920 (o 1920x1080 con `--formato 16:9`), 30 fps. Marco `completo`, `banda` (alto 0.30–0.42 de la altura, centrada; F2-01/02/07/09) o `caja`.
- **Duración**: 5–15 s sin voz (loop); con voz, la locución + 0.5–1.5 s de cola.
- **Ritmo**: una palabra cada corchea: 60/BPM/2 (100 BPM → 0.30 s; 107 BPM → 0.28 s). Con voz: el tiempo de inicio de cada palabra menos 0–0.03 s. Cambio de fuente de la palabra clave: 0.2–0.27 s por variante. Celdas de collage: un tiempo o dos (0.6–1.1 s). Estrobo de libreta: 0.13 s.
- **Tipografía** (alias incluidos, todos OFL; ver `assets/CREDITOS.md`):
  - Serif editorial negrita en mayúsculas → `serif_bold` (Playfair Display Bold), tam 0.05–0.07 del ancho, interlineado 1.0.
  - Serif de libro → `garamond` / `garamond_it` (Cormorant Garamond), tam 0.08–0.12.
  - Serif de cine con itálica → `display` / `display_it` (DM Serif Display), con `halo`.
  - Grotesca condensada → `condensada` (Anton), tam 0.13–0.15, justificada.
  - Grotesca negra → `sans_black` (Archivo Black); sans limpia → `sans` (Inter Medium).
  - Para el cambio de fuente: `gotica` (UnifrakturMaguntia), `mano` (Caveat), `hueco` (sólo contorno).
- **Color**: pocas tintas. Pared/papel: carmesí #9B1B30 sobre rosa pálido #F8ECEF, blanco sobre foto; crema #F3E9D2 sobre #050505; rosa #E58E9C sobre amarillo #EFE59A; gris #262626 sobre papel #ECE9E2. Si la foto no tiene pared de color, `filtro.tinte` (#7A1E2C al 0.6).
- **Grano**: 0.03 por defecto (casi invisible); 0.07 + viñeta 0.55 + parpadeo 0.04 para look de proyector.
- **Posición**: bloque arriba-izquierda (x 0.08–0.10) en pared/banda; centrado en escalonado, collage y palabra clave; arriba de pantalla en palabra por palabra (caja y 0.06).

## Implementación por código

```
cd mi-reel/                                  # material/ + proyecto.json
python <skill>/scripts/words_simulados.py guion_voz.txt -o words.json --inicio 0.4   # o transcribir.py voz.wav
python <skill>/plantillas/texto_imagen.py proyecto.json --escala 0.5 --cuadro 3.2 -o previa.png  # revisar cuadros
python <skill>/plantillas/texto_imagen.py proyecto.json -o mudo.mp4
python <skill>/scripts/musica.py -o musica.wav --dur 25.5 --bpm 100 --golpes 3.6,9.0 --tics words.json
python <skill>/scripts/mezcla.py mudo.mp4 musica.wav -o final.mp4 [--voz voz.wav]
python <skill>/scripts/qa.py final.mp4 --cuadricula cuadricula.jpg
```

El esquema completo del JSON está en `referencias/esquema.md`. Lo esencial:
- `escenas[]` con `inicio`, `fin`, `fondo` o `fondos` + `alternar` (`"palabra"` o segundos), `marco`, `entrada` (`fundido`/`flash`) y `capas[]`.
- Capa `texto`: `texto` con `/` = corte de renglón, `{alias}palabra` = estilo del diccionario `estilos`, `*palabra*` = palabra clave; `modo` `lineas` | `justificado` | `escalonado` | `disperso` | `crawl`; `aparicion` `{tipo: palabra|todo, modo: uniforme|beat|words|lista}`; `clave` `{variantes[], ciclo, espera, vueltas, parar_en}`; `color_por_fondo`, `contorno`, `hueco`, `halo`, `sombra`.
- Otras capas: `imagen` (o `secuencia` que estroba), `rejilla` (collage), `libreta`, `patron`, `pila`, `rect` (tarjeta).
- **Sincronía con voz**: el proyecto apunta a `"words": "words.json"` (formato `words@1`: `{"words":[{"w","start","end","p"}]}`). Cada capa con `aparicion.modo = "words"` consume, en orden, las palabras del JSON que coinciden con su texto (sin acentos ni signos; tolera palabras partidas y busca hasta 4 adelante; si falta alguna, interpola). Por eso el texto en pantalla debe seguir el orden de la locución; puedes omitir palabras de la voz, no reordenarlas.
- La maqueta se calcula con la frase completa: las palabras aparecen en su lugar final y nada se recoloca.

## Receta de sonido

- Sin voz: música suave a tempo fijo (pad + piano en arpegio de corcheas, 95–110 BPM). Las palabras caen en corcheas; los cambios de bloque en el tiempo 1 del compás con un golpe grave (`--golpes`). Un hueco de 0.2–0.3 s de silencio antes de la palabra clave la hace aterrizar (`--silencio`).
- Con voz: la voz manda; música −16 dB bajo la voz con ducking (`mezcla.py --voz`). Pausa de 0.3–0.6 s antes de cada palabra clave para el corte a imagen. Los «tics» suaves por palabra (`--tics words.json`) son opcionales y sirven de marcador cuando aún no hay voz.
- Mezcla final: `loudnorm` en dos pasadas a −14 LUFS integrados, limitador con sobremuestreo x4 y pico ≤ −1 dBTP (el script apunta a −1.5 antes del AAC). AAC 192 kbps, 48 kHz.

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080x1920. Horizontal 1920x1080:

```bash
python <skill>/plantillas/texto_imagen.py proyecto.json -o h.mp4 --formato 16:9    # también 1:1, 4:5, ANCHOxALTO
python <skill>/plantillas/texto_imagen.py proyecto.json --cuadro 3.2 -o c.png --formato 16:9
```
o en el JSON: `"lienzo": {"w": 1920, "h": 1080}` o `"lienzo": {"formato": "16:9"}`.

Qué cambia en horizontal:
- **Tamaños:** `tam`, `radio`, `lomo`, `hueco` y pies se miden contra el **lado corto** del marco (en vertical, contra su ancho): `tam` 0.09 da 97 px en los dos formatos. Las `caja` siguen en fracción, así que el bloque se ensancha y la frase se reparte en menos renglones.
- **Marco `banda`:** conserva su proporción (alto 0.317 = 16:9) y crece hasta llenar el cuadro, con todo su contenido a escala.
- **Ajustes por formato:** el marco, una escena o una capa aceptan `"horizontal": {"caja": [...], "tam": ..., ...}`, valores que solo aplican en lienzo apaisado. Úsalo cuando una maqueta pensada en columna quede achatada: `03_diptico_libreta` (libreta `[0.2, 0.21, 0.6, 0.58]`, patrones de 0.15 de alto) y `05_palabra_por_palabra_voz` (bloque justificado `[0.24, 0.1, 0.52, 0.8]`) ya lo traen.
- **Collage 3x3, pila y tarjetas:** van en fracción del marco; las celdas quedan apaisadas.

`qa.py` acepta 1080x1920 y 1920x1080 (`--res` para otra). En vertical a pantalla completa, texto entre 13 % y 76 % del alto; con marco `banda` ya queda dentro.

## Lista de verificación final

- [ ] Cuadro 0 con texto; gancho legible en 3 s sin sonido.
- [ ] Ninguna palabra se mueve de lugar al aparecer la siguiente; renglones de 1–3 palabras; nada a menos de 6 % de los bordes (zona segura de la interfaz: dejar libre el 12 % inferior).
- [ ] Contraste suficiente en cada fondo de la alternancia (revisa los dos colores de `color_por_fondo`).
- [ ] Con voz: cada palabra aparece a ±2 cuadros de su sonido (`qa.py --words` + cuadros sueltos).
- [ ] Palabra clave: termina en una variante legible (`parar_en`) antes de que acabe la escena: `espera + ciclo × variantes × vueltas` < duración.
- [ ] Duración = múltiplo del ciclo si es loop (libreta, collage).
- [ ] `qa.py` en OK: 1080x1920 (o 1920x1080), 30 fps, −14 ±1 LUFS, pico ≤ −1 dBTP, sin metadatos.
- [ ] Créditos de imágenes y fuentes anotados.

## Errores conocidos

- Texto que no coincide con la transcripción (números, contracciones): el alineador interpola, pero corrige `words.json` a mano o escribe el número igual que la voz.
- Palabra clave con fuente mucho más ancha que la base: se centra en su hueco y puede invadir el vecino; dale renglón propio.
- `justificado` con un renglón de dos palabras abre huecos enormes (es el look de F2-10); si no lo quieres, usa `lineas`.
- Fondos de imagen con `kenburns` se recalculan cada cuadro: más lento. Para previas usa `--escala 0.5`.
- Commons limita la tasa de descargas (HTTP 429): `bajar_dominio_publico.py` reintenta y salta; revisa que no queden archivos vacíos.
- ffmpeg escribe la etiqueta `encoder` aun con `bitexact`: `mezcla.py` hace un remux final que la quita junto con el SEI de x264.
- `faster-whisper` con algunas versiones de PyAV falla al abrir el audio: `transcribir.py` decodifica con ffmpeg y le pasa el arreglo.

## Entrega sin metadatos

`mezcla.py` ya entrega H.264 (`-preset veryfast -crf 20`, yuv420p, 30 fps) + AAC 192k con `-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`, remux con `filter_units=remove_types=6` y `encoder=` vacío, y `+faststart`. Verifica con `qa.py` (debe decir «metadatos: ninguno»).

## Archivos

- `plantillas/texto_imagen.py` — motor. `plantillas/ejemplos/*.json` — 10 presets + `words_ejemplo.json`.
- `scripts/` — `words_simulados.py`, `transcribir.py`, `musica.py`, `mezcla.py`, `qa.py`, `bajar_dominio_publico.py`.
- `assets/fonts/` (OFL) y `assets/ejemplo/` (pinturas de dominio público) con `assets/CREDITOS.md`.
- `referencias/esquema.md`, `referencias/plantilla-texto.md`, `referencias/mapa-referencias.md`.
