---
name: mundos-de-color
description: "Úsala para montar y etalonar como cine un video de viaje, historia o marca donde cada mundo vive en un solo tono (desierto naranja, ciudad cian, montaña fría) y tiene una persona que se repite a varias escalas: se cruza de un mundo a otro por un gesto igual, la nuca al centro, la cara de lado o la dirección del movimiento. Iguala clips de rodajes distintos a una misma referencia y mide antes y después, protege la piel, borra letreros, agrega halación, grano y viñeta. En 16:9 y 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Mundos de color

El color dice dónde estás y la persona dice por qué te importa. Cada mundo tiene su tono y nadie más lo usa; cada mundo tiene **alguien**, y ese alguien regresa: sus manos, su cara, su cuerpo, un punto en el paisaje. Sin persona, esto es un catálogo de paisajes con filtro.

Para duotono o mapas de degradado usa `look-duotono-por-plano`: aquí la imagen conserva volumen, textura y algo de sus colores propios. La partitura plano por plano del reel está en [PARTITURA.md](PARTITURA.md).

Referencias medidas: reels de Instagram `DUO4SXWDbAk` (desierto, ciudad y montaña, 35 s), `DT-X4RKjBAL` (un solo azul noche, 20 s) y `DWfN83jslVA` (paisajes con una palabra chica al centro, 20 s). Solo lo visual.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/mundos_color`.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/mundos_color`. Debe terminar en «Todo listo».
4. **Mide antes de renderizar**: `python3 scripts/kit/igualar_color.py --edl tu_edl.json --hoja antes_despues.jpg`.
5. **Mira la hoja**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12 --escala 0.4`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| La piel se ve verde o azul | El mundo frío la tiñe | `"piel": 0.5` en ese plano |
| Se ve como filtro plano | `croma` muy baja o `fuerza` de más | Sube `croma` a .5 o usa `"fuerza": 0.8` |
| Un clip no alcanza a los demás | Su luz es muy distinta (neón, sol de frente) | Míralo en la tabla; cambia de clip o ajusta `grado` solo en ese plano |
| Cielo o arena con escalones o cuadritos | Material muy comprimido y luz abierta de más | `"alisa": 5` en ese plano |
| Se ve una marca | El clip la trae | `borra`: [[segundo, x, y, medio ancho, medio alto]] siguiendo el letrero |
| El salto por forma no se siente | `a` o `b` no caen en la forma | Mide los puntos sobre el último cuadro que sale y el primero que entra |

## Qué hace el etalonaje (en este orden)

1. **Mide** tres cuadros del clip: percentiles 2, 50 y 98 de la luz y el tinte en sombras, medios y luces.
2. **Exposición y curva**: lleva esos tres puntos a los del mundo, sin quiebres. Ahí se fijan negros levantados u hondos.
3. **Balance y tono**: quita el tinte propio del clip y pone el del mundo por zonas; de sus colores sobrevive `croma`.
4. **Piel** (opcional) conserva su calidez.
5. **Halación** roja naranja solo en las luces altas.
6. **Grano y viñeta** en `finish`.

| Mundo | Luz p2 / p50 / p98 | Tono (a, b de Lab; 128 = neutro) sombras · medios · luces | `croma` |
|---|---|---|---|
| `desierto` | 6 / 94 / 222 | 144,146 · 161,175 · 149,175 | .55 |
| `ciudad` | 9 / 68 / 238 | 126,127 · 106,118 · 101,115 | .30 |
| `montana` | 10 / 92 / 222 | 125,128 · 124,120 · 121,113 | .66 |
| `camino` | 22 / 122 / 230 | 125,127 · 129,141 · 129,140 | .92 |

Están tomados del reel, mundo por mundo. Dos cosas que no se ven a simple vista: el naranja bueno tira a **rojo** (a tan alto como b); si solo subes el amarillo se ve sepia. Y la montaña **no** se tiñe de azul: solo el cielo y la nieve; la roca, la piel y la playera conservan su color.

En el ejemplo, la distancia media a la referencia baja de **30.7 de luz y 36.5 de tono** a **5.3 y 4.5** (tabla de `igualar_color.py`).

**Con tu propia referencia**: `python3 scripts/kit/igualar_color.py --ref fotograma.jpg clip1.mp4 clip2.mp4` imprime el bloque `"grado"` para pegar en cada plano.

## El ejemplo (18.5 s, 24 fps): «Agarrarse»

Tres personas que se agarran de algo: quien maneja (sombrero, desierto), quien va en moto (casco, ciudad), quien escala (playera blanca, montaña). 27 planos, sin texto.

| Cuadros | Qué une los planos |
|---|---|
| 0–102 | **La mano**: volante → manubrio → roca; y se abre al cuerpo entero contra el cielo |
| 103–150 | **La nuca al centro**: casco → sombrero → casco más cerca |
| 151–201 | **La cara de lado**: visera → perfil bajo el ala → rostro sobre la roca |
| 202–288 | **La dirección**: el coche, la moto y otra vez el coche van a la derecha; quien escala se balancea al revés (dos látigos de 5 cuadros) |
| 289–323 | Ráfaga de manos: 7 planos de 5 cuadros, un mundo cada uno |
| 324–372 | Las tres nucas, una por mundo |
| 373–442 | Lo lejos: el coche en su polvo y una mota blanca en la pared |

| Medida | Reel completo | Ejemplo |
|---|---|---|
| cambios bruscos por segundo | 1.95 | 1.84 |
| luz · contraste · saturación | 35 · 58 · 54 | 31 · 57 · 54 |
| calidez | +15 | +9 |

## Reglas

1. **Una persona por mundo**, reconocible por una prenda o un objeto (sombrero, casco, playera blanca), siempre el mismo.
2. **Tres o cuatro escalas de esa persona**: manos, cara o nuca, cuerpo entero, punto en el paisaje. Si solo tienes una escala, cambia de clip.
3. **Regresa a cada mundo de 6 a 9 veces.** Planos de 13 a 36 cuadros (reel: 1.1 s de promedio) y una ráfaga de 5 cuadros por plano.
4. **Para cruzar de mundo, algo coincide**: el mismo gesto, el mismo lugar en el cuadro o la misma dirección. El corte es seco; el látigo, solo donde ya había movimiento.
5. **Un tono por mundo** y máximo cuatro mundos. El más cálido se lleva la mitad del tiempo.
6. **Sin texto.** Si lo necesitas, una frase entera y legible, no palabra por palabra sobre el paisaje.
7. Cierra abriendo: del rostro al punto más chico.

```json
{"scene": "mu_toma", "src": "src/c_lado.mp4", "mundo": "ciudad", "in": 0.85, "dur": 16, "foco": [0.52, 0.5], "zoom": [1.04, 1.12], "look": "none",
 "borra": [[0.83, 0.510, 0.163, 0.046, 0.062], [1.58, 0.512, 0.241, 0.046, 0.062]]}
```

## Receta con tu tema
1. Divide la historia en 3 lugares o estados de ánimo y asigna un mundo a cada uno.
2. Junta 2–3 clips por mundo; busca en cada orilla una forma o un movimiento que se repita.
3. Corre `igualar_color.py` y revisa la hoja antes | después.
4. Coloca los puntos de `mu_empate` mirando los dos cuadros que se tocan.
5. Renderiza una vez: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

El motor entrega sin audio: un ambiente distinto por mundo y un golpe grave en cada salto (`diseno-sonoro-partitura`).

## Errores comunes
- Teñir sin igualar: cada clip queda de un azul distinto.
- Dos mundos vecinos con la misma luz: el salto se pierde.
- Halación alta con texto blanco encima: se empasta.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`. Cada plano tiene su `foco` y cada salto sus puntos `a` y `b` por formato (`v(h, v)`): en vertical la forma cae en otro lugar.

![Los dos formatos](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/mundos-de-color.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.
