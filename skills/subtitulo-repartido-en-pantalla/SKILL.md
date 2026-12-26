---
name: subtitulo-repartido-en-pantalla
description: "Úsala para subtitular por código un video con el texto repartido en distintas partes de la pantalla: cada frase de la voz se arma palabra por palabra como un bloque apretado de palabras de tamaños mezclados, compuesto a mano o en automático, y cae en el hueco que deja la toma (cielo, piedra, sombra); desde palabras.json, en 16:9, 9:16 o 1:1. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtítulo repartido en pantalla

Capa de subtítulo medida en el gancho de dos reels de Instagram
([DdNV-5dRAqI](https://www.instagram.com/reel/DdNV-5dRAqI/) y [Df_HqhsOl46](https://www.instagram.com/reel/Df_HqhsOl46/))
y llevada a todo el video: en vez de una franja fija abajo, **cada frase es un bloque compuesto, con palabras de tamaños
distintos que casi se tocan, y cae en la parte vacía de la toma**. Plugin `sr_subtitulo_repartido` (gráfico `sr_subtitulo`)
sobre el motor `proedit`. Solo visual: la voz y la música van aparte.

El ejemplo es **«La pared»** (23.6 s): dos personas escalan, y el texto cuenta que desde el suelo todo se ve más alto.

Si además quieres que una palabra cambie de tipografía muchas veces, carga `subtitulo-palabra-cambia-tipografia`
(mismo gráfico, con `cicla`). Para el montaje completo de viaje con una sola palabra al centro, `montaje-palabra-centrada-viaje`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/subtitulo_repartido`. Son 24 cortes de Mixkit con licencia «Free» (sirven para las dos piezas de la carpeta); se pueden usar dentro de un video pero no redistribuir sueltos, por eso no vienen en el paquete. Tarda unos minutos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/subtitulo_repartido`. Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia la lista `planos` (clip, frase, encuadre) y los `acomodos`. No cambies letra, tracking, sombra ni etalonaje: son lo que hace que se parezca.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «el acomodo N no dice lo mismo que la voz» | Cambiaste una frase en un lugar y no en el otro | `acomodos` y `palabras.json` llevan las mismas palabras en el mismo orden; el mensaje enseña las dos |
| «aviso sr_subtitulo: la frase N se sale del área segura» | El bloque quedó muy a la orilla para ese formato | Mueve su `en`, o baja los tamaños de esa frase |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| En vertical el texto tapa a la persona | Usaste el acomodo del horizontal | Cada formato lleva sus `acomodos` y su encuadre: compón el 9:16 aparte |

## Las reglas (medidas en los reels)
- **El hueco manda.** Primero la toma, luego el texto: cielo, piedra lisa, sombra, polvo. El bloque ocupa del 4 al 14 % del cuadro, nunca tapa cara ni manos, y dos frases seguidas no caen en el mismo sitio.
- **Entrada en seco.** Cada palabra aparece entera en el cuadro en que se dice (unas 3 por segundo). Sin fundidos ni rebotes. El bloque se va de golpe con la frase siguiente.
- **Tres tamaños.** Alto de x base 0.056 del lado corto. Las de función («de», «la», «un») a 0.5; las normales de 0.7 a 1.1; **una** fuerte por idea, de 1.3 a 1.75 (0.073 a 0.098; en los reels llega a 0.083).
- **Casi se tocan.** Cada renglón sube hasta quedar a 5 milésimas de la tinta del de arriba, no de su caja. Eso es lo que separa un bloque compuesto de un texto centrado con interlineado.
- **Pero se lee.** Entre dos palabras chicas del mismo renglón hay al menos 0.26 del tamaño de letra: «ya no», no «yano».
- Minúsculas, sin puntuación, Inter 800, tracking −0.07.
- **Blanco** con sombra muy suave (σ 0.011, opacidad 0.18) sobre fondo medio u oscuro; **negro #0b0d0c sin sombra** sobre cielo o suelo claro. Nunca contorno, caja ni color.
- Se dibuja después del etalonaje (`"over_finish": true`): blanco o negro puros.
- **El corte cae en la primera palabra** de una frase. Planos de 1 a 3.8 s; los más cortos van en la enumeración.

## El ejemplo, plano por plano
| Segundo | Toma | Frase | Qué enseña |
|---|---|---|---|
| 0.00 | La pared entera, dos personas diminutas | todo se ve más alto / desde abajo | Dos bloques a la vez (`queda`): uno junto a quien sube, otro junto a quien mira |
| 2.75 | Perfil que mira hacia arriba | desde el suelo | Bloque corto en la sombra de la roca, del lado hacia donde mira |
| 4.25 | Sube contra el cielo | la pared no te cabe en los ojos | Tres renglones encajados; en 9:16 la cámara lo acompaña |
| 6.67 | Llega al borde | pero nadie sube una pared | Cielo limpio: el mejor hueco que hay |
| 8.58 · 9.83 · 10.83 | Mano, pie, otra mano | subes una mano / luego un pie / luego la otra mano | Tres planos cortos, un golpe por plano |
| 12.33 | Cuelga de la cuerda | y cuando volteas · ya no ves a qué le tenías miedo | Pausa dentro de la frase; en 9:16 entra otra toma |
| 16.08 · 17.75 | Los dos en la pared; baja con la cuerda | tampoco subiste solo / alguien tenía la cuerda | El giro de la historia, sin subrayarlo |
| 19.58 | Dos mochilas al atardecer | y entre dos | Negro sin sombra sobre cielo claro |
| 21.00 | Se van caminando | la pared mide la mitad | El remate se queda un segundo más |

## Componer una frase (`acomodos`)
Una composición por frase, escrita en una línea:

```json
{"t": "la*.6 pared*1.75 |-.05 no*.62 te*.45 cabe*1.1 |.10 en*.5 los*.5 ojos*1.35", "en": [0.065, 0.50]}
```

| En `t` | Qué hace |
|---|---|
| `pared*1.75` | Tamaño de esa palabra (1 = base) |
| espacio | Sigue en el mismo renglón |
| `>` | Escalón: arranca donde terminó la anterior y baja lo justo |
| `\|.10` | Renglón nuevo, corrido 0.10 lados cortos del inicio del bloque (`\|` solo = 0; negativo = hacia la izquierda) |
| `^la*.42` | Superíndice: sube a ras de la palabra de junto |

| Clave de la frase | Qué hace |
|---|---|
| `en` | Esquina del bloque `[x, y]` en fracción del cuadro. O `zona` `[ax, ay]` dentro del área segura (0 = al inicio, 1 = al final) |
| `color` | `"#0b0d0c"` si cae sobre claro (la sombra se quita sola) |
| `colores` | `[[0, "#0b0d0c"], [30, "#ffffff"]]`: cambia de color en ese cuadro de la frase. Para una frase que cruza un corte de claro a oscuro |
| `queda` | Frases de más que se queda en pantalla (1 = convive con la siguiente) |
| `hasta` | Cuadro del video en que se quita, si no quieres que sea con la frase siguiente |
| `xh` | Alto de x base solo para esa frase |

El gráfico va en `"gfx"` de la raíz, porque cruza los cortes:

```json
{"type": "sr_subtitulo", "over_finish": true, "start": 0, "dur": 566, "palabras": "palabras.json",
 "xh": 0.056, "font": "sans_xb", "tracking": -0.07, "color": "#ffffff", "shadow": [0.011, 0.18], "cola": 96,
 "acomodos": [{"t": "todo*1.1 > se*.55 ve*.95 |.31 más*.62 > alto*1.6", "en": [0.07, 0.13], "queda": 1}]}
```

`palabras.json` es la transcripción por palabra, en segundos: `[{"w": "todo", "s": 0.0, "e": 0.36}, …]` (también acepta la salida de faster-whisper, o `"words": [[cuadro, "palabra"], …]`). Para afinar el encaje: `aire` (hueco entre renglones, 0.005), `espacio` (entre palabras, 0.26 del tamaño de letra), `paso_min` (lo menos que baja un renglón, 0.8 de su alto de x).

## Automático, para videos largos
Sin `acomodos`, el plugin decide: corta la voz en frases, elige la fuerte (la de contenido más larga) y rota las zonas. Es correcto pero no mira la toma: úsalo para un clip de varios minutos y compón a mano al menos el gancho y el cierre.

| Clave | Qué hace |
|---|---|
| `modo` | `"cascada"` (casi una palabra por renglón, en escalera), `"renglones"` (3–4 por renglón), `"alternar"` o una lista por frase |
| `ancho`, `max_palabras`, `pausa` | Ancho máximo en lados cortos (0.88), tope de palabras por frase (8), pausa que corta frase (0.4 s) |
| `zonas`, `area` | Dónde cae cada frase, en ciclo; y área segura propia, por ejemplo la mitad donde no está la persona |
| `color: "auto"` | Mide el fondo al empezar la frase: negro sobre claro, blanco sobre lo demás |
| `fuertes`, `color_fuerte`, `fuerte_auto` | Palabras fuertes a mano, su color, y si se elige sola |
| `cola`, `max_cola` | Cuadros que dura la última frase (18) y tope tras la última palabra |

Por palabra, dentro de `palabras.json`: `"rol": "fuerte"|"normal"|"chica"`, `"s"`, `"color"`, `"font"`, `"fin": true`, `"nueva": true`, `"zona"` y `"modo"`.

## El etalonaje (`pv_pelicula`)
Es la mitad del estilo: sombras verde-cian, medios dorados, altas crema que no llegan a blanco. Va por plano, en `post`.

| Clave | Valor del ejemplo | Para qué |
|---|---|---|
| `shadows`, `mids`, `highs` | un trío por familia de luz (`PIEDRA`, `CIELO`, `SOMBRA`…) | El color de cada zona |
| `tono` | 0.15–0.35 | Junta los colores sueltos de cada toma: hace que clips de días distintos parezcan un rodaje |
| `sat` | 0.67–1.1 | Baja si el plano grita (cielos) |
| `azules` | 0.72 en cielos | Lleva el azul a verde-cian sin tocar la piel |
| `verdes` | 0 | Lo mismo con pasto y árboles |
| `gamma`, `soft`, `grain` | 1.08, 0.6 (0.35 en 9:16), 0.005 | Luz media, nitidez de película y grano que apenas se nota |
| `tapa` | trayectos `M_PIE`, `M_BORDE`… | Difumina un logotipo siguiéndolo: `[{"camino": [[cuadro, u, v], …], "tam": [ancho, alto]}]`, en fracción del clip |

## Receta para tu video
1. Escribe el guion en frases de 2 a 8 palabras. Léelo en voz alta: si una frase no se dice de un aliento, son dos.
2. Consigue la voz y su `palabras.json` (skill `voz-a-palabras-json`). Sin voz, `voz()` de `build_edl.py` reparte el tiempo por sílabas a 5.6 por segundo.
3. Elige **un solo mundo visual**: el mismo lugar, la misma gente, la misma luz. Cada toma necesita aire: si no hay un 30 % liso donde escribir, no sirve.
4. Cuelga cada frase de su plano (`dice`). El corte sale solo en la primera palabra.
5. Mira el último cuadro de cada plano y escribe el `acomodo`: qué palabra pesa, por dónde baja, en qué hueco cae.
6. Repite el encuadre (`h`, `v`) y los acomodos para el otro formato. Hoja de cuadros de los dos; luego el render.

## Formatos: 16:9 y 9:16 (y 1:1)

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-repartido-en-pantalla.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

`python3 build_edl.py` genera los tres; `--formato 16:9`, `9:16` o `1:1`, uno solo. Las medidas van en fracción del **lado corto**: el texto mide lo mismo en px en cualquier formato.

| | 16:9 | 9:16 | 1:1 |
|---|---|---|---|
| Área segura (x0, y0, x1, y1) | 0.055, 0.08, 0.945, 0.88 | 0.07, 0.13, 0.93, 0.76 (libra la interfaz de Reels, TikTok y Shorts) | 0.06, 0.07, 0.93, 0.82 |
| Dónde cae el bloque | Al lado de la persona | Arriba o abajo de la persona | Como en vertical |
| Encuadre | La toma completa | La columna donde está la persona; `[desde, hasta]` la sigue. Si no cabe, otra toma (`vertical`) | La mitad más viva |

## Versión AI Lab School
`"font": "Montserrat-ExtraBold.ttf"`, `"tracking": -0.05`, `"xh": 0.050` (Montserrat es más ancha) y, si acaso, las fuertes en naranja con `"color_fuerte": "#ff7a1a"`. Ejemplos: `edl_ailab_169.json` y `edl_ailab_916.json`.

## Errores ya vistos
- **Bloque donde no hay hueco**: sobre hojas, piedras chicas o público no se lee, y la salida no es más sombra, es otra toma.
- **Todas las palabras grandes**: si nada es chico, nada pesa. Las de función a la mitad, siempre.
- **Interlineado parejo**: se ve de plantilla. Deja que `aire` encaje la tinta.
- **Dos fuertes seguidas**: se pelean. Si la frase tiene dos partes, una en cada una.
- **Mismo sitio en frases seguidas**: el ojo cree que el texto no cambió.
- **Toma vieja, borrosa o de otra década**: el estilo es de cámara actual; el material manda más que el efecto.
- **Sombra arriba de 0.3 o contorno**: deja de parecer película.

## Qué cambió en esta versión
- Ejemplo nuevo filmado, «La pared», con 24 cortes de cámara actual (de 1080 a 4K); antes eran cinco planos de archivo a 720.
- Composición a mano (`acomodos`) con encaje por tinta, dos bloques a la vez, cambio de color a media frase y espacio mínimo entre palabras chicas. Los modos automáticos siguen igual.
- Etalonaje con `tono`, `azules`, `verdes` y `tapa`.
- 9:16 con su propio encuadre, sus acomodos y, en un plano, su propia toma.

**Lo que aún la separa del reel**: los reels alternan planos de tripié, quietos del todo, y aquí casi todo es cámara en mano; su imagen es un poco más clara y saturada; y su letra es una Helvetica, aquí Inter.

## Qué hay
- `scripts/kit/proedit.py` (motor EDL → MP4), `scripts/kit/fx/sr_subtitulo_repartido.py` (este subtítulo) y `scripts/kit/fx/pv_palabra_viaje.py` (dibuja las palabras y trae `pv_pelicula`); fuentes en `scripts/kit/fonts/`.
- `scripts/examples/subtitulo_repartido/`: `build_edl.py` (guion, encuadres y acomodos de las dos piezas), `material.json`, `palabras.json`, `edl_169.json`, `edl_916.json`, `edl_11.json`, `esperado.json` y `CREDITS.md`. Los `edl_ciclo_*` y `edl_ailab_*` son de la skill hermana.
- `references/subtitulo-repartido.md` (medidas) y `references/EDL.md` (formato del motor).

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
