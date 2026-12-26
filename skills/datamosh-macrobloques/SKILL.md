---
name: datamosh-macrobloques
description: "Úsala para hacer por código datamosh de verdad sobre tomas filmadas: una pieza sin cuadro clave en la que una forma al centro no deja de volverse otra, con vectores acumulados, residuos sobre la imagen equivocada, picaduras de óxido y color profundo que nace de restar tomas (videoclip, visual para música, sueño, apertura); o, con otra escena, como transición en la que una toma se derrite en la siguiente. Lleva candado de destellos. En 16:9 o 9:16. Necesita Python (OpenCV, NumPy, Pillow) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Datamosh por macrobloques

El video se queda sin cuadros completos: solo le llegan movimientos y diferencias, y los aplica sobre la imagen que no era. Nada se borra; todo se va pudriendo encima de lo anterior.

Referencia medida: reel de Instagram `DUS-WOmkWN2` (12 s, 4:3, 30 fps). La partitura completa está en [PARTITURA.md](PARTITURA.md). Solo lo visual: nada de sus tomas ni de sus personas.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Trae el material del ejemplo** (Mixkit, no viene en el repo): `python3 scripts/kit/material.py scripts/examples/datamosh`.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/datamosh`. Debe terminar en «Todo listo».
4. **Con tus tomas**: copia `build_edl.py`, cambia `TOMAS` (dónde está el centro de cada motivo) y `G` (la lista de golpes).
5. **Mira antes de renderizar todo**: `--sheet hoja.jpg --every 8 --escala 0.4`, compárala con `formatos.jpg`, y al final corre `python3 scripts/kit/destellos.py salida.mp4`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Parece un filtro encima de postales | Las tomas no comparten forma | Elige motivos redondos y ponles el centro (`c`) en el mismo punto |
| Es puro ruido y cansa | Ningún motivo dura | Entre ráfaga y ráfaga, sostén uno de 12 a 30 cuadros en modo `toma` o `claro` con picadura de 0.15 a 0.30 |
| Se ven manchas planas, como camuflaje | La toma equivocada es lisa (cielo, tinta) | Pon de equivocada una con textura (corteza, bosque, agua) o baja `parches` |
| Se siente quieto | Golpes demasiado largos | 7 a 11 cambios por segundo en promedio; ráfagas de 1 y 2 cuadros |
| Sale más oscuro de lo que pusiste | El candado de destellos ya gastó el cupo de ese segundo | Aparta el golpe claro en `luz` y sepáralo al menos 0.4 s del anterior |
| En 9:16 el motivo no cabe | La toma es apaisada | `zoom_v` menor de 1: lo que falta se completa en espejo |

## Reglas medidas

1. **Un solo plano, sin cuadro clave.** Cada escena entra encima de la anterior y le deja huecos.
2. **Una cosa redonda al centro**, siempre en el mismo punto: ojo, girasol, hongo, engrane, luna, túnel. El parecido de forma es lo que cuenta la historia.
3. **9 cambios por segundo en promedio** (reel 9.2), repartidos disparejo: 3 por segundo al inicio, hasta 20 en las ráfagas.
4. **Luz 25, contraste 40, saturación 45** (de 100). Es una pieza oscura: lo pálido aparece unas ocho veces en 13 s.
5. **El color sale de restar** una toma de otra. Azul, ladrillo, verde y ocre hondos; nunca un tinte parejo.
6. **Picaduras de varios tamaños**, agrupadas; 15–25 % del cuadro cuando el motivo se lee, 40–50 % en la ráfaga.
7. **Rayitas del códec en una sola dirección por escena**, acostadas o paradas.
8. **Una marca chica al centro que nunca se repone**: el hilo de toda la pieza.
9. **Sin texto.** Si necesitas una frase, va en otra pieza o sobre un plano limpio.
10. **Máximo tres destellos por segundo.** El reel llega a cinco; aquí el candado no lo permite: se cambia dibujo y color con luz parecida.

## Receta

1. Diez a quince tomas de 3–4 s con una forma al centro y texturas distintas; con 720p alcanza, la escena trabaja a 540.
2. Mide el centro del motivo en cada una (`c`; `c_fin` si camina) y ajusta `zoom` para que midan parecido.
3. Escribe los golpes: sostener, romper, ráfaga, sostener. Termina con el mismo motivo del inicio.
4. `python3 build_edl.py` y `python3 ../../kit/proedit.py edl.json salida.mp4 --crf 17`.

## Parámetros de la escena `dm_ruptura` (la pieza completa)

| Clave | Por omisión | Qué hace |
|---|---|---|
| `tomas` | — | `{nombre: {src, in, dur, c, c_fin, zoom, c_v, zoom_v, vel}}`; el clip va y viene, nunca brinca |
| `golpes` | — | `[[cuadro, toma, modo, toma equivocada, picadura]]` |
| modos | — | `resta` y `canal` (oscuros, color hondo), `pliega` (solarizado), `negativo`, `claro` (pálido), `ocre` (apagado), `toma` (casi limpia) |
| `luz` | [] | Cuadros con cupo apartado para subir la luz de golpe |
| `arrastre` | 2.4 | Multiplica los vectores de movimiento |
| `parches` | 0.30 | Parte del cuadro que brinca con la toma equivocada, sobre todo en las orillas |
| `nucleo` | 0.030 | Tamaño de la marca central (0 la quita) |
| `raspa`, `macro`, `semilla` | 1, 8, 1 | Rayado, bloque del vector (px a 540) y variante |

## La otra escena: `dm_toma` (transición)

Una toma se derrite en la siguiente en 30–40 cuadros y luego queda limpia. `src`, `in`, `dur`; `de` {`src`, `t`, `foco`} con la toma que se va; `funde` (cuadros); `animo` [[inicio, fin, fuerza]] para que se vuelva a pegar; `arrastre` 2.2, `deriva` [0, 3], `residuo` 0.65, `bloque` 16, `bandas` 6. Úsala entre dos planos de otra pieza, con al menos 1.5 s de imagen limpia después. Es más suave y no se parece al reel.

El estado se acumula cuadro a cuadro en las dos: un `--still` suelto recalcula desde el principio y sale idéntico.

## Errores comunes

- Usar postales (ciudad, playa, iglesia): se lee la foto, no la transformación.
- Poner la misma duración a todos los golpes: el ojo se acostumbra en dos segundos.
- Subir el ritmo con blanco y negro alternados: lastima y el candado lo va a apagar.
- Juzgar con un cuadro fijo: esto se revisa en movimiento.

## Formatos: 16:9 y 9:16

Los golpes son los mismos; cambia el encuadre. En 9:16 los motivos anchos se abren (`zoom_v` de 0.5 a 0.85) para que el círculo quepa completo.

![16:9 arriba, 9:16 abajo](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/datamosh-macrobloques.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.
