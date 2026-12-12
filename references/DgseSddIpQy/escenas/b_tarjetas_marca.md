# b_tarjetas_marca: 4.167–9.667 s (cuadros 100–230, 131 cuadros)

Plugin: `kit/fx/b_tarjetas_marca.py` (6 SHOTS generados, sin personas reconocibles ni marcas ajenas).
EDL: `examples/paridad/b_tarjetas_marca/build_edl.py` → `edl.json` (cuadro local 0 = f100 del original).
Comparaciones: `/home/claude/work/paridad/b_tarjetas_marca/cmp_{tarjetas,codigo_flap,marca,simbolo_fluido,fluido}.jpg`.
Render del tramo: `/home/claude/work/paridad/b_tarjetas_marca/b_tarjetas_marca.mp4` (131 cuadros, crf 23).
Texto: subtítulo en español con el mismo número de palabras y en los mismos cuadros ("Este año AI LAB", "lo resolvió", "y en los mismos", "doce meses", "resolvió el flujo turbulento", "por el"). La marca es "AI LAB" y el símbolo es propio (tres anillos entrelazados con un triángulo).

## Números de paridad (HyperFrames 0.10.36, tramo completo)

| medida | original | nuestra | lectura |
|---|---|---|---|
| look: luma | 92.2 | 84.0 | razón 0.91 |
| look: contraste | 39.5 | 34.8 | razón 0.88 |
| look: saturación | 0.404 | 0.230 | razón 0.57: el original satura más el túnel cálido, las olas teal y las letras pizarra azuladas |
| look: calidez | −11.3 | −6.5 | dif. 4.8 |
| energía (movimiento) | — | — | r = 0.822, desfase 0 s, mean_ratio 0.78, peak_ratio 0.70: se mueve en los mismos momentos y con un poco menos de amplitud |
| cortes (local) | 2*, 40, 57, 77, 116*, 130* | 1*, 57, 77, 130* | 57 (flap) y 77 (marca) coinciden exactos. *El detector marca también saltos internos. El corte 40 (tarjeta→código) no se detecta en la nuestra porque el corte por coincidencia quedó más suave que en el original (el contenido coincide de más) |

`same_look` = false, sobre todo por la saturación. Para cerrarla falta dar más croma al túnel, a las olas y a las letras del tablero.

## Escenas

### 1. Tarjetas sobre túnel: 4.167 s, f100–139, 40 f, local 0–39 · CASI
- **Qué se ve**: tres tarjetas inclinadas (entrevista cálida con círculos dorados, captura de código menta, notas a mano en papel crema) sobre un túnel radial oscuro que gira, con destello cálido. Entran giradas y grandes, asientan, y luego la cámara empuja hacia la tarjeta de código mientras las otras dos salen.
- **Técnica**: `bt_tarjetas`. El túnel es una textura de ruido en coordenadas polares (ángulo × log r) que gira 2.2°/f y avanza, con un perfil radial: centro oscuro, anillo cálido #C0502A en r≈0.32, borde gris-azul y destello gaussiano. Cada tarjeta se pega con `warpAffine` girado, borde claro de 4 px, sombra, desenfoque de foco según la distancia al centro y desenfoque de movimiento. Cadencia de ~18 fps con `"step": 4`. Dentro de la escena el i escalonado se pasa a tiempo real (×4/3) para usar las medidas.
- **EDL**: `{"scene": "bt_tarjetas", "dur": 40, "step": 4}`
- **Medidas**:
  - Entrada en 8 f (out_expo): escala de cámara 1.4→1.0 y giro −14°→−6°.
  - Posiciones asentadas: entrevista c(420,330) w960 · código c(1395,315) w760 · notas c(1160,930) w760.
  - Empuje a la tarjeta de código: ancho 760→1000 (f26)→1525 (f34); centro (1410,320)→(1237,452)→(932,545); giro de la tarjeta a 0°.
  - Las otras dos salen volando entre f17 y f25.
- **Falta**: el túnel original tiene vetas más suaves y más saturadas. El contenido de la tarjeta de entrevista es archivo de oficina de dominio público (figuras diminutas), no un primer plano.

### 2. Código a pantalla completa: 5.833 s, f140–156, 17 f, local 40–56 · IGUAL (cambia solo el contenido)
- **Técnica**: `bt_codigo`. Es la misma página falsa (texto mono en español, encabezado y enlaces azules) ampliada. Deriva +2.2 px/f en x y −1.6 px/f en y, escala 1.003/f, el 30 % exterior se mezcla con una versión desenfocada (σ 6) y los negros se levantan (`alpha .78, beta 40`). Lleva step 4.
- **EDL**: `{"scene": "bt_codigo", "dur": 17, "step": 4}`

### 3. Tablero split-flap: 6.542 s, f157–176, 20 f, local 57–76 · CASI
- **Técnica**: `bt_flap`. Dos paneles #0B1014 con costura vertical en x≈960 y costura horizontal a media letra. Los glifos son Montserrat ExtraBold comprimida a 0.5 en x, con 620 px de altura de mayúscula. El mes va alineado a la derecha en x=790 (se corta en el borde) y el día empieza en x=1090. Cuando un valor cambia se dibuja un fantasma del anterior al 35 %, desplazado −60 px, con desenfoque vertical de rodillo de 46 px. Todo el cuadro lleva desenfoque general σ 3.5. Secuencia de 20 valores que se acelera hacia DIC 25. El primer cuadro es un negativo total con subtítulo incluido, hecho con `accent`.
- **EDL**: `{"scene": "bt_flap", "dur": 20, "accent": ["invert"]}`
- **Falta**: las letras del original son pizarra azulada (#666D6E con más croma azul) y tienen más ruido; las nuestras son gris neutro.

### 4. Marca construida con puntos: 7.375 s, f177–193, 17 f, local 77–93 · IGUAL (marca propia "AI LAB")
- **Técnica**: `bt_marca_puntos`. La palabra se rasteriza en Montserrat Medium y se sacan sus contornos con `findContours`; el contorno de cada trazo da la línea doble. Hay puntos naranjas #B05506 cada ~185 px de contorno (Ø 34 px, 70 % en pares) que aparecen de izquierda a derecha según su x (f0–6) y se asientan desde un desplazamiento aleatorio de 30 px en 3 f. Los contornos #9A9AA8 aparecen letra por letra en f5–10 y el relleno #C3C2C1 en f11–14; los puntos se achican a Ø 22 al llenarse. La salida (f15–16) es una ampliación de 1.09 y luego 1.35 con desenfoque horizontal de 45/120 px y estelas naranjas de 150/300 px.
- **EDL**: `{"scene": "bt_marca_puntos", "dur": 17}`

### 5. Símbolo de piedra girando sobre olas: 8.083 s, f194–214, 21 f, local 94–114 · CASI
- **Técnica**: `bt_simbolo`.
  - Símbolo propio en BGRA 1400²: tres anillos más un triángulo, relleno de mármol procedural (vetas sinusoidales con turbulencia, #C49080 sobre venas #2A1C1C), canto oscuro desplazado 3 % y bisel interno.
  - Olas aéreas procedurales (espuma por umbral de ruido sobre #001723→#0C5868) que giran y escalan con el símbolo.
  - Velocidad angular en campana de 4 + 70·sin²(πi/20) °/f, con pico de ~74°/f en f10. El desenfoque rotacional de todo el cuadro es igual al giro de ese cuadro (8–32 muestras).
  - Diámetro medido: 1230→1050→870→840→795→720 px en f0/1/5/10/14/20.
  - Disolvencia de 2 f medida: el último cuadro lleva 60 % de la simulación (`xfade_out`).
- **EDL**: `{"scene": "bt_simbolo", "dur": 21, "xfade_out": true}`
- **Falta**: las olas son más oscuras y con espuma más pequeña que las del original; los anillos concéntricos del pico se ven, pero menos contrastados.

### 6. Ventana de simulación de fluidos: 8.958 s, f215–230, 16 f, local 115–130 · CASI
- **Técnica**: `bt_fluido`. Usa la doble giro dependiente del tiempo más remolinos pequeños. En lugar de advectar el tinte se componen **mapas de coordenadas**, lo que da filamentos nítidos sin difusión. Hay caché incremental, un paso por cuadro. El tinte son rayas finas con máscara de manchas, evaluadas en el origen de cada píxel. Fondo gris claro #CACFD1, área de trazado x150–1890 / y45–975 con ejes y números, y encabezado diminuto "FPS / Frame / Particles" en y≈36.
  - Primer cuadro: 15 % del símbolo (`xfade_in`).
  - Último cuadro: negativo solo del material (`inv_tail`), así que el subtítulo queda blanco. El f231 del plano siguiente también va en negativo; eso le toca al grupo siguiente.
- **EDL**: `{"scene": "bt_fluido", "dur": 16, "xfade_in": true, "inv_tail": 1}`
- **Falta**: el original está más lleno de tinte y tiene el chorro de entrada más marcado. El negativo de la nuestra sale marrón-naranja apagado porque se invierte antes del grado teal; el original se invierte después del grado y da naranja #C87A30.

## Tabla de paridad

| escena | estado |
|---|---|
| 1 tarjetas + túnel + empuje | CASI (túnel menos saturado) |
| 2 código pantalla completa | IGUAL (cambia el contenido) |
| 3 split-flap | CASI (croma de las letras) |
| 4 marca con puntos | IGUAL (marca propia) |
| 5 símbolo girando | CASI (olas más oscuras) |
| 6 simulación de fluidos | CASI (densidad del tinte, color del negativo) |

## Técnicas reutilizables (para skills)

| nombre corto | para qué sirve | tipo | función |
|---|---|---|---|
| tunel-radial | fondo giratorio con vetas y destello cálido detrás de tarjetas | helper / SHOT | `_tunnel` |
| tarjeta-flotante | pegar una captura girada con borde, sombra y desenfoque de foco y movimiento | helper | `_card` |
| empuje-a-tarjeta | empujar la cámara hacia una tarjeta mientras las demás salen; corte por coincidencia a la captura completa | SHOT | `bt_tarjetas` + `bt_codigo` |
| pagina-falsa | página de repositorio o documento generada (mono, canal verde) | helper | `_doc_image` |
| captura-deriva-bordes | captura a pantalla completa con deriva, 1.003/f y bordes desenfocados | SHOT | `bt_codigo` |
| split-flap | tablero de fechas gigante con rodillo y fantasma | SHOT | `bt_flap` |
| marca-puntos | palabra construida con puntos → contornos → relleno → barrido | SHOT | `bt_marca_puntos` |
| simbolo-marmol-giro | símbolo con textura de piedra que gira con desenfoque rotacional en campana | SHOT | `bt_simbolo` (+ `_symbol`, `_marble`, `_waves`) |
| fluido-mapa-flujo | simulación de fluido nítida por composición de mapas (doble giro) | SHOT | `bt_fluido` (+ `_fluid_map`, `_fluid_dye`) |
| disolvencia-interna | disolvencia de 2 f entre escenas generadas sin tocar el núcleo | parámetro de escena | `xfade_out` / `xfade_in` |
| negativo-solo-material | negativo del último cuadro de una escena generada, con el subtítulo blanco | parámetro de escena | `inv_tail` en `bt_fluido` |

## Cambios de núcleo que convendría hacer (no se hicieron)
- `fx.inv_tail` / `inv_head` no se aplican a los planos con `scene`. Convendría aplicarlos después de `grade` para cualquier plano; así el negativo saldría naranja tras el teal, como en el original.
- `step` pasa a la escena el i ya escalonado. Convendría pasar también el i real (p. ej. `s["_i_real"]`) para que las escenas usen sus medidas en cuadros reales.
