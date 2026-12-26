---
name: deporte-monocromo-un-acento
description: "Úsala para editar por código una pieza deportiva o de lanzamiento gráfica: persona entera recortada, negra y brillante, sobre blanco o negro puros, con una cancha o pista dibujada por código que se curva como forma abstracta, ráfagas de 3 cuadros, polvo que arma el cuerpo, vista aérea con sombras y UN solo objeto que se enciende en rojo con un recuadro fino (balón, lentes, tenis). En 16:9 y 9:16. Necesita Python (OpenCV, Pillow, NumPy; onnxruntime para recortar) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Deporte en monocromo con un solo acento

No es un filtro de blanco y negro sobre una toma de gimnasio: es **gráfica**. Se tira el lugar, se queda el cuerpo como mancha negra con brillos, y el fondo pasa a ser una forma. En ese cuadro casi vacío, lo único con color es el objeto que importa.

Referencia principal: reel de Instagram `DW1PgfRCHu6` (21.6 s), plano por plano en [PARTITURA.md](PARTITURA.md). También se midieron `DUiRlnuFXPC` y `DXPE1KbCEXl`. Solo lo visual.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow onnxruntime` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/monocromo_acento` baja los clips de Mixkit y calcula los recortes (la primera vez baja un modelo de 176 MB; varios minutos de cálculo).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/monocromo_acento`. Debe terminar en «Todo listo».
4. **Con tu contenido**: copia la carpeta del ejemplo; cambia clips, `foco`, `en`, `alto` y la palabra final.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 8 --escala 0.4`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| El objeto no se pinta o brinca | El color no alcanza (sombra, contraluz) | Pon 5–20 claves a ojo en `balon_claves.json`; el script las afina con el borde |
| Se pintan de rojo los dedos | Piel tan saturada como el objeto | Sube el corte de saturación en `_solo_balon` o usa una toma con más luz |
| Piel gris, sin brillo | Curva floja | `niveles` [.12, .68, 1.32, .9]: negro alto, blanco bajo, relieve .8–.9 |
| Brazos que desaparecen en el blanco | Toma con sol de frente | Baja a [.08, 1.15, 1.35, .5] en ese plano |
| Letreros en ropa u objeto | Marcas de fábrica | `liso` + `letras` (objeto), `apaga` (franja), `funde` (sobre tela) |
| La figura se pierde en la cancha negra | Negro sobre negro | `piso` .9–1.0 y que medio cuerpo caiga sobre el blanco |
| Demasiados destellos | Blanco y negro alternados | En la ráfaga todas las vistas llevan la misma cantidad de negro; mide con `kit/destellos.py` |

## Reglas medidas

1. **Blanco 241–250 y negro 5–6, neutros.** Nada de sepia (calidez del reel: +1).
2. **El cuerpo entero mide 80–95 % del alto** y menos de la mitad del ancho. Lo demás, vacío. Contra eso, macros que llenan todo.
3. **Un solo rojo** (`#e2231a`) en menos del 5 % del cuadro. Llega tarde: el objeto pasa dos segundos en negro con el recuadro encima antes de encenderse. Fuera de ahí, el rojo solo sale en golpes de 2 a 4 cuadros.
4. **Ráfaga de 3 cuadros por vista**: el primero nítido, los otros dos con empuje de 1.23× a 1.46× y desenfoque radial. Nueve vistas seguidas, ninguna repetida.
5. **Tres ritmos**: ráfaga (3 cuadros), brincos de pose (5–7) y planos quietos (17–48). El quieto va después de la ráfaga.
6. **El fondo cambia de blanco a negro con un pretexto**: polvo, objeto solo en lo negro, noche, negativo. No como parpadeo.
7. **La forma grande no es la cancha real**: se dobla (`rampa`), se recorta en círculo (`disco`) o se ve desde arriba. Líneas con pintura gastada y asfalto con grano; sin eso se ve de juguete.
8. **Una palabra, una vez**, de lado a lado, 3 cuadros en negativo y fuera.

| Medida | Reel | Ejemplo |
|---|---|---|
| cambios bruscos por segundo | 3.98 | 3.07 |
| luz · contraste · saturación | 43 · 74 · 18 | 49 · 66 · 5 |
| calidez | +1 | +2 |

El reel va más rápido en sus negativos; el ejemplo se queda en el límite de 3 destellos por segundo.

## El ejemplo (16.3 s, 24 fps): «Otra vez»

| Cuadros | Qué pasa |
|---|---|
| 0–10 | Macro del cuero sin color; 2 cuadros en negativo |
| 11–37 | Ráfaga: 9 vistas de cancha de 3 cuadros |
| 38–99 | El polvo arma al jugador en rojo, se apaga a negro; el recuadro señala el balón, 4 cuadros en rojo y cian, y el balón se enciende |
| 100–126 | Se deshace; en negro queda solo el balón botando |
| 127–159 | El mismo bote en blanco, con brincos de pose cada 5–7 cuadros |
| 160–198 | Golpes en rojo; la mano lleva el balón al aro (lugar real, casi negro y barrido; el balón alumbra) |
| 199–260 | El salto, entero, sobre la cancha que se vuelve pared; un corte cerca; noche y negativo |
| 261–294 | Compás abierto sobre el disco |
| 295–334 | Desde arriba: sombras largas y el recuadro que sigue al balón |
| 335–390 | Retrato con luz de un lado, dos palabras, y la imagen se corre de lado |

## Las piezas

```json
{"scene": "mo_figura", "src": "src/dribla.mp4", "mate": "src/dribla_mate.mp4", "in": 0.45, "dur": 48, "look": "none",
 "fondo": "blanco", "alto": [1.02, 1.06], "foco": [0.545, 0.5], "en": [0.44, 0.505],
 "tinta": [[0, 1], [3, 0.9], [11, 0]], "rojo": [[32, 0], [35, 1]], "recuadro": [8, 42], "recuadro_inv": [27, 31]}
```
`foco` es el punto de la toma que cae en `en` (fracción del cuadro); `alto` es cuánto mide la toma en altos de cuadro. Con eso el mismo recorte se acomoda en 16:9 y 9:16.

```json
{"scene": "mo_cancha", "dur": 3, "look": "none", "empuje": 0.46, "borroso": 0.15, "raya": 0.12,
 "cancha": {"de": [3.2, 1.1, -5.5], "mira": [0, 2.2, 10], "fov": 70, "forma": "rampa", "sube_en": 1.5, "curva": 6.5}}
```
La cámara va en metros: `de` = dónde estás, `mira` = a dónde ves. La misma `cancha` sirve de `fondo` en `mo_figura` y `mo_cenital`.

- `mo_puntos`: arma la figura (o la deshace con `"sale": true`) en 6–14 cuadros.
- `mo_cuero`: macro con poros y costura; `rojo` 0 o 1.
- `mo_cenital`: necesita una segunda toma del mismo piso **vacío** (`placa`) y el balón en `[segundo, x, y, radio]`.

Todas las claves están en `kit/EDL.md`, «Deporte como gráfico». Para quedarte en el lugar real con un color aislado sigue `mo_toma` (`mo_monocromo`).

## Receta con tu tema
1. Escoge el objeto y busca o graba de 5 a 7 tomas: **cuerpo entero de perfil**, un salto o gesto abierto, una mano con el objeto de cerca, una vista desde arriba y un retrato. Ropa oscura y lisa; cámara lenta si se puede.
2. Agrega a `material.json` un `{"a": "src/x_mate.mp4", "mate_de": "src/x.mp4"}` por toma. En verde (croma) el recorte es inmediato.
3. Cambia las líneas de `_lineas` por las de tu deporte (carriles, cuadrilátero, alberca).
4. Orden: detalle → ráfaga → cuerpo quieto → el objeto se enciende → solo el objeto → acción → desde arriba → retrato.
5. Renderiza una vez: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

El motor entrega sin audio: golpe seco en cada vista de la ráfaga, silencio cuando el objeto queda solo y un bajo en la palabra (`diseno-sonoro-partitura`).

## Errores comunes
- Dejar el lugar real a la vista: vuelve a ser video de gimnasio.
- Medio cuerpo todo el tiempo: sin silueta entera no hay gráfica.
- Dos cosas rojas a la vez.
- Líneas de cancha perfectas, sin grano ni desgaste.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`. En vertical el cuerpo mide 2/3 del alto y va al centro; la rampa llena el fondo, la vista aérea gira 62° para que las sombras corran a lo largo y la cámara sigue al balón hasta el aro (`mueve_x`).

![Los dos formatos](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/deporte-monocromo-un-acento.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.
