# DgqYwEnh0Mt — análisis medido (solo el efecto de texto)

> **v2 (dic 2026)**: la letra se volvió a medir a 3× y cuadro a cuadro; los valores que cambian están en la sección 7
> (tipografía Overused Grotesk Black, opacidad 0.835, degradado, bisel, borde, textura lisa y regla de acentos).
> Las secciones 1–6 son la medición v1 y siguen valiendo para tiempo, cortes y cámara.

Reel horizontal 1916×1078, 30 fps, 878 cuadros (29.27 s). Gimnasio en penumbra, cámara en mano, personas entrenando.
Encargo: SOLO el texto. El fondo se usó únicamente para medir. Tiempos en cuadros 1..878 (archivo `tiempos_palabras.txt`).

## 1. Qué es el efecto (hallazgo principal)

**No hay máscara de persona.** La palabra parece ir detrás del sujeto, pero es una ilusión del modo de fusión
**Diferencia** con opacidad ≈ 0.86:

- Ajuste por mínimos cuadrados de 16 tramos de luma (pares de cuadros con y sin texto sobre el mismo fondo, 6/7 y 143/144):
  | modelo | opacidad | color de la capa (RGB) | error RMS |
  |---|---|---|---|
  | **diferencia** | **0.858** | (216, 212, 218) | **25.7** |
  | exclusión | 0.852 | (215, 210, 216) | 36.5 |
  | normal | 1.00 | (169, 164, 165) | 55.2 |
- Luma del texto según el fondo que tiene debajo: fondo 9 → 180 · 25 → 171 · 45 → 161 · 84 → 145 · 121 → 35–83 · 157 → 75.
  Sobre negro sale gris claro; sobre la sudadera clara, la piel o la camiseta blanca se oscurece y se tiñe del
  complementario (oliva, caqui, café). Por eso «el sujeto tapa la palabra».
- Prueba: en todos los cuadros con la palabra encima del sujeto las letras siguen completas (oscuras, no ausentes).
  Una barra negra de máquina en primer plano también «pasa delante» en los primeros cuadros: es la misma fusión
  (fondo casi negro → texto claro; fondo gris del piso → texto más oscuro).
- Respuesta a las preguntas del encargo: ¿máscara de persona? no · ¿solo la persona más cercana? no aplica: oscurece
  todo lo claro (personas, piso iluminado, lámparas) · ¿borde suave? el «borde» es el del propio fondo, sin pluma.

## 2. Tipografía y tamaño

| Medida | Valor |
|---|---|
| Familia | grotesca negra tipo Helvetica Black. Libre más parecida: **Inter Black (opsz 32, wght 900)**, OFL, IoU 0.85–0.89 contra la tinta medida (Figtree 900 0.82, Onest 900 0.83, Montserrat Black 0.78, Archivo Black 0.60) |
| Alto de mayúscula | 125 px = **0.116 H** (cap de 458 a 582 px en 6 palabras de fondo limpio). Igual para todas las palabras (no se ajusta al ancho) |
| Tracking | **+0.01 a +0.02 em** (anchos medidos: 6 letras 733 px, 7 letras 820, 10 letras 1131, 13 letras 1430) |
| Posición | centro de la tinta x **0.4997**, centro de la mayúscula y **0.482** (no 0.45). Tope de mayúscula 0.425, línea base 0.540 |
| Ancho máximo visto | 13 letras = 0.747 W |
| Mayúsculas | siempre, con tildes |

## 3. Relleno, color, sombra

- Degradado vertical medido sobre negro (luma por altura de la mayúscula): 0 % → 208, 5 % → 190, 12 % → 186,
  20 % → 173, 28–85 % → ≈ 168, 90 % → 183, 95 % → 196, 100 % → 215. Bordes claros, centro ≈ 0.80 del borde (aspecto metálico).
- Color sobre negro: RGB (182, 177, 180) → **#b6b1b4** medio, #d6d1d4 en los bordes (neutro apenas cálido).
- Textura propia de cada palabra (no fija en pantalla: 0.27–0.33 de coincidencia entre cuadros de la misma palabra,
  0.00–0.05 entre palabras distintas): rayones finos de 1–2 px, motas y 1–2 esquirlas de vidrio grandes en cuña.
  ≈ 1.2 % de los píxeles de la letra quedan 25+ niveles más oscuros.
- **Sin sombra y sin resplandor**: el anillo a 4–14 px fuera de la letra tiene la misma luma que el fondo lejano (14.3 contra 14.0).

## 4. Tiempo

| Medida | Valor |
|---|---|
| Palabras | 66 en 29.3 s |
| En pantalla por palabra | media 10.8 cuadros (0.36 s), mediana 11, mínimo 1, máximo 25 |
| Palabras por segundo | 2.26 global · **2.77 mientras hay voz** |
| Relación con la longitud | correlación letras-duración 0.90 · 2.05 cuadros por letra · 1–3 letras ≈ 5 cuadros, ≥ 7 letras ≈ 17 |
| Huecos sin texto | 10: 1, 5, 23, 5, 9, 9, 20, 4, 71 y 5 cuadros (pausas de la voz) |
| Cuadros con texto | 81.5 % |
| Entrada / salida | **corte seco de 1 cuadro**: luma y caja idénticas del primer al último cuadro; sin fundido, escala, desenfoque ni movimiento |
| Una palabra a la vez | sí; nunca se encadenan dos |

## 5. Cámara y cortes

- El texto **no sigue a la cámara**: la caja de la palabra queda fija al píxel mientras el plano en mano se mueve.
- Cortes del original (HyperFrames, base 1): 69, 240, 291, 332, 464, 526, 570, 586, 591, 607, 612, 626, 631, 650, 665, 670, 685, 694, 875.
- El texto **cruza los cortes** y cambia con la voz, no con el montaje: solo 4 de 19 cortes caen a ±1 cuadro de un cambio
  de palabra; uno termina justo una palabra (570) y otros tres caen dentro de pausas (332, 464, 685).

## 6. Reconstrucción y paridad (tramo 0–15.33 s, 460 cuadros)

Ejemplo `examples/palabra_detras/` (material de dominio público, texto propio, tiempos del original).

HyperFrames 0.10.36:
| Medida | Resultado |
|---|---|
| `measure cuts` reconstrucción | 4 cortes en 68, 239, 290, 331 (base 0) = los 4 del original en el tramo |
| `measure energy` cuadro completo | r **0.72**, lag **0 s**, mean_ratio 0.92, peak_ratio 1.24 |
| `measure energy` banda del texto (y 390–690) | r 0.60, lag 0 s, mean_ratio 0.72 (el original suma cámara en mano y ráfaga de destellos en 1.7–2.3 s) |
| `measure look` banda del texto | **same_look true**: luma 1.09, contraste 0.94, saturación 1.06, calidez −3.6 |
| `measure look` cuadro completo | luma 1.34 (nuestro fondo es más claro que el gimnasio; fuera del alcance) |
| Cambios de palabra detectados por diferencia de banda | 39 de 44 a ±1 cuadro del original (el resto es ruido del detector por la cámara en mano) |
| Geometría (misma palabra de prueba, mismo cuadro) | alto de mayúscula 125 = 125 px; tope 457/458; anchos −3 % a +0.3 % |
| Luma del relleno sobre negro | centro 168–170 contra 168 · borde superior 183–188 contra 186–190 |

| Técnica | Estado | Nota |
|---|---|---|
| Una palabra centrada que cambia con la voz | IGUAL | mismos cuadros de entrada y salida |
| Corte seco, sin animación | IGUAL | |
| Fija en pantalla, cruza cortes | IGUAL | |
| Fusión diferencia 86 % («detrás» del sujeto claro) | IGUAL | el efecto se lee igual; nuestros sujetos son trajes oscuros con cara clara |
| Tipografía | CASI | Inter Black en lugar de la grotesca comercial; R de pata diagonal en vez de vertical |
| Tamaño, tracking, posición | IGUAL | |
| Degradado metálico y color | IGUAL | |
| Textura de rayones y esquirlas | CASI | procedural y con semilla por palabra; el patrón exacto no se puede recuperar |
| Sin sombra ni resplandor | IGUAL | |

## 7. Revisión v2 (dic 2026): el texto igual al original

Motivo: el texto de la v1 se veía distinto al de cerca (R de pata diagonal, rayones de más, gris sucio, acentos mal
puestos). Se midió de nuevo sobre los 878 cuadros, con recortes a 2–5× y estadísticas por fila, por borde y por columna.

### 7.1 Otros textos
Solo existe la palabra central. No hay título, subtítulo, marca de agua ni @: lo demás que se lee son letreros del
gimnasio (ALDA GYM). Ninguna palabra va delante o detrás de verdad (la mancuerna, la piel y la sudadera la oscurecen por
la fusión, no la tapan). El reel acaba en negro (cuadros 869–878) sin texto.

### 7.2 Fusión (re-ajuste con 17 pares de cuadros alineados con y sin texto, 210 000 px de la meseta)
| luma del fondo | 7 | 22 | 40 | 60 | 80 | 100 | 140 | 160 | 185 | 220 |
|---|---|---|---|---|---|---|---|---|---|---|
| luma del texto | 176 | 168 | 154 | 138 | 127 | 121 | 82 | 75 | 57 | 47 |
Pendiente −0.67 mientras el fondo es más oscuro que la capa → **diferencia con opacidad 0.835**; capa ≈ 216 de luma en la
meseta (RGB ≈ 216, 210, 212; en el plugin `#dbd5d7` porque la textura baja la media ≈ 2 %). Por encima de 216 la recta es `fondo − 180`, también de diferencia.

### 7.3 Tipografía
Ajuste de máscara (IoU con tracking y ancho libres, 8 palabras, píxeles de fondo dudoso excluidos):
| Fuente (OFL) | IoU medio | tracking | ancho | palabras de fondo limpio |
|---|---|---|---|---|
| **Overused Grotesk 900** | **0.776** | −0.015 em | 1.00 | 0.92 · 0.89 · 0.91 · 0.92 |
| Mona Sans 900 | 0.766 | −0.015 | 1.015 | 0.91 · 0.89 · 0.90 · 0.87 |
| Inter Black (v1) | 0.751 | −0.010 | 1.045 (hay que estirarla) | 0.90 · 0.83 · 0.88 · 0.88 |
| Archivo, Zalando Sans, Public Sans, Be Vietnam, Heebo, Libre Franklin, Gabarito, Figtree, Red Hat, Hanken, Schibsted, Wix, Gothic A1, Noto, Hubot | 0.60–0.75 | | | |
Overused Grotesk imita a propósito la Helvetica: R de pata vertical, G con espolón, S y C de remates horizontales, como
el reel. Grosor: astas de 37 px a 125 de mayúscula (wght 900 da 37; 850 da 35; 800 da 33). Anchos contra el original:
VOTO −0.4 %, CUERPO −1.1 %, SUPERAR +1.1 %, REFORZADO −0.1 %, VINCULANTE +0.3 %, PERMITIÉNDOLE −0.4 %, LÍMITES +1.5 %,
FÍSICOS +0.1 %.

### 7.4 Posición y acentos
- Mayúscula de 457.5 a 582.6 px (borde al 50 %, sub-píxel, 4 palabras) → 125.1 px, centro y 520.05 / 1078 = 0.4824.
- **Las palabras con tilde bajan 14 px**: mayúscula de 471 a 596 (PERMITIÉNDOLE, LÍMITES, FÍSICOS). El acento mide
  27 × 48 px y empieza en la fila 435 (9 px de aire hasta la mayúscula). Regla: el bloque baja 0.39 de lo que sube el
  acento (36 px → 14 px). Overused dibuja el acento de 33 px: se encoge a 0.82.

### 7.5 Relleno sobre negro (luma por fila, astas a más de 5 px del borde, 14 cuadros de fondo ≈ 9)
| fila de la mayúscula | 2–6 % | 10 % | 15 % | 20–55 % | 66–80 % | 85 % | 90 % | 95 % | 98–99 % |
|---|---|---|---|---|---|---|---|---|---|
| luma | 203 | 192 | 185 | 172–175 | 168 | 178 | 190 | 198 | 218–228 |
El perfil va por **posición en la mayúscula**, no por bisel: el borde de arriba de un brazo intermedio (E, F) está en
170, igual que la meseta. Fuera de la mayúscula (acento) toma el valor de arriba: el acento sale claro (186–205).

### 7.6 Borde y bisel (meseta, por distancia al borde)
| px | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| borde que mira arriba | 135 | 172 | 172 | 172 | 172 |
| borde que mira a la izquierda | 121 | 168 | 174 | 174 | 174 |
| borde que mira a la derecha | 112 | 147 | 165 | 171 | 172 |
| borde que mira abajo | 124 | 126 | 148 | 166 | 169 |
Hay un filo oscuro de 2–3 px abajo y a la derecha (como una sombra interior con luz de arriba a la izquierda) y un
borde blando de ≈ 0.6 px. En la línea base no hay filo oscuro: ahí manda el filo brillante del degradado (228).
Fuera de la letra no hay sombra ni resplandor.

### 7.7 Textura
Fija para cada palabra (correlación de columnas 0.90–0.96 dentro de la palabra, ≈ 0 entre palabras). Vista a 2×: relleno
liso con manchas amplias, pocos rayones finos y cortos (algunos largos en diagonal, a veces con filo claro), muescas
cortas y gruesas, motas. ≈ 1.1 % de la letra 25+ de luma más oscura (v1 daba 2.4 %). Las vetas verticales que se ven
al ampliar el contraste son en buena parte el fondo asomando por la fusión.

### 7.8 Entrada y salida
Corte seco confirmado en 25 palabras: la luma del primer cuadro es la del cuadro medio (±1) y la caja no cambia.

### 7.9 Paridad v2 (ejemplo `examples/palabra_detras/`, 0–15.33 s)
| Medida | v1 | v2 |
|---|---|---|
| Fuente: R/G/S/C | Inter (R diagonal) | IGUAL de forma (tipo Helvetica) |
| Ancho de palabra | −3 % a +0.3 % | −1.1 % a +1.5 % |
| Mayúscula (px a 1078) | 457–582 | 457.4–582.5 (orig 457.5–582.6) |
| Palabra con tilde | no bajaba | baja 14 px = original (471–596) |
| Meseta sobre negro (luma por fila) | 172 | 172–173 (orig 172–175) |
| Banda de arriba / valle / filo de abajo (3 últimas filas) | 195 / 172 / 198 | 200–205 / 168 / 210·220·227 (orig 203–206 / 168 / 208·218·228) |
| Bisel bajo un brazo a 2–3 px | no | 129 / 149 (orig 126 / 148) |
| % de letra 25+ más oscura | 2.35 % | 0.8 % (orig 1.13 %; parte es fondo que asoma) |
| `measure look` banda (crop 1920×302 a y 389) | same_look true, luma 1.09 | **same_look true**, luma 1.10, contraste 0.98, saturación 0.95, calidez −3.1 |
| `measure cuts` | 68, 239, 290, 331 | 68, 239, 290, 331 (= original) |
| `measure energy` banda | r 0.60, lag 0 | r 0.63, lag 0, mean_ratio 0.68 |
| Cambios de palabra | 39/44 ±1 | 43/44 ±1 (los otros son cortes de plano) |
