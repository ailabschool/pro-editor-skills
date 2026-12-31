---
name: frase-que-rodea-la-imagen
description: "Úsala para poner por código una frase alrededor de una imagen, un lado por golpe de voz: arriba, derecha girada, abajo e izquierda girada, cada lado ajustado al largo exacto de la imagen, con entrada en color de acento y remate en cursiva, mientras la toma de adentro cambia; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# La frase rodea la imagen

Pieza `pj_marco`. Sirve para la frase que resume al personaje: tiene cuatro partes, y cada una llega cuando se dice. Al final el espectador la puede releer completa dándole la vuelta a la imagen.

```json
{"scene": "pj_marco", "dur": 114, "clean": true, "srcs": ["src/a.mp4", "src/b.mp4"], "cambia": 34,
 "lados": [{"lado": "arriba", "t": "TENÍA DOS AMORES", "en": 0}, {"lado": "derecha", "t": "SU LOCOMOTORA", "en": 20},
           {"lado": "abajo", "t": "Y UNA MUJER", "en": 40}, {"lado": "izquierda", "t": "PERDIÓ A LAS DOS", "en": 62, "acento": true}],
 "remate": {"t": "sin entender por qué.", "en": 80}}
```

## Dónde se midió
| Episodio | Segundos | Qué trae |
|---|---|---|
| Peter B. Parker | 104.5–108.2 y 130.4–133.4 | Los cuatro lados y remate en cursiva |
| Miles Morales | 45–48 | Los cuatro lados; el izquierdo en rojo |
| Mob | 44.4–46 y 78–80 | Tres lados, sobre papel |
| Thorfinn | 9.6–12.6 | Dos lados y bloque abajo, sobre papel |

## Medidas (Peter B. Parker, 1080×1920, 24 cuadros por segundo)
- Imagen cuadrada de **0.67 del ancho**, centrada; su centro queda a 0.41–0.42 del alto.
- Cada frase mide **exactamente el lado** de la imagen. Eso es lo que hace el marco: si una queda corta, deja de verse como marco.
- Separación entre letra e imagen: cerca de 0.015 del ancho.
- Entra de un lado al otro en 4–6 cuadros, **en rojo**, y se vuelve crema al completarse. El último lado se queda en rojo.
- La toma de adentro cambia dos veces sin mover el marco.
- El orden es el del reloj: arriba, derecha, abajo, izquierda.

## Reglas
- **Frases de largo parecido** (10 a 17 letras). El motor ajusta el tamaño, así que una muy corta sale mucho más alta.
- Un solo lado en acento: el que duele.
- El remate, de 2 a 5 palabras, y con un segundo en pantalla.
- Máximo dos marcos por video, lejos uno del otro.
- La cara va al centro de la imagen: ajusta `foco` y `zoom`.

## Parámetros
| Clave | Qué hace |
|---|---|
| `src` o `srcs` + `cambia` | Una toma, o varias que cambian cada tantos cuadros. Cada una acepta `in`, `foco` [x, y], `zoom`, `speed`, `look` |
| `lados` | `lado`, `t`, `en` (cuadro), `acento`, `barre` (cuadros de entrada, 6) |
| `remate` | `t`, `en`, `color` |
| `proporcion`, `lado`, `x`, `y`, `aire` | Ancho entre alto, alto sobre el lado corto, centro y separación |

**Formatos.** En 9:16 la imagen es cuadrada; en 16:9 se abre a 1.22 y baja a 0.52 del alto para que quepa el remate.

## Comunes a todas las piezas `pj_`
`piel` pone fondo, tinta y acento de una vez: `noche`, `papel`, `hielo` o `sol`; `fondo`, `tinta` y `acento` los cambian uno por uno. `fuerte`, `suave` y `dato` eligen letra: `condensada`, `ancha`, `negrita`, `media`, `serif`, `cursiva`, `editorial`, `mono`, o cualquiera del motor. Los tiempos son cuadros locales del plano. Los tamaños salen del lado corto del cuadro.

## Antes de usarla: para que te salga igual
1. **Instala**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `kit/fonts`.
2. **Material**: viene completo en `examples/personajes_retrato/src/`; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/personajes_retrato` debe terminar en «Todo listo».
4. **Mira antes de renderizar**: `python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`.
5. **Revisa tiempos de lectura**: `python3 kit/retrato.py tu_edl.json`.

| Si pasa esto | Haz esto |
|---|---|
| El papel sale gris | Le falta `"clean": true` al plano: sin eso recibe el acabado de película |
| «escena desconocida» | Falta `kit/fx/pj_personajes.py` |
| La cara queda fuera de la ventana | Mueve `foco` ([x, y] de 0 a 1) o sube `zoom` |
| Una ventana se congela | El clip es más corto que el plano: baja `speed` o usa `srcs` |

## El ejemplo
[`examples/personajes_retrato`](../../examples/personajes_retrato): retrato de 49.5 s de Johnnie Gray, el maquinista de «The General» (1926, dominio público). `build_edl.py` genera los dos formatos; `sonido.json` trae la música y los golpes para `kit/sonoriza.py`.

![La misma pieza en 16:9 y 9:16](formatos.jpg)

**Nivel de paridad.** Las medidas salen de ocho shorts de la serie «Soy ese»: cuatro sobre el archivo final y cuatro leídos en el reproductor. Se compararon hojas de cuadros a ojo; no es una reconstrucción cuadro por cuadro de los originales. El motor entrega el video sin audio.

Guía de la familia: [personajes de cine](../../docs/personajes-de-cine/README.md).
