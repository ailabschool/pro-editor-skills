# DPr3iaLjNdA — fichas por técnica

Plugin: `kit/fx/rd_recomendacion_dia.py`. Ejemplo: `examples/recomendacion_dia/`. Tiempos en cuadros a 24 fps.

## 1. Ráfaga del gancho (planos normales del motor)
25 planos de `dur: 3`, cada uno de otra escena (en el ejemplo, `src/rafaga.mp4` trae 25 momentos de 3 cuadros seguidos y
cada plano entra en `in: n*3/24`). `look: "none"`, cámara fija. Elige imágenes muy distintas entre sí (color y escala) y
deja la más limpia para el final: sobre los dos últimos planos se lee el título completo.

## 2. `rd_titulo` (GFX global, `over_finish: true`)
```json
{"type": "rd_titulo", "start": 0, "dur": 75, "y": 0.505, "over_finish": true, "lineas": [
  {"estilo": "serif",  "palabras": [["esta", 3], ["es", 6], ["quizá", 9], ["la", 12], ["clase", 15], ["más", 15], ["brillante", 21, true]]},
  {"estilo": "grande", "palabras": [["EN", 39], ["ANIMACIÓN", 48]]},
  {"estilo": "chica",  "palabras": [["jamás", 63], ["hecha", 66]]}]}
```
Cada palabra es `[texto, cuadro_de_entrada, énfasis?]`; el cuadro es relativo a `start` y debe caer en un corte (múltiplo
de 3 en la ráfaga). El tercer valor `true` la pone en negrita cursiva. Estilos: `serif` (0.0272 H), `serif2` (0.036 H, para
la frase de dos líneas), `grande` (0.0625 H, Montserrat Black, tracking −0.07), `chica` (0.0232 H). Opciones: `y`, `x`,
`interlinea` 0.93, `glow` 0.16, `glow_color` #f2e500, `glow_a` 0.55, `fuente_enfasis`, `escala_enfasis` 1.04 y
`estilos: {nombre: {fuente, tam, color, tracking}}` para cambiar todo (así se hace la versión AI Lab School).
La línea grande debe medir 0.8–0.9 W: 10–14 letras.

## 3. `rd_tarjeta_dia` (SHOT)
```json
{"scene": "rd_tarjeta_dia", "dur": 42, "look": "none", "texto": "DÍA 3", "etiqueta": "CLASES ANIMADAS"}
```
Por defecto: `ancho` [0.37, 0.77] (fracción de W, inicio → fin), `curva` 1.25 (algo más rápida al principio), `paso`
[0.050, 0.080] (retícula), `fondo` #1a1919, `linea` #444343, `color` #ae74f8, `fuente` "condensada" (Anton), `estira` 1.45,
`ancho_etiqueta` 0.545, `doses` true, `polvo` 0.5, `fuga` "suave" (`null` para quitarla), `fuga_fuerza` 1.0.
Dura 42 cuadros en el original; si la alargas, baja `ancho[1]` para conservar ≈ +1 % de W por cuadro.

## 4. `rd_tarjeta_cartel` (SHOT)
```json
{"scene": "rd_tarjeta_cartel", "dur": 108, "look": "none", "src": "src/cartel.png"}
```
Por defecto: `ancho` [0.616, 0.70], `paso` [0.0528, 0.0556], `y` 0.499, `sombra` 0.6, `sombra_blur` 0.028, `borde` 0
(px; `borde_color`), `fuga` "fuerte", `doses` true. El cartel es cualquier imagen 2:3; `hacer_cartel.py` dibuja uno por
código (cielo en degradado, rayos, motivo central, franja inferior de 28.5 % con título y bajada).
El subtítulo (y = 0.74) cae sobre la franja inferior del cartel: deja ese renglón sin texto en el cartel.

## 5. `rd_subtitulos` (GFX global, `over_finish: true`)
```json
{"type": "rd_subtitulos", "start": 139, "dur": 422, "over_finish": true,
 "bloques": [{"f": 0, "t": "Este es el día 3"}, {"f": 24, "t": "de compartir las mejores"}, {"f": 51, "t": "clases animadas de la historia."}]}
```
`f` es relativo a `start`. Cada bloque dura hasta el siguiente; `{"f": N, "t": ""}` lo borra. Por defecto: `tam` 0.0221,
`color` #f6d310, `y` 0.74, `fuente` "serif", `sombra` 0.05, `sombra_color` #5a3200. Un bloque = 2–6 palabras, una línea
(≤ 0.75 W); ≈ 1 bloque por segundo; los cambios siguen a la voz, no a los cortes.

## 6. Planos de película (planos normales del motor)
```json
{"src": "src/mapa.mp4", "in": 0, "dur": 37, "look": "none", "cam": {"s": [1.0, 1.045], "x": [0, 0], "ease": "linear"}}
```
`fit` por defecto es `cover`: llena el 9:16 con el alto de la fuente. `cam.x` desplaza el recorte (fracción del ancho del
cuadro; con fuente 16:9 el rango útil es ±1.08, con 4:3 ±0.68, con 3:4 ±0.16). Empuje: solo 1 de cada 4 planos, `s` de
[1, 1.03] a [1, 1.09] según la duración (0.12 % por cuadro), siempre lineal.

## 7. `rd_fuga` (POST)
`"post": [{"type": "rd_fuga", "start": 0, "dur": 14, "modo": "fuerte"}]` pone la fuga de luz sobre cualquier plano.
`modo`: "suave" (11 cuadros) o "fuerte" (14); `fuerza` multiplica la envolvente.

## Acabado
`"finish": {"vignette": 0, "grain": 0.012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}` y `look: "none"` en todos los
planos: el original no etalona.
