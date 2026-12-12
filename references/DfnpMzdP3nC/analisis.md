# Análisis medido — reel DfnpMzdP3nC (mini-biografía con texto sans negrita enorme)

Fuente: `ref.mp4`, 54.1 s, 1916×1078 (16:9), 24 fps, 1 299 cuadros. Solo lo visual. Todas las fracciones son del cuadro
(x del ancho, y y tamaños del alto). Cuadros = índice desde 0.

## 1. Cortes y ritmo
57 cortes detectados (umbral de escena 0.12) → 58 planos, media 0.93 s. Por zonas:

| Tramo (s) | Qué es | Duración de planos |
|---|---|---|
| 0.00–0.33 | 4 destellos de planos técnicos (blanco, sepia ×2, cian) + 1 cuadro negro | 2, 3, 1, 2, 1 cuadros |
| 0.37–2.17 | palabras gigantes sobre negro con tiras de plano azul | cada «estado» 2–10 cuadros (ver §2) |
| 2.17–5.38 | laptop que se abre → foto dentro → empuje a la cara; títulos pequeños | 2.2 s y 1.0 s |
| 5.38–6.71 | foto a pantalla, lados desenfocados, flecha + nombre | 32 cuadros |
| 6.71–8.88 | 2 fotos en marco sobre negro con bloque de 2–3 renglones | 30 y 22 cuadros |
| 8.88–10.17 | objeto sobre blanco que se desliza + texto negro; monitor | 16 y 13 cuadros |
| 10.17–11.50 | foto en ventana + 3 palabras enormes detrás del sujeto | 32 cuadros |
| 11.50–12.25 | barra de carga pixelada sobre cielo | 18 cuadros |
| 12.25–18.42 | ojos macro, juego y BASIC viejos, pasillo en ventana 4:3, pantalla de código desenfocada | 0.4–2.2 s |
| 18.42–21.42 | entrevista oscura + bloque de 3 renglones | 72 cuadros |
| 21.42–24.38 | frase blanca sobre negro, foto que entra deslizando, flecha + número | 3.0 s |
| 24.38–30.42 | foto a pantalla con rótulo; sitio web antiguo a pantalla (2.75 s); 2 ventanas de sitios sobre negro (1.0 y 1.2 s) | |
| 30.42–35.04 | planos oscuros de alguien programando + bloque palabra por palabra | 1.5, 1.3, 1.8 s |
| 35.04–41.83 | rótulos pequeños sobre planos nocturnos; 2.ª entrevista con bloque | 0.7–3.9 s |
| 41.83–44.83 | logotipo sobre blanco + cifra que se completa | 72 cuadros |
| 44.83–49.50 | multitudes y edificios con rótulo centrado; panel de administración ampliado | 0.5–1.5 s |
| 49.50–50.04 | botón enorme + cursor | 13 cuadros |
| 50.08–54.1 | cierre negro: pregunta (47 cuadros) y dirección web (51 cuadros) | |

**Todas las entradas son por corte seco.** No hay disolvencias, destellos blancos ni transiciones gráficas. El único movimiento
entre planos es el deslizamiento de marcos (§4).

## 2. Palabras gigantes (0.37–2.17 s)
- Fondo negro #020001; tiras verticales de un **plano técnico azul #0d37f6 con líneas blancas** que cambian de lugar en cada estado
  (ancho 0.31 del cuadro, 0.07 o 0.012; a veces un bloque abajo 0.35×0.14); en los 3 últimos cuadros el plano llena todo el cuadro.
- Una palabra por golpe, en seco; la palabra salta de posición sin animación. Estados medidos (cuadro inicial):
  `The` 9 y 11 (dos posiciones) · `year` 13 y 16 (cambia la tira) · `is` 19 y 22 · `1` 24 · `19` 28 · `19` (más grande) 36 · `198` 38 ·
  `1986` 42, 44, 48 · plano lleno 49–51. La cifra **se escribe dígito a dígito** (2–8 cuadros por dígito).
- Tamaño: alto de mayúscula/cifra **0.48** en las palabras, **0.55** y luego **0.667** en la cifra (em ≈ 0.92 del alto).
  `1986` ocupa x 0.075–0.925 (0.85 del ancho), centro vertical 0.516.
- Tipografía: grotesca negrita tipo Neue Montreal / Helvetica Now Display Bold, tracking muy negativo (los dígitos se tocan).
  Con **Inter Bold** la relación ancho/alto de `1986` es 2.92 a tracking 0 y 2.68 a −0.06; el original mide **2.27** → se usa
  tracking −0.075 y además se condensa horizontalmente lo necesario para caber en 0.85 del ancho (`condensa` automática).
- Borde del texto ligeramente blando (≈ 1.2 px de desenfoque a 1080).

## 3. Bloques de texto
| Uso | Renglones | x | Línea base 1.er renglón | em | Interlínea | Color | Entrada |
|---|---|---|---|---|---|---|---|
| Sobre foto en marco | 3 | 0.21 | 0.507 | 0.092 | 0.082 (0.89 em) | blanco | con el corte, estático |
| Sobre foto en marco (2.ª) | 2 | 0.235 | 0.312 | 0.092 | 0.082 | blanco | con el corte |
| Entrevista | 3 | 0.081 | 0.612 | 0.112 | 0.100 | blanco | **funde 16 cuadros**, ease-out cuadrático |
| Palabra por palabra | 4 | 0.157 | 0.355 | 0.100 | 0.091 | blanco | palabra en seco cada 5–7 cuadros |
| Cifra sobre logotipo | 3 | 0.085 | 0.278 | 0.115 | 0.102 | negro #0b0b0b | palabra en seco, cuadros 3, 8, 23, 25, 31, 38, 47 |
| Detrás del sujeto | 3 (1 palabra c/u) | 0.135 | 0.354 | **0.368** | **0.275 (0.75 em)** | blanco | en seco, cuadros 4, 8, 16 |
| Cierre | 1, centrado | 0.5 | 0.49 (centro) | 0.054 | — | blanco, SemiBold | corte seco |

- **El «karaoke gris → blanco» medido es un fundido del bloque entero**: la luminancia del texto sube 0 → 249 en 16 cuadros
  (pasos por cuadro 22, 21, 19, 18, 18, 15, 13, 11, 10, 9, 6, 7, 4…), igual en todas las palabras y renglones (medido en las dos
  entrevistas, cuadros 442–458 y 910–926). Durante medio segundo el bloque se ve gris translúcido y luego blanco: esa es la
  sensación de karaoke. No hay barrido por palabra. (El plugin trae también el modo `karaoke` real por si se quiere.)
- Palabra por palabra (30.4–35.0 s): 8 palabras en los cuadros locales 3, 8, 15, 20, 26, 33, 35, 45 → **≈ 4.3 palabras/s**,
  sin fundido; el bloque **cruza el corte** a otro plano sin moverse. Al terminar, corte a rótulo pequeño centrado a la derecha.
- Rótulos pequeños centrados sobre imagen (35–47 s): em ≈ 0.06, peso seminegro, 2–4 palabras, entran palabra a palabra.

## 4. Fotos y capturas en marco
- Marco sobre negro: caja **x 0.183–0.812, y 0.126–0.874** (0.63 × 0.75) y **x 0.183–0.81, y 0.074–0.919**; giro −0.5° a +1°,
  esquinas apenas redondeadas (≈ 10 px), canto claro cálido de foto impresa; **entra por corte y no se mueve**.
- Marco que entra deslizando (22.5–23.5 s): de fuera del cuadro por la izquierda hasta x 0.20–0.79 (y 0.059–0.937) en
  **24 cuadros a velocidad constante (0.029 del ancho = 55 px por cuadro, curva lineal)**; se detiene en seco. Antes, la frase
  blanca sobre negro es «empujada» por la foto anterior que cruza de izquierda a derecha a la misma velocidad.
- Foto a pantalla con lados desenfocados (5.4 s): franja nítida ≈ 0.22 del ancho sobre el sujeto, resto con desenfoque ≈ 12 px.
- Ventanas de sitios sobre negro: caja vertical 0.27–0.72 × 0.03–0.97 y caja ancha 0.14–0.86 × 0.03–0.97; corte seco, estáticas.
- Sitio a pantalla: captura ampliada (texto grande, blando), sube ≈ 0.0011 del alto por cuadro, empuje 1.0 → 1.02, columna
  izquierda desenfocada.

## 5. Flechas y etiquetas
- Flecha blanca gruesa (≈ 0.02 del alto), curva de un cuarto de arco, punta abierta de dos trazos, extremos redondos.
  Medido: de (0.27, 0.46) a (0.43, 0.28) con nombre debajo del arranque (em 0.092); y de (0.33, 0.745) a (0.494, 0.555) con número.
- **Aparece en 1–2 cuadros** (el conteo de blanco pasa de 0 a su valor final de un cuadro al siguiente, con un cuadro intermedio
  al 50 %): no se traza despacio. La primera aparece con el corte; la segunda en el cuadro 19 del plano (5 cuadros antes de que
  el marco termine de deslizarse). En el plugin: `trazo: 2` (medido); 6–8 si se quiere ver el trazo.
- El número va suelto junto al arranque de la flecha (sin círculo en el original; el plugin ofrece `circulo: true` como variante).

## 6. Barra de carga (11.5–12.25 s)
Barra x 0.175–0.825, y 0.39–0.61; contorno de 1 celda (24 px a 1080) con esquinas escalonadas; segmentos de ≈ 1.2 celdas con
hueco de 1.1; color café oscuro #3a2416; rótulo en fuente de píxeles arriba (y 0.30, alto ≈ 0.06) con puntos que se suman,
porcentaje lila claro abajo (y 0.70). Avanza **cada 2 cuadros**: 0, 11, 22, 32, 43, 54, 65, 76, 87 % (≈ 10.8 por paso).
Fondo: cielo azul con nubes y loma de árboles, empuje lento.

## 7. Logotipo, botón, cierre
- Logotipo centrado (alto ≈ 0.80) sobre blanco #fbfbfd, empuje lineal ≈ 1.0 → 1.05 en 3 s; texto negro encima a la izquierda.
- Botón verde #57a639 (x 0.09–0.93, y 0.37–0.78) sobre fondo casi negro, imagen blanda (captura ampliada); cursor flecha en
  (0.41, 0.24) → cambia a mano en 2 cuadros → llega a (0.47, 0.53) en 10 cuadros con ease-out; corte a negro 2 cuadros después.
- Cierre: negro #030304, una línea centrada (em 0.054, SemiBold), 47 cuadros; corte a segunda línea, 51 cuadros. Sin logotipo.

## 8. Etalonaje y acabado
Sin grano, sin viñeta, sin aberración: acabado limpio. Fotos de archivo cálidas y saturadas; entrevistas muy oscuras con dominante
violeta (negros #07050b); planos de programación azul noche. Blancos del texto 249–255. Único desenfoque: lados de la foto a
pantalla, columna izquierda del sitio y fondos de código (desenfoque óptico del material).

## 9. Paridad de la reconstrucción (examples/biografia_texto, 591 cuadros = 24.6 s)
Comparación contra los mismos tramos del original (`ref_tramos.mp4` = cuadros 0–51, 129–212, 244–293, 442–513, 540–584, 610–645,
678–699, 701–716, 765–821, 1004–1075, 1188–1272), con HyperFrames 0.10.36:

| Medida | Resultado |
|---|---|
| `measure energy` | **r 0.968, lag 0 s**, peak_ratio 0.96, mean_ratio 0.84 |
| `measure cuts` | 17 de 21 cortes del original a ±1 cuadro: los **15 cortes de plano** (52, 84, 114, 136, 168, 186, 258, 303, 339, 361, 377, 409, 434, 506, 520) caen en el mismo cuadro, más 2 del gancho (36, 48); dentro del gancho el detector marca 4 cambios de estado del original (16, 22, 24, 38) que en la reconstrucción no pasan el umbral, y uno propio (8) |
| `measure look --compare` | luma ×1.05, contraste ×0.97, **saturación ×0.73**, warmth +0.6 → `same_look: false` |

| Técnica | Paridad | Nota |
|---|---|---|
| Destellos de planos + palabra gigante + tiras azules | CASI | tiempos, tamaños y posiciones iguales; la tipografía es Inter Bold condensada (el original usa una grotesca comercial más estrecha) y el plano es dibujado por código, menos denso |
| Cifra que se escribe dígito a dígito | IGUAL | |
| Foto a pantalla con lados desenfocados + flecha + nombre | IGUAL | |
| Fotos en marco sobre negro + bloque de 2–3 renglones | IGUAL | archivo B/N teñido en lugar de fotos a color |
| Palabras enormes detrás del sujeto | IGUAL | máscara MediaPipe; em, interlínea y cuadros de entrada medidos |
| Barra de carga retro | CASI | ritmo y geometría iguales; rótulo de píxeles más delgado y cielo por código menos realista |
| Bloque gris → blanco sobre entrevista | IGUAL | fundido de 16 cuadros con la misma curva |
| Marco que entra deslizando + flecha + número | IGUAL | el ejemplo añade el círculo a mano alrededor del número (variante pedida) |
| Sitio web antiguo a pantalla y en ventanas | CASI | páginas por código (sin marcas): mismas cajas, desplazamiento y cortes; menos detalle que una captura real |
| Bloque palabra por palabra que cruza el corte | IGUAL | |
| Logotipo + cifra que se completa | IGUAL | logotipo genérico propio en lugar de la marca |
| Botón + cursor con clic | CASI | cursor dibujado por código; la página sube igual (−0.09) |
| Cierre negro | IGUAL | |
| Etalonaje global | CASI | saturación 27 % menor y más cálido porque el archivo PD es B/N teñido; con fotos a color (`look_foto: none`) se iguala |
| Laptop que se abre con la foto dentro, ojos macro, juego/BASIC a pantalla, rótulos pequeños sobre planos nocturnos | FALTA | no se rehicieron: son planos de material con corte seco (ver `escenas.md`, «No reconstruido») |

