# Análisis · Dgkd_jJS0pW (motion tipografía retro editorial)

Referencia: reel de Instagram Dgkd_jJS0pW · 46.5 s · 1440×1080 (4:3) · 30 fps · 1395 cuadros. Solo se analizó lo visual.
Anuncio de marca hecho casi todo con tipografía en movimiento sobre tarjetas de color plano con textura de escaneo.

## 1. Estructura y cortes (cuadros a 30 fps)

Todos los cambios de tarjeta son **corte seco** (cero fundidos; el único fundido es la entrada de la marca en el cierre).
HyperFrames `measure cuts` da 66 planos; quitando las ráfagas de fotos quedan ~38 tarjetas. Duración típica de una tarjeta de
texto: 1.0–2.9 s (mediana ≈ 1.5 s).

| Cuadros | Dur. | Fondo | Contenido |
|---|---|---|---|
| 0 | 1 c | dorado `#e19839` | destello: disco azul `#0f37c2` centrado (r ≈ 0.39 del alto) |
| 1–30 | 1.0 s | azul pintado (`#081e9f` con manchas lila) | bloque blanco centrado entre paréntesis finos, destello |
| 31–94 | 2.13 s | negro + líneas | bloque chico arriba-izq. / etiqueta + 2 palabras doradas grandes abajo-der. |
| 95–150 | 1.87 s | blanco liso | 2 pares de palabras al centro: negro + rojo cursiva; línea roja une el 2.º par |
| 151–222 | 2.4 s | negro + líneas | 3 líneas arriba-izq. / palabra dorada con óvalo a mano + palabra dorada |
| 223–256, 257–289 | 1.13 s c/u | negro | cartel a la izquierda con paralelogramo de color detrás; etiqueta + palabra dorada |
| 290–338, 339–367 | 1.63 s, 0.97 s | azul rey `#0938c8`, rojo `#d11d1a` | foto inclinada con sombra dorada desfasada; palabra dorada / blanca |
| 368–397, 398–436 | 1.0 s, 1.3 s | negro | recorte circular que cambia de foto cada 2–3 c + 2 líneas doradas |
| 437–489 | 1.77 s | rojo `#d11d1a` (papel) | bloque blanco grande, columna de iconos de semáforo, «100» cursiva |
| 490–543 | 1.8 s | negro | 3 líneas / palabra dorada + palabra dorada con óvalo |
| 544–589 | 1.53 s | crema `#e9e0b1` (papel) | texto rojo chico, línea, palabra roja grande en óvalo |
| 590–676 | 2.9 s | negro | bloque arriba-izq. con etiqueta dorada mínima / abajo-der. etiqueta dorada + 2 líneas blancas |
| 677–717 | 1.37 s | negro | 2 líneas blancas centradas |
| 718–763 | 1.53 s | negro | ilustración recortada con borde blanco sobre papel dentado; remate dorado con estrella roja |
| 764–799, 800–826 | 1.2 s, 0.9 s | negro | foto con marco de puntos (azul / naranja) que cambia cada 3 c; línea a una calcomanía |
| 827–853 | 0.9 s | blanco | una línea azul centrada |
| 854–879 | 0.87 s | negro liso | 2 líneas blancas centradas |
| 880–1084 | 6.8 s | video de producto | (fuera del alcance: tomas de producto con paneles de color y texto; no se reconstruye) |
| 1085–1102 | 0.6 s | blanco | línea negra + palabra roja cursiva |
| 1103–1134 | 1.07 s | negro liso | 3 líneas centradas, la última roja cursiva |
| 1135–1179 | 1.5 s | azul `#1f29d6` + líneas | tarjeta pop que cambia de paleta cada 3 c; recorte circular sale de detrás; línea blanca abajo |
| 1180–1264 | 2.83 s | negro + líneas | 3 líneas arriba-izq. / 2 líneas blancas + palabra dorada entre corchetes |
| 1265–1394 | 4.3 s | negro liso | marca pequeña centrada (entra por opacidad en ~10 c) + lema |

## 2. Tipografía

- Sans geométrica **redondeada**, mayúsculas, peso medio-negrita. Proporciones medidas: «DESCRIBING» = 8.1 × altura de mayúscula;
  «ONE» = 2.97 ×; asta ≈ 0.18 × altura. Sustituto libre que cuadra: **Fredoka** (OFL) con ejes peso 540 y ancho 102
  (da 8.0 × y 2.9 ×). Montserrat ExtraBold sirve para la versión AI Lab School (más ancha y sin esquinas redondas).
- La tinta trae motas (grano dentro de la letra), más visibles en el dorado.
- Colores de texto: blanco `#ffffff`, dorado `#f5d156` (mediana medida; se usa `#f2cc52`), rojo `#d42125` sobre blanco y `#c91d19` sobre crema (siempre en
  **cursiva** inclinada ~12°), negro sobre blanco, azul `#3c45e9` sobre blanco.
- Tamaños (altura de mayúscula, fracción del alto del cuadro): bloque chico de esquina 0.043–0.061; etiqueta sobre palabra
  grande 0.027–0.047; palabra clave dorada 0.07–0.118; etiqueta mínima 0.02; bloque blanco grande (tarjeta roja) 0.08.
- Interlineado (de tope a tope): 1.27 × altura en bloques chicos; 1.16 × en la palabra dorada de dos líneas; etiqueta → palabra
  grande: 1.4 ×. Tracking normal (0).
- Posiciones: bloque de arriba-izquierda en x ≈ 0.048, y ≈ 0.15–0.20; bloque de abajo-derecha alineado a la derecha en
  x ≈ 0.92–0.95, y ≈ 0.50–0.81. Son esquinas opuestas; el centro queda vacío.

## 3. Animación del texto

- **Palabra por palabra con corte seco**: cada palabra aparece completa en 1 cuadro, en su lugar final (no hay reacomodo, ni
  escala con rebote, ni desliz; se comprobó cuadro a cuadro: un solo evento de cambio por palabra).
- Ritmo: una palabra cada 4–13 cuadros (sigue la voz). Ejemplo tarjeta 31–94: 33, 42 | 54, 63 | 74, 79.
- **Empuje lento continuo**: toda la tarjeta (fondo, líneas y texto) crece de forma lineal ≈ 5.5–6 % a lo largo de la
  tarjeta (≈ 2.2–3.3 %/s) y se reinicia en cada corte.
- Destellos de 4 puntas: nacen junto a la palabra clave, duran ~8 cuadros (crecen y se apagan), 1–2 por tarjeta.
- Línea que une dos palabras: se traza de izquierda a derecha en 11 cuadros (tarjeta blanca), 18 (hasta la calcomanía) o
  1–2 (tarjeta crema). Grosor ≈ 0.0016 del alto.
- Óvalo a mano: aparece con la palabra y termina de cerrarse en 4–6 cuadros; trazo ≈ 0.0017 del alto; los extremos se cruzan.
- Corchetes: aparecen con la palabra, mismo color, grosor ≈ 0.125 × altura de la palabra.

## 4. Textura

- **Líneas horizontales finas**: periodo 22.5 px a 1080 (= alto/48), grosor ~2.4 px; gris `#464646`–`#858585` sobre negro,
  azul más oscuro sobre azul. **No se mueven** entre cuadros (correlación 0.97 sin desplazamiento); solo crecen con el empuje.
- **Guías doradas apagadas** `#8a7e54`–`#988b65` de ~3 px: horizontales en y ≈ 0.419 y 0.835; verticales pegadas a los bordes (x ≈ 0.003 y 0.993).
- Rojo y crema: sin líneas; papel moteado (desviación ≈ 3–5 niveles) + guías.
- Blanco y negro de cierre: lisos.
- Grano fino en todo lo demás.

## 5. Imágenes

- **Pop con sombra desfasada**: foto inclinada −4°, 0.40 × 0.57 del cuadro; detrás un rectángulo dorado `#dda23c` girado +3°
  y corrido ~0.02; sube desde abajo en 9 cuadros (≈ 0.06 del alto por cuadro, sin rebote) y luego cambia de foto cada 4–5 c.
- **Cartel con paralelogramo**: imagen 0.45 de ancho, toda la altura, a la izquierda; paralelogramo azul/rojo girado ~5°.
- **Recorte circular**: r ≈ 0.385 del alto (grande) o 0.20 (chico), aro dorado fino, cada foto girada distinto.
- **Marco de puntos**: foto 0.47–0.975 del ancho, marco de color de 0.012 con puntos.
- **Ilustración recortada**: borde blanco ~0.02, sobre papel dentado dorado y estrella roja; cambia de pose cada 3–6 c.
- **Iconos**: columna de lámparas peatonales (r ≈ 0.047, paso 0.093) que cambian de pose cada 3 c.
- **Tarjeta pop**: cuadrado 0.40 del alto que cambia de paleta cada 3 c.

## 6. Paridad (reconstrucción de 24.07 s, 12 tramos con tiempos exactos)

HyperFrames 0.10.36 contra los mismos tramos del original (`ref_cut.mp4`):

| Medida | Valor |
|---|---|
| `measure energy` r | **0.956** (lag 0 s) |
| peak_ratio / mean_ratio | 0.99 / 0.94 |
| `measure cuts` | 31 en el original, 33 en la reconstrucción; los 14 cortes de tarjeta caen en el mismo cuadro |
| `measure look` | luma 1.05, contraste 0.95, saturación 1.28 (las pinturas del ejemplo son más saturadas que sus fotos), calidez +1.0, bw_share +0.18; `same_look` false por el material, no por el tratamiento |

| Técnica | Paridad | Nota |
|---|---|---|
| Fondos planos y colores | IGUAL | hex medidos |
| Líneas de escaneo + guías doradas | IGUAL | periodo, grosor y posiciones medidos |
| Bloques en esquinas opuestas, palabra por palabra | IGUAL | cuadros exactos |
| Etiqueta + palabra clave dorada | IGUAL | |
| Empuje lento | IGUAL | 5.5 % por tarjeta |
| Rojo en cursiva + línea que une | IGUAL | |
| Óvalo a mano, corchetes, destellos | CASI | el óvalo original es un poco más irregular; los destellos originales titilan dos veces |
| Tipografía | CASI | Fredoka cuadra en proporción; la original tiene la J con barra y esquinas menos redondas |
| Imagen pop con sombra desfasada (sube y cambia) | IGUAL | |
| Cartel con paralelogramo | CASI | el original entra con un giro leve del paralelogramo |
| Recorte circular | IGUAL | |
| Foto con marco de puntos + línea + calcomanía | CASI | la calcomanía original es una foto recortada (rodaja); aquí es un gráfico |
| Ilustración recortada con borde | CASI | la original es una ilustración a mano con más poses |
| Columna de iconos | CASI | pictograma por código, más simple |
| Tarjeta pop que cambia de paleta | CASI | la original es una imagen médica posterizada; aquí es un perfil dibujado |
| Fondo azul pintado del arranque | CASI | manchas generadas, menos pictóricas |
| Cierre de marca | IGUAL | |
| Tomas de producto con paneles (880–1084) | FALTA | no se reconstruyó: es video de producto, fuera del estilo tipográfico |
