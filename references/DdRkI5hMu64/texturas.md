# Texturas del relleno fractal (reel DdRkI5hMu64)

## Medición
- **Ciclo de 9 texturas, 1 cuadro cada una** (a 23.976 fps; no 2: la hoja a 12 fps salta una de cada dos y por eso el orden parece otro).
  Medido cuadro a cuadro en el iris (f4–f17), la silueta (f19–f37) y las manos (f57–f79).
- Orden: `mandala → marfil → cobre → abismo → cian → oro → lavanda → espiral → rosa` (iris arranca en mandala f4; silueta en marfil f19; manos en abismo f57).
  Al cortar de escena el ciclo NO se reinicia en mandala: el índice va con el reloj global (más o menos), con saltos de ±1 en algunos cortes (f37 marfil → f38 abismo).
- La textura es una composición centrada (un centro radial: pupila, cuello) escalada al bbox del sujeto y no se desplaza dentro de la máscara.
  En la silueta sobre blanco la textura se ve aclarada (mezcla con el fondo); los recortes del iris y las manos sobre negro son los que salen sin aclarar.
- Recortes de referencia a tamaño completo: `/home/claude/work/rf/tex/ref_<estilo>.png` (+ `mask_<estilo>.png`); cuadros 0–79 en `/home/claude/work/rf/tex/fr/`.
- No se vio un décimo estilo «remolino azul/teal» dentro del ciclo: el oscuro azul con magenta/cian es `abismo`. `remolino` se dejó como variante extra (09).

## Estilos (`kit/fx/texturas_fractales.py`, `textura(nombre, t, size)`)
| nn | estilo | qué es | cómo se genera | parámetros clave | parecido |
|---|---|---|---|---|---|
| 00 | mandala | mandala granate con 8 radios dorados ornamentados, eje vertical, relámpagos blancos | relámpagos (caminata aleatoria con ramas) plegados D8 con `_fold_sample`; radios por distancia angular con cuentas `cos(70r)`; anillos centrales | `w` del radio 0.020+0.012·orn, 2 semillas de relámpago | CASI |
| 01 | marfil | filamentos de luz marfil, círculos/órbitas, chispas, sobre gris pardo | líneas y círculos AA a 2× + kaliset tenue + chispas + bloom | 70 rayos, 26 círculos, 10 arcos | CASI (un poco más denso/fino que el original) |
| 02 | cobre | string art: túnel de triángulos torcidos + abanicos de hilos (envolventes) | polilíneas rotadas 1.09^k + familias de 46 hilos entre dos segmentos; densidad desenfocada = volumen | 34 marcos, 7 abanicos | CASI |
| 03 | abismo | Mandelbrot oscuro: disco azul marino, escamas magenta/naranja en abanico, brillo cian | Mandelbrot en el borde del bulbo de periodo 2 (c≈−1+0.25i, ancho 0.17) + descomposición binaria (bandas de potencial × ángulo externo) con relieve | `w`, `band` m·2, `sect` cos(4·ang) | FALTA (el original tiene escamas pequeñas repetidas en todo el campo; aquí las bandas son demasiado lisas) |
| 04 | cian | Julia cian satinado con remolinos negros | Julia c=−0.8+0.156i, iteración suave, normales del log(mu) + especular | zoom 0.62, 220 iteraciones | CASI (los filamentos negros salen más finos y punteados; el original es más «satinado») |
| 05 | oro | oro metálico: anillos concéntricos con filigrana + escamas onduladas | campo de alturas (anillos tanh + filigrana + escamas \|sin·sin\|) → normales → difusa/especular, paleta oro | centro yo=0.3, freq 55/300 | CASI (el original es más oscuro entre anillos) |
| 06 | lavanda | flor/engrane: 8 pétalos de borde blanco, anillo dentado, centro violeta ondulado | geometría polar + filigrana kaliset | k=8, 120 dientes | CASI |
| 07 | espiral | espiral rosa-roja con centro verde, malla moiré de líneas | espiral logarítmica + dos tramas cos() en (θ, log r) | brazos 1.6, tramas 60/45 | CASI (la malla del original es más gruesa y con más verde-amarillo) |
| 08 | rosa | caleidoscopio magenta con filamentos blancos en zigzag, hueco oscuro | relámpagos con espejo vertical + pliegue D6 + moteado kaliset | 8 semillas, hueco r 0.5 | CASI |
| 09 | remolino | remolino azul/teal oscuro (extra, fuera del ciclo) | twirl polar con relieve | — | (sin referencia) |

Métricas (media BGR dentro de la máscara / RMS laplaciano) en `/home/claude/work/rf/cmp_texturas.txt`; hoja de comparación `/home/claude/work/rf/cmp_texturas.jpg`
(columnas: silueta original | nuestra textura en la misma máscara | iris original | nuestra en círculo). La silueta original está aclarada por el fondo blanco: compara la paleta con la columna del iris.

## Uso
- `TF.textura("cian", t=1.2)` → BGR 1024². `t` en segundos: giro lento (`rot` 0.02–0.15 rad/s) y respiración de zoom (±3–4 %).
- `TF.ciclo(i, offset)` → estilo del cuadro i (1 cuadro por textura).
- Caché: `kit/.cache/texturas/` (o `TEXTURAS_CACHE`); la clave lleva `VERSION`, súbela si cambias un generador.
- PNG para el otro agente: `python3 examples/relleno_fractal/gen_texturas.py [--anim 8]` → `examples/relleno_fractal/texturas/<nn>_<estilo>.png` y `<nn>_<estilo>_a<k>.png` (k=0..7, cada uno es t+=9/23.976 s).
- Plugin: `{"type":"textura_demo","estilo":"ciclo","x":0.5,"y":0.5,"size":0.6,"mask":"circle"}` en `gfx`.
