# DS5JwJEjAAD — «frase apilada con tipografías mezcladas» · análisis medido

Reel de Instagram, 8.43 s, 720×1280, 30 fps, 253 cuadros (0–252). Un solo «plano»: fondo negro y texto. Todo lo de abajo
se midió cuadro por cuadro (diferencia entre cuadros consecutivos y cajas de tinta de cada palabra nueva).

## 1. Lo que NO hay (igual de importante)
- **Sin fundidos ni animación de entrada**: cada palabra aparece completa en 1 cuadro (la diferencia entre cuadros es 0
  salvo en el cuadro de entrada). Tampoco hay escala, rebote, desenfoque ni movimiento de cámara.
- **Sin grano, sin brillo (glow), sin viñeta, sin sombra**: fondo 0–1 de 255 (negro liso; el 0.6–0.8 que aparece en
  algunos cuadros es ruido del códec en los cuadros clave 13, 30, 43, 60, 73). El borde de la letra solo trae el
  suavizado normal y el desenfoque leve de la compresión (≈ σ 0.45 px a 1280 de alto).
- **Sin cortes de imagen**: HyperFrames `measure cuts` devuelve 0 cortes; los «cambios de bloque» son reemplazos de texto.

## 2. Color
- Texto: crema cálido **#f7f0d8** (BGR 216, 240, 247 en el núcleo de las letras; p99.9 = 225, 245, 252). Un solo color.
- Fondo: **#000000**.
- Al codificar con el motor, `#fcf2db` cae en el valor medido (el MP4 baja ~4 niveles el rojo y el azul).

## 3. Tiempos (cuadro de entrada de cada palabra, 30 fps)
| Bloque | Cuadros | Dura | Palabras (cuadro de entrada) | Ritmo |
|---|---|---|---|---|
| 1 | 0–65 | 66 (2.20 s) | 5 · 22 · 37 · 51 (5 cuadros de negro al inicio) | cada 14–17 cuadros |
| 2 | 66–112 | 47 (1.57 s) | 66 · 78 · 90 · 103 | cada 12–13 |
| 3 | 113–163 | 51 (1.70 s) | 113 · 123 · 133 · 143 · 153 | cada 10 |
| 4 | 164–252 | 89 (2.97 s) | 164 · 172 · 181 (última palabra) + ciclo | cada 8–9 |

- El bloque nuevo entra **en el mismo cuadro** en que desaparece el anterior, ya con su primera palabra puesta
  (nunca hay negro entre bloques). La última palabra del bloque queda 10–15 cuadros antes del reemplazo.
- El ritmo **acelera**: 0.5 s por palabra al inicio → 0.33 s → 0.27 s. 16 palabras en 6 s = 2.7 palabras/s.
- **Ciclo de la última palabra** (9 variantes, cambia en seco): entradas en 181 · 190 · 198 · 207 · 215 · 223 · 230 ·
  239 · 246 → duraciones **9, 8, 9, 8, 8, 7, 9, 7, 7 cuadros** (media 8 = 0.27 s; la última se queda hasta el final).

## 4. Bloque: tamaño, posición, renglones
Medidas en píxeles del original (720×1280) y en fracción. x = borde izquierdo de la tinta; base = línea base; xh = alto de x.

| Bloque | Palabra | Voz | x | base | xh | xh/alto |
|---|---|---|---|---|---|---|
| 1 | 1 (8 letras) | serif | 200 | 599 | 24 | 0.0188 |
| 1 | 2 (7 letras) | sans negrita | 262 | 649 | 38 | 0.0297 |
| 1 | 3 · 4 (cortas) | serif | 378 · 457 | 695 | 31 | 0.0242 |
| 2 | 1 (4 letras y comilla) | sans negrita | 228 | 616 | 29 | 0.0227 |
| 2 | 2 · 3 (7 y 2 letras) | serif | 252 · 421 | 653 | 24 | 0.0188 |
| 2 | 4 (3 letras y comilla) | sans negrita | 392 | 693 | 31 | 0.0242 |
| 3 | 1 · 2 (cortas) | sans negrita | 199 · 262 | 610 | 25 | 0.0195 |
| 3 | 3 · 4 (5 letras) | serif | 190 · 398 | 655 | 34 | 0.0266 |
| 3 | 5 (2 letras y dos puntos) | sans negrita | 468 | 698 | 28 | 0.0219 |
| 4 | 1 (3 letras y comilla) | sans negrita | 298 | 586 | 35 | 0.0273 |
| 4 | 2 (3 letras) | sans negrita | 304 | 638 | 43 | 0.0336 |
| 4 | 3 (2 letras, 1.ª variante) | sans negrita | 299 | 704 | 62 | 0.0484 |

Reglas que salen de la tabla:
- **Bloque chico y centrado**: ancho 0.19–0.47 del cuadro (135–338 px), alto 0.09–0.15; centro en **x 0.50, y 0.49–0.50**
  (centros medidos: 358/627, 359/636, 359/641, 365/633). El resto del cuadro es negro: el vacío es parte del estilo.
- **Siempre 3 renglones**, 1–2 palabras por renglón, 3–5 palabras por bloque.
- **Renglones apretados**: el tope de la x del renglón siguiente queda 4–15 px (media **11 px = 0.009 del alto**) bajo la
  línea base del anterior; ascendentes, puntos y comillas tocan o pisan el renglón de arriba.
- **Escalera**: cada renglón arranca más a la derecha que el anterior (bloque 1: 200 → 262 → 378; bloque 2: 228 → 252 →
  392) y el último renglón queda pegado al borde derecho del bloque. En el bloque 3 el segundo renglón es el ancho y
  sale 9 px a la izquierda; el bloque 4 es casi una columna (298 → 304 → 318).
- **Dos voces que se alternan por renglón**: serif tipo Garamond (peso normal, tracking −0.045 em) y grotesca negrita
  tipo Helvetica (tracking −0.065 em, letras que se tocan). Nunca dos renglones seguidos iguales salvo en el bloque final
  (tres renglones sans que crecen: xh 35 → 43 → 62).
- **Tamaños**: alto de x 0.019–0.034 del alto; la palabra fuerte del bloque es 1.25–1.6× la chica. Solo la última palabra
  del video llega a 0.048.
- Separación entre palabras del mismo renglón: 12–23 px (0.35–0.95 × alto de x).
- Comillas rectas (") en la sans, pegadas a la palabra; son parte de la palabra con la que entran.

## 5. Ciclo de tipografías de la última palabra
Mientras cicla, los dos renglones de arriba y la comilla de cierre **no se mueven** (comilla fija en x 406–432, y 645–669).

| # | Cuadros | Variante | Caja de tinta (x0–x1, y0–y1) | Sustituta libre |
|---|---|---|---|---|
| 1 | 181–189 | sans negrita enorme (tapa media comilla) | 299–417, 642–730 | Arimo 700 |
| 2 | 190–197 | plumón delgado manuscrito | 322–400, 657–732 | Covered By Your Grace |
| 3 | 198–206 | didona gorda (fat face) | 318–401, 654–709 | Abril Fatface |
| 4 | 207–214 | brocha gruesa | 317–398, 654–711 | Permanent Marker |
| 5 | 215–222 | mayúsculas finas geométricas | 319–396, 653–695 | Inter 200 en mayúsculas |
| 6 | 223–229 | redonda gorda tipo Cooper | 320–400, 657–705 | Chango |
| 7 | 230–238 | manuscrita inclinada | 318–391, 657–724 | Gochi Hand (+ inclinación 0.12) |
| 8 | 239–245 | mayúsculas estrechas | 327–392, 654–701 | Barlow Condensed Medium en mayúsculas |
| 9 | 246–252 | cursiva fina de alto contraste | 319–395, 647–711 | Instrument Serif Italic |

- De la 2 a la 9 todas se **ajustan al mismo ancho** (65–83 px, media 77 = **0.11 del ancho**), centradas en **x 359**
  (0.499) y con el tope de la x en **y 653–657** (0.512). La 1 es el doble de grande y se ancla como palabra normal.
- Alternan carácter en cada cambio: gruesa ↔ delgada, minúscula ↔ mayúscula, recta ↔ inclinada. No repite ninguna.

## 6. Paridad (reconstrucción `examples/frase_apilada/edl.json`)
La frase del ejemplo es propia: otra idea (encontrar tu voz) y otra construcción (primero… luego… y al final…), con los
mismos 16 golpes en los mismos cuadros. Los 24 cambios de texto caen en los mismos 24 cuadros que el original
(comprobado restando cuadros consecutivos). Color medido en el MP4: (215, 239, 246) contra (216, 240, 247) del original.

| Técnica | Paridad | Nota |
|---|---|---|
| Entrada palabra por palabra en seco, cuadro exacto | IGUAL | 16 palabras en los mismos cuadros |
| Reemplazo de bloque sin negro intermedio | IGUAL | cuadros 66, 113, 164 |
| Bloque apilado y escalonado (posiciones y tamaños) | IGUAL | mismos altos de x, escalera y centro; las x cambian ±20 px porque las palabras son otras |
| Mezcla serif / sans negrita apretada | CASI | EB Garamond y Arimo (libres) en lugar de Garamond y Helvetica comerciales |
| Color crema sobre negro, sin grano ni brillo | IGUAL | ±2 niveles |
| Ciclo de 9 tipografías, 7–9 cuadros cada una | CASI | mismos cuadros y mismo ancho por letra; anclado en la línea base (hay punto final) en vez del tope de la x; las 8 fuentes son sustitutas libres de carácter equivalente |
| Signo de cierre fijo durante el ciclo | IGUAL | punto final en lugar de comilla |
| Suavidad del borde | IGUAL | `soft` 0.45 |
