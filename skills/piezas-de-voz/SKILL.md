---
name: piezas-de-voz
description: "Úsala cuando un video editado por código con Pro Editor necesite una pantalla para lo que dice la voz: cita con autor, pregunta a cuadro lleno con respuesta de golpe, lista que llega punto por punto, definición de diccionario o separador de capítulo. Cada pieza se viste con el fondo, color, letra y movimiento de cualquiera de las skills de estilo, en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Piezas de voz

Piezas de apoyo para cuando la frase importa más que la imagen. Van entre los planos de una skill de estilo y se ven como parte de ella.

```json
{"scene": "bl_cita", "piel": "montaje-tarjetas-apiladas", "dur": 96, "texto": "Una cara dice *antes* lo que el texto explica después.", "autor": "Tu nombre", "clean": true, "acabado": true}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/piezas_voz`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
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
| `bl_cita` | Comillas, frase que entra con la voz y firma | Alguien más lo dijo mejor | `texto`, `autor`, `cargo`, `retrato` {`src`}, `comillas: false` |
| `bl_pregunta` | Pregunta que llena el cuadro; la respuesta cae con el color invertido | Abrir un tema o frenar el ritmo | `texto`, `respuesta`, `cuando` (cuadro en que cae), `etiqueta` |
| `bl_lista` | Título fijo y puntos que llegan de uno en uno; el actual manda y los anteriores se apagan | Pasos, razones, requisitos | `titulo`, `puntos`, `golpes` (cuadro de cada punto), `numerada: false` |
| `bl_definicion` | Palabra grande, clase y significado, como en un diccionario | Un término que el público no conoce | `palabra`, `clase`, `texto`, `nota` |
| `bl_capitulo` | Número gigante, título y barra de avance | Cambio de tema en piezas de más de 40 s | `numero`, `de`, `titulo`, `etiqueta` |

## La piel: por qué se ve como el mismo video
`"piel"` es el nombre de una skill de estilo. Trae su fondo, tinta, acento, letra, forma de entrar, énfasis, adorno y acabado, así que la pieza sale vestida como el montaje que la rodea.

- Hay 42 pieles: `python3 scripts/kit/bloques.py --pieles` las lista. `ai-lab-school` es la de la marca.
- Piel propia: `"piel": {"como": "montaje-biografia-texto-grande", "acento": "#00b37e"}` hereda todo y cambia solo lo que digas.
- En los textos, `*palabra*` lleva el énfasis de la piel (color, caja, subrayado, cursiva, resplandor…) y `|` fuerza el salto de renglón.
- `"toma": {"src": "clip.mp4"}` pone tu video de fondo, ya etalonado como la piel. `"golpes": [cuadros]` mete cada elemento en el cuadro que diga la voz.

## Reglas
- **Cita textual, con autor real y permiso si es de un cliente.** No inventes testimonios. Si la frase es tuya, fírmala o quita las comillas (`"comillas": false`).
- Máximo 14 palabras por cita y 7 por pregunta. Se leen unas 17 letras por segundo: `bloques.py` hace la cuenta.
- Lista: 3 puntos ideales, 5 máximo, de 2 a 5 palabras cada uno. Un punto cada 1.2 s o al golpe de la voz.
- Un solo `*énfasis*` por frase. Si todo está resaltado, nada lo está.
- No pongas dos piezas de voz seguidas sin una toma en medio.

## Con qué embona
La pregunta va antes del dato o del capítulo. La definición, antes de discutir el término. La cita, después de la cara de quien habla. La lista pide después las tomas de cada punto. Para poner la frase **sobre** una imagen y no en pantalla propia, usa `texto-y-escena`.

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
- `scripts/examples/piezas_voz/`: ejemplo en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/EDL.md`: todo lo que acepta un EDL.
