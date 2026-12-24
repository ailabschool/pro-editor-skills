# Análisis: tipografía tecleada con matriz de puntos (x2135465401618223314)

Video horizontal 1920×1080, 60 fps, 20.05 s (1200 cuadros útiles), música a 150 pulsos por minuto. Render por código con
capturas de sitios incrustadas; no hay video grabado. Se midió sobre los 1200 cuadros. No se copian su texto ni sus marcas.

## Línea de tiempo (cuadros a 60 fps)
| Cuadros | Qué pasa | Escena del plugin |
|---|---|---|
| 0–47 | Texto que se teclea (1 letra cada 4 cuadros) con cursor `_` sobre papel claro; del 28 al 44 los dígitos ruedan | `tm_tecleo` + `rueda` |
| 48–95 | Palabra blanca en negrita sobre negro; cada letra en su caja inclinada sobre un arco, contornos rojos finos, curva punteada y coordenadas; desde el 88 se deshace en matriz | `tm_golpe` |
| 96–239 | Caja de texto redondeada e inclinada en 3D; la frase se teclea mientras el fondo (captura ampliada, inclinada y fuera de foco) cambia cada 12 cuadros: 12 fondos | `tm_caja` |
| 240–315 | Segunda frase tecleada sobre papel; destellos de matriz de 5 y 4 cuadros (246–250 y 312–315) | `tm_tecleo` + `destellos` |
| 316–415 | ~30 tarjetas de sitios entran inclinadas con sombra, cajas guía y etiquetas, hasta tapar la frase | `tm_pila` |
| 416–431 | Mosaico de celdas de color con arrastre lateral | `tm_pila` (`rompe`) |
| 432–539 | Destello blanco y palabra enorme en matriz de celdas que se aleja; se dispersa hacia el 516 | `tm_palabra` |
| 540–647 | Ráfaga radial de pixeles azul-magenta con frase blanca tecleada; se apaga a puntos sueltos | `tm_rafaga` |
| 648–719 | La frase se atenúa; la palabra clave cae girando y desenfocada; destello 678–680; la palabra queda enorme con una caja por letra | `tm_rafaga` (`cae`) + `tm_palabra` (`cajas`) |
| 720–815 | Texto y una sola llama en matriz | `tm_llama` |
| 816–865 | Destello blanco, texto al centro y muchas llamas | `tm_llama` |
| 866–961 | Anillo de puntos de luz que se dibuja (azul-violeta) y cambia a naranja-rojo | `tm_anillo` |
| 962–1103 | Cohete pequeño de pixeles y palabra; estrellas; el humo llena el cuadro y aclara | `tm_cohete` |
| 1104–1199 | Palabra final en negro sobre el papel con líneas de barrido | `tm_tecleo` |

## Medidas
- Papel: centro BGR (216, 218, 216), esquinas ≈ 158 (viñeta 27 %). Líneas de barrido horizontales cada ≈ 9 px (0.82 % del alto). Franja roja/azul en los bordes del texto que crece hacia los lados.
- Segunda frase: tinta de x 484 a 1465 (51 % del ancho), alto de letra ≈ 97 px (9 % del alto).
- Palabra en matriz: caja 105–1814 × 375–704 (89 % del ancho); celdas cuadradas de 12–13 px con tres dibujos según el brillo (punto, caja, caja con cruz).
- Llama única: x 1237–1534, todo el alto.
- Cortes: 48, 96, luego cada 12 hasta 240; 246, 251, 312, 316, 416, 432, 540, 648, 678, 720, 816, 866, 962, 1104.

## Paridad (qué quedó igual y qué no)
| Tramo | Estado | Nota |
|---|---|---|
| Cortes y duraciones | IGUAL | Los 13 planos suman 1200 cuadros con los mismos cortes |
| Tecleo, cursor, rueda de dígitos | CASI | La rueda usa fundido entre dígitos; el original deja una estela más larga |
| Golpe de letras en cajas | CASI | Misma composición; el original mueve cada caja con más inercia |
| Caja sobre capturas | CASI | Las capturas son sitios inventados dibujados por código; el desenfoque es gaussiano, no de lente |
| Pila de tarjetas | CASI | Orden y densidad parecidos; las sombras del original son más suaves |
| Palabra en matriz | CASI | Tres dibujos de celda igual que el original; la dispersión es por azar, no por física |
| Ráfaga, caída de palabra | CASI | La caída sigue una curva fija |
| Llamas, anillo, cohete y humo | FALTA detalle | Formas procedimentales más simples que las del original (la llama no tiene chispas, el humo es ruido) |

No se midió con HyperFrames ni lado a lado cuadro por cuadro: la tabla es revisión visual de hojas de cuadros (estimación).
