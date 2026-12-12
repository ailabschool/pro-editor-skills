# Análisis — Instagram Dfph8HIJt_d (y DXB-_QLCAEs, mismo creador)

Video musical / ensayo experimental horizontal. 1916×1078, 30 fps. Dfph8HIJt_d dura 25.6 s (766 cuadros); DXB-_QLCAEs dura 13.9 s (416 cuadros).
Solo se analizó lo visual. Reconstrucción: `examples/siluetas_tipo/` con el plugin `kit/fx/sx_siluetas_tipo.py`.

## Ritmo (HyperFrames `measure cuts` + luminancia cuadro a cuadro)

| Medida | Dfph8HIJt_d | DXB-_QLCAEs |
|---|---|---|
| Planos detectados | 57 en 25.6 s (2.2 por segundo; 46 de ellos en los primeros 15 s = 3.1/s) | 25 en 13.9 s (1.8/s) + 20 destellos |
| Plano más corto | 2 cuadros (0.07 s), 13 veces | 2 cuadros |
| Plano típico de palabra | 4–19 cuadros (0.13–0.63 s) | — |
| Planos largos | 1.27 s (cono), 1.7 s (mar con frase), 2.2 s y 4 s (cierre) | 1.6 s (figuras luminosas), 1.0 s (figuras de tinta), 2.5 s (manos en teclado) |
| Negativos / destellos | 1–2 cuadros de blanco, negro o negativo puro; 31 en los primeros 15 s | 20 destellos; alterna blanco/negro cada 1–15 cuadros |

Regla: **cada palabra entra en corte seco en su golpe** y vive 4–19 cuadros; dentro de ese tiempo cambia el fondo o el relleno 1–3 veces
(p. ej. «UNIVERSE»: 4 cuadros sobre rojo oscuro, 10 sobre sol brillante, 2 sobre fuego, 2 en blanco sobre negro). El negativo de 1–2 cuadros cae
al final de la palabra (cuadros 12–13 de 14) o en medio (cuadros 6–10 de 16).

## Palabra gigante

- Tipografía: grotesca negra apretada (parecida a Inter Black / Archivo Black con tracking −0.045 em). Libre usada: **Inter variable, peso 900** (OFL).
  «IS» rota 4 tipografías cada 2 cuadros: redonda (Righteous), sans negra, caligráfica (Great Vibes), egipcia (Alfa Slab One).
- Tamaño: la palabra se ajusta al ancho. Medido (fracción del ancho del cuadro): 2 letras 0.22–0.30; 3 letras 0.36–0.50; 4–5 letras 0.72–0.80;
  8–9 letras 0.93–0.96. Alto de mayúscula tope: 0.42 del alto (palabras cortas); 0.25–0.27 en palabras de 8–9 letras. Centro en y = 0.50 (0.52–0.56 cuando hay algo abajo).
- Letras alargadas: se repite la vocal (THEEEE / REAAAAAL, WHIIICH / LIIIFEEE, YOUUUU). Dos líneas apiladas con interlínea 0.06–0.10 em, que entran
  deslizándose desde un lado con frenado (9–15 cuadros, ease-out cúbico), cada línea con distinto recorrido (0.55 y 1.0 del ancho; 0.75 y 1.25).
- Rellenos de letra: blanco puro sobre negro; negro (#1c1c1e) sobre papel (#e6e2da); **video o textura dentro de las letras** (máscara de texto):
  agua azul dentro sobre fondo de fuego/sol, nubes dentro sobre madera, mar claro dentro sobre mar oscuro; degradado vertical azul (#0a5ac8 → #39b4ff → #eaf8ff)
  sobre atardecer naranja; **solo contorno** de 0.007 del alto; por **diferencia** (la palabra invierte lo que tiene detrás: manchas, brazos, figuras).
- Líneas punteadas horizontales en y = 0.099 y 0.899 que se dibujan de izquierda a derecha en 8–12 cuadros (puntos cada 9 px).

## Siluetas

- Busto de perfil recortado, relleno plano: negro; amarillo #fff22a con resplandor; salmón #f28a6a; rojo #c81e2a→#ee4a2a; morado; ámbar #e8a83a con camisa
  amarilla #f8e44a (dos tintas cortadas por altura); degradado rojo→naranja→amarillo; gris degradado.
- Alto del busto: 0.62–0.84 del cuadro, apoyado en el borde inferior, x = 0.47–0.60. Sube desde abajo en 6 cuadros (0.30 → 0).
- Va **delante** de la palabra (WHIIICH, YOUUUU) o **detrás** (YOU blanco sobre silueta enorme de 1.5 de alto).
- Fondos: bandas azules desenfocadas (#0a1466–#1f5fd0); azul liso #0f0a78; degradado naranja→magenta (#ff8a00 → #ff4a2a → #f0108a); granate
  (#1c0306 → #3c0e08 → #8a3208); papel #e6e2da con crucecitas; blanco con viñeta gris; radial azul; atardecer (#b8400e → #ff8a2a → #2a0e08 → #050308).

## Figuras, bocetos y cuadrícula

- Personas de cuerpo entero flotando: **luminosas** (amarillo #ffe9a0 con resplandor #ffb030, luz naranja radial arriba al centro) sobre negro, o **de tinta**
  (negras, borde suave, mancha gris detrás) sobre blanco con viñeta. La misma disposición alterna las dos versiones (49 cuadros / 30 cuadros).
  Figura que cae: corrido vertical de ~150 px hacia arriba.
- Bocetos técnicos: péndulo a lápiz sobre papel crema con letra a mano (título subrayado, 7 anotaciones con flecha); esquemas con título en mayúsculas,
  líneas guía y etiquetas a ambos lados, barra de escala abajo a la derecha; en versión papel (negro sobre blanco cuadriculado), plano (líneas blancas
  luminosas sobre negro, con aberración) y rosa. Duran 1–5 cuadros con zoom de 3–25 %.
- Cuadrícula: losetas cuadradas en escalera a los lados con hueco central y farol (noche: losetas azul #1a2350, borde lila, luz cálida; día: gris
  sobre blanco) y retícula de líneas verde-gris con destello.
- Cono de luz crema (#efe6c8) sobre negro con figura que baila colgada de hilos; palabra en minúsculas de 0.042 del alto tecleada 1 letra cada ~1.4 cuadros; bokeh encima.

## HUD (constante)

| Etiqueta | Posición | Tamaño |
|---|---|---|
| Arriba-izquierda, 2 líneas (nombre / fecha) | x = 0.017, líneas en y = 0.030 y 0.052 | mayúsculas tipo DIN, alto de mayúscula 0.017 del alto |
| Arriba-derecha, 2 líneas (serie / parte) | alineado a la derecha en x = 0.985, mismas alturas | igual |
| Logotipo | centro en (0.962, 0.108) | 0.074 del alto |
| Pie centrado | y ≈ 0.93 | 1 línea de 0.020 (DXB) o 3 líneas de 0.009 (Dfph) |
| Frase amarilla | y = 0.865, centrada, ancho ≈ 0.52 | cursiva negrita minúsculas 0.040, #f0c81e, entra con barrido |
| «[fade to black]» | centro, y ≈ 0.56 | monoespaciada 0.022, gris #b8b8b8 |

El HUD es blanco y pasa a negro sobre fondos claros. En la primera mitad de Dfph solo aparece una palabra arriba a la derecha (cambia por sección) y el pie.
Tipografías libres: Barlow Semi Condensed ExtraBold (HUD), IBM Plex Mono Medium (cierre), Inter Italic 700 (frase), Shadows Into Light (bocetos).

## Acabado

Grano fino (0.03), aberración cromática radial leve (0.0012) y marcada en bocetos «plano» y cuadrícula (4–5 px), sin viñeta global, blancos a 255.
Falla RGB: separación de canales 10–30 px con 4–8 rebanadas horizontales desplazadas, 2–3 cuadros. Barrido: una columna de la imagen estirada hacia un lado.

## Paridad (reconstrucción contra el original, mismos tramos)

HyperFrames 0.10.36, original reescalado a 960×540:

| Medida | Dfph8HIJt_d (cuadros 35–497 + 648–766, 19.4 s) | DXB-_QLCAEs (cuadros 23–245, 7.4 s) |
|---|---|---|
| `measure energy` r / desfase | **0.876** / 0 s | **0.974** / 0 s |
| mean_ratio / peak_ratio | 0.89 / 1.10 | 0.92 / 1.01 |
| `measure cuts` (planos detectados: original / reconstrucción) | 47 / 40 | 12 / 8 |
| `measure look` luma | 1.16 | 1.08 |
| contraste | 0.87 | 0.69 |
| saturación | 1.11 | 0.79 |
| `same_look` | false | false |

| Técnica | Estado | Nota |
|---|---|---|
| Palabra gigante por golpe (tamaños, tiempos, corte seco) | IGUAL | Inter 900 en lugar de la grotesca del original |
| Video / textura dentro de las letras | IGUAL | texturas por código + 2 clips PD |
| Degradado en letras, contorno, tipografías que rotan | IGUAL | |
| Palabra por diferencia sobre manchas y brazos | CASI | las «manos» del original son fotos; aquí son trazos |
| Letras alargadas en 2 líneas con deslizamiento y punteadas | IGUAL | |
| Silueta de color plano delante/detrás, dos tintas, degradado, resplandor | CASI | el busto PD es de frente (3/4), no de perfil; no gira la cabeza |
| Figuras luminosas / de tinta, caída con corrido | CASI | figuras de cápsulas: se leen como personas pero sin ropa ni pelo |
| Bocetos técnicos (lápiz, papel, plano, rosa) | IGUAL | dibujados por código, textos propios |
| Cuadrícula con farol (noche, día, líneas) | IGUAL | |
| Cono de luz con palabra tecleada y bokeh | CASI | sin la mano que sostiene los hilos |
| HUD de esquinas, pie, logotipo | IGUAL | posiciones medidas; logotipo geométrico propio |
| Frase amarilla y «[fundido a negro]» | IGUAL | |
| Negativos y destellos de 1–2 cuadros | IGUAL | mismos cuadros |
| Falla RGB y barrido | CASI | menos compleja que la del original |
| Planos macro de 1 cuadro (reloj, ojo, nebulosas, caras) | FALTA | sustituidos por texturas de ruido y un radial; no se buscó macro PD |
| Look global | CASI | sale 16 % más claro y con menos contraste (0.87 / 0.69): las texturas por código son más suaves que el metraje real |
