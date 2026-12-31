---
name: piezas-de-union
description: "Úsala para unir partes distintas de un video editado por código con Pro Editor como en un documental: rótulo de lugar o de nombre sin placa, dato en la esquina de una toma que sigue corriendo, puente que lleva de un plano a otro con una palabra (disolvencia, luz, negro, círculo, ventanas, barras, papel rasgado o tinta), tarjeta con tu foto o clip y su pie, y cierre con la última frase; con la letra, el color y el movimiento de cualquiera de las skills de estilo, en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Piezas de unión

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (el énfasis `subrayado`, `circulo` y `tachado` no traza nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Lo que hace que dos partes de estilos distintos se sientan el mismo video. No cuentan nada por su cuenta: dicen dónde estamos, dan un dato sin tapar la toma, pasan de una idea a otra y cierran.

```json
{"scene": "bl_puente", "piel": "kinetic-typography-video-ensayo", "dur": 20, "forma": "disolver", "texto": "primero", "clean": true}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/piezas_union`. Baja 15 clips de Mixkit y los corta igual (3–5 minutos). No vienen en el paquete porque su licencia deja usarlos dentro de un video, también comercial, pero no redistribuirlos sueltos.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/piezas_union`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las piezas
| Pieza | Dónde va | Qué se ve | Claves |
|---|---|---|---|
| `bl_rotulo` | `gfx` | Una raya fina, un renglón y otro más chico, sin caja, sobre la toma. Entra y se guarda solo | `nombre`, `cargo`, `lado` (`izq`, `der`), `placa: true` si la toma es muy clara |
| `bl_ficha` | `gfx` | Una cifra chica en la esquina de una toma que sigue nítida | `valor`, `sufijo`, `texto`, `esquina` (`ad`, `ai`, `bd`, `bi`) |
| `bl_puente` | `scene` | Lleva de un plano al otro y dice una palabra (opcional). Los dos planos **siguen corriendo** por debajo | `texto`, `forma`, `color`; 12 cuadros sin palabra, 18–22 con palabra |
| `bl_tarjeta` | `scene` | Tu foto o clip como objeto sobre el fondo de la piel, con una frase sentada en su base | `imagen` (ruta o {`src`, `in`, `cam`, `look`}), `titulo`, `pie`, `lado`, `proporcion`, `marco`, `toma` (el lugar, fuera de foco, en vez del fondo liso) |
| `bl_cierre` | `scene` | La última frase sobre la última toma; debajo, marca y cuenta si las pones | `texto`, `marca`, `cuenta`, `logo` (PNG con transparencia), `toma`, `lugar` |
| `bl_anidado` | `scene` | El EDL completo de otra skill como un solo plano, con sus cuadros por segundo, subtítulos y acabado | `edl`, `de`, `a`, `velocidad`; el plano lleva `"clean": true` |

Los dos `gfx` llevan `"over_finish": true` para que el blanco salga limpio.

**Formas de puente**: `disolver` (una toma se vuelve la otra), `luz` (una fuga cálida cruza el cuadro), `negro` (respira medio segundo), `circulo` (entrar o salir de un punto), `ventanas` y `barras` (rápido, gráfico), `rasgado` y `tinta` (papel). Si no dices cuál, usa la de la piel. Las tres primeras sirven con cualquier estilo.

## Medidas que funcionan
| Qué | Cuánto |
|---|---|
| Nombre y cargo del rótulo | 2–3 % y 1.5–2 % del alto en el reel, sin caja y con una raya |
| Cifra en la esquina | 7.8 % del lado corto (en los reels, 5–9 %) |
| Puente con palabra | 18–22 cuadros, y 1 s de toma limpia a cada lado |
| Última frase | 6.8 % del lado corto, 2 s quieta |

**Lo que lo echa a perder**: rótulo en caja de color, pantalla plana de acento entre dos planos, una transición distinta en cada corte, marca y cuenta en letra grande.

## La piel: por qué se ve como el mismo video
`"piel"` es el nombre de una skill de estilo. Trae su letra, tinta, acento, medidas, forma de entrar, lugar y acabado.

- Hay 42: `python3 scripts/kit/bloques.py --pieles` las lista. `ai-lab-school` es la de la marca.
- A tu medida: `"piel": {"como": "zoom-infinito-mosaico", "acento": "#e8b35c", "finish": {…}}` hereda todo y cambia solo lo que digas. Para no repetirla en cada plano, ponla una vez arriba del EDL en `"piel_edl"`.
- En los textos, `*palabra*` lleva el énfasis de la piel (cursiva, color, caja, subrayado…) y `|` parte el renglón.

## Reglas
- Un puente **explica un cambio**: de tiempo («hoy»), de orden («primero»), de tono («pero»). Si no hay cambio, corta en seco.
- La palabra del puente: una, dos como mucho.
- El puente lleva la piel del bloque que **llega**. Lleva la del que se va solo cuando cierras un tema.
- Rótulo: la primera vez que aparece la persona o el lugar, 2 s. Con una persona real, su nombre y su permiso; si no, el lugar y la hora.
- La tarjeta sirve para mirar **un** objeto: una por video, menos de 2 s y con `toma` detrás; sobre color liso parece lámina.
- Cierre: un solo llamado, y no hace falta que sea «sígueme».

## Receta del ejemplo: «La misma nota» (19.6 s)
| Segundo | Qué pasa |
|---|---|
| 0.0 | Se abre el estuche y la pregunta entra desde el primer cuadro: «¿Cuándo empieza la música?» |
| 3.2 | **Rótulo**: «Sala de grabación», a las 11:40 de la noche |
| 5.8 | **Puente** en disolvencia: «primero» |
| 6.6 | **Ficha** en la esquina: 440 Hz, el *la* con el que todos afinan |
| 9.4 | Tres cortes: los violines |
| 11.0 | **Tarjeta**, 1.8 s, con la sala fuera de foco detrás: la partitura con la sombra de la mano |
| 12.8 | **Puente** de luz: «juntos» |
| 13.7 | Tocan |
| 16.6 | **Cierre**, que contesta: «Cuando todos *escuchan*.» |

## Con qué embona
Entre dos skills que no pegan directo (míralo con `python3 scripts/kit/bloques.py --combina skill-a skill-b`). Para transiciones sin palabra que mezclan los dos planos, usa `transiciones-generales-por-codigo`.

## Cómo usarla
1. **Con el ensamblador** (lo más fácil): escribe un `montaje.json` y corre `python3 scripts/kit/bloques.py montaje.json --formato 9:16`. Une planos de otras skills con estas piezas y avisa si algo no embona. Su guía está en la skill `montaje-por-bloques`.
2. **Dentro de un EDL tuyo**: pega la escena tal cual. Lleva `"clean": true` y `"acabado": true` para que use el acabado de su piel y no el del EDL.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. **Para usarla junto a otra skill del kit**, copia a su carpeta `scripts/kit/`: `fx/bl_bloques.py`, `pieles.json`, `bloques.py` y las fuentes que falten en `fonts/`. Las skills de estilo ya las traen para su propia piel.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto y en vertical todo se queda en el área que no tapan los botones de Reels, TikTok o Shorts. La ficha baja a la esquina inferior y la tarjeta apila foto y texto. También sirven 1:1 y 4:5.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-de-union.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Qué hay en la skill
- `scripts/kit/fx/bl_bloques.py`: las piezas. `scripts/kit/pieles.json`: las pieles. `scripts/kit/bloques.py`: el ensamblador. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/piezas_union/`: ejemplo en los dos formatos, con su huella (`esperado.json`), `material.json` y `CREDITS.md`.
- `references/EDL.md`: todo lo que acepta un EDL.
