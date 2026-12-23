---
name: graficos-contador-marca-datos
description: Úsala para construir por código los gráficos de un video de corte rápido — contador gigante, tablero de fechas, marca que se arma con puntos o se decodifica, título de una palabra con banda de luz, HUD de detección, tablero de datos y cierre de marca — con tamaños y tiempos medidos, en 16:9 y 9:16.
---

# Gráficos: contador, marca y datos

Medidos en `DgseSddIpQy`. Tamaños como fracción del alto del cuadro en 16:9 (del lado corto en 9:16; ver «Formatos»). Tipografía de salida: Montserrat.

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Comprueba tu máquina**: `python3 kit/verificar.py examples/demo-hipercorte` debe terminar en «Todo listo» (su material viene en el repo).
3. **Con tu contenido** cambia textos, clips y tiempos; no cambies tamaños, curvas ni colores de las reglas: son las medidas del video de referencia.
4. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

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

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Se pide con `"w"`/`"h"` (o `"formato": "9:16"`) en el EDL; en los ejemplos, `build_edl.py --formato 9:16`. Los gráficos se miden sobre el **lado corto** (en 16:9 es el alto, como en las tablas de arriba), salvo `title`, que es fracción del alto.

| Gráfico | 9:16 (1080×1920) |
|---|---|
| Contador | Mismo `size` 0.36 → cifra de ~0.27 del ancho de alto; nunca pasa de 0.8 del ancho; la etiqueta va a la derecha si cabe o debajo. `ap_*`: cifra de 0.3 del ancho |
| Tablero de fechas | Dos paneles apilados (mes arriba, día abajo), costura horizontal |
| Marca que se arma / se decodifica | ≤ 0.88–0.92 del ancho; `bt_marca_puntos` a 0.85 y `tarjeta_marca` a 0.63 del ancho asentada |
| Título (`title`) | `size` a la mitad (0.2 → 0.1); si no cabe se reduce a `max_w` 0.94. `fm_bigword` ≤ 0.88 del ancho |
| Barras y HUD | Fracciones del cuadro: en vertical barras en x 0.12–0.6 con base en y 0.76, telemetría arriba (letra 1.3×), `hud` más ancho que alto |
| `hud_cctv`, `tablero_datos` | Caja de 0.5 × 0.3, letra 1.5×, pie dentro del área segura; tablero a escala uniforme centrado en el alto |
| Cierre de marca | `sting` + `title`: `x` 0.17 y 0.28, `size` 0.05. `logo_cierre`: marca 1.9× centrada con el nombre debajo |

Todo texto queda dentro de x 0.07–0.93 e y 0.13–0.76 (área segura de Reels/TikTok/Shorts).

## Fondos generados

Campo de palabras o fórmulas en 3 capas con paralaje, cian grisáceo `#3a5a6a` al 30–40 %, desenfocadas según la capa: `{"type": "textfield", "words": [...]}`. Sirve de fondo entre planos de archivo.
