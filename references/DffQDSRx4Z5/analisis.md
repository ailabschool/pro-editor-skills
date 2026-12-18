# Análisis — DffQDSRx4Z5 (mini-documental de filosofía con grabados)

Original: 15.18 s, 455 cuadros, 1076×564 (16:9), 29.97 fps. Solo se analizó lo visual. Reconstrucción completa (455 cuadros a 30 fps) en `examples/filosofia_grabado/`.

## Tabla de planos (cuadro a cuadro)

| Cuadros | Dur. | Qué hay | Escena |
|---|---|---|---|
| 0 | 1 | Título ×2.9 dentro de caja blanca (0.80 W × 0.86 H) sobre el blanco roto | `hf_titulo` caja blanca |
| 1 | 1 | Caja negra 0.355 W × 0.38 H con el título en blanco (×1.15) | `hf_titulo` caja negra |
| 2 | 1 | Título chico limpio | `hf_titulo` |
| 3 | 1 | Salpicadura fuerte | `manchas` fuerte |
| 4–7, 8–10, 11–14, 15–18 | 4, 3, 4, 4 | Manchas distintas en cada tramo; el título no se mueve | `manchas` leve/media |
| 19–20 | 2 | Salpicadura fuerte | `manchas` fuerte |
| 21, 22–23, 24, 25 | 1, 2, 1, 1 | Negativo / positivo / negativo / positivo con el título ×1.3 | `negativo` |
| 26–29 | 4 | Busto a buril sobre blanco (x 0.379–0.625, y 0.149–0.828); el primer cuadro llega corrido | `hf_lamina` grabado |
| 30 | 1 | Blanco | `hf_liso` |
| 31–32 | 2 | Lámina de dibujo a cuadro completo sobre pergamino | `hf_lamina` lleno |
| 33–35, 36 | 3, 1 | La hoja chica centrada (alto 0.82 H); último cuadro corrida 0.19 W a la izquierda y más chica | `hf_lamina` hoja |
| 37–39, 40, 41–44 | 3, 1, 4 | Grabado + espiral áurea a línea sobre crema (caja x 0.409–0.597, y 0.163–0.851); 1 cuadro en negativo | `hf_lamina` tinta + `espiral` |
| 45–46 | 2 | Fuga de luz: humo gris (luma media 49) con trazo blanco diagonal en x 0.67–0.95, y 0.50–0.70 | `hf_fuga` destello |
| 47–64 | 18 | Grabado en B/N duro con etiqueta chica (x 0.22, y 0.39); 1.er cuadro borroso, cuadros 53–54 sobreexpuestos, empuje a pasos | `hf_plano` bn_duro |
| 65–66, 67–69 | 2, 3 | Humo oscuro y 3 cuadros de blanco | `hf_fuga` humo + `hf_liso` |
| 70–80 | 11 | Pintura tenebrista en B/N que se aclara | `hf_plano` bn_pintura + gain |
| 81–101 | 21 | Película B/N en ventana sobre negro (x 0.159–0.84, y 0.135–0.863 = 0.681 W × 0.728 H) | `hf_plano` ventana |
| 102–108, 109–117 | 7, 9 | Dos bustos de mármol, cálidos, cámara en mano | `hf_plano` calido + temblor |
| 118–125, 126–133 | 8, 8 | Dos planos de esculturas en museo | `hf_plano` calido |
| 134–193 | 60 | Escultura en contrapicado; desde el cuadro local 43 un grabado se dibuja sobre la cabeza: 1-0-1-1-0 y queda | `grabado_encima` |
| 194–209 | 16 | Ráfaga de espiral áurea: 2-1-2-1-2-2-1-1-1-1-1-1 cuadros (grabado sobre verde crema, espiral luminosa sobre azul noche, línea fina, nubes con línea negra, nubes con línea luminosa, pintura girada 90°, grabado sobre crema, cielo con línea amarilla, mezcla, grabado, pintura girada, grabado) | `hf_plano`/`hf_lamina` + `espiral` |
| 210–211, 212–213 | 2, 2 | Fuga de luz y negro | `hf_fuga`, `hf_liso` |
| 214–229 | 16 | Torso de escultura en B/N sobre negro, se aclara | `hf_plano` bn_negro |
| 230–231, 232–234 | 2, 3 | Humo azulado y blanco | `hf_fuga` humo tinte, `hf_liso` |
| 235–238 | 2+2 | Ojos de una pintura en primerísimo plano (claro, luego oscuro) | `hf_plano` oscuro |
| 239–244 | 1-1-1-1-2 | Alterna letras griegas doradas sobre negro / ojos | `hf_letras` |
| 245–250 | 6 | Ojos con inscripción de piedra mezclada (opaca a la izquierda) | `inscripcion` |
| 251–253, 254, 255, 256–257 | 3, 1, 1, 2 | Ojos; ojos ×1.25 más claros; gris con destello; negro | |
| 258–378 | 121 | Grabado sepia de ciudad + emblema circular blanco + subtítulo | `hf_emblema` |
| 379–398 | 20 | Negro | `hf_liso` |
| 399–454 | 56 | Logotipo degradado sobre negro | `hf_logo` |

Total: 64 planos en 15.2 s. Duración mediana de plano: 2 cuadros; el 60 % de los planos dura ≤ 3 cuadros. Solo cuatro planos pasan de 16 cuadros (grabado con etiqueta 18, película 21, escultura 60, cierre 121).

## Medidas

- **Blanco**: `#fcf9fd` (BGR 253,249,252), no blanco puro. **Crema**: `#fef7f2`. Verde crema de la ráfaga: `#aeb296`. Azul noche: `#151e25`.
- **Título**: serif romana en mayúsculas (tipo Trajan; libre: Cinzel 600), dos líneas centradas en (0.5, 0.493). Bloque 0.218 W × 0.114 H; línea chica ≈ 0.03 H de alto de mayúscula con tracking abierto, línea grande ≈ 0.055 H. Tinta `#0b0b0b`.
- **Manchas**: negras, de borde roto, 1–3 manchones por tramo casi siempre en bordes y esquinas, con motas sueltas y una rayita vertical. Cambian por corte cada 3–4 cuadros (7.5–10 cambios/s). Nunca se funden ni se mueven.
- **Espiral áurea**: arcos de cuarto de círculo dentro de cuadrados; en la lámina va vertical (x 0.409–0.597), línea de ~1 px a 564 de alto (0.0016–0.0022 de u). En la ráfaga ocupa x 0.06–0.96, y 0.03–0.97. Dos estilos: línea fina oscura (1–2 px) y línea blanca gruesa con halo (4–5 px + halo de ~12 px). La espiral no se traza: aparece completa y cambia de estilo por corte (la opción `dibujo` del plugin la traza si se quiere).
- **Grabado encima** (cuadro 177 en adelante): alto ≈ 0.30 H, sobre cabeza y pecho; tinta casi negra con papel ocre semitransparente; patrón de parpadeo 1-0-1-1-0 y luego fijo; cada aparición está más completa.
- **Ventana**: 0.681 W × 0.728 H centrada, borde duro, negro alrededor; película a 24 fps (se repite 1 de cada 5 cuadros).
- **Fugas de luz**: siempre 2 cuadros; después del humo oscuro van 3 cuadros de blanco. Son la única transición del video; todo lo demás es corte seco.
- **Letras doradas**: 6 renglones a cuadro, alto de letra ≈ 0.125 H, oro de `#7a5a17` a `#fff1b8` con desgaste, sobre `#030201`.
- **Emblema**: diámetro 0.365 H, centro (0.5, 0.497). Entrada: fondo/negro alternando 1-0-1-0-1-1-0-1-0 (9 cuadros); la opacidad del emblema sube de ~0.3 a 1 en ~30 cuadros.
- **Sepia**: percentiles de luma 22 / 59 / 80 / 104 / 198, tono 20°, saturación 0.19; ligeramente fuera de foco.
- **Subtítulo**: sans condensada blanca (libre: Fira Sans Condensed), alto ≈ 0.04 H, centrado en y 0.947; la primera línea entra en ~4 cuadros en el cuadro local 28; la segunda la reemplaza por corte en el 80.
- **Logotipo**: 20 cuadros de negro antes; entra con fundido de 3 cuadros a escala 1.145 y se asienta en 1.0 en 15 cuadros (alto final 0.646 H); se sostiene 33 cuadros; sale parpadeando 0-1-0-1-0 y negro.

## Paridad (HyperFrames 0.10.36, original vs `reconstruccion.mp4`)

- `measure energy`: **r = 0.926, lag 0 s**, peak_ratio 1.0, mean_ratio 1.26.
- `measure cuts`: 15 cortes detectados en el original y 17 en la reconstrucción; coinciden en los cuadros 1, 45, 65, 81, 102, 109, 118, 126, 134, 194, 212, 214, 237 y 379.
- `measure look` (video completo): luma 0.99, contraste 1.09, saturación 0.66, calidez +0.7. Tramo del emblema (8.6–12.6 s): luma 1.05, contraste 1.12, saturación 0.98, `same_look: true`. Tramo del título (0–0.85 s): `same_look: true`.

| Técnica | Estado | Nota |
|---|---|---|
| Título serif chico + cajas + negativos | IGUAL | Mismos cuadros y escalas; texto y tipografía propios |
| Manchas de tinta por corte | CASI | Mismo ritmo y zonas; las del original vienen de una textura escaneada, las nuestras son ruido por código (más redondeadas) |
| Busto a buril sobre blanco | CASI | La foto se convierte a grabado por código; el original es un grabado real de un fragmento de rostro |
| Lámina a cuadro y hoja chica | IGUAL | |
| Espiral áurea sobre lámina | IGUAL | |
| Fugas de luz y destellos a blanco | CASI | Mismo lugar, duración y brillo; el humo del original es película real |
| Grabado B/N con etiqueta, sobreexposición y empuje a pasos | IGUAL | |
| Ventana de película sobre negro | IGUAL | Material distinto |
| Bustos y esculturas cálidos | CASI | El original es video de museo con cámara en mano; aquí son fotos de estudio con temblor y relleno lateral (contraste 1.4 del original, calidez mayor) |
| Grabado que se dibuja sobre la escultura | IGUAL | Mismo patrón de parpadeo y tamaño |
| Ráfaga de espiral (16 cuadros) | CASI | Mismos cortes y estilos de línea; la foto de nubes de NASA está casi quemada y no hay galaxia |
| Torso B/N sobre negro | IGUAL | |
| Ojos + letras doradas + inscripción | IGUAL | Letras e inscripción por código |
| Grabado sepia + emblema + subtítulo | IGUAL | Emblema propio |
| Logotipo final | IGUAL | Movimiento y tiempos; dibujo propio |
