---
name: camara-virtual-y-tarjetas
description: Úsala para dar movimiento por código a fotos, documentos y capturas de pantalla (cámara virtual con empujes medidos, inclinación 3D y foco selectivo), y para montar tarjetas flotantes, muro de tarjetas, pantalla partida, ventana 4:3 y tarjeta con esquinas en videos de corte rápido, en 16:9 y 9:16.
---

# Cámara virtual y tarjetas

Regla que más cambia el resultado: **el video real casi no se mueve** (escala acumulada 0.99–1.03). Todo el movimiento de cámara va sobre gráficos, fotos y capturas. Medido en `DgseSddIpQy`.

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Comprueba tu máquina**: `python3 kit/verificar.py examples/demo-hipercorte` debe terminar en «Todo listo» (su material viene en el repo).
3. **Con tu contenido** cambia textos, clips y tiempos; no cambies tamaños, curvas ni colores de las reglas: son las medidas del video de referencia.
4. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

## Material fijo: nunca plano

| Material | Tratamiento | EDL |
|---|---|---|
| Foto o retrato | Empuje lento 0.3–0.5 %/cuadro, o zambullida exponencial | `"cam":{"s":[1,1.08]}` |
| Documento o captura | Plano inclinado en negro `#000106`, foco en una franja, look azul petróleo | `"cam":{"s":[1.1,1.25],"rx":[-28,-22],"rz":[-8,-6]}, "fx":{"dof":{"strength":1.2}}` |
| Macro (billete, papel) | Deslizamiento diagonal rápido ~40 px/cuadro + 1°/cuadro, 6–8 cuadros | `"cam":{"s":1.3,"x":[-0.05,0.05],"rz":[-6,-2]}, "fx":{"mblur":0.012}` |

Curvas medidas para la cámara sobre una página:
- Entrada: +9 % en el primer cuadro y asienta en ~9 cuadros (`ease: out_expo`).
- Empuje que acelera hasta +8 %/cuadro (`in_expo`) y corta a negro 1 cuadro.
- Retroceso que acelera hasta −5 %/cuadro.
- Latigazo de 4 cuadros con giro `ry` −20° y desenfoque; después queda girada 15–20°.
- El contenido de la página cambia por corte seco **mientras la cámara sigue**: parte el plano en dos con la misma curva.
- Cadencia escalonada en secciones de capturas: `"step": 4` (se repite 1 de cada 4 cuadros, ~18 fps).

## Tarjetas flotantes

Tres tarjetas de 45–55 % del ancho sobre un fondo oscuro que gira. Entran giradas −14° y asientan en −6° en ~8 cuadros; bordes rectos, sombra suave. Después la cámara empuja hacia la que importa y se corta a esa captura a pantalla completa.

```json
"cards": [
  {"src": "a.mp4", "w": 0.46, "x": -0.22, "y": -0.2, "rz": [-14, -6], "look": "night"},
  {"src": "b.png", "w": 0.46, "x": 0.24, "y": -0.12, "rz": [-14, -6], "start": 1},
  {"src": "c.png", "w": 0.50, "x": 0.0, "y": 0.3, "rz": [-14, -6], "start": 2}
]
```
Tarjeta luminosa de apertura: una sola, sin borde ni sombra, que crece 2.3× en 1 s sobre un campo de palabras o fórmulas desenfocadas (`gfx textfield`), con el título a la izquierda.

## Muro de tarjetas con retroceso

~25 imágenes en 3 profundidades, sin borde, huecos `#0b0a0c`. La cámara retrocede de 1 a 0.22 en ~15 cuadros, casi todo en 8, con desenfoque radial y las cercanas fuera de foco. `"wall": {"srcs": [...], "n": 25, "frames": 16}`.

## Pantalla partida

Dos retratos a media pantalla, divisor claro de ~4 px. Aparece desde debajo de una retícula de losetas. `"split": [{...}, {...}], "gap": 0.004`. Encima puede ir un título de una palabra (Bold, altura de x 9 % del alto, línea base al 58.6 %) que sobrevive al corte siguiente.

## Ventana 4:3

Para un tramo de «archivo»: 1 cuadro de negro, luego la ventana 4:3 al 84 % del alto se llena por losetas cuadradas en orden de lectura y se mantiene ~3 s con planos 4:3 de bordes difuminados. El primero entra deslizándose 170 px en 8 cuadros (`tin slide`). `"window": {"ar": 1.333, "h": 0.84, "grid": [4,3]}`.

## Tarjeta con esquinas

El plano completo se encoge a 0.47 (cada cuadro recorre 40 % de lo que falta) y aparecen cuatro cuadritos gris claro de 27 px en las esquinas. Dentro, el contenido cambia por corte seco. `"cam": {"s": [1, 0.47], "ease": "out_expo"}, "gfx": [{"type": "corners", "start": 8}]`. Suele llevar barrido vertical de luces 3–5 cuadros: `"fx": {"vsmear": [2, 7]}`.

## Otros

- Ventana poligonal: `"fx": {"matte": [[.42,0],[1,0],[1,.78],[.62,.9],[.36,.62],[.3,.2]]}`; los bordes derivan unos píxeles.
- Archivo con ojo de pez: `"fx": {"barrel": 0.15}` + look `bw`.
- Cabezas recortadas sobre muro duotono: recorte con alfa (rembg o similar) en escala de grises, suben desde abajo con desenfoque y un cuadro de corte horizontal desplazado. Pásalas como PNG con `gfx image`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Se pide con `"w"`/`"h"` (1920×1080 o 1080×1920) o `"formato"` en el EDL; en los ejemplos, `build_edl.py --formato 9:16` escribe `edl_916.json`.

| Recurso | 16:9 | 9:16 |
|---|---|---|
| Cámara sobre material 16:9 | `cam.x` tal cual | El material se recorta al centro (3.16× más ancho que el cuadro): multiplica `cam.x` por 3.16 para conservar el sujeto |
| Tarjetas flotantes | `w` 0.46–0.5, repartidas a los lados | `w` 0.62–0.72, repartidas a lo alto (`y` −0.27 … 0.2), `x` ±0.13 |
| Muro de tarjetas (`wall`) | tarjetas de 0.43 del ancho | tarjetas de 0.7 del ancho y filas a su altura (solo); `muro_tarjetas` usa 7 columnas y retrocede a 0.4 |
| Pantalla partida | dos columnas, divisor vertical | dos filas, divisor horizontal (solo; `"split_dir"` lo fuerza) |
| Ventana 4:3 | `{"ar": 1.333, "h": 0.84}` | `{"ar": 0.8, "h": 0.6}` (4:5 de 0.85 del ancho); `ventana_losetas` pasa a 3:4 con losetas 3×4 |
| Tarjeta con esquinas | 0.47 del ancho, 902×640 | `fm_card`: 4:5 de 0.8 del ancho; esquinas de 27 px |
| Pantalla virtual 3D | reproductor 0.36–1.05 del ancho | 0.61–1.15 del ancho, centrado; HUD de cámara más corto |

Las inclinaciones (`rx`, `ry`, `rz`), los empujes y el foco selectivo no dependen del formato. En vertical deja el texto de las tarjetas dentro de x 0.07–0.93 e y 0.13–0.76.

## Errores ya vistos

- Mover o hacer zoom al video real: se ve amateur. Déjalo quieto y corta.
- Captura de pantalla plana y centrada: siempre inclinada, con foco selectivo y viñeta.
- Empujes lineales: usa `in_expo` para zambullir y `out_expo` para aterrizar.
