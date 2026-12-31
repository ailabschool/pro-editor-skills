---
name: interrupcion-aviso-y-cargos
description: "Úsala para romper por código el tono de un video serio con una interrupción: la señal se cae, entran barras de color y un aviso institucional por tarjetas que presenta a otra voz, o una lista de cargos que rueda como créditos junto a un retrato fijo; en 9:16 o 16:9, sin destellos peligrosos. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Interrupción: aviso y cargos

Dos piezas para cambiar de tono a medio video. Un retrato largo se cae cuando todo pesa igual; una interrupción bien puesta despierta y deja que lo siguiente vuelva a pegar.

| Pieza | Qué se ve | Úsala para |
|---|---|---|
| `pj_aviso` | La señal se rompe, barras de color, aviso por tarjetas y un sello | Dar paso a otra voz: un diálogo de otra obra, un experto, un giro |
| `pj_cargos` | Retrato fijo con un rótulo; al lado rueda una lista absurda y seria a la vez | Enumerar defectos, acusaciones o pretextos sin leerlos uno por uno |

```json
{"scene": "pj_aviso", "dur": 132, "clean": true, "caida": 6, "barras": 14, "tarjetas": [
  {"lineas": [["INTERRUMPIMOS", 1.0], ["SU TRISTEZA", 0.9], ["HABITUAL", 1.35]], "en": 20, "rotulo": "AVISO"},
  {"lineas": [["PARA AVISARLE", 0.95], ["QUE LE ROBARON", 0.82]], "en": 66, "sello": "EL TREN", "sello_en": 84}]}
```

## Dónde se midió
| Pieza | Episodio y segundos | Qué sigue |
|---|---|---|
| Aviso | Thor 83.2–88.7 | Entra un personaje de otra serie y le contesta al retrato hasta el 118 |
| Cargos | Mob 22.8–30.2 | «Pero es una gran persona»: la lista prepara el giro |

## Medidas
- **Aviso** (Thor, 30 cuadros por segundo): 0.2 s de señal rota, 0.5 s de barras con letrero, 2.2 s de la primera tarjeta, 1.4 s de la segunda sin sello y 0.9 s con él. Rayas inclinadas arriba y abajo a 0.27 y 0.73 del alto, esquinas grises y una banda de luz muy baja que cruza.
- **Cargos** (Mob): retrato de 0.35 del ancho a la izquierda; lista centrada en la mitad derecha, letra chica (0.03–0.036 del ancho), 7.4 s de principio a fin.

## Reglas
- **Una interrupción por video.** Va después de la parte más triste o más densa, nunca en los primeros 20 s.
- El aviso promete algo: lo que entra después tiene que valer la espera.
- La lista mezcla verdad y broma; el último cargo es el que cambia el sentido, y se queda al centro.
- No todos leerán la lista completa. Lo que importa para entender la historia se dice en la voz.
- **Destellos:** la señal rota cambia cada 3 cuadros y no pasa por blanco. En el ejemplo, `kit/destellos.py` mide 1 destello en el peor segundo. Si alargas `caida`, vuelve a medir.
- Usa un sello propio; no pongas el logotipo de una empresa o de una serie como si el aviso fuera suyo.

## Parámetros
| Pieza | Claves |
|---|---|
| `pj_aviso` | `caida`, `barras`, `letrero`, `carta` (7 colores), `tarjetas` [`lineas` [[texto, escala]], `en`, `rotulo`, `sello`, `sello_en`], `acento` |
| `pj_cargos` | `src`, `foco`, `zoom`, `rotulo`, `lista`, `marca` (cuáles van en acento), `alto`, `reposo` (cuadros quietos al final) |

**Formatos.** En 16:9 el retrato crece a 0.62 del alto y la lista corre a su derecha; el aviso conserva su composición centrada.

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
