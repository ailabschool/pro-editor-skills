---
name: subtitulo-palabra-cambia-tipografia
description: "Úsala para subtitular por código con el texto repartido en pantalla y, además, una palabra clave que cambia de tipografía cada 2 cuadros (sans, serif finísima, píxel, símbolos, serif blanda, manuscrita gruesa) mientras el resto queda quieto, y que se calma cuando la historia lo pide; desde palabras.json, en 16:9, 9:16 o 1:1. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Subtítulo con palabra que cambia de tipografía

El subtítulo compuesto de `subtitulo-repartido-en-pantalla` más el gesto que lo hace reconocible: **una palabra clave
salta entre seis tipografías** mientras las demás no se mueven. Medido en el reel
[DdNV-5dRAqI](https://www.instagram.com/reel/DdNV-5dRAqI/) (cuadros 30 a 79) y hecho con el gráfico `sr_subtitulo` del
plugin `sr_subtitulo_repartido`. Solo visual.

El ejemplo es **«Ruido»** (21.6 s): alguien cruza un lago seco en motocicleta para callar la cabeza. La palabra que cambia
de letra es «ruido». Cicla mientras hay motor; al final vuelve, cicla dos segundos y **se queda quieta** justo cuando el
texto dice «ya no arranca». El efecto no adorna la palabra: la actúa. Busca lo mismo en tu video.

Lee primero `subtitulo-repartido-en-pantalla`: ahí están el acomodo, los tamaños, el etalonaje y el EDL completo. Aquí
está solo lo del ciclo. Si buscas una frase sobre fondo liso cuya última palabra cicla, es `frase-apilada-tipografias`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/subtitulo_repartido`. Son 24 cortes de Mixkit con licencia «Free» (11 son de esta pieza); se pueden usar dentro de un video pero no redistribuir sueltos, por eso no vienen en el paquete. Tarda unos minutos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/subtitulo_repartido`. Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia `planos`, `acomodos` y la palabra de `cicla`. No cambies el orden del ciclo ni los 2 cuadros: son lo medido.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/pv/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| La palabra no cicla | En `cicla` está escrita distinto a la voz | Se compara sin mayúsculas ni signos, pero con acentos: «qué» no es «que» |
| Cicla en una frase donde no querías | `cicla` del gráfico vale para todas sus apariciones | Pon `"quieta": true` en esa frase, o usa `cicla` por frase |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |

## El ciclo, medido
- **2 cuadros por tipografía** a 24 fps: 12 cambios por segundo; 6 estados, 12 cuadros la vuelta.
- Orden: **sans negrita → serif finísima → píxel → símbolos → serif blanda → manuscrita gruesa**. Lo que se nota es el contraste entre vecinas: gruesa contra finísima, limpia contra rota. Nunca dos sans seguidas.
- El **borde izquierdo y la línea base no se mueven**; cambia el ancho. Por eso la palabra va sola en su renglón: el plugin encaja lo de arriba y lo de abajo contra la suma de las seis formas, y ninguna se encima.
- Empieza en el cuadro en que se dice.
- **Una sola palabra por video**, o a lo mucho una por frase en 1 de cada 4 frases. Si todo parpadea, nada destaca.
- Va en tamaño fuerte (`*1.3` a `*1.6`): en chico se vuelve temblor.
- **Que termine.** Una palabra que cicla y luego se calma dice algo; una que no para es un efecto.

## El ejemplo, plano por plano
| Segundo | Toma | Frase | Qué enseña |
|---|---|---|---|
| 0.00 | Dron: la moto levanta polvo en el llano | hay un **ruido** que te calla la cabeza | El gancho ya trae el efecto: cicla de 0.42 a 3.00 |
| 3.00 | Los ojos dentro del casco | te pones el casco | Descanso: negro sobre cielo claro, nada se mueve |
| 4.29 | Contraluz, arranca | y se acaban las llamadas | Bloque sobre la parte oscura |
| 6.04 | Se aleja hacia el horizonte | no vas a ningún lado / nomás vas | Dos bloques, uno blanco en el cielo y uno negro en el suelo |
| 8.62 · 10.62 · 11.79 | Rueda, cenital, sombra larga | primero se te cae el lunes / luego la renta / luego eso que dijiste hace diez años | Enumeración: un plano por cosa que se cae |
| 14.21 | Solo polvo y sol | el polvo se queda con todo | Plano sin nadie, para respirar |
| 16.29 | Llega y se detiene | apagas el motor | Se acaba el movimiento |
| 17.79 | Se quita el casco | y el **ruido** de adentro | Vuelve a ciclar en 18.21; cruza el corte y pasa de negro a blanco |
| 19.04 | El polvo se asienta | ya no arranca | En 20.13 la palabra se queda quieta. Ese es el remate |

## EDL (lo que se añade al gráfico `sr_subtitulo`)
```json
{"type": "sr_subtitulo", "over_finish": true, "start": 0, "dur": 519, "palabras": "palabras_ciclo.json",
 "cicla": ["ruido"], "cycle_frames": 2, "simbolos": "≋✱✕∿♪",
 "acomodos": [
   {"t": "hay*.7 un*.5 |.05 ruido*1.6 |.10 que*.5 te*.5 calla*1.05 |.02 la*.5 cabeza*1.2", "en": [0.60, 0.47]},
   {"t": "y*.5 el*.5 ruido*1.6 |.06 de*.5 adentro*.95", "en": [0.205, 0.115], "queda": 1, "cicla_dur": 46,
    "colores": [[0, "#0b0d0c"], [30, "#ffffff"]]}]}
```
| Clave | Qué hace |
|---|---|
| `cicla` | Palabras que ciclan, para todo el gráfico. Dentro de un acomodo, solo en esa frase. O `"cicla": true` en esa palabra de `palabras.json` |
| `quieta` | En un acomodo: ahí nada cicla, aunque la palabra esté en la lista |
| `cycle_frames` | Cuadros por tipografía (2). Con 3 se lee mejor en pantallas chicas; con 1 es estrobo, evítalo |
| `cicla_dur` | Cuadros que dura el ciclo; luego se queda en la letra del resto. 0 = cicla mientras esté en pantalla. También va por frase |
| `cicla_fin` | Otra tipografía para quedarse, si no quieres la del resto |
| `ciclo` | Lista de tipografías en orden. Por defecto `["sans", "fina", "consola", "dingbat", "blanda", "rotulo"]`. Acepta cualquier `.ttf` de `kit/fonts/` |
| `simbolos` | Los signos del cuarto estado, uno por letra. Elígelos del tema: ondas y notas para «ruido», flechas para «viaje» |
| `color_cicla` | Color solo para la palabra que cicla |
| `colores` (por frase) | `[[cuadro, color], …]`: cambia de color en el corte cuando la frase cruza de un fondo claro a uno oscuro |

Tipografías con nombre: `sans`, `sans_xb`, `sans_bk`, `fina` (Elsie Swash Caps), `consola` (Press Start 2P), `blanda` (Young Serif), `rotulo` (Oleo Script), `dingbat` (símbolos), `serif`, `slab`, `mono`, `pixel`, `display`, `italic`.

## Receta
1. Escribe el guion y pregúntate **qué palabra no se está quieta** en esa historia: ruido, dinero, miedo, idea. Si no hay ninguna, usa la skill base sin ciclo.
2. Compón todo sin `cicla` y revisa que se lea. El efecto no arregla un bloque mal puesto.
3. Dale la palabra al gancho y al remate; en medio, descanso. Decide en qué cuadro se calma y ponlo en `cicla_dur`.
4. Mira 6 cuadros seguidos (`--still` en f, f+2, f+4…): los seis estados se ven distintos y ninguno toca a la palabra vecina.
5. Revisa los dos formatos en el teléfono, a velocidad normal.

## Formatos: 16:9 y 9:16 (y 1:1)

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-palabra-cambia-tipografia.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

`python3 build_edl.py --formato 16:9` o `9:16`. El ciclo no depende del formato: todo va en fracción del lado corto. Lo que cambia es el encuadre y el acomodo.

| | 16:9 | 9:16 |
|---|---|---|
| Encuadre | La toma completa; en los ojos, acercamiento 2.0 | La columna donde va la moto, con paneo corto para seguirla |
| Bloque | Al lado de la moto | Arriba, en el cielo, o abajo, en el suelo |
| Palabra que cicla | `*1.6` las dos veces | `*1.6` en el gancho, `*1.3` en el remate (el sol queda más cerca) |
| Ancho a cuidar | Le sobra | La consola de píxeles es la más ancha del ciclo: si la palabra pasa de 7 letras, baja su tamaño |

## Versión AI Lab School
Montserrat ExtraBold blanca y la palabra que cicla en naranja; Montserrat manda y las otras dan el contraste:
`"font": "Montserrat-ExtraBold.ttf"`, `"tracking": -0.05`, `"xh": 0.050`, `"color_cicla": "#ff7a1a"`,
`"ciclo": ["Montserrat-Black.ttf", "fina", "consola", "Montserrat-BlackItalic.ttf", "blanda", "rotulo"]`.
Ejemplos: `edl_ailab_169.json` y `edl_ailab_916.json`.

## Errores ya vistos
- **Ciclar una palabra cualquiera** («nadie», «día»): se ve como falla, no como idea.
- **Dos palabras ciclando en la misma frase**: se pierde la jerarquía.
- **Ciclo de tipografías parecidas** (tres sans): no se percibe el cambio, solo un temblor.
- **Ciclo sin fin**: a los 3 segundos cansa. Calma la palabra o quita el bloque.
- **Símbolos en una palabra de 2 letras**: no se entiende; quita `"dingbat"` del `ciclo`.
- **Otra palabra pegada en el mismo renglón**: baila cuando cambia el ancho. Déjala sola.
- **Fotosensibilidad**: 12 cambios por segundo en una palabra está bien; no lo apliques a texto que llene el cuadro.

## Qué cambió en esta versión
- Ejemplo nuevo filmado, «Ruido», con 11 cortes de cámara actual. Antes compartía toma y guion con la skill hermana; ahora cada una tiene su pieza.
- El ciclo se volvió a medir en el reel y tiene sus tipografías: entran serif finísima, consola de píxeles, serif blanda y manuscrita gruesa. El anterior sigue disponible escribiendo `"ciclo": ["sans", "display", "pixel", "dingbat", "slab", "italic"]`.
- Nuevo: ciclo por frase, `cicla_dur` por frase, `quieta`, `simbolos`, `color_cicla` y `colores`.

**Lo que aún la separa del reel**: el reel alterna planos de tripié, quietos del todo, y aquí casi todo se mueve; y sus tipografías son otras: las de aquí son las libres que más se les parecen.

## Qué hay
- `scripts/kit/fx/sr_subtitulo_repartido.py` y `scripts/kit/fx/pv_palabra_viaje.py`; fuentes del ciclo en `scripts/kit/fonts/pv/`.
- `scripts/examples/subtitulo_repartido/`: `edl_ciclo_169.json`, `edl_ciclo_916.json`, `edl_ailab_169.json`, `edl_ailab_916.json`, `palabras_ciclo.json`, `material.json` y `CREDITS.md` (todo sale de `build_edl.py`, diccionario `RUIDO`).
- `references/subtitulo-repartido.md` con las medidas.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien subtítulo repartido normal, para que el cambio sorprenda; después, un plano limpio sin texto, mínimo un segundo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** La palabra que cambia de letra es la respuesta: primero haz la pregunta.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿Qué quieres *aprender*?", "piel": "subtitulo-palabra-cambia-tipografia"}
   ```
2. **Lista.** Enumera las versiones de esa palabra: cada punto es una cara distinta.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Aprender es *probar*", "puntos": ["Hazlo mal", "Pregunta por qué", "Hazlo otra vez"], "piel": "subtitulo-palabra-cambia-tipografia"}
   ```
3. **Cierre.** Cierre donde la palabra clave vuelve a cambiar.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Comenta *IA*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "subtitulo-palabra-cambia-tipografia"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "subtitulo-palabra-cambia-tipografia", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua subtitulo-palabra-cambia-tipografia
python3 scripts/kit/bloques.py --combina subtitulo-palabra-cambia-tipografia
```

- **Pega directo con**: `montaje-tarjetas-apiladas`, `montaje-cabeza-parlante-cortes`, `cinematographic-text`, `montaje-documental-archivo-tipografico`, `portal-iris-zoom`.
- **Con puente**: `montaje-biografia-texto-grande`, `siluetas-tipografia-experimental`, `comparativa-boceto-final`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
