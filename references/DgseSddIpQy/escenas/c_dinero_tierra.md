# c_dinero_tierra — 9.583–16.125 s (cuadros 230–386, 157 cuadros)

Plugin: `kit/fx/c_dinero_tierra.py` · EDL: `examples/paridad/c_dinero_tierra/` (`gen_assets.py` → `build_edl.py` → `edl.json`) ·
Render: `/home/claude/work/paridad/c_dinero_tierra/c_dinero_tierra.mp4` · Comparaciones: `cmp_dinero.jpg`, `cmp_tierra.jpg`, `cmp_rafaga.jpg`, `cmp_tiza_formulas.jpg`, `cmp_pared.jpg`.
Todo el material es procedural (guilloché, grabado de buril, fbm, siluetas genéricas) salvo la ráfaga (12 clips + 6 fijas de /home/claude/demo/src). No se bajó nada extra.
L = cuadro local (0 = 9.583 s).

| # | Escena | Orig (s / cuadros) | L | Técnica | Estado |
|---|---|---|---|---|---|
| 1 | Humo azul con brillo ámbar; 2 f de negativo solo del material | 9.583 / 11 | 0–10 | `scene:humo` fbm con deformación de dominio, rampa #000206→#003C5C→#7E938D + ámbar arriba-der., empuje 1.005/f, `inv_head:2` (negativo calibrado a naranja) | CASI: L0 en el original es el negativo del plano ANTERIOR (simulación de fluidos); aquí es el humo |
| 2 | Billete macro, letras grabadas, deslizamiento diagonal + giro | 10.042 / 6 | 11–16 | PNG `gen_billete_letras` (guilloché + leyenda serif rayada, DOF en franja diagonal); `cam x[-.07,.055] y[.06,-.05] rz[0,6] s 1.45`, `fx.mblur .012 @-40°` | CASI (contenido distinto, letras algo más pequeñas) |
| 3 | Retrato grabado (ojo) con empuje | 10.292 / 8 | 17–24 | PNG `gen_billete_ojo`: tono procedural → `engrave()` (líneas onduladas cuyo grosor = oscuridad); `cam s[1.35,1.46]` (≈1.01/f) | CASI (el original tiene más relieve de papel arrugado) |
| 4 | Fajo de canto con bokeh | 10.625 / 7 | 25–31 | PNG `gen_fajo` (70 cantos curvos, fajillas, 2 bokeh), deslizamiento lateral | CASI |
| 5 | Bóveda oscura desenfocada | 10.917 / 6 | 32–37 | PNG `gen_boveda`, deriva | IGUAL en tono/textura |
| 6 | Retícula 8×4 crema → estrellas + Tierra → ZAMBULLIDA | 11.167 / 32 | 38–69 | `scene:tierra` + `tin {tiles, cream, frames 7, open0 .19}`; Tierra d0=150 px en (0.49,0.50); quieta 19 f; razones por cuadro 1.33, 2.0, 1.42, 1.47, 1.53, 1.33, 1.31, 1.27, 1.22, 1.19, 1.2 (medidas del ancho del disco: 365→405→574→845→1293→1716 px); textura de nubes procedural sobre esfera con abultamiento; `zoom_blur` = (razón−1)·1.1; L69 = mezcla 50 % con el primer clip | CASI: tiempos IGUAL; las nubes procedurales tienen menos detalle fino que el material real y salen algo más oscuras/rayadas |
| 7 | Ráfaga 16×1 f con etiqueta mono `\ nombre \` e iris negro | 12.500 / 16 | 70–85 | `scene:rafaga` (un src por cuadro, paletas propias empujadas a sombras teal/altas crema, 3 en negativo, iris en L70, etiqueta DejaVu Mono 2.4 % H al 60 %) | IGUAL en ritmo y tipografía; contenido distinto |
| 8 | Mano con gis en pizarrón → tinta a negro + 2 negros | 13.167 / 11 + 2 | 86–98 | `scene:tiza` (trazos que avanzan, mano desenfocada) + `tout {ink, frames 5}` + plano `black` 2 f | CASI: manchas de tinta y tiempos iguales; la mano procedural se ve plana/naranja (FALTA material real de mano) |
| 9 | Fórmulas cian LaTeX que se transforman | 13.708 / 13 | 99–111 | `scene:formulas` (mathtext CM, alto = px·5, morph de 1 f: anterior 45 % desenfocada + nueva 75 %), fondo #000608→#0E2A30 | CASI: la fórmula larga final sale más pequeña que en el original |
| 10 | Silueta frente a diagrama | 14.250 / 5 | 112–116 | PNG `gen_silueta` (lámina iluminada + árbol genealógico genérico + figura) | CASI |
| 11 | Pizarrón largo, plano abierto | 14.458 / 12 | 117–128 | PNG `gen_pizarron`, `cam s[1,1.036]` (1.003/f) | CASI |
| 12 | Aula con muro de pizarrones | 14.958 / 10 | 129–138 | PNG `gen_aula` + `post flicker ±8 %` | CASI |
| 13 | Manuscrito macro sepia | 15.375 / 18 | 139–156 | PNG `gen_manuscrito` (cursiva procedural, DOF) + `flicker ±9 %` | CASI |

Fragmento de EDL clave (escena 6):
```json
{"scene":"tierra","dur":32,"quieto":19,"d0":150,"blend_last":".../clip_12_horses.mp4",
 "tin":{"type":"tiles","mode":"cream","frames":7,"open0":0.19}}
```
OJO: no usar la clave `hold` en una escena de plugin: el motor la interpreta como impresión a pasos y congela `i`.

## Paridad en números (HyperFrames `measure cuts`)
Cortes detectados en cuadros locales — original (recorte 9.583 s, 6.54 s): 17, 25, 112, 117, 129, 139, 157 (destello final).
Míos: 2, 11, 25, 32, 38, 86, 117, 129, 139. Coinciden exactamente 25, 117, 129, 139. El detector no marca en el original
11/32/38/86 (cortes entre planos de luminancia parecida) ni en el mío 17/112, pero los cortes del EDL están en los mismos cuadros
que la tabla medida (11, 17, 25, 32, 38, 70, 86, 97, 99, 112, 117, 129, 139). Retícula: L38–44 en ambos; zambullida: primer salto en
L57, disco a pantalla completa en L63 en ambos (verificado en cmp_tierra.jpg); ráfaga L70–85 en ambos.
No dio tiempo de correr `measure energy` / `measure look` (presupuesto agotado).

## Técnicas reutilizables
- **grabado-buril** — convierte un mapa de tono en grabado de líneas tipo billete. Generador `engrave()`, `guilloche()`.
- **billete-procedural** — billetes macro sin marcas (letras rayadas, roseta guilloché, DOF). `gen_billete_letras`, `gen_billete_ojo`, `gen_fajo`.
- **humo-fbm** — humo/nubes de color con fbm deformado y negativo calibrado de entrada. SHOT `humo`.
- **zambullida-planeta** — estrellas + planeta diminuto, espera, crash zoom con razones medidas y desenfoque radial, mezcla de salida. SHOT `tierra`.
- **rafaga-1f-etiquetas** — montaje de 1 cuadro por clip con etiqueta mono e iris. SHOT `rafaga`.
- **formulas-morph** — fórmulas LaTeX cian que se transforman cada 2–3 f. SHOT `formulas`.
- **gis-en-pizarron** — escritura de gis progresiva (+ `tout ink`). SHOT `tiza`.
- **parpadeo-exposicion** — POST `flicker`.
- **siluetas-escenario** — fondos institucionales con figura genérica (`gen_silueta`, `gen_pizarron`, `gen_aula`, `gen_manuscrito`).
