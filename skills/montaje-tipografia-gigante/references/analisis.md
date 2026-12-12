# DcGS94iz3xD — montaje cinematográfico con tipografía gigante (medición)

Original: Instagram DcGS94iz3xD, 12.44 s, **311 cuadros a 25 fps**, 1620x1080 (3:2). Solo visual.
Datos crudos: `perframe.txt` (diferencia, luma, saturación, cobertura de rojo por cuadro), `grade.txt` (Y5/Y50/Y95, sat, Lab a/b, R−B, viñeta por cuadro sin el texto). Scripts: `cuts_tg.py`, `redbox_tg.py`, `grade_tg.py`.

## Estructura (cuadros, base 0)
| Tramo | Cuadros | Qué |
|---|---|---|
| Ráfaga de detalles 1 | 0–73 | 22 planos de 1–14 cuadros: negativo con lente, retrato B/N, consola cálida con empuje, manos B/N, timeline, objeto en la mesa, manos escribiendo (10), interfaces, reloj, cuarto, ojo macro (14) |
| Palabras rojas | 74–200 | 22 palabras, 4.6 cuadros de media (5.4 palabras/s) sobre cuarto cálido → escritorio en bosque oscuro → hueco de 20 cuadros sin texto → noche → exteriores con árboles → cuarto rojo |
| Ráfaga de detalles 2 | 201–262 | barrido, cara iluminada por pantalla (11), negativo, 9 interfaces de color (1–6 cuadros), celular (8+8) |
| Ojos y cierre | 263–310 | ojo cálido (8), ojo claro (2), portada de libro (3), ojo neutro (2), manos en teclado (2), ojo azul (6), destello, perfil (10), velo blanco (1), persona en escritorio (12), negro (1) |

Cortes: 73 cambios fuertes (dif. media > 18 en 270x180) en 311 cuadros = **un corte cada 4.3 cuadros (0.17 s)**. Planos más largos: 20 (cuarto sin texto), 14 (ojo), 14 (exterior), 12 (cierre). Muchos planos son de 1 cuadro (destellos, negativos, barridos).

## Palabras gigantes (medidas en 1620x1080)
- Color **#FE0300** (BGR medido 0, 3, 254 en las 127 cuadros con texto): rojo puro, **opaco, sin mezcla ni transparencia, sin sombra**, no lo toca el grano ni la viñeta (va encima del acabado).
- Alto: línea de mayúsculas en **y = 0.000** y base en **y = 0.992** del cuadro (la letra ocupa todo el alto).
- Centrado horizontal: centro de la caja = 0.49–0.51 en todas.
- Ancho = ancho natural × **0.35–0.37** (letra estirada ~2.8× a lo alto). Medido: DO 0.480, YOU 0.695, PLAN 0.784, TO 0.455, IF 0.245, THIS 0.690, OF 0.446, OUT 0.668, THAT 0.843, EVEN 0.827, MY 0.491 del ancho. Con Inter Bold la compresión que reproduce esos anchos es 0.352 (desv. ±0.016) sin tracking; con tracking −0.05 em, 0.37.
- Palabras largas se topan en **0.98–1.0 del ancho** (WHOLE 0.012–0.994, DREAM 0.000–0.999, DOESN'T 0.016–0.998, CONSCIOUSNESS 0.005–0.994): se aprietan aún más en horizontal.
- Letra: grotesca tipo Helvetica Bold (R de pierna recta, O redonda), letras que casi se tocan, bordes algo “derretidos” (compresión). Libre más parecida: **Inter Bold (OFL, ya en kit/fonts)**; Anton/Bebas/Oswald son condensadas de origen y sus proporciones no coinciden.
- Duración por palabra (cuadros): 4,3,3,4,5,5 | hueco 1 | 3,5,4,6 | hueco 20 | 5,3,7,8,3 | 1 | 2 | 1 | 3,7,5,7 | 1 | 5,6. Una sola palabra en pantalla, corte seco de palabra a palabra (sin animación de entrada).
- El texto **no respeta los cortes del fondo**: el fondo cambia debajo de la misma palabra (cuadros 149, 178, 192) y la palabra cambia sobre el mismo plano.
- El primer cuadro de la secuencia (74) es un destello quemado con la palabra encima.

## Etalonaje por plano (sin el texto)
| Familia | Y50 | Y95 | Sat (HSV) | Lab a / b | R−B |
|---|---|---|---|---|---|
| Tungsteno (cuarto, manos, reloj, consola) | 33–76 | 90–138 | 180–206 | +10..+24 / +17..+34 | 47–101 |
| Ojo macro cálido | 19 | 93 | 175 | +10 / +9 | 33 |
| Interfaces (pantallas) | 10–22 | 36–82 | 112–151 | −3..+1 / 0..+4 | −5..+11 |
| Exteriores con árboles | 70–104 | 155–221 (tope 221) | 48–64 | −2..0 / +7..+12 | 15–25 |
| Noche | 5–7 | 30–40 | 185–199 | 0 / +3 | 6–9 |
| B/N (retrato, manos) | 79–117 | 204–217 | 38–104 | 0 / +4 | 8 |
| Ojo azul | 41 | 81 | 162 | +1 / −16 | −40 |
| Destello quemado (20, 49, 54, 74, 198, 286) | 223 | 255 | 157–212 | — / +56..+68 | 148–201 |

Contraste alto con negros aplastados (Y5 2–15), altas luces topadas (~221 salvo destellos). Viñeta fuerte y circular en pantallas (esquinas al 25–38 % del centro).

## Técnicas
1. **Destello quemado de 1 cuadro** (20, 49, 54, 74, 198, 286): la misma imagen con ganancia enorme por canal: R satura primero (rojo), luego G (amarillo), luego B (blanco). Abre o cierra planos.
2. **Negativo de alto contraste** (0–1, 58–59, 214, 253): negro, medios azules, luces blancas, bordes amarillos/azules por canales desfasados; en 0–1 con borde redondeado de lente.
3. **Barrido (whip)** con desenfoque direccional (15, 22, 36, 201–202, 203, 231–233, 241–242, 254); en 231–233 y 254 con aberración cromática.
4. **Velo claro** de 1 cuadro (297): lavado rosado ~60 %.
5. **Interfaces en macro**: pantallas fotografiadas inclinadas con desenfoque de foco y viñeta circular de lente.
6. **Ojo macro** con el reflejo de una pantalla del editor en el iris; tres tonos (cálido, claro, azul).
7. **Portada de libro con un ojo** sostenida frente a una camisa (273–275).
8. Cámara: casi todo fijo; empuje corto en la consola (7–10), deriva mínima en el ojo, cámara en mano en exteriores. Cuadros repetidos (imagen sostenida 2 cuadros) en manos escribiendo.

## Paridad (reconstrucción `examples/tipografia_gigante`, 311 cuadros, mismos tiempos)
HyperFrames 0.10.36:
- `measure energy`: **r 0.751, lag 0 s, mean_ratio 1.12, peak_ratio 0.95**.
- `measure look`: **luma 0.93, contraste 1.03, saturación 1.09, warmth −8.2, same_look: true**.
- Cortes (misma regla de diferencia > 18): ref 73, mío 64; **64 de 64 coinciden ±1 cuadro** con un corte del original (los 9 que faltan son cambios internos del material original: cámara en mano y saltos de luz dentro del mismo plano).

| Técnica | Estado | Nota |
|---|---|---|
| Palabra roja gigante (color, alto, centrado, ancho, tope, tiempos) | IGUAL | medidas al cuadro; Inter Bold estirada |
| Ritmo de cortes / duración de cada plano | IGUAL | tabla de 71 planos con los cuadros del original |
| Destello quemado de 1 cuadro | IGUAL | rojo→amarillo→blanco; en material oscuro sale más naranja |
| Negativo alto contraste con bordes de color | CASI | colores bien; el borde de lente es más simple |
| Barrido con desenfoque / aberración | IGUAL | |
| Velo claro de 1 cuadro | IGUAL | |
| Etalonaje tungsteno / exteriores / azul / B/N | IGUAL | look medido igual por HyperFrames |
| Viñeta circular en pantallas | IGUAL | |
| Interfaces de editor | CASI | originales y genéricas, menos detalle que capturas reales |
| Ojo macro con reflejo | CASI | generado por código, más plano y frontal que la foto macro |
| Portada de libro con ojo | CASI | portada propia (texto + ojo generado) sobre camisa a cuadros generada |
| Personas (retrato, cara iluminada, perfil) | CASI | sustituidas por Prelinger (oficina 1947, consola SAGE 1956) |
| Exteriores con árboles | CASI | Prelinger 1950s a 320x240: más suaves que el original |
