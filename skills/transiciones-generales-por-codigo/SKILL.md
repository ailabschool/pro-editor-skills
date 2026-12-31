---
name: transiciones-generales-por-codigo
description: "Úsala cuando un video editado por código con Pro Editor necesita una transición entre dos planos que no sea el corte seco: iris de diafragma, fuga de luz, quemado con negativo, papel rasgado, mancha orgánica, garabatos de lápiz graso, persiana de líneas, explosión radial, tapa de lente o temblor de pantalla; sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Transiciones generales por código

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`tg_garabatos` queda en corte seco). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Skill general (no es un estilo): 10 transiciones que se agregan con un `tin` al plano que **llega**. Se generan por código, sin material.

```json
{"src": "src/b.mp4", "dur": 60, "tin": {"type": "tg_fuga", "frames": 12, "color": "#ff7a3c", "color2": "#ffd9a0"}}
```

El ejemplo es una pieza completa, «Un rollo trae doce fotos» (20 s). Cada transición es un accidente del rollo y la frase dice cuál. Esa es la regla de la skill: **si no puedes decir con palabras qué le pasó a la imagen, va corte seco.**

| Segundo | Lo que dice | Transición | Dónde está puesta |
|---|---|---|---|
| 3.5 | La primera salió movida | `tg_temblor` 22 c, sin espejo, `escala` .30 | Entrada de la foto: ella misma tiembla y se asienta |
| 6.5 | A la segunda le entró luz | `tg_fuga` 12 c | Dentro de la misma toma, entre dos momentos: la luz le cae a la foto, no a la unión |
| 8.8 | La tercera se quemó | `tg_quemado` 8 c, 2 de negativo | A contraluz: revienta la ventana, que ya era lo más claro |
| 10.5 | Se me olvidó quitarle la tapa | `tg_tapa` 16 c hacia un plano negro | La foto que sigue es la tapa: 20 cuadros en negro con la frase |
| 13.3 | Ésta la rompió él | `tg_rasgado` 20 c | Se rompe la foto anterior y aparece la siguiente |
| 14.5 | Otras seis, y nada | `tg_garabatos` 8 c, dos veces, y luego corte seco | Tachadas con lápiz graso, cada vez más rápido |
| 16.6 | Me quedé con una | `tg_iris` 9 c, negro, `abre` .10 | El diafragma abre sobre la única que sirvió |

Las diez, una tras otra y con el mismo rodaje, están en `edl_catalogo_169.json` y `edl_catalogo_916.json`.

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies.
2. **Trae las tomas**: `python3 scripts/kit/material.py scripts/examples/transiciones_generales` (internet y ffmpeg, unos minutos). Se usan dentro de un video pero no se reparten sueltas; por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/transiciones_generales`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | Falta el paso 2 o el EDL nombra un clip que no está | Corre `material.py`, o pon tu archivo con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| La transición no hace nada | Falta el plugin en `scripts/kit/fx/`, o el `tin` quedó en el plano que sale | Copia el kit completo; el `tin` va en el plano que **llega** |
| Se congela el plano que sale | No le queda material después de su `dur` | Déjale `frames` cuadros de sobra |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las 10 transiciones

Los cuadros están medidos en las referencias a 30 fps; a 24 fps usa el número de abajo del rango.

| `type` | Qué se ve | Cuadros | Se ve bien | La echa a perder |
|---|---|---|---|---|
| `tg_iris` | Hoja lisa con un círculo que crece y deja ver B | 5–9 | `color` casi negro (`#0b0a09`), `abre` .10, `centro` en los ojos | Amarillo o naranja de lado a lado; nacer ya muy abierto si la idea es «diafragma» |
| `tg_fuga` | Luz que cruza y quema; el corte va en el pico | 10–12 | `color` naranja quemado con `color2` crema; que entre por el lado de la ventana | Rosa o morado sobre piel; ponerla en cada unión |
| `tg_quemado` | Revientan las luces de A, B baja desde crema y remata en negativo | 6–9 | A con una zona clara grande (ventana, cielo); `negativo` 2 | A oscuro y parejo: no hay qué quemar |
| `tg_rasgado` | A es una hoja que se rasga en tiras | 14–24 | A con una cara o un objeto que valga romper; `semilla` elegida mirando dónde pasa la grieta | Dos planos parecidos: no se entiende qué se rompió |
| `tg_garabatos` | Rayones a mano que se llevan el corte | 8–10 | Dos o tres seguidas sobre planos cortos, para tachar | Una sola, suelta y sin motivo |
| `tg_tapa` | Una tapa de lente vuela a cámara y cubre | 14–18 | Hacia un plano negro donde siga la frase | Volver enseguida a una imagen clara |
| `tg_temblor` | Reencuadre, giro y exposición cada 2 cuadros hasta quedarse quieto | 16–24 | Sobre algo que ya se mueve; `escala` .30, `espejo` 0 | `espejo` alto con personas: la cara se duplica |
| `tg_mancha` | Espuma, o líquido con `"espuma": false` | 16–30 | Mar o río con espuma; revelador con `"espuma": false` | Espuma sobre un interior |
| `tg_persiana` | Umbral, trama de líneas y barrido cada 2 cuadros | 8–12 | Planos con siluetas claras | Retratos con poca luz |
| `tg_radial` | Estallido de hebras con el centro quemado | 7–10 | Un golpe (flash, impacto), `centro` en el punto del golpe | Usarla para «dar energía» |

Más claves: `tg_fuga` `fuerza`, `polvo` · `tg_rasgado` `abre`, `papel`, `grietas` (1 o 2), `paso` · `tg_mancha` `desde`, `color` · `tg_garabatos` `trazos`, `color` · `tg_persiana` `paso`, `umbral`, `linea` · `tg_radial` `trazos`, `color`, `doble`, `mancha` · `tg_tapa` `centro`, `color`, `cubre`, `forma` (`"tapa"` o `"liso"`) · `tg_temblor` `paso`, `giro`, `sobre` (`"A"`: tiembla el que sale) · `tg_iris` `tapa` (fracción de cuadros en color liso).

## Tres maneras de ponerla
1. **Entre dos planos** (lo normal): `tin` en el que llega.
2. **Dentro de la misma toma**: parte el plano en dos, adelanta el `in` del segundo y ponle ahí el `tin`. El accidente le pasa a la imagen. Así están la fuga y el temblor del ejemplo.
3. **Hacia negro**: el plano que llega es `{"src": "black", "dur": 36}` con su `tin`. Sirve para la tapa y para callar todo antes del final.

## Reglas
- Una transición es una excepción: en las referencias hay 1 por cada 8–20 cortes secos. El ejemplo tiene siete porque el rollo **es** el tema; en una pieza normal usa una o dos.
- Si algo se repite, que se acelere: en el ejemplo, las seis fotos malas van de 30 a 13 y a 8 cuadros.
- `tg_persiana`, `tg_radial` y `tg_temblor` parpadean rápido: una sola vez por pieza.
- El texto se dibuja encima y no se interrumpe. Déjalo chico y en una orilla para que no compita.
- Iguala el color de los dos planos antes de unirlos. Si uno viene plano y el otro no, la transición se nota falsa. El ejemplo usa dos `look`, uno para la casa y otro para la cámara.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Las transiciones se calculan sobre el cuadro ya compuesto y no hay nada que ajustar, salvo `centro` en `tg_iris` y `tg_radial`: en vertical la cara queda en otro lado. Las tomas sí llevan su encuadre por formato (tabla `CX` del ejemplo). Si una cara no cabe en vertical, no la recortes: el ejemplo cierra con la foto cuadrada sobre negro (`cam.s` .55), como la copia que se quedó. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/transiciones-generales-por-codigo.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque. **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/tg_transiciones.py` a la carpeta `scripts/kit/fx/` de esa skill. En el repo completo ya están juntos.
2. Marca la unión donde a la imagen le pasa algo y agrega ahí el `tin`.
3. Revisa cada unión con una hoja de cuadros `--every 2`.
4. Sonido con `diseno-sonoro-por-cortes`: el golpe va en el cuadro del corte, no en el arranque de la transición (en `tg_fuga` y `tg_quemado`, a la mitad; en `tg_tapa`, cuando cubre).

Origen de cada transición y lo que todavía no está hecho: `references/mina-referencias.md`.

## Con qué embona
| Si los estilos son de… | Usa |
|---|---|
| Papel, collage, cuaderno | `tg_rasgado`, `tg_garabatos` |
| Película, archivo, viaje | `tg_fuga`, `tg_quemado`, `tg_tapa`, `tg_iris` |
| Agua, tinta, laboratorio | `tg_mancha` |
| Alto contraste, falla | `tg_persiana`, `tg_temblor`, `tg_radial` |

Para que el cambio **diga** algo («hoy», «mientras»), usa el puente de `piezas-de-union`. Para que se elija sola midiendo los cuadros que se tocan, `montaje-por-bloques`.

**Qué cambió en esta versión**: el ejemplo pasó de una lista de transiciones sobre paisajes a una pieza filmada donde cada una tiene motivo. Las claves y los nombres son los mismos; un EDL anterior sigue corriendo igual.
