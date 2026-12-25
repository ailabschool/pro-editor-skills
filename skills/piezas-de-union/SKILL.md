---
name: piezas-de-union
description: "Úsala para unir partes distintas de un video editado por código con Pro Editor: puente que tapa el plano anterior, dice una palabra y destapa el siguiente (barras, círculo, papel rasgado, tinta, ventanas o disolvencia), tarjeta con tu foto y su pie, rótulo de nombre y cargo, ficha en la esquina y cierre con llamado; todo con el color, letra y movimiento de cualquiera de las skills de estilo, en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Piezas de unión

Lo que va entre dos bloques para que el cambio parezca decisión y no accidente.

```json
{"scene": "bl_puente", "piel": "montaje-collage-papel", "dur": 18, "forma": "rasgado", "texto": "mientras", "clean": true}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/piezas_union`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las piezas
| Pieza | Dónde va | Qué se ve | Claves |
|---|---|---|---|
| `bl_puente` | `scene` | Tapa el último cuadro del plano anterior con el color de la piel, dice una palabra (opcional) y destapa el siguiente | `texto`, `forma`, `color`; 12 cuadros sin palabra, 18–20 con palabra |
| `bl_tarjeta` | `scene` | Tu foto o clip en el marco de la piel (cinta, polaroid, esquineros, redondo) con título y pie | `imagen` (ruta o {`src`, `look`}), `titulo`, `pie`, `lado`, `proporcion` |
| `bl_cierre` | `scene` | Llamado grande, marca y cuenta | `texto`, `marca`, `cuenta`, `logo` (PNG con transparencia), `toma` |
| `bl_rotulo` | `gfx` | Nombre y cargo sobre la toma; entra y se guarda solo | `nombre`, `cargo`, `piel`, `lado`, `placa: false` |
| `bl_ficha` | `gfx` | Dato chico en una esquina | `valor`, `sufijo`, `texto`, `piel`, `esquina` |
| `bl_anidado` | `scene` | El EDL completo de otra skill como un solo plano, con sus propios cuadros por segundo, subtítulos y acabado | `edl`, `de`, `a`, `velocidad`; el plano lleva `"clean": true` |

**Formas de puente**: `barras` (rápido, gráfico), `circulo` (entrar o salir de un punto), `rasgado` y `tinta` (papel), `ventanas` (digital, acción), `disolver` (lento, cine). Si no dices cuál, usa la de la piel.

## La piel: por qué se ve como el mismo video
`"piel"` es el nombre de una skill de estilo. Trae su fondo, tinta, acento, letra, forma de entrar, énfasis, adorno y acabado, así que la pieza sale vestida como el montaje que la rodea.

- Hay 42 pieles: `python3 scripts/kit/bloques.py --pieles` las lista. `ai-lab-school` es la de la marca.
- Piel propia: `"piel": {"como": "montaje-biografia-texto-grande", "acento": "#00b37e"}` hereda todo y cambia solo lo que digas.
- En los textos, `*palabra*` lleva el énfasis de la piel (color, caja, subrayado, cursiva, resplandor…) y `|` fuerza el salto de renglón.
- `"toma": {"src": "clip.mp4"}` pone tu video de fondo, ya etalonado como la piel. `"golpes": [cuadros]` mete cada elemento en el cuadro que diga la voz.

## Reglas
- Un puente **explica un cambio**: de tiempo («hoy»), de lugar («mientras»), de tono («pero»). Si no hay cambio, corta en seco.
- Máximo un puente con palabra cada 15 s.
- El puente lleva la piel del bloque que **llega**, para que el color anuncie lo que viene. Lleva la del que se va solo cuando cierras un tema.
- La palabra del puente: una, dos como mucho.
- Rótulo: la primera vez que aparece la persona, 2–3 s. No lo repitas.
- Cierre: 2.5 s quieto. Un solo llamado.

## Con qué embona
Entre dos skills que no pegan directo (míralo con `python3 scripts/kit/bloques.py --combina skill-a skill-b`). Para transiciones que mezclan los dos planos sin color de por medio, usa `transiciones-generales-por-codigo`.

## Cómo usarla
1. **Con el ensamblador** (lo más fácil): escribe un `montaje.json` y corre `python3 scripts/kit/bloques.py montaje.json --formato 9:16`. Une planos de otras skills con estas piezas y avisa si algo no embona. Su guía está en la skill `montaje-por-bloques`.
2. **Dentro de un EDL tuyo**: pega la escena tal cual. Lleva `"clean": true` y `"acabado": true` para que use el acabado de su piel y no el del EDL.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. **Para usarla junto a otra skill del kit**, copia a su carpeta `scripts/kit/`: `fx/bl_bloques.py`, `pieles.json`, `bloques.py` y las fuentes que falten en `fonts/`. Las skills de estilo ya las traen para su propia piel.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto busca solo el cuerpo más grande que quepa con renglones parejos, y en vertical se queda en el área que no tapan los botones de Reels, TikTok o Shorts. También sirven 1:1 y 4:5. `formatos.jpg` muestra los dos principales.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Qué hay en la skill
- `scripts/kit/fx/bl_bloques.py`: las piezas. `scripts/kit/pieles.json`: las pieles. `scripts/kit/bloques.py`: el ensamblador. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/piezas_union/`: ejemplo en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/EDL.md`: todo lo que acepta un EDL.
