---
name: transicion-rectangulos-revelado
description: "Úsala para editar por código la transición «revelado por rectángulos» de los edits rápidos: la toma siguiente se asoma por ventanas de borde duro que saltan, se suman o se multiplican sobre lo que importa (un ojo, una mano, una visera) hasta cubrir, con la anterior de marco y un golpe de alternancias al final; para deporte, danza, moto, música o presentar a alguien; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Transición «revelado por rectángulos»

La toma B no entra por corte. Se asoma por **rectángulos de borde duro** encima de la toma A; cada rectángulo es una ventana a
B, que sigue corriendo debajo. La ventana salta de sitio o suma bloques cada 2 a 6 cuadros, a ratos se apaga, y al final B
queda «casi completa» (encogida, con A de marco) y las dos se alternan de golpe. El corte a la siguiente pareja es seco.

Medida cuadro por cuadro en un edit de referencia (16.4 s, 392 cuadros a 24 fps). El original es animación; aquí la técnica
está puesta sobre **tomas filmadas**, que es como la vas a usar.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/transicion-rectangulos-revelado.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Lo que hace que se vea de editor profesional

1. **Las dos tomas comparten encuadre.** Cara sobre casco, espalda sobre espalda, manos sobre manos, brazos abiertos sobre
   brazos abiertos. Cuando los ojos de A y de B caen en el mismo lugar, cada ventana arma una cara hecha de dos personas.
   Si no comparten encuadre, la técnica se vuelve un collage.
2. **Las dos tomas chocan en color o en luz**: coral contra azul, silueta negra contra rojo, rosa contra guinda.
3. **La ventana es un encuadre, no un adorno**: va sobre el ojo, el puño, la boca, la luz trasera. Nunca en el centro porque sí.
4. **Cada pareja usa otro patrón.** Nunca dos iguales seguidos.
5. **Una idea.** En el ejemplo, A es «una» y B es «la otra»: dos versiones de la misma persona. La transición cuenta eso.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/rectangulos_revelado`. Son 19 cortes
   de 1 a 3 segundos de Mixkit; su licencia permite usarlos dentro de un video, pero no repartirlos sueltos, por eso no vienen.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/rectangulos_revelado`.
   Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo.
4. **Con tus tomas**: copia `build_edl.py` y cambia los clips, la cámara (`cam`) y las ventanas. No cambies cuánto dura cada
   estado, el tamaño del marco ni el largo del golpe final: son las medidas del video de referencia.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 4`.
6. **Mide los destellos** antes de publicar: `python3 scripts/kit/destellos.py tu_edl.json` (ver «Destellos»).

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | Mixkit no permite repartir el clip | corre `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| Parece collage | A y B no comparten encuadre | mueve `cam.x`, `cam.y` y `cam.s` de B hasta que ojos u hombros caigan en el mismo punto |
| La ventana enseña un pedazo vacío | la pusiste por simetría | mira B sola en ese cuadro y pon la ventana sobre lo que importa |
| Se ve de banco de video | cada clip trae su color | dales `tono` y `look` de una misma familia (abajo) |
| `destellos.py` marca FALLA | muchas alternancias entre una toma clara y una oscura | quita una ida y vuelta, o acércales la luz |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/rr_rectangulos_revelado.py`: escena `rr_revelado`, transición `rr_rectangulos`, gráfico `rr_hud`, post `rr_glitch` |
| Ejemplo «Las dos» y su versión de marca | `scripts/examples/rectangulos_revelado/build_edl.py` (+ `material.json`, `CREDITS.md`) |
| Mediciones y fichas | `references/analisis.md` (línea de tiempo del reel), `references/escenas.md` |

```bash
cd scripts/examples/rectangulos_revelado
python3 build_edl.py                       # edl.json (9:16) y edl_ailab.json
python3 build_edl.py --formato 16:9        # edl_169.json y edl_ailab_169.json
python3 ../../kit/proedit.py edl_169.json --still 204 prueba.png
python3 ../../kit/proedit.py edl_169.json salida.mp4        # 17.5 s, sin texto en pantalla
```

## Reglas medidas (no las cambies sin motivo)

| Regla | Valor |
|---|---|
| Borde de la ventana | **duro**: sin difuminado, sin marco, sin sombra, sin desfase de color |
| Marco | es la toma A asomando: B casi completa ocupa **0.051–0.949** del cuadro (89.8 %); variantes 84 % y 97 % |
| Registro | la ventana enseña el trozo de B que quedará ahí al final. Excepción: tiras y retratos chicos **reencuadran** (`"de"`) |
| Cada estado dura | 1 a 8 cuadros; lo normal **3 o 4** (a 24 fps). Nunca animes el tamaño: la ventana cambia por corte |
| A limpia antes de la primera ventana | 2 a 9 cuadros |
| Revelado completo | 18 a 33 cuadros desde la primera ventana hasta B casi completa |
| Apagones | 1 a 6 cuadros de A sola en medio del revelado |
| Golpe final | alternancias A/B de **1 cuadro**. El original llega a 13; aquí **máximo 5** (ver «Destellos») |
| Brinco | en su primer cuadro la ventana puede ir corrida 0.01–0.05 del ancho (`dx`) |
| Golpe de zoom | A salta de escala ×1.1–1.35 al cambiar de ventana (`za`); la cámara, por lo demás, lleva un solo empuje de 3 % |
| Giro | solo como remate: recuadro 0.55 × 0.86 girado **33.5°**, con el contenido girado |
| Grano | ventanas de B 0.08–0.14; A limpia |
| Cada pareja | 1.4 a 2.2 s; 8 a 10 parejas en 16–18 s |
| Texto | ninguno. La voz o la música cuentan; la imagen no se rotula |

## Etalonaje para tomas filmadas

Clips de rodajes distintos parecen del mismo editor cuando comparten negros, saturación y caída de luz. Va por toma (`a`, `b`):

| Clave | Qué hace | Valores que se ven bien |
|---|---|---|
| `"tono": {"negro", "blanco", "gamma", "sat"}` | niveles, medios y saturación | negro .02–.10 · blanco .85–.98 · gamma 0.95 de noche, 1.2–1.45 en fondos claros de estudio · sat .85–1.1 |
| `"tono": {"luz": {"x", "y", "r", "hasta", "caida", "orilla"}}` | la luz tiene un centro y cae a un color oscuro en las orillas: un fondo liso deja de verse plano | `r` .30–.40, `caida` .85–.95, `orilla` un tono hondo del mismo color (`#4a0c16` para coral, `#3a2a66` para violeta) |
| `"tono": {"halo": {"k", "umbral", "color"}}` | neón y disco encendido sangran luz, sin ablandar la orilla de la ventana | `k` .3–.55, `umbral` 190–200 |
| `"look": {"stops": [...], "mix": .4–.6}` | empuja el color hacia una tinta con negros de verdad | nunca `mix` 1 en piel, salvo versión a dos tintas |
| `"respeta": "rojo"` | deja vivo ese color debajo del look | la luz trasera de la moto en una calle azul |
| `"tapa": [{"p": [[seg, x, y], …], "w", "h", "g"}]` | borra una marca chica que sale en la toma, siguiéndola | `w` y `h` en anchos de toma; `g` un poco más que el grosor de la letra |

Lo que lo echa a perder: rojo, azul o rosa puros de lado a lado; blancos quemados sin caída; saturación arriba de 1.15.

## Técnicas → EDL

Plano: `{"scene": "rr_revelado", "dur": N, "a": {toma}, "b": {toma, "inset": [...], "grano": .1}, "pasos": [...]}`.
Una toma es un plano normal del motor (`src`, `in`, `speed`, `flip`, `cam`, `look`) más las claves de arriba, `"negativo"`, `"caja"`,
`"lavado"`, `"neon"`, `"toon"`. Las coordenadas van en fracción del cuadro; `f` es el cuadro local. Cada paso reemplaza al anterior.

| Técnica | Paso / clave |
|---|---|
| Ventana registrada | `{"f": 7, "rects": [[x0, y0, x1, y1]]}` |
| Varias ventanas / acumulación | `"rects": [r1, r2, …]` en un mismo paso |
| Apagón (A sola) | `{"f": 28}` |
| B casi completa | `{"f": 40, "b": true}` (usa `b.inset`) |
| Golpe final | `golpe(47)` en `build_edl.py`: 5 pasos de 1 cuadro alternando `{}` y `{"b": true}` |
| Ventana reencuadrada | `{"r": [x0,y0,x1,y1], "de": [u0,v0,u1,v1]}` (cuida que tengan la misma proporción en pixeles) |
| **Ventana a otro instante** | `{"r": […], "t": 1.25, "de": […]}`: B congelada en ese segundo. Con la misma toma en A y en B sale una cronofotografía |
| Recuadro girado | `{"c": [cx, cy], "w": .55, "h": .86, "rz": 33.5, "de": [.16, .06, .80, 1]}` |
| Brinco de un cuadro | `"dx": [.04, 0]` en el paso |
| Golpe de zoom en A / en B | `"za": {"s": 1.2, "x": 0, "y": .05}` · `"zb": {…}` |
| A que se enciende | `"gan": 1.2 … 1.9` por paso |
| Insertos de 1 a 7 cuadros en ventana 4:3 | plano sin `pasos` con `"caja": {"ar": 1.333, "fondo": "#1c1c1e"}` (en vertical, mejor a cuadro lleno) |
| Patrones automáticos | `"pasos": {"auto": "acumula" · "salta" · "tiras" · "cajas", "inicio": 8, "cuadros": 26, "paso": 3, "estrobo": 4, "semilla": 1}` |
| Como transición entre dos planos cualesquiera | en el plano entrante: `"tin": {"type": "rr_rectangulos", "frames": 18, "patron": "acumula", "paso": 3, "estrobo": 4}` |
| Franja apaisada sobre negro (como el reel) | `"franja": {"ar": 1.776}`. Con tomas filmadas conviene llenar el cuadro |

## Los nueve patrones del ejemplo

| # | Pareja | Patrón | Qué se ve |
|---|---|---|---|
| 1 | cara / casco | salta | un ojo, el otro, los dos, la boca, la tira de la mirada, apagones, golpe |
| 2 | espalda / espalda | acumula | primero la luz trasera, luego la espalda entera, luego la calle |
| 3 | manos / guante | L | retrato chico reencuadrado que se alarga, salta, se ensancha y dobla |
| 4 | casco a oscuras / cara | se enciende | tira de la mirada, cuatro cuadros, el casco gana luz en cada paso |
| 5 | silueta / la misma en rojo | por ventanas | los ojos aparecen dentro de la silueta; las dos abren los brazos a la vez |
| 6 | — | insertos | tablero, cara y un cuadro de calle; en 16:9 van en ventana 4:3 sobre gris |
| 7 | giro / otros instantes | cajas | cajas chicas que parpadean y pedazos que se cierran en tira de película |
| 8 | bailarina / motociclista | columna | el casco cae justo donde estaba la cabeza; se apaga y vuelve |
| 9 | calle / cara | tiras y giro | la mirada en tiras que suben y bajan, recuadro girado, golpe |
| 10 | casco + ojos | cierre | la mirada de una en la visera de la otra |

## Receta

1. **Escribe la idea en pares** («una… / la otra…», antes / después, calma / golpe). Una frase corta por pareja.
2. **Junta las tomas por encuadre**, no por tema. Dos series del mismo rodaje bastan: dan continuidad.
3. **Etalona** cada toma con `tono` + `look` y mira A y B juntas: ¿parecen del mismo día?
4. **Alinea**: con `--still` en el cuadro donde entra cada ventana, mueve `cam` de B hasta que caiga sobre A.
5. **Coloca las ventanas** sobre ojos, manos y luces. Empieza con un patrón `auto` y pásalo a mano.
6. **Mide destellos**, revisa la hoja de los dos formatos y renderiza una vez.

## Destellos (léelo antes de publicar)

Este estilo alterna tomas claras y oscuras y puede lastimar a personas fotosensibles. El video de referencia llega a 13
alternancias seguidas; en un cuadro completo eso es peligroso. Aquí el golpe final es de **5 cuadros como máximo** y ninguna
versión del ejemplo pasa de **3 destellos en un segundo**. `python3 scripts/kit/destellos.py` lo mide en un EDL o en un MP4
(cambio de luz de 10 % o más en una cuarta parte del cuadro, regla de WCAG 2.2). Si marca FALLA: quita una ida y vuelta,
baja la toma clara con `gamma`, o deja que la alternancia ocurra dentro de una ventana y no a cuadro completo. Pon un aviso
al inicio si tu pieza se proyecta en sala.

## Errores comunes

- Repetir el mismo patrón en todas las parejas: se nota a la tercera.
- Animar el tamaño de la ventana. Siempre cambia por corte.
- Marcos, sombras o contornos en la ventana: la abaratan.
- Tomas quietas en A y en B: al menos una debe moverse.
- Ventanas grises o de otro color sobre un fondo de color: se leen como calcomanías. Tíñelas hacia el fondo.
- Sonrisas a cámara de banco de imágenes.

## QA

- Ampliar un borde de ventana ×3: debe ser un escalón de 1 px, sin halo ni sombra.
- La ventana registrada no salta de contenido al pasar a B completa (mismo trozo, mismo sitio).
- Ningún estado dura más de 8 cuadros salvo la A inicial y la B final.
- Sin marcas legibles en cascos, ropa o pantallas (`tapa`).
- `python3 scripts/kit/destellos.py` dentro del límite en los dos formatos.

## Formatos: 16:9 y 9:16

En la lámina de arriba: seis momentos en 16:9 y seis en 9:16. No es un recorte: `escenas_h()` y `escenas_v()` son dos montajes.

- **Vertical**: caras más cerca, ventanas más altas que anchas, tiras de lado a lado (`0` a `1`), marco 0.055 × 0.035, insertos a cuadro lleno. Donde existe, usa toma vertical de origen (cara, mano, silueta, busto).
- **Horizontal**: columnas y bloques; la tira final del giro lleva cinco instantes en vez de tres.
- Los rectángulos, `inset` y `de` son fracción del cuadro: si copias unos de un formato al otro, vuelve a mirarlos sobre la toma.

## Versión AI Lab School

`edl_ailab.json` y `edl_ailab_169.json` (función `ailab()`), 11.4 s: las mismas tomas a dos tintas, «una» en plata y «la otra» en
naranja `#ff7a1a`. Montserrat chica abajo a la izquierda: dos renglones en el gancho, la pregunta al final y tarjeta negra con
«Comenta «IA» y sigue a AI Lab School». El resto va sin texto.

## Qué cambió en esta versión

- Ejemplo nuevo de punta a punta con tomas filmadas; el anterior usaba película de los años 40 con filtro de caricatura.
- Etalonaje por toma (`tono`, `respeta`, `negativo`), borrado de marcas (`tapa`) y ventanas a otro instante (`t`).
- Medidor de destellos en `kit/destellos.py`; el golpe final baja de 13 a 5 cuadros.
- Vertical a cuadro lleno, compuesta aparte. La franja del reel sigue disponible con `franja`.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien plano fijo del personaje; después, la acción a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Presenta al personaje con dato.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 17, "sufijo": "", "texto": "peleas, *cero* huidas", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "transicion-rectangulos-revelado"}
   ```
2. **Comparación.** Contra quién va.
   ```json
   {"pieza": "comparacion", "dur": 66, "a": {"valor": 1, "sufijo": "", "texto": "contra"}, "b": {"valor": 20, "sufijo": "", "texto": "rivales"}, "piel": "transicion-rectangulos-revelado"}
   ```
3. **Puente sin palabra.** Encadena otra ventana, sin palabra.
   ```json
   {"puente": "", "dur": 12, "piel": "transicion-rectangulos-revelado"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "transicion-rectangulos-revelado", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua transicion-rectangulos-revelado
python3 scripts/kit/bloques.py --combina transicion-rectangulos-revelado
```

- **Pega directo con**: `recomendacion-dia-n-cartel`, `siluetas-tipografia-experimental`, `kinetic-typography-video-ensayo`, `ai-lab-school`, `subtitulado-luminoso`.
- **Con puente**: `motion-tipografia-retro-editorial`, `comparativa-boceto-final`, `montaje-relleno-fractal`.
- **Evita juntarla con**: `ensayo-cinematico-titular-gotico`, `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
