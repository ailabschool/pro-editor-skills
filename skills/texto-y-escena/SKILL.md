---
name: texto-y-escena
description: "Úsala cuando el texto de un video editado por código con Pro Editor tenga que convivir con la imagen y no solo ir encima: palabra detrás de la persona o del horizonte, letra hueca donde la cruza, frase en órbita, palabra rellena de video, lista que se acumula, tachado, descifrado, letras de recorte, fichas con icono, remate en cursiva o cielo liso para escribir; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Texto que convive con la escena

Skill general (no es un estilo): 15 técnicas de texto que los reels de referencia usan **después** del gancho. Casi todas son gráficos (`gfx`) que se dibujan sobre cualquier plano de cualquier skill del kit.

```json
{"src": "src/clip.mp4", "dur": 60, "gfx": [{"type": "te_detras", "start": 0, "dur": 60, "texto": "CALMA", "mascara": "persona"}]}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/texto_escena`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet, o usa las alternativas que dice la tabla |

## Las técnicas (`"type"` dentro de `gfx`)
| Técnica | Qué se ve | Úsala para | Claves |
|---|---|---|---|
| `te_hueca` | Palabra enorme: rellena fuera de la persona, en contorno donde la cruza | Gancho con persona | `texto`, `mascara`, `alto`, `grosor` |
| `te_detras` | Palabra gigante tapada por la persona, un objeto o el horizonte | Una idea por plano; puesta en el `gfx` global del EDL sirve de ancla mientras cambian los planos | `texto`, `mascara`, `ancho`, `crece` |
| `te_orbita` | La frase se arma en anillo alrededor de un punto y no se borra | Gancho o cierre alrededor de una cara u objeto | `texto`, `x`, `y`, `radio`, `claves` |
| `te_rellena` | Palabra rellena de degradado, de otro video o del propio plano | Presentar un tema | `relleno` (lista de colores, ruta o `"plano"`), `oscurece` |
| `te_cruza` | Renglón centrado que crece y se recentra, o fragmento fijo que se releva | Frase que cruza varios planos | `modo` `"crece"` o `"fijo"`, `fragmentos` |
| `te_escalera` | Tres niveles: chico, artículo, gigante en color | Titular sobre foto | `niveles`, `tamanos`, `acento` |
| `te_lista` | Enumeración escalonada que suma una línea por golpe | Pasos, condiciones | `lineas` |
| `te_enumera` | Un nombre en color de acento por golpe | Lugares, clientes, ejemplos | `nombres`, `contador` |
| `te_tachado` | Frase con la última palabra en gris que sale tachada | Desmentir una creencia | `texto`, `sale`, `acento` |
| `te_descifra` | Letras al azar que se resuelven y cambian de fuente | Revelar un término | `texto`, `resuelve`, `cambia` |
| `te_recortes` | Palabra armada con letras de recorte | Tono de collage o anónimo | `texto`, `paleta`, `semilla` |
| `te_fichas` | Palabra clave delante de 2–3 fichas con icono y sublínea | Etapas de un proceso | `pasos` [{`palabra`, `iconos`, `sub`}] |
| `te_remate` | Última frase al doble en serif cursiva, con coletilla | Cierre de argumento | `antes`, `texto`, `coletilla` |
| `te_cielo` | El cielo se aplana a un color liso y ahí se escribe | Exteriores | `texto`, `color`, `tinta` |

Escena completa: `{"scene": "te_barrido", "src": ..., "texto": "línea 1|línea 2"}`: un recorte se desliza y descubre (`"modo": "descubre"`) o empuja (`"empuja"`) la frase.

**Tiempo de las palabras**: `cada` (cuadros por palabra desde `inicio`) o `tiempos` (lista de cuadros locales). Con voz, saca los tiempos de `palabras.json`: `cuadro = segundo × fps − cuadro de arranque del plano`.

**Qué queda delante del texto** (`mascara`): `"persona"` (MediaPipe), `"cielo"`, `"oscuro"` o `"claro"` (por brillo, con `umbral`), `"abajo:0.62"` (horizonte a esa altura), `"ninguna"` o la ruta de un mate propio.

## Para afinar
Con valores de fábrica ya se ven bien; toca esto solo si tu plano lo pide.

| Pieza | Parámetros para afinarla |
|---|---|
| `te_hueca` | `crece`, `tenue`, `halo`, `sombra` |
| `te_detras` | `sombra_sujeto`, `velo`, `halo`, `mascara:"cielo"` |
| `te_orbita` | `velo`, `sombra`, `deriva`, `fuente_clave` |
| `te_rellena` | `niveles`, `foco_y`, `filo`, `sombra`, `halo` |
| `te_cruza` | `claves`, `acento`, `ancho`, `velo` |
| `te_escalera` | `aire`, `mascara`, `velo` |
| `te_lista` | `interlinea`, `marca`, `ancho`, `velo` |
| `te_enumera` | `parejo`, `alto_contador` |
| `te_tachado` | `prende`, `grosor` |
| `te_descifra` | `cursor`, `ancho` |
| `te_recortes` | `sombra` |
| `te_fichas` | `foco`, `color_ficha`, `alto_sub` |
| `te_remate` | `factor`, `fuente`, `alto_coletilla` |
| `te_cielo` | `impreso`, `y` |
| `te_barrido` | `queda` (false = cruza y sale), `ancho`, `alto_rec`, `radio`, `giro` |

- **En todas**: `fade_out` (cuadros de salida). Una frase larga en `te_hueca`, `te_detras`, `te_rellena`, `te_enumera`, `te_descifra` o `te_barrido` se parte sola en renglones; en casi todas puedes forzarlo con `|`.
- **Fuentes por nombre**: `condensada` (Anton, la de fábrica en palabras gigantes), `sans`, `negrita`, `media`, `slab`, `abril`, `bodoni`, `chango`, `bebas`, `mono` y `montserrat`.
- **`"mascara": "cielo"`** mete la palabra detrás del cerro o de los árboles; pide un horizonte visible.
- **`te_enumera`** va en el `gfx` global del EDL, con un plano por nombre.

## Reglas
- **Una técnica por plano**, y no repitas la misma en planos seguidos.
- Palabra detrás de alguien: que se lea al menos el 60 % de las letras; si no, súbela o cambia de palabra.
- Palabras gigantes de 4 a 8 letras. Más largas, usa `te_escalera` o `te_cruza`.
- Un solo color de acento por pieza.
- 3–6 cuadros por palabra a 30 fps si no hay voz; con voz, manda la voz.

## Con qué embona
- **Antes**: un plano limpio de la misma persona o lugar, un segundo sin letra. **Después**: `bl_dato` o `bl_cita` (skills `piezas-de-datos` y `piezas-de-voz`) si la palabra necesita prueba.
- `te_detras` y `te_hueca` van bien dentro de `cinematic-text-behind-character`, `subtitulo-palabra-detras` y `montaje-tipografia-gigante`; `te_recortes`, en `montaje-collage-papel`; `te_remate`, como último plano antes de `bl_cierre`.
- No la encimes con un subtítulo repartido: una sola capa de lectura a la vez.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y las composiciones se reacomodan (lado a lado en horizontal, apiladas en vertical). `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/texto_escena/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/te_texto_escena.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué hay en la skill
- `scripts/kit/fx/te_texto_escena.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/texto_escena/`: ejemplo con todas las técnicas, en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
