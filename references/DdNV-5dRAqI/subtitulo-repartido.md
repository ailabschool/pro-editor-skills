# Subtítulo repartido y palabra que cambia de tipografía (DdNV-5dRAqI y Df_HqhsOl46)

Lo que se midió en el gancho de los dos reels (1080×1080, 24 fps) y cómo lo generaliza `kit/fx/sr_subtitulo_repartido.py`
a todo el video y a cualquier formato. Medidas en fracción del cuadro cuadrado = fracción del **lado corto**.

## Medido
- Las palabras entran enteras, en seco, en el cuadro en que se dicen (≈ 3 por segundo). El bloque se va de golpe.
- Tres tamaños por rol (alto de x): función 0.017–0.032, normal 0.037–0.055, fuerte 0.065–0.083.
- **Cascada (DdNV)**: casi una palabra por renglón; cada palabra arranca donde terminó la anterior y baja ~0.8 de su alto
  de x (escalera a la derecha); al tocar el borde derecho regresa hacia la izquierda y entonces baja un renglón completo
  (el ascendente roza la línea base anterior). Bloque en x 0.09–0.93, y 0.14–0.80.
- **Renglones (Df_H)**: 3–4 palabras por renglón pegadas (+0.010…+0.020), palabras de función como superíndice, sangría
  distinta en cada renglón; 13 palabras en 4 renglones arriba a la izquierda.
- Tracking −0.065 (blanco, Inter 800) y −0.075 (negro, Inter 900). Blanco con sombra σ 0.011, opacidad 0.25; negro
  #0b0d0c sin sombra cuando el fondo es cielo claro.
- **Palabra que cicla** («music» en DdNV, cuadros 30–79): 6 estados de 2 cuadros (periodo 12): sans → rótulo geométrico →
  píxel → símbolos → losa → itálica gruesa. El borde izquierdo no se mueve; solo una palabra por bloque.

## Generalizado (decisiones propias, no medidas)
- Todo el video: la voz se corta en frases (pausa ≥ 0.4 s, punto, coma con 4+ palabras o tope de 8 palabras) y cada frase
  es un bloque; el bloque se queda hasta que empieza la frase siguiente.
- Cada frase cae en otra zona del área segura del formato (ciclo de 5 zonas por formato).
- Rol automático: palabras de función chicas, la palabra de contenido más larga fuerte, el resto normal.
- Color `auto`: mide la luminancia bajo el bloque al empezar la frase y elige blanco con sombra o negro sin sombra.
