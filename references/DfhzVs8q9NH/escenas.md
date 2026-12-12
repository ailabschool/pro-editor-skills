# Fichas por técnica — documental de archivo tipográfico

Referencias: Instagram `DfhzVs8q9NH` (73.7 s) y `DgLsl-oOTR_` (92.9 s). Ambos 1916×1078 a 29.97 fps. Cuadros a 30 fps.
Plugin: `kit/fx/da_archivo_tipografico.py`. Ejemplo: `examples/archivo_tipografico/`.

## 1. Plano de archivo con virado (`da_plano`)
- **Qué se ve:** foto o película de los 50–60 (laboratorio, oficina, fábrica) a pantalla completa, un solo tinte por plano.
- **Cómo se construye:** luma → LUT de 2–5 colores (no es un filtro de color encima: el negro también se tiñe). Después niveles crema:
  blanco `#fbece0`, negro `#1b1718`. Nada llega a blanco puro.
- **Virados medidos** (sombra → media → luz): rojo `#1c0506 → #ad0406 → #e20508`; oro `#19110c → #6b4d21 → #e9b85d`;
  menta `#1f1b1e → #766d62 → #a8a989`; rosa `#632836 → #9b4e66 → #d5b59f`; frío `#060307 → #1c1928 → #df9cc2`;
  b/n crema `#2c2525 → #8f817d → #fceadf`; gris lavado `#3a3333 → #8b807a → #cdbab1`.
- **Rampa de tinte:** el plano entra en b/n y se tiñe de rojo en 19 cuadros (ref. cuadros 188–207): fundido lineal entre dos LUT.
  EDL: `"virado": [[3, "bn"], [22, "rojo"]]`.
- **Movimiento:** empuje lento 3–6 % por plano, lineal. Barrido horizontal de 3–4 cuadros en algunos cortes (`"barrido"`).
- **Foco:** todo es blando (desenfoque 1–2 px a 1080p). Fotos quemadas: contraste ×1.5–1.7 antes del virado (`alto_contraste`).

## 2. Palabra tipográfica (`da_palabras`)
- **Regla:** una palabra (a veces 2–3) por golpe de voz; la anterior desaparece en seco. 3.1 palabras/s, 9 cuadros de mediana (3–20).
- **Posición:** 80 % al centro exacto (x .50, y .50–.51). El resto: fila que se suma (x .135 / .50 / .775, misma y), arriba (y .20),
  a un lado (x .40 o .83). La palabra NO cambia con el corte: cruza cortes.
- **Estilos y tamaño (fracción del alto):**

| Estilo | Uso | Tamaño | Fuente libre |
|---|---|---|---|
| `sans` | conectores («de los», «porque») | .034–.04 | Inter 450, tracking −.035 |
| `sans_negra` | primera palabra del gancho | .135 | Inter 700 |
| `sans_cursiva` | verbo o sustantivo con énfasis, blanco con halo | .058 | Inter Italic 700 |
| `roja` | palabra clave | .062 | Inter Italic 700, `#f83e21` |
| `serif` | nombres, lugares, remates | .10–.105 | Instrument Serif |
| `serif_cursiva` | objeto del que se habla, frase compuesta | .11–.17 | Instrument Serif Italic |
| `serif_negra` | número enorme | .215 | Playfair Display 800, cifras alineadas |
| `serif_titulo` | palabra gigante detrás del sujeto | .33–.50 | Playfair Display 520 |
| `serif_roja`, `roja_fina` | remate rojo sobre plano lavado | .095 / .034 | Instrument Serif / Inter |

- **Color:** crema `#fcede2` (no blanco) y rojo `#f83e21`. Halo: desenfoque del alfa σ = .16 × tamaño, al 55 %.
- **Entrada:** corte (90 %). Fundido de 3 cuadros en la serif roja. Desenfoque → nítido en 5 cuadros en las palabras grandes.
- **Compuesto:** preposición pequeña sans arriba a la izquierda de una serif grande (`"partes"` con `dx`, `dy`).

## 3. Número que se completa (`da_numero`)
- «19» → «195» → «1957» en cuadros 0 / 12 / 17 del gráfico; se sostiene 15 cuadros más. Siempre centrado (se recentra en cada paso).
- Serif negra crema, alto de cifra .20 del alto, ancho final .295 del ancho. Sobre un plano a color lavado (saturación ×.7).

## 4. Recorte sobre color liso con texto detrás (`da_recorte`)
- **Rojo (ref. 3.17–5.47 s):** fondo `#ea070c` liso; la persona sube desde abajo en 10 cuadros (ease-out) con virado rojo-naranja y
  grano grueso; a los 35 cuadros golpe de acercamiento ×1.55 con desenfoque de 3 cuadros; palabra serif gigante en 2 líneas
  detrás de la cabeza (línea 1 al cuadro 37, línea 2 al cuadro 50, ambas entran por desenfoque).
- **Crema (ref. 62.0–64.2 s):** fondo `#fbece0`, persona en b/n. Frase cursiva compuesta: «todo eso» serif .034 arriba a la izquierda
  (x .205, y .42) → «viene» cursiva .17 detrás del sujeto (cuadro 5) → «de una» .034 delante (cuadro 18) → «sola» (23) → «idea» (30).
  Color de la frase `#75606a` (malva apagado), sin halo. Sale con 2 cuadros de crema vacía.
- **Blanco (ref. 2, 6.4–8.0 s):** perfil en b/n pegado al borde izquierdo, nombre en sans café `#8c6c58` a la derecha (x .68, y .47).
- Máscara: MediaPipe `selfie_segmenter` (umbral .4–.7, desenfoque 1.6 px).

## 5. Tarjeta de título de archivo (`da_letrero`)
- Letrero de muro: ladrillo, placa blanca, letras con relieve (extrusión diagonal de 18 px), leve perspectiva, b/n, desenfoque 2.2 px,
  baile de película ±1.5 px, empuje 7 % en 52 cuadros. Dibujado por código con texto genérico: nunca una marca.

## 6. Televisor CRT (`da_tv`)
- Cuarto casi negro `#0e0a0c`, mueble oscuro, TV de .40 del ancho (luego corte a ×1.5), pantalla con esquinas redondas,
  distorsión de barril .12, líneas cada 3 px, viñeta interior, reflejo elíptico arriba a la izquierda, resplandor que ilumina el cuarto.
- Encendido: 2 cuadros de línea horizontal → 3 de blanco → 4 de ruido con dominante roja → imagen.
- Texto: fila de 5 palabras que se suman (x .135 / .30 / .50 / .69 / .855, y .50), sans .04 con halo fuerte.

## 7. Documento escaneado (`da_documento`)
- Hoja crema `#fdf1e6` sobre fondo `#fae4d0`, sombra a la derecha. Sube 12 cuadros con barrido vertical y se asienta.
- Al cuadro 40 corta a un acercamiento ×2 del título (entra desenfocado, nítido en 8 cuadros).
- Resaltado rojo `#f60e14` que multiplica (el texto queda negro encima), avanza de izquierda a derecha en 35 cuadros.

## 8. Etiquetas de esquina (`da_esquinas`) y palabra-logo (`da_logo`)
- 4 etiquetas en mayúsculas, sans 700, .027 del alto, margen 1.2 % horizontal y 3.2 % vertical. Duran todo el plano.
- Palabra blanca grande (.13 del alto, tracking .16) con halo, sobre plano a color; entra por corte y se sostiene 37 cuadros
  con empuje 5 %. Siempre una palabra genérica: no se reproducen logotipos.

## 9. Acabado
- Viñeta .42 (esquinas al 75 % del centro), grano .045, halación/bloom .3, suavizado 1.0, aberración cromática .0028 (3–4 px en bordes).
- Destellos: 2–5 cuadros de crema `#f6e7db` entre tramos; destello dentro del plano de 7 cuadros (`"destello"`).
