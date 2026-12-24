---
name: subtitulo-repartido-en-pantalla
description: "Úsala para subtitular por código un video con el texto repartido en distintas partes de la pantalla: cada frase de la voz se arma palabra por palabra como bloque apretado de palabras de tamaños mezclados, en cascada o en renglones, y cada frase cae en otra zona; desde palabras.json, en 16:9, 9:16 o 1:1. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtítulo repartido en pantalla

Capa de subtítulo medida en el gancho de dos reels de Instagram
([DdNV-5dRAqI](https://www.instagram.com/reel/DdNV-5dRAqI/) y [Df_HqhsOl46](https://www.instagram.com/reel/Df_HqhsOl46/))
y generalizada a todo el video: en vez de una franja fija abajo, **cada frase se acomoda como un bloque de palabras
de tamaños distintos y aparece en otra parte del cuadro**. Plugin `sr_subtitulo_repartido` (gráfico `sr_subtitulo`)
sobre el motor `proedit`. Solo visual: la voz y la música van aparte.

Si además quieres que una palabra cambie de tipografía muchas veces, carga `subtitulo-palabra-cambia-tipografia`
(mismo gráfico, con `cicla`). Para el montaje completo de viaje con una sola palabra al centro, `montaje-palabra-centrada-viaje`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/subtitulo_repartido`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay
- `scripts/kit/proedit.py` (motor EDL → MP4), `scripts/kit/fx/sr_subtitulo_repartido.py` (este subtítulo) y
  `scripts/kit/fx/pv_palabra_viaje.py` (dibuja las palabras y trae el etalonaje `pv_pelicula`); fuentes en `scripts/kit/fonts/`.
- `scripts/examples/subtitulo_repartido/`: `build_edl.py`, `palabras.json`, `src/` (5 planos de dominio público) y los EDL
  `edl_169.json`, `edl_916.json`, `edl_11.json` (más `edl_ciclo_*` y `edl_ailab_*`).
- `references/subtitulo-repartido.md` (medidas), `references/EDL.md` (formato del motor).

En el repo: `kit/`, `examples/subtitulo_repartido/` y `references/DdNV-5dRAqI/subtitulo-repartido.md`.

## Reglas medidas
- **Entrada en seco**: cada palabra aparece entera en el cuadro en que se dice (≈ 3 por segundo). Sin fundidos, sin
  rebotes. El bloque se va de golpe cuando empieza la frase siguiente.
- **Tres tamaños por rol** (alto de x, fracción del lado corto): función («de», «la», «un») 0.017–0.032; normal
  0.037–0.055; fuerte 0.065–0.083. Una sola fuerte por frase.
- **Cascada**: casi una palabra por renglón; cada una arranca donde terminó la anterior y baja ~0.8 de su alto de x; al
  tocar el borde regresa hacia la izquierda. Las palabras de función se pegan a la anterior como superíndice.
- **Renglones**: 3–4 palabras pegadas por renglón, sangría distinta en cada uno, renglones que casi se tocan.
- Minúsculas y sin puntuación (las siglas como IA se quedan en mayúsculas). Tracking −0.065.
- Blanco #ffffff con sombra suave (σ 0.011 del lado corto, opacidad 0.25) sobre fondo oscuro o medio; **negro #0b0d0c
  sin sombra** sobre cielo o fondo claro. Nunca contorno ni caja.
- Se dibuja después del etalonaje (`"over_finish": true`): blanco o negro puros.

## Formatos: 16:9, 9:16 y 1:1

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
El mismo gráfico sirve en los tres; solo cambia `"w"`/`"h"` (o `"formato": "16:9"` / `"9:16"` / `"1:1"` / `"4:5"`).
Todas las medidas van en fracción del **lado corto**, así que el texto mide lo mismo en px en cualquier formato.
| | 16:9 (1920×1080) | 9:16 (1080×1920) | 1:1 |
|---|---|---|---|
| Área segura del bloque (x0, y0, x1, y1) | 0.055, 0.08, 0.945, 0.88 | 0.07, 0.13, 0.93, 0.76 (libra la interfaz de Reels/TikTok/Shorts) | 0.06, 0.07, 0.93, 0.82 |
| Ancho máximo del bloque | 0.88 del alto (≈ mitad del cuadro) | todo el ancho seguro | 0.87 del lado |
| Dónde cae cada frase | izquierda, derecha, abajo-izquierda, arriba-derecha, centro | arriba, abajo, medio, arriba-derecha, abajo-izquierda | igual que vertical |
En 16:9 el bloque ocupa media pantalla y deja libre el otro lado para el sujeto: elige `zonas` del lado contrario a
donde está la persona. En 9:16 el bloque ocupa el ancho y lo que cambia de frase a frase es la altura.
Genera cualquiera con `python3 build_edl.py` (los tres) o `python3 build_edl.py --w 1080 --h 1350 --nombre edl_45.json`.

## EDL
Gráfico global (en `"gfx"` de la raíz, cruza los cortes):
```json
{"type": "sr_subtitulo", "over_finish": true, "start": 0, "dur": 270,
 "palabras": "palabras.json", "modo": "alternar", "xh": 0.056,
 "font": "sans_xb", "tracking": -0.065, "color": "auto", "shadow": [0.011, 0.25]}
```
| Clave | Qué hace |
|---|---|
| `palabras` | Ruta a la transcripción por palabra: `[{"w": "Nadie", "s": 0.08, "e": 0.42}, ...]` (segundos) o la salida de faster-whisper. Alternativa: `"words": [[cuadro, "palabra"], ...]`. |
| `modo` | `"cascada"`, `"renglones"`, `"alternar"` (una frase y una) o una lista por frase. |
| `xh` | Alto de x base (0.056). Sube a 0.062 si el video se verá en teléfono y las frases son cortas. |
| `ancho` | Ancho máximo del bloque en lados cortos (0.88). |
| `max_palabras`, `pausa` | Tope de palabras por frase (8) y pausa de voz que corta frase (0.4 s). |
| `zonas` | Lista `[[ax, ay], ...]` dentro del área segura: 0 = pegado al inicio, 1 = al final. Una por frase, en ciclo. |
| `area` | Área segura propia `[x0, y0, x1, y1]` (por ejemplo, para dejar libre la mitad donde está la persona). |
| `color` | `"#ffffff"`, `"#0b0d0c"` o `"auto"` (mide el fondo bajo el bloque y decide por frase). |
| `fuertes`, `color_fuerte`, `fuerte_auto` | Palabras fuertes a mano, su color, y si se elige sola la más larga (true). |
| `cola`, `max_cola` | Cuadros que dura la última frase (18) y tope tras la última palabra de cualquier frase. |
Por palabra (dentro de `palabras.json`): `"rol": "fuerte"|"normal"|"chica"`, `"s"` (tamaño relativo), `"color"`, `"font"`,
`"fin": true` (cierra frase), `"nueva": true` (abre frase), `"zona": [ax, ay]` y `"modo"` (en la primera de la frase).
Tipografías: `sans`, `sans_xb`, `sans_bk`, `serif`, `slab`, `mono`, `pixel`, `display`, `italic` o cualquier `.ttf` de `kit/fonts/`.

## Receta
1. Voz grabada → transcripción con tiempos por palabra (faster-whisper o ElevenLabs) → `palabras.json`.
2. Planos de fondo: cortes en el cuadro donde empieza una frase (cada 2–5 s). Evita fondos con mucho detalle fino
   justo donde cae el bloque.
3. Elige formato y `modo`. Mira dónde está el sujeto en cada plano y pon `zonas` o `"zona"` por frase del lado libre.
4. Marca a mano la palabra fuerte de las frases importantes (`"rol": "fuerte"`); deja el resto en automático.
5. Prueba: `python3 scripts/kit/proedit.py edl.json --still 44 prueba.png` en varios cuadros; render:
   `python3 scripts/kit/proedit.py edl.json salida.mp4`.

## QA
- Ninguna palabra toca el borde ni sale del área segura; en 9:16 nada en el 13 % de arriba ni en el 24 % de abajo.
- Cada palabra entra en el cuadro en que se dice (compara con `palabras.json`); ninguna frase se queda sin terminar
  porque la siguiente la borró antes.
- El bloque no tapa la cara ni el objeto del plano; dos frases seguidas no caen en la misma zona.
- Se lee en teléfono: la palabra más chica no baja de 0.017 del lado corto.

## Versión AI Lab School
`"font": "Montserrat-ExtraBold.ttf"`, `"tracking": -0.04`, blanco y la palabra fuerte en naranja
(`"color_fuerte": "#ff7a1a"`). Cierre: última frase «comenta IA y síguenos». Ejemplos: `edl_ailab_169.json`, `edl_ailab_916.json`.

## Errores ya vistos
- Frases de más de 8 palabras: el bloque crece más que el área segura y se encoge entero; corta la frase.
- Dos palabras fuertes en la misma frase se pelean: deja una.
- `color: "auto"` decide con el primer cuadro de la frase; si el plano cambia de claro a oscuro a media frase, fija el color.
- Sombra más fuerte que 0.35 o contorno: deja de parecer el estilo y se ve de plantilla.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una toma con aire libre donde quepa el texto; después, una pieza quieta: el texto repartido cansa después de 8 s. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Cuando la voz dice un número, sácalo del subtítulo y dale su propia pantalla.
   ```json
   {"pieza": "dato", "dur": 54, "valor": 12, "sufijo": "", "texto": "intentos antes del *bueno*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "subtitulo-repartido-en-pantalla"}
   ```
2. **Cita.** Remata la idea que el subtítulo fue armando palabra por palabra.
   ```json
   {"pieza": "cita", "dur": 92, "texto": "Nadie empieza sabiendo. Se empieza *preguntando*.", "autor": "Tu nombre", "cargo": "", "piel": "subtitulo-repartido-en-pantalla"}
   ```
3. **Cierre.** Cierre con el mismo bloque apretado del subtítulo.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Guárdalo para *mañana*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "subtitulo-repartido-en-pantalla"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "subtitulo-repartido-en-pantalla", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua subtitulo-repartido-en-pantalla
python3 scripts/kit/bloques.py --combina subtitulo-repartido-en-pantalla
```

- **Pega directo con**: `montaje-tarjetas-apiladas`, `montaje-cabeza-parlante-cortes`, `cinematographic-text`, `montaje-documental-archivo-tipografico`, `portal-iris-zoom`.
- **Con puente**: `montaje-biografia-texto-grande`, `siluetas-tipografia-experimental`, `comparativa-boceto-final`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
