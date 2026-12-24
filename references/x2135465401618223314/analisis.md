# Análisis: tipografía tecleada con matriz de puntos (x2135465401618223314)

Video horizontal 1920×1080, 60 fps, 20.05 s (1200 cuadros útiles), música a 150 pulsos por minuto. Render por código con
capturas de sitios incrustadas; no hay video grabado. Se midió sobre los 1200 cuadros. No se copian su texto ni sus marcas.

## Línea de tiempo (cuadros a 60 fps)
| Cuadros | Qué pasa | Escena del plugin |
|---|---|---|
| 0–47 | Texto enorme que se teclea (1 letra cada 3–4 cuadros) con cursor `_` sobre papel claro; del 28 al 44 los dígitos ruedan de derecha a izquierda | `tm_tecleo` + `rueda` |
| 48–95 | La misma frase en blanco sobre negro; cada letra en su caja inclinada sobre un arco que cuelga, contornos rojos finos, curva de guiones y coordenadas; desde el 88 se rompe en trama cuya celda crece de 12 a 34 px | `tm_golpe` |
| 96–239 | Caja de texto en perspectiva, casi fija; la frase se teclea mientras el fondo (captura ampliada, inclinada y fuera de foco hacia la derecha) cambia cada 12 cuadros: 12 fondos | `tm_caja` |
| 240–315 | Segunda frase tecleada sobre papel; destellos de trama de 5 y 4 cuadros (246–250 y 312–315) | `tm_tecleo` + `destellos` |
| 316–415 | ~30 tarjetas de sitios caen desde la cámara (llegan grandes, translúcidas y sin foco y se asientan en 8–10 cuadros), con sombra, rectángulo guía y etiqueta, hasta llenar el cuadro | `tm_pila` |
| 416–431 | Trama de color con franjas corridas; la celda crece de 12 a 34 px | `tm_pila` (`rompe`) |
| 432–527 | Golpe blanco y palabra enorme: llega en trama gruesa (44 px) que se afina en 8 cuadros, queda en cuadros de 15 px y desde el 510 cada celda se encoge a su tiempo | `tm_palabra` |
| 528–647 | Ráfaga radial en barras verticales azul-magenta con frase blanca tecleada; prende por celdas (528–541), pausa del tecleo hacia el 595, se apaga a polvo (598–606) | `tm_rafaga` |
| 648–677 | La frase se atenúa; la última palabra se vuelve matriz, sus letras se sueltan una por una, caen girando y suben ya enormes | `tm_rafaga` (`cae`) |
| 678–719 | Golpe blanco de 5 cuadros y la palabra con una caja por letra; se deshace desde el 708 | `tm_palabra` (`cajas`) |
| 720–815 | El cerillo se arma de pedazos, prende en 12 cuadros y queda una sola llama; texto tecleado | `tm_llama` |
| 816–865 | Golpe blanco (2), texto al centro y ~30 llamas en hileras con perspectiva que prenden del centro hacia afuera; golpe blanco final (2) | `tm_llama` (`campo`) |
| 866–959 | Tubo de luz con cuentas blancas que se dibuja en 30 cuadros (azul → magenta); en el 912, golpe negativo y el tubo queda más grande, naranja y magenta | `tm_anillo` |
| 960–1103 | Golpe negativo (2), cohete de pixeles; encendido en el 1008 con estrellas; fuego a ras de piso; nubes que suben desde el 1058 y llenan el cuadro hacia el 1092 | `tm_cohete` |
| 1104–1199 | Palabra final en negro que llega grande y corrida, sobre las nubes que se disuelven en papel (26 cuadros) | `tm_tecleo` (`golpe`, `nubes`) |

## Medidas
- **Papel**: centro BGR (229, 232, 230) en el tramo 240–315 y (214, 217, 215) al inicio y al final; orilla −25 %, esquina −29 %. Líneas de barrido cada 8.95 px (0.83 % del alto), ±2.5 %.
- **Franja de color**: el azul se escala hacia afuera y el rojo hacia adentro, con las mezclas de en medio (no son dos copias corridas). Separación en la orilla: ≈ 4 px sobre papel, ≈ 15 px en el golpe y en la caja, hasta ≈ 40 px al final de la pila.
- **Primera frase**: alto de mayúscula 226 px (21 % del alto), 58 % del ancho. **Segunda frase**: tinta de x 484 a 1465 (51 % del ancho). **Palabra final**: 50 % del ancho.
- **Caja de texto**: orilla izquierda en x = 0.25 W, se sale por la derecha; alto 0.32 → 0.42 H por la perspectiva; texto de ≈ 96 px.
- **Matriz**: tres dibujos distintos. *Trama* (destellos y rompimientos): punto → equis → círculo → caja con barra → caja con equis → llena con equis oscura. *Cuadros* (palabra, llama, cohete): cuadrito que crece y al llenarse lleva equis; celda de 10–15 px. *Barras* (ráfaga y anillo): celda de 10 × 17–18 px con una barra vertical que crece.
- **Llama única**: base en y = 0.77 H, alto 0.66 H, medio ancho ≈ 105 px; orilla naranja de 2–3 celdas, corazón crema, pie lila, mecha de 3 celdas.
- **Tubo de luz**: elipse ondulada de 0.385 W × 0.40 H con 15 cuentas; en la segunda parte 0.435 W × 0.47 H.
- **Cortes**: 48, 96, luego cada 12 hasta 240; 316, 416, 432, 528, 678, 720, 816, 866, 912, 960, 1104.

## Paridad (comparación lado a lado, original | nuestro, en ~150 cuadros)
| Tramo | Estado | Nota |
|---|---|---|
| Cortes y duraciones | IGUAL | 13 planos, 1200 cuadros, los mismos cortes |
| Papel, barrido y franja de color | IGUAL | Periodo, viñeta y sentido del espectro medidos; las vetas son ruido propio |
| Tecleo, cursor, rueda de dígitos | IGUAL | Tamaño, recorrido y desfase; la fuente es Arimo (la del original es una grotesca comercial) |
| Golpe de letras en cajas | IGUAL | La caja sigue a su letra con 5 cuadros de atraso; frase propia, de otro largo |
| Caja sobre capturas | IGUAL | Misma geometría, foco de lente y sombra; los sitios son inventados |
| Pila de tarjetas | CASI | Misma llegada, sombra, guías y rompimiento; el original repite menos sitios (≈ 30 distintos contra 16) y a ratos estira franjas dentro de una tarjeta |
| Palabra en matriz | IGUAL | Mismos dibujos de celda y mismo cierre |
| Ráfaga y caída de la palabra | CASI | La caída es una curva por letra, no una simulación; el original gira más las últimas letras |
| Llamas | CASI | Forma, orilla, corazón, pie, mecha y halo iguales; la nuestra agrega unas pocas chispas (el original no tiene) |
| Anillo de luces | IGUAL | El reparto exacto de cuentas y ondulaciones es propio |
| Cohete, fuego y nubes | CASI | Mismo despegue, frente de nubes y salida al papel; el fuego del original tiene más huecos oscuros y sus nubes más grano fino |

La tabla es revisión visual con recortes a tamaño real, no una métrica por pixel. No se copian texto, marcas ni capturas.
