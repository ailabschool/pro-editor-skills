---
name: cuaderno-mapa-mental-dibujado
description: Úsala para editar por código un reel cálido de escritorio y cuaderno (16:9 o 9:16), con frase serif muy espaciada palabra por palabra detrás del lápiz, mapa mental manuscrito que crece en fotos fijas con tachados, dibujo rápido, ojo que se abre y hoja hecha bola que revela un dibujo y una palabra final.
---

# Cuaderno + mapa mental dibujado

Estilo medido cuadro por cuadro en un reel de referencia (11.4 s, 1916×1078, 30 fps, 342 cuadros) y rehecho completo con
los mismos tiempos. Solo visual. Sirve para piezas de «¿qué quieres ser / aprender?»: una pregunta, una lluvia de opciones
escritas a mano que se van tachando y una sola palabra como respuesta.

**La idea**: todo son cortes secos. Nada se anima con suavidad: las palabras del gancho cambian por corte, el mapa crece
como stop-motion de fotos (cada foto trae una palabra más y otro encuadre) y la respuesta final aparece y desaparece por
corte. La calidez viene de una sola luz rasante naranja sobre papel con grano.

## Qué hay en la skill

- `scripts/kit/proedit.py` + `scripts/kit/fx/cm_cuaderno_mapa.py`: motor y plugin (5 escenas + 1 gráfico).
- `scripts/examples/cuaderno_mapa/`: `build_edl.py` (reel completo, 342 cuadros), `src/` (material de dominio público), `CREDITS.md`.
- `references/analisis.md` (mediciones y paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md` (motor).

## Reglas medidas

| Regla | Valor |
|---|---|
| Formato | 16:9 el original (también 9:16: ver «Formatos»), 30 fps, cortes secos en todo el video |
| Gancho | 69 cuadros; 3 sin texto; palabras de 9, 6, 6, 12, 5, 5 y 23 cuadros (la última se queda) |
| Texto del gancho | serif de alto contraste en MAYÚSCULAS, blanco #ffffff, sin sombra; alto de mayúscula 0.186 del alto; centro (0.497, 0.473) |
| Tracking | 0.29–0.54 em en palabras cortas, ~0 en las que ya son anchas; tope de ancho 0.847 (si no cabe se encoge entera) |
| Capas | texto detrás del lápiz y de lo más cercano a cámara; delante de la mano y el fondo |
| Mapa | 17 fotos fijas de 6, 6, 9, 6, 5, 7, 7, 5, 9, 6, 6, 6, 9, 6, 6, 8, 5 cuadros; una palabra nueva por foto |
| Encuadre del mapa | palabra nueva al centro; alto de mayúscula ≈ 0.065 del alto; giro ±8°; las 3 últimas abren el plano |
| Tachados | empiezan en la foto 12; 1–2 rayas; garabato encima en las 2 últimas |
| Papel y luz | papel #c9a088 con grano en relieve; luz desde arriba-izquierda: claro #f0d0b0, oscuro #5a3c34 |
| Dibujo rápido | 40 cuadros, vista rasante, temblor por cuadro |
| Ojo | 19 cuadros: 10 cerrado, abre en 2, 7 abierto |
| Hoja arrugada | bola en 22 cuadros, sale en 24–50 con barrido |
| Palabra final | #fdcd0a, alto 0.187, centro (0.50, 0.476); entra en el cuadro 51 del plano, dura 21, corte de salida; 30 cuadros de imagen sola |

## Técnicas → escena / EDL

| Técnica | Escena | Claves |
|---|---|---|
| Frase espaciada entre capas | `cm_gancho` | `placa`, `tinte`, `palabras [[cuadro, "TXT", tracking?]]`, `texto`, `frente {lo, hi, zona}`, `lapiz` |
| Mapa mental en fotos | `cm_hoja` + raíz `cm_mapa` | `hasta`, `tachadas`, `garabatos`, `vista {x, y, ancho, rz}`, `luz` |
| Línea y palabra que se dibujan solas (variante) | `cm_hoja` | `traza [f0, f1]`, `vista_a` |
| Dibujo en cámara rápida | `cm_dibujo` | `avance`, `quad`, `seed` |
| Ojo que se abre | `cm_ojo` | `placa`, `ojo {cx, cy, rx, ry, piel}`, `abre`, `abre_n`, `sombra_izq` |
| Hoja que se hace bola | `cm_arrugado` | `dibujo`, `arruga`, `sale`, `tachadas`, `garabatos` |
| Palabra final | gráfico `cm_palabra` | `t`, `start`, `dur`, `alto`, `tracking`, `color`, `over_finish` |

Trampa del motor: en una escena de plugin la clave `cam` la usa el motor (mueve el cuadro ya dibujado). Por eso aquí el
encuadre del mapa se llama `vista` y la toma de fondo va dentro de `placa`. Pon siempre `"look": "none"`.

## Receta

1. Escribe la pregunta en 6–7 golpes de 1–2 palabras cortas (≤ 9 letras) y la respuesta en UNA palabra.
2. Lista 12–17 opciones para el mapa y colócalas en `N` (x, y en fracción del papel, separadas ≥ 0.15) y sus uniones en `L`.
3. Copia `scripts/examples/cuaderno_mapa/build_edl.py`, cambia textos, `TACH`/`GARAB` y el material de `src/`.
   Para tu propia toma de escritorio ajusta `frente.zona` al objeto que debe tapar el texto (o usa solo `lapiz`).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 50 a.png` (prueba 6, 50, 84, 178, 200, 231, 262, 300).
5. Render: `nice python3 ../../kit/proedit.py edl.json salida.mp4`. Vertical: `python3 build_edl.py --formato 9:16` (ver «Formatos: 16:9 y 9:16»).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El original es 16:9 (1920×1080) y ese camino no cambia. Vertical: `"w": 1080, "h": 1920` (o `"formato": "9:16"`) en el
EDL, o `python3 build_edl.py [--ailab|--traza] --formato 9:16` (escribe `edl_916.json`, `edl_ailab_916.json`,
`edl_traza_916.json`; sin argumento o con `--formato 16:9` sale el nativo).

Qué hace el plugin solo en 9:16 (y 1:1):
- **Frase serif**: `texto.alto` ya no se multiplica por el alto del cuadro sino por el lado corto (0.186 → 201 px de
  mayúscula, igual que en 16:9) y la palabra se encoge entera si pasa de `ancho_max` × ancho. No hace falta bajar `alto`.
- **Lápiz, pestañas, desenfoques**: se miden contra un 16:9 con el mismo lado corto (no se achatan ni engordan).
- **Placa del gancho y del ojo**: el motor la recorta al centro cubriendo el alto; la `zona` de la máscara y la elipse del
  ojo (`cx, cy, rx, ry`, dadas en fracciones del 16:9) se recolocan solas sobre ese recorte. El ojo sale más cerrado
  de encuadre (macro): si el ojo de tu foto no está cerca del centro, recorta la foto antes.
- **Mapa mental**: `vista.ancho` sigue siendo la fracción del papel que cabe a lo ancho, así la letra ocupa la misma
  fracción del ancho; arriba y abajo se ve más papel y mesa. La hoja que se arruga llena el alto del cuaderno.
- **Cuaderno final**: la `caja` va en fracciones, así que el cuaderno queda vertical y el dibujo se recorta a retrato.

Qué cambia el ejemplo 9:16: `texto` con `tracking` 0.24 (0.14 en la versión AI Lab), `ancho_max` 0.86, y 0.44; palabra
final con `alto` 0.13, `tracking` 0.14, `ancho_max` 0.86; CTA en y 0.73 (dentro del área segura de Reels) con `alto` 0.03.

## QA

- Cada palabra del gancho se lee completa: lo que tapa el objeto de adelante es menos de una letra.
- En cada foto del mapa la palabra nueva está entera dentro del cuadro y ninguna línea cruza una palabra.
- Las palabras tachadas siguen siendo legibles bajo la raya (salvo las de garabato).
- La palabra final entra y sale por corte y el último segundo queda sin texto.
- Sin fundidos, zooms ni deslizamientos añadidos.

## Versión AI Lab School

`python3 build_edl.py --ailab`: Montserrat ExtraBold en el gancho (tracking 0.22, alto 0.15), lápiz y palabra final en
naranja #ff7a1a sobre papel y negro, blanco para el resto. Título en pantalla solo en el gancho; el mapa va sin rótulos
extra y sin zooms repetidos (cada foto es fija). Cierre: «COMENTA «MAPA» Y SÍGUENOS» en Montserrat Bold blanco abajo
(y 0.90) durante el último segundo, después de que sale la palabra final.

## Límites conocidos

- Las manos reales del original (gancho con lápiz girando, manos que arrugan la hoja) no se generan: usa tomas propias o de
  dominio público como `placa`, o acepta el lápiz y la bola por código.
- El párpado por código es plano; con un clip real de un ojo abriéndose usa un plano normal del motor.
