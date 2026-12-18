# Dehjq7QqHeo · fichas por escena

Cada ficha: qué se ve → cómo se rehace con `kit/fx/fe_ojo_pez_texto_curvo.py`. Cuadros a 30 fps; U = lado corto.

## A · Gancho cómic con recorte (0–52)
- Se ve: 3 cuadros de llamas amarillas; persona recortada (contorno blanco) sobre agujas blancas y negro; 4 miniaturas con borde amarillo en las esquinas; palabras amarillas en 4, 6, 10 y 22; golpe de zoom en 30 con palabra grande; látigo de salida.
- Se hace: `fe_comic` con `fondo: "bn"`, `llamas: 3`, `figura.modo: "recorte"`, 4 `tarjetas` con `f: 3`, `camara.zoom` [[3,1],[29,1.07],[32,1.42],[51,1.46]], `sale_latigo: 4`, y un bloque `linea` por palabra.

## B · Silueta → rayos (67–138)
- Se ve: silueta naranja con halo sobre negro y arco de 2 palabras sobre la cabeza; negativo de 3 cuadros en el 15; rayos amarillos, miniaturas a la derecha (entran en 19), 6 palabras apiladas en diagonal.
- Se hace: `fe_comic` con `fondo: [[0,"negro"],[18,"rayos"]]`, `flash: [[15,"negativo"]]`, `figura.modo: "silueta"`, bloque `arco` (cx, cy, rx, ry explícitos) y bloque `apilado` con `l` y `dx` por palabra.

## C · Título dentro del disco (138–201)
- Se ve: disco 0.72 × 0.65 U en (0.49, 0.46), aro de luz, arco de 4 palabras sobre el borde, arco de 3 palabras por dentro abajo.
- Se hace: `fe_lente` con `forma: 2`, `fuerza: 1`, `vineta: .6`, `pluma: .05`, `aro: .9`; dos bloques `arco` sin cx/cy (siguen al disco): `lado: "arriba", radio: 1.02, centro: -93, px: .088` y `lado: "abajo", radio: .78, centro: 97, px: .055`.

## D · «Hay 3 formas» + guardar (201–297)
- Se ve: bokeh café, fichas que aparecen en 1, 3, 5; título amarillo que cae; palabras apiladas; flecha que se dibuja hacia la ficha 2; látigo de cámara a 38° ×1.45; «guarda…» + marcador con rebote.
- Se hace: `fe_tres` con `fichas.f: [1,3,5]`, `flecha: {a: 2, f: [41,55], desde: "abajo"}`, `camara` con claves en 62 y 69, `icono: {tipo: "guardar", f: 69, rot: 38}` y bloques con `rot: 38` para que se lean derechos tras el látigo (el ejemplo calcula sus posiciones con `mundo()`).

## E · Ficha activa (445–474 y 566–592)
- Se ve: fichas que entran deslizándose, una encendida, flecha desde arriba a la derecha.
- Se hace: `fe_tres` con `fichas.f: "desliza"`, `activa: N`, `flecha.desde: "arriba"`, `camara.zoom` 1.12→1.2.

## F · Tarjeta que se abomba (474–566)
- Se ve: glitch blanco de 2 cuadros; tarjeta 1.12 × 0.86 U que asienta; línea centrada de 4 palabras; entre 36 y 56 la tarjeta se redondea y encoge a disco 0.88 × 0.72 U; arco de 6 palabras.
- Se hace: `fe_lente` con `entrada: "glitch_blanco"`, `ancho`/`alto`/`forma`/`fuerza`/`vineta`/`pluma` animados con claves en 36 y 56 (`forma` 14 → 4 → 2.3), bloque `linea` y bloque `arco` con `desde: 40`.

## G · Disco que crece (592–677)
- Se ve: glitch oscuro; disco 0.86 → 1.05 U; abombado y aberración cromática crecientes; dos bloques apilados (abajo izquierda, arriba derecha).
- Se hace: `fe_lente` con `entrada: "glitch"`, `asienta: 0`, `ancho` [[0,.86],[28,.87],[58,1.02],[83,1.05]], `fuerza` 1 → 1.4, `ca` 0 → .03, `aro: 1`.

## H · Persona a cámara con arcos (677–727)
- Se ve: látigo de entrada de 4 cuadros; dos arcos de 2 palabras a los lados de la persona.
- Se hace: `fe_cabeza` con `latigo: 4` y dos bloques `arco` que comparten cx, cy, rx, ry y cambian `centro` (−127 y −50).

## I · Pantalla con subtítulo (727–1461)
- Se ve: interfaz ampliada con bordes desenfocados; una palabra abajo del centro que cambia cada 5–10 cuadros.
- Se hace: `fe_pantalla` (interfaz genérica que se escribe sola) con `camara` y `subtitulo`; sobre material propio, usar el gráfico `fe_palabra`.
