# Fichas por técnica — Dfa75PJgdta

Plugin: `kit/fx/tl_texto_lateral_tv.py` (+ `cc_cabeza` y `cc_texto` de `kit/fx/cc_cabeza_cortes.py`).
Ejemplo: `examples/texto_lateral_tv/build_edl.py`. Tiempos en cuadros a 24 fps.

## 1. Estudio oscuro con espacio libre — `tl_estudio`
- Qué es: la persona sentada, iluminada en clave baja, sobre una pared lisa #1a1b20; ocupa un lado y deja el otro vacío.
- EDL: `{"scene":"tl_estudio","src":"clip.mp4","in":0.6,"box":[.71,.53,1.25],"mesa":.80,"dur":28}`
  - `box` = [centro x, centro y, alto] del material en fracción del cuadro. Abierto: alto 1.25; cerrado: 1.75; al fondo: 1.0.
  - Recorta a la persona con MediaPipe (o `matte` con un video de máscara ya hecho) y la pega sobre la pared dibujada
    (`pared`, `luz` .35 = charco de luz detrás). `mesa` = alto donde empieza la mesa (madera dibujada a todo lo ancho +
    la mesa del material encima). `recorte` deja fuera a otra persona del material.
  - Material en B/N: `tono` lo vira a piel en clave baja. Material a color: `"color":"natural"`.
- Regla: persona en x ≥ 0.5 (o ≤ 0.4 para el entrevistador); el lado libre mide ≥ 0.45 W.

## 2. Texto lateral gris — `tl_lateral`
- Medidas: centro x 0.258, y 0.375; tamaño 0.152 H (frase del gancho) o 0.18–0.187 H (palabra sola); #acc7db al 50 %
  (= #63717d sobre la pared); Inter 600, tracking −0.055.
- EDL (global, cruza cortes): `{"type":"tl_lateral","start":0,"dur":29,"x":.258,"y":.375,"size":.152,
  "items":[{"t":"¿Sabes","at":0,"until":5},{"t":"por qué","at":5,"until":9},{"marca":"la IA","at":9,"until":17},
  {"t":"da miedo?","at":17,"until":28,"cola":[1,"#ffffff",1.0]}]}`
- Cada elemento sustituye al anterior por corte seco, centrado en el mismo punto. 5–11 cuadros por elemento.
- `cola: [cuadros, color, alpha]`: 1 cuadro más sobre el plano siguiente; blanco 1.0 sobre destello, gris .22 sobre plano oscuro.
- `marca`: rótulo a color (negrita inclinada con extrusión) en lugar de una palabra. Una vez por video.
- `detras: true` mete el texto detrás de la persona (máscara del plano `tl_estudio`); el original no lo necesita
  porque el texto nunca toca a la persona: úsalo solo si tu encuadre no deja espacio.

## 3. Bloque blanco a dos tamaños — `tl_bloque`
- Medidas: centrado en x 0.477; grande 0.177 H en y 0.335 (Inter 700); chica 0.085 H en y 0.24 (Inter 600); blanco.
- EDL (global): `{"type":"tl_bloque","start":86,"dur":38,"x":.477,"until":37,"cola":[1,.5],"lineas":[
  {"size":.177,"y":.315,"palabras":[["Es solo",0]],"until":8},
  {"size":.177,"y":.335,"palabras":[["hábito",8]]},
  {"size":.085,"y":.24,"peso":600,"palabras":[["un",13],["nuevo",21]]}]}`
- Tiempos del original: frase 0 → palabra grande +8 → primera chica +13 → segunda chica +21 → fuera +37.
- Cada palabra entra con 1 cuadro al 50 % (`entra`, `entra_alpha`). El bloque no se mueve al cambiar de ángulo.

## 4. Corte a película con destello — `tl_destello` (POST)
- `"post":[{"type":"tl_destello","start":0,"dur":2,"pre":true}]` en el plano de apoyo. Cuadro 0 quemado
  (`fuerza` .24; .08–.12 si el clip ya es claro), cuadro 1 +7 %. `pre: true` para que el texto de la cola quede encima.
- Solo en 3 de los 18 cortes a película (el que sigue a un texto lateral o bloque). El resto, corte seco.
- Apoyos: planos normales del motor con `cam` (empuje ≤ 6 %) y, en la ráfaga, `fx.mblur` .004–.02.
- Antes de la cámara web: `{"src":"black","dur":1,"clean":true}`.

## 5. Subtítulo blanco — `cc_texto` (de cc_cabeza_cortes)
- Tres juegos: web/película 0.043 H en (0.5, 0.50) · sobre la TV 0.054 H en (0.411, 0.371) · primer plano 0.092 H en (0.5, 0.52).
- `kind:"bold"`, `tracking:-0.05`, `shadow:.06`, `shadow_a:.45`. 1–3 palabras; 10–17 cuadros por frase.
- Va como gráfico global (`start` en cuadros del video) para que cruce los cortes.

## 6. TV antigua — `tl_tv`
- EDL: `{"scene":"tl_tv","dur":119,"tv":[.415,.60,.187],"pivote":[.446,.495],"cam_s":[1.0,1.21],
  "pantallas":[{"src":"a.mp4","in":.2,"at":0,"paleta":["#1d3b8f","#e2382d","#f2b632","#f4ead2"]},
  {"src":"b.mp4","at":40,"paleta":[...]},{"color":"#e2382d","at":105,"texto":"IA","texto_size":.52}],
  "persona":{"src":"clip.mp4","in":2.0,"box":[.76,.90,1.7]}}`
- `tv` = [centro x, centro y, ancho] de la pantalla principal al inicio. El cuarto (pared, mesa, 4 televisores
  apagados, bocina) se dibuja solo alrededor.
- `pantallas`: cada elemento entra por corte en `at`. `paleta` convierte el clip en cartel de 4 colores planos;
  sin `paleta` se ve el clip tal cual. `cadencia` 2 = 12 fps. `texto` dibuja una tarjeta.
- `cam_s`: empuje del cuarto (+4 %/s medido: 1.21 en 119 cuadros, 1.285 en 160). La persona y el subtítulo no escalan.
- `halo` .5, `esquinas` 5.5 (superelipse), `curva` 0 y `scan` 0 (el original no muestra barril ni líneas; súbelos a
  .05 y .25 si quieres un CRT más marcado), `brillo` 1.12.
- `persona`: mismas claves que `tl_estudio` (`src`, `in`, `box`, `flip`, `tono`, `color`, `matte`, `recorte`).

## 7. Cámara web — `cc_cabeza` (de cc_cabeza_cortes)
- Plano medio: `{"scene":"cc_cabeza","src":..,"s":1.45,"ox":.02,"oy":.16,"blur":.004}`; primer plano: `s` 2.0.
- Material en B/N: `tono` (piel clara) y `tono_fondo` (madera clara), `fondo_gain` 1.25. Material a color: `"color":"natural"`.
- Sin empuje. El subtítulo va al centro, sobre la cara.

## Orden del original (para copiar la estructura)
estudio + lateral (1.2 s) → 5 apoyos (2.4 s) → entrevistador + bloque (1 s) → estudio (0.5 s) → 6 apoyos en ráfaga
(2.7 s) → estudio + palabra (0.75 s) → estudio cerrado + palabra (0.8 s) → 3 apoyos oscuros (2.7 s) → negro 1 cuadro →
cámara web (1.1 s) → 4 apoyos con subtítulo (3.5 s) → TV (6.7 s) → cámara web primer plano (5.8 s).
