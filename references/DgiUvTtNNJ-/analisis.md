# DgiUvTtNNJ- · Subtitulado luminoso de un clip de podcast (solo la capa gráfica)

Original: 41.7 s, 1080×1920, 30 fps, 1252 cuadros. Clip de entrevista que alterna dos planos (general de estudio
oscuro con dos personas pequeñas abajo-centro y medio-corto del invitado). Todo lo que interesa es la capa gráfica
luminosa encima. Mediciones con OpenCV sobre cuadros completos (`ffmpeg -ss T -frames:v 1`), perfiles de píxel y
HyperFrames 0.10.36. Coordenadas: x fracción del ancho, y y tamaños fracción del ALTO (1920).

## Cortes (HyperFrames `measure cuts`)
0 (destello de entrada), 138, 175, 216 (destello), 278, 387, 482, 577, 803, 878, 1005, 1068 (destello), 1135, 1140.
Planos de 1.2 a 7.5 s. El general aparece en 0–138, 216–278, 387–482, 577–803, 1068–1135; el medio en el resto.

## Ritmo del subtítulo
- Frases cortas de **1 a 6 palabras** (media ≈3). Cada frase se maqueta COMPLETA y centrada desde la primera
  palabra; las palabras aparecen en su lugar al decirse (la línea no se recentra).
- Entrada de cada palabra: **5 cuadros** de fundido 0→1 con desenfoque gaussiano de ≈9 px (0.0045 H) a 0; sin escala.
- Una palabra nueva cada 4–7 cuadros (≈5 palabras/s). La frase se corta en seco al empezar la siguiente.
- Posición: plano general y ≈ 0.654 (línea base 1275 px); plano medio 0.663. Frases "altas" del mundo en y 0.374–0.443.

## Tipografías (equivalentes libres OFL)
| Uso | Original (a ojo) | Libre | Medida |
|---|---|---|---|
| Subtítulo | grotesca semibold | **Inter** opsz 32, wght 600 | 55 px (0.0285 H), mayúscula 40 px |
| Acento (using, A.I., project, human side) | serif transicional negrita cursiva | **Fraunces Italic** opsz 72, wght 800 | ×1.06 del subtítulo |
| Etiqueta de guía (human, A.I.) | misma serif cursiva | Fraunces Italic 72/800 | 55 px (0.0289 H) |
| Palabra clave roja | serif cursiva negra muy gruesa | **Fraunces Italic** opsz 144, wght 900 | 0.085–0.10 H ("chat gpt" 0.61 W de ancho) |
| Porcentajes | sans semibold | Inter 600 | "80%" mayúscula 36 px (0.0188 H) |
| Rótulo | mono mayúsculas espaciada | **IBM Plex Mono** Medium | nombre 0.0258 H, cargo 0.0172 H |

## Colores (hex) y resplandor (alfa del halo = Σ k·gauss(máscara, σ·H), recortado a 1)
| Elemento | Núcleo | Halo medido (distancia → alfa) | Parámetros |
|---|---|---|---|
| Subtítulo | #f6f6f6 | 2 px .33 · 10 px .19 · 20 px .12 · 45 px .05 · 90 px 0 | `[[0.5,0.004],[2.5,0.022]]` |
| Línea guía (5 px = 0.0026 H) | #f8f8f8 | 1 px .24 · 10 px .15 · 30 px .08 · 90 px .02 | `[[0.6,0.004],[1.6,0.026]]` |
| Palabra clave | **#fb0102** | 5 px .42 · 30 px .25 · 60 px .16 · 100 px .075 | `[[0.45,0.004],[0.7,0.022],[0.9,0.06]]`, halo #d80000 |
| Pastel rojo | **#fc2e2f** | muy ancho: 3 px .33 · 43 px .25 · 88 px .20 | `[[0.25,0.02],[1.0,0.09]]` |
| Barra del rótulo | **#e12326** | corto | `[[0.6,0.003],[0.35,0.012]]` |
| Caja de resaltado | **#e73040** | casi nulo | — |
| Tarjetas blancas | #f4f4f4 | halo blanco suave | `[[0.45,0.006],[0.30,0.035]]` |

## Fondo (etalonaje)
- Plano general: casi neutro (croma < 1), filas de luminancia (cada 120 px): 10, 14, 24, 40, 88*, 72*, 61, 59, 61,
  49, 42, 35, 15, 6, 2, 2 (*con gráfico). Bordes laterales a 0.62 del centro a media altura. Caída a negro de y 0.66 a
  0.86. Saturación HyperFrames 0.11; plano medio 0.24 (chamarra azul).
- **Cámara**: todo plano general se ALEJA con ease-out: escala relativa 1.38→1.0 en 138 cuadros (T1), 1.15→1.0 (T2b),
  1.15→1.02 (T3), ≈1.2→1.0 (T4), anclada al centro. Los gráficos del "mundo" (pastel, tarjetas, palabra clave, frases
  altas) se alejan con el fondo (pastel: centro 558→583 px y tamaño ×0.938 entre los cuadros 60 y 137); el subtítulo
  bajo y el rótulo NO.
- **Destello en los cortes**: luz cálida aditiva de 6–8 cuadros. Medias BGR alrededor del corte 216: −2 (54,47,84),
  −1 (86,127,223), 0 (180,242,253), +1 (164,232,253), +2 (71,91,180), +3 (61,60,97). Curva de intensidad usada
  0.045, 0.37 | 0.95, 0.90, 0.25, 0.08. Inicio del video: 1.0, 1.0, 0.70, 0.24, 0.15, 0.13, 0.07, 0.04.

## Elementos medidos
- **Pastel**: centro (0.519, 0.3035), r 0.0885 H, disco ligeramente facetado (~46 lados). Entrada: disco gris
  translúcido que se aclara a blanco en 12 cuadros (cuadros 22–34); el sector rojo barre en sentido horario desde las 12
  de 0 a 80 % en 20 cuadros con ease-out (28–48). "80%" aparece en el cuadro 35, "20%" en el 55. En el segundo pastel
  (cuadro 723) los porcentajes CUENTAN: humano 51→59 % en 20 cuadros (0.4 %/cuadro) y sigue hasta 75 %.
- **Guías en codo**: derecha (0.680, 0.2985)→(0.763, 0.2985)→(0.763, 0.168), se dibuja en ~14 cuadros (30–44) y
  la etiqueta "human" entra con desenfoque lento (44–62). Izquierda (0.385, 0.2475)→(0.269, 0.2475)→(0.269, 0.376),
  12 cuadros (62–74), "A.I." en 3 cuadros (73–76).
- **Tarjeta-documento**: centro x 0.483, arriba y 0.129, ancho 0.474 W, radio ≈0.016 H, fundido inferior desde 60 %.
  Rayado horizontal cada 4.5 px (−10 %). Renglones gris #3b3b3b de 6 px cada 0.028 H, 10 renglones a 3.3 cuadros cada
  uno con ease-out; el último corto.
- **Resaltado** ("scripts"): caja #e73040 de 455×158 px centrada (0.484, 0.423) que barre de izquierda a derecha en
  11 cuadros mientras la palabra blanca serif cursiva entra con desenfoque.
- **Palabra clave roja**: aparece de golpe con barrido horizontal (desenfoque direccional + franjas desplazadas) de 3–4
  cuadros; "creative process" entra por palabras (5 cuadros entre una y otra), palabras casi pegadas. Va DELANTE de la
  frase repartida y de la tarjeta de imagen; en 15–16 s va DETRÁS de la tarjeta-documento.
- **Frase repartida**: "now everyone has seen" con las palabras centradas en 4 columnas iguales de 0.12 a 0.88 W
  (y 0.374). Frase "abierta": espacios de 0.78 em ("that we use in the").
- **Rótulo**: barra 8 px en x 0.203, y 0.4625–0.588; texto en x 0.2565, nombre línea base 0.5225, cargo 0.5555. El
  cargo aparece primero (cuadro 0) con letras al azar y se resuelve en ~9 cuadros de izquierda a derecha; la barra
  nace como chispa en el cuadro 3 y crece en 5; el nombre empieza en el 5 y se resuelve en ~10.
- **Tarjeta de imagen**: ancho 0.60 W, arriba 0.15 H, alto ≈0.34 H con fundido desde 48 %, radio 0.022 H, rayado,
  borde blanco luminoso que se dibuja recorriendo el perímetro en ~10 cuadros. Entra casi de golpe (2 cuadros) y sale
  con la palabra roja en 3–4 cuadros.
- **Logo**: placa gris translúcida 0.80 W × 0.105 H en y 0.30 con logotipo + nombre en gris muy oscuro, entra en 4
  cuadros, sale por corte cuando entra la palabra clave.

## Tabla de paridad (reconstrucción 15.4 s = tramos 0–4.6, 5.83–9.27, 12.9–14.5, 19.23–25.0 s)

| Técnica | Estado | Nota |
|---|---|---|
| Subtítulo palabra por palabra (maqueta completa, fundido+desenfoque 5 cuadros, posición, tamaño) | IGUAL | tamaños calibrados por ancho |
| Resplandor blanco del subtítulo | IGUAL | perfil ajustado por mínimos cuadrados al medido |
| Acentos en serif cursiva | CASI | Fraunces 800 es un poco más ancha que la serif del original |
| Palabras rojas dentro del subtítulo | IGUAL | |
| Palabra clave roja neón (tamaño, color, halo, barrido, delante/detrás, por palabras) | CASI | la serif del original es más condensada: a igual alto ocupa ~10 % menos ancho |
| Pastel con barrido, porcentajes, conteo animado y halo | IGUAL / CASI | halo lejano (>90 px) un poco más corto |
| Guías en codo + etiquetas | IGUAL | |
| Tarjeta-documento que se escribe | IGUAL | |
| Resaltado con caja que barre | IGUAL | |
| Rótulo de nombre (barra + decodificación) | IGUAL | tiempos por cuadro medidos |
| Tarjeta de imagen con borde que se dibuja | CASI | el original empieza el borde en otra esquina según el plano |
| Logo luminoso (genérico) | CASI | placa ligeramente más oscura |
| Alejamiento del plano general (fondo + mundo) | IGUAL | |
| Destello cálido en cortes | CASI | el pico del original es más amarillo-blanco en todo el cuadro |
| Etalonaje del fondo | CASI | el material de archivo es B/N: saturación 0.08 contra 0.12 |

HyperFrames sobre los mismos tramos (ref_tramos.mp4 vs reconstruccion.mp4):
- `measure look`: luma 37.2 / 38.0 (0.98), contraste 0.96, calidez +0.7; saturación 0.62 (material en B/N).
- `measure energy`: r = 0.76, lag 0 s, peak_ratio 0.99, mean_ratio 0.67 (el material de archivo se mueve menos que
  la cámara del podcast).
- `measure cuts`: cortes en 2, 138, 241 iguales al original; el destello de 179 sale como "flash" (en el original
  cuenta como corte porque el cuadro queda totalmente blanco).

Nota del motor: `proedit.py` codifica bgr24→yuv420p sin `-sws_flags accurate_rnd+full_chroma_int` y eso mete un
tinte verde de +3 en los grises (saturación medida ×2). El ejemplo trae `render.py`, que usa esas banderas.
