---
name: motion-tipografia-retro-editorial
description: "Úsala para editar por código un video de motion typography retro editorial: tarjetas negras con renglones finos y mucho aire, letra ancha con tinta irregular que entra palabra por palabra en esquinas opuestas, clave dorada, láminas despintadas de orilla en picos con un objeto recortado, fotos impresas, media pantalla con rayos, panel diagonal, tachón, óvalo y corchetes; en 16:9 o 9:16 (también 4:3). Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Motion tipografía retro editorial

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`tacha` no hace nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Una revista de los setenta que se mueve: una idea por tarjeta, letra contenida que entra en seco y medio cuadro vacío para que respire. Sirve para explicar un proceso, contar un producto o desmentir una creencia.

Referencia medida: reel de Instagram `Dgkd_jJS0pW` (46.5 s, 4:3, 30 fps). Solo lo visual. Mediciones en `references/analisis.md`, una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/motion-tipografia-retro-editorial.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete (Wikimedia Commons, ver `CREDITS.md`); no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/retro_editorial`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu contenido**: copia `build_edl.py` y cambia textos, cuadros y fotos. Los tamaños y colores son la receta.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se ve tosco, como plantilla | Letra demasiado grande o fondos de color puro | El apoyo mide .062 y la clave .118 del alto en 16:9 (.0355 y .068 en 9:16); el color va en láminas con textura (`oxido`, `aerosol`), no en fondos lisos |
| Se ve vacío | Tres tarjetas seguidas sin imagen | El negro con pura letra va solo, entre dos tarjetas con foto, recorte o panel |
| «Falta el archivo de material…» | El EDL nombra una foto que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/re/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| El recorte trae pedazos del fondo | Mate con errores | `mate_foto.py foto.jpg mate.png --objeto x0,y0,x1,y1 --mas "x,y x,y" --menos "x,y x,y" --ver revision.jpg` |
| Una palabra sale más chica de lo que pediste | No cabía entre los márgenes y se redujo sola | Usa una palabra más corta o pártela en dos líneas |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las tarjetas del ejemplo (18.7 s, 11 tarjetas)

| Cuadros | Tarjeta | Piezas |
|---|---|---|
| 0–47 | Gancho | `panel` despintado (`oxido`) con orilla en picos, `cutout` y estrella; la frase, en el negro. El cuadro 0 ya funciona de portada |
| 48–89 | Negro, esquinas opuestas | apoyo arriba a la izquierda, clave abajo a la derecha |
| 90–141 | Blanco, dos pares chicos al centro | `block` + `link` + rojo en cursiva |
| 142–191 | Rojo rociado (`aerosol`) | `pop_image` que sube y cambia de foto cada 9 cuadros |
| 192–239 | Media pantalla | `toma` + `panel` ámbar con rayos apenas visibles; las palabras se apilan al centro |
| 240–305 | Negro, proceso | `circle` que gira y se tuesta; la palabra cambia con el tono (`hasta`) |
| 306–351 | Crema | entra con `re_iris`; media pantalla **filmada** (`toma` con `src/vertido.mp4`), línea y óvalo |
| 352–407 | Panel diagonal verde | `cutout` con cuatro variantes, su `fantasma` impreso en grande y el nombre en chico |
| 408–453 | Marco de puntos | `dots_image`: seis fotos, una cada 7 cuadros |
| 454–505 | Negro, remate | media pantalla **filmada** (`src/chorro.mp4`) y la frase del lado libre, con `brackets` |
| 506–559 | Cierre | el gancho en espejo, con otro objeto. Sin firma: así cierra limpio |

**Tu marca**: va en el cierre, en chico, bajo «CON CAFÉ.». Añade a esa tarjeta un `block` con `x` 0.945 (0.915 en 9:16), `y` 0.80 (0.775), `align` "r", `size` 0.026 (0.0155) y tu nombre en mayúsculas; `edl_ailab_*.json` lo trae puesto. No dejes un texto de relleno.
**Las dos tomas filmadas** no vienen en el paquete (licencia de Mixkit): `python3 scripts/kit/material.py scripts/examples/retro_editorial` las baja.

## Reglas

1. **Corte seco siempre.** Cada palabra aparece entera en un cuadro y en su lugar final; nada de fundidos ni rebotes en el texto.
2. **Una tarjeta, una idea**: de 1.4 a 2.2 s. Una palabra cada 3–9 cuadros, al ritmo de la voz.
3. **Dos medidas de letra en todo el video**: apoyo blanco de .062 y clave dorada de .118 (alto de mayúscula entre alto del cuadro, en 16:9; en 9:16, .0355 y .068). Son las del reel. Agrandarla es lo que más rápido lo echa a perder.
   **Aire**: la letra ocupa menos de la mitad del cuadro, no toca fotos ni paneles y siempre arranca en el mismo margen (5.5 % en 16:9, 8.5 % en 9:16).
4. **Todo se mueve un poco**: la tarjeta crece cerca de 3 % de principio a fin, los recortes crecen un poco más que el fondo y se balancean cada 4–6 cuadros.
5. **Color**: negro rayado una de cada dos tarjetas; las demás, rojo, crema, blanco, verde u ocre, siempre apagados y con textura. Nunca dos de color seguidas de más de tres.
6. **Dorado `#f0c04a` para la clave; rojo `#b8221f`** solo sobre blanco o crema. Sobre rojo, la clave va en blanco y cursiva.
7. **Una sola marca por tarjeta**: corchetes o línea de unión. Nada de óvalos ni tachones (ya no se dibujan). Sin destellos ni calcomanías de relleno.
8. La foto ilustra la palabra que se lee en ese momento; si no la ilustra, no va.

## Piezas de `re_card`

| Pieza (`type`) | Qué hace | Claves |
|---|---|---|
| `block` | texto palabra por palabra | `x`, `y`, `align` l/r/c, `size`, `gap`, `color`, `lines` → `[[texto, cuadro, {color, italic}]]`; por línea: `size`, `italic`, `oval`, `brackets` |
| `cutout` | objeto recortado con orilla de papel | `src` + `mate`, o `srcs` [[foto, mate]] con `cambia` y `cambia_desde`; `size`, `sube`, `wob`, `giro`, `crece`, `edge`, `sombra`, `star`, `fantasma` (el mismo objeto, enorme y tenue, en el fondo) |
| `toma` | media pantalla de foto o video | `src` o `srcs` + `every`, `x0..y1`, `diag` o `diag_y` con `lado` (d, i, a, r), `zoom`, `pan`, `foco`, `filo`, `luz` (sube la exposición de un video) |
| `panel` | color en parte del cuadro | `x0..y1`, `diag`, `lado`, `color`, `modo` (`rayos`, `rayado`, `liso`, `aerosol`, `oxido` con `color2`), `filo`, `zig` + `picos` (orilla en picos), `doblez` (segunda hoja) |
| `pop_image` | foto impresa con sombra de color desfasada | `srcs`, `every`, `swap_from`, `w`, `h`, `rz`, `rise`, `shadow`, `impresa`, `look` |
| `circle` | recorte circular | `srcs`, `every`, `r`, `spin`, `gira`, `ring` |
| `dots_image` | foto con marco de puntos | `srcs`, `every`, `x0..y1`, `color`, `dot`, `b` |
| `link` · `brackets` | línea de unión y corchetes (`tacha` y `oval` ya no se dibujan) | `x0`, `y0`, `x1`, `y1`, `dur`, `w`, `color` |
| `sparkle` · `sticker` · `icons` · `pop_tile` · `parens` · `disc` · `brand` | adornos y cierre | ver `references/escenas.md` |

Toda pieza lleva `at` (cuadro en que entra) y acepta `hasta` (cuadro en que se quita). En el plano: `bg`, `tex` (`vhs`, `aerosol`, `paint`, `paper`, `none`), `guides`, `push`, `tinta` (0–1), `ancho` (1.13 = letra 13 % más ancha), `plata` (brillo del blanco), `face` (`Sora`, `Fredoka`, `Montserrat-ExtraBold`). Transición: `"tin": {"type": "re_iris", "frames": 6, "color": "#c9191a", "x": .77, "y": .52, "r": .26}`.

```json
{"scene": "re_card", "dur": 48, "bg": "#000000", "tex": "vhs", "ancho": 1.13, "plata": 0.5, "ajusta": false, "clean": true, "look": "none", "items": [
  {"type": "panel", "at": 0, "x0": 0.47, "x1": 1, "y0": 0, "y1": 1, "lado": "i", "color": "#bd7418", "color2": "#776a2e", "modo": "oxido", "zig": 0.115, "picos": 4, "doblez": 0.03},
  {"type": "cutout", "at": 0, "src": "src/racimo.jpg", "mate": "src/racimo_mate.png", "x": 0.765, "y": 0.52, "size": 0.6, "every": 6, "crece": 0.05, "edge": 0, "star": {"r": 0.41, "color": "#a81f1c", "gira": 0.04}},
  {"type": "block", "x": 0.055, "y": 0.555, "align": "l", "size": 0.118, "color": "#f0c04a", "lines": [[["FRUTA", 18]]]}]}
```

## Receta con tu tema
1. Escribe la historia en 9 a 12 tarjetas: gancho, lo que no es, cómo empieza, dos o tres pasos, resultado, pregunta y remate.
2. A cada tarjeta dale una palabra clave (de 4 a 8 letras) y un objeto que la ilustre.
3. Recorta los objetos: `python3 scripts/kit/mate_foto.py taza.jpg src/taza_mate.png --objeto 300,120,1500,1180 --ver revision.jpg`.
4. Saca los cuadros de cada palabra de la voz (cuadro = segundo × 30 − inicio de la tarjeta).
5. Cambia `build_edl.py`; cada `h(a, b)` es horizontal y vertical. Revisa el último cuadro de cada tarjeta: ahí el empuje es máximo.
6. Renderiza una vez: `python3 scripts/kit/proedit.py edl_169.json salida.mp4`.

**Antes de entregar**: ningún texto toca la orilla en el último cuadro; los corchetes dejan leer la palabra; el nombre de la variante coincide con el objeto; crédito a cada foto.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos): `edl_169.json` y `edl_916.json`, más `edl_ailab_169.json` y `edl_ailab_916.json`.

- Lo que en horizontal va lado a lado, en vertical se apila: foto arriba y panel abajo, objeto al centro y texto encima.
- La letra vertical mide .57 veces la horizontal en fracción del alto (el lado que limita es el ancho) y el texto queda entre 13 % y 80 % del alto.
- Con `"ajusta": false` las medidas se toman tal cual y ningún renglón pasa del 95.5 % del ancho. Sin esa clave, una tarjeta pensada en 4:3 se adapta sola a 16:9, 1:1 o 9:16.

## Versión con tu marca
`edl_ailab_*.json` cambia el dorado y el rojo por naranja, los fondos por negro, blanco y naranja, y la letra por Montserrat. Para la tuya, cambia las líneas de color al inicio de `montar()` en `build_edl.py`.

## Qué cambió en esta versión
- Dos tarjetas llevan media pantalla filmada (agua que cae, chorro de espresso) y el cierre ya no trae texto de relleno.
- Composición corregida contra el reel: la letra bajó casi a la mitad, volvió el aire y se fueron el azul puro, las orillas blancas y los destellos.
- Letra más ancha, con tinta irregular y arranque plateado, más cercana a la de la referencia.
- Texturas nuevas: lámina despintada (`oxido`), rociado de granito (`aerosol`), orilla en picos con segunda hoja y objeto fantasma en el panel.
- Ejemplo con fotos a color y objetos recortados, media pantalla con rayos, panel diagonal con variantes, iris de color.

**Nivel de paridad**: comparada a ojo, tarjeta contra tarjeta, con el reel. Lo que sigue por debajo: la referencia tiene personas filmadas en sus medias pantallas y aquí hay manos y objetos; sus ilustraciones a mano y su cartel de producto armado por piezas no están.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien tarjeta de color plano; después, una imagen pop recortada. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** Índice de la pieza, como en una revista.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "En este *número*", "puntos": ["La idea", "El error", "La salida"], "piel": "motion-tipografia-retro-editorial"}
   ```
2. **Capítulo.** Separador con número grande y su barra de avance.
   ```json
   {"pieza": "capitulo", "dur": 54, "numero": 1, "de": 3, "titulo": "El *principio*", "etiqueta": "Parte", "piel": "motion-tipografia-retro-editorial"}
   ```
3. **Dato.** La cifra dorada sobre las mismas líneas.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 48, "sufijo": "", "texto": "páginas en *una* tarde", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "motion-tipografia-retro-editorial"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "motion-tipografia-retro-editorial", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua motion-tipografia-retro-editorial
python3 scripts/kit/bloques.py --combina motion-tipografia-retro-editorial
```

- **Pega directo con**: `montaje-palabra-centrada-viaje`, `ai-lab-school`, `subtitulado-luminoso`, `recomendacion-dia-n-cartel`, `subtitulo-repartido-en-pantalla`.
- **Con puente**: `siluetas-tipografia-experimental`, `transicion-rectangulos-revelado`, `cabeza-parlante-texto-lateral-tv`.
- **Evita juntarla con**: `montaje-collage-papel`, `tinta-particulas-tipografia`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
