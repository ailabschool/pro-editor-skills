# Fichas por técnica — DfTSYM_NBV7

## Ficha 1 · Ráfaga de match cuts por cara con texto fijo (cuadros 5–42)

- **Para qué**: gancho de 1.5 s que dice «podrías ser cualquiera de estas personas». La cara del presentador se convierte en 15
  caras distintas sin que el ojo pierda el punto de atención.
- **Cómo**: 15 retratos; cada uno vive 2–3 cuadros (12 fps con pausas de 3), ojos siempre en (0.49, 0.288), cara de 0.155 H.
  La imagen queda como tarjeta alrededor de la cara; fuera se ve la anterior girada ±10° y ampliada 12 % (espiral). Un cuadro
  fantasma 50/50 cada ~5 cuadros. Grano 0.05 y nitidez.
- **Texto**: serif condensada blanca, 6 palabras alternando columna izquierda (x 0.124, alineada a la izquierda) y derecha
  (x 0.870, alineada a la derecha), 3 líneas desde y 0.480 con paso 0.058. La primera palabra ya está en la cabeza parlante.
- **Motor**: escena `tc_rafaga_caras` + GFX global `tc_palabras` (modo `columnas`, `over_finish`).
- **Errores que se ven**: caras que saltan de tamaño (no alinear el alto), texto que se mueve con la imagen, imágenes todas del
  mismo tono (los cortes no se notan), retratos de perfil (MediaPipe no los alinea bien: usa 3/4 o frente).

## Ficha 2 · Ráfaga de tarjetas sobre la cabeza parlante (cuadros 43–123)

- **Para qué**: ilustrar «tantas cosas que quiero hacer» con una avalancha que termina en un mosaico ordenado.
- **Cómo**: 16 tarjetas, una cada 2 cuadros, corte seco, sin borde ni sombra, siempre encima. Fase 1: 8 chicas (0.26×0.19) en BN;
  fase 2: 8 grandes (0.36×0.27) en color que tapan a las chicas. Zona y 0.50–1.0. Composición final de 6 grandes que se queda
  ~2 s. Cada tarjeta cae lejos de la anterior.
- **Motor**: GFX `tc_tarjetas` sobre el plano de video; `tarjetas` con los rectángulos medidos o `auto` (función `reparte`:
  llena la zona eligiendo donde más superficie vacía/vieja tapa y sin entrar en la caja de la cara).
- **Subtítulo**: `tc_subtitulo` (Inter Medium negro, centro x 0.26, base y 0.418) — global para que pueda empezar en la ráfaga.

## Ficha 3 · Collage sobre negro (cuadros 124–185)

- **Para qué**: pausa reflexiva; una sola imagen se fragmenta en ventanas que se leen como una escena.
- **Cómo**: 6 recortes de UNA pintura (`recorte` [cx, cy, zoom]), 4 golpes en 5 cuadros (1, 1, 2, 2); las del tercer golpe entran
  detrás (`z` menor). Frase serif blanca en 3 líneas, x 0.12, base 0.648, ~3 palabras/s, espacio ancho entre palabras.
- **Motor**: plano `"src":"black"` + `tc_tarjetas` (`z` por tarjeta) + `tc_palabras` modo `parrafo`.
