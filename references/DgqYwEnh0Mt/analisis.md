# DgqYwEnh0Mt — análisis medido (solo el efecto de texto)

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
