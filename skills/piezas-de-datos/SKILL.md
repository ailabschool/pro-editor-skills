---
name: piezas-de-datos
description: "Úsala para meter una cifra, una comparación, barras o una línea de tiempo en un video editado por código con Pro Editor como lo haría un documental: el dato entra chico y limpio encima de la toma de lo que cuenta, que sale de foco y le cede el cuadro, vestido con la letra, el color y el movimiento de cualquiera de las skills de estilo. Son 4 escenas (número que cuenta con barra, anillo o cien puntos; dos tomas frente a frente; barras de una línea; línea de tiempo que la cámara recorre) en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Piezas de datos

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`te_tachado` apaga la frase). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Van **entre** los planos de una skill de estilo, cuando la voz dice un número. En un buen documental la cifra no vive en una lámina: entra **encima de la toma** de lo que cuenta. La imagen se ve nítida unos cuadros, sale de foco, baja la luz y le cede el cuadro al número.

```json
{"scene": "bl_dato", "piel": "zoom-infinito-mosaico", "dur": 68, "valor": 89, "sufijo": " %", "texto": "de una seta cruda | es *agua*",
 "fuente": "USDA, FoodData Central", "lugar": "izq", "toma": {"src": "src/setas.mp4", "in": 2.9, "luz": 0.66}, "clean": true, "acabado": true}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/piezas_datos`. Baja 10 clips de Mixkit y los corta igual (2–4 minutos). No vienen en el paquete porque su licencia deja usarlos dentro de un video, también comercial, pero no redistribuirlos sueltos.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/piezas_datos`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las piezas (`"scene"`)
| Escena | Qué se ve | Úsala cuando | Claves |
|---|---|---|---|
| `bl_dato` | Una cifra que cuenta hasta su valor, su unidad chica al lado y una frase | Hay **una** cifra que manda | `valor`, `desde`, `decimales`, `prefijo`, `sufijo`, `texto`, `etiqueta`, `fuente`, `forma`: `"pila"`, `"lado"`, `"fila"` o `"esquinas"` (cada piel trae la suya), `grafica`: `"barra"`, `"anillo"` o `"puntos"`, `de` (el total, 100) |
| `bl_comparacion` | Dos tomas frente a frente, cada una con su cifra; sin tomas, la primera cifra se apaga y la segunda entra más grande | Antes y después, esto contra lo otro | `a` y `b` {`valor`, `prefijo`, `sufijo`, `texto`, `toma`}, `cuando` (0–1: en qué momento entra `b`), `fuente`, `modo: "barras"` |
| `bl_barras` | Renglones con una línea que crece debajo, como en un periódico; uno en color | Hay orden o proporción | `titulo`, `items` [{`texto`, `valor`, `sufijo`, `clave`, `toma`}], `de`, `ancho`, `fuente`. Con `toma` en cada renglón, el fondo corta a ella |
| `bl_linea` | Regla fina que la cámara recorre de hito en hito | Hay fechas y un orden | `hitos` [{`cuando`, `texto`, `toma`}], `titulo`, `altura` |

Sobre una toma que sigue corriendo nítida: `gfx` **`bl_ficha`** pone el dato en una esquina, sin caja (`valor`, `sufijo`, `texto`, `esquina`: `"ad"`, `"ai"`, `"bd"`, `"bi"`).

**Comunes a todas**: `lugar` (`izq`, `centro`, `der`, `abajo-izq`, `arriba-der`…), `golpes` (cuadro en que entra cada palabra, renglón o hito), `espera` (cuadros de toma limpia antes del texto: 5; en un gancho, 0) y `tam` (multiplica el tamaño medido; casi nunca hace falta).

## La toma: el 80 % de que se vea bien
`"toma": {"src", "in", "cam", "look", "luz", "desenfoque", "desde", "en", "apaga"}`
- `luz` (0–1) es a cuánto baja la imagen cuando entra el texto. Entre .60 y .75 se lee y se sigue viendo la toma; menos de .50 la vuelve una lámina negra.
- `desde` y `en`: en qué cuadro empieza a ceder el cuadro y cuánto tarda (0 y 12).
- `apaga: {"tono": "azul", "cuanto": .5}` baja un solo color que distrae. En el ejemplo, la tabla azul era lo más vivo del cuadro. En un plano a pelo: `"post": [{"type": "bl_apaga", "tono": "azul", "cuanto": .5, "pre": true}]`.
- En las pieles de papel (collage, tinta, cuaderno…) la toma queda **impresa** en la hoja con la tinta de la piel.
- Escoge la toma por su aire: el texto va donde no hay nada importante. Para eso están `lugar` y `cam.x`, distintos en cada formato.

## Medidas que funcionan (sacadas de los reels)
| Qué | En el reel | Aquí |
|---|---|---|
| Cifra sobre una toma (alto de la mayúscula) | 11–28 % del alto del cuadro | 17–25 % del lado corto, según la piel |
| Cifra gigante, solo si el estilo es ese | 34–42 % | `montaje-biografia-texto-grande`, `montaje-tipografia-gigante` |
| Unidad (`%`, `h`, `°C`) | 4–8 %, pegada a la cifra | 0.42–0.6 de la cifra, más delgada |
| Frase de apoyo | 2–4 % | 3 % |
| Fuente del dato | 1.5–2 % | 1.6 %, en su esquina y con su propio renglón |
| Color de la cifra | blanco casi siempre | blanco o crema; en acento, solo la línea o una palabra |

**Lo que la echa a perder**: fondo liso saturado, cifra a media pantalla, cifra en color de acento, dos frases largas, barras gruesas de colores, sombra dura, contorno. Es la diferencia entre un dato y una lámina.

## La piel: por qué se ve como el mismo video
`"piel"` es el nombre de una skill de estilo. Trae su letra, tinta, acento, medidas, forma de entrar, lugar y acabado.

- Hay 42: `python3 scripts/kit/bloques.py --pieles` las lista. `ai-lab-school` es la de la marca.
- A tu medida: `"piel": {"como": "zoom-infinito-mosaico", "acento": "#e8b35c", "finish": {…}}` hereda todo y cambia solo lo que digas. Para no repetirla en cada plano, ponla una vez arriba del EDL en `"piel_edl"`.
- En los textos, `*palabra*` lleva el énfasis de la piel (cursiva, color, caja, subrayado…) y `|` parte el renglón.

## Reglas
- **Los datos son verdaderos y llevan `fuente`.** Los del ejemplo están en su `CREDITS.md`, con enlace.
- Una cifra por pantalla. Si necesitas tres, son tres pantallas o unas barras.
- El número entra completo antes de 1.3 s; deja al menos 1 s quieto para leerlo. `bloques.py` avisa si no alcanza.
- `grafica: "puntos"` solo para «de cada cien»; `"anillo"` y `"barra"` para porcentajes. Para comparar cosas, `bl_barras`: máximo 5, ordenadas, una sola en color.
- La línea de tiempo pide 1.3 s por hito. Más de 4 hitos, divídela.
- Entre dos datos, dos o tres cortes de pura imagen (8–12 cuadros cada uno). Sin eso, parece presentación.

## Receta del ejemplo: «Primero se va el agua» (21.9 s)
| Segundo | Qué pasa |
|---|---|
| 0.0 | El sartén y la pregunta desde el primer cuadro: «¿por qué no se doran?» |
| 2.4 | Tres cortes: se parten, se vacían, se mueven |
| 3.9 | **Dato**: 89 % de una seta cruda es agua |
| 6.7 | Tres cortes de respiro |
| 7.9 | **Comparación** en dos tomas: 100 °C, el agua hierve; 140 °C, ya sin agua, se doran |
| 11.3 | **Barras**: cuatro ingredientes, un corte por renglón |
| 15.0 | **Línea**: 1912, 1953, hoy |
| 19.0 | Un corte al pan dorado y el **cierre**, que contesta la pregunta |

## Con qué embona
Antes: una pregunta (`bl_pregunta`) o la toma de lo que se cuenta. Después: una toma, nunca otra pieza de puro texto. Con `te_tachado` (skill `texto-y-escena`) desmientes la creencia y con `bl_dato` pones el número real.

## Cómo usarla
1. **Con el ensamblador** (lo más fácil): escribe un `montaje.json` y corre `python3 scripts/kit/bloques.py montaje.json --formato 9:16`. Une planos de otras skills con estas piezas y avisa si algo no embona. Su guía está en la skill `montaje-por-bloques`.
2. **Dentro de un EDL tuyo**: pega la escena tal cual. Lleva `"clean": true` y `"acabado": true` para que use el acabado de su piel y no el del EDL.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. **Para usarla junto a otra skill del kit**, copia a su carpeta `scripts/kit/`: `fx/bl_bloques.py`, `pieles.json`, `bloques.py` y las fuentes que falten en `fonts/`. Las skills de estilo ya las traen para su propia piel.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto. En vertical las tomas de la comparación se apilan, la línea de tiempo baja en lugar de ir de lado, y todo se queda en el área que no tapan los botones de Reels, TikTok o Shorts. Cada formato lleva su propio encuadre (`cam.x`) y su `lugar`. También sirven 1:1 y 4:5.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-de-datos.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Qué hay en la skill
- `scripts/kit/fx/bl_bloques.py`: las piezas. `scripts/kit/pieles.json`: las pieles. `scripts/kit/bloques.py`: el ensamblador. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/piezas_datos/`: ejemplo en los dos formatos, con su huella (`esperado.json`), `material.json` y `CREDITS.md`.
- `references/EDL.md`: todo lo que acepta un EDL.
