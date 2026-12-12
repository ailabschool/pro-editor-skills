# Grupo d_pantalla_virtual: 16.125 a 30.000 s (cuadros 387 a 719, 333 f)

Plugin: `kit/fx/d_pantalla_virtual.py` · EDL: `examples/paridad/d_pantalla_virtual/build_edl.py` → `edl.json` ·
Render: `/home/claude/work/paridad/d_pantalla_virtual/d_pantalla_virtual.mp4` · Comparaciones: `cmp_*.jpg` en la misma carpeta.
Duraciones por plano iguales al original: 18, 14, 12, 25, 86 (pantalla virtual, 7 fases internas), 1, 25, 12, 13, 10, 13, 9, 7, 9, 5, 17, 16, 26, 15 = 333 f.
Material: clips de dominio público de /home/claude/demo/src (sin marcas; nada nuevo bajado). Página web, marca, tablero de ajedrez y HUD generados por código.

## Números de paridad (HyperFrames 0.10.36, tramo completo)
| medida | original | mía | lectura |
|---|---|---|---|
| look: luma | 62.7 | 54.6 (0.87x) | algo más oscura |
| look: contraste | 42.8 | 29.6 (0.69x) | **falta contraste** (material de archivo 640x480 en B/N, plano) |
| look: saturación | 0.518 | 0.432 (0.83x) | menos saturada (fuentes B/N con mapa de degradado) |
| look: calidez | -9.9 | -4.7 | más cálida que la referencia |
| energía: correlación r | | 0.946, lag 0 s | el movimiento ocurre en los mismos cuadros |
| energía: mean_ratio | | 0.86 | se mueve casi lo mismo (rango "igual" 0.8 a 1.25) |
| cortes detectados | 16.875, 17.458, 17.958, 19.0… 26.708, 28.292, 29.375 | 0.708, 1.333, 1.833, 2.875 (flash)… 10.583, 12.167 (flash), 13.25 | cortes en el mismo cuadro (local + 16.125); los internos suaves de la pantalla virtual no siempre se detectan, igual que en el original |

## Escenas

### 1. Destello blanco + negativo (16.125, f 0-1 local; también 28.292, f 292-293)
Qué se ve: 1 cuadro blanco #FDFDFD y 1 cuadro negativo del plano entrante con el subtítulo invertido (texto negro); la primera palabra de la frase ("Cuando", "Mientras") cae en el negativo.
Técnica: acento del motor `"accent": ["white", "invert"]` en el plano entrante. Paridad: **IGUAL** (el negativo del motor es "levantado" 0.85x+40, como midió el tramo 3).

### 2. Telón con marca + estallido de pintura (16.125-17.458, planos de 18 y 14 f)
Qué se ve: cielo teal con rótulo gigante de marca recortado arriba; corte a multitud con el rótulo completo arriba; nube orgánica rosa-crema que entra por los bordes 1 f antes del corte y se va en 3 f.
Técnica: GFX `marca_fondo` + POST `pintura` (`{"type":"pintura","start":17,"phase":0}` en el saliente y `{"start":0,"phase":1}` en el entrante). Ruido multi-octava, alcance por bordes según fase, mezcla screen 72 %, tinte rojo del sujeto en fase 0.
Medidas: rosa #c86a8a, crema #e8d8c0, fases 0/1/2/3 = ambos bordes / tercio izq. + esquina inf. der. / borde izq. / limpio.
Paridad: **CASI**. Falta el podio blanco y el orador (no hay material equivalente sin personas reconocibles); la pintura es más "moteada" que la placa real de tinta.

### 3. Tarjeta crema con marca que se decodifica + máscara de glifo (17.458-17.958, 12 f, y 2 f del plano siguiente)
Qué se ve: "AI LAB\SCHOOL" en tinta azul marino sobre crema con viñeta ovalada; f0-f2 glifos al azar y fantasmas horizontales; f3 palabra entera; empuje; golpe a 0.656x en f6; la barra se vuelve paralelogramo de 15° (f9) y se estira x1.31 (f11); en el plano siguiente ese paralelogramo es la máscara que revela la entrevista en 2 cuadros. El subtítulo sube a y 0.41.
Técnica: SHOT `tarjeta_marca` (`{"scene":"tarjeta_marca","dur":12,"text":"AI LAB\\SCHOOL"}`) + TRANS `glifo_mascara` (`"tin":{"type":"glifo_mascara","frames":2,"cx":.62,"cy":.49}`) + `"y": .41` en la primera palabra de la frase.
Medidas: anchos por cuadro 0.60, 0.61, 0.62, 0.63, 0.66, 0.68, 0.446…0.46 W; fantasmas a -30/-15 px alfa .3/.5; franja cian #5fafc1 / azul #105281 7 px a la izquierda; fondo #b3afa5, esquinas al 70 %; máscara 25-69 % H y ~80 % W en f0, ~90 % en f1, suavizado 14 px + desenfoque vertical 40 px.
Paridad: **IGUAL** en composición, tamaños y tiempos (ver `cmp_1_3_flash_pintura_marca.jpg`); solo cambia el contenido.

### 4. Entrevista cálida (17.958-19.000, 25 f)
Técnica: recorte del clip de oficina (cam s 2.6) con look cálido `#0b1624 / #845f44 / #d8c8b0`, `dof` en x y POST `ovalo`. Paridad: **CASI** (fuente 640x480 de archivo: menos resolución y sin bokeh real).

### 5. Cámara virtual sobre una página web en 3D + HUD 16mm (19.000-22.583, 86 f)
Qué se ve: página falsa (reproductor + barra "0:00 / 14:40" + título "Así se hizo AI LAB" + botón + columna de 5 miniaturas desenfocadas) en un plano en negro; empujes medidos; cortes internos del contenido (entrevista, dos páginas escaneadas teñidas teal, gráfica de dispersión, portada, página con nombre) mientras la cámara sigue; látigo de 4 f con guiñada a -20° y desenfoque direccional; tarjeta girada -17° con las dos líneas de frustum que van al ícono de cámara con la etiqueta "16mm".
Técnica: SHOT `pantalla_virtual` (`{"scene":"pantalla_virtual","dur":86,"accent":["invert"]}`). Proyección en perspectiva real (focal 1.6 W) de la textura 1600x1000; curva por fase en `_phase_curve()`; `zoom_blur` proporcional al factor por cuadro; `tilt_dof` en x cuando hay guiñada; sobreexposición de 1 f al entrar la página 2; HUD calculado con la homografía (líneas desde las esquinas derechas del reproductor).
Medidas (factores por cuadro): A 1.089, 1.063, 1.043, 1.021, 1.020, 1.015, 1.008, 1.006, 1.0015 + deriva 1.001→1.009; B 1.012…1.084 (pico)…1.02; C 1.015→1.000; D 0.998→0.947, 0.94; látigo 0.93-0.97 con desenfoque 45/70/55/35 px y luma x0.8/0.6/0.55/0.7; E 0.978→1.0, 2 f quieta, 1.002→1.034; F 1.043, 1.066, 1.091, 1.116. Ancho del reproductor al entrar 0.36 W.
Paridad: **CASI** (ver `cmp_4_pantalla_virtual.jpg`, `cmp_4b_pantalla_virtual_hud.jpg`). Coinciden curva, cortes internos, grade teal, DOF y HUD. Falta: en las fases B-D el original encuadra un poco más a la izquierda; en E la tarjeta del original es más alta (más guiñada aparente) y el ícono de cámara es más grande y detallado.

### 6. Negro 1 f + ventana 4:3 por losetas (22.583-23.667, 1 + 25 f)
Técnica: `{"src":"black","color":"#09060a","dur":1,"clean":true}` + SHOT `ventana_losetas` (ventana 1212x909, losetas 303 px, nº visible por cuadro 1,2,3,4,5,6,7,8,9,11,12, desplazamiento medido WIN_DX/WIN_DY desde (-182,-80), retícula blanca 1 px al 45 %). "4:3" del subtítulo cae al completarse la fila 1.
Paridad: **IGUAL** (ver `cmp_5_7_ventana43_ajedrez_keynote.jpg`), solo cambia el contenido.

### 7. Bloque 4:3 a altura completa (23.667-26.708, 7 planos 12/13/10/13/9/7/9)
Técnica: `window {ar:1.35, h:1, feather:22}` del motor + POST `deslizar` en el primero (pasos -46,-33,-26,-21,-12,-12,-17,-2 px, primer cuadro fantasma) + GFX `rotulo_43` (nombre en serif itálica + cargo en versalitas). Looks cálidos por plano con los hex medidos.
Paridad: **CASI** (material de archivo en lugar de entrevistas modernas; el rótulo sale azul en vez de dorado porque se dibuja en RGB sobre BGR; corregible).

### 8. Ajedrez con HUD (26.708-28.292, 5/17/16 f)
Técnica: SHOT `ajedrez` modos `peones`, `macro`, `rey` (tablero en perspectiva amarillo/azul, piezas en silueta, bokeh, rey en contraluz con empuje 1.0015/f) + GFX `hud_ajedrez` (arcos punteados con flecha, etiquetas mono "x: y:" con cuadrito, línea de barrido en y 0.61-0.63, se redibuja cada 3 f).
Paridad: **CASI** (ver `cmp_6_ajedrez.jpg`): composición y HUD correctos; las piezas son siluetas planas y falta el bloom/halo azul y el desenfoque fuerte del primer término.

### 9. Escenario con nombre en pantalla + presentador en negro (28.292-30.000, 26 + 15 f)
Técnica: destello + negativo, clip de multitud con look `#01040a/#0d1c28/#b5ada6` + GFX `nombre_pantalla` (separación RGB ±6 px y brillo azul-violeta); presentador = recorte de archivo con POST `ovalo` muy cerrado.
Paridad: **CASI** (falta el escenario con pantalla LED real; solo cambia el contenido y la fuente es de menor calidad).

## Técnicas reutilizables (para skills)
| nombre corto | para qué sirve | tipo | función |
|---|---|---|---|
| pintura-sobre-corte | estallido de tinta orgánica a caballo de un corte (1+3 f) | POST | `post_pintura` |
| marca-decodificada | logotipo que se arma con glifos al azar, fantasmas, empuje y golpe a 0.656x | SHOT | `shot_tarjeta_marca` |
| glifo-mascara | un glifo de la marca se vuelve paralelogramo y revela el plano siguiente en 2 f | TRANS | `tr_glifo_mascara` |
| pantalla-virtual | cámara virtual sobre una interfaz web falsa en un plano 3D con cortes internos, látigo y DOF | SHOT | `shot_pantalla_virtual` (+ `_page`, `_phase_curve`) |
| hud-frustum | líneas de frustum + ícono de cámara + "16mm" pegados a la tarjeta 3D | dentro de SHOT | `shot_pantalla_virtual`, `cam_icon` |
| ventana-losetas-43 | cambio de formato: ventana 4:3 que se llena por losetas en orden de lectura y se desliza | SHOT | `shot_ventana_losetas` |
| deslizar-medido | entrada lateral con pasos medidos y primer cuadro fantasma | POST | `post_deslizar` |
| ajedrez-generado | tablero y piezas por código (peones, macro con bokeh, rey en silueta) | SHOT | `shot_ajedrez` |
| hud-datos | arcos punteados con flechas, coordenadas mono, línea de barrido cian | GFX | `gfx_hud_ajedrez` |
| telon-marca | rótulo gigante de marca recortado arriba | GFX | `gfx_marca_fondo` |
| nombre-rgb | nombre en pantalla con separación RGB y brillo | GFX | `gfx_nombre_pantalla` |
| rotulo-documental | nombre en serif itálica + cargo en versalitas | GFX | `gfx_rotulo_43` |
| ovalo | viñeta ovalada fuerte para entrevistas | POST | `post_ovalo` |
