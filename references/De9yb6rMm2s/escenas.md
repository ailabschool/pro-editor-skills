# Fichas por técnica · perfil biográfico (De9yb6rMm2s)

Plugin: `kit/fx/pb_perfil_biografico.py`. Tiempos en cuadros a 24 fps. Posiciones y tamaños en fracción del cuadro.

## pb_sub (GFX) · subtítulo que cambia con la voz
Original: todo el video. Global en la raíz del EDL (`"gfx"`), con `over_finish: true`.
```json
{"type": "pb_sub", "start": 0, "dur": 578, "over_finish": true, "size": 0.079,
 "caps": [{"f": 2, "t": "Esta es"}, {"f": 19, "t": "la historia"},
          {"f": 190, "t": "_¿Cómo es_ posible", "y": 0.65}, {"f": 222, "t": "¿¿sola??", "estilo": "grande"},
          {"f": 378, "t": "No era", "estilo": "negro"}, {"f": 480, "t": ""}]}
```
- `caps[].f` cuadro absoluto; cada entrada dura hasta la siguiente; `"t": ""` limpia. 1–3 palabras, 2.2–2.6 cambios/s, corte seco.
- `_texto_` = cursiva serif (Instrument Serif Italic), el resto Inter Bold tracking −0.055.
- `estilo`: `normal` (blanco + halo), `grande` (×2.35, `k` para otro factor), `negro` (sin halo, para fondos claros).
- `y` 0.471 por defecto; 0.65 en planos de diálogo. `size` 0.079 del alto en 16:9, 0.036 en 9:16.
- Opcionales: `halo` (0 = sin halo), `gastado` (0–1 borde irregular), `fuente` (peso Montserrat o `Inter-…`), `color`, `color_grande`, `tracking`.

## pb_titulo_rojo (GFX) · palabra roja gigante
Original 3.38–4.30 s (22 cuadros). `{"type": "pb_titulo_rojo", "text": "APRENDER", "w": 0.84, "alto": 0.50, "dur": 22}` sobre un plano oscuro (`pb_tinte` `bar`).
Anton (OFL) estirada al rectángulo `w` × `alto`; `color` #f0121a; `crece` 0.03; `"plano": true` = rojo parejo, sin sombra ni degradado (así lo usa el reel).

## pb_tinte (POST) · virados por plano
`"post": [{"type": "pb_tinte", "modo": "rojo", "pre": true}]` — **siempre con `pre: true`** para que el subtítulo no se tiña.
Modos: `negativo_cian` (4 cuadros), `rojo`, `verde`, `verde_claro`, `bar`, `azul_noche`. `contraste` opcional. Pon `"look": "none"` en el plano.

## pb_limpia (POST) · empareja tomas antes del revelado
`{"type": "pb_limpia", "pre": true, "suave": 0.45, "azul": 0.25, "tapa": [[0, 0.61, 0.90, 0.037, 0.046], [12, 0.58, 0.89, 0.037, 0.046]]}`
`suave` baja la nitidez dura de los planos generales; `azul` calla solo los azules para que mande el rojo; `tapa` desenfoca una marca y la sigue
(`[cuadro, x, y, radio x, radio y]`). En `build_edl.py` se pide con `suave=` y `marca=[[cuadro, u, v], …]` en coordenadas de la toma.

## pb_tv (POST) · pantalla de tubo
Original 64.86–66.07 s. `{"type": "pb_tv", "pre": true, "celda": 7}`: baja resolución, cian, franjas verticales, banda que rueda.

## pb_columnas (SHOT) · gancho de tarjetas
Original 0.00–2.00 s (48 cuadros). `{"scene": "pb_columnas", "dur": 48, "srcs": [9 fotos], "paso": 5.4, "flash": 28, "filas": 1, "clean": true}`.
Tarjeta nueva cada `paso` cuadros alternando columna; entra desde abajo en `entrada` (7) cuadros con desenfoque. `filas: 2` en 9:16.

## pb_mosaico (SHOT) · retícula que se destapa
Original 4.92–5.84 s (22 cuadros). `{"scene": "pb_mosaico", "dur": 22, "cols": 3, "rows": 2, "paso": 2, "srcs": [...], "ins": [...], "orden": [0,1,2,3,5,4]}`.
Primer cuadro de cada loseta quemado al 45 %. Encima va una palabra `grande` del subtítulo.

## pb_marco_luz (SHOT) · foto sobre blanco con haz de luz
Original 9.93–11.50 s (13 + 24 cuadros) y 29.9–30.9 s.
```json
{"scene": "pb_marco_luz", "dur": 36, "src": "src/mayor.mp4", "in": 0.2, "clean": true,
 "intro": [{"src": "a.jpg"}, {"src": "b.jpg"}, {"src": "c.jpg", "negro": true}, {"src": "d.jpg", "negro": true}]}
```
`rect` [0.20, 0.22, 0.80, 0.825] · `asienta` 8 · `escala0` 1.18 · `deriva` 0.015 · `intro_dur` 3 · `borde` (marco blanco extra, 0 por defecto) ·
`tinte` (cualquier modo de `pb_tinte`) · `luz`: `{"arriba": [[x,y],[x,y]], "abajo": [[x,y],[x,y]], "gris": 103}` para mover las cuñas (9:16) ·
`foco`: `[u, v]`, a qué punto de la toma mira la ficha cuando la cara no está al centro.

## pb_textura (SHOT) · fotocopia ruidosa
Original 28.49–29.90 s (34 cuadros). `{"scene": "pb_textura", "dur": 34, "srcs": [...], "clean": true}`.
`patron`: una letra por cuadro — `o` oscuro (solo subtítulo), `a` grises con grano, `b`/`c` quemado a blanco. Cada bloque cambia de encuadre y alterna positivo/negativo.

## pb_palabra (SHOT) · palabra sola sobre blanco con figura
Original 45.84–46.67 s (21 cuadros). `{"scene": "pb_palabra", "dur": 21, "text": "práctica", "sil": 7, "rayas": 7, "rayas_src": "src/factory.mp4", "clean": true}`.
`figura`: `"avion"` (dibujado) o ruta a un matte (blanco = figura). `size` 0.172 (0.085 en 9:16). Subtítulo `negro` solo durante `sil`.

## Ojo macro (plano normal del motor)
Original 38.29–38.70 s (10 cuadros). `{"src": "src/ojo.jpg", "dur": 10, "cam": {"s": [1.25, 1.34]}}`. Con foto a color no pongas tinte.

## pb_collage (SHOT) · recortes B/N sobre verde
Original 51.34–52.51 s. `personas`: `[{"src", "matte", "in", "dur", "fondo": "verde"|"oscuro", "fondo_src", "x", "alto"}]`, 6–9 cuadros cada una.
Matte = video o imagen blanco/negro (MediaPipe selfie_segmenter; se usa la mancha mayor). `mano: false` quita la mano de sombra.

## pb_billete (SHOT) · acercamientos a billete ficticio
Original 57.77–59.85 s (50 cuadros). `{"scene": "pb_billete", "dur": 50, "cada": 2, "zoom": [1.7, 2.9], "valores": [10, 20, 50, 100]}`.
Billete propio («Banco de las Ideas»), no imita ninguno real. Subtítulo en `negro`. En 9:16 `zoom` [3.2, 5.0].

## pb_carta (SHOT) · carta + título rojo sobre madera
Original 63.60–64.86 s (30 cuadros). `{"scene": "pb_carta", "dur": 30, "text": "TRUCO", "letra": "IA"}`.
`cx` 0.345 · `tx` 0.49 · `alto` 0.25 · `ancho_max` 0.40 · `giro` 8 · `deriva` 0.03 · `color`.

## pb_logo (SHOT) · logo de rombos de luz
Original 69.82–73.9 s. `{"scene": "pb_logo", "dur": 98, "grande": 26, "fundido": 20, "clean": true}`.
Marca propia (tres rombos en escalera). `escala` 0.70 · `texto` + `texto_size` + `texto_y` para el nombre de marca.

## Cuadro negro con subtítulo
`{"src": "black", "color": "#000000", "dur": 3–5, "clean": true}` con una entrada de `pb_sub`: el halo hace de foco.

## Las tres ideas que sostienen el ejemplo «El del contrabajo»

1. **La toma que lo descubre** (58 cuadros a 1.55×): la cámara deja a la cantante y termina en él. Es una toma normal de rodaje; el texto la vuelve
   argumento. En vertical el encuadre acompaña el movimiento (`u` de .56 a .47).
2. **El apagón** (14 cuadros + 13 de negro): en 16:9 la sombra cae solo del lado donde está él (`tc_piso`, `lado: "der"`, y0 .43, y1 .54, negro) y
   la palabra ocupa su lugar. En 9:16 el plano ya lo tenía solo a él y se apaga completo.
3. **El azul significa «sin él»**: `FRIO` aparece en cuatro planos seguidos y en ningún otro lado; el regreso entra con destello, color y sus manos.
