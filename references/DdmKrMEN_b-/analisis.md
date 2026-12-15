# DdmKrMEN_b- — análisis cuadro a cuadro («silueta roja con ventanas»)

Fuente: reel de Instagram DdmKrMEN_b-. **8.78 s, 263 cuadros, 29.97 fps, 1920×1080 (horizontal), sin texto en pantalla.**
Es el resultado final de la técnica que enseña el tutorial DdpGgJpO6Gs (`../DdpGgJpO6Gs/notas_tutorial.md`). Solo se midió lo visual.
Nada del reel se reutiliza: la reconstrucción usa una persona dibujada por código y dos fotos de cielo de dominio público.

Reconstrucción: `examples/siluetas_contraste/build_edl_reel.py` → `edl_reel.json` (escena `sa_silueta_reel` de `kit/fx/sa_siluetas_contraste.py`).

## 1. Línea de tiempo (cuadros, base 0)

| Cuadros | Dur. | Plano | Qué se ve |
|---|---|---|---|
| 0–57 | 58 (1.94 s) | 1 · busto de espaldas | Silueta negra sobre rojo. La persona levanta la cabeza: el tope sube 192 px (17.8 % del alto), frenando (134 px en los primeros 29 cuadros, 58 en los siguientes 28). Cámara fija: el ancho de hombros no cambia (sin zoom). |
| 58–62 | 5 | 1 | Ventana 1 sobre el rojo: franja vertical con la persona recortada sobre blanco («claro»). |
| 63–67 | 5 | 1 | Ventana 2: rectángulo abajo con el negativo de luminancia (saco blanco, cielo azul marino). |
| 68–72 | 5 | 1 | Ventana 3: rectángulo arriba a la derecha con el plano natural. |
| 73–121 | 49 (1.63 s) | 1 | Plano natural completo (cielo azul lavanda, persona casi negra). |
| 122–209 | 88 (2.94 s) | 2 · figura lejos | Corte seco a plano abierto natural. Los brazos suben: 52° bajo la horizontal → 29° (cuadro 165) → 16° (209). Cámara fija. |
| 210–216 | 7 | 2 | Ventana roja 1 sobre el natural, a la altura de la cabeza. |
| 217–221 | 5 | 2 | Ventana roja 2 sobre los brazos (con filo negro arriba). |
| 222–226 | 5 | 2 | Ventana roja 3: franja horizontal a todo lo ancho. |
| 227–262 | 36 (1.20 s) | 2 | Rojo a cuadro completo; los brazos terminan horizontales (8° → 0°). |

Cortes (cambio medio de cuadro > 5): **58, 63, 68, 73, 122, 210, 217, 222, 227**. Todos secos. Las ventanas **no se animan**: cada una
aparece ya en su sitio, se queda quieta sus 5–7 cuadros (0.17–0.23 s) y la siguiente la reemplaza por corte. El «barrido» es la
sucesión de tres ventanas distintas, no una máscara en movimiento. La imagen de dentro sí sigue corriendo.

## 2. Ventanas (px de 1920×1080 → fracción del cuadro)

| Cuadros | x0–x1 (px) | y0–y1 (px) | x0, y0, x1, y1 (fracción) | Tamaño | Fuera | Dentro |
|---|---|---|---|---|---|---|
| 58–62 | 786–1134 | 0–1080 | .4094, 0, .5906, 1 | 18.1 % × 100 % | silueta roja | claro |
| 63–67 | 280–1640 | 565–1080 | .1458, .5231, .8542, 1 | 70.8 % × 47.7 % | silueta roja | negativo |
| 68–72 | 609–1658 | 63–673 | .3172, .0583, .8635, .6231 | 54.6 % × 56.5 % | silueta roja | natural (×0.9) |
| 210–216 | 623–1360 | 447–654 | .3245, .4139, .7083, .6056 | 38.4 % × 19.2 % | natural | silueta roja (×0.93) |
| 217–221 | 268–1654 | 680–946 | .1396, .6296, .8615, .8759 | 72.2 % × 24.6 % | natural | silueta roja (×0.93) |
| 222–226 | 0–1920 | 455–898 | 0, .4213, 1, .8315 | 100 % × 41.0 % | natural | silueta roja (×0.93) |

- Bordes duros (1–2 px de suavizado). Sin sombra ni contorno.
- Filos: en 217–221 hay una banda negra de 4 → 8 px pegada al borde superior (crece ~1 px por cuadro); en 63–67, una línea
  clara de 2 px en el borde superior. Son restos de la capa enmascarada; se reproducen con `filo`.
- Secuencia del plano 1: ventana angosta y alta → ancha abajo → mediana arriba a la derecha → todo. Secuencia del plano 2:
  chica al centro → ancha más abajo → franja completa → todo. En los dos casos el área crece: 18 % → 34 % → 31 % → 100 % y
  7 % → 18 % → 41 % → 100 %.

## 3. Rojo (tono, saturación, curva)

- **Un solo canal.** En todo el cuadro G = 0 y B = 0: tono 0°, saturación 100 % (S = 255 en los percentiles 5 y 50). No es
  «multiplicar por #e60000»: es el canal rojo con una curva.
- **Curva exponencial sobre la luminancia Y del plano natural** (mediana por tramo, plano 2):

  | Y natural | 77 | 92 | 107 | 122 | 137 | 152 | 167 | 182 | 197 | 212 |
  |---|---|---|---|---|---|---|---|---|---|---|
  | R del rojo | 43 | 52 | 63 | 76 | 95 | 120 | 150 | 186 | 226 | 251 |

  Cada 15 niveles de Y el rojo se multiplica por ≈1.23. Ajuste: **R = exp(2.663 + 0.0139·Y)** (plano abierto, error 11 %) y
  **R = exp(3.181 + 0.0113·Y)** (plano cerrado, error 4 %).
- Valores típicos: plano 1, mediana **#a30000** (V 5/25/50/75/95 = 68/145/163/177/195); plano 2, mediana **#960000**
  (V = 56/92/150/213/251).
- Al saturar, el rojo vira a rosa: con R ≥ 249 el azul sube a 9–37 (pico **#fe0025**). Solo el 5 % del cuadro pasa de R = 250.
- Viñeta suave en el plano abierto: caída logarítmica 0.124·r² (esquinas ≈ ×0.88). El plano cerrado no la necesita.
- No hay sol ni resplandor añadido: la zona brillante alrededor de la figura es el cielo claro pasado por la curva.
- Persona: negro puro (#000000, 33.8–35.4 % del cuadro en el plano 1; 8.8 % en el plano 2).
- Dentro de una ventana el rojo es 7 % más oscuro que el rojo final a cuadro completo (cociente mediano 0.93).

## 4. Plano natural

| | Plano 1 (cerrado) | Plano 2 (abierto) |
|---|---|---|
| Cielo, mediana | **#96a9d7** (tono 222°, S 78/255) | **#9ea8bb** (tono 216°, S 41/255) |
| Luminancia del cielo, percentiles 1·5·25·50·75·95·99 | 73·96·156·169·178·186·192 | 65·95·135·167·193·207·212 |
| Persona | #02000b (p95 #100d25) | #010102 (p95 #09091a) |
| Nitidez del cielo | muy desenfocado (var. laplaciano 0.6) | suave (1.6) |

Mapa de degradado (luminancia → color), mediana por tramo:
- Plano 1: #171939 · #2a2d58 · #3d4271 · #505687 · #636b9d · #7680b3 · #8a9ccd · #9fb0db · #a9bbe2.
- Plano 2: #3f4f76 · #4e5e80 · #5e6d8b · #717b94 · #818aa2 · #9099af · #9ea9bd · #adb9c9 · #bcc8d5 · #c8d2dd.

Sin grano visible, sin viñeta, sin movimiento de cámara. La persona es casi una silueta también en el natural: por eso el corte
natural ↔ rojo no cambia la forma, solo el color.

## 5. Acabados dentro de las ventanas del plano 1

- **Claro** (58–62): la persona recortada sobre blanco **#fcfcfc**; el pelo sigue negro (#08020f) y el saco se levanta a gris
  azulado (p95 #3c3951). Equivale a la capa con fondo quitado sobre un sólido blanco.
- **Negativo** (63–67): luminancia invertida con el tono conservado. Persona negra → casi blanca (#eee7f6–#fafafa); cielo
  #a0b3dc → **#122165** (L 0.745 → 0.233, saturación ×1.5, tono +6° a +8°).
- **Natural** (68–72): el plano a color al 90 % de brillo (#9fb0db → #8b9fce).

## 6. Paridad de la reconstrucción

HyperFrames 0.10.36, `measure energy`: **r = 0.994, desfase 0 s**, peak_ratio 0.96, mean_ratio 0.85.
`measure look` por tramo (referencia → mío):

| Tramo | luma | contraste | saturación | calidez | same_look |
|---|---|---|---|---|---|
| 0–1.9 s (rojo, plano 1) | 0.99 | 1.00 | 0.89 | −1.2 | sí |
| 2.5–4.0 s (natural, plano 1) | 0.97 | 1.00 | 1.08 | +5.1 | sí |
| 4.2–6.9 s (natural, plano 2) | 0.99 | 0.99 | 1.14 | −1.1 | sí |
| 7.7–8.7 s (rojo, plano 2) | 0.94 | 0.94 | 1.01 | −7.8 | sí |

Medición propia (`paridad.py`, cuadro por cuadro): cortes idénticos (9 de 9 en el mismo cuadro); media por cuadro de cada canal
r = 0.993 (R), 1.000 (G), 1.000 (B).

| Técnica | Referencia | Reconstrucción | Paridad |
|---|---|---|---|
| Tono y saturación del rojo | tono 0°, S 255, G = B = 0 | tono 0°, S 255, G = B = 0 | **IGUAL** |
| Curva del rojo, plano 1 (V 5/25/50/75/95) | 68/145/163/177/195, mediana #a30000 | 69/139/162/180/197, mediana #a20000 | **IGUAL** |
| Curva del rojo, plano 2 (V 5/25/50/75/95) | 56/92/150/213/251, mediana #960000 | 56/92/139/199/246, mediana #8b0000 | **IGUAL** (misma curva; el cielo distinto deja la mediana 7 % abajo) |
| Vira a rosa al saturar (B p99) | 31 | 37 | **IGUAL** |
| Ventanas: posición y tamaño (6) | tabla de la sección 2 | mismos bordes ±1 px | **IGUAL** |
| Ventanas: orden, dirección, duración (5·5·5 y 7·5·5) | cortes 58·63·68·73 y 210·217·222·227 | los mismos cuadros | **IGUAL** |
| Filo negro 4→8 px / línea clara 2 px | sí | sí | **IGUAL** |
| Corte entre planos (cuadro 122, seco) | 122 | 122 | **IGUAL** |
| Natural plano 1: cielo / percentiles | #96aad8 · 73·98·156·169·178·186·192 | #96a7d5 · 72·94·155·167·177·185·187 | **IGUAL** |
| Natural plano 2: cielo / percentiles | #9ea8bb · 65·95·135·167·193·207·212 | #9ca6ba · 64·94·132·165·192·206·210 | **IGUAL** |
| Persona en el natural | #020006 / #010102 | #010003 | **IGUAL** |
| Acabado claro | fondo #fcfcfc, oscuros #08020f | fondo #fbfbfb, oscuros #0a090e | **IGUAL** |
| Acabado negativo | claros #ece5f5, oscuros #132366 | claros #efe7fd, oscuros #1d2b75 | **IGUAL** |
| Movimiento de la persona (cabeza sube 17.8 %, brazos 52° → 0°) | medido | cuadros clave con esos valores | **IGUAL** en tiempos; **CASI** en forma (silueta dibujada, no una persona filmada) |
| Detalle fino (rizos, pliegues del saco, nubes exactas) | material filmado | figura por código + fotos PD | **CASI** (se sustituye a propósito) |

Lo que queda CASI depende del material, no del efecto: con una toma propia y su máscara (`matte`) la escena aplica los mismos
acabados, ventanas y tiempos.
