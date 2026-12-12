# Fichas por técnica — DbDyLzSRqMI → plugin `kit/fx/cc_cabeza_cortes.py`

Tiempos del original en segundos; cuadros a 24 fps. Todas las entradas son **corte seco**.

| # | Técnica (tiempo en el original) | Medidas clave | Cómo se hace (EDL) |
|---|---|---|---|
| 1 | Cabeza parlante (23.375, 26.5, 28.4, 44.8 s) | plano medio, fondo bokeh cálido, subtítulo y 0.718 | `{"scene":"cc_cabeza","src":..,"in":..,"s":1.0,"blur":.010}`; color natural con `"color":"natural"` |
| 2 | Empuje seco (23.375 s, 2–3 cuadros) | ×1.15–1.2, sin animación | plano `cc_cabeza` corto con `"s":1.18` seguido del mismo plano a `s:1.0` |
| 3 | Texto detrás de la persona (2.3 s) | palabra lateral tapada por mano/hombro | item de `cc_texto` con `"detras": true` (usa la máscara del plano `cc_cabeza`) |
| 4 | Número relleno de pintura sobre negativo (16.4 s) | número 0.45 H a todo el ancho, aparece a los 6 cuadros; fondo #0f1734 | `{"scene":"cc_negativo_numero","img":..,"numero":"1956","at":6,"size":.56,"planeta":..}` |
| 5 | Grabado en tira sobre papel + flecha (17.7 s) | tira x 0.29–0.59; flecha a los 7 cuadros, #f00002, grosor 0.0065 H | `cc_papel` con `capas:[{img,crop,box:[.44,.5,.37,null],sombra:0}]` + GFX `cc_flecha` |
| 6 | Primer plano de grabado + texto oscuro apilado + palabra roja (18.33 s) | líneas a 0, 8, 12, 22 cuadros; x 0.60; y 0.37→0.655 | `cc_papel` con `mezcla:"multiplicar"` + `cc_texto` (`color:#141414`, `anchor:"l"`, rojo #dc2d21) |
| 7 | Reencuadres secos cada 4 cuadros (19.58 s) | detalle → medio → completo | capa con `pasos:[[4,box],[8,box]]` |
| 8 | Apoyo a pantalla completa con empuje lento | ≤ 3 %/s | plano normal `{"src":..,"cam":{"s":[1.0,1.02]},"look":"none"}` |
| 9 | Palabra + número grande (25.5 s) | «En» 0.084 H + «70» 0.19 H a los 11 cuadros | dos items de `cc_texto` |
| 10 | Etiqueta lateral pequeña (26.5 s) | x 0.19, y 0.645/0.68, 0.053 H | items de `cc_texto` con `size:.053` |
| 11 | Libros que vuelan (27.0–29.5 s) | sprite 0.07 H; montón 1/3 cuadros; chorro 1/cuadro subiendo 0.018 H/cuadro | GFX `cc_libros` `modo:"monton"` y `modo:"chorro"` |
| 12 | Número vertical (28.4 s) | girado 90°, x 0.955, 0.135 H | item `cc_texto` con `rot:90` |
| 13 | Mapa rasgado con pines (29.8 s) | mapa 0.5 W con sombra; 14 pines en 10 cuadros | `cc_papel` capa `borde:"rasgado"` + `pines:[{x,y,at}]` |
| 14 | Pila de páginas (31.5 s) | 1 página cada 4 cuadros, solapadas, sombra .4 | `cc_papel` con varias capas y `at` escalonado |
| 15 | Artículo web con flecha (40.96 s) | deriva lenta 1.12→1.15, bordes desenfocados | `{"scene":"cc_articulo","img":..,"dof":.8}` + `cc_flecha` + texto oscuro 0.09 H |
| 16 | Retrato grabado con columna de palabras (41.7 s) | x 0.14, 0.075 H, 5 líneas en 23 cuadros | `cc_papel` capa a pantalla completa + `cc_texto` |
| 17 | Resaltado progresivo (42.8 s) | azul #13589d, letra blanca, avanza en ~41 cuadros | `cc_articulo` `modo:"resaltado"`, `frase`, `hl_at`, `hl_fin` |
| 18 | Celular que sale por la derecha (44.83 s) | sale en 8–9 cuadros, inclinado −14° | GFX `cc_telefono` `x:[.72,1.3]`, `frames:9`, `video` |
| 19 | Remate en cursiva caligráfica (46.8 s) | Great Vibes 0.17 H, y 0.52 | items `kind:"script"` |
| 20 | Chat de los 2000 con texto que se escribe (53.9 s) | 0.6 letras/cuadro; titular oscuro 0.09 H | `{"scene":"cc_chat","escribe":"..","cps":.6}` |
| 21 | Mano de alambre girada sobre negro (72.9 s) | giro 28° | `{"scene":"cc_alambre","rz":28}` |
| 22 | Pintura girada con esquinas negras (74.0 s) | rz −8°, s 0.99 | plano normal `cam:{"s":[.99,.99],"rz":[-8,-8]}` (s < 1 ⇒ borde negro) |

Paleta: blanco #ffffff, casi negro #141414, rojo #dc2d21, flecha #f00002, resaltado #13589d, papel #d7d4dc, negativo #0f1734.
