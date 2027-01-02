---
name: director-de-personajes
description: "Úsala al empezar cualquier video sobre un personaje de cine, serie o anime (retratos narrados tipo «Soy ese»), para elegir de forma sistemática qué skills de Pro Editor cargar en cada tramo: lee el guion por intenciones, saca un plan con tiempos y varios borradores que se pueden ver, evita repetir el orden visual de episodios anteriores y cuida que la atención se renueve de principio a fin; en 9:16 y 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae tres videos de ejemplo completos y verificador."
---

# Director de personajes: qué skill para cada tramo

Tú lees el guion y dices **qué hace** cada frase. El director dice **con qué se muestra**, en qué orden cargar las skills y dónde se va a caer la atención. Guarda lo que ya hiciste, para que el siguiente episodio no salga igual.

El recorrido completo, de la idea a la publicación: [`FLUJO.md`](../../docs/personajes-de-cine/FLUJO.md).

## Cómo se usa

1. **Crea la ficha.** `python3 kit/director.py nuevo mi_video/ --personaje "Nombre"`. Sugiere la ruta de guion que menos se ha usado y deja un `historial.json` junto a la carpeta: es la memoria de la serie, consérvalo y úsalo en todos los episodios.
2. **Llena la ficha** (abajo). Una intención por tramo; `python3 kit/director.py intenciones` las lista todas.
3. **Pide opciones.** `python3 kit/director.py plan mi_video/ficha.json --opciones 3`. Escribe `plan.md`, `plan-2.md`, `plan-3.md` y un borrador de cada uno en los dos formatos.
4. **Corrige las FALLA** cambiando el guion o la intención, no la regla.
5. **Enseña los borradores y deja escoger.** `python3 kit/proedit.py mi_video/borrador_916.json ver.mp4 --escala .4`, con la voz encima. No pases a montar sin que alguien haya elegido.
6. **Lleva el elegido a su nivel final.** El borrador ya trae letra, color y cambios de toma: ajusta encuadre (`foco`, `zoom`, `luz` en `material`) y retoca con `ajusta`. Donde quieras el acabado completo de una técnica, carga la skill que nombra el plan y monta ese tramo con ella. Si quieres una escena propia por frase, toma el plan como guía y monta con [`montaje-cuadro-a-cuadro`](https://github.com/ailabschool/pro-editor-skills/blob/main/skills/montaje-cuadro-a-cuadro/SKILL.md).
7. **Al aprobar el video**, `python3 kit/director.py cierra mi_video/ficha.json` (`--opcion 2` si se montó la segunda). Sin este paso el siguiente se puede repetir.
8. **Con la curva publicada**, `python3 kit/director.py retencion mi_video/ficha.json curva.csv`.

## Tres casos, tres videos

La misma skill, tres personajes. Cambian la ruta, el ritmo, la letra, el color y el orden de las piezas:

![Sintel, el conejo y Spring, cada uno en 16:9 y 9:16](formatos.jpg)

| Caso | Ruta y ritmo | Letra y color | Orden de las piezas |
|---|---|---|---|
| [Sintel](../../examples/personajes_sintel/plan.md) · busca al monstruo que se llevó a su amigo | contradicción, pelea | negrita sobre negro, rojo | apilado, repartido, mosaico, tubo, franjas, un color, escena, gigante, detalle, apagado, manuscrito, neón |
| [El conejo](../../examples/personajes_conejo/plan.md) · el más tierno es el que mejor planea | juicio, medio | condensada y gótica sobre papel, magenta | ráfaga de palabras, escalera, detrás, cargos, un color, rellena, collage, muro, escena, cuaderno, casillas, repartido |
| [Spring](../../examples/personajes_spring/plan.md) · ser valiente es ir temblando | pistas, calma | cursiva editorial sobre azul, naranja | neón, compara, línea, siluetas, escena, manuscrito, marco, cuaderno, tubo, limpia, apilado |

Todo sale de la ficha: ningún tramo se montó a mano. Se fijó la pieza en seis de los 38 tramos y se retocó la caja del texto en uno.

## La ficha

```json
{"personaje": "Johnnie Gray", "ruta": "contradiccion",
 "idea": {"parece": "un cobarde", "en_realidad": "es el único que nunca se rinde", "por_eso_a_ti": "te enseña a no esperar permiso"},
 "identidad": {"ritmo": "medio", "piel": "noche", "acento": "#d9152c", "fuerte": "condensada", "suave": "cursiva"},
 "palabras": "palabras.json",
 "pregunta": {"abre": 1, "cierra": 12},
 "material": {"corre": {"src": "clips/corre.mp4", "in": 0.4, "foco": [0.45, 0.5], "zoom": 1.1}},
 "tramos": [
   {"intencion": "golpe", "frase": "Le roban _el tren_", "palabra": "tren", "tomas": ["tren"]},
   {"intencion": "enumera", "frase": "Corre, en lo que encuentre, y roba otro tren", "tomas": ["corre", "armon", "canon"],
    "partes": ["Corre", {"t": "En lo que|encuentre", "dice": "en"}, {"t": "Y roba|otro tren", "dice": "y", "acento": true}], "gesto": true},
   {"intencion": "escena", "frase": "", "segundos": 4, "tomas": ["canon2"]}]}
```

| Clave del tramo | Para qué |
|---|---|
| `intencion`, `frase` | Obligatorias. La frase va tal como se dice, para encontrarla en `palabras.json`. Marca `*lo que pesa*` y `_lo que además va en color_`: el director decide con qué letra |
| `titular` | Escribe tú el letrero, con todas las marcas de [`EDL.md`](../../kit/EDL.md): `"La persona que / *más lo amaba* / es la que / _*lo mató*_"` |
| `ajusta` | Cambia claves de la escena en ese tramo; dentro, `"9:16": {…}` y `"16:9": {…}` si es solo para un formato |
| `partes` | Los trozos que entran por separado. `dice` es la palabra de la voz donde entra cada uno; `antes` va chico |
| `tomas` | Nombres de `material`. Si falta alguno, el borrador lo pone gris y el plan lo pide |
| `palabra`, `autor`, `rotulo` | Lo que usan las piezas de una palabra, de cita y de cargos |
| `segundos` | Solo sin voz: escena, respiro, firma |
| `gesto` | Uno en todo el video: el recurso que solo puede ser de este personaje |
| `figura` | La toma trae `mascara` (blanco = la figura) en `material`: el texto puede ir detrás |
| `sin_figura` | La persona no se puede recortar: descarta el texto detrás |
| `fija` | Impone una pieza. Úsala poco: cada `fija` le quita al director una forma de no repetir |

Sin `palabras` el plan estima los tiempos y lo avisa. Sirve para decidir, no para montar.

## Cómo elige

Prueba combinaciones completas del video, no tramo por tramo, y se queda con la que mejor cumple:

1. **Sirve para la intención** y cabe en su tiempo, con sus partes y sus tomas.
2. **Se mueve**: el corte cae en una palabra, la toma cambia cada 0.6 a 1.7 s según el ritmo, la cámara no repite movimiento, cada palabra fuerte entra distinto (barrido, foco, rendija, parpadeo) y las uniones alternan transiciones de [`transiciones-generales-por-codigo`](../transiciones-generales-por-codigo/SKILL.md) y [`transicion-rectangulos-revelado`](../transicion-rectangulos-revelado/SKILL.md) con corte seco.
2. **Renueva la atención**: nada de 9, 12 o 18 s sin algo nuevo (según el ritmo), ni dos golpes seguidos; cada corte cambia el fondo o el lugar del texto.
3. **No repite**: ni dentro del video ni contra el historial. Penaliza secuencias iguales, el mismo gancho y las piezas más recientes.
4. **Respeta choques** entre skills (papel y neón, separados).

El plan explica cada elección, qué otra pieza servía y cuáles no cupieron.

**Comprobado.** Con el mismo guion ocho veces seguidas, los planes comparten 40 % del orden visual (mediana; máximo 55 %). En 40 guiones simulados, ninguno pasó de 50 % contra el más parecido del historial, ninguna secuencia de tres piezas se repitió y ningún gancho coincidió con los tres anteriores. Es una prueba del selector, no de público.

## Reglas para quien la usa

- **Prohibido marcar con rayas.** Ni tachado, ni subrayado, ni círculos, ni flechas, ni raya bajo la firma. Lo que pesa va en color, peso o tamaño; lo que se desmiente, se apaga. `python3 kit/sin_rayas.py mi_video/` lo revisa. [Regla completa](../../docs/REGLAS-VISUALES.md).
- **Nada de interrupciones.** No hay pieza de señal caída, aviso ni corte de transmisión. El cambio de tono se logra con la escena sola, un detalle o una pieza vacía después de una llena.
- Clasifica por lo que la frase **hace**: «No discute. Se sienta» no narra, duele.
- Si dos tramos seguidos tienen la misma intención, casi siempre es uno solo o sobra uno.
- **Una palabra marcada por frase, dos como máximo.** Si todo pesa, nada pesa.
- Dale de dos a cuatro `tomas` a cada tramo: la imagen cambia sola mientras el texto se queda.
- Un tramo de más de 7 s trae dos ideas: pártelo.
- **Video antes que fotos.** Más de 20 % de fotos fijas se ve generado, aunque la letra sea buena. Consigue las tomas antes de montar.
- **Empuje continuo de 0.20** en toda toma: de 1.00 a 1.20, suave, sin golpes y sin cortar la letra.
- **Mira cada escena sin sonido** y busca qué se puede entender mal. Nada de pasar a una persona de claro a oscuro para decir que se corrompe: que pierda el color de acento.
- Entrega **sin metadatos**: `python3 kit/sin_metadatos.py final.mp4 listo.mp4`.
- Si la voz trae otra frase fuerte, hay un segundo video: [`segundo-video-misma-voz`](https://github.com/ailabschool/pro-editor-skills/blob/main/skills/segundo-video-misma-voz/SKILL.md).
- Lo que duele va sin pieza. El director ya lo hace; no lo adornes después.
- Si el plan no te convence, cambia una intención antes de fijar una pieza.

## Lo que no hace

No escribe el guion, no juzga si es bueno, no comprueba datos de la obra y no predice vistas. Los límites de atención son criterio, no datos de público: se corrigen con tus curvas. Los tres casos no llevan voz: con voz, los tiempos salen de `palabras.json` y el montaje cambia.

## Antes de usarla: para que te salga igual

1. **Instala**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Comprueba**: `python3 kit/verificar.py examples/personajes_sintel` (y `personajes_conejo`, `personajes_spring`) debe terminar en «Todo listo».
3. **Prueba un ejemplo**: `python3 kit/director.py plan examples/personajes_sintel/ficha.json` da el mismo plan de arriba; `python3 kit/proedit.py examples/personajes_sintel/borrador_916.json ver.mp4` lo renderiza.
4. **Con música**: `python3 kit/sonoriza.py examples/personajes_sintel --edl examples/personajes_sintel/borrador_916.json --video ver.mp4 -o final.mp4` (baja la pista de Mixkit la primera vez).

| Si pasa esto | Haz esto |
|---|---|
| «la frase no aparece en palabras.json» | El guion cambió después de la voz: corrige la frase o vuelve a sacar las palabras |
| Muchos tramos salen con línea chica | Faltan `partes`, `palabra` o tomas; mira «No cupo» en el plan |
| «el orden visual se parece…» | Cambia de ruta o de intención; si es a propósito, dilo y sigue |
| La palabra clave no resalta | Falta marcarla con `*…*` o `_…_` en la frase |
| La toma se ve muy oscura o tapa el texto | `luz` en `material` (1.4 aclara, 0.7 baja) y revisa el `foco` |
| Todo sale gris en el borrador | `material` vacío: los clips se escriben con ruta relativa a la ficha |

Ejemplos: [`personajes_sintel`](../../examples/personajes_sintel), [`personajes_conejo`](../../examples/personajes_conejo) y [`personajes_spring`](../../examples/personajes_spring), con películas abiertas de la Blender Foundation (CC BY; el crédito que piden está en el `CREDITS.md` de cada uno). Para ver el mismo guion con dos planes: [`personajes_director`](../../examples/personajes_director), sobre «The General» (1926, dominio público). Familia: [personajes de cine](../../docs/personajes-de-cine/README.md).
