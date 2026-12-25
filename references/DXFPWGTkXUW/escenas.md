# DXFPWGTkXUW — fichas por técnica

Cada ficha: qué es, medidas, y cómo se hace con `kit/fx/jw_diario_escritura.py`.

## 1. Palabra roja por golpe — `jw_palabra`
Una sola palabra en MAYÚSCULAS, negrita, alto de mayúscula 0.0344 H, centrada, #f3380b con halo. Cambia en el corte.
```json
{"type": "jw_palabra", "color": "#f3380b", "palabras": [[0, "DUDAS"]]}
```
Dentro de un plano: `"palabras": [[2, "NO"], [14, "SE"], [20, "FINGE."], [41, ""]]`. Como gráfico global (raíz del EDL) cruza cortes.

## 2. Subtítulo blanco que se acumula — `jw_palabra` con `"modo": "acumula"`
La frase crece hacia la derecha con el borde izquierdo fijo (ya centrada para la frase completa). Blanco, cap 0.024–0.027, y 0.666.
```json
{"type": "jw_palabra", "modo": "acumula", "color": "#ffffff", "cap": 0.024, "y": 0.666, "halo": 0.2,
 "palabras": [[0, "LO"], [10, "ESCRIBO"], [18, "CADA"], [25, "DÍA"]]}
```

## 3. Columna vertical — `jw_columna`
7 palabras, una por renglón, paso 0.1385 H desde y 0.084; entran de arriba abajo en +33, +39, +45, +52, +62, +73, +79.
```json
{"type": "jw_columna", "palabras": ["ES","LA","FORMA","MÁS","CLARA","DE","PENSAR"], "entradas": [33,39,45,52,62,73,79]}
```
Va sobre un plano largo (100 f) y oscuro abajo: el sujeto queda detrás de los renglones centrales.

## 4. Letra manuscrita que se escribe sola — `jw_manuscrita`
Cómo funciona: el texto se dibuja con una tipografía manuscrita libre, se adelgaza a su esqueleto, el esqueleto se ordena como
lo recorrería una pluma (componentes de izquierda a derecha, cada uno desde su extremo izquierdo) y cada píxel de la letra
hereda la **fracción de longitud de arco** del punto de esqueleto más cercano. Revelar hasta `p` es un umbral sobre ese mapa.
Antes de cada palabra hay 2–4 cuadros de garabato. Todo a doses.
```json
{"type": "jw_manuscrita", "texto": "este es mi diario", "fuente": "mano", "alto": 0.054, "grosor": 1, "x": 0.5, "y": 0.338,
 "start": 29, "dur": 49, "vel": 22, "garabato": 2, "fade_out": 6}
```
Variantes: `"modo": "reemplaza"` (rótulo que cambia de palabra), `"subraya": true`, `"tachar": 5` (se deshace en garabatos).
Fuentes: `mano` (La Belle Aurore), `rapida` (Reenie Beanie), `firma` (Mrs Saint Delafield) o la ruta a un .ttf.

## 5. Firma con variantes — `jw_firma` sobre `jw_negro`
Guion por defecto (cuadros): garabato 4 · fina 15 · gruesa 2 · gruesa_roja 2 · tenue 2 · gruesa 2 · media 2 · gruesa 2 · gigante 2 · fina 22.
Cada variante tiembla 1–2 px a doses. Las gruesas llevan textura de brocha; `gruesa_roja` y `gigante` añaden un trazo rojo.
```json
{"scene": "jw_negro", "dur": 76, "gfx": [{"type": "jw_firma", "texto": "Constancia", "alto": 0.105, "y": 0.47, "dur": 55}]}
```

## 6. Garabatos finos y chispas — `jw_garabatos`, `jw_chispas`
`jw_garabatos`: n dibujos de línea fina por región, nuevos cada 2 cuadros; `"gordo": true` hace los zigzags gruesos del gancho.
`jw_chispas`: estallido radial que se apaga en 10–12 cuadros (cierre).

## 7. Cuaderno sobre rojo — `jw_cuaderno`
Generado: fondo rojo con luz baja, cuaderno abierto con renglones manuscritos, sombra, listón. Empuje 1→1.10 y destello de 2 f.

## 8. Macro de hoja manuscrita y látigo — `jw_hojas`
Hoja generada (papel + tinta + cuadrícula punteada). `latigo: [px0, px1]` + `latigo_ang` da el barrido; `foco` el foco corto;
`texto: [...]` pone renglones propios (la palabra clave grande). Secuencia medida: 9 f látigo vertical que decae → 4 f quieta →
2 f látigo horizontal → 19 f con la palabra clave.

## 9. Tinta residual — `jw_residuo`
En el plano siguiente a una hoja: `{"type": "jw_residuo", "hoja": {parámetros del plano jw_hojas}, "frames": 12}`.

## 10. Etalonaje monocromo y halación — looks + `jw_halacion`
Looks como LUT de luminancia (en `build_edl.py`): `ROJO`, `ROJO_OSC`, `AMBAR`, y dos naturales (`FRIO`, `CALIDO`) para alternar.
`{"type": "jw_halacion", "fuerza": 0.3, "pre": true}` sangra las altas luces en rojo-naranja antes de dibujar el texto.

## 11. Viñeta elíptica — `jw_vineta`
`{"type": "jw_vineta", "pre": true, "y": 0.642, "rx": 0.36, "ry": 0.173}`; el rótulo manuscrito va encima, en y 0.41.

## 12. Número digital — `jw_velocimetro`
Cifra enorme (0.21 H) que sube 1 por cuadro con fantasma del valor anterior, rótulo encima, giro −4°.

## 13. Barrido de barras y falla de color — `jw_barras`, `jw_falla`
`jw_barras`: barras verticales desenfocadas que corren `vel` px por cuadro (látigo largo de 22 f).
`jw_falla`: lista de modos por cuadro: `estirado`, `falso`, `banda`, `rojo`.

## 11. Trazo de pluma sobre la toma — `jw_trazo`
En el reel, una línea blanca rodea a la persona y recorre el borde del objeto en unos 3 cuadros. Aquí es una línea con presión (engorda y
adelgaza) que se traza en `frames` cuadros, tiembla cada 2 y puede recogerse por donde empezó (`borra`).
```json
{"type": "jw_trazo", "tipo": "circulo", "x": 0.5, "y": 0.5, "w": 0.8, "h": 0.16, "start": 3, "frames": 12, "giro": -6}
{"type": "jw_trazo", "tipo": "puntos", "puntos": [[0.47, 0.02], [0.41, 0.14]], "frames": 13, "dur": 22, "borra": 7}
```
Los puntos de un contorno se miden en fracción de la **toma** y `sobre(plano, puntos)` (en `build_edl.py`) los pasa al encuadre de cada formato.

## 12. Noche bajo la lámpara — escena `jw_bajo_lampara`
El reel filma con luz roja de verdad. Si tu toma es de día, esta escena deja una poza de luz elíptica sobre la mano y hunde lo demás en
negro **antes** del etalonaje: la caída pasa por el rojo quemado y no por gris.
```json
{"scene": "jw_bajo_lampara", "src": "src/mano.mp4", "in": 0.6, "dur": 46, "encuadre": {"s": [1, 1.08]}, "poza": [0.52, 0.64, 0.85, 0.4], "look": {"stops": [[0, "#020000"], [1, "#ffd9a8"]]}}
```

## 13. Destello a dos tintas — POST `jw_tinta`
Dos cuadros de negativo sobre papel rojo mientras la firma cambia de mano. `papel`, `tinta`.
