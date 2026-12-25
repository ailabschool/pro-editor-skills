---
name: piezas-de-datos
description: "Úsala para meter una cifra, una comparación, barras o una línea de tiempo en un video editado por código con Pro Editor sin que parezca de otro video: la pieza se viste con el fondo, color, letra y movimiento de cualquiera de las skills de estilo. Son 4 escenas (número que cuenta con barra, anillo o cien puntos; mitades enfrentadas; barras; línea de tiempo que la cámara recorre) en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Piezas de datos

Piezas de apoyo: van **entre** los planos de una skill de estilo, cuando la voz dice un número. Un dato en su propia pantalla se recuerda; el mismo dato metido en el subtítulo se pierde.

```json
{"scene": "bl_dato", "piel": "cinematographic-text", "dur": 60, "valor": 73, "sufijo": "%", "texto": "de los equipos ya *usa IA*", "grafica": "barra", "fuente": "Nombre de la encuesta, 2026", "clean": true, "acabado": true}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/piezas_datos`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las piezas (`"scene"`)
| Escena | Qué se ve | Úsala cuando | Claves |
|---|---|---|---|
| `bl_dato` | Un número enorme que cuenta hasta su valor y su frase al lado | Hay **una** cifra que manda | `valor`, `desde`, `decimales`, `prefijo`, `sufijo`, `texto`, `etiqueta`, `fuente`, `grafica`: `"barra"`, `"anillo"` o `"puntos"` (de cada cien), `de` (el total, 100) |
| `bl_comparacion` | El color de acento barre la mitad del cuadro y trae la segunda cifra | Antes y después, esto contra lo otro | `a` y `b` {`valor`, `prefijo`, `sufijo`, `texto`}, `cuando` (0–1: en qué momento entra `b`), `modo: "barras"` |
| `bl_barras` | 2–5 barras que crecen; una en color, las demás apagadas | Hay orden o proporción | `titulo`, `items` [{`texto`, `valor`, `sufijo`, `clave`}], `fuente` |
| `bl_linea` | Línea de tiempo que la cámara recorre de hito en hito | Hay fechas y un orden | `hitos` [{`cuando`, `texto`}], `titulo` |

Sobre una toma, sin taparla: `gfx` **`bl_ficha`** pone el dato en una esquina (`valor`, `sufijo`, `texto`, `piel`, `esquina`: `"ad"`, `"ai"`, `"bd"`, `"bi"`).

## La piel: por qué se ve como el mismo video
`"piel"` es el nombre de una skill de estilo. Trae su fondo, tinta, acento, letra, forma de entrar, énfasis, adorno y acabado, así que la pieza sale vestida como el montaje que la rodea.

- Hay 42 pieles: `python3 scripts/kit/bloques.py --pieles` las lista. `ai-lab-school` es la de la marca.
- Piel propia: `"piel": {"como": "montaje-biografia-texto-grande", "acento": "#00b37e"}` hereda todo y cambia solo lo que digas.
- En los textos, `*palabra*` lleva el énfasis de la piel (color, caja, subrayado, cursiva, resplandor…) y `|` fuerza el salto de renglón.
- `"toma": {"src": "clip.mp4"}` pone tu video de fondo, ya etalonado como la piel. `"golpes": [cuadros]` mete cada elemento en el cuadro que diga la voz.

## Reglas
- **Los datos son tuyos y verdaderos.** Pon `fuente` siempre que el número no sea tuyo. Los del ejemplo son inventados.
- Una cifra por pantalla. Si necesitas tres, son tres pantallas o unas barras.
- El número entra completo antes de 1.3 s; deja al menos 1 s quieto para leerlo. `bloques.py` avisa si no alcanza el tiempo.
- `grafica: "puntos"` solo para «de cada cien»; `"anillo"` y `"barra"` para porcentajes. Para comparar cosas, `bl_barras`.
- Barras: máximo 5, ordenadas, y una sola en color.
- La línea de tiempo pide 1.8 s por hito. Más de 5 hitos, divídela.

## Con qué embona
Antes: una pregunta (`bl_pregunta`) o la toma de lo que se cuenta. Después: una toma, nunca otra pieza de puro texto. Con `te_tachado` (skill `texto-y-escena`) desmientes la creencia y con `bl_dato` pones el número real.

## Cómo usarla
1. **Con el ensamblador** (lo más fácil): escribe un `montaje.json` y corre `python3 scripts/kit/bloques.py montaje.json --formato 9:16`. Une planos de otras skills con estas piezas y avisa si algo no embona. Su guía está en la skill `montaje-por-bloques`.
2. **Dentro de un EDL tuyo**: pega la escena tal cual. Lleva `"clean": true` y `"acabado": true` para que use el acabado de su piel y no el del EDL.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. **Para usarla junto a otra skill del kit**, copia a su carpeta `scripts/kit/`: `fx/bl_bloques.py`, `pieles.json`, `bloques.py` y las fuentes que falten en `fonts/`. Las skills de estilo ya las traen para su propia piel.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto busca solo el cuerpo más grande que quepa con renglones parejos, y en vertical se queda en el área que no tapan los botones de Reels, TikTok o Shorts. También sirven 1:1 y 4:5. `formatos.jpg` muestra los dos principales.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Qué hay en la skill
- `scripts/kit/fx/bl_bloques.py`: las piezas. `scripts/kit/pieles.json`: las pieles. `scripts/kit/bloques.py`: el ensamblador. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/piezas_datos/`: ejemplo en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/EDL.md`: todo lo que acepta un EDL.
