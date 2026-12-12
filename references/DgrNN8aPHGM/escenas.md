# Fichas por técnica · DgrNN8aPHGM (tipografía cinética de video-ensayo)

Tiempos en cuadros a 24 fps. Posiciones en fracción del cuadro (x sobre el ancho, y y tamaños sobre el alto). «Ref» = cuadros del original.

## 1. Frase de periódico con palabra resaltada — `kt_resalte` · ref 39–70
- Cada 2–3 cuadros cambia el recorte de periódico (otra tipografía, otra frase) y alterna papel claro #f1efea / negro. El texto de contexto va desenfocado (σ≈5 px) y con viñeta fuerte.
- La **frase clave empieza siempre en la misma x (0.345)** aunque cambie la tipografía: por eso el ojo no salta.
- Etiqueta fija a la izquierda (x 0.262): caja negra, texto blanco 0.062.
- Desde el cuadro 9 una caja (negra sobre papel, blanca sobre negro) crece letra a letra sobre la frase clave (≈1 letra cada 2 cuadros) con las letras en negativo.

## 2. Fila centrada sobre negro, tamaños mezclados — `kt_fila` modo `centro` · ref 70–79
- Tres piezas en una línea: palabra chica (0.06) · cifra al doble (0.12, peso SemiBold) · palabra chica. Separación 0.036 del ancho entre piezas.
- Medido: «sold» x 0.232–0.292, cifra 0.364–0.652, «copies» 0.709–0.805; centro vertical y 0.495.
- Último cuadro en negativo puro (papel blanco, texto negro) y corte.

## 3. Palabra por golpe + caja de imagen + persona recortada + palabra gigante detrás — `kt_detras` (+ `kt_fila`) · ref 79–121
- Palabras chicas al centro, una por golpe (cuadros 0, 5, 9), separadas 0.03.
- La caja de imagen nace como un punto detrás de la palabra central (c. 9), crece en 2 pasos (c. 11, 17), se abre casi a cuadro completo 2 cuadros (c. 19) y se asienta como franja baja (x 0.21–0.83, y 0.52–0.92; luego 0.08–0.92). Marcas blancas de 4 px en las 4 esquinas. Imagen de la caja en blanco y negro.
- La persona va a color, recortada, con contorno pixelado de un color (amarillo #ffc21a; bloques de 1/160 del ancho), y se sale de la caja.
- Palabra gigante (alto de mayúscula 0.20) arriba, **entre la caja y la persona**; primera palabra en c. 21 (x 0.05), segunda en c. 29 (x 0.56, más arriba). Entra con 2 cuadros de mosaico.
- Último cuadro en negativo.

## 4. Cifra gigante sobre metraje — `kt_cifra` · ref 121–180
- Fondo: macro que corta cada 3–5 cuadros (13 planos en 59 cuadros), gris verdoso oscuro, ligero desenfoque arriba y abajo.
- Palabra chica arriba (tamaño 0.125, y≈0.24) desde c. 1. La cifra aparece **glifo a glifo sin animación**: «4» c. 6, «.» c. 16, «7» c. 22 (dígitos en sans ancha), y la unidad entra **estirada en vertical** (×3.2 → 1 en 6 cuadros, 2 primeros en mosaico) en c. 30. Palabra chica abajo en c. 43.
- Alto de mayúscula 0.30; el bloque ocupa x 0.032–0.964. En los últimos 9 cuadros crece ×1.14 (ease-in) y se sale del cuadro.

## 5. Cuadrícula de iconos en cascada + palabra estirada + gráfica — `kt_iconos`, `kt_cifra`, `kt_grafica`, `kt_glitch` · ref 226–286
- 18 tarjetas (6×3), **una por cuadro**; cada una sale 2 cuadros como tarjeta blanca (la primera a media anchura, como si girara) y luego muestra su imagen.
- c. 20: palabra estirada encima (alto de mayúscula 0.15). c. 26: las tarjetas se encogen (×0.58), se abren desde el centro y pierden color.
- c. 30–47: línea verde #19e34a con brillo que se dibuja de izquierda a derecha (≈17 cuadros, velocidad constante); el último tramo cae en rojo #ff2a2a. Las tarjetas desaparecen en orden aleatorio; barras y bloques de falla.
- c. 49–60: corte a metraje (explosión en el original; aquí un despegue) con la gráfica encima y una palabra azul claro a la derecha.

## 6. Texto de terminal + sprite con estela — `kt_codigo`, `kt_estela`, `kt_glitch` · ref 286–366
- Texto mono blanco al centro que se **recentra** al sumar palabras (c. 0, 8, 12, 18), con 4 marcas de esquina de 2–3 px. Una palabra entre corchetes en color. Un bloque blanco (cursor) tapa la última palabra 4 cuadros y corta.
- c. 30: sprite de puntos que se revela por tramado (8 cuadros); c. 40 y 44 negativos de 1 cuadro; salta al centro y deja **7 copias, una por cuadro**, desplazadas 0.027 del ancho, de blanco a gris a verde a azul.
- c. 58: segundo sprite (silueta blanca con contorno amarillo) entra desde la derecha (out-expo, 4 cuadros) y deja estela amarillo → naranja → rojo.
- Barras desplazadas y bloques grises todo el tramo.

## 7. Fila en cuartos sobre metraje y fecha gigante detrás — `kt_fila` modo `cuartos`, `kt_detras` fondo `trama` · ref 392–442
- Tres palabras con centros en x 0.25 / 0.50 / 0.75, y 0.50, tamaño 0.066; entran en c. 0, 6, 14.
- Corte: fondo en blanco y negro con trama de puntos, personas a color con contorno amarillo #ffe21a, texto gigante en el tercio superior (alto de mayúscula 0.21, y 0.16) detrás de ellas; la segunda parte entra en c. 14. Últimos 4 cuadros en negativo.

## 8. Logotipo que se arma — `kt_logo` · ref 680–700
- Papel #efede8 con viñeta leve. El logotipo nace como punto, gira −18° → 0° y escala con out-expo en 6 cuadros; luego crece despacio. Datos a los lados (rótulo gris 0.026 + valor 0.046) en c. 8 y 11. Un cuadro en negativo en c. 16.
- Aquí se usa un monograma genérico «A1»; **no** el logotipo del original.

## 9. Panel de video + fila inferior + cifra — `kt_paneles`, `kt_fila` modo `justificado`, `kt_cifra`, `kt_bajo` · ref 974–1046
- Panel: x 0.033–0.967, y 0.057–0.83, esquinas redondas (radio 0.012 del ancho). Etiqueta HUD gris arriba a la izquierda (0.028). Cortes internos cada 10–22 cuadros.
- Fila inferior en y 0.915, tamaño 0.06: **la primera palabra pegada al margen izquierdo (0.033), la última al derecho (0.967), las demás repartidas**; con 3 palabras la del medio queda en 0.5. Cada palabra entra en 3 cuadros (45 % desenfocada → 80 % → nítida). Las de los extremos van atenuadas (~60–75 %). Una frase por fila; al terminar se cambia por la siguiente en seco.
- Cifra dentro del panel: alto de mayúscula 0.41, x 0.108–0.967; número en c. 50, sigla en c. 58. Debajo, una palabra chica bajo cada glifo (x 0.108, 0.34, 0.52, 0.715; y 0.707) en c. 50, 56, 64, 68.

## 10. Tres paneles lado a lado — `kt_paneles` · ref 1164–1200
- Columnas x 0.033–0.335, 0.349–0.651, 0.665–0.967 (separación 0.014). El nuevo panel entra por la derecha y los demás se angostan, todo en 8 cuadros out-expo.
- Los paneles viejos pasan a blanco y negro atenuado; el nuevo queda a color. Etiquetas HUD: izquierda nombre, derecha valor (el valor se teclea, 1 letra cada 2 cuadros).
- Cifra (alto 0.20) dentro del tercer panel en c. 24 con 3 palabras chicas debajo.

## 11. Texto circular — `kt_circular` · ref 1260–1282
- Fondo azul noche #151b21 con viñeta. Anillos de palabras de tamaños muy distintos (0.05 a 0.34) alrededor de un icono central con brillo; cada letra con la cabeza hacia el centro.
- Gira ≈1° por cuadro (≈24°/s, estimado sobre 22 cuadros), plano inclinado (rx≈24°, ry≈−22°), desenfoque de profundidad: nítido cerca del centro, borroso lo que queda cerca de cámara. La palabra mayor se sale del cuadro.

## 12. Titular en perspectiva — `kt_titular` · ref 1282–1323
- Tarjeta clara vertical: antetítulo espaciado, titular en sans condensada negra a 2 líneas, pie espaciado, imagen debajo.
- Cámara: 2 cuadros de primer plano, tarjeta chica (escala 0.62) que se balancea (rz +5° → −4° → 0°) en 12 cuadros, empuje a primer plano del titular en 6 cuadros (c. 14–20) y deriva lenta con giro. Bordes fuera de foco, halo claro.
- Variante del estilo usada aquí: una palabra del titular en caja negra con letras claras.

## 13. Fila de cuatro sobre metraje + video dentro de las letras — `kt_fila`, `kt_texto_video` · ref 1326–1360
- Cuatro palabras con centros en 0.2 / 0.4 / 0.6 / 0.8, tamaño 0.05, c. 0, 2, 6, 8.
- Palabra gigante (ancho 0.97, alto 0.56) con borde pixelado y el video dentro; fondo negro. Entra: 1 cuadro aplastada en una raya, 2 cuadros borrosa. Penúltimo cuadro en negativo.

## Extra. Barra de progreso — `kt_barra`
- Barra corta (≈0.09 del ancho × 0.014 del alto) con degradado azul → violeta y brillo, sobre negro. No se midió cuadro a cuadro (ver paridad).
