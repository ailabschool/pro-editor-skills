# Fichas por técnica — DfMzGyNBdUH («Storyboard vs Final Video»)

Todas viven en `kit/fx/bf_boceto_final.py`. Cuadros a 25 fps.

## Marco de comparación — escena `bf_comparativa`
- Qué es: fondo + tarjeta de boceto + tarjeta de final + dos etiquetas, fijas todo el video.
- Medidas: boceto `[.0296, .3630, .3907, .3547]`, final `[.4463, .2365, .5287, .4813]`; filo blanco 2 px solo en el final;
  etiquetas Pixelify Sans blancas, tamaños .0307 y .0380 del alto, 29 px arriba de cada tarjeta.
- EDL: `{"scene": "bf_comparativa", "dur": 320, "clean": true, "pares": [...], "etiquetas": {"boceto": "Boceto", "final": "Video final"}}`.

## Entrada — clave `entrada`
- Zoom-out de 18 cuadros de 1.33 a 1.0 sobre todo el cuadro, frenado exponencial. Es la única animación del marco.
- EDL: por defecto usa la tabla medida; `"entrada": false` la quita; una lista propia la cambia.

## Par (boceto ↔ final) — `pares[]`
- `f`: cuadro donde corta el final. `fb`: cuadro donde corta el boceto (por defecto igual; el reel tiene +2, +1 y −1).
- `planos`: uno o varios sub-planos del final bajo el mismo boceto (cortes internos secos).
- `clave`: cuadro local del final del que se saca el boceto. `boceto`: opciones (`trazo`, `sombreado`, `rayado_fondo`,
  `detalle`, `filas`) o `{"src": "mi_boceto.png"}` para usar un dibujo propio.
- Corte seco siempre; nada de fundidos.

## Plano → boceto — función `bf_boceto(img, w, h, ...)` y gráfico `bf_boceto`
- Bilateral ×2 → Canny engrosado (tinta) + esquive (línea fina) → sombra por |gris − mediana| en tres niveles de rayado
  a 48°, 44° y −40° → rayitas tenues en el papel vacío. Todo uint8.
- «El fondo dominante es papel»: un final negro o de color liso da boceto blanco.
- `filas: [y0, y1]` añade filas de guiones arriba y abajo (planos de solo texto).

## Final a 20 fps — clave `cadencia`
- `cadencia: 5` (por defecto) repite 1 de cada 5 cuadros en la tarjeta derecha; `0` = cada cuadro (gancho, estallido).

## Generadores del final — `"gen"` en cada plano
| gen | Qué dibuja | Claves |
|---|---|---|
| `palabra` | palabra centrada que cambia de color y fondo cada 1–2 cuadros | `texto`, `pasos: [dur, fondo, color, escala]` |
| `terminal` | ventana retro con barra de progreso que avanza y empuje lento | `lineas`, `de`, `a`, `fondo`, `barra`, `relleno` |
| `estallido` | estallido de cómic; paleta y giro nuevos por cuadro | `paletas: [dur, fondo, rayos, estrella]`, `texto` |
| `vuelo` | imágenes que salen del centro hacia la cámara sobre azul noche | `srcs`, `n`, `seed`, `arriba`, `abajo` |
| `boton` | yema que baja y oprime un botón; empuje ×1.85 | `texto`, `color`, `color_on` |
| `objeto` | lápiz partido casi quieto sobre degradado cálido | `centro`, `borde`, `cuerpo`, `goma` |
| `cierre` | icono de píxeles que sube y crece, palabra y remate | `texto`, `remate`, `remate_en`, `extra`, `fuente` |

## Plano de material — `"src"` en cada plano
- Video o imagen con `in`, `cam` (igual que el motor), `look`.
- `aterriza: N`: llega desenfocado y se asienta en N cuadros (los tres encuadres del par 7).
- `textos: [{t, fuente: serif|sans|pixel, size, x, y, en, fade, deriva, arco}]`: palabra sobre el plano; `arco` dibuja la
  línea punteada curva hacia un punto.
