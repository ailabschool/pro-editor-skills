# De9p0GAKVAV · análisis y paridad

Referencia: https://www.instagram.com/reel/De9p0GAKVAV/ · 30.04 s · 2556×1440 (16:9) · 24 fps · 721 cuadros. Solo se midió lo visual.
Reconstrucción: `examples/hud_motivacional/` (593 cuadros, 24.7 s) con `kit/fx/hm_hud_motivacional.py`. Fichas por técnica: `escenas.md`.

## Estructura y ritmo (cuadros del original)

| Tramo | Cuadros | Duración | Qué pasa | Cortes |
|---|---|---|---|---|
| Silueta sobre atardecer | 0–28 | 1.2 s | un solo plano; el mate cambia de relleno cada 1–3 cuadros | 12 golpes en 29 cuadros |
| Perfil y cielo | 29–57 | 1.2 s | 3 cuadros barridos + 1 blanco + 15 quietos + 10 de otro perfil | 3 |
| Círculo sobre planos | 58–106 | 2.0 s | 12 planos de 1, 2, 6 o 9 cuadros | 12 |
| Marco HUD + palabras | 107–239 | 5.5 s | un plano; 17 cuadros de entrada, 13 de salida | 0 |
| Calendario y fuego | 240–351 | 4.7 s | empuje continuo que acelera | 0 |
| Hoguera | 352–392 | 1.7 s | plano con figura de espaldas | 1 (barrido) |
| Losetas + rebanadas | 393–475 | 3.5 s | 11 cuadros de losetas, 72 de franjas | 0 |
| Túnel de cuadros | 476–555 | 3.3 s | 22 de aparición, lanzamiento, vuelo; B/N desde 536 | 0 |
| Rostro B/N y código | 556–650 | 4.0 s | 66 cuadros quietos + 29 de parpadeo (5 cambios) | 5 |
| Silueta final | 651–719 | 2.9 s | plano quieto; 720 negro | 0 |

- Primer tercio muy rápido (36 cambios en 4.4 s, golpes de 1–6 cuadros); el resto son planos largos con animación interna.
- Sin fundidos ni disolvencias. Marcadores de cambio: 1 cuadro blanco (32), mate en blanco (11, 57, 80, 476), cuadro barrido (91, 106).
- HyperFrames `measure cuts` detecta 17 cortes en el tramo comparado del original y 19 en la reconstrucción; coinciden 1.21, 2.00, 2.38, 3.00, 3.25, 3.71, 3.79, 3.92 s.

## Colores medidos

| Elemento | Hex |
|---|---|
| Relleno rojo de la silueta | `#e63026` |
| Línea del marco HUD | `#c93311` |
| Palabras HUD (núcleo) | `#ff1f1f` con halo rojo |
| Etiquetas HUD | `#eeeef0` |
| Disco verde (dos variantes) | `#46cf85`, `#36bc65` |
| Disco amarillo / cian / blanco | `#fcde02` / `#00f9f7` / `#eff5fb` |
| Pared del calendario | `#8a120e` con viñeta |
| Virado verde del código | `#2c5f55` → `#9fd8c4` |
| Cielo final | teal `#16444e`, nube `#f58a2a` |

## Medidas del marco y las palabras

- Marco (x0, x1, y0, y1) en el cuadro 206: 0.1905, 0.8118, 0.1854, 0.8049 → ancho 0.6213, proporción 1.78, grosor 3 px a 1440.
- Ancho por cuadro: 126 → 0.7676 · 136 → 0.7336 · 146 → 0.7031 · 156 → 0.6792 · 166 → 0.6588 · 176 → 0.6444 · 186 → 0.6318 · 196 → 0.6240 · 206+ → 0.6213.
- Cajas de palabra en el cuadro 200 (x, y, ancho, alto): (0.756, 0.108, 0.115, 0.053) · (0.203, 0.110, 0.166, 0.054) · (0.536, 0.396, 0.072, 0.022) ·
  (0.297, 0.401, 0.084, 0.022) · (0.507, 0.554, 0.053, 0.026) · (0.375, 0.660, 0.089, 0.031) · (0.689, 0.730, 0.104, 0.051) · la del borde izquierdo ≈ (0.145, 0.525, 0.148, 0.050).
- Disco: radio/alto 0.363–0.368 (verde A), 0.400 (verde B y blanco), 0.358 (amarillo), 0.362 (cian).

## Paridad

Comparación sobre el mismo tramo (`work/De9p0GAKVAV/comparacion.mp4`; el original se remapea con `mapa_ref.json`).

| Medida HyperFrames | Valor |
|---|---|
| `measure energy` (24.7 s completos) | r = 0.887 · desfase 0 s · mean_ratio 1.01 · peak_ratio 1.02 |
| `measure energy` cuadros 0–239 (silueta, círculo, HUD; tiempos idénticos al original) | r = 0.926 · desfase 0 · mean_ratio 1.03 |
| `measure energy` cuadros 240–592 (tramos acortados) | r = 0.791 · desfase 0 · mean_ratio 0.97 |
| `measure look` global | luma ×1.11 · contraste ×0.94 · saturación ×0.99 · `same_look: true` |
| `measure look` por tramo | 0–4.5 s: saturación ×0.73 · HUD: luma ×1.01, contraste ×0.87 · rebanadas/túnel: contraste ×0.78, saturación ×1.43 · final: luma ×1.25 |

| Técnica | Estado | Nota |
|---|---|---|
| Golpes de mate (negro, blanco, clip adentro) | IGUAL | mismos cuadros; en el original alternan dos mates (persona y edificio), aquí todos van a la persona |
| Silueta roja plana + palabra gótica | IGUAL | `#e63026`, 3 cuadros, palabra recortada por el mate |
| Perfil con estela, luna, cuadro blanco y eco | CASI | la estela y la luna son dibujadas; el material es archivo B/N virado, sin el desenfoque óptico del original |
| Círculo: discos, colores, rayado de gis, rellenos | IGUAL | tiempos y radios medidos; planos dibujados por código (menos densos y menos «a mano» que los del original) |
| Marco HUD: tamaño, encogimiento, etiquetas | IGUAL | mismo ancho por cuadro y mismas posiciones de etiqueta |
| Palabras HUD: posiciones, tamaños, vuelo, resplandor, destellos | IGUAL | posiciones finales medidas; trayectorias aproximadas con una curva por palabra |
| Entrada del HUD (parpadeo, polvo, lente) | CASI | mismo patrón de brillo; el polvo y la lente son más simples |
| Salida del HUD (empuje al interior) | CASI | el original entra a un monitor que muestra el plano siguiente; aquí empuja hacia un punto del video |
| Calendario, pared roja, banda de luz, chispas | IGUAL | dibujado por código |
| Fuego sobre la cabeza | CASI | llama dibujada por código, estilizada; no hay brasa que se sigue ni barrido a la hoguera (se sustituye por corte con barrido) |
| Hoguera con figura de espaldas | CASI | fuego real de dominio público (quema prescrita en bosque) en vez de hoguera al atardecer |
| Losetas 3×3 | IGUAL | 11 cuadros, una loseta por cuadro |
| Rebanadas del rostro | IGUAL | 7 franjas + 3 barras con los tiempos medidos; el retrato de archivo tiene menos resolución |
| Túnel de cuadros | CASI | misma secuencia (lejos → lanzamiento → vuelo → B/N); el original inclina las tarjetas en 3D real y tiene pilas más ordenadas |
| Rostro B/N con caja de ojos | CASI | caja por coordenadas fijas (no sigue el rostro); sin el desenfoque de lente del original |
| Código verde espejeado con parpadeo | IGUAL | mismos tramos de verde, ruido y quemado |
| Silueta negra final con estela | IGUAL | |

Tramos acortados en la reconstrucción: calendario 112 → 60 cuadros, hoguera 41 → 30, rostro B/N quieto 66 → 30, silueta final 69 → 40.
No se rehicieron los cuadros 330–351 (seguimiento de una brasa).

## Material y sustituciones

Las tres personas del original se sustituyeron por personas de «Using the Bank» (1947, Prelinger, dominio público) con mate de MediaPipe.
Cielo y fuego: National Park Service. Túnel: 16 pinturas CC0 del Cleveland Museum of Art. Texto en pantalla propio, en español, sobre aprender IA.
Detalle en `examples/hud_motivacional/CREDITS.md`.

## Necesidades del motor resueltas dentro del plugin

- `zblur`, `mblur` y `barrel` no aplican a escenas de plugin: el plugin trae `hm_zblur`, `hm_mblur`, `hm_blur`, `hm_barrel` y `hm_fx_frames`.
- Los clips cortos se congelan al terminar en `Source.frame`: `_tsrc` del plugin los recorre de ida y vuelta.
- Colocar persona y mate con la misma transformación que un fondo «cover»: `persona.cover`.
