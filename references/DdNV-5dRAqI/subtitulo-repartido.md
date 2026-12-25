# Subtítulo repartido y palabra que cambia de tipografía (DdNV-5dRAqI y Df_HqhsOl46)

Lo que se midió en el gancho de los dos reels (24 fps) y cómo lo lleva `kit/fx/sr_subtitulo_repartido.py` a todo el video
y a cualquier formato. Medidas en fracción del cuadro cuadrado = fracción del **lado corto**.

## Medido
- **Entrada**: las palabras entran enteras, en seco, en el cuadro en que se dicen (≈ 3 por segundo). El bloque se va de golpe.
- **Tamaños** (alto de x): función 0.017–0.032, normal 0.037–0.055, fuerte 0.065–0.083.
- **Cascada (DdNV)**: casi una palabra por renglón; cada palabra arranca donde terminó la anterior y baja ~0.8 de su alto
  de x (escalera a la derecha); al tocar el borde derecho regresa hacia la izquierda y entonces baja un renglón completo.
  Bloque en x 0.09–0.93, y 0.14–0.80.
- **Renglones (Df_H)**: 3–4 palabras por renglón pegadas (+0.010…+0.020), palabras de función como superíndice, sangría
  distinta en cada renglón; 13 palabras en 4 renglones arriba a la izquierda.
- **Encaje**: los renglones no llevan interlineado fijo. Cada uno sube hasta que su tinta casi toca la del de arriba
  (≈ 0.005), así que un ascendente se mete en el hueco que deja una palabra corta.
- **Letra**: sans negrita cerrada, tracking −0.065 a −0.075. Blanco con sombra apenas visible; negro #0b0d0c sin sombra
  cuando el fondo es cielo claro.
- **Palabra que cicla** (una sola, en DdNV, cuadros 30–79): 6 estados de 2 cuadros (vuelta de 12): sans negrita → serif
  finísima de alto contraste → píxel de ancho fijo → símbolos → serif blanda → manuscrita gruesa. El borde izquierdo no
  se mueve.
- **Imagen**: sombras verde-cian, medios dorados, altas crema; la mitad de los planos son de tripié, quietos.

| | cortes/s | movimiento | planos quietos | luz | saturación | contraste |
|---|---|---|---|---|---|---|
| DdNV-5dRAqI | 0.28 | 6.1 | 0.40 | 126 | 109 | 53 |
| Df_HqhsOl46 | 0.23 | 1.8 | 0.54 | 112 | 112 | 46 |

## Generalizado (decisiones propias, no medidas)
- **Compuesto a mano** (`acomodos`): una composición por frase, en el hueco de cada toma. El plugin calcula el encaje.
- **Automático** (`modo`): la voz se corta en frases (pausa ≥ 0.4 s, punto, coma con 4 o más palabras, o tope de 8) y cada
  frase cae en otra zona del área segura. Palabras de función chicas, la de contenido más larga fuerte, el resto normal.
- Entre dos palabras del mismo renglón, al menos 0.26 del tamaño de letra de la más chica: el español lleva más artículos
  seguidos que el inglés de los reels («ya no», «a qué le») y sin eso se leen pegados.
- Color `auto`: mide la luz bajo el bloque al empezar la frase y elige blanco con sombra o negro sin sombra.
- La palabra que cicla puede calmarse (`cicla_dur`): en los reels no pasa; aquí es el remate de «Ruido».
