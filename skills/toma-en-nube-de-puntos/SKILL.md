---
name: toma-en-nube-de-puntos
description: "Úsala para convertir por código una toma filmada en un relieve 3D de bloques que flota en negro: el piso se rompe en ladrillos que vienen hacia la cámara, las orillas se enroscan, el sujeto (moto, coche, animal, persona) cruza entero y nítido, y la cámara lo rodea mientras el video sigue corriendo adentro. Para vehículos, deporte, viajes, «así lo reconstruyo» y aperturas. En 16:9 o 9:16. No usa modelos pesados de profundidad. Necesita Python (OpenCV, NumPy, Pillow, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Toma en nube de puntos

La toma de siempre, pero con volumen y con huecos. El fondo queda como una pantalla nítida, el sujeto pasa completo y lo cercano se rompe en ladrillos que vienen hacia quien mira.

Referencia medida: reel de Instagram `DUhlj2dkdyr` (9 s, 16:9). La partitura completa está en [PARTITURA.md](PARTITURA.md). Solo lo visual: nada de sus tomas ni de sus personas.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Trae el material del ejemplo** (Mixkit, no viene en el repo): `python3 scripts/kit/material.py scripts/examples/nube_puntos`.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/nube_puntos`. Debe terminar en «Todo listo».
4. **Con tu toma**: copia `build_edl.py`, cambia `src`, mide `horizonte` (altura de 0 a 1 donde el piso toca el fondo, ya dentro del recorte) y `sigue` (la caja del sujeto cada medio segundo, sobre la toma entera). Son los dos datos que no se pueden adivinar.
5. **Mira antes de renderizar todo**: `--still 50 a.png` en 3 o 4 momentos por plano, sobre todo el primero y el último.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| El sujeto tapa el cuadro o sale cortado | Toma cerrada | Busca una toma con el sujeto **completo, a distancia y moviéndose de lado**; baja `acerca` |
| Una rueda o un brazo se queda pegado al fondo | La caja no lo cubre o se parece al piso | Agranda `sigue` 3–5 % por lado; baja `despega` (30) |
| Se vienen pedazos de nube con el sujeto | Cielo con textura | Sube `despega` a 70–80 |
| Se lee una segunda silueta detrás | Relleno difuminado | `relleno: "renglon"` (continúa cielo, horizonte y piso) |
| El piso son rayitas sueltas | Alto de bloque fijo | `ladrillo: true` y `junta` 0.40–0.50 |
| El piso «se dobla» sobre el sujeto o la pared | `horizonte` demasiado arriba | Súbelo en número hasta donde de verdad empieza el piso |
| Todo se ve beige y lavado | Piso tan claro como el cielo | `look` con el piso frío y oscuro y el cielo claro, como `OCASO` del ejemplo |
| La sierra o las nubes salen como columnas | `umbral_col` bajo | 90 o más |

## Reglas medidas

1. **Negro puro alrededor**, del 45 al 62 % del cuadro. Luz media 15–20 de 100 y contraste arriba de 60.
2. **El sujeto no se rompe** (`nitido: true`). Se rompen el piso y las orillas.
3. **Junto a la pared el piso es liso**; los ladrillos se separan del tercio de abajo hacia el frente (`curva: 1.9`).
4. **Orillas enroscadas y lomas** (`rollo: 0.55`, `ondas: 0.10`): el error de profundidad es lo que vende el volumen.
5. **Cámara con arrojo**: 50–58° de giro en 4 s, de 4 a 16° desde arriba, 2–3° de ladeo, y la ventana cambia de tamaño (0.6 a 1.2) y de lugar (centro entre 0.38 y 0.62). Siempre en una sola curva, sin frenar en medio.
6. **Descentrado**: solo pasa por el centro de camino a otro lado.
7. **Planos de 4 a 4.5 s** con corte seco.
8. **Sin texto**: la referencia no lleva y en la prueba estorbaba; el negro es parte de la imagen. Si la pieza lo exige, chico y arriba (y 0.10 en 16:9, 0.165 en 9:16).

## Receta

1. Tres tomas con **piso visible** y un sujeto que cruza o se acerca: moto, coche, bici, caballo.
2. Anota la caja del sujeto cada 0.5 s en `sigue` y el horizonte.
3. Escribe `rodea` con 4 puntos; el siguiente plano arranca del lado en que terminó el anterior.
4. `python3 build_edl.py` y `python3 ../../kit/proedit.py edl.json salida.mp4 --crf 17`.

## Parámetros de la escena `np_relieve`

| Clave | Por omisión | Qué hace |
|---|---|---|
| `src`, `in`, `speed`, `dur` | — | La toma filmada |
| `horizonte` (`_v`) | 0.55 | Donde empieza el piso, dentro del recorte |
| `piso`, `curva` | 0.85, 1.15 | Cuánto avanza hacia la cámara y qué tan tarde se levanta (ejemplo: 1.5 y 1.9) |
| `sigue` | — | `[[segundo, x0, y0, x1, y1]…]` caja que camina con el sujeto, en fracción de la toma entera |
| `nitido`, `relleno`, `despega`, `desnivel` | no, —, 30, 0.02 | Sujeto entero; `"renglon"`; diferencia mínima con el fondo; cuánto puede subir el horizonte de un lado al otro (0.10 con sierra) |
| `rollo`, `ondas` | 0, 0 | Orillas enroscadas y lomas del piso |
| `rodea` (`_v`) | — | `[[cuadro, yaw, pitch, acerca, cx, cy, ladeo]…]`; si falta se usan `yaw`, `pitch`, `acerca` |
| `ladrillo`, `junta`, `celda`, `grumo` | no, 0.52, 7, 0.05 | Forma del ladrillo |
| `luz`, `luz_suj` | 1, 1 | Brillo del piso y del sujeto |
| `columnas`, `umbral_col` | 0.30, 28 | Cuánto sale lo que no es cielo y cuán oscuro debe ser |
| `mate`, `cajas`, `prof` | — | `"persona"`, cajas fijas para GrabCut, o tu mapa de profundidad (blanco = cerca) |
| `foco`, `foco_fin`, `zoom`, `aspecto` (`_v`) | centro, —, 1, 16:9 (0.9) | Encuadre de la toma dentro del relieve |
| `ancho`, `cy`, `dist` | 0.66, 0.5, 2.5 | Tamaño, altura y distancia |
| `arma`, `deshace` | 0, — | Cuadros para levantarse; `[inicio, fin]` para caerse en puntos (el reel no los usa) |

## Errores comunes

- Persona de medio cuerpo tapando el cuadro: no hay piso, ni distancia, ni volumen.
- Girar de más de 30° a un lado: aparecen los huecos de lo que la cámara nunca filmó.
- Usar una toma sin piso (retrato, interior con mesa): no hay relieve que mostrar.
- Cortar antes de 3 s: parece un efecto de transición.

## Formatos: 16:9 y 9:16

En 9:16 la toma se recorta casi cuadrada (`aspecto_v` de 1.1 a 1.5: el sujeto nunca debe tocar las dos orillas, o el fondo no tiene de dónde continuarse), `foco_v` y `foco_v_fin` persiguen al sujeto y `rodea_v` gira un poco menos; el piso roto llena la mitad de abajo.

![16:9 arriba, 9:16 abajo](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/toma-en-nube-de-puntos.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.
