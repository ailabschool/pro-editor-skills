---
name: curso-pupitre-dilema
description: "Úsala para hacer por código clips o videos largos en un registro retrofuturista de «curso institucional»: pantalla de tubo ámbar, sola a cuadro completo o dentro de un pupitre de examen en 3D. Anima dilemas (palanca A|B y afectados, vías del tren, volado), escenarios hipotéticos (dos mundos que chocan), datos, listas y alertas en rojo, y presenta un video tuyo en la pantalla o proyectado en la sala. Sale en 16:9 a 24 cuadros/s con sonido sintetizado, desde un guion.json. Necesita Python 3.13 (NumPy, OpenCV, Pillow, OpenEXR) y ffmpeg; Blender (bpy) solo para las tomas del pupitre y la sala."
---

# Curso del pupitre: animar un dilema

Una máquina de examen plantea un caso, enseña a quién le cuesta cada opción, mueve la palanca hacia las dos y la regresa al centro. **El curso plantea; no resuelve.** Todo lo que se ve cita un rasgo medido (`references/perfil.md`, claves R01 a R56) y el aparato es diseño propio.

Qué significa cada parte y los cuatro pasos del dilema: lee `references/sistema.md` antes de escribir tu `dilema.json`.

![Muestras de la skill: alerta, aula, dos mundos, vías, volado, proporción, pupitre y sala de proyección](muestra.jpg)

**Por dónde empezar**

| Quieres | Lee | Orden |
|---|---|---|
| Un clip a pantalla completa, sin Blender | «Pantalla completa» | `python3 scripts/largo.py scripts/guion_plano.json --out out_plano` |
| Un video de varias escenas | «Video largo» | `python3 scripts/largo.py scripts/guion_largo.json --out out_largo` |
| Un dilema en el pupitre, con palanca y focos | «Flujo completo» | placas una vez y luego `pelicula.py` o `largo.py` |
| Presentar o proyectar un video tuyo | «Presentar un video en la pantalla» | `scripts/guion_video.json` |
| Una alerta | «Alerta» | `scripts/clips/clip-alerta-incursion.json` |

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta. `$S` es la carpeta `scripts` de esta skill.

1. **Instala lo que usa**: Python 3.13, `pip install numpy opencv-python pillow OpenEXR bpy==5.3.1` y **ffmpeg** en el PATH. bpy pesa cientos de MB y cada versión pide su versión de Python: la 5.3.1 solo instala en la 3.13. Sin bpy funciona todo menos `tomas.py` y `placas.py`.
2. **Material del ejemplo**: viene completo. Las letras (Spleen y Arimo) están en `scripts`; no las cambies.
3. **Comprueba tu máquina**: `python3 $S/verificar.py`. Debe terminar en «Todo listo». Con bpy instalado, corre también `python3 $S/verificar.py --3d`.
4. **Trabaja en una carpeta tuya**, no dentro de la skill. Los comandos leen `dilema.json` y escriben `tex/`, `plates/` y `out/` en la carpeta desde la que los llamas.
5. **Mira antes de renderizar todo**: la hoja de contacto (paso 4 del flujo) sale en minutos; la película, no.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| `No matching distribution found for bpy` | Tu Python no es el que pide esa versión | Crea un entorno con Python 3.13 |
| `FileNotFoundError: dilema.json` | Estás en otra carpeta | Entra a tu carpeta de trabajo o usa `--dilema ruta` |
| «faltan N placas» y cuadros negros en la hoja | No has corrido `placas.py` para esa toma, o `plates/` está en otra carpeta | Corre el paso 3 o pasa `--placas carpeta` |
| «AVISO … caracteres y caben …» | El texto se saldría de la pantalla | Acórtalo; no bajes el tamaño de la letra |
| «la letra del tubo no trae …» | Spleen no tiene ese signo | Cámbialo; acentos, ñ, ¿ y ¡ sí están |
| «<-- REVISAR» en `revisa` | El bloque termina con más de 12 cuadros quietos, o con menos de 4 | Ajusta `cuadros` con la tabla de tipos |
| Cambiaste una toma y la placa sale igual | `placas.py` no repite lo ya escrito | Borra `plates/<toma>_*` y vuelve a correr |
| «pantallas iguales a esperado.json» en FALLA | Cambiaste el motor o los ejemplos | Si fue a propósito, `--crear`; si no, copia otra vez la skill |

## Flujo completo

```bash
S=/ruta/a/curso-pupitre-dilema/scripts
mkdir mi_dilema && cd mi_dilema && cp $S/ejemplo/dilema.json .     # y edita textos, afectados y bloques

python3 $S/pelicula.py revisa                              # 1 valida textos y tiempos, sin 3D
python3 $S/tomas.py 640 360 20 t2 t3 t4 t5 t6 t7 t8        # 2 previsualiza encuadre y luz: out/t2.png ...
python3 $S/placas.py t2 t4 t5 t6 t7 t8                     # 3 placas lineales, una sola vez
python3 $S/placas.py t3 pal                                #   la palanca: placa completa y 6 poses
python3 $S/pelicula.py hoja                                # 4 out/hoja_film.jpg: un cuadro por fase
python3 $S/pelicula.py render                              # 5 un segmento por bloque, 1920x1080
python3 $S/pelicula.py une                                 # 6 out/mudo.mp4 y out/eventos.json
python3 $S/sonido.py out/eventos.json -o out/pista.wav --verificar     # 7 banda sonora
python3 $S/pelicula.py mezcla out/pista.wav                # 8 out/pelicula.mp4, imagen copiada tal cual
```

- **Las placas no llevan texto ni número de afectados.** Para un segundo dilema con las mismas tomas, salta los pasos 2 y 3: usa `--placas ../otro_dilema/plates`.
- En t4 y t5 solo se rinde el banco A, y en t6 solo el B. Si pones el otro `lado` en esas tomas, quita la toma de `BANCOS` en `placas.py` antes del paso 3; si no, el banco sale apagado.
- `render` recuerda qué bloques están al día; `render 3 5` rehace solo esos. `--ancho 960` da un borrador (usa el mismo `--ancho` en `render` y en `une`).
- La previsualización del paso 2 usa tus textos, pero sus focos encendidos son fijos: los números reales se ven en la hoja.
- `tomas.py` recibe ancho, alto, muestras y tomas. `t1` es una vista del aparato entero que la película de ejemplo no usa.
- Para mover una cámara: edita la toma en `tomas.py`, borra sus placas y repite el paso 3.

### Tiempos
Medidos el 25-dic-2026 en 2 núcleos sin GPU, compartidos con otro render.

| Paso | Tiempo |
|---|---|
| `verificar.py` | 1 min 18 s |
| `tomas.py 320 180 8 t2` | 6 s; a 640×360 y 20 muestras, sin medir |
| `placas.py t2` | 673 s, unos 11 min, a 1600×900. Ahora rinde a 1280×720 con menos muestras: esa versión, las demás tomas y las 6 poses de la palanca, sin medir |
| `pelicula.py hoja` | menos de 3 s para 10 cuadros de una toma |
| `pelicula.py render` a 1920×1080 | 0.36–0.41 s por cuadro en t2 (con x264 en `veryfast`; el motor pide `fast`, que tarda más) |
| `sonido.py` | 2.5 s para 5.6 s de pista |

## `dilema.json`

| Clave | Rango | Efecto |
|---|---|---|
| `fps` | 24 | Informativa: el motor siempre trabaja a 24 |
| `semilla` | entero (3) | Orden en que se encienden los focos |
| `textos` | ver abajo | Lo que se lee en el tubo |
| `afectados` | `{"A": 0–42, "B": 0–42}` | Focos encendidos por banco; los primeros en orden de lectura |
| `ficha_numero` | 1 a los afectados de A (1) | Foco que parpadea y abre su ficha. Un múltiplo de 7 deja limpio el trazo que lo une al retrato |
| `media_luz` | 0–1 (0.42) | Nivel de los bancos cuando nada está decidido |
| `bloques` | lista | Las tomas, en orden, a corte seco |

**`textos`** (caracteres que caben): `caso` + `titulo` 37 entre los dos · `caso` + `lugar` 37 · `enunciado` tres renglones de 38 · `opA`, `opB` 14 · `afA`, `afB` dos renglones de 11, partidos por palabra · `cuenta` 18 · `nombre` 17 · `quien`, `pierde`, `conserva` 16 · `estado` 29 · `foco` 30 · `quienes` tres de 8 · `tu` 5 · `nota` 38. En `cuenta` y `foco`, `{n}` se cambia por el número real: `"{n} DE 42"`. Sin guion aprobado, todo va entre corchetes.

**`bloques`**: cada uno lleva `tipo`, `toma` (`t2` a `t8`), `cuadros` (par; si es impar se sube uno) y `zoom` `[de, a]` (tope: 1 % por segundo y 3 % por toma).

| `tipo` | Toma del ejemplo | Qué pasa | Claves propias | `cuadros` |
|---|---|---|---|---|
| `aula` | t7 | A oscuras; un pupitre enciende y calienta | `enciende`: cuadro par en que prende (22) | `enciende` + 24 a 32 |
| `examen` | t2 | Entran cabecera, enunciado, A y B, de golpe; el pie se teclea | | 94 o más |
| `palanca` | t3 | Se resiste, cede, pega en el tope; 6 cuadros después cae el banco contrario | `de`, `a`: `centro`, `A`, `B`; `espera` (12) | con `espera` 12: 26–34, y 28–36 entre A y B |
| `banco` | t4 | Los afectados se encienden uno a uno; parpadea el de la ficha | `lado` (A) | 46 o más |
| `ficha` | t5 | Un foco se vuelve persona: retrato tramado y campos | `lado` (A) | 36 o más |
| `esquema` | t6 | Árbol de dos ramas con el lado elegido en inverso | `lado` (B) | de 32 a unos 24 + 2 × afectados |
| `abierto` | t8 | Palanca al centro, bancos a media luz, RESPUESTA: vacía y cursor fijo | | libre |

`palanca` solo funciona en una toma con placas de poses (`t3 pal`). Encadena bien los gestos: el `de` de cada uno es el `a` del anterior, y el último termina en `centro`.

## Criterio de calidad

Mide cuadros sacados de la película, no de memoria:

```bash
ffmpeg -ss 00:00:07 -i out/pelicula.mp4 -frames:v 1 c.png
python3 $S/../references/medir.py c.png                                        # bloque "cuadro"
python3 $S/../references/medir.py c.png --tubo x0,y0,x1,y1,x2,y2,x3,y3         # esquinas del vidrio: SI, SD, ID, II
```

| Qué | Meta | Campo de `medir.py` | Rasgo |
|---|---|---|---|
| Negro en primer plano de pantalla (t2, t4, t5, t6) | 56–90 % | `cuadro.negro_pct` | R04 |
| Negro en el aula (t7) | 41–69 % | `cuadro.negro_pct` | R04 |
| Techo de luces | p99 ≤ 217 | `cuadro.p99` | R06 |
| Tono de las luces: ámbar, no limón | a* de +4 a +19 | `cuadro.luces.a` | R24 |
| Contraste en aparato | 4.6–6.9 | `cuadro.contraste_p95_p50` | R36 |
| Halo a un trazo | 0.11–0.24 del pico | `tubo.halo_a_1_trazo_sobre_pico` | R21 |
| Vídeo inverso | una sola masa por pantalla, 0.5–15 % | `tubo.inverso_pct` y a ojo | R18 |
| Tecleo | 8 caracteres/s (referencia: 6.5–9) | `verificar.py` compara los eventos | R45 |
| Cambios | todos en cuadro par, de golpe, sin fundidos | `pelicula.py revisa` | R48, R52 |
| Cierre | palanca al centro, dos bancos a media luz, respuesta vacía | a ojo | sistema |

Y tres preguntas a ojo: ¿alguien que conoce la serie dice «curso de la TVA»?, ¿se confunde con un cuadro de la serie? (mal), ¿podría ser de cualquier explicativo retro? (mal). Lo que no pueda citar un rasgo del perfil se quita.

## Tiene dueño: no se toca

- Mascota y cualquier reloj con cara; logotipo, escudo, reloj de arena; nombre de la agencia y lemas.
- Textos, barra de menú y composición de sus pantallas y carteles.
- La línea que se ramifica y su tabla. El `esquema` de aquí es un árbol de dos ramas con ángulos rectos: no lo curves ni le agregues más.
- Los guardianes, personajes, actores, uniformes y collar.
- La silueta de sus aparatos y el diseño de sus salas: techo de discos, murales de dos cifras.
- Tipografías comerciales. Tampoco incrustes capturas ni recortes de la serie.

## Con qué embona
En Pro Editor: `voz-a-palabras-json` para sacar los tiempos de una voz, `diseno-sonoro-por-cortes` para música y `revision-y-exportacion-final` antes de publicar. Entra y sale a corte seco. Antes, una toma o una frase que deje el caso planteado; después, silencio o la siguiente escena, nunca una respuesta. Para añadir voz, bájale la cama al sonido con `--vol cama=-4`.

## Qué hay en la skill
- `scripts/`: `tubo.py` (pantallas), `escena.py` (mueble y cuarto), `tomas.py` (cámaras), `placas.py`, `pelicula.py` (compositor), `acabado.py` (grano, halo, hombro), `sonido.py`, `verificar.py`, letras y licencias.
- `scripts/ejemplo/`: `dilema.json` (corchetes), `dilema_prueba.json` (relleno neutro, 30 y 12 afectados), `esperado.json`.
- `references/`: `extraccion-de-gusto.md` (cómo se midió la referencia con el método de extract-taste y qué decisión salió de cada rasgo), `sistema.md`, `perfil.md`, `perfil.json`, `paleta_*.png`, `medir.py`. Créditos y licencias en `CREDITS.md`.

## Verificado
Corrido el 25-dic-2026 con Python 3.13, bpy 5.3.1, OpenCV 5.0, NumPy 2.5 y OpenEXR 3.5:
- `verificar.py` termina en «Todo listo» desde el paquete descomprimido en una carpeta vacía. Cubre las pantallas de los dos ejemplos, los tiempos, los eventos y dos corridas idénticas del sonido.
- `verificar.py --3d`: la toma t2 a 320×180 dio 78.7 % de negro, mediana 19, p99 156 y a* 10.3.
- La cadena placas → hoja → render → unión → sonido → mezcla, a 1920×1080, con la toma t2 y los textos de relleno (134 cuadros de principio a fin). Un cuadro final dio 85.6 % de negro y p99 162.
- Los contadores siguen a `afectados`: 30 y 12 se leen y se ven así en la pantalla.
- En esa película de prueba, todas las teclas caen a 20 ms o menos de su cuadro.

## Propuesta, sin probar
- Las tomas del pupitre, el aula y la sala se renderizaron con el motor de origen; esta copia empaquetada se probó con el verificador, no rehaciendo todas sus placas.
- El nivel del sonido se comprobó con medidores; nadie lo ha escuchado.
- El criterio «alguien que conoce la serie dice curso de la TVA» no se ha probado con personas.
- `placas.py` a 1280×720 y con los bancos de t7 y t8 separados: cambió al final y no se ha rendido aquí. La cadena se probó con placas de t2 a 1600×900.
- Windows y macOS, tarjetas gráficas y otras versiones de bpy.
- 9:16: no existe; el sistema está compuesto solo para 16:9.
- `ficha` y `banco` con `lado: "B"`: el código lo acepta, pero hay que tocar `BANCOS` en `placas.py`, el parpadeo del foco solo ocurre en A y `ficha_numero` se limita con los afectados de A.
- Voz encima de la pista.

## Animación 2D a cuadro completo (sin Blender)

Cuando no haga falta el mueble ni el cuarto, `scripts/plano2d.py` dibuja solo la pantalla de tubo a 1920×1080 y 24 cuadros/s, con las mismas reglas de movimiento (cambios en cuadro par, bloques de golpe, tecleo a 8 caracteres/s, cursor fijo, acercamiento de 1 %/s). Necesita Python con NumPy y OpenCV, y ffmpeg.

- Hoja de revisión: `python3 scripts/plano2d.py scripts/incursion.json --hoja hoja.jpg`
- Video mudo y lista de eventos de sonido: `python3 scripts/plano2d.py scripts/incursion.json salida.mp4` y luego `python3 scripts/sonido.py salida.mp4.eventos.json -o s.wav --lufs -14 --vol cama=-12 tecla=+2 rele=+3`
- `incursion.json` lleva los parámetros (`columnas`, `filas`, `inicio`, `paso`, `alcance`, `pie`, `cuadros`) y los `textos`, que van entre corchetes hasta que haya guion.
- Para otra escena, escribe una función como `incursion(f, d)` que devuelva un `Tubo` para el cuadro `f`.

Límite medido: en una prueba a ciegas la pantalla sola se leyó como «terminal ámbar retro» genérica. El registro lo dan la máquina y el cuarto; usa el 2D como inserto entre tomas del pupitre, no como pieza suelta.

## Video largo: de un guion a un MP4 en una orden

Para una pieza de varios minutos no se escribe código ni se renderiza 3D de nuevo: las tomas del pupitre se renderizan una sola vez (`placas.py`) y cada escena solo cambia lo que muestra el tubo y qué focos prenden.

`python3 scripts/largo.py guion.json --out out_largo` arma, revisa, renderiza las escenas en dos procesos, une, sonoriza a −14 LUFS y mide el estilo. Con `--hoja` solo saca la hoja de revisión. Medido: 46 s de video en 4 min 16 s con dos núcleos (unas 5.5 veces la duración). Solo se rehacen las escenas que cambiaron.

`guion.json` lleva `textos`, `afectados` y `escenas`. Cada escena es un bloque; si no trae `toma`, `cuadros` o `zoom`, `largo.py` los pone: reparte las tomas sin repetir la anterior, calcula la duración con lo que tarda en entrar todo más la lectura a 15 caracteres por segundo (o usa `segundos`), y aplica el acercamiento de 1 %/s con tope de 3 %. Ejemplo completo: `scripts/guion_largo.json`.

Tipos de escena:

- Del dilema: `aula`, `examen`, `palanca`, `banco`, `ficha`, `esquema`, `abierto`.
- `pantalla`, genérica, con `clase`: `rotulo` (número grande en `valor` y hasta dos `lineas`), `texto` (hasta 8 renglones de 38 caracteres), `lista` (hasta 6 puntos; `marca` pone uno en inverso al final), `dato` (cifra grande en `valor`, etiqueta en `lineas[0]`, `nota`). `cab` es la cabecera `[izquierda, derecha]`; `focos: [a, b]` prende ese número en cada banco cuando la pantalla termina de entrar; `ritmo` son los cuadros entre elementos (10).
- `incursion` (`fase`: `arma`, `avanza` con `de` y `a`, `queda`): un lado entra en el otro columna por columna.
- `choque` (`fase`: `u` dos universos se enciman, `c` la otra Tierra crece en el cielo con cuenta regresiva, `x` se acercan, se tocan y se deshacen, `r` vuelve al inicio y el pie espera).

Qué mantiene el estilo igual en todo el largo: una sola letra y rejilla (`tubo.py`), un solo acabado (`acabado.py`), las mismas tomas, cambios solo en cuadro par y elementos que entran de golpe. Al final `largo.py` mide un cuadro de cada escena contra el perfil (negro de 56 a 93 % en primer plano, 41 % o más en el aula, p99 de 220 o menos) y marca las que se salen.

Para una pantalla nueva: una función en `tubo.py` que devuelva un `Tubo` (todo arriba de y=212, que es donde corta la toma cerrada), una línea en `Cine.tubo` y un método en `Cine` que devuelva `(clave, bancoA, bancoB, pose, fase)`.

Sin probar: videos de más de un minuto de corrido, voz en off (hoy la duración sale del texto o de `segundos`; no lee un audio) y 9:16.

## Pantalla completa (toma `plano`)

Cualquier escena que sea solo pantalla (`pantalla`, `choque`, `incursion`, `examen`, `ficha`, `esquema`, `abierto`) se puede ver a cuadro completo en vez de dentro del pupitre: pon `"toma": "plano"` en la escena, o `"pantalla_completa": true` en el guion para todas. La misma pantalla de 336×256 se centra en una rejilla de 456×256 (16:9), con marco y rejilla a todo el cuadro, vidrio bombeado y la orilla que se apaga; pasa por el mismo acabado. No usa placas ni Blender, así que corre en cualquier máquina con Python y ffmpeg. Los focos no se ven en esta toma (sus relevadores siguen sonando). Ejemplo: `scripts/guion_plano.json` (34 s; todas sus escenas midieron dentro del perfil: negro 80–91 %, p99 142–168).

Se pueden mezclar en un mismo guion: pupitre para situar y para lo que pasa en los focos y la palanca, pantalla completa para leer o ver una simulación.

## Dilemas y escenarios hipotéticos (clases de `pantalla` con `datos`)

- `vias`: el dilema de la palanca. `datos`: `arriba`, `abajo` (quién está en cada vía), `destino` (`"arriba"` = se jala la palanca; `"abajo"`; `"ambas"` = las dos vías se juntan en `fin`, para cuando no decidir no salva a nadie; sin `destino` el tren se detiene antes del cambio).
- `volado`: moneda que sube girando y cae. `datos`: `sol`, `aguila` (qué salva cada cara), `cae`.
- `proporcion`: dos paneles de casillas. `datos.paneles`: `[[título, total, encendidas, pie], [...]]` (1 de 4 contra 1 de 500; 1 contra 10).
- `serie`: fila de mundos que se van deshaciendo y contador. `datos`: `n`, `hasta`, `casa` (renglón de arriba), `rotulo`.
- `espejo`: dos mundos con la misma frase apuntando al otro. `datos`: `a`, `b`, `frase`.

Todas aceptan `cab`, `nota` (pie que entra al final), `ritmo` y `toma`. Ejemplos con texto real en `scripts/clips/`.

## Presentar un video en la pantalla o proyectarlo en la sala

Escena `{"tipo": "video", "archivo": "clip.mp4", "inicio": 12, "segundos": 5, "toma": "t6"}`: el clip se ve dentro del tubo, en ámbar, con trama de puntos y a 12 imágenes por segundo, como todo lo demás. Sirve con cualquier toma que tenga pantalla (`t2`, `t6`, `t8`) y con `plano`.

Con `"toma": "t9"` el clip se proyecta en una tela colgada al frente del aula, vista desde atrás de los pupitres, con la sala a media luz, la lente del proyector encendida y un haz tenue: ahí va sin marco y sin trama. `t9` necesita sus placas una vez (`python3 scripts/placas.py t9`, unos 4 minutos). Ejemplo: `scripts/guion_video.json` (cambia `TU_CLIP.mp4`).

Límites: el sonido del clip no se mezcla (ponlo en tu editor); la imagen sale en un solo color, así que un clip con mucho detalle fino o subtítulos chicos se lee mal en el tubo y mejor en `t9` o `plano`.

## Alerta

`{"tipo": "pantalla", "clase": "alerta", "valor": "ALERTA", "lineas": [...], "nota": "...", "pulso": 12}`: el fósforo vira a rojo (#cd1c16, el rojo medido en las pantallas de referencia), la banda con `valor` alterna entre llena e inversa cada `pulso` cuadros, los dos bancos de focos suben a toda luz con cada pulso, la sala se tiñe de rojo (en `t6`, `t7`, `t8`, `t2`) y suena un zumbador grave de dos tonos (evento `alarma`, −9 dB). Hasta 3 `lineas` centradas que entran una por una. En `plano` no hay sala que teñir: solo cambia la pantalla. Ejemplo: `scripts/clips/clip-alerta-incursion.json` (aula, pupitre, pantalla completa y la otra Tierra en el cielo).

Es una alerta propia: no usa la línea que se ramifica, ni su tabla, ni textos o rótulos de la serie.
