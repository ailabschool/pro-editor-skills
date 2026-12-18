# Dg3i1LDR2KE — «zoom infinito» + mosaico + chat en pantalla (análisis medido)

Reel 4:3 (1440×1080), 29.97 fps, 690 cuadros (23.0 s). Solo visual. Mediciones hechas cuadro a cuadro: la escala y el
centro de cada plano se sacaron con SIFT + ajuste afín contra el cuadro en que ese plano llena la pantalla.

## 1. Mapa de tiempos (cuadros)

| Cuadros | Qué pasa |
|---|---|
| 0–13 | Persona a cámara, encuadre que retrocede 1.28 → 1.08 (frenando). Texto grande blanco, palabra por palabra en 2, 4, 6 |
| 14–37 | Nivel 0 se encoge a foto chica (0.149 del ancho) en (.25, .24) del nivel 1 (paisaje). Texto apilado a la izquierda: 16, 20, 22 |
| 38–61 | Nivel 1 se encoge a 0.16 en (.26, .74) del nivel 2. Título de color entra deslizando desde la derecha (44–50) |
| 62–85 | Nivel 2 se encoge a 0.16 en (.84, .20) del nivel 3. Dos palabras separadas por el sujeto (68 y 72) |
| 86–107 | Nivel 3 se encoge a 0.16 en (.80, .70) del nivel 4 = la misma persona del inicio. Texto ya completo |
| 108–110 | Látigo: 3 cuadros barridos en horizontal |
| 111–137 | Persona, encuadre 1.12 → 1.0; una palabra chica al centro que cambia cada 4–6 cuadros |
| 138–253 | Mosaico: retrocede a 3×3 (0.36), deriva y gira, retrocede a 5×5 (0.22 → 0.20), regresa a 1.0 en 14 cuadros |
| 254–262 | Pausa a pantalla completa con título de una línea (palabras en 242, 244, 246) |
| 263–265 | Látigo |
| 266–362 | Persona 1.12 → 1.02; ícono de app que sube (276–298), se recorre y aparece un segundo ícono (340–343) |
| 363–587 | Grabación de pantalla (interfaz oscura de chat). Entra por bloques en 5 cuadros. Una palabra chica fija a la izquierda |
| 588–592 | Destello: 2 cuadros de la pantalla quemada con fuga de luz verde-amarilla, 3 del plano nuevo lavado |
| 590–616 | Persona 1.34 → 1.02; dos pilas de 3 líneas a los lados (se desvanecen 611–616) |
| 617–683 | Palabra chica serif al centro (617) y palabra gigante verde entre comillas (633–636) |
| 684–689 | Corte seco a encuadre 1.24 con una palabra blanca enorme |

Cortes reales: solo 5 (108, 263, 363, 588 con transición y 684 seco). Todo lo demás es movimiento continuo.

## 2. Curva del zoom infinito

Las cuatro transiciones son idénticas. Duran **24 cuadros** (0.8 s) de inicio a inicio; se mueven **a 12 fps** (patrón
2-3 cuadros: los cambios caen en +0, +2, +5, +7, +10, +12, +15, +17) y los últimos 6–7 cuadros son pausa.

| Paso (12 fps) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Escala del plano que se encoge | 1 | .688 | .465 | .332 | .251 | .202 | .174 | .161 | .159 | .160 |
| Fracción del camino en logaritmo | 0 | .204 | .418 | .602 | .754 | .873 | .954 | .996 | 1.003 | 1 |
| Fracción del camino del centro | 0 | .012 | .43 | .68 | .83 | .92 | .975 | 1 | 1 | 1 |

- La escala baja casi lineal en logaritmo y frena al final (≈ 1 − (1 − u)², con u = paso/8); rebasa 0.6 % y regresa.
- El centro arranca **un paso tarde**: primero se encoge en su sitio y luego viaja a la esquina.
- El plano de afuera llega ampliado 1/0.16 = 6.25× y aterriza en 1.0. Su texto va pegado a él (llega enorme y se asienta).
- Dentro de la foto chica se sigue viendo la anterior (0.16 × 0.16 = 2.6 % del ancho) y la anterior a esa.
- Foto interior: sin borde, sin sombra, esquinas rectas. Posiciones: (.25, .24) (.26, .74) (.84, .20) (.80, .70) —
  alterna esquinas y nunca cae sobre el sujeto ni sobre el texto del nivel.
- Durante todo el tramo el video de cada nivel también va a 12 fps.

## 3. Mosaico

- Celdas 4:3 (la proporción del cuadro), esquinas redondeadas (radio ≈ 3.5 % del ancho de celda), fondo `#050505`.
- Paso entre celdas = 1.03 anchos de celda (hueco de 3 %). Cuadrícula regular; la celda central es el plano principal.
- 8–9 clips distintos repetidos; todos siguen corriendo. Se mueve a **15 fps** (cada 2 cuadros).
- Escala de la celda central (cuadro local → escala): 0 → 1; 1 → .794; 3 → .502; 5 → .413; 7 → .377; 9 → .363; 11–31
  deriva .361 → .357 (3×3 visibles); 33–47 segundo retroceso .354, .346, .327, .272, .238, .227, .223, .220; 47–99 deriva
  .220 → .199 (5×5 visibles); 101–115 regreso .205, .224, .267, .357, .614, .869, .959, 1.0.
- Giro: 0° hasta el cuadro 9, −1.4° en 31, −2.1° en 49–61, regresa a 0° en 97. Siempre centrado.
- En la vista lejana hay una curvatura de lente muy leve (no reconstruida).

## 4. Texto

| Elemento | Tamaño / posición | Notas |
|---|---|---|
| Línea grande del gancho | ancho .56 del cuadro, centro (.50, .52) | grotesca Medium–SemiBold, tracking −0.055 em, blanco puro, sombra suave; cada palabra baja un poco más que la anterior (0, .07, .10 em) |
| Pila de 3 líneas (nivel 1) | línea más ancha .28–.30 del ancho, borde izq. .171, centro y .50 | interlínea 0.80 |
| Título de color (nivel 2) | ancho .30, centro (.80, .46) | serif cursiva + display mezcladas, degradado amarillo → verde → naranja, entra deslizando 7 cuadros |
| Dos palabras partidas (nivel 3) | de .144 a .868 del ancho, y .50 | el hueco central deja ver al sujeto |
| Línea del nivel 4 | ancho .445, centro (.50, .505) | |
| Título tras el mosaico | ancho .757, centro (.50, .505) | 3 golpes cada 2 cuadros mientras el plano crece |
| Palabra chica (subtítulo) | alto de letra .044 del alto, centro (.5, .5) | una sola palabra a la vez, ~3 palabras por segundo |
| Palabra de la grabación | alto .030, borde izq. .03, y .50 | fija en pantalla aunque la cámara se mueva |
| Pilas laterales | ancho .158 (izq., borde .069) y .134 (der., borde .926), y .533 | 3 líneas, entran una cada 2–4 cuadros, se van en 6 |
| Palabra gigante | ancho .474 con comillas, centro (.50, .543) | sans Bold con borde comido, degradado verde con centro amarillo; aparece en 4 cuadros de trazo fino a lleno |
| Palabra serif sobre la gigante | alto .036, y .487 | serif negrita blanca |
| Palabra final | ancho .557, centro (.50, .505) | sans Bold, entra con el corte |

Tipografías libres usadas: Inter (grotesca), Instrument Serif Italic + Playfair Display (título), PT Serif Bold (palabra
serif). El original usa una neogrotesca comercial y una display mezclada; no se copian.

## 5. Ícono, pantalla y look

- Ícono: cuadro redondeado de .131 del ancho; sube desde debajo del cuadro hasta (.50, .50) en 22 cuadros (lineal y
  frena), a 15 fps, con un cursor encima. En el cuadro 340 se recorre a x .462 y un segundo ícono aparece detrás, a la
  derecha, girado ~7°.
- Grabación de pantalla: escritorio oscuro `#141414`, ventana de chat (x .27–.95, y .06–.88), saludo en serif, caja de
  entrada, explorador de archivos (x .02–.50, y .20–.56) con 7 filas que se seleccionan en azul y se arrastran, miniaturas
  adjuntas, texto que se escribe (~2.5 caracteres por cuadro), respuesta por pasos con palomitas (cada ~10 cuadros),
  archivo de resultado y ventana de vista previa (x .24–.81, y .22–.79) reproduciendo el zoom. Cámara: 1.0 → 1.45 sobre
  el explorador → 1.4 sobre la caja → 1.0, con movimientos suaves de 12–13 cuadros.
- Look (HyperFrames, todo el video): luma 64, contraste 45, saturación 0.27, calidez +7. Verdes y cian saturados,
  sombras densas, sin grano visible.

## 6. Paridad (reconstrucción `examples/zoom_infinito`, 690 cuadros)

HyperFrames: **energy r = 0.927, lag 0 s**, peak_ratio 0.97, mean_ratio 0.93. Look global: luma ×1.07, contraste ×1.14,
saturación ×1.08, calidez −0.4 → `same_look: true`. Por tramo: zoom (0–3.6 s) luma ×0.96 / contraste ×1.08; mosaico
×1.05 / ×1.14; cierre ×1.13 / ×1.14; grabación de pantalla luma ×1.18, saturación ×0.6 (`same_look: false`).

| Técnica | Paridad | Nota |
|---|---|---|
| Curva del zoom infinito (escala, centro, 12 fps, pausa) | IGUAL | tabla medida, mismos cuadros |
| Fotos anidadas (3 niveles visibles) y texto pegado al nivel | IGUAL | |
| Texto grande palabra por palabra, pila, palabras partidas | IGUAL | Inter en vez de la neogrotesca comercial |
| Título de color con mezcla de cursiva | CASI | mezcla por línea (serif cursiva + display), no letra por letra |
| Látigo de 3 cuadros | CASI | barrido del plano que entra; el original conserva más detalle |
| Mosaico: retroceso en dos etapas, deriva, giro, regreso | IGUAL | misma tabla de escala y giro |
| Curvatura de lente en la vista lejana del mosaico | FALTA | muy leve; se dejó fuera |
| Palabra chica al centro | IGUAL | |
| Ícono que sube + segundo ícono + cursor | IGUAL | íconos inventados dibujados por código |
| Entrada por bloques a la grabación | CASI | 6 rectángulos fijos; el original usa más formas |
| Grabación de pantalla del chat con cámara | CASI | interfaz dibujada (más limpia y menos saturada que una real); mismos tiempos |
| Destello con fuga de luz | IGUAL | |
| Pilas laterales y desvanecido | IGUAL | |
| Palabra gigante entre comillas con borde comido | CASI | la aparición es por erosión, no el trazo dibujado del original |
| Corte final con palabra enorme | IGUAL | |
| Look | CASI | material con niebla (más claro); se compensa con `expo` [0.84, 1.16] |
