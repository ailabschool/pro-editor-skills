# DgXVKKvx6mW — ficha por técnica

Cuadros de la referencia (29.97 fps). Entre paréntesis, cómo se hace con el plugin `eg_ensayo_gotico`.

1. **Titular de apertura (0–62).** Plano oscuro vertical con empuje lento. Cinco renglones que llenan x 0.139–0.862:
   sans crema (alto fijo 0.092) / palabra gótica roja / sans / sans / gótica roja + «.”» en crema. Entran en los cuadros
   0, 17, 23, 40, 54, cada uno por corte con 2 cuadros dobles. (`eg_titular` con `rows[].h` y `rows[].f`.)
2. **Subtítulo (62–135 y casi todo el video).** Frase mono amarilla a y 0.821; dos frases en 73 cuadros; un golpe
   verde-amarillo de 8 cuadros sobre el mismo plano (mismo `src`, otro `look`). (`eg_sub`.)
3. **Fuga de 15 cuadros + ráfaga de ojos (494–524).** Rayas oscuras → naranja → ámbar → negro → azul hielo ×4 → rosa ×2 →
   miel ×3; luego 6 ojos de 2–3 cuadros con una palabra gótica blanca curva abajo. (`eg_fuga`, `eg_palabra` con `arco` y `rz`.)
4. **Cuatro bloques de titular sobre un solo plano (524–739).** Plano de 215 cuadros (lámpara, chispas). Bloque 1: palabra
   chica + gótica grande / sans / chica + gótica / sans. Bloques 2 y 4: sans / sans más alto / gótica roja. Bloque 3: dos sans.
   Cada bloque reemplaza al anterior por corte. (`eg_titular` ×4 con `start` propio.)
5. **Ráfaga + rayas + VHS + estática (739–768).** 5 planos de 2 cuadros, 7 de rayas de cinta, 9 de pantalla negra con texto
   que desborda y barra de tracking, 3 de estática gris. (`eg_fuga` «rayas», `eg_vhs`, `eg_estatica`.)
6. **Derrame de píxeles (868–913).** Cielo claro con ciudad; las columnas se derraman hacia abajo desde el horizonte.
   (`eg_derrame`.)
7. **Quemado + nota (1420–1432).** Plano claro, 4 cuadros de quemado rojo/blanco/ámbar, 3 de nota manuscrita verde.
   (`eg_fuga`, `eg_nota`.)
8. **Foto redondeada (1818–1900).** Negro casi total y una imagen con esquinas redondeadas al centro-arriba, dos frases.
   (`eg_foto`.)
9. **Palabra serif (2091–2134).** Tres planos en blanco y negro de 14–15 cuadros; en el de en medio, palabra serif blanca
   con punto. (`eg_palabra` con `font: "serif"`.)
10. **Sello (2134–2324).** Sello blanco fijo, aro de texto girando, 25 planos de 7–8 cuadros con look verde-azul; en 1 de
    cada 3 un barrido rojo plano; subtítulo sigue. (`eg_sello` global + `eg_rojo` por plano.)
