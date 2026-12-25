---
name: look-duotono-por-plano
description: Úsala para etalonar por código cada plano de un video de corte rápido con mapas de degradado (azul petróleo y crema, ámbar, granate, blanco y negro de archivo), viñeta fuerte y acabado final, o para corregir un video que se ve plano o con looks que no pegan entre sí; sirve igual en 16:9 y 9:16.
---

# Look duotono por plano

El color se decide **plano por plano**, no con un LUT global. Lo que une al video es el acabado (viñeta, negros, tope de luces), no el tono. Medido en `DgseSddIpQy`.

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 kit/material.py examples/hipercorte_tecnicas`. La carta, la tabla y el satélite ya vienen; los clips de Coverr se bajan porque su licencia no permite repartirlos sueltos.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/hipercorte_tecnicas` debe terminar en «Todo listo».
4. **Parte del ejemplo de esta skill**: `examples/hipercorte_tecnicas/edl_duotono_169.json` y `edl_duotono_916.json`; los escribe `build_edl.py --cual duotono`. Cambia material, textos y tiempos; deja tamaños y curvas.
5. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12 --escala 0.4`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

## El ejemplo, plano por plano (9.8 s)

«El mar no tiene color… el color se lo pone la luz». Cada hora es una tinta y el texto la nombra: la técnica es el tema.

| Segundo | Texto | Look (en `build_edl.py`) | Recurso |
|---|---|---|---|
| 0.0 | El mar no tiene color | Cinco tintas en una sola ola | `ht_franjas` |
| 1.5 | a las cinco, tinta | `TINTA` | Exposición que sube (`gain`) |
| 2.6 | a las seis, cobre | `COBRE` | Negativo de 1 cuadro y cola quemada |
| 3.8 | a las nueve, petróleo | `PETROLEO` | Corte seco |
| 4.8 | al mediodía, hueso | `HUESO` | Losetas `swap`; el texto pasa a negro |
| 5.9 | con tormenta, verde | `FOSFORO` | Negativo de 1 cuadro |
| 7.0 | (sin texto) | Tres alternadas | `flicker` a 12 fps |
| 7.5 | El color se lo pone | `PIEL` al 46 % | Blanco y negativo |
| 8.3 | la luz | `GRANATE` | Silueta y fundido |

**Receta de una tinta propia**: cuatro o cinco paradas, de casi negro teñido a una luz crema, nunca blanco puro. `mix` 0.80–0.95 en paisajes y 0.45 si hay piel.

**Dos planos por tinta**: el primero dice la hora y el segundo, el color. Alinea el horizonte de casi todos cerca del 40 % del alto; así el ojo compara solo el color.

### Varias tintas en un cuadro: `ht_franjas`

```json
{"src": "src/ola.mp4", "dur": 36, "look": "none",
 "post": [{"type": "ht_franjas", "pre": true, "looks": [TINTA, COBRE, PETROLEO],
           "claves": [{"f": 0, "w": [1, 1, 1]}, {"f": 24, "w": [1.6, 1, 0.8]}, {"f": 34, "w": [1, 0, 0], "ease": "in"}]}]}
```
Cada `w` es el peso de una franja; la que se queda con todo llena el cuadro y se corta a un plano de esa misma tinta. `looks` lleva los objetos completos de cada look (aquí van abreviados).

## Reglas

1. Negros aplastados: `#000000`–`#01080a`. Las luces del material se topan en `#bcbabc`–`#d0ced0`; solo el subtítulo y los destellos llegan a blanco (`finish.cap` 0.84).
2. Base: sombras y medios hacia azul petróleo, luces hacia crema.
3. La piel de entrevistas conserva su tono cálido: mezcla el look al 70 % (`night`), no al 100 %.
4. Los planos de acento rompen el look a propósito (granate, ámbar, verde, negativo). Uno cada 8–10 s.
5. Viñeta en todos los planos: esquinas al 45–80 % de la luminancia del centro; plana hasta r≈0.55.
6. Grano: casi nada (medido <1 de desviación en zonas lisas). No tapes con textura; usa profundidad de campo y viñeta.
7. Franja cromática de 1–5 px solo en los bordes (radial), no en todo el cuadro.

## Looks del motor

| Look | Paradas (sombra → luz) | Úsalo en |
|---|---|---|
| `teal` | `#04070b` `#0e3a4d` `#3f93ad` `#d6ecef` | Material general, cielos, humo, tecnología |
| `cream` | `#0a0b0a` `#5b574c` `#bdb6a3` `#f0ead9` | Papel, billetes, nubes claras, retratos antiguos |
| `night` | `#020305` `#18242c` `#7b8a8c` `#e4e6df` (70 %) | Entrevistas, interiores |
| `rocket` | `#090308` `#574838` `#b4ac97` `#ffd890` (55 %) | Despegues, fuego a hora dorada |
| `amber` | `#070403` `#7a3a12` `#e39a3c` `#fff0cf` | Fuego cerrado, luz de tungsteno |
| `maroon` | `#550c27` `#935428` `#d8c49a` | Siluetas (añade desenfoque de ~6 px para formas planas) |
| `tealwall` | `#010206` `#032527` `#296b6a` `#4f968e` `#b1afa0` | Muros de capturas de pantalla |
| `bw` | blanco y negro de alto contraste | Archivo; combínalo con `fx.barrel` 0.15 |
| `sepia` | `#0c0a08` `#797366` `#d9cfb8` | Manuscritos fuera de tarjeta |
| `green` | `#020604` `#1c7a55` `#c9f5dc` | Pantallas, datos |
| `ailab` | `#050505` `#8a3a06` `#ff7a1a` `#fff3e6` | Piezas de marca AI Lab School |

Look a medida en el EDL: `"look": {"stops": [[0,"#010206"],[0.5,"#296b6a"],[1,"#b1afa0"]], "mix": 1, "gamma": 1}`.

## Recursos de color que se mueven

| Recurso | Valor | EDL |
|---|---|---|
| Parpadeo de duotono en material a pasos | Cada imagen 2 cuadros (12 fps) y el look alterna crema ↔ cian puro por paso | `"hold": 2, "fx": {"flicker": ["cream","teal"]}` |
| Rampa de exposición | Luminancia ×2 en 12 cuadros | `"fx": {"gain": [0.3, 1.0]}` |
| Cola sobreexpuesta | 2 últimos cuadros levantados a blanco, luego corte a oscuro | `"fx": {"blowout": 2}` |
| Parpadeo de archivo | ±9 % de exposición en fotos antiguas | `gain` con valores cercanos por plano corto |
| Negativo | Ver `transiciones-de-impacto` | `accent`, `inv_head`, `inv_tail` |

## Acabado (`finish`)

`{"vignette": 0.5, "grain": 0.035, "bloom": 0.25, "soft": 0.5, "ca": 0.0022, "cap": 0.84}`. Las tarjetas negras de marca van con `"clean": true`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/look-duotono-por-plano.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos de `edl_duotono_169.json`; abajo, los mismos en `edl_duotono_916.json`. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El color no depende del formato: los mismos `look`, `finish` y recursos sirven con `"w": 1920, "h": 1080` y con `"w": 1080, "h": 1920` (o `"formato": "9:16"`; en los ejemplos, `build_edl.py --formato 9:16`). Ten en cuenta al pasar a vertical:

- **Viñeta:** es elíptica y se ajusta al cuadro; en 9:16 oscurece más arriba y abajo que a los lados. Si tapa texto en el tercio inferior baja `finish.vignette` de 0.5 a 0.4.
- **Grano, brillo y suavizado** (`grain`, `bloom`, `soft`) se calculan en píxeles: mismo aspecto en 1080 de lado corto.
- **Aberración** (`ca` 0.0022) es radial: 2–4 px en las orillas largas; en vertical se nota en el borde superior e inferior.
- **Líneas de barrido** (`fx.scan`, `finish.scanlines`) siguen horizontales con el mismo periodo.
- **Banda de luz** (`gfx band`): `y0`/`y1`/`thick` son fracción del alto; en 9:16 usa `thick` 0.07 para la misma banda de ~130 px.
- **Material 16:9 recortado a 9:16:** queda ampliado 3.16×, así que el grano y la compresión del archivo se ven más; conviene `fx.dof` suave o `look` con `mix` 1 para taparlos.
- La comprobación es la misma, sobre cuadros del formato de entrega.

## Qué cambió en esta versión
- Ejemplo propio con clips modernos a color; antes mostraba cuadros de la demo en blanco y negro.
- Siete tintas medidas para tomas claras y oscuras, y `ht_franjas` para presentar varias a la vez.
- `ht_lente` suaviza orillas y da halo a las luces; `ht_sombra` baja una orilla que estorba.

## Errores ya vistos
- Subtítulo blanco sobre una tinta clara: usa un `title` en `#15120d` y deja al sujeto fuera del centro.
- Persona detrás de la palabra: córrela a un tercio o ponla arriba del texto con `cam`.
- Luces amarillas: la última parada va a crema rosada (`#f6e1cc`), no a amarillo.

## Cómo comprobar

Saca 8 cuadros con `--still`, mide el promedio de las esquinas contra el centro (debe caer 20–55 %) y que ningún píxel del material pase de ~215. Si un plano se ve lavado, baja `mix` del look o sube `gamma`.
