---
name: motion-tipografia-retro-editorial
description: "Úsala para editar por código un video de motion typography retro editorial: tarjetas de color pintado o negro rayado, letra grande con tinta irregular que entra palabra por palabra, objetos recortados que suben y cambian, fotos impresas con sombra desfasada, media pantalla con rayos, panel diagonal, tachón, óvalo y corchetes; en 16:9 o 9:16 (también 4:3). Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Motion tipografía retro editorial

Una revista de los setenta que se mueve: una idea por tarjeta, letra impresa que entra en seco y un objeto recortado que manda en el cuadro. Sirve para explicar un proceso, contar un producto o desmentir una creencia.

Referencia medida: reel de Instagram `Dgkd_jJS0pW` (46.5 s, 4:3, 30 fps). Solo lo visual. Mediciones en `references/analisis.md`, una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete (Wikimedia Commons, ver `CREDITS.md`); no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/retro_editorial`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu contenido**: copia `build_edl.py` y cambia textos, cuadros y fotos. Los tamaños y colores son la receta.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se ve vacío o flojo | Letra chica y tarjetas sin objeto | La palabra clave mide de .15 a .36 del alto (16:9); dos de cada tres tarjetas llevan foto, recorte o panel |
| «Falta el archivo de material…» | El EDL nombra una foto que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/re/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| El recorte trae pedazos del fondo | Mate con errores | `mate_foto.py foto.jpg mate.png --objeto x0,y0,x1,y1 --mas "x,y x,y" --menos "x,y x,y" --ver revision.jpg` |
| Una palabra sale más chica de lo que pediste | No cabía entre los márgenes y se redujo sola | Usa una palabra más corta o pártela en dos líneas |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las tarjetas del ejemplo (18.7 s, 11 tarjetas)

| Cuadros | Tarjeta | Piezas |
|---|---|---|
| 0–47 | Gancho azul pintado | `cutout` con estrella que gira + frase en tres golpes; el cuadro 0 ya funciona de portada |
| 48–89 | Negro, esquinas opuestas | palabra gigante y `tacha` |
| 90–141 | Blanco, dos pares | `block` + `link` + rojo en cursiva |
| 142–191 | Rojo | `pop_image` que sube y cambia de foto cada 9 cuadros |
| 192–239 | Media pantalla | `toma` con orilla diagonal + `panel` con rayos; las palabras se apilan |
| 240–305 | Negro, proceso | `circle` que gira y se tuesta; la palabra cambia con el tono (`hasta`) |
| 306–351 | Crema | entra con `re_iris`; taza recortada desde arriba, línea y óvalo |
| 352–407 | Panel diagonal | `cutout` con cuatro variantes y su nombre detrás |
| 408–453 | Marco de puntos | `dots_image`: seis fotos, una cada 7 cuadros |
| 454–505 | Negro, remate | línea con `brackets` |
| 506–559 | Cierre | palabra enorme detrás del objeto y tu marca |

## Reglas

1. **Corte seco siempre.** Cada palabra aparece entera en un cuadro y en su lugar final; nada de fundidos ni rebotes en el texto.
2. **Una tarjeta, una idea**: de 1.4 a 2.2 s. Una palabra cada 3–9 cuadros, al ritmo de la voz.
3. **Dos tamaños por tarjeta**: arranque blanco de .08 a .13 y clave dorada de .15 a .36 (fracción del alto en 16:9; en vertical, la mitad).
4. **Todo se mueve un poco**: la tarjeta crece 7 % de principio a fin, los recortes crecen un poco más que el fondo y se balancean cada 4–6 cuadros.
5. **Color**: negro rayado una de cada dos tarjetas; las demás, azul, rojo, crema, blanco, verde o ámbar. Nunca dos seguidas del mismo color.
6. **Dorado `#f2cc52` para la clave; rojo `#cf1f20` en cursiva** solo sobre blanco, crema o negro.
7. **Una sola marca por tarjeta**: óvalo, corchetes, tachón o línea. Destellos, dos como máximo.
8. La foto ilustra la palabra que se lee en ese momento; si no la ilustra, no va.

## Piezas de `re_card`

| Pieza (`type`) | Qué hace | Claves |
|---|---|---|
| `block` | texto palabra por palabra | `x`, `y`, `align` l/r/c, `size`, `gap`, `color`, `lines` → `[[texto, cuadro, {color, italic}]]`; por línea: `size`, `italic`, `oval`, `brackets` |
| `cutout` | objeto recortado con orilla de papel | `src` + `mate`, o `srcs` [[foto, mate]] con `cambia` y `cambia_desde`; `size`, `sube`, `wob`, `giro`, `crece`, `edge`, `sombra`, `star` |
| `toma` | media pantalla de foto o video | `src` o `srcs` + `every`, `x0..y1`, `diag` o `diag_y` con `lado` (d, i, a, r), `zoom`, `pan`, `foco`, `filo` |
| `panel` | color en parte del cuadro | `x0..y1`, `diag`, `lado`, `color`, `modo` (`rayos`, `rayado`, `liso`), `filo` |
| `pop_image` | foto impresa con sombra de color desfasada | `srcs`, `every`, `swap_from`, `w`, `h`, `rz`, `rise`, `shadow`, `impresa`, `look` |
| `circle` | recorte circular | `srcs`, `every`, `r`, `spin`, `gira`, `ring` |
| `dots_image` | foto con marco de puntos | `srcs`, `every`, `x0..y1`, `color`, `dot`, `b` |
| `tacha` · `link` · `oval` · `brackets` | marcas a mano | `x0`, `y0`, `x1`, `y1`, `dur`, `w`, `color` |
| `sparkle` · `sticker` · `icons` · `pop_tile` · `parens` · `disc` · `brand` | adornos y cierre | ver `references/escenas.md` |

Toda pieza lleva `at` (cuadro en que entra) y acepta `hasta` (cuadro en que se quita). En el plano: `bg`, `tex` (`vhs`, `paint`, `paper`, `none`), `guides`, `push`, `tinta` (0–1), `face` (`Sora`, `Fredoka`, `Montserrat-ExtraBold`). Transición: `"tin": {"type": "re_iris", "frames": 6, "color": "#c9191a", "x": .77, "y": .52, "r": .26}`.

```json
{"scene": "re_card", "dur": 48, "bg": "#0a35c4", "tex": "paint", "ajusta": false, "clean": true, "look": "none", "items": [
  {"type": "cutout", "at": 0, "src": "src/racimo.jpg", "mate": "src/racimo_mate.png", "x": 0.745, "y": 0.5, "size": 0.74, "every": 5, "crece": 0.05, "star": {"r": 0.5, "color": "#f2cc52", "gira": 0.05}},
  {"type": "block", "x": 0.05, "y": 0.54, "align": "l", "size": 0.175, "color": "#f2cc52", "lines": [[["FRUTA", 18]]]}]}
```

## Receta con tu tema
1. Escribe la historia en 9 a 12 tarjetas: gancho, lo que no es, cómo empieza, dos o tres pasos, resultado, pregunta y remate.
2. A cada tarjeta dale una palabra clave (de 4 a 8 letras) y un objeto que la ilustre.
3. Recorta los objetos: `python3 scripts/kit/mate_foto.py taza.jpg src/taza_mate.png --objeto 300,120,1500,1180 --ver revision.jpg`.
4. Saca los cuadros de cada palabra de la voz (cuadro = segundo × 30 − inicio de la tarjeta).
5. Cambia `build_edl.py`; cada `h(a, b)` es horizontal y vertical. Revisa el último cuadro de cada tarjeta: ahí el empuje es máximo.
6. Renderiza una vez: `python3 scripts/kit/proedit.py edl_169.json salida.mp4`.

**Antes de entregar**: ningún texto toca la orilla en el último cuadro; el tachón, el óvalo y los corchetes dejan leer la palabra; el nombre de la variante coincide con el objeto; crédito a cada foto.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos): `edl_169.json` y `edl_916.json`, más `edl_ailab_169.json` y `edl_ailab_916.json`.

- Lo que en horizontal va lado a lado, en vertical se apila: foto arriba y panel abajo, objeto al centro y texto encima.
- La letra vertical mide cerca de la mitad en fracción del alto (el lado que limita es el ancho) y todo queda entre 13 % y 78 % del alto.
- Con `"ajusta": false` las medidas se toman tal cual y ningún renglón pasa del 95.5 % del ancho. Sin esa clave, una tarjeta pensada en 4:3 se adapta sola a 16:9, 1:1 o 9:16.

## Versión con tu marca
`edl_ailab_*.json` cambia el dorado y el rojo por naranja, los fondos por negro, blanco y naranja, y la letra por Montserrat. Para la tuya, cambia las diez líneas de color al inicio de `montar()` en `build_edl.py`.

## Qué cambió en esta versión
- Ejemplo nuevo con fotos a color y objetos recortados, en lugar de pinturas y grabados; la letra clave creció de .07–.12 a .15–.36 del alto.
- Letra Sora con tinta irregular (orilla ondulada y motas), más cercana a la de la referencia que Fredoka lisa.
- Piezas nuevas que antes faltaban del reel: media pantalla con rayos, panel diagonal con variantes, iris de color y tachón. `cutout` acepta cualquier foto con su mate.
- Fondos pintados con acuarela, manchas y rayones; fotos con textura de impresión.

**Nivel de paridad**: comparada a ojo, tarjeta contra tarjeta, con el reel. Lo que sigue por debajo: la referencia mezcla video real en sus medias pantallas y aquí el ejemplo usa fotos con movimiento (la pieza `toma` sí acepta video); sus ilustraciones a mano y su cartel de producto armado por piezas no están.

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
