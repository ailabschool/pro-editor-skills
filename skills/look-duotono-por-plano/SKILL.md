---
name: look-duotono-por-plano
description: Úsala para etalonar por código cada plano de un video de corte rápido con mapas de degradado (azul petróleo y crema, ámbar, granate, blanco y negro de archivo), viñeta fuerte y acabado final, o para corregir un video que se ve plano o con looks que no pegan entre sí.
---

# Look duotono por plano

El color se decide **plano por plano**, no con un LUT global. Lo que une al video es el acabado (viñeta, negros, tope de luces), no el tono. Medido en `DgseSddIpQy`.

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

## Cómo comprobar

Saca 8 cuadros con `--still`, mide el promedio de las esquinas contra el centro (debe caer 20–55 %) y que ningún píxel del material pase de ~215. Si un plano se ve lavado, baja `mix` del look o sube `gamma`.
