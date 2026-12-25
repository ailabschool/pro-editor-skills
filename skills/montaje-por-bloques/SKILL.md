---
name: montaje-por-bloques
description: "Úsala para armar un solo video con partes de varias skills de Pro Editor: pega planos de distintos estilos y piezas de apoyo (datos, voz, unión) aunque tengan otros cuadros por segundo, elige la transición de cada unión midiendo los cuadros que se tocan y avisa antes de renderizar si algo no embona (deslumbra, no se alcanza a leer, demasiados estilos, destellos seguidos); en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje por bloques

El ensamblador del kit. Cada skill es un bloque; aquí se juntan.

```json
{"piel": "montaje-cabeza-parlante-cortes", "fps": 24,
 "bloques": [
  {"edl": "mi_apertura/edl.json", "skill": "montaje-tarjetas-apiladas", "de": 0, "a": 96},
  {"pieza": "dato", "dur": 54, "valor": 41, "texto": "caras en *cuatro* segundos", "fuente": "tu fuente"},
  {"src": "clips/entrevista.mp4", "in": 3.2, "dur": 90, "gfx": [{"type": "bl_rotulo", "piel": "montaje-cabeza-parlante-cortes", "nombre": "Nombre", "cargo": "Cargo"}]},
  {"puente": "hoy", "piel": "montaje-documental-archivo-tipografico"},
  {"pieza": "cierre", "piel": "montaje-documental-archivo-tipografico", "texto": "Comenta *IA*", "marca": "Tu marca", "cuenta": "@tucuenta"}
 ]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16            # escribe montaje_916.json y el informe de uniones
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render   # además, el MP4
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/montaje_bloques`. Baja 9 clips de Mixkit y los corta igual (2–4 minutos). No vienen en el paquete porque su licencia deja usarlos dentro de un video, también comercial, pero no redistribuirlos sueltos.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/montaje_bloques`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Los cuatro tipos de bloque
| Bloque | Qué es | Claves |
|---|---|---|
| `"edl"` | Un tramo de otra skill, tal como sale de su `build_edl.py` | `de` y `a` (cuadros de **ese** EDL), `skill` (de ahí toma la piel), `velocidad`, `rotulo` {`nombre`, `cargo`}, `ficha` |
| `"pieza"` | Una pieza de apoyo: `dato`, `comparacion`, `barras`, `linea`, `cita`, `pregunta`, `lista`, `definicion`, `capitulo`, `tarjeta`, `cierre` | las de cada pieza (skills `piezas-de-datos`, `piezas-de-voz` y `piezas-de-union`); sin `dur`, calcula lo que se tarda en leer |
| `"puente"` | La palabra que une (`""` para solo la forma) | `forma`, `dur`, `piel` |
| `"src"` | Una toma tuya, etalonada con la piel | todo lo que acepta un plano del EDL |

`"piel"` arriba es la de todo el montaje; en un bloque, solo la de ese bloque. También puede ir a la medida: `{"como": "nombre", "acento": "#e8b86a", "finish": {…}}`. `"une"` en un bloque manda sobre cómo entra: `"corte"`, el nombre de una transición o `{"type": "tg_iris", "frames": 6}`.

**Cada formato, con su encuadre**: cualquier parte de un bloque acepta su ajuste con el nombre del formato: `"toma": {"src": "a.mp4", "cam": {…}, "9:16": {"cam": {…}}}`, `"lugar": "izq", "9:16": {"lugar": "abajo-izq"}`.

**Un bloque `"edl"` entra intacto**: conserva sus cuadros por segundo (12, 18, 25, 30, 60…), subtítulos, gráficos y acabado. Si pides 9:16 y apuntas al horizontal, busca solo el hermano (`edl_916.json`); si no existe, lo dice y lo centra sobre su propio fondo desenfocado.

## Cómo decide cada unión
1. **Puente** de por medio: corte seco; el puente ya une.
2. De **oscuro a claro** (más de 0.42 de diferencia de luz): destello, fuga o quemado, el que use la piel.
3. **Mismos cuadros** a los dos lados (diferencia menor a 0.045): transición, porque el corte parecería error.
4. **Cambia el estilo** y no pegan directo: transición de la piel que llega.
5. Todo lo demás: **corte seco**. Casi siempre es lo correcto.

El informe dice qué eligió y por qué. Si no te gusta, pon `"une"`.

## Avisos: resuélvelos antes de renderizar
| Aviso | Qué hacer |
|---|---|
| «no se alcanzan a leer» | Dale los cuadros que dice o quita palabras |
| «no conviven bien» | Mete un `puente` o viste el segundo bloque con la piel del primero |
| «tres piezas de puro texto seguidas» | Una toma o tarjeta en medio, o `"toma"` de fondo en una de ellas |
| «dos destellos a menos de un segundo» | Cambia uno por `"une": "corte"`: cansa y puede afectar a personas fotosensibles |
| «demasiados estilos» | Uno que mande y máximo dos invitados |
| «el video pierde identidad», «se repite tres veces» | Simplifica: menos estilos, menos transiciones |

## Para empezar sin hoja en blanco
- `python3 scripts/kit/bloques.py --plantilla` lista estructuras por tipo de video; `--plantilla tutorial > montaje.json` te da una lista para llenar (skill `estructuras-por-tipo-de-video`).
- `--continua montaje-collage-papel` imprime las piezas que siguen a esa skill.
- `--combina montaje-collage-papel` dice con qué estilos pega (skill `que-estilos-combinan`).

## Formatos: 16:9 y 9:16
`--formato 16:9`, `9:16`, `1:1` o `4:5`. El plan es el mismo; cada bloque se recoloca solo. `formatos.jpg` muestra el ejemplo en los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-por-bloques.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## El ejemplo: «El libro que nadie pidió» (19.1 s)
Siete bloques con tres estilos y **un solo revelado** (`LIBROS`, en `build_edl.py`): eso, más que las transiciones, es lo que los hace un mismo video.

| Segundo | Bloque |
|---|---|
| 0.0 | `bloques/gancho_*.json` (24 cuadros/s): ráfaga con subtítulo al centro, de `montaje-documental-hipercorte` |
| 2.8 | Pieza **dato** sobre la toma: 39.8 % |
| 6.0 | `bloques/zoom_*.json` (30 cuadros/s): cada plano se encoge dentro del siguiente, de `zoom-infinito-mosaico`; con `"queda": false` en cada nivel, la foto chica se disuelve y el plano queda limpio |
| 9.2 | Pieza **pregunta**: «¿y si el tuyo sigue ahí?» |
| 11.5 | **Puente**: «porque» |
| 12.4 | Pieza **cita**, con la piel de `montaje-documental-archivo-tipografico` |
| 16.5 | Pieza **cierre**: «ábrelo tú.» |

El plan está en `montaje.json`. En el repo completo hay otros tres planes con partes de más skills: `montaje_papel.json`, `montaje_oscuro.json` y `montaje_curva.json`.

**Lo que echa a perder un montaje**: que cada bloque traiga su propio color, más de tres estilos, una transición distinta en cada unión, dos piezas de texto seguidas sobre fondo liso.

## Qué hay en la skill
- `scripts/kit/bloques.py`: el ensamblador (usa `--help`). `scripts/kit/fx/bl_bloques.py`: piezas, puentes y anidado. `scripts/kit/pieles.json`, `scripts/kit/continuaciones.json`: los datos.
- Trae lo que usa el ejemplo. Para usar bloques de otra, copia de esa skill su `scripts/kit/fx/*.py`, sus fuentes y su carpeta de ejemplo; en el repo completo ya está todo junto.
- `references/EDL.md`: todo lo que acepta un EDL.

**Límites**: no mezcla audio (hazlo al final con `diseno-sonoro-por-cortes`) y mantiene abiertos hasta 3 EDL a la vez; volver a uno que ya se cerró tarda un poco más, no cambia el resultado.
