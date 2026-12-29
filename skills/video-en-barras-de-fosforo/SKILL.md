---
name: video-en-barras-de-fosforo
description: "Úsala para convertir por código video, fotos o palabras en la imagen de un monitor de fósforo ámbar a cuadro completo, para aperturas, créditos, cortinillas o explicativos: el metraje se vuelve barras de luz de ancho variable (retrato en línea), con una palabra grande del mismo trazo y rótulos de matriz tecleados; la cámara trabaja sobre el vidrio con acercamientos y foco selectivo, sin enseñar nunca el televisor. Enciende con una línea, reescribe la imagen con un barrido, rueda el vertical para cambiar de tarjeta y deja la última imagen quemada en el fósforo. En 16:9, 9:16 o 4:3, a 24 cuadros/s. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# # Video en barras de fósforo

Todo el cuadro es la pantalla de un monitor viejo. Enciende, y lo que muestra es metraje real convertido en barras de luz: un rostro, un planeta, un cuerpo bajo el agua. Junto a cada imagen, una palabra grande hecha del mismo trazo y un rótulo que se teclea. La cámara nunca enseña el aparato ni el cuarto: trabaja sobre el vidrio, de frente para leer y en acercamientos inclinados con foco selectivo para ver el trazo, y al final la última palabra se enfría en el fósforo.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

La escena es `fo_cine`. Si lo que quieres es animar dibujos y texto a puro código, sin video, usa `monitor-fosforo-ambar`.

El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-por-cortes` o `diseno-sonoro-partitura`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Material del ejemplo**: ya viene en `scripts/examples/retrato_linea/src/` (clips de archivo de dominio público y mates de persona; ver `CREDITS.md`).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/retrato_linea`. Debe terminar en «Todo listo».
4. **Con tu contenido**: en `build_edl.py` cambia `TARJETAS` y `CAMARAS`, y corre `python3 build_edl.py`.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py edl.json --sheet hoja.jpg --every 16 --escala 0.4`.
6. **Renderiza**: `python3 scripts/kit/proedit.py edl.json salida.mp4` (28 s tardan de 8 a 12 minutos; con `--escala 0.5`, 3).

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| La figura sale como mancha de luz | Todo quedó claro | Sube `gamma` (1.2 a 1.5) en la figura o fija `"niveles": [.1, .8]` |
| La persona trae su fondo | Falta el mate | Saca el mate con `preparar-material-propio` y ponlo en `mate`; sin mate, escoge tomas con fondo oscuro |
| La palabra no se lee sobre la figura | Están encimadas | Ponla del lado opuesto a la figura; la palabra ya apaga lo que tiene alrededor |
| La palabra o el rótulo se cortan en la orilla | La toma frontal entra un poco y recorta | Deja 8 % de margen a los lados y 10 % arriba y abajo; la toma frontal va de `dist` 1.5 a 1.42 |
| El acercamiento es puras barras sin figura | Demasiado cerca o demasiado inclinado | En acercamiento, `dist` de .84 a .95, `giro` hasta 18° y `apertura` de .75 a .85 |
| En vertical la figura se ve como un rectángulo | La toma no tiene mate | Dale `ovalo` con orilla suave en su `v`: `[.5, .5, .5, .52, .5]` |
| Marea | Demasiados cambios de toma | Una toma dura de 1.5 a 4 s; el corte de cámara cae donde empieza un barrido o una rueda |

## Qué define el estilo

1. **Retrato en línea.** La imagen se vuelve 128 barras verticales. Cada barra cambia de ancho a lo largo según el tono (siete anchos, del hilo a la barra llena) y se pega al lado más claro de su celda, así los bordes siguen la forma y no la cuadrícula. El centro de las barras gruesas se quema hacia el blanco.
2. **La forma manda, no solo el brillo.** Cada celda se mide en 2 × 4 muestras, con contraste propio dentro de la celda; lo muy tenue deja al menos un punto; y una barra conserva su ancho anterior mientras siga sirviendo, para que la imagen no parpadee. Lógica adaptada de [ascii-openings](https://github.com/Brayham27/ascii-openings) (Brayham Jaimes, MIT), reescrita aquí para barras en vez de caracteres.
3. **Tres voces de texto.** Palabra grande en Montserrat Black hecha de barras (un verbo, un nombre, una cifra); rótulo chico de matriz 5 × 7 que se teclea con cursor; y nada más.
4. **Una tarjeta = una figura + una palabra + un rótulo**, en lados opuestos. La figura nunca está quieta: es video, y además deriva y crece 5 % durante la tarjeta.
5. **Solo la pantalla.** El vidrio llena el cuadro siempre: no hay carcasa, mesa ni cuarto. Lo que dice «esto es un tubo» está en la imagen misma: vidrio abombado, banda de refresco que baja, halo, un reflejo frío apenas visible y el parpadeo.
6. **Ámbar y nada más.** Un solo color cálido sobre negro; lo único frío es el reflejo del vidrio y la raya de la lente.
7. **Cámara sobre el vidrio.** Dos distancias que se alternan: frontal completa, con un empuje mínimo, para leer; y acercamiento inclinado (hasta 18°) con foco selectivo, donde las barras se ven una por una y lo lejano se abre en bokeh. Siempre se mueve despacio. Lente con destello suave, raya horizontal en las luces altas, viñeta, franja de color, hombro en las altas y grano.
8. **Cuatro gestos de pantalla**, y ninguno es un fundido:
   - **enciende**: una línea que se abre, se pasa de luz y asienta (16 cuadros);
   - **barrido**: una línea brillante baja reescribiendo la imagen; lo recién escrito brilla y tiembla (18 a 24 cuadros);
   - **rueda**: pierde el vertical, la imagen da dos vueltas y llega la siguiente (15 cuadros);
   - **quema**: la última imagen se congela, se enfría hacia el rojo y se apaga sola (46 cuadros).
9. **El corte de cámara cae en el gesto**: cambia de toma en el mismo cuadro en que empieza un barrido o una rueda, o entra desenfocado y enfoca (`foco` de 1.6 a 0).

## La escena `fo_cine`

Posiciones de 0 a 1 dentro de la pantalla del monitor. `f` y `fin` son cuadros; dentro de una tarjeta, `f` cuenta desde que entra.

| Clave | Qué hace |
|---|---|
| `tarjetas[]` | `f`, `fin`, `entra` (`enciende` · `barrido` · `rueda` · `corte`), `n_entra`, `vueltas`, y dentro: `figura`, `palabras[]`, `rotulos[]` |
| `figura` | `src` (video, foto o dibujo; lo claro se enciende), `mate` (recorte del sujeto), `in` (segundo inicial), `vel`, `x`, `y`, `alto` (respecto al alto de la pantalla), `deriva` (`[dx, dy, crecimiento]` durante la tarjeta), `gamma`, `nitidez`, `niveles`, `recorte`, `ovalo` (`[cx, cy, rx, ry, suavidad]`), `invertir`, `piso`, `v` (valores para vertical) |
| `palabras[]` | `t`, `x`, `y`, `alto`, `alinea` (`d` para la derecha), `f`, `n_entra` (se descubre de izquierda a derecha), `peso` (peso de Montserrat), `ancho_max`, `luz` |
| `rotulos[]` | `t` (renglón o lista), `x`, `y`, `f`, `cpc` (cuadros por letra), `escala` (2 = doble), `alinea`, `luz` |
| `camaras[]` | `f`, `de` y `a` (la toma va de una a otra): `dist` (1.5 = la pantalla completa; .85 = acercamiento), `giro` (grados a la derecha), `altura` (grados hacia arriba), `mx`, `my` (a dónde mira, de −.5 a .5 de la pantalla), `apertura` (foco selectivo), `foco` (desenfoque de toda la toma), `fx`, `fy` (punto enfocado), `ladeo`; `suave` (`io` · `sale` · `entra`). Si una toma dejaría ver la orilla, la escena la acerca y la endereza sola |
| `quema`, `n_quema` | cuadro en que la imagen se congela y cuánto tarda en enfriarse |
| `paleta` | `ambar`, `verde` o `blanco` |
| `v` | en figura, palabra y rótulo: valores que cambian solo en vertical |

## Receta con tu contenido

1. **Escribe de 4 a 6 tarjetas**: una palabra cada una (verbo, nombre o cifra) y un rótulo corto. La última tarjeta es solo texto: la palabra que resume y la firma.
2. **Consigue un clip por tarjeta**, de 4 a 6 s y que se mueva: una persona con su mate, un objeto claro sobre fondo oscuro, luces de noche. Evita planos planos de mucho detalle fino.
3. **Reparte los gestos**: `enciende` solo al principio, y alterna `barrido` y `rueda`.
4. **Planea la cámara**: abre de frente, acércate al rostro, vuelve de frente para leer la palabra; mete un acercamiento rasante en cada barrido, deja la rueda de frente para que se vea entera, y cierra de frente sobre la quema.
5. Revisa la hoja de cuadros, corrige lo que no se lea y renderiza.

**Antes de entregar**: cada palabra se lee completa al menos 1.5 s en una toma frontal; ninguna toma dura menos de 1.5 s; en ningún cuadro se ve la orilla de la pantalla; la quema termina en negro.

## Errores comunes

- Dejar la cámara de frente todo el tiempo: se vuelve un filtro sobre un video.
- Alejarse para enseñar el televisor o el cuarto: de lejos el trazo se pierde, que es lo que sostiene el efecto.
- Usar iconos planos y quietos cuando podías usar metraje.
- Meter la toma completa con su fondo: la figura va recortada sobre negro.
- Poner párrafos: una palabra y un rótulo por tarjeta.
- Añadir un segundo color.
- Copiar la secuencia de un video ajeno plano por plano: cambia orden, gestos y contenido.

## Formatos: 16:9 y 9:16

`python3 build_edl.py` escribe `edl.json` (16:9), `edl_916.json` y `edl_43.json`. La pantalla toma la proporción del cuadro: 128 barras a lo ancho en horizontal y 72 en vertical, donde se ven más gruesas. En vertical recoloca con la clave `v`: figura arriba (`y` .42, `alto` .6), palabra abajo (`y` .74, a la mitad de tamaño) y rótulos en las orillas.
