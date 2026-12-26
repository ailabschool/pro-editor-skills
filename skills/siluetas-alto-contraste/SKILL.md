---
name: siluetas-alto-contraste
description: "Úsala para editar por código un «edit» de siluetas en alto contraste con personas filmadas: blanco y negro de 1 bit con trama y resplandor, cortes de 7–18 cuadros, letreros que se suman y tablero con reloj; y silueta negra sobre cielo rojo con sol detrás, que alterna con el plano natural por ventanas rectangulares de 5 cuadros; en 9:16 o 16:9. Recorta sola a quien esté filmado sobre negro. Necesita Python (OpenCV, Pillow, NumPy; MediaPipe para otros fondos) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Siluetas de alto contraste

Dos familias medidas en reels de referencia y unidas en una pieza propia de 18 s, «Medio segundo»: cuánto dura una patada y todo lo que pasa antes.

- **A · 1 bit** (De7QfA0T7fO, 8.9 s a 25 cuadros): blanco puro o negro puro; los grises se vuelven trama; lo blanco brilla; en vertical la imagen vive en una franja.
- **B · Silueta roja** (DdpGgJpO6Gs y DdmKrMEN_b-): persona negra contra un cielo rojo, sol detrás, y tres ventanas quietas que enseñan otro revelado del mismo plano.

Solo visual: no trae voz ni audio.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). El ejemplo principal no usa MediaPipe; hace falta si tu persona no está filmada sobre negro.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/siluetas_contraste`. Son 13 cortes de Mixkit: se usan dentro de un video, pero no se redistribuyen sueltos; por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/siluetas_contraste` debe terminar en «Todo listo».
4. **Con tu propio contenido**: copia `build_edl.py` y cambia textos, tomas y poses. Deja duraciones, franja, colores y ventanas: son las medidas del estilo.
5. **Mira antes de renderizar**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo |
| Hoyos blancos en el pelo o el cinturón | Lo negro de la persona se confunde con el fondo | `"mate": {"cierra": .07, "tapa": 1}` en acercamientos (.026 de cuerpo entero) |
| Se llena el aire entre brazo y cuerpo | `cierra` muy alto | Bájalo a .015 |
| Sale el piso en el recorte | La toma tiene luz abajo | Sube `lim` (9 → 16) |
| Cara gris y sucia en 1 bit | `tono` muy abierto | `[10, 95, .8]`: la piel se va a blanco y quedan ojos, cejas y pelo |
| La persona desaparece en la tarjeta blanca | Traje claro y figura muy chica | `"silueta": true` |
| El texto se pierde al cambiar el fondo | La misma frase cae sobre blanco, negro y trama | En vertical, bajo la franja; en 16:9, `"caja": "#000000"` |

## Reglas medidas — A · 1 bit

1. **Franja**: en vertical, y 31.7 %–68.3 %; arriba y abajo, negro puro, y ahí va el texto. En 16:9 llena el cuadro. Sobre fondo negro la franja no se nota: aprovéchalo para una figura de cuerpo entero a todo lo alto (`"banda": [0, 1]`), como el saludo y la patada.
2. **Decide cada plano**: casi negro o casi blanco, y altérnalos. En el reel, 38 % de negro puro y 31 % de blanco puro en promedio.
3. **Trama por difusión de error** (`"trama": "difusion"`): rayita diagonal, fija entre cuadros, con punto de 1/960 del ancho en 16:9.
4. **Resplandor**: 2.8 % del ancho, solo alrededor de lo blanco.
5. **Cortes secos**: 14–18 cuadros mientras se explica, 7–10 cuando aprieta.
6. **Iconos, no paisajes**: una cara, agua, un letrero, un reloj; centrados o contra un lado, con mucho vacío.

## Reglas medidas — B · Silueta roja

1. **Rojo con nubes, no plasta**: R = exp(a + k·luz) sobre la luminancia de un cielo filmado. El ejemplo baja el rojo puro del reel a `"rojo": "#cf121a"`, `"tope": "#e2261f"`, `"curva": [2.45, 0.0135]` para que se lean las nubes.
2. **Persona en negro puro con contorno legible**: perfil, pierna o brazos separados del cuerpo. Si en negro no se entiende la pose, cambia de cuadro.
3. **Sol detrás**, radio .13–.25 del lado corto. Aquí es una luna filmada: trae textura y halo. La acción apunta hacia él.
4. **Tres ventanas de 5 cuadros y corte**: quietas, de borde duro, cada una en otro sitio y con otro acabado (`claro`, `negativo`, `color`). Antes, 43–49 cuadros de calma.
5. **Suelo**: una loma negra (`suelo`) para que pisen y para llevar el texto.
6. **Un plano lejano** después del cerrado: figuras de .16–.28 del alto y cielo enorme.

## Reglas medidas — C · Reel de la silueta roja con ventanas
1. **Rojo de un solo canal**: tono 0°, saturación 100 %, verde y azul en 0. No es un sólido multiplicado: es la luminancia del plano
   natural pasada por una curva exponencial, **R = exp(2.663 + 0.0139·Y)** en el plano abierto y **exp(3.181 + 0.0113·Y)** en el
   cerrado (cada 15 niveles de luminancia el rojo sube ×1.23). Mediana **#a30000** (cerrado) y **#960000** (abierto); solo el 5 % del
   cuadro pasa de R = 250 y ahí vira a rosa (#fe0025). Viñeta 0.124 en el abierto. Sin sol ni resplandor añadido.
2. **Persona**: negro puro en el rojo; en el natural, casi negra (#02000b, p95 #100d25). Ocupa 34–35 % del cuadro en el plano
   cerrado y 8.8 % en el abierto.
3. **Plano natural**: cielo **#96a9d7** (cerrado, S 78/255, muy desenfocado) o **#9ea8bb** (abierto, S 41/255). Percentiles de
   luminancia 1·5·25·50·75·95·99: 73·96·156·169·178·186·192 y 65·95·135·167·193·207·212. Sin grano, sin viñeta, cámara fija.
4. **Las ventanas no se mueven**: cada rectángulo aparece en su sitio, dura **5 cuadros (0.17 s; la primera del plano 2, 7)** y la
   siguiente lo reemplaza por corte. Siempre son **tres seguidas y luego el cuadro completo**, y cada una cubre más área
   (18 → 34 → 31 → 100 % y 7 → 18 → 41 → 100 %). Bordes duros.
5. **Posiciones (x0, y0, x1, y1 en fracción del cuadro)**. De rojo a natural: `.4094, 0, .5906, 1` (franja vertical, «claro») →
   `.1458, .5231, .8542, 1` (abajo, «negativo») → `.3172, .0583, .8635, .6231` (arriba a la derecha, natural al 90 %).
   De natural a rojo: `.3245, .4139, .7083, .6056` (sobre la cabeza) → `.1396, .6296, .8615, .8759` (sobre los brazos, con filo negro
   de 4→8 px arriba) → `0, .4213, 1, .8315` (franja completa). El rojo de las ventanas va al 93 %.
6. **Acabados de revelado**: «claro» = persona recortada sobre #fcfcfc; «negativo» = luminancia invertida con el tono
   conservado (persona casi blanca, cielo #122165); «color» = natural.
7. **Tiempos**: plano cerrado `58 · 5 · 5 · 5 · 49` cuadros (rojo, tres ventanas, natural) → corte seco → plano abierto
   `88 · 7 · 5 · 5 · 36` (natural, tres ventanas rojas, rojo). El movimiento lo pone la persona (cabeza que sube 17.8 % del alto
   frenando; brazos de 52° a 0°), no la cámara.

## Destellos

Alternar blanco y negro prende y apaga el cuadro. El ejemplo se midió: **2.0 destellos en su peor segundo en 16:9 y 1.0 en 9:16**; las pautas de accesibilidad (WCAG 2.3.1) ponen el tope en **tres destellos por segundo**. Para no pasarlo: ningún plano a cuadro completo de menos de 7 cuadros junto a otro del tono contrario, letreros que se acumulan (`acumula`) en vez de reacomodarse cada cuadro, y nada de `estrobo` a cuadro completo: el reel original sí lo usa y aquí se quitó a propósito.

## Las escenas, clave por clave

Todo está en `scripts/kit/fx/sa_siluetas_contraste.py`. Siempre con `"clean": true` y `"look": "none"`.

```json
{"scene": "sa_figuras", "dur": 18, "clean": true, "look": "none", "fondo": 0, "banda": [0, 1], "tono": [8, 135, 0.85],
 "figuras": [{"src": "src/el_saluda.mp4", "in": 0.45, "alto": 0.7, "ancla": [0.485, 0.995], "x": 0.5, "y": 0.70}]}
```

```json
{"scene": "sa_silueta_reel", "dur": 60, "clean": true, "look": "none", "src": "src/cielo.mp4", "in": 1.0, "natural": {"mapa": "cielo_gris"},
 "curva": [2.45, 0.0135], "rojo": "#cf121a", "tope": "#e2261f", "suelo": {"y": 0.835, "curva": 0.03},
 "sol": {"src": "src/luna.mp4", "disco": [0.4766, 0.4102, 0.1954], "x": 0.5, "y": 0.3, "r": 0.22},
 "figuras": [{"src": "src/ella_patada.mp4", "tiempo": [[0, 1.74], [59, 1.90]], "alto": 1.06, "ancla": [0.712, 0.934], "x": 0.275, "y": 0.85}],
 "patron": [[45, "silueta"], [5, "silueta", {"tipo": "rect", "x0": 0.4, "y0": 0, "x1": 0.6, "y1": 0.82, "dentro": "claro"}], [10, "color"]]}
```

| Clave de `figuras` | Qué hace |
|---|---|
| `src`, `in`, `speed` | Toma filmada sobre negro, segundo y velocidad |
| `tiempo` [[cuadro, segundo], …] | Frena y suelta la acción; entre dos cuadros interpola con flujo óptico |
| `alto`, `ancla`, `x`, `y` | Tamaño de la toma (veces el alto del lienzo) y dónde cae su punto `ancla`: pon los pies |
| `flip`, `rz` | Espejo y giro |
| `mate` | `lim`, `pelo`, `cierra`, `limpia`, `tapa` |

| Escena o gráfico | Claves |
|---|---|
| `sa_figuras` | `fondo` (gris, [arriba, abajo] o toma con `niveles` [negro, blanco]), `tono` [negro, blanco, gamma], `silueta`, `invertir`, `raya`, `sacudida`, `umbral` |
| `sa_silueta_reel` | `figuras`, `sol`, `suelo`, `patron`, `curva`, `rojo`, `tope`, `persona` {gain, tinte, mezcla}; ventanas con `dentro` |
| `sa_contador` | `cuenta` [de, a] en centésimas, `rotulo`, `placa`, `placa2`, `botones`, `activo`, `rz`, `escala` |
| `sa_letreros` | `palabra`, `acumula`, `cada`, `de`, `max`, `sitios`; sin `acumula` se reacomodan cada cuadro, como en el reel, y destellan |
| `sa_plano` | Cualquier toma a 1 bit: `niveles`, `umbral`, `camara` |
| `sa_silueta_roja` | Con `matte` o MediaPipe, para personas que no están sobre negro; `hacer_matte.py` hornea la máscara |
| `sa_reloj` (gráfico) | Reloj en el lugar del subtítulo: `cuenta`, `corre` |
| `sa_texto` (gráfico) | `text`, `size` (.0285 en vertical, .050 en 16:9), `x`, `y`, `weight`, `caja` |
| `sa_blanco`, `sa_figura`, `sa_espiral`, `sa_ojo`, `sa_esfera` | Iconos dibujados por código; no salen en este ejemplo |

## Receta

1. **Una pregunta que el video conteste con imagen.** Aquí, «¿Cuánto dura una patada?». El golpe se guarda y se suelta a velocidad real, con reloj.
2. **Orden**: gancho en rojo sin terminar la acción → tarjeta blanca con dos figuras diminutas → lo de antes en 1 bit (tres nombres, tres imágenes) → aprieta → tablero en ceros → acción real (13 cuadros) → el mismo instante detenido en rojo → plano lejano natural → rojo.
3. **Material**: personas filmadas sobre negro, un cielo con nubes, un disco. Pose clara y traje liso.
4. **Hoja en los dos formatos** y luego `python3 ../../kit/proedit.py edl.json salida.mp4 --crf 17` (con CRF más alto la trama se empasta).

## Errores que la echan a perder

- Siluetas de frente, con los brazos pegados: son un bulto.
- Rojo liso sin nubes, sol de compás o recorte con filo negro: parece calcomanía.
- Ventanas que se mueven o duran más de 7 cuadros.
- Planos en gris medio dentro de A, o un objeto que en 1 bit no se reconoce.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/siluetas-alto-contraste.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

```bash
python3 build_edl.py [--ailab] [--formato 16:9]   # edl.json · edl_169.json · edl_ailab.json · edl_ailab_169.json
python3 build_edl_roja.py [--formato 16:9]        # receta B suelta: un solo plano de 6 s
python3 build_edl_reel.py [ailab] [vertical]      # receta C, con persona dibujada por código
```

En **16:9** la persona va a un lado y la frase al otro; sobre fondos mezclados la frase lleva franja negra. En **9:16** el rojo llena el cuadro, los acercamientos viven en la franja y las figuras de pie la rompen; todo el texto cae en y .738, dentro del área segura.

## Versión AI Lab School

`--ailab`: el rojo pasa a naranja #ff7a1a, letra Montserrat Bold y cierre «Comenta «YA» y síguenos».

## Qué cambió en esta versión

- Ejemplo nuevo con dos taekwondistas filmados (antes, película de archivo y figuras dibujadas).
- Recorte propio para tomas sobre negro, cámara lenta por flujo óptico, varias personas en un cielo, sol filmado y suelo.
- Trama por difusión de error, tablero rediseñado, letreros que se acumulan y reloj.

**Por debajo del reel**: en A el original salta entre más mundos (24 planos en 9 s) y su dibujo da líneas más limpias que la piel filmada; en B la persona del reel está de verdad a contraluz y aquí va compuesta sobre el cielo.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la misma acción a color, sin efecto; después, el plano a color: el contraste es el remate. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** La cuenta que el edit estaba marcando.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 27, "sufijo": "", "texto": "caídas. *Ninguna* de más", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "siluetas-alto-contraste"}
   ```
2. **Pregunta.** Una frase con falla, y se corta.
   ```json
   {"pieza": "pregunta", "dur": 36, "texto": "¿Otra *vez*?", "piel": "siluetas-alto-contraste"}
   ```
3. **Puente sin palabra.** Pasa del blanco y negro al rojo con una mancha.
   ```json
   {"puente": "", "dur": 12, "piel": "siluetas-alto-contraste"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "siluetas-alto-contraste", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua siluetas-alto-contraste
python3 scripts/kit/bloques.py --combina siluetas-alto-contraste
```

- **Pega directo con**: `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `tinta-particulas-tipografia`, `frase-apilada-tipografias`, `montaje-palabra-centrada-viaje`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
