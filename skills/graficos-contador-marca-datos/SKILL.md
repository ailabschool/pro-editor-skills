---
name: graficos-contador-marca-datos
description: Úsala para construir por código los gráficos de un video de corte rápido — contador gigante, tablero de fechas, marca que se arma con puntos o se decodifica, título de una palabra con banda de luz, HUD de detección, tablero de datos y cierre de marca — con tamaños y tiempos medidos.
---

# Gráficos: contador, marca y datos

Medidos en `DgseSddIpQy`. Tamaños como fracción del alto del cuadro. Tipografía de salida: Montserrat.

## Contador gigante

| Cosa | Valor |
|---|---|
| Dígitos | 27 % del alto, gris claro `#d0d0d4`, peso seminegro, tabulares |
| Conteo | Lineal, ~+4.6 por cuadro; **frena en seco** en el valor final y sostiene ~11 cuadros |
| Unidad | En la fuente del subtítulo, pegada a la derecha del último dígito, aparece 2 cuadros antes de terminar |
| Corte | El conteo sigue corriendo a través de un corte (gráfico global) |

```json
"gfx": [{"type": "counter", "start": 53, "dur": 41, "from": 1, "to": 66, "step": 2.4, "label": "años", "label_at": 27, "y": 0.48}]
```

## Tablero de fechas

Dos paneles con tipografía Black gigante (~60 % del alto), gris pizarra `#666d6e` sobre casi negro, costura vertical al centro. El valor cambia cada 1–2 cuadros con barrido vertical y el valor anterior como fantasma; acelera hacia la fecha final. Dura ~20 cuadros y entra con negativo de 1 cuadro.

```json
{"type": "flip", "per": 1.5, "values": [["ENE","02"],["MAR","08"],["JUN","14"],["SEP","21"],["DIC","31"]]}
```

## Marca que se arma (sobre negro)

| Cuadros | Qué pasa |
|---|---|
| 0–4 | Puntos naranjas (~14 px) aparecen dispersos en la posición de las letras |
| 5–10 | Contornos finos (1.5 px, `#9a9aa8`) de izquierda a derecha |
| 11–14 | Relleno claro `#c3c2c1` de izquierda a derecha; los puntos quedan encima |
| últimos 2 | Barrido horizontal de ~150 px y corte seco |

`{"type": "wordbuild", "text": "AI LAB", "size": 0.3, "color": "#ff7a1a"}` en un plano negro de 17 cuadros con `"clean": true`.

## Marca que se decodifica (sobre tarjeta clara)

Tarjeta crema `#b3afa5` con viñeta ovalada, tinta azul noche `#0a141b` con franja cian de 6–8 px a la izquierda. Glifos al azar se fijan de izquierda a derecha en 3 cuadros con fantasmas horizontales; empuje 1.108 → 1.027 por cuadro y en el cuadro 7 **golpe a 0.656×**; luego deriva lenta. Sube el subtítulo a 41 % del alto mientras dura.

`{"type": "scramble", "text": "AI LAB SCHOOL", "size": 0.12}` sobre `{"src": "black", "color": "#b3afa5"}`.

## Título de una palabra

Bold, altura de x 9 % del alto (2.7× el subtítulo), línea base al 58.6 %, centrado bajo los ojos de un rostro. Aparece en el corte, se queda fijo ~20 cuadros **cruzando un corte**, sustituye al subtítulo. Banda de luz horizontal fija: gaussiana con pico al 37 % del alto, ~24 % de ancho, blanco cálido `#a3a39c`, suma.

```json
{"type": "title", "text": "inteligencia", "size": 0.2, "weight": "Bold", "y": 0.56, "fade_in": 1},
{"type": "band", "y0": 0.37, "y1": 0.37, "thick": 0.14, "alpha": 0.35, "color": "#a3a39c"}
```

## Título de apertura

Tres piezas alineadas a la izquierda (x≈5 %): palabra chica (mayúscula ~4 %), palabra grande debajo (~9.6 %, seminegra, tracking −3 %), palabra chica bajo el final de la grande. Aparecen de golpe en los cuadros 2, 4 y 14; se quitan en 1 cuadro. `title` con `"anchor": "l"`.

## Datos y vigilancia

| Elemento | Valor | EDL |
|---|---|---|
| Barras | 6 barras pegadas, blanco `#bfbdbb` / naranja `#b16403` alternados, **quietas** ~29 cuadros, líneas de barrido cada 6.5 px, separación de canales 4–6 px | `{"type":"bars","values":[.92,.62,.81,.52,.92,.56],"colors":["#bfbdbb","#b16403"],"static":true,"scanlines":0.04,"split":5,"gap":0}` |
| Telemetría | Texto mono al 25–35 % de opacidad, ~12 px; los números cambian en cada subcorte | `{"type":"telemetry","tick":3,"lines":[...]}` |
| Marco de detección | Caja naranja `#d08040` de 2 px con esquinas | `{"type":"hud","color":"#d08040"}` |
| Cajas sobre multitud | 60–80 rectángulos rojos `#c84040` al 45 %, líneas blancas de 1 px que los unen, base desaturada | `{"type":"boxes","n":70}` sobre look `bw` |
| Subcortes | Dentro del HUD se corta cada 2–4 cuadros (4, 2, 4, 2, 3) | varios planos cortos con el mismo `gfx` |

Las barras crecen solo si el pedido lo necesita (`"static": false`); en la referencia no crecen.

## Cierre de marca

1. El plano de la llamada a la acción baja 16 % en sus últimos 8 cuadros (`tout fadeout`, `to` 0.3).
2. Las piezas del logotipo entran por su propio eje desde las esquinas en 11 cuadros (ease-out exponencial), estiradas por la velocidad, al 60–80 % de opacidad en vuelo; **cruzan un corte**.
3. El material de debajo funde a negro en ~40 cuadros (`fx.gain [0.7, 0]`).
4. El logotipo se sostiene 13 cuadros en negro y funde 13.

Con logotipo real: `{"type": "image", "src": "logo.png", "h": 0.17, "fade_in": 6, "fade_out": 13}`. Sin él: `{"type": "sting", "pieces": [...]}` con piezas propias. No copies la forma del logotipo del video de referencia.

## Fondos generados

Campo de palabras o fórmulas en 3 capas con paralaje, cian grisáceo `#3a5a6a` al 30–40 %, desenfocadas según la capa: `{"type": "textfield", "words": [...]}`. Sirve de fondo entre planos de archivo.
