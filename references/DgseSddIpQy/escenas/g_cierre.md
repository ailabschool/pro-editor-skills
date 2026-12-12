# g_cierre: tramo 60.375–75.708 s (cuadros 1449–1816, 368 f)

Plugin: `kit/fx/g_cierre.py` · EDL: `examples/paridad/g_cierre/build_edl.py` → `edl.json` · render: `/home/claude/work/paridad/g_cierre/g_cierre.mp4`
Comparaciones (original | nuestro): `/home/claude/work/paridad/g_cierre/cmp_a_insertos_anillo.jpg`, `cmp_b_cohetes_multitud.jpg`,
`cmp_c_tarjeta_auto_compas_ojo_oficina.jpg`, `cmp_d_hud_tablero_cierre.jpg`, `cmp_e_marca.jpg`. Script: `/home/claude/work/paridad/g_cierre/cmp.py nombre f1,f2,...` (cuadros absolutos del original).
Cuadro local = cuadro del original − 1449. Las 24 duraciones del EDL son las del original (suman 368 f).

Material: solo `/home/claude/demo/src/` (sin descargas extra, así que no hay CREDITS.md propio). Todo lo demás se genera por código.
Subtítulos: mismos cuadros de entrada que el original, texto en español con la misma cantidad de palabras por frase.

## Escenas

### 1. Insertos abstractos: 60.375 s (f1449, 1 f) + 60.417 s (f1450–1451, 2 f) + 61.667 s (f1480–1481, 2 f)
- **Qué se ve**: textura orgánica rosa/roja con estallido blanco a la izquierda; moteado rosa/gris más oscuro; macro rojo de bloques con barrido diagonal.
- **Técnica**: SHOT `inserto_abstracto` (`variant` = `rosa` · `moteado` · `rojo`). Ruido de octavas coloreado por paradas, más un blob gaussiano blanco o cian. El rojo son rectángulos girados 35°, modulados por ruido, con `dir_blur` de 60/45 px a −35°, y el 2.º cuadro baja a 0.62×.
  `{"scene": "inserto_abstracto", "variant": "rosa", "dur": 1}`
- **Medido**: luma del inserto A ≈ 67 (2× sus vecinos); B #2c2427; rojo #341519 → #1e0b0f.
- **Paridad: CASI**. La duración y la energía coinciden. La textura procedimental es más regular que el macro filmado (se nota una trama de ruido cúbico).

### 2. Estación de anillo B/N, ojo de pez: 60.50 s (12 f) + 61.00 s (16 f)
- **Qué se ve**: estación de dos ruedas vista de canto, en umbral de alto contraste, con ojo de pez y viñeta ovalada. Primero pasa de derecha a izquierda girando; luego, más cerca, gira despacio.
- **Técnica**: SHOT `anillo_archivo`. La rueda se dibuja como elipse aplastada en x (`tilt`), con ventanas, rayos y núcleo; la segunda rueda va sobre el mismo eje (`ghost`). Después: umbral, halo de 2.5 px, LUT #000005 → #a6a6a2, `PE.barrel(0.15)` y máscara ovalada de 72 % × 94 %.
  `{"scene":"anillo_archivo","dur":12,"cx":[.66,.05],"R":[.78,.8],"roll":[4,14],"tilt":.42,"ghost":1,"mblur":14,"ease":"in"}`
- **Medido**: k1 ≈ +0.15; viñeta ≈ 70 % × 90 %; altas #878784 tras el acabado.
- **Paridad: CASI**. Encuadre, movimiento, contraste y viñeta coinciden. Falta el detalle de paneles del modelo filmado.

### 3. Trío de cohetes en ámbar (8/8/9 f, 61.75–62.79 s) + lanzamiento nocturno (14 f, 62.79 s)
- **Técnica**: `clip_01_rocket.mp4` con tres recortes (s 1.12 / 2.6 / 1.9) y tres looks de paradas medidas (#574838, #4f3a30, #664929, flama #ffd890), con gamma de 1.5–1.9 para el contraluz. El nocturno es el SHOT `lanzamiento_nocturno`: fondo #040609 y estrella de 14 rayos en (0.565 W, 0.475 H), con núcleo blanco y caída fría #9fb8d0 que gira 0.012 rad por cuadro.
- **Paridad**: trío **CASI** (el material es un transbordador de los 80; el plano abierto en silueta queda menos oscuro). Nocturno **IGUAL** en composición y duración.

### 4. Multitud cenital: retícula 8×4 desde negro (6 f) → cambio por losetas a la versión con cajas (17 f), 63.375 s
- **Técnica**: el motor hace `tin: tiles mode black frames 5 seams .45`, luego `tiles mode swap frames 3`. GFX `cajas_deteccion`: 85 cajas de 22–120 px en un disco de radio 0.44 H, rojo (64,64,200) al 45 %, contorno de 1 px y líneas blancas de red al 35 %. La base se desatura con un look #303337 y el giro sigue (rz 0 → 0.6 → 2.3°).
- **Paridad: CASI**. La transición y el gráfico coinciden. El material (multitud de 1955 en oblicuo, no cenital en plaza circular) cambia el dibujo.

### 5. Tarjeta negra con la frase que crece 1 → 1.62 (26 f, 64.33 s) + blanco 1 f + negativo 1 f
- **Técnica**: plano `black #010306`, subtítulo con `"grow":[1.0,1.62]` (curva del motor), y en el plano siguiente `accent:["white","invert"]`.
- **Paridad: IGUAL** en tiempos y escala. La tipografía es la del motor (ver cambios de núcleo).

### 6. Auto con estelas (12 f) → disolvencia con desenfoque de 4 f + fantasma → compás con empuje (16 f) → ojo con rampa (12 f) → oficina con rampa y cola sobreexpuesta (12 f)
- **Auto**: `clip_05_factory.mp4` (carrocería en la línea de montaje), look teal oscuro #1b2e2c/#6fb0a0, `mblur` de 0.05 → 0.02 W y `dof`. **CASI**: hay estelas y teal, pero no es un deportivo en estudio.
- **Disolvencia**: TRANS `blurfade_fantasma` (`frames 8, mix 4, lift 1.8`). A se desenfoca 20 → 60 px en horizontal con un poco de radial, B entra lineal en 4 f, y queda un fantasma de A al 30 % → 0 durante 4 f. **CASI**: el plano A es oscuro y la mancha teal se ve menos que en el original.
- **Compás**: `still_04_blueprint.jpg` encuadrado en el dibujo (x +0.42), look crema #5b4c44/#898476/#a59685, empuje 2.2 → 2.97 (= ×1.35) y `dof` fuerte. **CASI**: es un plano técnico, no un compás macro.
- **Ojo**: SHOT `iris_macro`, iris procedimental (fibras polares, pupila de 1/3, párpado y brillo) en (0.5 W, 0.6 H), radio 0.34 W, empuje 1.0 → 1.05, POST `rampa_luz` 0.7 → 1.25 (≈ L 26 → 46). **CASI**: se ve más gráfico que fotográfico y le falta esclerótica.
- **Oficina**: `clip_06_office.mp4`, look #03060a → #323b39, `fx.gain [.15,1]`, `blowout 2` (`1−(1−x)·0.45`). **CASI**: la rampa y la cola quemada coinciden; el material no es una oficina vacía en perspectiva central.

### 7. Ventana poligonal sobre persona trabajando (23 f, 67.83 s)
- **Técnica**: `fx.matte` del motor con 7 vértices `[[.47,0],[1,0],[1,.62],[.6,.72],[.47,.93],[.39,.7],[.44,.5]]` (oscila 4 px), `clip_07_printing.mp4`, look cálido #9b6d54.
- **Paridad: CASI**. Forma y posición de la ventana coinciden; el contenido es un operario con prensa, no una persona con laptop.

### 8. Barrido de 1 f → HUD tipo CCTV (15 f, subcortes 4·2·4·2·3), 68.79 s
- **Técnica**: `tin streak 1 f, 150 px` y SHOT `hud_cctv` (`cuts [1,4,2,4,2,3]`). El fondo es el clip nocturno desenfocado y teñido azul marino/cálido, con una caja naranja de 2 px (64,128,208) que cambia de objetivo en cada subcorte, telemetría mono al 25–32 % arriba a la izquierda (el contador avanza) y una línea `persona conf:…` con barra de progreso abajo.
- **Paridad: CASI / IGUAL**. Composición, caja y ritmo coinciden. El fondo es más ruidoso porque el clip trae letreros luminosos.

### 9. Tablero de datos (29 f, 69.46 s)
- **Técnica**: SHOT `tablero_datos`, con las coordenadas medidas escaladas: 6 barras blanco #bfbdbb / naranja #b16403 en x 573–969, topes 450/645/518/712/450/685, líneas de barrido senoidales de 6.5 px a ±10 niveles, separación RGB de 5 px, onda con RGB, gráfica ascendente con relleno naranja, 2 PiP con cajas que cambian cada cuadro y lista mono al 30 %.
- **Paridad: IGUAL** en composición, color y textura (solo cambia el contenido de las PiP).

### 10. Cohete con vapor lavanda (13 f) → cohete sobre la costa con llamada a la acción (41 f) → motores (27 f) → silueta (14 f) → marca (26 f)
- **Vapor**: `clip_01_rocket` con s 3.0 y look #6b686d/#8f8c98. **CASI**: falta el fuego naranja.
- **Costa**: el mismo clip con look teal #013c51/#1c6981/#879496, empuje 1.3 → 1.36 y POST `rampa_luz` 1 → 0.84 en f 33–40 (atenuación medida del 16 %). El subtítulo «Enlace en la bio» se borra en el f 300. **CASI**: no hay costa.
- **Motores**: SHOT `cumulo_motores` (33 toberas en anillos de 1 + 3 + 10 + 20), `gain [1,.42]` (L 52 → 22) aplicado dentro de la escena para que la marca no se atenúe. **CASI**: el dibujo es sintético.
- **Silueta**: `fx.gain [.7,.1]` (L 28 → 4). **CASI**.
- **Cierre de marca**: GFX global `logo_cierre` (start 300, dur 68, cruza el corte de 301). Es una marca propia «Ai» en #ff7a1a, no la forma del original: dos patas de 210 × 60 px a ±65° y un punto cuadrado de 60 px. Cada pieza entra por su propio eje desde las esquinas inferiores y la superior derecha, en 11 f con ease-out cúbico (≈ 84 % del recorrido en 5 f), estirada por la velocidad hasta 3× con alpha 0.75 en vuelo. El punto llega como barra y se vuelve cuadrado. El texto «AI Lab School» aparece al fijarse (lf 11). Hay 13 f sobre negro y fundido lineal de 13 f hasta el f 368.
  `{"type":"logo_cierre","start":300,"dur":68,"fly":11,"fade_start":55,"fade":13,"text_at":11}`
- **Paridad de la marca: IGUAL** en tiempos, trayectoria y curva. CASI en el aspecto: el borde de las piezas queda un poco oscuro por el suavizado.

## Números de paridad (HyperFrames measure)
Ver la sección «Medidas» al final, rellenada tras el render.

## Técnicas reutilizables (para skills)
| nombre corto | para qué | tipo | función |
|---|---|---|---|
| inserto abstracto | 1–2 f de textura macro entre planos sin relación (rosa, moteado, rojo diagonal) | SHOT | `inserto_abstracto` |
| archivo ojo de pez | estructura B/N en umbral con barrel 0.15 y viñeta ovalada | SHOT | `anillo_archivo` |
| estallido nocturno | lanzamiento o explosión lejana en estrella sobre negro | SHOT | `lanzamiento_nocturno` |
| cajas de detección | multitud con ~70 cajas rojas al 45 % y red de líneas | GFX | `cajas_deteccion` |
| iris macro | ojo procedimental sin persona, con empuje | SHOT | `iris_macro` |
| HUD de vigilancia | PiP oscura, caja naranja, telemetría mono, subcortes 4·2·4·2·3 | SHOT | `hud_cctv` |
| tablero de datos | barras con líneas de barrido y RGB, onda, gráficas, PiP | SHOT | `tablero_datos` |
| toberas desde abajo | cúmulo de motores con rampa de luz interna | SHOT | `cumulo_motores` |
| marca por ejes | piezas que entran por su eje desde las esquinas, cruzando cortes, con sostén y fundido | GFX global | `logo_cierre` |
| disolvencia con fantasma | 4 f de mezcla con desenfoque + 4 f de fantasma al 30 % | TRANS | `blurfade_fantasma` |
| rampa de luz | atenuar o subir dentro de un tramo del plano | POST | `rampa_luz` |
| viñeta ovalada | óvalo negro 72 % × 94 % para archivo | POST | `oval_bn` |

## Medidas (HyperFrames 0.10.36, render final contra original 60.375–75.708 s; salida cruda en /home/claude/work/paridad/g_cierre/measure.txt)
- **measure look**: `same_look: true`. Luma 39.9 (orig) frente a 42.9 (nuestro), ratio 1.08. Contraste 33.5 frente a 25.9 (0.77). Saturación 0.57 frente a 0.486 (0.85). Calidez −6.8 frente a +4 (diferencia 10.8). Lo que falta: más contraste y algo menos de calidez; el trío ámbar y el compás crema empujan hacia cálido.
- **measure energy**: r = **0.962**, lag = **0 s**, mean_ratio 0.87 y peak_ratio 1.1. Mismo movimiento en los mismos momentos, con un poco menos de cantidad.
- **measure cuts** (nuestro): cortes en los cuadros locales 31, 41, 49, 58, 73, 95, 135 (disolvencia de 5 f), 155, 167, 218, 247, 260, 301 y 328. Todos caen en los inicios de plano del EDL, que son los del original. Los destellos de 5.04 s (blanco) y 7.38/7.46 s (cola quemada de la oficina) salen como `flash`, igual que en el original. Lo que la herramienta no separa como corte: insertos de 1–2 f (0–3), los cortes 15 y 33 (umbral de cambio), el 202 (barrido) y los subcortes del HUD.
- No se corrió `measure curve` sobre la marca por falta de tiempo. La curva implementada es ease-out cúbico de 11 f (≈ 84 % en 5 f), la misma que midió seg5.md.

## Tabla de paridad
| escena | estado |
|---|---|
| 1 insertos abstractos | CASI (la textura procedimental es más regular) |
| 2 anillo B/N ojo de pez | CASI (menos detalle de paneles) |
| 3 trío de cohetes ámbar | CASI (otro material: transbordador) |
| 3b lanzamiento nocturno | IGUAL |
| 4 multitud 8×4 + cajas | CASI (material oblicuo, no cenital) |
| 5 tarjeta negra 1→1.62 + blanco/negativo | IGUAL |
| 6 auto → disolvencia → compás | CASI (contenido; mancha teal más débil) |
| 6b ojo con rampa | CASI (iris gráfico) |
| 6c oficina con rampa y cola quemada | CASI (contenido) |
| 7 ventana poligonal | CASI (contenido) |
| 8 barrido + HUD CCTV | CASI / IGUAL |
| 9 tablero de datos | IGUAL |
| 10 vapor / costa / motores / silueta | CASI (contenido) |
| 10b cierre de marca | IGUAL en tiempos y trayectoria, CASI en el borde |
