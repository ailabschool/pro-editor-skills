---
name: montaje-documental-archivo-tipografico
description: "Úsala para editar por código un mini-documental que mezcla foto y película de archivo con macros modernos: virado por plano (oro, rojo, menta, sepia, crema), una palabra por golpe de voz en tipografías mezcladas, palabra gigante detrás de la persona recortada, foto fija separada en capas, número que se completa y frase cursiva sobre crema; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy; MediaPipe solo para recortar material nuevo) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «documental de archivo tipográfico»

Una historia contada con archivo y una palabra por golpe de voz. Arranca con macros modernos en oro, suelta la palabra gigante detrás de la persona sobre rojo y luego va plano por plano, cada uno con su color.

Referencias medidas: Instagram `DfhzVs8q9NH` (73.7 s) y `DgLsl-oOTR_` (92.9 s), 16:9 a 29.97 fps. Mediciones en `references/analisis.md`, una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`. Solo cubre lo visual; la voz y el sonido van con otra skill.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-documental-archivo-tipografico.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). `pip install mediapipe` solo hace falta para recortar a personas de tu propio material. Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete (NASA y archivo Prelinger, dominio público, ver `CREDITS.md`); no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/archivo_tipografico`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu contenido**: copia `build_edl.py` y cambia fotos, textos y cuadros. Los tamaños, colores y duraciones son la receta: moverlos es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se ve viejo y borroso, sin fuerza | Archivo de 480 px o copia de copia | Busca la foto original (ver «De dónde sacar archivo nítido»): 1500 px o más de lado |
| «Falta el archivo de material…» | El EDL nombra una foto o clip que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| Halo gris o pedazos del cuarto alrededor de la persona | Mate con errores | Corrígelo con trazos: `mate_foto.py … --mas "x,y x,y" --menos "x,y x,y" --ver revision.jpg` |
| No se lee la palabra gigante | La persona tapa más de dos letras | Sube la palabra o recorre a la persona: deben quedar visibles al menos 6 de cada 10 letras |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Cómo se arma (21 s, 24 planos)

| Cuadros | Bloque | Qué hace |
|---|---|---|
| 0–62 | Cinco macros modernos en oro, 9–16 cuadros cada uno | «Computadora · no era · una máquina», letra chica al centro |
| 63–142 | Persona recortada sobre rojo | Entra chica desde abajo; en el cuadro 20 hay golpe de acercamiento y la palabra gigante aparece detrás |
| 146–303 | Foto en capas y película de archivo, 14–26 cuadros por plano | Una palabra por golpe; manos en las teclas, tubos de presión, técnicos a color, despegue y vuelo |
| 307–366 | Número que se completa | Dato con su unidad debajo: «35 · mujeres · en una sola · oficina» |
| 367–440 | Foto de grupo con palabra detrás de las cabezas | Frase de tres niveles: chica, cursiva, gigante roja |
| 441–516 | Operadoras filmadas en 1956 y servidores de hoy | La vuelta de la historia; el último plano se tiñe de rojo |
| 519–580 | Recorte sobre crema con frase cursiva | Respiro y conclusión |
| 581–630 | Vuelta al presente | Remate chico: «El criterio · sigue siendo · tuyo.» |

## Reglas

1. **30 fps y planos de 15 a 27 cuadros**; el gancho, de 9 a 16. Solo se sostienen (60–80 cuadros) la palabra gigante, el número, el grupo y la frase sobre crema.
2. **Un virado por plano**, hecho sobre la luminosidad (el negro también se tiñe). No repitas virado en planos seguidos, salvo la rampa b/n → rojo.
3. **Nada llega a blanco puro**: el blanco es crema `#fbece0` y el negro `#1b1718`.
4. **Una palabra por golpe de voz**, 9 cuadros de mediana. La palabra cruza los cortes; no cambia con el plano.
5. **Letra por función**: conector = `sans` .05; énfasis = `sans_cursiva` .072; nombre, lugar u objeto = `romana` .108–.125; clave = `roja` .072; remate = `romana` .15. Es la medida del reel (la palabra normal ocupa 7 a 8 % del alto) y deja ver la toma. Grandes, solo dos veces: `persona` y `computadoras`.
   El artículo chico va **arriba** de la palabra, con aire: `dos()` calcula la distancia para que nunca toque el acento.
6. **Palabra gigante detrás de la persona** una vez en el gancho y otra a la mitad. Entra desenfocada y queda nítida en 5 cuadros.
7. **Película en movimiento** en uno de cada tres planos de archivo, por lo menos. **Una foto fija nunca se queda quieta**: paralaje de 4 a 7 %, empuje de 4 a 9 %, vaivén de película y, en macros, una franja de luz que cruza.
8. **Destello crema** de 2–3 cuadros entre bloques, no en cada corte.

## Técnicas y claves del EDL

| Técnica | Función | Claves |
|---|---|---|
| Archivo o macro con virado | escena `da_plano` | `src`, `in`, `virado` (nombre, stops o rampa `[[4,"bn"],[18,"rojo"]]`), `sat`, `alto_contraste` con `pivote`, `zoom [a,b]`, `x`, `y`, `desenfoque`, `barrido`, `destello` |
| Foto en capas | `da_plano` con `mate` | `mate` (PNG blanco = lo que va adelante), `paralaje [0,.07]`, `fondo_borroso`, `ancla`, `respira`, `textos [{…, "detras": true}]` |
| Franja de luz | `luz` dentro de `da_plano` | `x [de, a]`, `ancho`, `ang`, `fuerza` .3, `color` |
| Persona recortada con texto detrás | escena `da_recorte` | `src`, `mate`, `fondo` (`rojo`, `crema`, `blanco`, `negro`, hex), `virado`, `contraste`, `alto`, `cx`, `cy`, `giro`, `desenfoque`, `textos` |
| Palabra por golpe | gráfico global `da_palabras` | `items [{f, t, e, size, x, y, ent, mas, color, brillo, sombra, partes}]`, `{f, fin: true}` |
| Penumbra detrás de una palabra sobre fondo claro | `da_palabras` | `"mancha": .45` en el item |
| Número que se completa | gráfico `da_numero` | `text`, `inicial`, `pasos [0, 9]`, `e`, `size` .36 |
| Televisor · hoja con resaltado · letrero | escenas `da_tv`, `da_documento`, `da_letrero` | ver `edl_tv.json`: `escala`, `encendido` · `titulo`, `parrafos`, `corte`, `resalta` · `lineas`, `sub` |
| Etiquetas de esquina · palabra-logo | gráficos `da_esquinas`, `da_logo` | `textos [4]` · `text`, `size`, `linea` |

Estilos de `e`: `sans`, `sans_negra`, `sans_cursiva`, `roja`, `roja_fina`, `roja_gigante`, `romana`, `romana_roja`, `serif`, `serif_cursiva`, `serif_negra`, `serif_titulo`, `serif_roja`, `versalitas`, `espaciada`, `etiqueta`, `logo`. Virados: `bn`, `rojo`, `oro`, `menta`, `rosa`, `frio`, `gris_lavado`, `sepia`, `tv_calido`, `naranja`, `sujeto_rojo`, `color`. Entradas (`ent`): `corte`, `fundido` (3 cuadros), `desenfoque` (5 cuadros).

```json
{"scene": "da_plano", "src": "src/grupo.jpg", "mate": "src/grupo_mate.png", "dur": 74, "look": "none", "virado": "bn",
 "alto_contraste": 1.6, "pivote": 128, "zoom": [1.0, 1.05], "paralaje": [0, 0.045], "fondo_borroso": 2.2,
 "textos": [{"t": "computadoras", "e": "roja_gigante", "size": 0.275, "x": 0.5, "y": 0.31, "start": 26, "ent": "fundido", "detras": true}]}
```

## De dónde sacar archivo nítido
- **images.nasa.gov** (`https://images-api.nasa.gov/search?q=…&media_type=image`): laboratorios, talleres, oficinas y aviones desde los años 40, en 2000–8000 px. Pide la versión `~orig.jpg` o `~large.jpg`. Lee la ficha: de ahí salen los datos que puedes afirmar.
- **Película**: archive.org, colección `prelinger`, con «licenseurl: publicdomain» en la ficha. Suele venir en 640×480: úsala en planos de medio segundo, con grano y virado, y pásala a 1280 de ancho.
- **Wikimedia Commons** y **loc.gov**: filtra dominio público o CC0 y baja el original, no la miniatura.
- Busca **miradas a cámara, gestos y manos ocupadas**; la foto que manda es la que trae un objeto que puede cruzar las letras.
- Mezcla con 4 o 5 tomas **modernas** del mismo tema: el contraste es la mitad del estilo.

## Receta con tu tema
1. Escribe la vuelta en una frase: «X no era Y: era Z». Z es la palabra gigante.
2. Reparte la voz en palabras con su cuadro (`voz-a-palabras-json`) y dales estilo según la regla 5.
3. Recorta a tu persona: `python3 scripts/kit/mate_foto.py foto.jpg src/foto_mate.png --ver revision.jpg`. Corrige con `--mas` y `--menos`; `--poli` mete una mesa o el piso adelante.
4. Copia `build_edl.py`, cambia `escenas` y `palabras`. Cada valor `h(a, b)` es horizontal y vertical.
5. Revisa una hoja por formato y luego renderiza una vez: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

**Antes de entregar**: cero logotipos o rótulos de marca a la vista; ningún nombre junto a un rostro; cada dato con su fuente en `CREDITS.md`; ninguna palabra chica sobre una cara.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos): `edl.json` y `edl_916.json`, más `edl_tv*` y `edl_ailab*`.

- En 16:9 el tamaño del texto es fracción del alto; en vertical se mide contra el **lado corto** y la letra chica sube 35 %.
- La palabra gigante baja a `size` .345 y queda justo detrás de las manos; la persona sube y ocupa casi todo el ancho.
- La frase sobre crema pasa de una línea que cruza el cuadro a dos renglones escalonados encima de la cabeza.
- Todo el texto queda entre 13 % y 76 % del alto, libre de los botones de la app.

## Versión con tu marca
`marca(edl, acento="#ff7a1a")` en `build_edl.py` cambia el rojo por tu color (fondo, rampas y letra) y la sans por Montserrat; `edl_ailab.json` es el resultado. En tu EDL basta la clave raíz `"da_estilo": {"acento": "#ff7a1a", "sans": "Montserrat"}` más el fondo del recorte.

## Qué cambió en esta versión
- Siete tomas filmadas de archivo (NACA a color, Marina 1944, SAGE 1956) donde antes había foto fija o un avión sobre rojo liso.
- Letra a la medida del reel: la palabra normal bajó de 13–15 % a 7–8 % del alto; solo «persona» y «computadoras» van grandes.
- El artículo ya no se encima con el acento de «máquina» y «presión».
- `build_edl.py` calcula en qué cuadro cae cada palabra a partir de las duraciones: si cambias un plano, el texto se recorre solo.

**Nivel de paridad**: comparada a ojo, cuadro contra cuadro, con el primer reel. Lo que sigue por debajo: la referencia usa película en casi todos sus planos y aquí poco más de la mitad del archivo es foto en capas; la película de 640×480 se ve más blanda que las fotos.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una foto de lugar, sin gente; después, la misma escena hoy, a color. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** Fechas del archivo, para que las fotos cuenten en orden.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "1951", "texto": "Se abre el *laboratorio*"}, {"cuando": "1958", "texto": "La máquina llena un cuarto"}, {"cuando": "1964", "texto": "Cabe en un *escritorio*"}], "piel": "montaje-documental-archivo-tipografico"}
   ```
2. **Tarjeta.** El documento que lo prueba, con su pie.
   ```json
   {"pieza": "tarjeta", "dur": 68, "imagen": "src/tu-foto.jpg", "titulo": "El *documento*", "pie": "Página 3, firmado en marzo.", "piel": "montaje-documental-archivo-tipografico"}
   ```
3. **Cita.** Una voz de la época.
   ```json
   {"pieza": "cita", "dur": 90, "texto": "Creíamos que era para *pocos*.", "autor": "Nombre", "cargo": "cargo, año", "piel": "montaje-documental-archivo-tipografico"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-documental-archivo-tipografico", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-documental-archivo-tipografico
python3 scripts/kit/bloques.py --combina montaje-documental-archivo-tipografico
```

- **Pega directo con**: `cabeza-parlante-texto-lateral-tv`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `siluetas-alto-contraste`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `animacion-papel-rojo-negro`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
