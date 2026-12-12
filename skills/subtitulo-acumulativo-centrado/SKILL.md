---
name: subtitulo-acumulativo-centrado
description: Úsala para poner o revisar el subtítulo mínimo de una sola línea centrada que se arma palabra por palabra (estilo documental de hipercorte): tamaño, posición, cortes de frase, sincronía con cortes y la línea de énfasis que crece.
---

# Subtítulo acumulativo centrado

Medido en `DgseSddIpQy` (los cinco analistas coincidieron salvo en un punto, resuelto con píxeles).

## Especificación

| Cosa | Valor |
|---|---|
| Fuente | Sans geométrica peso Medium. Salida propia: Montserrat SemiBold (iguala el grosor de la referencia). |
| Tamaño | Altura de mayúscula 4.5–4.7 % del alto (≈68 px de fuente en 1080). En el EDL: `size` 0.064 en 16:9, 0.036 en 9:16. |
| Color | Blanco frío `#ecf5fa`. Sin borde, sin caja, sin sombra visible. |
| Tracking | −2 a −3 %. Minúsculas salvo inicial y nombres propios. |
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

## Errores ya vistos

- Recentrar la línea cada vez que entra una palabra: se ve temblorosa. Posiciones finales siempre.
- Fundidos o escalas por palabra: rompen el estilo.
- Sombra o caja para «legibilidad»: no; se acepta bajo contraste 2–3 cuadros.
