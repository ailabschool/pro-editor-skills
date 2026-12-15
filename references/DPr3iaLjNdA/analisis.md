# DPr3iaLjNdA — «recomendación del día N» (película) · análisis medido

Referencia: https://www.instagram.com/reel/DPr3iaLjNdA/ · 93.55 s · 1080×1920 · 23.976 fps · 2243 cuadros. Solo lo visual.
Las medidas son en cuadros del original (≈ 24 fps) y en fracción del cuadro (W = 1080, H = 1920).

## 1. Estructura

| Tramo (cuadros) | Qué es | Duración |
|---|---|---|
| 0–75 | **Gancho en ráfaga**: 25 planos de 3 cuadros (0.125 s), cada uno de otra escena; el título se arma una palabra por corte | 3.1 s |
| 75–139 | Segunda frase del gancho sobre 2 planos (23 y 41 cuadros); 4 palabras a 3 cuadros, luego 1 con el corte y 3 más | 2.7 s |
| 139–181 | **Tarjeta «DAY 6 / 90s ANIMATION»** con fuga de luz de entrada (≈ 10 cuadros); sale por corte | 1.75 s |
| 181–477 | 10 planos de película con subtítulo | 12.3 s |
| 477–585 | **Tarjeta del cartel** con fuga de luz fuerte (8 cuadros + cola); sale por corte | 4.5 s |
| 585–2243 | ~50 planos de película con subtítulo; el último (65 cuadros) repite el plano del cuadro 75 | 69 s |

Las dos tarjetas son las únicas piezas gráficas; todo lo demás es película + texto. No hay disolvencias: **todo corte es seco**,
salvo la entrada de las dos tarjetas (fuga de luz).

## 2. Cortes y duración de plano

- Gancho: corte cada **3 cuadros** exactos (cuadros 3, 6, 9 … 75), salvo dos planos de 9 y 6 cuadros.
- Cuerpo (cuadro 181 en adelante): 60 planos, **mediana 31.5 cuadros (1.3 s)**, cuartiles 26–39, mínimo 12, máximo 94
  (0.5–3.9 s). 0.7 cortes por segundo.
- Duraciones usadas en la reconstrucción (las del original): 23 · 41 · [tarjeta 42] · 23 · 25 · 28 · 38 · 26 · 24 ·
  [cartel 108] · 37 · 32 · 39.

## 3. Reencuadre y movimiento

- La película es apaisada; cada plano es un **recorte 9:16 a todo el alto** (se usa ≈ 31 % del ancho de un 16:9), movido en
  horizontal para dejar al sujeto al centro. Sin barras, sin fondo desenfocado.
- Movimiento añadido por el editor, medido con ORB + transformación de similitud entre el cuadro 1 y el último de cada plano:
  **~3 de cada 4 planos no tienen movimiento propio** (escala 1.000 ± 0.001; se mueve solo lo que se mueve en la película).
  El resto lleva un **empuje lineal lento**: ×1.027 en 38 cuadros, ×1.044 en 26, ×1.045 en 37, ×1.08 en 23, ×1.09 en 24
  → **0.07–0.38 % por cuadro (típico 0.12 %)**. No hay paneos del editor ni sacudidas.

## 4. Título del gancho

Bloque centrado (centro y ≈ 0.50 H). Las palabras aparecen **por corte, ya en su posición final** (la línea no se recentra).

| Línea | Tipografía | Tamaño (px / H) | Color | Medidas |
|---|---|---|---|---|
| 1 · normal | serif de texto algo condensada, peso regular | 52 px · 0.027 | #fbfa4e | ancho de línea 0.84 W; centro y 0.463 |
| 1 · palabra clave | serif **negrita cursiva** blanda | ×1.04 | #fbfa4e | misma línea base |
| 2 · grande | sans geométrica **Black**, MAYÚSCULAS, letras casi pegadas | 120 px · 0.0625 (mayúscula 85 px) | #fbfa87 | ancho 0.89 W; centro y 0.506 |
| 3 · chica | la serif normal | 45 px · 0.023 | #fbf7ba | centro y 0.547 |
| 2ª frase (2 líneas) | serif normal + cursiva negrita | 69 px · 0.036 | #fbfa4e | centros y 0.475 y 0.513; ancho 0.74 W |

- Interlínea ≈ 0.93 × tamaño. Resplandor amarillo (#f2e500) de radio ≈ 0.16 × tamaño; sin contorno ni caja.
- Cadencia (cuadro en que entra cada palabra): 3 · 6 · 9 · 12 · 15 (dos palabras) · 21 (clave) · 39 · 48 (línea grande) ·
  63 · 66 (línea chica). Segunda frase: 81 · 84 · 87 · 90 · 98 (clave, con el corte) · 112 (clave) · 118 · 122.
- El título se va con el corte a la tarjeta. **No vuelve a haber título** en el resto del reel.

## 5. Tarjeta «DÍA N»

- Fondo #1a1919 con **retícula cuadrada** de líneas #383737 (≈ 2 px, 100 % de opacidad, algo suavizadas) y motas de polvo claras.
- Texto grande: sans **ultracondensada** morado **#ae74f8**, con halo suave del mismo color. Ancho 0.405 W en el cuadro 3
  → 0.768 W en el 40: **+11 px por cuadro, casi lineal** (×1.9 en 37 cuadros). Alto/ancho de la caja de tinta 0.82. Centro (0.5, 0.4995).
- Etiqueta: sans ExtraBold blanca en mayúsculas, **encima** del texto grande y centrada en él; ancho = 0.545 × el del texto grande.
- **Paralaje**: la retícula crece menos que el texto: paso 57 px (cuadro 6) → 72 (cuadro 20) → 86 (cuadro 38), es decir
  0.053 W → 0.080 W (×1.5 mientras el texto hace ×1.74).
- Todo se actualiza **a doses** (12 imágenes por segundo: la diferencia entre cuadros alterna 7, 0, 7, 0).
- Entrada: fuga de luz (mancha blanco-rosa que entra por la izquierda a media altura y cae hacia abajo, velo verdoso sobre
  todo el cuadro). Brillo medio por cuadro: 108 · 118 · 128 · 124 · 91 · 82 · 97 · 79 · 71 · 52 · 41 (reposo ≈ 42).
- Salida: corte seco. El subtítulo ya está puesto desde el primer cuadro de la tarjeta.

## 6. Tarjeta del cartel

- Misma retícula: paso 57 → 60 px (0.0528 → 0.0556 W).
- Cartel 2:3 centrado en (0.5, 0.499): **665×1000 px → 754×1133 px en 96 cuadros** (0.616 W → 0.70 W, lineal, ×1.134), a doses.
- Sin borde. Sombra suave oscura alrededor (≈ 30 px de desenfoque). Textura de impresión ligera sobre el cartel.
- Entrada: fuga fuerte de 8 cuadros que casi lava el cuadro. Brillo medio: 117 · 156 · 188 · **237** · 202 · 192 · 174 · 180
  · 85 · 72 · 68 · 68 · 81 · 119 · 57 (reposo 57–64). Colores: violeta-rosa (cuadros 0–1), blanco rosado (2–3), amarillo verdoso (4–7).
- Salida: corte seco. El subtítulo queda sobre la franja inferior del cartel.

## 7. Subtítulo

- Serif de texto algo condensada, regular, **42 px (0.022 H)**, amarillo **#f6d310** (máximo #ffe877), sombra fina marrón
  anaranjada. Una sola línea, centrada en x = 0.5, **y = 0.74 H** (tinta entre 1398 y 1442 px). Sin caja.
- **Por bloques**: aparece la frase corta completa y se sustituye por corte seco (no palabra por palabra, no hay fundidos).
- 88 bloques en 86 s → **1.0 bloque por segundo**; duración mediana 18.5 cuadros (0.77 s), de 6 a 53. Ancho mediano
  485 px (0.45 W): **2–6 palabras, típico 4**. Nunca hay un cuadro sin subtítulo a partir de la primera tarjeta.
- Los cambios de bloque **no están atados a los cortes** (siguen a la voz): un bloque puede cruzar un corte.

## 8. Color y textura

Sin etalonaje añadido: color de la película tal cual (HyperFrames en el original: luma 74, contraste 46, saturación 0.51).
Sin viñeta ni grano visibles en los planos de película; polvo solo en las tarjetas.

## 9. Sustituciones en la reconstrucción

| Original | Reconstrucción |
|---|---|
| Película con copyright | «A Is for Atom» (1953), dominio público, recortada igual (3:4 → 9:16) |
| Cartel real | Cartel hecho por código (`hacer_cartel.py`) |
| Serif del subtítulo / título | Roboto Serif, instancia ancho 75 / peso 460 (OFL) |
| Negrita cursiva del título | Fraunces Italic 800, SOFT 100 (OFL) |
| Sans Black de la línea grande y etiqueta | Montserrat Black / ExtraBold (OFL) |
| Ultracondensada de «DAY 6» | Anton (OFL) estirada ×1.45 en vertical |
| Textos en inglés | Textos propios en español |

## 10. Paridad (reconstrucción de 561 cuadros = 23.4 s contra los mismos tramos del original)

Tramos del original comparados: cuadros 0–257, 261–299, 308–358, 477–693 (`comparacion.mp4`).

| Técnica | Estado | Nota |
|---|---|---|
| Ráfaga de 25 planos de 3 cuadros | IGUAL | mismos cuadros de corte |
| Título palabra por corte, en su lugar, 3 estilos | IGUAL | tamaños calibrados por ancho de línea; resplandor del original un poco más intenso |
| Segunda frase en 2 líneas | IGUAL | |
| Duración de planos y cortes secos | IGUAL | cortes en 75, 98, 139, 181, 204, 229, 257, 295, 321, 345, 453, 490, 522 |
| Reencuadre 9:16 y empuje lento | IGUAL | 3 de 11 planos con ×1.03–1.045 |
| Tarjeta del día: retícula, crecimiento, paralaje, a doses | CASI | la fuente del original es más alta y pesada (Anton estirada se acerca); brillo en reposo 38–48 contra 42–59 |
| Fuga de luz de la tarjeta del día | CASI | misma envolvente (98·117·87 contra 108·124·97 cada 3 cuadros); la del original tiene un borde diagonal y textura de película real |
| Tarjeta del cartel: tamaño, crecimiento, sombra | IGUAL | brillo en reposo 57–64 en ambos |
| Fuga fuerte del cartel | CASI | envolvente 118·156·202·232·183·177·170·173 contra 117·156·188·237·202·192·174·180; sin la textura de rayones |
| Subtítulo por bloques | IGUAL | tamaño, color, posición y cadencia |
| Color | n/a | el material es otro (película más azul): luma 0.86, contraste 1.01, saturación 0.93, calidez −37 |

Números de HyperFrames 0.10.36 (`measure energy` / `measure look`), original contra reconstrucción:
- **energy**: r = **0.814**, lag 0 s, mean_ratio 0.92, peak_ratio 1.21.
- **look** global: luma_ratio 0.86, contrast_ratio 1.01, saturation_ratio 0.93 (`same_look: false` solo por la calidez del
  material, −36.9). Gancho (0–3.1 s): 1.10 / 1.06 / 0.98. Tarjeta del día: 0.88 / 0.69 / 0.58. Tarjeta del cartel: 0.98 / 1.01 / 0.83.
- **cuts**: el detector de HyperFrames no separa todos los planos de 3 cuadros (30 contra 45 segmentos, porque en el original
  también cuenta movimientos internos de la película); con el detector propio (diferencia media por cuadro) los cortes
  reales caen en los mismos cuadros. Correlación de la diferencia cuadro a cuadro: 0.79.
