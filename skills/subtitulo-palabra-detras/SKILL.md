---
name: subtitulo-palabra-detras
description: "Úsala para poner por código un subtítulo de UNA palabra en mayúsculas al centro que cambia con cada palabra de la voz (palabras.json de faster-whisper) y queda detrás de la persona filmada: fusión por diferencia medida en el reel más recorte real con MediaPipe, luz de penumbra que separa cuerpo y fondo, parpadeo entre dos tomas y final en que se apaga la luz, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtítulo «palabra detrás»

Una sola palabra, grande y gris metálica, al centro. Cambia en seco con la voz y la persona se le atraviesa: el brazo, la cuerda o la barra
pasan por delante de las letras. Estilo medido cuadro por cuadro en un reel de referencia (29 s, gimnasio en penumbra) y llevado a una pieza
propia de 20 s, «Aquí no te haces fuerte»: un hombre entrena solo de noche, en 17 tomas del mismo rodaje.

| Medido en el video completo | Reel | Ejemplo 16:9 | Ejemplo 9:16 |
|---|---|---|---|
| Cambios de plano por segundo | 0.82 | 1.25 | 1.10 |
| Cuadros casi quietos | 23 % | 11 % | 15 % |
| Luz media (0–255) | 23 | 26 | 27 |
| Contraste | 34 | 38 | 38 |
| Saturación | 135 | 125 | 124 |

Solo visual: no trae voz ni audio. Las mediciones completas están en `references/analisis.md` y `references/escenas.md`.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (16 MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: si falta una, el motor se detiene y te lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/palabra_detras`. Son cortes cortos de Mixkit: se pueden usar dentro de un video, pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/palabra_detras` debe terminar en «Todo listo».
4. **Con tu propio contenido**: copia `build_edl.py` y cambia `GUION` (o usa tu `palabras.json`), la toma de cada plano y su encuadre. No cambies tamaño, posición ni color de la letra: son las medidas del estilo.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 24`. La primera pasada es lenta (calcula y guarda el recorte en `_cache_pd/`); las siguientes, no.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| La palabra pasa por encima de la persona | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Queda un contorno claro alrededor del cuerpo | El fondo de la toma es más claro que la persona | Se limpia solo (`luz.orilla`); si aún se nota, sube `luz.fondo`: la diferencia entre cuerpo y fondo es lo que lo delata |
| No se lee la palabra | El cuerpo la tapa casi completa | Corre a la persona a un lado con `encuadre.x`; una palabra corta (LUZ, NO) necesita que la mitad del centro esté libre |
| La toma se ve gris o plana | Material de día o con luz pareja | Baja `luz.fondo` a .7; si ni así, cambia de toma: esto vive de la sombra |
| El recorte se come un brazo o agarra una silla | El modelo se confundió | `mate.pone` o `mate.quita` con un polígono, o una `mate.zona` más ceñida |
| El plano se mueve al doble | Pusiste `cam` en vez de `encuadre` | En `pd_toma` la cámara es `encuadre`: el motor volvería a aplicar `cam` encima |

## Qué es el estilo (reglas medidas)

1. **Una palabra a la vez**, en mayúsculas y con sus acentos. No hay otro texto en todo el video.
2. **Letra**: grotesca negra tipo Helvetica (Overused Grotesk 900), mayúscula de **0.116 del alto** en 16:9 y 0.052 en 9:16, siempre del mismo tamaño y siempre al centro (y 0.483 y 0.45). Solo se reduce si no cabe (0.94 y 0.86 del ancho).
3. **Color**: gris claro metálico por **diferencia al 83.5 %**. Sobre negro se lee clara; una lámpara, la cuerda o una pared iluminada la oscurecen y la tiñen, como si estuvieran delante. Sin sombra de texto, sin resplandor, sin contorno.
4. **Entra y sale por corte**, en el cuadro en que empieza la palabra. Sin fundido, sin escala, sin movimiento: no sigue a la cámara.
5. **Ritmo**: 2.8 palabras por segundo mientras hay voz; 1–3 letras duran 5 cuadros y las largas hasta un segundo. En las pausas no hay texto.
6. **La palabra cruza los cortes.** El plano cambia 3 o 4 cuadros después que la palabra: la misma palabra se ve detrás de dos tomas distintas.
7. **La persona manda**: alguien que hace algo con el cuerpo, iluminado, sobre un fondo que cae a negro. Más de la mitad del cuadro está por debajo de 12 de 255.

## La toma, clave por clave (`pd_toma`)

Todo está en `scripts/kit/fx/pd_palabra_detras.py`.

```json
{"scene": "pd_toma", "src": "src/empuja.mp4", "in": 0.3, "dur": 24,
 "encuadre": {"s": [1.14, 1.16], "x": [0.03, 0.03], "y": 0},
 "luz": {"cuerpo": "auto", "fondo": 1.0},
 "mate": {"sombras": 0.6}}
```

| Clave | Qué hace |
|---|---|
| `encuadre` | Escala, posición (fracción del cuadro) y giro de la toma. Corre a la persona a un lado para que la palabra asome por el otro |
| `luz.cuerpo` | `"auto"`: expone cada plano hasta que la piel iluminada llega a la misma claridad, así doce tomas parecen una sola noche. O un número (1 = tal cual) |
| `luz.fondo` | Exposición del fondo. 1 lo hunde casi a negro; .7 para tomas claras; 1.3 si el lugar cuenta algo |
| `luz.mezcla`, `luz.mezcla_cuerpo` | Cuánto manda el tono frío en el fondo (.55) y en el cuerpo (.36): piel con algo de color sobre sombra azul |
| `luz.orilla` | Encendida: a contraluz, quita el contorno claro que deja el fondo en la orilla del recorte. `false` la apaga |
| `luz.apaga_color` | `[18, 95, .25]`: los amarillos y verdes del fondo (vigas, letreros) se quedan a un cuarto para no jalar el ojo |
| `mate.zona` | Caja donde está la persona, en fracción de la toma. Si no la das se busca sola y se queda fija en todo el plano |
| `mate.sombras` | Levanta las sombras solo para el modelo; la imagen no cambia |
| `mate.quita`, `mate.pone` | Polígonos (fracción de la toma) que nunca son persona, o que siempre lo son |
| `mate: false` | Sin recorte: solo la fusión por diferencia, como en el reel |
| `apaga` | Lámparas que se apagan: `[{"desde": 40, "zona": [x0, y0, x1, y1]}, {"desde": 53}]`. Sin zona se va toda la luz |

## La palabra, clave por clave (`pd_palabra`)

```json
{"type": "pd_palabra", "start": 0, "dur": 480, "palabras_json": "palabras.json", "estilo": "original",
 "detras": "persona", "fantasma": 0.24, "sombra": 0.5, "tinte": 0.3,
 "textura": 0.2, "texturas": {"grietas": 1.5}}
```

| Clave | Qué hace |
|---|---|
| `palabras_json` o `palabras` | Lista `{"w", "s", "e"}` en segundos: lo que da faster-whisper con `word_timestamps=True`. También acepta su salida cruda. Quita puntuación y nunca deja dos palabras juntas |
| `estilo` | `"original"` (la del reel), `"ailab"` (Montserrat blanca, clave naranja) u `"original_v1"` (render anterior a dic 2026) |
| `detras` | `"persona"` usa el recorte de `pd_toma` o, sobre cualquier otro plano, lo calcula del cuadro. `false` = solo diferencia |
| `fantasma` | Cuánto se transparenta la palabra a través del cuerpo. .24 deja un eco: el ojo completa la palabra y sigue leyéndose detrás |
| `sombra` | Sombra suave que el cuerpo echa sobre la letra junto a su orilla. Es lo que separa los dos planos |
| `tinte` | Cuánto se tiñe la letra del color contrario al fondo. 1 = la fusión del reel tal cual; .3 = gris parejo aunque la piel sea cálida |
| `textura`, `texturas` | Rayones del metal: `textura` para todas, `texturas` para una palabra concreta. Aquí solo se agrietan GRIETAS y MICROSCÓPICAS: si se agrietan todas, no significa nada |
| `max_tapado` | Tope de tinta que el cuerpo puede tapar (.3 = casi siempre legible, menos profundidad) |
| `"delante": true` en una palabra | Esa va por encima de la persona |
| `claves`, `color_clave` | Palabras en color de acento. En el reel no hay; en la versión AI Lab, una de cada 10 |
| `une_huecos`, `adelanto` | Con voz real, `"une_huecos": 0.25` tapa los huecos diminutos de whisper; `adelanto` corre todo unas centésimas |

## Cómo elegir y encuadrar

- **Busca un rodaje, no clips sueltos**: la misma persona, el mismo lugar y la misma luz en abierto, medio y cerrado. Eso es lo que hace que parezca una película y no un catálogo.
- **Que algo cruce la palabra**: un brazo que sube, una cuerda, alguien que se agacha y se levanta. En «MICROSCÓPICAS» la palabra está libre, la persona sube y la tapa: ese segundo vende el efecto.
- **Descentra a la persona**: que tape de un cuarto a 40 % de la palabra, no más. Si tapa de más, mueve a la persona con `encuadre.x`, nunca el texto. La última palabra del video se ve completa. Con la persona al centro solo aguantan palabras de 8 letras o más.
- **En vertical el torso llena el cuadro**. Usa tomas de cuerpo entero o nativas verticales, o corre a la persona hasta que quede cortada por un lado.
- **Evita**: sonrisa a cámara, ventana quemada detrás de la palabra, camisa blanca al centro y tomas donde la persona no se mueve.

## El montaje

1. **Gancho**: el primer cuadro ya trae palabra y acción a la mitad (la cuerda en el aire). Sirve de portada.
2. **Parpadeo entre dos tomas** (una sola vez, en la palabra que duele): alterna 2, 1, 2, 2, 1, 2 cuadros mientras la palabra se queda quieta. Avisa si tu público es sensible a destellos.
3. **Inserto relámpago**: 5 cuadros de un primer plano a media frase y regreso a la misma toma.
4. **Un plano largo para respirar** (2 s) justo después de la pregunta.
5. **Final**: las lámparas se apagan una por una con la última palabra, la palabra queda sola en lo oscuro medio segundo y negro.

## Receta

1. Guion de 35 a 45 palabras con una idea que contradiga lo que se ve. Voz, y de ahí `palabras.json`; revisa nombres y acentos a mano.
2. Una toma por frase o por palabra importante. Llena `PLANOS` con el encuadre de los dos formatos.
3. Hoja de cuadros: ¿se lee cada palabra?, ¿alguna queda tapada completa? Corre `encuadre.x` hasta que asome.
4. Mira tres cuadros a tamaño real (pelo, manos en movimiento, palabra corta) y solo entonces renderiza.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-palabra-detras.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

```bash
cd scripts/examples/palabra_detras
python3 build_edl.py --formato 16:9          # edl.json        1920×1080
python3 build_edl.py --formato 9:16          # edl_916.json    1080×1920
python3 build_edl.py ailab --formato 9:16    # edl_ailab.json
python3 build_edl.py ailab --formato 16:9    # edl_ailab_169.json
python3 ../../kit/proedit.py edl.json salida.mp4
```

Cada formato tiene su propia toma y su propio encuadre: el vertical usa seis tomas nativas verticales del mismo rodaje. En 9:16 la palabra larga se reduce hasta caber en el área segura (0.07 a 0.93 del ancho).

## Versión AI Lab School

`"estilo": "ailab"`: Montserrat Black blanca, sin textura, y en naranja `#ff7a1a` solo la palabra que carga la idea (aquí ROMPES, PREGUNTA y LUZ). Por sí sola, en vertical sube a y 0.30; en el ejemplo se fija a la altura del original para usar los mismos encuadres. Mismo montaje, mismo recorte.

## Control de calidad

- [ ] La palabra cambia en el cuadro en que empieza la palabra hablada (±1) y desaparece en las pausas.
- [ ] Cada palabra se alcanza a leer sin audio en al menos la mitad de sus cuadros.
- [ ] El recorte no hierve: mira un segundo de brazos en movimiento a tamaño real.
- [ ] Todos los planos parecen de la misma noche: misma claridad de piel, mismo negro.
- [ ] Ninguna palabra pasa de 0.94 del ancho (16:9) o 0.86 (9:16).

## Qué cambió (v3)

- **Ejemplo nuevo**, filmado y a color, en lugar de película de 1947. Guion propio, 25 planos, los dos formatos compuestos por separado.
- **Escena `pd_toma`**: recorte estable de la persona (dos pasadas del modelo, promedio con los cuadros vecinos y orilla pegada a la imagen), luz separada para cuerpo y fondo, exposición automática y lámparas que se apagan.
- **`fantasma`, `sombra`, `tinte` y `texturas`** en `pd_palabra`: la palabra queda detrás de verdad, se sigue leyendo y no se mancha con el color de la piel.
- La letra no cambió: es la v2, medida a ±0.1 px contra el reel (`"estilo": "original"`). `pd_plano` y los estilos anteriores siguen funcionando.

## Límites conocidos

- El recorte es de personas: la cuerda y la barra no tapan la palabra, la oscurecen por la fusión. Se lee como que pasan delante.
- En 9:16 las palabras de 2 o 3 letras (3 cuadros) pueden quedar tapadas por completo; las que cargan la idea, no.
- Con mucho desenfoque de movimiento la orilla de la mano queda suave.
- La tipografía del reel es comercial; Overused Grotesk es la libre más parecida (anchos ±1.5 %).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien persona sentada, con aire a los lados; después, otra escala de la misma persona. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** La frase completa, ya sin la persona.
   ```json
   {"pieza": "cita", "dur": 72, "texto": "Se gana en *silencio*.", "autor": "Tu nombre", "cargo": "", "piel": "subtitulo-palabra-detras"}
   ```
2. **Dato.** El dato detrás del que venía hablando.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 5, "sufijo": "", "texto": "de la *mañana*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "subtitulo-palabra-detras"}
   ```
3. **Puente «después».** Disolvencia al siguiente plano con una palabra.
   ```json
   {"puente": "después", "dur": 16, "piel": "subtitulo-palabra-detras"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "subtitulo-palabra-detras", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua subtitulo-palabra-detras
python3 scripts/kit/bloques.py --combina subtitulo-palabra-detras
```

- **Pega directo con**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `edit-motivacional-palabra-gotica`, `frase-apilada-tipografias`, `subtitulo-repartido-en-pantalla`.
- **Con puente**: `ai-lab-school`, `subtitulado-luminoso`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
