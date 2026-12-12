# Paridad por escena — relleno fractal (DdRkI5hMu64)

Reconstrucción: `examples/relleno_fractal/build_edl.py` → `edl.json` (1620x1080, 24 fps, 192 cuadros) con el plugin
`kit/fx/relleno_fractal.py` y las texturas de `kit/fx/texturas_fractales.py`. Render: `/home/claude/work/rf/relleno_fractal.mp4`.
Hojas original | nuestro: `/home/claude/work/rf/cmp_{ojo,perfil,cuarto,manos,halo,campo}.jpg`.

## HyperFrames (video completo, ronda 2)

| Medida | Valor |
|---|---|
| Cortes | 19, 38, 56, 80 + destello 4.458 s — idénticos al original |
| energy | r 0.977, lag 0 s, mean_ratio 1.12, peak_ratio 0.89 |
| look --compare | luma 0.89, contraste 0.95, saturación 1.05, calidez +5.9 |

Por escena (energy r / mean_ratio · look luma / saturación / calidez). En perfil, cuarto y manos el relleno cambia todos los
cuadros y la energía es casi constante: r bajo ahí no indica desfase, solo que no hay picos que correlacionar.
Ronda 2 = escenas rehechas (ojo, manos, destello, campo); perfil, cuarto y halo no cambiaron.

| Escena | Cuadros | energy r · mean | look luma · sat · calidez | Resultado | Qué falta |
|---|---|---|---|---|---|
| 1 Ojo (r2) | 0-18 | 0.85 · 0.76 | 1.60 · 0.89 · +16.4 | CASI | Ojo generado por código (piel con poros, esclerótica con venas, pestañas, ceja, párpado nativo cerrado 0-2 / medio 3 / abierto 4, máscara del iris recortada por los párpados, limbo y brillo). Queda más claro y "limpio" que el original (luma 1.6): falta oscurecer la piel ~35 %, sombra de ceja más ancha y algo de desenfoque de lente |
| 2 Perfil | 19-37 | 0.49 · 4.32 | 0.95 · 1.60 · +15 | CASI | Silueta recortada en papel (Met) con otra pose (sin cabeza agachada ni cuello largo); relleno más saturado/cálido |
| 3 Cuarto | 38-55 | 0.00 · 1.45 | 0.68 · 1.07 · −5.3 | CASI | Material B/N de 1947 ampliado 2.4x (blando); máscara parcial de la persona; falta la fuga de luz verde del primer plano; más oscuro |
| 4 Manos (r2) | 56-79 | 0.21 · 1.22 | 1.42 · 0.38 · +1.0 | CASI | Siluetas de mano señalando dibujadas desde 21 puntos (palma + cápsulas por falange + antebrazo), entrando por abajo-izq. y arriba-der. El gesto ya se lee; la mano es más rígida/estilizada que una mano real y la saturación global sale baja porque el original llena más cuadro |
| 5 Halo | 80-106 | 0.90 · 1.31 | 0.92 · 1.05 · +5.2 | IGUAL (técnica) / CASI (forma) | Patrón prendido/apagado y halo iguales; la silueta es un busto sin la mano levantada |
| — Destello (r2) | 107 | — | — | IGUAL | Plano del campo invertido (cielo salmón, suelo casi blanco) + estallido de luz en el centro del horizonte; HyperFrames lo marca como flash en 4.458 s igual que el original |
| 6 Campo (r2) | 108-191 | 0.80 · 1.40 | 0.79 · 1.19 · +7.2 | CASI | Caminante de espaldas generado (ciclo de paso de 26 cuadros, camisa clara + pantalón oscuro, se aleja y achica), cuerpo entero; patrón prendido/apagado idéntico (84/84 por EDL). Falta textura de tela y algo de grano en el suelo; la figura es más esquemática que una persona filmada |

## Técnicas reutilizables

| Técnica | Dónde | Cómo se usa |
|---|---|---|
| Relleno de textura en máscara, 1 cuadro por estilo, ciclo de 9 | `kit/fx/relleno_fractal.py` → `rf_escena` / POST `relleno_mascara` | `"relleno": {"estilos": [...], "cuadros": 1, "fase": n}` |
| Patrón prendido/apagado (cadena "1101…" o lista) o secuencia explícita de estilos por cuadro (`-` = apagado) | mismo | `"patron": "11110011111"` · `"secuencia": ["C","G","-",...]` · `"avanza": "on"/"siempre"` |
| Máscara MediaPipe con caché en disco: persona, multiclase (pelo/piel/ropa), piel (manos), iris (face_landmarker 468-477), círculo con pupila, umbral, secuencia/video precalculado | `calcula_mascara`, `mascara_cacheada` | `"mascara": {"modo": "piel", "cierra": 9, "mayor": 1, "dilata": 2}` |
| Iris: anillo sin pupila + recorte del párpado + limbo oscuro + brillos devueltos | `pinta` | `"mascara": {"modo":"circulo","pupila":.32,"parpado_y":.395}`, `"relleno": {"limbo": {"k":.5,"px":14}, "brillos": 200}` |
| Envoltura de luz del fondo en el borde de la silueta | `pinta` | `"borde": {"color": "#fcfafd", "k": .45, "px": 8}` |
| Modo reemplazar (plano, medido) o conservar sombreado | `pinta` | `"modo": "reemplazar"` / `"sombreado"` |
| Fondos generados: blanco, halo de contraluz, estrellas con brillo central, llanura azul | `FONDOS`, GFX `rf_halo`, `rf_estrellas`, `rf_campo` | `"fondo": {"tipo": "halo", "cx": .49, "cy": .5, "r": .36}` |
| Sujeto recortado de un material y colocado (x, y, alto, giro, espejo), en negro/original/oculto, con copias | `rf_escena` → `sujeto` | `"sujeto": {"src":..., "recorte":[x0,y0,x1,y1], "render":"negro", "copias":[{...}]}` |
| Párpado que se abre (cerrado N cuadros y luego abre) | `parpado`, GFX `rf_parpado` | `"parpado": {"cuadros": 5, "cerrado": 3, ...}` |
| Destello de 1 cuadro: plano siguiente invertido + estallido radial | `rf_escena` con `fondo.invierte` + `fondo.destello` | `"fondo": {"tipo":"campo","invierte":true,"destello":{"cx":.52,"cy":.66,"r":.1}}` |
| Ojo macro generado con párpado nativo y máscara de iris analítica | `ojo_generado` (fondo `"tipo":"ojo"`) | `"fondo": {"tipo":"ojo","cx":.45,"cy":.53,"r_iris":.105,"aperturas":[0,0,0,.45,1]}` |
| Silueta de mano desde 21 puntos (pose tipo MediaPipe; sirve igual con puntos del hand landmarker) | `mano_mascara(W,H,pl,i,pts)` | `"sujeto": {"proc":"mano","copias":[{"x":.07,"y":.82,"s":.21,"rz":-25}]}` |
| Caminante de espaldas a dos tonos con ciclo de paso | `caminante` | `"sujeto": {"proc":"caminante","s":.37,"s_fin":.32,"periodo":26}` |
