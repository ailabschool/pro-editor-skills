---
name: subtitulo-acumulativo-centrado
description: "Úsala para poner o revisar el subtítulo mínimo de una sola línea centrada que se arma palabra por palabra (estilo documental de hipercorte): tamaño, posición, cortes de frase, sincronía con cortes y la línea de énfasis que crece, en 16:9 y 9:16."
---

# Subtítulo acumulativo centrado

Medido en `DgseSddIpQy` (los cinco analistas coincidieron salvo en un punto, resuelto con píxeles).

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 kit/material.py examples/hipercorte_tecnicas`. La carta, la tabla y el satélite ya vienen; los clips de Coverr se bajan porque su licencia no permite repartirlos sueltos.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/hipercorte_tecnicas` debe terminar en «Todo listo».
4. **Parte del ejemplo de esta skill**: `examples/hipercorte_tecnicas/edl_acumulativo_169.json` y `edl_acumulativo_916.json`; los escribe `build_edl.py --cual acumulativo`. Cambia material, textos y tiempos; deja tamaños y curvas.
5. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12 --escala 0.4`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

## El ejemplo, frase por frase (10.7 s)

Una sola idea, contada solo con este subtítulo:

> Lo que viaja / hasta la playa / no es el agua. / El agua se queda / donde está. / Lo que llega / es el viento / **de hace dos días.** / Y tú le dices / ola.

| Decisión | Cómo está hecha |
|---|---|
| Cada frase es un plano | La frase nueva cae en el corte o 1 cuadro después |
| Una palabra cada 6–8 cuadros | Alcanza a leerse sin voz |
| Una sola línea crece | «de hace dos días», sobre negro, a los 7 s |
| Silencio antes del remate | «ola» va sola, 32 cuadros, sobre la ola |
| Sujeto fuera del centro | El surfista va a la izquierda o arriba; el hombre, a la derecha |

```json
"caption_style": {"size": 0.0625, "weight": "Inter-Medium", "color": "#ffffff", "tracking": -0.035, "shadow": 0, "x": 0.5, "y": 0.505, "max_w": 0.9}
```

## Especificación

| Cosa | Valor |
|---|---|
| Fuente | `Inter-Medium`, la más cercana a la del reel. |
| Tamaño | Altura de mayúscula 4.5–4.7 % del alto (≈68 px de fuente en 1080). En el EDL: `size` 0.0625 en 16:9, 0.0355 en 9:16. |
| Color | Blanco `#ffffff`. Sin borde, sin caja, `shadow` 0. |
| Tracking | −3.5 %. Minúsculas salvo inicial y nombres propios. |
| Posición | Una línea, centro del cuadro (línea base al 52.6 % del alto). |
| Maquetación | **La frase completa se maqueta centrada y cada palabra aparece en su posición final.** La primera palabra queda a la izquierda del centro; nada se mueve al llegar las demás. |
| Animación por palabra | Ninguna. Aparece de golpe en 1 cuadro. |
| Largo de frase | 1 a 4 palabras (5 como máximo). Al terminar, la frase nueva sustituye a la anterior en el mismo cuadro. |
| Capas | Va encima de todo (losetas, tarjetas, HUD). |

## Sincronía con cortes

- El **arranque de frase** cae en un corte o en el inicio de un recurso (±1 cuadro). A veces un cuadro antes del corte.
- Las palabras intermedias no buscan cortes; cerca de la mitad de los cortes coincide con una palabra nueva por casualidad del ritmo.
- 1 de cada 3 frases cruza un corte. Está bien.

## Qué hace con los acentos

| Acento | Subtítulo |
|---|---|
| Cuadro blanco | Se oculta. |
| Negativo total (tras blanco, o inicio de frase) | Se invierte con el cuadro: texto negro. |
| Negativo solo del material | Se queda blanco. |

## Mover el subtítulo

Súbelo a 41 % del alto o bájalo a 64 % cuando un gráfico grande ocupa el centro (logotipo, título). Vuelve al centro en el siguiente plano.

## Línea de énfasis (una por video)

Tarjeta negra `#010306` de ~26 cuadros. La frase crece entera alrededor de su centro de 1.0 a **1.62×**: lento 12 cuadros, acelera, el salto mayor cae en la última palabra, asienta en 5 cuadros. Sale con cuadro blanco + negativo del plano siguiente.

## En el EDL

```json
"captions": [
  {"f": 268, "w": "Pero", "new": true}, {"f": 270, "w": "casi"}, {"f": 274, "w": "nadie"},
  {"f": 300, "w": "nunca", "new": true, "grow": [1, 1.62]}, {"f": 306, "w": "fue"}, {"f": 314, "w": "suficiente"},
  {"f": 327, "clear": true}
]
```
Con voz: saca los tiempos por palabra de la transcripción alineada y conviértelos a cuadros (`round(t*24)`); parte frases en pausas y nunca pases de 4 palabras.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-acumulativo-centrado.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos de `edl_acumulativo_169.json`; abajo, los mismos en `edl_acumulativo_916.json`. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El subtítulo es el mismo en los dos formatos: mide lo mismo sobre el lado corto y va al centro.

| | 16:9 (1920×1080) | 9:16 (1080×1920) |
|---|---|---|
| `caption_style.size` (fracción del alto) | 0.0625 (≈68 px) | 0.0355 (≈68 px) |
| `caption_style.max_w` | 0.9 | 0.84 (área segura) |
| Posición | `y` 0.505 | `y` 0.505; entre 0.13 y 0.76 si lo mueves |
| Frase | ≤ 4 palabras en un renglón | 2–3 palabras por renglón; si no cabe se parte sola en renglones centrados |

- Se pide con `"w"`/`"h"` (o `"formato": "9:16"`) en el EDL; en los ejemplos, `build_edl.py --formato 9:16`.
- El corte en renglones conserva la regla del estilo: cada palabra aparece de golpe en su lugar final y las anteriores no se mueven. Una palabra sola más ancha que `max_w` se reduce. `"wrap": false` lo apaga.
- La línea de énfasis (`grow` 1 → 1.62) se maqueta para su tamaño final: en vertical déjala en 2–3 palabras cortas o saldrá en dos renglones.
- `big` por frase también es fracción del alto: multiplícalo por 0.5625 al pasar a 9:16.

## Errores ya vistos

- Recentrar la línea cada vez que entra una palabra: se ve temblorosa. Posiciones finales siempre.
- Fundidos o escalas por palabra: rompen el estilo.
- Sombra o caja para «legibilidad»: no; se acepta bajo contraste 2–3 cuadros.
- La palabra clave encima de una cara o una mano: mueve al sujeto con `cam`, no el texto.

## Qué cambió en esta versión
- Ejemplo propio con clips modernos; antes mostraba cuadros de la demo en blanco y negro.
- `Inter-Medium` sin sombra en lugar de Montserrat SemiBold: mismo grosor y ancho que en el reel.
