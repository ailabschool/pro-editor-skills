# Fichas por escena — Dg3i1LDR2KE

Plugin: `kit/fx/zi_zoom_infinito.py`. Ejemplo: `examples/zoom_infinito/build_edl.py`.

## Bloque de texto (lo usan todas las escenas)

```json
{"lineas": [[["así", 2], ["se", 4, {"dy": 0.07}], ["aprende", 6, {"dy": 0.10}]]],
 "x": 0.5, "y": 0.52, "ancho": 0.56, "fuente": "Inter-SemiBold", "tracking": -0.055}
```
- `lineas`: lista de líneas; cada palabra es `[texto, cuadro de entrada, {dy, fuente, color, tracking}]`. Todas ocupan
  su lugar final desde el principio y aparecen por corte.
- Tamaño: `ancho` (la línea más larga mide esa fracción del ancho; sirve igual en 4:3 y 9:16) o `size` (fracción del alto).
- `ancla` `l` / `c` / `r`, `interlinea` 0.80, `espacio` 0.17 em, `sombra` 0.18, `color`.
- `una: true`: solo se ve la última palabra (subtítulo de una palabra). Una palabra `""` lo apaga.
- `degradado` [[0, "#hex"], [1, "#hex"]], `desliza` {de: [dx, dy], f, frames}, `entra` / `sale` [cuadro, duración],
  `hasta`, `rugoso` (borde comido).
- `x`, `y` son fracciones del plano que lleva el texto: si ese plano se encoge, el texto se encoge con él.

## zi_zoom_infinito

```json
{"scene": "zi_zoom_infinito", "dur": 108, "look": "none", "paso_fps": 12, "expo": [0.84, 1.16],
 "niveles": [
  {"src": "src/persona.mp4", "in": 0, "zoom": [1.28, 1.08], "zoom_f": [0, 13], "textos": [...]},
  {"src": "src/paisaje1.mp4", "f": 14, "caja": [0.25, 0.24, 0.149], "textos": [...]},
  {"src": "src/paisaje2.mp4", "f": 38, "caja": [0.26, 0.74, 0.16], "textos": [...]}]}
```
- `f`: primer cuadro en que el nivel anterior ya se ve encogido. Separación medida: 24 cuadros.
- `caja` [cx, cy, escala]: dónde queda el nivel anterior dentro de este.
- `pasos` (8) alarga o acorta la curva; `paso_fps` 12 (0 = sin escalón); `marco` {px, color} si quieres filo.
- Función reutilizable: `render_zoom(R, spec, cuadro, W, H)` (la usa la vista previa de `zi_pantalla`).

## zi_mosaico

```json
{"scene": "zi_mosaico", "dur": 125, "curva_dur": 116, "look": "none", "paso_fps": 15,
 "centro": {"src": "src/persona.mp4", "in": 4.6}, "celdas": ["src/a.mp4", "src/b.mp4", "..."],
 "cols": 7, "rows": 7, "separacion": 0.03, "radio": 0.035, "fondo": "#050505", "textos": [...]}
```
- Sin `claves_s` / `claves_rot` usa la curva medida estirada a `curva_dur`. Propias: `[[cuadro, escala], ...]` y
  `[[cuadro, grados], ...]`. Escala 1 = la celda central llena la pantalla.
- Las celdas se cargan en memoria (clips de ≤ 5 s) y corren en vaivén. `salto_c`, `salto_r` cambian el reparto.
- `textos` va pegado a la celda central.

## zi_cabeza

```json
{"scene": "zi_cabeza", "dur": 100, "look": "none", "src": "src/persona.mp4", "in": 8.8, "zoom": [1.12, 1.02],
 "tin": {"type": "zi_latigo", "frames": 3}, "textos": [...],
 "iconos": [{"f": 13, "sube": 22, "x": 0.5, "y": 0.5, "lado": 0.175, "color": "#5b4bdb", "glifo": "destello",
             "cursor": [13, 62], "mueve": [77, 0.462, 5]}],
 "gigante": {"t": "clase", "f": 45, "frames": 4, "ancho": 0.474, "y": 0.543,
             "encima": {"t": "comenta", "f": 29, "size": 0.036, "y": 0.487}}}
```
- `iconos`: `glifo` `destello` / `burbuja` / letras (`"Ed"`); `sube` (cuadros), `pop`, `mueve` [cuadro, x, cuadros],
  `gira`, `cursor` [de, a]. Se dibujan en orden (el primero queda detrás).
- `gigante`: `degradado`, `fuente`, `comillas`, `rugoso`.

## zi_pantalla

```json
{"scene": "zi_pantalla", "dur": 225, "look": "none", "tin": {"type": "zi_bloques", "frames": 5},
 "acento": "#7a5cff", "saludo": "Buenas tardes, Ana", "modelo": "Lumen 2", "prompt": "…", "pasos_txt": ["…"],
 "miniaturas": [...], "adjuntos": [...], "caja_chat": [0.27, 0.06, 0.95, 0.88],
 "camara": [[0, 1, 0.5, 0.5], [58, 1.45, 0.33, 0.43], [100, 1.4, 0.61, 0.42], [140, 1, 0.5, 0.5]],
 "t": {"chat": 9, "explorador": 33, "seleccion": [52, 64], "arrastre": [68, 90], "adjuntos": 92,
       "escribe": [98, 128], "envia": 132, "pasos": [143, 152, 163, 172], "listo": 182, "vista": 192},
 "vista": {"caja": [0.24, 0.22, 0.81, 0.79], "niveles": [...]}, "textos": [...]}
```
- Todo es dibujado: nombres, saludo, archivos y modelo son inventados y se cambian por claves.
- `lienzo` 1.75 (resolución del escritorio respecto al cuadro), `ui` 1.35 (tamaño de la interfaz).
- `vista.niveles` reproduce un zoom infinito dentro de la ventana; `vista.src` pone un clip.

## Transiciones

| `tin.type` | Cuadros | Qué hace |
|---|---|---|
| `zi_latigo` | 3 | plano que entra barrido en horizontal (`px` 0.42 del ancho) |
| `zi_bloques` | 5 | el plano que entra se asoma por rectángulos (`rects` [[x, y, w, h], ...]) |
| `zi_destello` | 5 | quema el plano que sale con fuga de luz (`color`) y corta en `corte` (2) |
