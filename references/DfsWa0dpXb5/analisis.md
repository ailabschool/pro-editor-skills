# Análisis medido — reel DfsWa0dpXb5 («collage sobre papel»)

Original: 82.6 s, 1080x1080, 23.976 fps, vp9. Mediciones cuadro a cuadro (`/home/claude/work/DfsWa0dpXb5/an/*.py`):
diferencia de píxeles + Bhattacharyya de histograma HSV por cuadro, caja de lo que no es papel por cuadro, máscara de papel.

## Ritmo
- 52 planos en 82.6 s (detección por salto de caja + histograma). Duración mediana 31.5 cuadros (1.3 s), media 38.
- Al inicio (0-1 s) la FOTO cambia cada 2 cuadros (12 fps) bajo la misma palabra: parpadeo de fotos.
- Subtítulo: ~4 palabras/s en el gancho (10 palabras en 2.5 s); 1 palabra en pantalla casi siempre; frases cortas
  (3-6 palabras) cuando la voz va más lenta. Duración de palabra: 2-14 cuadros (mediana ~6).
- Cortes: todos SECOS. No hay disolvencias, deslices ni barridos.

## Papel
- Color #f0eeeb (mediana BGR 236,240,242); grano finísimo (desv. 1.6 por canal).
- El papel NO hierve entero: en planos fijos la diferencia del papel entre cuadros es ~0.03 salvo picos cada **5 cuadros**
  (intervalo medio 4.4-5.4 → ~4.8 Hz): sólo se reacomodan las motas grises (puntos de 1-3 px y rayitas de 3-9 px).
- Fieltro azul pizarra (escena del vaso): #536470, textura desv. 8, panel 0.92 x 0.90 centrado con borde de papel.

## Marcos
- Sin borde, sin sombra, esquinas rectas. Centrados (cx 0.50-0.51, cy 0.48-0.51).
- Tamaños (fracción del cuadro): horizontal 0.90x0.72 (el más común), 0.87x0.49, 0.82x0.555; cuadrado 0.714x0.788;
  vertical 0.40-0.45 x 0.71-0.79; pantalla dividida 2 x (0.402x0.712) con hueco 0.013; a sangre 1x1.
- Movimiento dentro del plano: lineal, a 24 fps (NO a pasos): 1.0→0.65 en 22 cuadros (−1.3 %/cuadro),
  0.57→1.0 en 31 cuadros (+12.5 px/cuadro), 1.0→0.76 en 38 cuadros; la mayoría de los planos están fijos.
- Rotura en paneles: la misma foto se corta en 3 y luego 2 paneles (rejilla 2x2, hueco ~14 px de papel); en el hueco
  queda una palabra negra sobre el papel.
- Recorte rasgado: al final de un plano la foto se vuelve recorte con borde rasgado (dientes de ~2 % del ancho),
  con tiras repetidas (ojos) escalonadas a la izquierda y un trozo de papel kraft suelto.

## Dibujo a mano (todo hierve a 12 fps: cambia cada 2 cuadros)
- Mancha roja plana sobre la cara #ce625f; halo de puntos azul claro #89bdd4 alrededor de la cabeza (9-10 puntos);
  anillos amarillos #d6cb4c en espiral; manchas blancas que crecen sobre caras (12 cuadros) y luego trazos de
  rotulador blanco sobre cuerpos y bandas sobre los ojos.
- Personajes ilustrados: contorno negro tembloroso, colores planos con fibra de papel (turquesa, rosa, café, gris con
  rayas rojas), arbustos de papel recortado que brotan del borde de abajo; el personaje sube/crece poco a poco.
- Vaso: contorno negro que hierve, líquido de papel kraft #b88c6f; nivel 0.72 → 0.22 → 0.45; el vaso se encoge 10 %.

## Texto
- Sans negrita apretada tipo Helvetica Bold → Inter Bold, tracking −0.045. Blanco con sombra suave sobre foto,
  negro (#111) sin sombra sobre papel. Tamaños: palabra grande 0.145 H, mediana 0.07 H, frase chica 0.062 H,
  palabra sola sobre papel 0.18 H.
- Letra a mano: marcador grueso en mayúsculas (Covered By Your Grace, OFL, con trazo +2 px) y rotulador fino
  (Shadows Into Light, OFL); colores negro, blanco y morado #8c0083; tamaño 0.12-0.27 H; cada letra tiembla a 12 fps.
- Palabras sueltas alrededor de un marco o personaje (se acumulan en distintas posiciones) y frase apilada x3
  (una copia cada 3 cuadros, +0.009 en x, +0.045 en y).

## Paridad (reconstrucción 523 cuadros = 4 tramos: 0-300, 780-880, 1379-1439, 1807-1870)
HyperFrames 0.10.36: energía r = 0.842, lag 0 s, mean_ratio 0.78, peak_ratio 1.39. Cortes: original 26, mío 24.
Look: luma 0.97, contraste 1.01, saturación 0.86, bw_share +0.11, warmth −1.1 → `same_look: true`.

| Técnica | Estado | Nota |
|---|---|---|
| Papel crema + motas cada 5 cuadros | IGUAL | |
| Marcos centrados, tamaños medidos, corte seco | IGUAL | |
| Marco que se encoge/crece lineal | IGUAL | |
| Parpadeo de fotos cada 2 cuadros | IGUAL | |
| Subtítulo sans (blanco con sombra / negro) | IGUAL | Inter Bold en lugar de Helvetica |
| Letra a mano (marcador y fino) que tiembla | CASI | fuentes OFL; el trazo del original es más irregular |
| Título a mano sobre video con falla | CASI | la falla es simulada (canales + bandas), el original es cinta real |
| Estática de cinta en el marco | CASI | |
| Foto rota en paneles con palabras en huecos | IGUAL | |
| Manchas blancas que crecen sobre caras | CASI | posiciones a mano (no detecta caras) |
| Garabatos (mancha, puntos, espiral) a 12 fps | IGUAL | |
| Recorte rasgado + tiras repetidas + kraft | CASI | tiras poco visibles con esta foto |
| Personaje ilustrado con palabras alrededor | CASI | personaje propio, más geométrico que el rotoscopio del original |
| Personaje en papel + arbustos recortados | CASI | |
| Pantalla dividida | IGUAL | |
| Vaso de kraft sobre fieltro | IGUAL | |
| Palabras sueltas alrededor + frase apilada x3 | IGUAL | |
| Material | CASI | archivo B/N de Prelinger + retratos del Met; el original es selfie a color (bw_share 0.20 vs 0.09) |
