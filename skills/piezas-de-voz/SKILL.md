---
name: piezas-de-voz
description: "Úsala cuando en un video editado por código con Pro Editor la frase importe más que la imagen: cita con autor, pregunta que se contesta después, lista en la que cada punto corta a su toma, definición de diccionario o separador de capítulo. El texto va chico y con aire encima de la toma, que sale de foco para cederle el cuadro, con la letra, el color y el movimiento de cualquiera de las skills de estilo, en 16:9, 9:16, 1:1 y 4:5. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Piezas de voz

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (el énfasis `subrayado`, `circulo` y `tachado` no traza nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Para cuando la frase importa más que la imagen. No son láminas: la frase entra **encima de la toma**, chica, donde hay aire. La imagen se ve nítida unos cuadros, sale de foco y le cede el cuadro.

```json
{"scene": "bl_cita", "piel": "montaje-documental-archivo-tipografico", "dur": 76, "texto": "Echando a perder | se *aprende*.", "autor": "Refrán popular", "comillas": false,
 "lugar": "izq", "toma": {"src": "src/ventana.mp4", "in": 0.4, "luz": 0.72}, "clean": true, "acabado": true}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/piezas_voz`. Baja 18 clips de Mixkit y los corta igual (3–6 minutos). No vienen en el paquete porque su licencia deja usarlos dentro de un video, también comercial, pero no redistribuirlos sueltos.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/piezas_voz`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las piezas (`"scene"`)
| Escena | Qué se ve | Úsala cuando | Claves |
|---|---|---|---|
| `bl_cita` | La frase entra palabra por palabra; debajo, una raya fina, el autor y su cargo. Las comillas cuelgan en el margen | Alguien más lo dijo mejor | `texto`, `autor`, `cargo`, `comillas: false` |
| `bl_pregunta` | La pregunta sobre la toma. Con `respuesta`, en el cuadro `cuando` corta a otra toma (o a negro) y la respuesta queda sola | Abrir un tema y cerrarlo | `texto`, `etiqueta`, `respuesta`, `cuando`, `toma_respuesta`, `lugar_respuesta` |
| `bl_lista` | Puntos que llegan de uno en uno; los anteriores se apagan. Si un punto trae `toma`, el fondo corta a ella al decirlo | Pasos, razones, requisitos | `titulo`, `puntos`: `["…"]` o `[{"texto", "toma"}]`, `golpes`, `cierra_junto` |
| `bl_definicion` | Palabra, clase, una raya y el significado, como en un diccionario | Un término que el público no conoce | `palabra`, `silabas`, `clase`, `texto`, `nota` |
| `bl_capitulo` | «Parte 1 de 3», el título y tantas marcas como partes | Cambio de tema en piezas de más de 40 s | `numero`, `de`, `titulo`, `etiqueta` |

**Comunes a todas**: `toma` {`src`, `in`, `cam`, `look`, `luz`, `desenfoque`, `desde`, `en`, `apaga`}, `lugar` (`izq`, `centro`, `der`, `abajo-izq`…), `golpes` (cuadro de cada palabra o punto), `espera` (cuadros de toma limpia antes del texto: 5; en un gancho, 0) y `tam`.

## Medidas que funcionan (sacadas de los reels)
| Qué | En el reel (alto del cuadro) | Aquí (lado corto) |
|---|---|---|
| Pregunta o título | 5–8 % | 6.8 % |
| Cita | 3–6 % | 4.9 %; sube con 6 palabras o menos, baja si pasan de 14 |
| Definición, texto de apoyo | 2–4 % | 3 % |
| Autor, clase, «Parte 1 de 3» | 1.5–2.2 % | 1.9–2.3 % |
| Énfasis | una palabra, en cursiva o en el acento | igual: nunca dos |

`luz` depende de la toma: .60 en una clara, .85 en una que ya es oscura. Detrás del renglón se oscurece solo un poco más, sin que se note el borde. Si no distingues qué hay detrás del texto, súbela.

**Lo que la echa a perder**: pantalla de color liso, la frase de orilla a orilla, comillas gigantes, todo en negrita, más de una palabra resaltada, texto encima de la cara. Si lo importante está a la derecha, el texto va a la izquierda, y al revés.

## Una página clara, una sola vez
En el ejemplo todo es oscuro menos la definición, que usa una piel de papel (`tinta-particulas-tipografia`): la cara de la pintora queda **impresa** en la hoja. Ese cambio de luz es el golpe del video; si lo repites, deja de serlo.

## La piel: por qué se ve como el mismo video
`"piel"` es el nombre de una skill de estilo. Trae su letra, tinta, acento, medidas, forma de entrar, lugar y acabado.

- Hay 42: `python3 scripts/kit/bloques.py --pieles` las lista. `ai-lab-school` es la de la marca.
- A tu medida: `"piel": {"como": "zoom-infinito-mosaico", "acento": "#e8b35c", "finish": {…}}` hereda todo y cambia solo lo que digas. Para no repetirla en cada plano, ponla una vez arriba del EDL en `"piel_edl"`.
- En los textos, `*palabra*` lleva el énfasis de la piel (cursiva, color, caja, subrayado…) y `|` parte el renglón.

## Reglas
- **Cita textual, con autor real y permiso si es de un cliente.** No inventes testimonios. Si es un dicho, dilo («Refrán popular»). Si la frase es tuya, fírmala o quita las comillas.
- Máximo 14 palabras por cita y 7 por pregunta. Se leen unas 17 letras por segundo: `bloques.py` hace la cuenta.
- Lista: 3 puntos ideales, 5 máximo, de 1 a 5 palabras cada uno. La toma de cada punto enseña ese verbo.
- La pregunta del principio se contesta al final, con las mismas palabras.
- No pongas dos piezas de voz seguidas sin una toma limpia en medio.

## Receta del ejemplo: «El arrepentimiento» (21.1 s)
| Segundo | Qué pasa |
|---|---|
| 0.0 | Tres cortes en el estudio: el pincel, la cara, la mano |
| 1.6 | **Pregunta**: «¿Cuántos cuadros hay debajo de este?» |
| 4.0 | **Capítulo**: «Lo que quedó debajo» |
| 6.0 | **Definición** en página clara: «arrepentimiento» |
| 9.5 | Tres cortes de respiro |
| 10.7 | **Cita**: «Echando a perder se aprende.» |
| 13.9 | **Lista**, un corte por punto: mirar, borrar y volver a mirar |
| 17.6 | La misma **pregunta** y su respuesta: «Los que hicieron falta.» |

## Con qué embona
La pregunta va antes del dato o del capítulo. La definición, antes de discutir el término. La cita, después de la cara de quien habla. Para letra que convive con la persona (detrás, recortada, en órbita), usa `texto-y-escena`.

## Cómo usarla
1. **Con el ensamblador** (lo más fácil): escribe un `montaje.json` y corre `python3 scripts/kit/bloques.py montaje.json --formato 9:16`. Une planos de otras skills con estas piezas y avisa si algo no embona. Su guía está en la skill `montaje-por-bloques`.
2. **Dentro de un EDL tuyo**: pega la escena tal cual. Lleva `"clean": true` y `"acabado": true` para que use el acabado de su piel y no el del EDL.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. **Para usarla junto a otra skill del kit**, copia a su carpeta `scripts/kit/`: `fx/bl_bloques.py`, `pieles.json`, `bloques.py` y las fuentes que falten en `fonts/`. Las skills de estilo ya las traen para su propia piel.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto y en vertical todo se queda en el área que no tapan los botones de Reels, TikTok o Shorts. El vertical no es un recorte: varias de sus tomas se filmaron de pie y el texto baja al tercio inferior. También sirven 1:1 y 4:5.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-de-voz.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Qué hay en la skill
- `scripts/kit/fx/bl_bloques.py`: las piezas. `scripts/kit/pieles.json`: las pieles. `scripts/kit/bloques.py`: el ensamblador. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/piezas_voz/`: ejemplo en los dos formatos, con su huella (`esperado.json`), `material.json` y `CREDITS.md`.
- `references/EDL.md`: todo lo que acepta un EDL.
