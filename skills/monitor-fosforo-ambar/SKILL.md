---
name: monitor-fosforo-ambar
description: "Úsala para animar a puro código, sin video, créditos, aperturas, cortinillas o explicativos dentro de un monitor de tubo de un solo color (ámbar): figuras dibujadas por código hechas de barras verticales encendidas, contornos punteados y texto de matriz de puntos que se teclea solo. Las figuras suben con peso, aparecen barridas a chispazos, se deslizan dejando estela, giran, se acercan, flotan y cambian de pose; la pantalla se llena de luz y se apaga en una estrella. Trae la óptica del tubo: vidrio curvo, halo, foco suave, viñeta, luz en el bisel y grano. En 16:9, 9:16 o 4:3, a 24 cuadros/s. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Monitor de fósforo ámbar (a puro código)

Una computadora vieja presenta algo: teclea un título junto a un emblema, sube una ciudad en contorno, enseña una máquina que mueve los brazos mientras escribe a su lado, enciende toda la pantalla y se apaga. **No usa video ni fotos**: las figuras son dibujos hechos por código, la letra es una matriz de puntos propia y el monitor, las barras y la óptica los genera la escena. Sirve para créditos de apertura, cortinillas de capítulo, fichas de personaje o explicar una idea con iconos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

La escena es `fo_monitor`. Si lo que quieres es convertir video en barras de luz a cuadro completo, usa `video-en-barras-de-fosforo`.

Las técnicas se midieron en el tramo 2:03–2:30 del video de YouTube `br1zEb3ziUY` (4:3, 24 cuadros/s), solo lo visual; la medición está en [PARTITURA.md](PARTITURA.md). El ejemplo usa otro orden, otras figuras y otro texto: toma el oficio, no la secuencia.

El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-por-cortes` o `diseno-sonoro-partitura`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Material del ejemplo**: ya viene en `scripts/examples/monitor_ambar/src/` (7 dibujos propios; `python3 dibujos.py` los vuelve a generar).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/monitor_ambar`. Debe terminar en «Todo listo».
4. **Con tu contenido**: dibuja tus figuras en `dibujos.py`, cambia `TEXTOS`, `FIGURAS` y `ADORNOS` en `build_edl.py` y corre `python3 build_edl.py`.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py edl.json --sheet hoja.jpg --every 12 --escala 0.4`.
6. **Renderiza**: `python3 scripts/kit/proedit.py edl.json salida.mp4` (25 s tardan de 3 a 5 minutos).

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| La figura sale como mancha | Detalles más finos que una celda | Dibuja formas grandes; los huecos oscuros deben medir al menos 1/45 del alto de la figura, o súbele `alto` |
| Sale el fondo encendido y la figura apagada | El dibujo es oscuro sobre claro | `"invertir": true` |
| El texto se corta a la derecha | Renglón más largo que la rejilla | Letra grande: 14 letras por renglón en 4:3, 18 en 16:9 y 9 en 9:16; letra chica, el doble. Parte el renglón o usa `"tam": "c"` |
| Se ve plano, como gráfico de computadora | Óptica apagada o figura sin vida | Deja `optica`, `flota`, `late` y `camara` con sus valores, y dale dos poses a la figura principal |
| Cansa la vista | Destellos seguidos | Un destello largo a la mitad y uno corto antes del apagado; nunca más de 2 en 30 s |
| En vertical todo queda chico o encimado | Los tamaños son del horizontal | Pon los valores de vertical en la clave `v` de cada figura, texto y adorno |

## Cómo dibujar una figura por código

`dibujos.py` usa Pillow: blanco es celda encendida, negro es apagada. Cada figura es un lienzo de unos 900 × 700 con formas llenas (`rounded_rectangle`, `ellipse`, `polygon`, `line` gruesa) y detalles en negro encima.

- **Formas grandes y pocas.** La figura acaba midiendo unas 50 celdas de alto: un ojo necesita 4 o 5 celdas; una línea interior, 2.
- **Dos poses para dar vida.** Dibuja la misma figura con un cambio (brazos arriba y abajo, boca abierta y cerrada) y pásalas en `poses`.
- **Para contorno o líneas**, dibuja la forma llena y usa `modo: "contorno"`, o dibuja trazos de 6 a 8 px y usa `modo: "lineas"`.
- Un logotipo o una ilustración propia en PNG también sirve, sin tocar `dibujos.py`.

## Reglas medidas

1. **Un solo color en tres tonos.** Barra encendida `#ffe28c`, campo entre barras `#d0863a`, brasa alrededor `#521d11`; el vidrio apagado es negro (1 a 2 de 255). La pantalla llena es `#f7e799`.
2. **La rejilla manda.** 200 × 132 celdas finas en 4:3. Las figuras llenas usan celdas dobles y solo encienden una columna sí y una no: por eso se ven hechas de barras verticales. Los contornos y la letra chica usan la rejilla fina.
3. **Las barras están vivas.** Cada columna va corrida hasta tres cuartos de celda y en cada cuadro una de cada diez barras se interrumpe.
4. **Nada se queda inmóvil.** La figura flota 1 % del alto en ciclos de 41 cuadros, brinca una celda cada 9 y respira 1.2 % de tamaño; la luz general ondula 3.5 %.
5. **El texto se teclea.** Letra grande: 2 cuadros por letra, 7 celdas dobles de avance, 12 de interlínea. Letra chica: 2 letras por cuadro. La letra recién tecleada sale a medio formar y más brillante un cuadro, un cursor de bloque va por delante, y todo el texto pierde algún punto cada 2 cuadros.
6. **Las entradas tienen peso.** Sube desde abajo en 14 a 18 cuadros, estirada mientras va rápido, se pasa un poco y asienta. Aparece barrida de arriba abajo con un frente de chispas en 5 a 7. Nace aplastada en una franja y se abre con rebote en 6. Para salir toma impulso hacia arriba y cae en 10 a 12.
7. **Todo movimiento deja estela**: los dos cuadros anteriores siguen encendidos al 50 % y al 22 %.
8. **Dos poses, no animación.** Una figura «se mueve» alternando dos dibujos cada 12 a 16 cuadros; en el cambio se ven los dos encimados 2 cuadros.
9. **Los cortes se rompen**: 2 o 3 cuadros antes de un corte seco la señal se parte en franjas corridas de lado y la imagen se ve doble.
10. **Un destello parte la pieza en dos**: la imagen se quema 2 cuadros antes, 20 a 26 cuadros de pantalla llena, y de ahí se sale a un acercamiento muy cerrado.
11. **Parpadeo**: caídas de luz de un solo cuadro (−20 %) cada 5 a 12 cuadros. Nunca un parpadeo regular.
12. **Apagado en estrella**: pantalla llena 6 cuadros, luego la luz se encoge en una estrella de cuatro puntas, una cruz y un punto, en 26 cuadros; queda un punto tibio 14 cuadros más.
13. **La óptica del tubo va siempre**: vidrio abombado, foco suave, halo, rojo y verde corridos un pixel, viñeta, una banda ancha que baja por la pantalla, reflejo tenue, luz derramada sobre el bisel, grano y un empuje de cámara de 4 % en toda la pieza.

## La escena `fo_monitor`

Todas las posiciones van de 0 a 1 dentro de la pantalla del monitor. `f` y `fin` son cuadros.

| Clave | Qué hace |
|---|---|
| `figuras[]` | `src` (PNG o JPG, blanco = encendido), `f`, `fin`, `modo` (`lleno` barras · `trama` rayitas · `contorno` y `lineas` borde punteado), `x`, `y`, `alto` (respecto al alto de la pantalla; más de 1 es acercamiento), `giro`, `mov` (`[[cuadro, x, y, alto, giro], …]`), `suave` (`io` · `lin` · `sale` · `entra`), `entra` (`sube` · `chispas` · `estira` · `corte`), `n_entra`, `sale` (`baja` · `chispas` · `corte`), `n_sale`, `poses` (lista de dibujos que alternan), `cada`, `barrido`, `flota`, `late`, `hierve`, `invertir`, `luz`, `v` (valores para vertical) |
| `textos[]` | `t` (renglón o lista), `f`, `fin`, `tam` (`g` grande · `c` chica), `x`, `y`, `alinea` (`i` · `c` · `d`), `cpc` (cuadros por letra), `sep`, `interlinea`, `sale` (`disuelve`), `titila`, `cursor`, `v` |
| `adornos[]` | `tipo`: `anillos` (arcos que laten a los lados), `arcos` (dos arcos que crecen y envuelven la figura), `haz` (haz de luz desde abajo), `mira` (crucecita), `marco` (esquinas de encuadre); con `f`, `fin`, `x`, `y`, `r`, `mov` |
| `destellos` | `[[cuadro, duración, cola]]`: pantalla llena; en la `cola` se va descubriendo lo que sigue |
| `fallas` | `[[cuadro, duración]]`: la señal se parte en franjas corridas y se ve doble antes de un corte |
| `apaga`, `n_apaga`, `apaga_en` | cuadro del apagado, cuánto dura y dónde queda el punto |
| `camara` | `[de, a]`: empuje lento sobre todo el monitor (1.0 a 1.04) |
| `paleta` | `ambar` (medida), `verde` o `blanco` |
| `optica`, `fantasma`, `parpadeo`, `filas` | óptica del tubo, estela (.5), caídas de luz, celdas finas en el lado corto (132) |
| `tubo_h`, `tubo_v` | `[x0, y0, x1, y1]` de la pantalla dentro del cuadro |

La escena también acepta video en `src` (con `mate`, `modo: "tonos"`), pero para eso está `video-en-barras-de-fosforo`.

## Receta con tu contenido

1. **Escribe 5 o 6 momentos**: cada uno es una figura y un texto corto en mayúsculas (título, quién, con qué, para quién).
2. **Dibuja una figura por momento** en `dibujos.py`, y dos poses para la principal.
3. **Reparte los modos**: llenas (`lleno`) para lo importante, `contorno` o `lineas` para lo secundario; alternarlos es lo que da variedad con un solo color.
4. **Pon una entrada distinta a cada figura** y que el texto se teclee uno o dos cuadros después, del lado contrario.
5. **A la mitad, un destello** y un acercamiento (`alto` de 1.3 a 1.6). Al final, destello corto y `apaga`.
6. Renderiza, mira la hoja de cuadros y corrige lo que no se lea.

**Antes de entregar**: cada texto queda completo al menos 1.5 s, ninguna figura tapa un texto, hay como máximo 2 destellos y el apagado termina en negro.

## Errores comunes

- Dibujar con detalle fino: aquí solo hay encendido o apagado, en celdas grandes.
- Dejar la figura quieta y sin poses.
- Llenar la pantalla: la mitad de los planos debe tener menos de 20 % de celdas encendidas.
- Dos colores en la misma pieza.
- Dibujar personajes o marcas ajenas, o repetir plano por plano la secuencia de otro video.

## Formatos: 16:9 y 9:16

`python3 build_edl.py` escribe `edl.json` (16:9), `edl_916.json` y `edl_43.json`. La celda mide lo mismo respecto al lado corto de la pantalla, así que en 16:9 caben más columnas (264) y en 9:16 más renglones. En vertical cambia posiciones y tamaños con la clave `v`: figuras de `alto` .30 a .55 y el texto arriba.

**Nivel de paridad** de las técnicas con su referencia: rejilla, barras, tecleo, entradas, estela, destello y apagado están medidos y reproducidos. Sigue por debajo en que la referencia usa animación dibujada cuadro por cuadro y aquí las figuras tienen dos poses, y en que el paso exacto de las barras es una estimación porque se midió a 480 p.
