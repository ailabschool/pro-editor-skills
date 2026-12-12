# Fichas por técnica — Dgfh5SEx-fc

Tiempos en cuadros a 30 fps. Posiciones: x = fracción del ancho, y = fracción del alto. Capas del plugin `pr_papel_rojo.py`.

## 1. Palabras de marcador en stop-motion (0–46)
Una palabra negra al centro (0.5, 0.47), ancho 0.34–0.70. Cada palabra vive 4–5 pasos de 2.5 cuadros: paso 0 fragmentos,
1–2 pasos entera, último paso fragmentos. Seis palabras en 1.5 s.
Capa: `{"tipo":"mano","t":"DICEN","x":.5,"y":.47,"f0":2,"f1":12,"ancho":.62}` (`pasos_in`, `pasos_out`, `pedazo`).

## 2. Sombra de mano detrás del papel (46–108)
Entra en 2–4 cuadros, ocupa el centro, muy desenfocada, puntas rojizas. La palabra queda encima y se borra en 3 pasos.
Luego dos palabras rojas chicas (ancho 0.105 y 0.15) a los lados, y = 0.49, cuadros 84 y 93.
Capa: `{"tipo":"sombra_mano","f0":46,"x":.5,"y":.56,"s":.95}`.

## 3. Macro de trazo (108–130 y 130–151)
El mismo dibujo rojo a escala 2.5–2.7; en el segundo plano una línea avanza. Sin movimiento de cámara; solo deriva la luz.
Capa: `trazo` con `s` grande y `grosor` 0.034–0.04.

## 4. Retícula + columna apilada (151–229)
Líneas: borde izquierdo x 0.02, vertical x 0.49–0.51, horizontal y 0.57, subdivisiones. Dos rayas cortas se trazan en 0–24 y 38–50.
Columna a x 0.565, primer renglón y 0.115, interlínea 0.145, tamaño 0.157 (mayúscula 0.11), renglones en 29, 39, 44, 49, 56, 59.
Capas: `trazo` (`previos`, `tiempos`) + `columna` (`lines`).

## 5. Desfile vertical (229–251)
Tres rótulos de marcador (ancho 0.8) separados 0.46 del alto suben y frenan en 11 cuadros con barrido vertical; quedan 11 cuadros quietos.
Capa: `mano` con `y` por claves y `vblur` por claves.

## 6. Recorte sobre rojo pleno (251–259)
Fondo rojo con fibra y viñeta leve. Cabeza negra recortada al centro (alto ≈ 0.6), ojos y boca blancos; 4 poses de 2 cuadros.
Capa: `personaje` con `paso` 2.

## 7. Plumón en macro (259–283)
Plano filmado: punta roja al centro-abajo, cuerpo gris hacia arriba, dedos oscuros desenfocados, dibujo rojo en perspectiva.
Sustituto: `trazo` desenfocado + `plumon`.

## 8. Diagramas con etiqueta (283–306, 306–330, 330–362)
Dibujo rojo completo desde el corte, centrado, alto 0.6–0.88; etiqueta sans chica (mayúscula ≈ 0.02) a los 3–9 cuadros.
Capas: `trazo` (`forma`: `aurea`, `rueda`, `robot`, `red`, `tabla`, `reticula`, `poli`) + `etiqueta`.

## 9. Tabla 3×3 (362–438) y tiza (438–449)
Tabla de 0.78 × 0.6 del cuadro; la esquina inferior izquierda se cierra en 33 cuadros; nueve palabras, una por celda.
Corte seco a negro: la misma tabla en tiza blanca, línea doble, brillo en 5 pasos.
Capas: `trazo forma=tabla` + `etiqueta`; `trazo` con `"tiza": true` sobre `fondo: "negro"`.

## 10. Palabras sobre tiras de papel (539–626)
A la derecha, dos rótulos de marcador (x 0.61–0.96). A la izquierda, tiras de papel claro con la palabra algo desenfocada.
Se quitan por pasos (cuadros 36–45 del plano) y entran otras (48 y 61) con texto rojo.
Capa: `cinta`.

## 11. Personaje que entra + título (755–851)
Rojo pleno. Cuadro 0–1 el recorte llena el cuadro desde arriba; cuadro 2 en negativo; se asienta en 6–7 pasos; parpadea (ojos en raya),
guiña con una mano adelante; el título negro entra arriba a todo lo ancho: primera palabra en 52, completa en 57.
Capas: `personaje` (`poses`) + `etiqueta` (`ancho`, `muestra`), y `negativo: [2]` en el plano.

## 12. Fondo blanco con patrón (1126–1171)
Papel blanco, cuadrícula 8×8 de un icono chico a línea, frase negra en negrita centrada (ancho 0.9, mayúscula ≈ 0.035).
Capas: `patron` + `etiqueta`.

## 13. Palabra con aberración cromática (≈ 50.8–53.7 s)
Palabra minúscula a mano que desborda el cuadro, bordes con franja roja/cian, subrayado negro grueso que se traza.
Capas: `mano` con `ca` 0.008 + `trazo forma=poli` negro.

## 14. No reconstruidas (cómo armarlas)
- Ventana de navegador con diagrama de flujo (56.7–63.6 s): `fondo` blanco o rojo, `trazo poli` para el marco, cajas y flechas, `mano` (Gochi Hand) para los textos.
- Boceto a lápiz de manos que se tocan + andamios (42–48 s y 53.7–56.7 s): imagen de dominio público como plano del motor (`src`) y encima `trazo poli` negro en `gfx`… o como capa futura `imagen`.
- Mano real que escribe (22–23.5 s): no se genera; usa `plumon` o material propio filmado.
- Mitad rojo / mitad papel con palabra blanca (22–23.5 s): dos planos `pr_escena` con `split` del motor.
