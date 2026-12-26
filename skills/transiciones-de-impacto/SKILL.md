---
name: transiciones-de-impacto
description: Úsala para elegir, programar o revisar transiciones y acentos de corte rápido por código — cuadro blanco, negativo, retícula de losetas 8×4, empuje exponencial, inserciones de 1–2 cuadros, pixelado, tinta, barrido — con los valores medidos cuadro por cuadro, en 16:9 y 9:16.
---

# Transiciones de impacto

Regla base: **todo es corte seco**. Lo que sigue son recursos que marcan un cambio de sección cada 1.5–3 s; nunca más de 3 cuadros de destello seguidos. Valores medidos en `DgseSddIpQy`.

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 kit/material.py examples/hipercorte_tecnicas`. La carta, la tabla y el satélite ya vienen; los clips de Coverr se bajan porque su licencia no permite repartirlos sueltos.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/hipercorte_tecnicas` debe terminar en «Todo listo».
4. **Parte del ejemplo de esta skill**: `examples/hipercorte_tecnicas/edl_transiciones_169.json` y `edl_transiciones_916.json`; los escribe `build_edl.py --cual transiciones`. Cambia material, textos y tiempos; deja tamaños y curvas.
5. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12 --escala 0.4`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

## El ejemplo, corte por corte (8.6 s)

«Rema, rema, ya viene, no lo pienses… ahora, y otra vez». Cada corte pega distinto y aprieta hasta la ola.

| Segundo | De → a | Recurso |
|---|---|---|
| 0.7 | Rema → rema desde arriba | Negativo a caballo del corte: `inv_tail` + `inv_head` |
| 1.0–1.4 | Mar oscuro → ola | Losetas que entran (`tiles_in`) y salen (`tiles` `cream`) |
| 2.1 | Ola → rostro | Blanco + negativo, un cuadro cada uno |
| 2.7–3.5 | Ola → espuma | Zambullida `in_expo` y aterrizaje `out_expo` |
| 4.0 | Espuma → 12 tomas | Tinta y ráfaga de un cuadro por toma, todas en la misma tinta |
| 4.5 | Ráfaga → el tubo | Blanco; la palabra «ahora» cae aquí |
| 5.7 | Tubo → salto | Tinta a negro, 2 cuadros de negro y `blurfade` |
| 6.6–7.3 | Salto → silueta → playa | Corte seco, `pixel` y barrido `streak` de 1 cuadro |

El orden importa: primero golpes cortos, luego el empuje largo, luego la ráfaga y al final un plano que respira.

## Tabla de decisión

| Quiero… | Recurso | EDL |
|---|---|---|
| Abrir una frase nueva con golpe | Blanco 1 cuadro + negativo 1 cuadro del plano entrante | `"accent": ["white","invert"]` |
| Golpe más corto | Solo negativo total 1 cuadro | `"accent": ["invert"]` |
| Unir dos planos por contraste de color | Negativo solo del material: 1 cuadro antes del corte y 1–4 después | `fx.inv_tail: 1` en A, `fx.inv_head: 1` en B |
| Cambio de sección grande | Negativo → gris liso `#cbc7c8` → negro, 1 cuadro cada uno | `"accent": ["invert","grey","black"]` |
| Cambio de mundo (de datos a espacio, etc.) | Retícula de losetas | abajo |
| Zambullirse en un detalle | Empuje exponencial con desenfoque radial | abajo |
| Energía entre planos sin relación | Inserción de 1–2 cuadros de textura abstracta | un plano de `dur` 1–2 |
| Salir de un plano oscuro | Tinta a negro en 4 cuadros + 2 de negro | `"tout": {"type":"ink","frames":4}` |
| Pasar de un objeto a otro parecido | Disolvencia con desenfoque, 4 cuadros | `"tin": {"type":"blurfade","frames":4}` |
| Cortar a un gráfico | Barrido horizontal de 1 cuadro (~150 px) | `"tin": {"type":"streak","frames":1}` |
| Romper un plano de siluetas | Pixelado: mosaico 128 px → negativo → 50 % negativo → mosaico 16 px → limpio | `"tout": {"type":"pixel"}` |
| Antes de cortar a oscuro | Rampa de exposición y 2 cuadros sobreexpuestos | `fx.gain [0.2,1]`, `fx.blowout 2` |

## Destello blanco y negativo

- Blanco: `#fdfdfd`, 1 cuadro, cubre también el subtítulo. Sin rampa.
- Negativo que sigue: `255 − cuadro` ya etalonado y levantado (×0.85 + 40). El azul petróleo se vuelve salmón.
- Frecuencia: uno cada ~6 s, siempre al arrancar una frase.

## Retícula de losetas (la firma del estilo)

Siempre **8 columnas × 4 filas**, losetas de 239.5 × 269.5 px en 1916×1078, costuras oscuras de 1–2 px, color plano `#b7b6af`–`#bbb9b3` ya en pantalla; en el EDL pide `#8f8d86`, porque el acabado lo aclara. La viñeta general va **encima** de las losetas.

| Modo | Qué hace | Cuadros | EDL |
|---|---|---|---|
| `cream` | Losetas tapan el plano entrante y se abren al azar, centro primero; cada una 100 % → 40 % → fuera; en el cuadro 2 todas bajan a 62 % | 6 | `"tin":{"type":"tiles","frames":6,"mode":"cream"}` |
| Entrada + salida | Entran sobre el plano saliente hasta ~85 % (4, 14, 20, 27 de 32; nunca 100 %), 1–2 cuadros de espera, corte debajo, las que quedan bajan a 55 % y se van en 4–5 cuadros | 4+2 / 5 | `"tout":{"type":"tiles_in","frames":6}` en A + `"tin":{"type":"tiles","mode":"cream","frames":5,"alpha":0.55,"open0":0.3}` en B |
| `black` | El plano aparece por losetas sobre negro, de golpe (6, 25, 25, 28, 32) y las costuras se quedan | 5 | `"mode":"black","seams":0.3` |
| `swap` | Mismo clip pasa a su versión regraduada por losetas, centro primero | 3 | `"mode":"swap"` |
| `read` | 4×3 losetas cuadradas llenan una ventana 4:3 en orden de lectura, ~1 por cuadro, con líneas blancas al 45 % | 11 | `"window":{"ar":1.333,"h":0.84,"grid":[4,3]}`, `"tin":{"type":"tiles","mode":"read","frames":11}` |

Una palabra nueva del subtítulo cae en el primer cuadro de la retícula o en el corte de debajo.

## Empuje exponencial

- Zambullida: escala por cuadro 1.05 → 1.39 en ~12 cuadros (acelera), giro que crece +1°/cuadro² hasta 8°/cuadro, desenfoque radial proporcional. `"cam":{"s":[1.14,7],"rz":[0,30],"ease":"in_expo"}`.
- Aterrizaje sobre textura: empieza a ≥1.39 por cuadro y frena (1.31, 1.27, 1.22, 1.19). `"cam":{"s":[1,4.5],"ease":"out_expo"}`.
- Antes del aterrizaje: 20 cuadros casi quietos y oscuros. Sin ese respiro el empuje no pega.
- Salto de escala de 1 cuadro (+13–14 %) dentro del mismo plano = corte hacia dentro sin cambiar de fuente.

## Ráfaga de un cuadro por clip

12–16 clips, 1 cuadro cada uno, sin transición, todos llevados al mismo look. Cada uno con una etiqueta mono `\ nombre-de-archivo \` al 60 % detrás del subtítulo. `"burst":[...], "tags":[...]`.

## Corte por coincidencia de círculos

Un aro fijo (ocular) y dentro una imagen circular distinta por cuadro (12), con la abertura cerrándose de 77 % a 59 % del alto con ease-out; se sostiene 6 cuadros en la última y sale hacia abajo. `"burst":[...]`, `"fx":{"iris":[0.77,0.585]}`. Elige imágenes cuyo círculo principal llene la abertura.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/transiciones-de-impacto.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos de `edl_transiciones_169.json`; abajo, los mismos en `edl_transiciones_916.json`. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Las transiciones se piden igual en los dos formatos (`"w"`/`"h"` o `"formato"` en el EDL; `build_edl.py --formato 9:16` en los ejemplos). Lo que cambia en vertical:

- **Retícula de losetas:** 8×4 se voltea a 4×8 para que las losetas sigan casi cuadradas (270×240 px en vez de 240×270). Vale para `tin.tiles` (`cream`, `black`, `swap`), `tout.tiles_in`, las costuras (`seams`), `glitch` (10×6 → 6×10) y el gráfico `grid`. `"fijo": true` conserva la retícula escrita.
- **Lectura por losetas en ventana** (`tiles` modo `read` + `window.grid`): la ventana conserva su proporción; en 9:16 usa ventana 4:5 (`"ar": 0.8, "h": 0.6`) con `grid` `[3, 4]` y `tin` con `"cols": 3, "rows": 4`.
- **Iris / ocular:** el radio de `fx.iris` es fracción del lado corto (en 16:9 es el alto, como siempre); `fm_ocular` mide su apertura sobre el lado largo y se ve arriba y abajo.
- **Barrido, deslizamiento y separación RGB** (`streak`, `slide`, `rgb`) van en píxeles: los mismos valores sirven; en vertical 150 px es 14 % del ancho en vez de 8 %, baja a ~100 si se ve brusco.
- **Blanco, negativo, tinta, pixelado y empuje exponencial** no dependen del formato.
- Los acentos caen igual sobre el subtítulo: en vertical la frase puede ir en dos renglones y el negativo la incluye completa.

## Errores ya vistos

- Fundidos cruzados largos: el estilo no tiene ninguno de más de 4 cuadros.
- Invertir el subtítulo en el negativo «solo material»: debe quedarse blanco.
- Losetas que tapan el 100 %: deja 4–6 huecos.
- Repetir el mismo recurso dos veces seguidas.
- Usar todos los recursos en cada video: el ejemplo los junta para enseñarlos. En uno real, uno cada 1.5–3 s.

## Qué cambió en esta versión
- Ejemplo propio con clips modernos de mar; antes mostraba cuadros de la demo en blanco y negro.
- Las losetas pasan de crema amarillento a gris, como en el reel.
