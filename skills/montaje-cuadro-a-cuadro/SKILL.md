---
name: montaje-cuadro-a-cuadro
description: Úsala para montar por código un video corto con acabado de cine cuando una plantilla o un EDL se queda corto: cada bloque es un módulo de Python con cuadro(n), con tomas reales en empuje continuo de 0.20, letra con peso que entra en la palabra dicha, texto detrás de la figura y uniones donde un elemento de una escena se vuelve la siguiente; corrige solo unos cuadros, une todo en una compresión y entrega sin metadatos. En 9:16 y 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible.
---

# Montaje cuadro a cuadro

Cada bloque del video es un archivo `.py` con una función `cuadro(n)` que devuelve la imagen del cuadro `n`. Cuesta más que llenar un EDL, pero permite que nada se vea a plantilla: cada frase tiene su escena.

![El ejemplo en 9:16 y 16:9: palabra junto a la figura, la O de AMIGO que se abre a la toma siguiente, letra donde no hay cara y letras que pierden el piso](ejemplo.jpg)

## Cuándo sí y cuándo no

| Situación | Usa |
|---|---|
| Un retrato, ensayo o corto donde cada frase merece su escena | **esta skill** |
| Un estilo ya medido que te sirve tal cual | la skill de ese estilo, con su EDL |
| Partes de varios estilos ya hechos | `montaje-por-bloques` |
| Solo tarda el render | `granja-render-por-tramos` |

## Antes de usarla

1. `pip install opencv-python pillow numpy` y **ffmpeg** en el PATH.
2. Prueba el ejemplo (5 s). Debe terminar en «120 cuadros, 5.00 s, sin metadatos»:

```bash
python3 scripts/kit/une_modulos.py scripts/examples/cuadro_a_cuadro/montaje.json --bloque a b --sale ver.mp4        # 9:16
python3 scripts/kit/une_modulos.py scripts/examples/cuadro_a_cuadro/montaje_169.json --bloque a b --sale ver169.mp4  # 16:9
```

## Pasos

1. **Material primero.** Consigue tomas en movimiento antes de diseñar. Las fotos fijas, 20 % del tiempo como máximo y siempre en capas. Un video hecho solo de fotos con zoom se ve generado, por buena que sea la letra.
2. **Mira todo el material** en una hoja con el número de cuadro y anota los cortes internos de cada clip, para no cruzarlos.
3. **Tiempos**: `palabras.json` con `voz-a-palabras-json`. Todo cae en la palabra dicha: `E.dice("amigo")` da su cuadro.
4. **Reparte en bloques** de 10 a 35 s en `montaje.json`. El número de cuadro es global: no se reinicia en cada bloque.
5. **Por cada frase decide la escena** con las skills de estilo: lee su `SKILL.md` y toma la técnica, no su ejemplo. Dos frases seguidas no usan la misma.
6. **Escribe el módulo** con `kit/cuadro.py`. Revisa con `--hoja` y mira cuadros **seguidos** en cada entrada y cada unión: ahí se notan los errores.
7. **Corrige por pedazos**: `--parche a 440 464` rehace 24 cuadros y los pone encima del bloque.
8. **Uniones**: `--uniones uniones.jpg` enseña tres cuadros antes y tres después de cada una.
9. **Sonido**: cada módulo trae su lista `SFX`; `--efectos sfx.json` las junta y quita los que quedan pegados. Mezcla con `diseno-sonoro-partitura`.
10. **Final**: `--wav mezcla.wav --sale final.mp4`. Se niega si falta o sobra un cuadro, y deja el archivo sin metadatos. Después, `destellos.py` y `revision-y-exportacion-final`.

## Lo que hace que se vea caro

- **Empuje continuo de 0.20** en toda toma: `zoom20(n, desde, hasta)` va de 1.00 a 1.20 mientras la toma vive. Suave, sin golpes, casi siempre hacia adentro. Se mueve la imagen; la letra no se sale.
- **Peso**: la palabra sube desde una orilla invisible, se pasa poco y asienta en 4 a 8 cuadros (`sube`). Todo lo que entra también sale.
- **Desenfoque de verdad** en lo rápido: `estela(f, n, 9)` promedia la escena en nueve instantes. Con tres se ven fantasmas.
- **Tres planos** que se mueven distinto: fondo, figura, letra o algo delante.
- **Uniones con motivo**: la O de una palabra se abre y deja ver la siguiente toma, una puerta cierra y abre en otro lugar, un objeto cruza y arrastra el corte. Cada tipo, una vez por bloque.
- **Un cambio cada 0.5 a 1.2 s**, en la palabra, y **un respiro** por bloque.
- **La letra va donde no hay cara.** En 9:16 un rostro llena el cuadro y la palabra detrás no se lee: pásala al pecho o arriba. En 16:9 sí hay lado libre. El ejemplo resuelve los dos.

## Antes de darlo por bueno: qué se puede entender mal

Mira cada escena sin sonido y pregúntate qué vería alguien que no conoce tu intención.

| Pasó | Se entendía | Quedó |
|---|---|---|
| Una silueta clara se oscurecía al «corromperse» | que lo oscuro es lo malo, en un video contra el racismo | una silueta en el color de acento que pierde su color |
| Una grieta cruzaba la palabra «quebrado» | una palabra tachada | las letras pierden el piso y caen |

## Repartir el trabajo entre agentes

Sirve con videos de más de un minuto. Dale a cada uno un bloque y este encargo: cuadros exactos, material permitido y vetado, qué técnica no repetir, las [reglas visuales](https://github.com/ailabschool/pro-editor-skills/blob/main/docs/REGLAS-VISUALES.md) y la entrega (`<id>.py` con `cuadro(n)` y `SFX`). Quien coordina revisa todo junto: un bloque que se ve bien solo puede repetir la escena del vecino.

Con 8 GB de memoria, dos renders a la vez y tramos de 100 cuadros como máximo; con más, el sistema los mata sin avisar.

## Si algo sale mal

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «trae 490 cuadros y debían ser 491» | el módulo cortó antes | revisa `desde` y `hasta` en `montaje.json` |
| Un parche no aparece | el bloque se rehizo después | vuelve a hacer el parche |
| La toma tiembla al acercarse | redondeas la posición | usa `encuadra`, que trabaja en subpíxel |
| Un salto a media toma | el clip trae un corte interno | cambia el inicio o usa otra toma |
| El clip se ve pintado | se aumentó de tamaño con IA a toda fuerza | mezcla la mitad con el original |

## Ejemplo

`scripts/examples/cuadro_a_cuadro`: `a.py` y `b.py`, 120 cuadros, sin voz ni sonido, con tomas de «Sintel» (Blender Foundation, CC BY 3.0). El crédito que piden está en su `CREDITS.md`.

## Lo que no hace

No escribe el guion, no consigue permisos de las tomas y no mezcla el sonido. Si usas clips de una película, revisa tú si puedes publicarlos.
