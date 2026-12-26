---
name: video-ensayo-perfil-biografico
description: "Úsala para editar por código un video-ensayo de perfil (una persona, un oficio o una idea) con cortes rápidos y subtítulo de 1 a 3 palabras con halo que cambia con la voz: ráfaga de apertura, título rojo gigante, ficha sobre blanco con haz de luz, virados por plano, apagón a negro y mosaico que se arma; trae también collage, billetes, carta y logo de luz. En 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Video-ensayo «perfil»

Estilo medido cuadro por cuadro en un reel de referencia (Instagram De9yb6rMm2s: 82.7 s, 16:9, 24 cuadros/s) y puesto en una pieza propia de 21.5 s: **«El del contrabajo»**. *Mira a la banda. Ves a la cantante, al del sax, al del piano, al de atrás. Pero hay uno que nadie voltea a ver. Toca el contrabajo. No lleva la melodía. No tiene el solo. Nadie tararea su parte. Haz una prueba: quítalo. El piano suena solo. La voz flota. El ritmo pierde el piso. Regresa y todo cae en su lugar. En cada equipo hay uno así. No sale en la foto. Sostiene todo. Voltea a verlo.*

**La idea**: un perfil no es una lista de datos, es **una pregunta sobre alguien**. Aquí: ¿qué pasa si lo quitas? Todo el montaje existe para contestarla: primero lo escondes entre los demás, luego lo nombras, luego apagas su luz y dejas que se note el hueco.

> **Lo que hace que se vea caro**: las 22 tomas son del **mismo rodaje**. Misma sala, misma gente, misma luz. Prefiere un solo rodaje con muchos ángulos a veinte clips bonitos de lugares distintos.

Solo cubre lo visual. La voz y el sonido van aparte; los cuadros de `caps` salen de los tiempos de la voz (`palabras.json`).

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y te lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/perfil_biografico`. Son 22 cortes de Mixkit con licencia «Free»; se pueden usar dentro de un video pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/perfil_biografico`. Debe terminar en «Todo listo».
4. **Con tu propio contenido**: copia `build_edl.py` y cambia clips, segundos de entrada y textos. No cambies tamaños, posiciones ni duraciones: son las medidas del reel.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 8`. El MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| En vertical la persona sale cortada | El encuadre mira al centro de una toma apaisada | Cambia `v = (u, v, escala)` de ese plano: `u` es qué punto de la toma queda al centro |
| El subtítulo cae sobre la cara o la boca | La cara está al centro del cuadro | Ponle `AB` a esa entrada: lo baja a 0.60–0.66; o dale `{"x": …, "y": …}` hacia una zona oscura |
| El blanco no se lee | Hay algo claro detrás (camisa, ventana, metal) | Baja `luz` del plano o recorre el encuadre; no le pongas caja al texto |

## Las escenas del ejemplo

| Seg. | Qué se ve | Texto | Con qué |
|---|---|---|---|
| 0–2.2 | La banda completa y luego cada músico en 8–13 cuadros. Él **sí** sale en los planos, y nadie lo nombra | Mira a la banda. Ves a la cantante, al del sax, al del piano, al de atrás. | `plano()` + `pb_sub` |
| 2.2–4.6 | Una sola toma: la cámara deja a la cantante y llega a él | Pero hay *uno* que nadie voltea a ver. | la misma toma, a 1.55× de velocidad |
| 4.6–5.7 | Negativo de 3 cuadros y título gigante | EL BAJO | `pb_tinte` + `pb_titulo_rojo` |
| 5.7–6.9 | Su ficha sobre blanco, con haz de luz | Toca el contrabajo. | `pb_marco_luz` |
| 6.9–9.5 | Lo que no tiene: voz, solo en rojo, y sus manos | No lleva la melodía. No tiene *el solo.* Nadie tararea su parte. | `plano()` + virado `rojo` |
| 9.5–11.0 | La cantante y él; se le apaga la luz solo a él | Haz una prueba: **quítalo.** | `tc_piso` (16:9) / `luz` .10 (9:16) |
| 11.0–11.5 | Negro, sin nada | | silencio |
| 11.5–14.4 | Los demás, en azul frío; el último texto cae sobre negro | El piano suena solo. La voz flota. El ritmo pierde / el piso. | `look` `FRIO` |
| 14.4–16.2 | Destello, sus manos, y seis ventanas que se llenan empezando por él | Regresa y todo cae **en su lugar.** | `accent` + `pb_mosaico` |
| 16.2–19.3 | Ya no hablamos de música | En cada equipo hay *uno así.* No sale en la foto. Sostiene **todo.** | `plano()` + `pb_marco_luz` |
| 19.3–21.5 | La cámara, por fin, se queda con él | Voltea *a verlo.* | plano de 52 cuadros, funde a negro |

## Reglas medidas

- **Ritmo:** plano mediano de 9 cuadros en el reel. En el ejemplo, 8–14 cuadros en ráfaga; tres descansos largos: la toma que lo descubre (58), la ficha (30) y el final (52).
- **Corte seco** en más del 95 %. Acentos: blanco de 1 cuadro, negativo de 2–4 cuadros, negro con subtítulo. Uno de cada tipo por pieza corta.
- **Subtítulo:** 1–3 palabras, nunca más. Inter Bold, tracking −0.055, em 0.076–0.079 del alto, centro (0.50, 0.471), blanco con halo, sin sombra dura y sin animación. **Cambia con la voz y cruza los cortes sin moverse.**
- **Baja** a 0.60–0.66 cuando la cara está al centro; vuelve a subir en el siguiente plano. Solo dos veces se sale del eje: *al del sax* (el metal lo tapaba) y el cierre, a un lado de su cara.
- ***Cursiva serif*** solo en la palabra que lleva la intención: *uno*, *el solo*, *uno así*, *a verlo*. Cuatro en 21 s. Cuando va sola se pone un poco más grande (0.085 H; 0.047 H en vertical) y con más halo, porque es fina.
- **Palabra grande:** ×2.35, una cada 6–10 s: *quítalo*, *en su lugar*, *todo*. Leídas solas cuentan la pieza.
- **Título gigante:** una palabra o dos cortas, 0.84 del ancho × 0.50 del alto, rojo parejo (`"plano": true`, `#dd1119`), sin sombra ni degradado, sobre plano oscurecido, 23 cuadros. Una vez por video.
- **Un solo revelado** (`CALIDO`) y su contrario (`FRIO`) para una sola cosa: cuando él no está. Si usas el azul en otro lado, deja de significar algo.
- **Que mande un solo color:** el vestido azul va 25 % menos saturado y los planos generales, menos nítidos (`suave`): la nitidez de cámara se siente a video, no a cine.
- **Marcas en la toma** (bombo, guantes, ropa): desenfócalas con `marca=`.
- **Virado = un plano, no una escena.** Negativo 3 cuadros, rojo 11.
- **Ficha con haz de luz:** foto al 60 % × 60 % sobre blanco con dos cuñas grises fijas. Llega a 1.18× y se asienta en 8 cuadros.
- **Persona de archivo = sin nombre.** Di qué hace, no quién es, y no le pongas palabras en la boca.

## Técnicas → función

| Técnica | Registro | Clave | ¿En el ejemplo? |
|---|---|---|---|
| Subtítulo con halo, cursiva, grande, negro | GFX | `pb_sub` | sí |
| Título gigante | GFX | `pb_titulo_rojo` | sí |
| Virados negativo cian / rojo / verde / bar / azul | POST | `pb_tinte` (`pre: true`) | sí |
| Ficha sobre blanco con haz de luz (foto o video; `foco` = a qué punto mira) | SHOTS | `pb_marco_luz` | sí |
| Mosaico que se destapa | SHOTS | `pb_mosaico` | sí |
| Menos nitidez, azules callados y marcas desenfocadas | POST | `pb_limpia` (`pre: true`) | sí |
| Pantalla de tubo | POST | `pb_tv` | no |
| Columnas de tarjetas · fotocopia ruidosa · palabra sola sobre blanco | SHOTS | `pb_columnas` · `pb_textura` · `pb_palabra` | no |
| Collage sobre verde · billetes · carta · logo de rombos de luz | SHOTS | `pb_collage` · `pb_billete` · `pb_carta` · `pb_logo` | no |

Las que no salen en el ejemplo siguen en el kit y se piden igual. Úsalas solo si tu historia las necesita: un ejemplo que enseña todo no cuenta nada. Parámetros y JSON de cada una: `references/escenas.md`.

## Receta

1. **Encuentra la pregunta.** «¿Quién fue?» no sirve; «¿qué pasa si no está?» sí. Escríbela y no la pongas en pantalla.
2. **Guion** de 55–65 palabras para 20 s, en frases de 1–3 palabras por golpe. Marca tres palabras grandes y cuatro cursivas.
3. **Material:** un solo rodaje con ángulos variados: 1 general, 1 toma donde la cámara descubre al personaje, 3–4 de los demás, 5–6 de él (cara, manos, cuerpo entero, contrapicado) y 1 larga para el final.
4. **EDL:** en `build_edl.py`, `plano(clip, dur, entrada, h, v, subs)`: `h` y `v` son `(u, v, escala)`, el punto de la toma al que mira cada formato. Los subtítulos llevan cuadros locales; el global se arma solo.
5. **Orden:** todos → él escondido → título → ficha → lo que no tiene → la prueba → negro → sin él → vuelve → lo que significa → él.
6. **Hoja de cuadros en los dos formatos** y corrige ahí. Luego el render.

```bash
cd scripts/examples/perfil_biografico
python3 build_edl.py                   # edl.json (16:9) y edl_ailab.json (9:16, acento naranja)
python3 build_edl.py --formato 9:16    # edl_916.json
python3 build_edl.py --formato 16:9    # edl_ailab_169.json
python3 ../../kit/proedit.py edl.json salida.mp4
```

## Errores comunes

- Clips de lugares distintos: se nota en dos cortes. Un solo rodaje.
- Usar las trece técnicas en 20 s: se vuelve muestrario.
- Subtítulo de cuatro palabras o más, o que brinca de lugar en cada corte.
- Cursiva sobre fondo movido: es fina y se pierde; ponla donde haya mancha oscura.
- Título en rojo puro de orilla a orilla: apágalo un paso y deja ver la toma detrás.
- Clips de Mixkit que solo existen en 720p: casi siempre son de licencia restringida (uso personal).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/video-ensayo-perfil-biografico.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos en 16:9; abajo, los mismos en 9:16. Mismos cortes y tiempos; encuadre propio en cada plano.

| Valor (fracción del alto salvo nota) | 16:9 | 9:16 |
|---|---|---|
| `pb_sub` `size` (em) | .076 | .038 (≈ .068 del ancho) |
| Subtítulo bajo (`AB`) | y .66 | y .60 |
| `pb_titulo_rojo` `w` × `alto` | .84 × .50 | .88 × .22 |
| `pb_marco_luz` `rect` y haz | [.20, .22, .80, .825], cuñas en diagonal | [.09, .30, .91, .66], cuñas arriba y abajo |
| `pb_mosaico` `cols`×`rows` | 3×2 | 2×3 |
| «quítalo» | la luz se va del lado derecho y la palabra ocupa su lugar | se apaga todo el plano, que ya lo tenía a él solo |
| `pb_palabra` `size` · `pb_billete` `zoom` | .172 · [1.7, 2.9] | .085 · [3.2, 5.0] |
| `pb_collage` `alto` · `pb_logo` `escala` | .92 · .70 | .56 · .50 |

El subtítulo se acota a 0.055–0.085 del lado corto y se reduce si pasa de 0.92 del ancho; el título no se deforma más de 0.9–1.7×.

## Versión AI Lab School

`edl_ailab.json` (9:16) y `edl_ailab_169.json` (16:9): misma pieza con Montserrat ExtraBold, palabra grande y título en naranja, y sin virado rojo.

## Qué cambió en esta versión

Antes el ejemplo juntaba película de 1947, retratos pintados, billetes, carta y logo para enseñar todas las técnicas. Ahora es una historia con principio y fin, filmada en un solo lugar. Son nuevos `foco` en `pb_marco_luz` (a qué punto de la toma mira la ficha), `pb_limpia` y el título `plano`. Lo que ya existía conserva sus valores por omisión y el material anterior sigue en la carpeta.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la foto sobre blanco; después, metraje de archivo a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** Su línea, en tres fechas.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "1972", "texto": "Hijo de *nadie* famoso"}, {"cuando": "1995", "texto": "Lo despiden"}, {"cuando": "2008", "texto": "Lo *contratan* de vuelta"}], "piel": "video-ensayo-perfil-biografico"}
   ```
2. **Comparación.** Lo que valía contra lo que vale.
   ```json
   {"pieza": "comparacion", "dur": 84, "a": {"valor": 50, "sufijo": " USD", "texto": "la primera venta"}, "b": {"valor": 2, "sufijo": " M", "texto": "la última"}, "piel": "video-ensayo-perfil-biografico"}
   ```
3. **Cita.** Lo que dijo, con su retrato.
   ```json
   {"pieza": "cita", "dur": 90, "texto": "Me fui *antes* de que me corrieran.", "autor": "Nombre", "cargo": "entrevista", "piel": "video-ensayo-perfil-biografico"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "video-ensayo-perfil-biografico", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua video-ensayo-perfil-biografico
python3 scripts/kit/bloques.py --combina video-ensayo-perfil-biografico
```

- **Pega directo con**: `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico`, `siluetas-alto-contraste`, `cabeza-parlante-texto-lateral-tv`.
- **Con puente**: `montaje-palabra-centrada-viaje`, `montaje-biografia-texto-grande`, `comparativa-boceto-final`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
