# DdpGgJpO6Gs — notas del tutorial «silueta roja» (CapCut móvil)

Fuente: reel-tutorial de Instagram DdpGgJpO6Gs. 127 s, 1440×2560, 60 fps, grabación de pantalla de CapCut. No se reutiliza ninguna
imagen del tutorial; la demo propia usa un orador de archivo de dominio público. El reel final de la técnica (DdmKrMEN_b-) ya se midió cuadro a cuadro:
ver `../DdmKrMEN_b-/analisis.md` (rojo de un canal con curva, ventanas fijas que cambian por corte, plano natural) y el perfil
`"perfil": "reel"` de la escena.

## Resultado que enseña (primeros 9 s)
Un mismo plano alterna entre **a color** y **silueta negra sobre rojo pleno**, con un sol circular rojo detrás del personaje.
Cambios medidos: 2.12 s, 2.28 s, 2.45 s (ráfaga con piezas de ~0.17 s = 10 cuadros a 60 fps = 4 cuadros a 24 fps), 4.08 s, 7.58 s, 8.67 s
(planos largos de 1–3.5 s entre ráfagas).

## Pasos (en el orden del video)
1. Plano base en la pista principal (9 s).
2. **Add overlay** → imagen de **rojo sólido** (rojo puro, ~#e60000) → estirarla a todo el clip y a pantalla completa.
3. Con el rojo seleccionado: **Splice** (así llama esta versión de CapCut al menú de mezcla) → se elige un modo de la fila de
   miniaturas con el deslizador de **opacidad en 100**. El nombre del modo no se alcanza a leer; el resultado equivale a
   **multiplicar/oscurecer**: lo claro se vuelve rojo, lo negro sigue negro (esquina del fondo: de rosa grisáceo a ≈ #b80003).
4. **Add overlay** → el **mismo clip** otra vez, encima del rojo, alineado al inicio (8.5 s).
5. Con esa copia: **Remove BG → Auto removal** («Background removed»): queda solo el personaje.
6. Con la copia recortada: **Adjust → Customize → Graphs** (curvas, canal blanco) → se arrastra el punto superior derecho hasta abajo:
   la lectura bajo la gráfica marca **(255, 0)**. La curva queda plana en 0: el personaje se vuelve **negro puro**.
7. **Alternancia**: se **parte** (Split) el rojo y la silueta en piezas y se **borran** piezas alternadas, de modo que por momentos
   se ve el plano a color y por momentos la silueta. Las piezas cortas duran 0.1–0.2 s; se dejan tramos largos (5.5 s) para el final.
8. **Máscara que revela por partes** (menú **Mask**, opciones None · Horizontal · Mirror · Circle · Rectangle · Heart · Stars, con
   botón **Invert**): en piezas sueltas se pone **Mirror** girada 90° (franja vertical del 15–20 % del ancho sobre el personaje) o
   **Rectangle** (≈ 60 % × 20 % a la altura del pecho, luego ≈ 80 % × 27 %), y la máscara se mueve de pieza a pieza para que la silueta
   aparezca solo dentro de ella mientras el resto sigue a color.
9. **Arrange layers** para dejar la silueta por encima del rojo.

## Equivalente por código
`sa_silueta_roja`: `rojo` (sólido), `mezcla: "multiplicar"`, `matte` (MediaPipe selfie_segmenter = Remove BG), `negro: 1.0` (curva 255→0),
`patron` (piezas `[cuadros, "color"|"silueta", máscara]`), máscaras `lineal` (borde que barre), `franja` (Mirror) y `rect` (Rectangle),
`sol {x, y, r, color}` dibujado detrás del personaje.
