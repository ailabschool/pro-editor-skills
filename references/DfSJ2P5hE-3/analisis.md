# DfSJ2P5hE-3 — «portal en el iris» (análisis medido)

Reel horizontal 1916×1078, 23.976 fps, 175 cuadros (7.3 s). Solo lo visual. Sin texto en pantalla.
Es un palíndromo: piel → látigo al ojo → espera → la pupila se vuelve ventana → empuje → ráfaga a cuadro completo →
la imagen regresa a la pupila → retroceso → espera → látigo a la piel.

## Línea de tiempo (cuadros)

| Cuadros | Qué pasa |
|---|---|
| 0–3 | Piel sobre la ceja (macro), casi quieta |
| 4–7 | Látigo vertical hacia abajo con desenfoque de movimiento; desplazamiento restante ≈ 1.2 → 0.62 → 0.30 → 0.08 altos |
| 8–22 | Ojo macro en espera (15 cuadros); respiración de +1 % |
| 23 · 24 · 25 | La pupila parpadea: **blanco · negro · blanco** (1 cuadro cada uno) |
| 26–31 | Ventana con textura (3 imágenes × 2 cuadros); el ojo crece +1 %/cuadro |
| 32–60 | Empuje: el radio de la ventana crece ≈ **+0.0235 H por cuadro** (lineal en radio); imagen nueva cada 2 cuadros |
| 61–117 | Ráfaga a cuadro completo: 57 cuadros, 9 planos de 6 cuadros + uno de 7 (ver abajo) |
| 118–151 | Regreso: la imagen vuelve a ser ventana (r 0.82 H) y encoge ≈ **−0.0185 H por cuadro** |
| 152–156 | Pupila normal; retroceso final (escala 1.54 → 1.0 en 4 cuadros) y frenazo en seco |
| 156–166 | Espera (10 cuadros) |
| 167–170 | Látigo hacia arriba (espejo del de entrada) |
| 171–174 | Piel |

## Ojo y cámara

- Pupila en **(0.464 W, 0.445 H)**; ese punto no se mueve en todo el zoom (ancla de la escala).
- Radio de la pupila en espera **0.117 H**; radio del iris **0.455 H** (el iris casi llena el alto).
- La ventana ES la pupila: mismo centro y mismo radio (0.119 H en el cuadro 23). No es un círculo que crece aparte:
  escala del ojo = radio de la ventana / 0.117.
- Radio de la ventana (r/H) por cuadro: 23 .119 · 25 .121 · 28 .125 · 30 .127 · 32 .131 · 36 .212 · 38 .272 · 40 .320 ·
  42 .372 · 44 .420 · 46 .455 · 48 .523 · 52 .616 · 54 .675 · 56 .694 · 57 .745 · 59 .764 → corte a cuadro completo en 61.
  Regreso: 120 .790 · 122 .763 · 124 .717 · 126 .690 · 128 .651 · 130 .617 · 132 .567 · 134 .535 · 136 .502 · 138 .464 ·
  140 .423 · 142 .386 · 144 .345 · 146 .314 · 147 .296 · 148 .277 · 149 .256 · 150 .238.
- La ventana nunca llega a tapar el cuadro (haría falta r ≥ 1.02 H): en 0.76 H se **corta** a cuadro completo. Al volver
  aparece ya en 0.82 H.
- Escala máxima del ojo ≈ 6.5×: es un fotograma ampliado, se ve blando (no hay detalle nuevo).
- Borde de la ventana: **duro, sin brillo ni aro**; contorno apenas irregular (máscara de rotoscopia chica ampliada, ±2 %).
- Contenido dentro de la ventana: a ~60 % de escala cuando la ventana es chica y a 100 % cuando casi llena; en 56–60
  ya está en la misma posición que tendrá a cuadro completo (el corte de 61 no salta).

## Ráfaga (cadencia)

Regla: **cada imagen dura 2 cuadros** (12 imágenes por segundo) y **cada motivo dura 6 cuadros** en tres estados:
positivo · negativo (o gris oscuro) · positivo/negativo claro. Cortes secos; entre estados solo cambia el etalonaje
y a veces un salto de escala de 5–25 %.

| Cuadros | Motivo | Estados (2 cuadros c/u) |
|---|---|---|
| 44–55 (ventana) | Multitud en silueta | pos · neg · pos · pos (otro encuadre) · neg · pos |
| 56–60 (ventana) | Ojo en caracteres | negro (1) · blanco (2) · negro (2) |
| 61–66 | Ojo en trama de puntos | negro · blanco · negro con dos saltos de escala (1.25, 1.5) |
| 67–72 | Mallas de alambre 3D | negro (2 escalas) · blanco · negro |
| 73–78 | Manos en líneas de escaneo | negro (1.3× borroso, luego normal) · blanco · negro |
| 79–84 | Figura entre ondas | negro · blanco · negro |
| 85–91 | Cráneo/cerebro → columna simétrica | 7 cuadros: imagen · disolvencia 60 % · tinta vino · B/N · B/N con mancha gris · negativo ampliado · negativo |
| 92–97 | Ilustración de venas | color (rojo sobre azul noche) · gris oscuro · claro |
| 98–103 | Cuerpo con órganos | color (rojo + azul) · gris · negativo oscuro |
| 104–109 | Túnel de luz con figura | color · B/N · negativo |
| 110–115 | Manos en cámara térmica | color · oscuro · negativo claro |
| 116–121 | Radiografía de mano | color a cuadro completo (2) · gris en ventana (2) · negativo en ventana (2) |
| 122–145 (ventana) | Árbol de venas, 2 imágenes alternadas | pos · neg · pos, cuatro veces |
| 146–151 (ventana) | Túnel (color, B/N) y manos | 2 cuadros c/u |

## Etalonaje (HyperFrames `measure look`, video completo)

Original: luma 89.8 · contraste 49.5 · saturación 0.229 · parte B/N 0.33 · calidez 16.8.
Ojo: castaño cálido, piel rosada, blando. Ráfaga: casi todo blanco y negro puros; color solo en 5 motivos
(rojo, azul, arcoíris del túnel, falso color térmico, azul/naranja de la radiografía).

## El ejemplo de hoy
`examples/portal_iris` («Un parpadeo», 315 cuadros) aplica estas medidas a tomas filmadas. La tabla que sigue es de la
reconstrucción anterior de 175 cuadros, con ojo generado; quedó en el historial del repo.

## Paridad de la reconstrucción anterior (175 cuadros)

HyperFrames 0.10.36, video completo: **energy r = 0.927, lag 0 s, mean_ratio 1.05, peak_ratio 0.99**;
look: luma ×1.10, contraste ×0.93, saturación ×1.21, parte B/N igual (0.33), `same_look: true`.

| Técnica | Estado | Nota |
|---|---|---|
| Látigo vertical de entrada y salida (4 cuadros, desenfoque) | IGUAL | mismos cuadros y desplazamientos |
| Espera con respiración | IGUAL | |
| Parpadeo blanco/negro/blanco de la pupila | IGUAL | |
| Ventana = pupila (centro, radio por cuadro) | IGUAL | tabla de radios medida |
| Borde duro apenas irregular | IGUAL | `dentado` 0.018 |
| Corte a cuadro completo en 61 y regreso en 118 | IGUAL | |
| Cadencia 2 cuadros por imagen, 6 por motivo, pos/neg | IGUAL | |
| Saltos de escala dentro del motivo | IGUAL | |
| Disolvencia + simetría del motivo de 7 cuadros | CASI | misma receta, otra imagen (grabado CC0 en espejo) |
| Retroceso final y frenazo | IGUAL | |
| Ojo macro | CASI | generado por código: forma, color y encuadre iguales; menos fotográfico (sin piel real ni reflejo de ventana detallado) |
| Motivos de la ráfaga | CASI | sustituidos: grabados CC0 del Cleveland Museum + gráficos por código; mismo papel en el montaje, distinto dibujo |
| Etalonaje | CASI | el ojo generado es un poco más cálido y saturado (+21 % saturación global) |
