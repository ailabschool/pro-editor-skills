# Análisis · reel DfFjNVpIR1A («character edit» con texto detrás del personaje)

Fuente: Instagram DfFjNVpIR1A · 10.985 s · 1888×1080 (1.748:1, sin letterbox) · contenedor a 60 fps, material a 24 fps (cadencia 2‑3) · 658 cuadros.
Solo se midió lo visual. El personaje, la serie, los textos y la marca del original NO se reutilizan.

## 1. Estructura (cuadros a 60 fps)

| Cuadros | Segundos | Qué hay |
|---|---|---|
| 0–34 | 0.00–0.58 | Plano solo (personaje de espaldas), marca de agua pequeña abajo al centro |
| 35–77 | 0.58–1.30 | Frase 1, didona condensada, sin subtítulo |
| 78–233 | 1.30–3.90 | Frase 2, didona + subtítulo caligráfico (entra en 131 = +53 cuadros) |
| 234–316 | 3.90–5.28 | Frase 3, sans negrita extendida + subtítulo sans fino en mayúsculas (entra en 272 = +38) |
| 317–379 | 5.28–6.33 | Hueco SIN texto (63 cuadros = 1.05 s) |
| 380–534 | 6.33–8.92 | Frase 4, didona + subtítulo caligráfico (entra en 417 = +37) |
| 535–536 | 8.92–8.95 | 2 cuadros del plano sin texto |
| 537–657 | 8.95–10.97 | Negro + palabra de marca pequeña que se escribe letra por letra |

Es UN solo plano continuo (el personaje gira y habla); no hay cortes de imagen hasta el negro final. HyperFrames marca «cortes» en
1.3, 3.9, 5.28, 6.33 y 8.95 s: son los cambios de frase, no cortes de cámara.

## 2. Parpadeo de entrada (lo que hace el estilo)

Cada frase entra con 5–6 cuadros de parpadeo, golpe blanco, color, vuelta a blanco y color fijo. Sale por corte seco (0 cuadros).

| Frase | Secuencia medida (cuadros a 60 fps) |
|---|---|
| 1 (35) | fantasma desenfocado α≈.30 · blanco casi nítido · fantasma α≈.25 · fantasma α≈.30 · gris α≈.55 · BLANCO 1 · **ROJO 5** · **BLANCO 6** · rojo fijo |
| 2 (78), releva a la 1 | blanco muy desenfocado α≈.85 · se apaga α .35 → .20 → .10 → .08 (4 cuadros) · gris α≈.75 · BLANCO 1 · **ROJO 7** · **BLANCO 6** · rojo fijo |
| 3 (234), sans | apagado 1 · blanco desenfocado 1 · apagado 1 · blanco desenfocado 1 · gris α≈.78 · BLANCO 1 · **ROJO 5** · **BLANCO 7** · rojo fijo |
| 4 (380), tras el hueco | gris α≈.60 · gris α≈.78 · apagado · fantasma α≈.30 · gris α≈.55 · BLANCO 1 · **ROJO 7** · **BLANCO 5** · rojo fijo |

Regla: fantasmas 4–6 cuadros → blanco 1 → color 5–7 → blanco 5–7 → color hasta el final. El desenfoque del fantasma es gaussiano,
σ ≈ 0.8–1.2 % del alto del cuadro. El blanco y el rojo llegan PUROS (#ffffff y #ff0000; medido 254–255): el texto va encima del
etalonaje, sin grano, sin sombra, sin brillo, sin textura.

Subtítulos: entran 37–53 cuadros (0.6–0.9 s) después de su frase, con su propio parpadeo:
fantasma desenfocado 1 · nada 2 · fantasma 2 · nítido 2 · nada 4 · fijo (frase 2); fantasma 4 · nítido 3 · nada 3 · fijo (frase 3);
aparición gradual en 6 cuadros (frase 4). Salen por corte junto con la frase.

## 3. Tipografía, tamaño y posición (fracción del cuadro)

| Elemento | Caja x0,y0–x1,y1 | Notas |
|---|---|---|
| Frase 1 (10 caracteres) | .103,.069 – .872,.584 | Didona ultracondensada en mayúsculas; altura de mayúscula 51.5 % del alto |
| Frase 2 (12) | .092,.092 – .916,.580 | 48.8 % del alto |
| Frase 4 (12) | .055,.078 – .904,.599 | 52.1 % del alto |
| Frase 3 sans (7) | .044,.190 – .933,.494 | Sans negrita extendida; altura 30.4 % del alto |
| Subtítulo caligráfico | x .061–.066 → ~.62; y .558–.694 | Copperplate blanca; línea base ≈ 5–6 % bajo el pie de la frase; pisa el pie de la frase |
| Subtítulo sans | .056,.519 – .387,.582 | Sans fina en mayúsculas, altura 6 % del alto, 2.5 % bajo la frase |
| Marca de agua | centro x .5, y ≈ .90 | Mayúsculas diminutas (≈1.1 % del alto) con tracking muy abierto, blanca |
| Palabra final | x .389–.61, y .466–.518 | Sans negrita blanca, ≈4.5 % del alto, centrada; se escribe en ≈23 cuadros (3 letras en los primeros 3) |

- La frase ocupa 77–89 % del ancho, pegada al borde superior (margen 7–9 %). Proporción del bloque didona ≈ 2.6–3.4 : 1 (ancho : alto):
  letras 2.5 veces más altas que anchas.
- TODO el texto (frase y subtítulo) queda DETRÁS de la persona: cabeza y hombros lo tapan (la persona cubre 1–2 letras; la última
  palabra del subtítulo se pierde tras el saco). Borde del recorte suave, ≈2–4 px.
- Color: rojo #ff0000 puro; estado de entrada blanco #ffffff.
- Sustitutos libres (OFL): Bodoni Moda (peso 700, óptico 18) comprimida a la caja + filetes engrosados 0.22 % del ancho;
  Inter Bold (sans); Inter 350 (subtítulo sans); Great Vibes (caligráfica); Montserrat ExtraBold (palabra final).

## 4. Imagen

- Etalonaje muy oscuro: luma p25 17 · mediana 20–23 · p75 38–45 · p99 133–160 (de 255). Media BGR ≈ (26, 24, 32): sombras hacia
  rojo‑magenta, piel desaturada. HyperFrames: luma 27.6, contraste 23.8, saturación 0.55, calidez 23.7.
- Cámara: no hay empuje añadido en edición (escala 1.0000 entre cuadros 41→77, 100→233, 252→316 y 400→534). El único movimiento es
  el del propio plano (paneo de 318→379 durante el hueco). Sin sacudida, sin zoom, sin letterbox, sin grano añadido.
- Negro final: negro puro (media 1–2).

## 5. Paridad (reconstrucción `examples/texto_detras`, 658 cuadros a 60 fps)

HyperFrames: energy r = 0.967 · lag 0 s · peak_ratio 0.99 · mean_ratio 0.85. Look: luma 0.92 · contraste 1.11 · saturación 0.94 ·
bw_share 0 · same_look true (calidez +7.3). Cambios de frase en 1.3 / 3.9 / 5.28 / 6.33 / 8.95 s en ambos.

| Técnica | Estado | Nota |
|---|---|---|
| Texto detrás de la persona (máscara por cuadro) | IGUAL | MediaPipe selfie multiclase, borde suave |
| Tiempos de cada frase y del hueco | IGUAL | mismos cuadros |
| Parpadeo fantasma → blanco → rojo → blanco → rojo | IGUAL | 4 secuencias medidas |
| Rojo y blanco puros sobre el etalonaje | IGUAL | #ff0000 / #ffffff |
| Caja, tamaño y posición de las frases | IGUAL | mismas cajas |
| Sans negrita extendida + subtítulo sans | IGUAL | Inter Bold ajustada a la caja |
| Didona ultracondensada | CASI | Bodoni Moda comprimida: los remates y la «N»/«A» no son los de la fuente comercial del original |
| Subtítulo caligráfico con parpadeo | CASI | Great Vibes es más fina y con menos lazos que la copperplate original |
| Etalonaje oscuro cálido | CASI | material de archivo en blanco y negro teñido; el original es color (uniformes, bandera) |
| Marca de agua y palabra final que se escribe | CASI | la última letra del original entra con un fundido de 1–2 cuadros; aquí entra por corte |
| Composición del plano | CASI | el conferencista de archivo está más cerca (cabeza más grande) y casi no gira; tapa 3–4 letras en lugar de 1–2 |
| Paneo del plano durante el hueco | FALTA | es movimiento del material original, no de edición; el clip de archivo es de cámara fija |
