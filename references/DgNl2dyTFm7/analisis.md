# Análisis · reel DgNl2dyTFm7 (solo tipografía)

Original: 133.5 s, 1080×1920, 24 fps. Fondo = película animada con copyright (NO se reutiliza). Se midió cuadro a cuadro el tramo 0–360 (15 s) y por muestreo el resto. Las medidas en px son sobre 1920 de alto; entre paréntesis, fracción del alto (H).

## 1. Estructura del texto

| Tramo | Cuadros | Qué hay |
|---|---|---|
| Gancho | 0–247 (10.3 s) | Alterna **golpes** (una palabra GRANDE sans por vez), un **bloque compuesto** (serif chica + sans grande blanca apiladas) y **frases neón** serif de 2–3 renglones. Todo al centro del cuadro (y ≈ 0.50). 35 palabras → 3.4 palabras/s |
| Resto | 243–fin | **Subtítulo pequeño**: una frase completa (3–5 palabras, 1 renglón) serif amarilla con sombra, sin resplandor, a y ≈ 0.68. Cambia cada 16–36 cuadros (media 27 c = 1.1 s; ≈3.6 palabras/s). Entra 4 cuadros antes de que se vaya la última frase neón |

Regla del gancho: palabras "de trámite" o de énfasis rítmico → golpes sans; la afirmación central → bloque compuesto; lo narrado en primera persona → frase serif neón con acentos.

## 2. Tabla de cuadros del gancho (cuadro en que aparece cada palabra)

| Pieza | Palabras (cuadro) | Sale |
|---|---|---|
| Golpes | THIS (2, dura 14 c) · IS (16, 4 c) | 20 |
| Bloque | the (20) *greatest* (24) / ANIMATED (38) / FILM (50) / of (59) *all* (66) *time* (72) | 87 (queda completo 15 c; bajo él el fondo corta cada 3 c en 66–87) |
| — | 5 cuadros sin texto (87–91) | |
| Golpes | AT (92, 3 c) · LEAST (95, 8 c) | 103 |
| Frase (×1.16) | that’s (103) what (108) / I (110) *thought* (114) | 121 |
| Frase | when (121) I (123) *first* (126) / *watched* (133) *it* (141) at (143) *thirteen* (147) / years (156) old (161) | 175 |
| Golpes | AND (175, 2 c) · IF (177, 4 c) · YOU'VE (181, 3 c) · SEEN (184, 6 c) · IT (190, 10 c) | 200 |
| Frase | then (200) you (203) *totally* (208) / *understand* (220) why (231) | 247 |
| Sub pequeño | frase 1 (243) · 2 (279) · 3 (307) · 4 (323) · 5 (351) | — |

Cortes del fondo en el tramo: 2, 20, 38, 66, 69, 72, 75, 78, 81, 84, 87, 103, 121, 147, 175, 187–199 (alternancia cada 2 c), 200, 220, 248, 314, 336, 358. Cada pieza nueva arranca en un corte (20, 38, 103, 121, 175, 200) y las palabras siguientes caen dentro del plano; el bloque **no se mueve** mientras el fondo corta.

## 3. Entrada, salida y movimiento

- Entrada de cada palabra: **corte seco** (0 cuadros de fundido, sin escala, sin parpadeo; el conteo de pixeles del texto es estable desde el primer cuadro).
- La frase se maqueta completa desde el inicio: cada palabra aparece **en su posición final**; cada renglón está centrado con su ancho final (por eso el primer renglón no se recorre al llegar el segundo).
- Salida: corte seco. Un golpe sustituye al anterior en el mismo cuadro.
- Sin oscurecimiento global del fondo (lejos del texto el fondo mide igual antes y después). Solo hay una sombra local.

## 4. Medidas

| Elemento | Tipografía original (aprox.) | Sustituto OFL | Altura | Posición | Color |
|---|---|---|---|---|---|
| Golpe | sans geométrica condensada extra-negra, mayúsculas (tipo Futura Condensed ExtraBold) | Barlow Condensed ExtraBold, tracking +0.022 em | mayúscula 131 px (0.068 H) | centro x 0.50, y 0.4995 | `#fcff1e` |
| Bloque · palabra grande | misma familia algo más ancha, blanca | Barlow Semi Condensed ExtraBold | mayúscula 117 px (0.061 H) | — | `#fefefe` |
| Bloque · serif chica y frase neón | serif de contraste medio; acento en **negrita cursiva** | Fraunces (opsz 88, wght 400) + Fraunces Italic (opsz 100, wght 850) | ascendente (h) 56 px (0.0292 H), altura x 37 px; ×1.16 en la frase corta | frase: centro y 0.4955 | `#f4fd34` |
| Sub pequeño | serif seminegra estrecha | Fraunces (opsz 144, wght 560), tracking −0.03 em | mayúscula 35 px (0.018 H) | línea base y 0.690 (centro 0.681) | `#eff43e` |

Interlineado (base de una línea → tope de la siguiente): serif→serif 15 px (paso de línea 72 px = 0.0375 H; 83 px en la frase ×1.16); serif→GRANDE 25 px; GRANDE→GRANDE 23 px (paso 141 px); GRANDE→serif 17 px. Bloque completo: 754–1165 px (0.39–0.61 H), ancho máximo 724 px (0.67 del ancho). Renglones de la frase: 2–4 palabras, ancho máximo 659 px (0.61 del ancho).

Acentos: 1–2 palabras por renglón en negrita cursiva (la palabra con carga: *greatest*, *all time*, *thought*, *first*, *watched it*, *thirteen*, *totally*, *understand*). Artículos y preposiciones quedan en regular.

## 5. Resplandor (neón)

Medido restando el cuadro anterior y el posterior a la aparición de una palabra dentro del mismo plano ("what" en 107→108 sobre fondo oscuro; "LEAST" en 94→95 sobre fondo claro; "FILM" 49→50).

- No es aditivo: es **mezcla normal** hacia amarillo (el canal azul del fondo BAJA junto al texto).
- Alfa del resplandor según la distancia d al borde de la letra: ≈ **0.42 · e^(−d/14 px)** en la serif (0.32 a 4 px, 0.25 a 8 px, 0.16 a 12 px, 0.11 a 18 px, 0.075 a 26 px, 0.05 a 35 px, 0.02 a 47 px, 0 a 65 px). En el golpe llega más lejos (L ≈ 21 px) y algo más tenue cerca (a0 ≈ 0.32). En las palabras blancas el resplandor es blanco apenas verdoso y más corto (L ≈ 12 px, nulo a 35 px).
- Debajo hay una **sombra negra suave**: sobre fondo claro los canales rojo y verde bajan 10–13 % entre 6 y 22 px (golpe); en la serif ≈ 18 % pegada a la letra.
- Sub pequeño: sin resplandor; sombra negra apretada (alfa ≈ 0.6 a 3–6 px, 0.2 a 6–10 px, nada a 15 px).
- Núcleo de la letra plano, sin degradado ni contorno.

## 6. Paridad (reconstrucción de 15 s, `examples/cinematographic_text`)

| Técnica | Estado | Nota |
|---|---|---|
| Tiempos por palabra (41 eventos de texto) | IGUAL | 41/41 en el mismo cuadro |
| Entrada/salida por corte, palabra en posición final | IGUAL | |
| Golpe (tamaño, posición, color) | IGUAL | alto 133 vs 135 px; anchos ±4 % |
| Bloque compuesto (apilado, interlineado, blanco + amarillo) | IGUAL | líneas a ±2 px; anchos −1 a +6 % |
| Frase neón serif con acentos | CASI | Fraunces es más ancha en regular y con más contraste que la original (anchos −5 a +4 %) |
| Resplandor amarillo (perfil) | IGUAL | fondo oscuro: +57/+44/+31/+22/+14 vs +65/+50/+33/+23/+16 (canal verde a 4/8/12/18/26 px) |
| Resplandor del golpe sobre fondo claro | CASI | la sombra del original es más ancha; la mía más pegada |
| Sub pequeño con sombra | CASI | la serif original es más estrecha; se compensó con tracking −0.03 |
| Fondo | No aplica | sustituido a propósito por material PD + luces generadas |

HyperFrames 0.10.36 (ref 0–15 s vs reconstrucción): energy r = 0.562, lag 0 s, mean_ratio 1.12, peak_ratio 1.75. Look: contraste ×1.01, luma ×1.10, saturación ×1.43, calidez −7 (el fondo es otro material; solo se buscó el mismo contraste para leer el neón). Cortes del fondo: los mismos cuadros por construcción.
