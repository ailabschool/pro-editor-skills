# Fichas de escena — siluetas-tipografia-experimental

Todas viven en `kit/fx/sx_siluetas_tipo.py`. Los tiempos son cuadros a 30 fps.

## sx_palabra (alias sx_silueta) — cuadro por capas
Orden: `bg` → `deco_back` → palabra (si la silueta va delante) → `sil` → palabra (si `sil.front` es false) → `label` → `deco` → `bars` → `inv`.

| Clave | Qué hace |
|---|---|
| `text` | Palabra o lista de líneas. Sin `text` queda solo fondo + silueta. |
| `font` / `fonts` + `font_hold` | `black` (Inter 900), `mont` (Montserrat Black), `slab`, `round`, `script`. `fonts` rota una lista cada N cuadros. |
| `fit`, `maxh`, `y`, `x`, `tracking`, `gap` | Ancho objetivo (fracción), tope de alto de línea, centro, tracking (−0.045), interlínea. |
| `slide` | `{"from": [dx línea 1, dx línea 2], "frames": 12, "drift": 0.0012, "lag": 0}` entrada lateral con frenado. |
| `fg` | `"#hex"` o un fondo (`grad`, `tex`, `video`) = **video/textura dentro de las letras**. |
| `fg_diff` | La palabra invierte lo que hay detrás. `outline: 0.007` solo contorno. `fg_alpha: [a0,a1]`, `text_blur`, `fg_glow`. |
| `fg_deco` | Decoración que vive dentro de las letras (mancha de tinta, figuras). |
| `sil` | `{matte, in, h, x, fill, glow, front, rise:[0.3,0], rise_frames}`; `fill`: `"#hex"`, `grad`, `{"type":"poster","hi","lo","cut"}`, `{"type":"grad_sil","stops"}`. |
| `label` | Texto pequeño: `{text, size, x, y, color, type_frames, words, hl, box, behind, blur}`. |
| `deco`, `deco_back` | `tinta`, `estrellas`, `puntos`, `trazo`, `petalos`, `sol`, `disco`, `punteadas`, `marco`, `mira`, `codigo`, `figs`, `bokeh`; cada una con `fill`, `diff`, `glow`, `blur`, `alpha`. |
| `inv`, `inv_all`, `bars` | Cuadros locales en negativo; todo el plano en negativo; barras negras laterales (0.2). |

Fondos (`bg`): `"#hex"`, `grad {stops, horiz}`, `radial {c0,c1,cx,cy,r,gamma}`, `paper {color}`, `vin`, `stripes {c0,c1}`, `tex {kind, seed, stretch, speed, zoom}`,
`video {src, in, speed, look}`, `grid {color, line, cell}`. Texturas: `sol fuego nebula nebula2 agua hielo solar gris madera`.

## sx_figuras — personas por código
`mode`: `glow` | `tinta` | `blanca`. `figs: [{x,y,h,pose,rot,dx,dy,spin}]`, poses `flota pie cae abre corre corre2 baila tumbado`. `smear` (px), `spot [x,y,r,a]`,
`light {x,y,r,c0}`, `blur`, `bg`, `deco`, `inv`.

## sx_boceto — boceto técnico
`kind`: `pendulo` | `calculadora` | `dispositivo` | `regla`. `style`: `lapiz` | `papel` | `plano` | `rosa`. `zoom [s0,s1]`, `rz`, `labels {…}` para cambiar textos.

## sx_cuadricula
`mode`: `noche` | `dia` | `lineas`. `cols`, `gap`, `step`, `lamp_y`, colores `tile`, `edge`, `light`.

## sx_cono
Cono de luz + figura + `text` tecleado en `type_frames`; `inv`.

## Gráficos globales
`sx_hud {tl, tr, bc, logo, size, bc_size, color, auto}` · `sx_frase {text, size, y, color, wipe, font}` · `sx_fade {mode: mono|grande, text}` · `sx_bokeh`.

## POST
`sx_rgb {px, bars, seed}` · `sx_smear {x, side}` (usa `"pre": true` para que no arrastre el HUD).

## Claves agregadas después

| Clave | Dónde | Qué hace |
|---|---|---|
| `fg_neg`, `neg_sat`, `neg_blur` | `sx_palabra` | letra = negativo del fondo con luz y color reforzados (WHOLE, UNIVERSE, ALL y YOU del reel) |
| `bg` tipo `foto` | fondos y rellenos | foto o video con `s`, `x`, `y`, `rz` en rampa, `flip`, `contraste`, `pivote`, `sat`, `look` |
| `bg` lista + `bg_hold` | `sx_palabra` | releva fondos debajo de la misma palabra |
| `pulso` | `sx_palabra` | tamaño de la palabra por cuadro |
| `sil.fino`, `ancla`, `vaiven`, `eco`, `fill` lista + `cada` | silueta | mate limpio con cámara propia, copias en contorno y relevo de rellenos |
| `mate` en `figs` y en `sx_cono` | figuras | usa tu propio PNG en lugar de la persona por código |
| `clave` {`canal` y/r/g/b, `corte`, `gana`, `suave`, `llena`, `quita`} | `sil` y cada figura de `figs` | saca la silueta de la propia toma: lo oscuro (o lo que no es rojo, verde, azul) es la persona |
| `sigue` "der" / "izq" | `sil` | la espalda que llega cortada a la orilla de la toma sigue bajando, para poder mover a la persona al centro |
| `in`, `speed`, `caja` | figuras con `mate` | la figura es un video y se toma solo esa parte del cuadro |
| `contraluz` | `sx_palabra` | la letra queda detrás de todo lo oscuro de la toma, como pintada en la pared de luz |
| `neg_tono`, `neg_piso`, `inv_sat` | `sx_palabra` | tono del negativo sin color, qué tan oscura puede quedar la letra y destello en negativo sin color |
| `luz` | `deco`, `deco_back` | otra toma sobre negro que se suma encima (chispas, brasas, polvo); acepta `in`, `speed`, `s`, `x`, `y`, `look`, `alpha` |
| `x`, `sombra`, `sombra_r` | `sx_frase` | frase fuera del centro y sombra blanda para fondos con detalle |
