---
name: portadas-y-cierres
description: "Úsala para abrir, presentar o cerrar un video editado por código con Pro Editor: cortinilla de episodio con objeto 3D, cartel que se arma, diagonal con variantes, tarjeta de palabra gigante, lámina en zigzag, pantalla partida, producto revelado desde negro, apertura de trama, emblemas de luz, muro curvo de miniaturas, tríptico, hoja impresa, match cut en el mismo marco y cierre con marca; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Portadas, carteles y cierres

Skill general: 14 escenas completas para el principio, los cambios de tema y el final de una pieza. Usan tu texto y tus imágenes.

```json
{"scene": "pc_cierre", "dur": 96, "marca": "CUADERNO DE RUTA", "lema": "nuevas rutas cada semana"}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/portadas_cierres`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Escenas (`"scene"`)
| Escena | Qué se ve | Úsala para | Claves |
|---|---|---|---|
| `pc_apertura` | Trama que se aclara, palabras apiladas que entran estiradas, emblema y negativo | Abrir | `lineas`, `emblema`, `fondo` |
| `pc_objeto3d` | Casete, caja o libro en 3D que gira con etiqueta y satélites | Cortinilla de serie | `etiqueta`, `titulo`, `serie`, `cara` |
| `pc_cartel` | Cartel que se monta pieza por pieza | Lanzamiento, evento | `marca`, `titulo`, `pie`, `imagenes` |
| `pc_diagonal` | Panel diagonal con recorte que cambia de variante | 2–4 opciones | `variantes` [{`src`, `color`, `nombre`, `lineas`}] |
| `pc_tarjeta` | Tarjeta con palabra gigante que se releva | Una idea con varios nombres | `linea`, `palabras`, `pie` |
| `pc_zigzag` | 2–3 imágenes alternadas con su texto | Lista ilustrada | `items` [{`src`, `titulo`, `texto`}] |
| `pc_partida` | Video en medio cuadro y palabras que se acumulan en el otro | Frase con ritmo | `srcs`, `palabras`, `estilo` |
| `pc_revelado` | Producto que gira y se ilumina desde negro | Presentar algo | `src` o `titulo`, `palabras` |
| `pc_emblemas` | Formas de luz: contorno, relleno y estallido | Etapas, logros | `formas`, `rotulos`, `colores` |
| `pc_muro` | Muro curvo de miniaturas con palabra al centro | «Hay muchos» | `srcs`, `palabra` |
| `pc_triptico` | El plano se aleja y queda en una tira de tres | Comparar | `src`, `lados`, `rotulos` |
| `pc_hoja` | Una hoja impresa barre la escena con video en su foto | Informe, dato | `src`, `src2`, `titulo` |
| `pc_matchcut` | Dos planos en el mismo marco con rótulo que continúa | Antes y después | `src`, `src2`, `rotulo`, `rotulo2` |
| `pc_cierre` | Quemado, marca con falla, bloque quieto y salida quemada | Cerrar | `marca`, `lema`, `aliado` |

`emblema` y `formas` aceptan: `estrella`, `hexagono`, `rayo`, `gota`, `rombo`, `circulo`, `escudo`.

## Para afinar

| Pieza | Parámetros para afinarla |
|---|---|
| `pc_objeto3d` | `disposicion` ("lado"/otro), `brillo_en` |
| `pc_diagonal` | `indice` |
| `pc_partida` | `ultima_en_bloque`, `panel_oscuro` |
| `pc_revelado` | `grosor`, `semilla`, `inclina` |
| `pc_apertura` | `linea_acento` |
| `pc_emblemas` | `fondo`; formas `montana`, `destello` |
| `pc_muro` | `deriva`, `fondo` |
| `pc_triptico` | `marco` |
| `pc_hoja` | `texto`, `fecha`, `pie_foto`, `acento` |
| `pc_matchcut` | `zoom`, `zoom2`, `giro`, `acento` |
| `pc_cierre` | `acento` |

- `pc_triptico`: `final` es el ancho de cada hoja (16:9) o la base de su alto (9:16).
- **`pc_hoja` sin `texto` pone una crónica inventada**: en una pieza real manda siempre el tuyo.
- `emblema` y `formas` aceptan también `montana` y `destello`.

## Reglas
- **Una portada, un cierre** y, si la pieza pasa de 40 s, 1–2 cortinillas de tema. Más que eso la frena.
- La portada debe entenderse en el primer segundo y sin sonido.
- Deja la marca quieta 2.5–3 s al final.
- Usa solo marcas, productos y logotipos propios o con permiso.
- `pc_emblemas` y el quemado de `pc_cierre` tienen destellos: no los encadenes.

## Con qué embona
- **Portada → pregunta o toma**, nunca portada → otra portada. `pc_apertura` y `pc_diagonal` empatan con estilos de color plano; `pc_objeto3d`, `pc_revelado` y `pc_muro`, con los de película; `pc_cartel`, `pc_hoja` y `pc_matchcut`, con los de papel.
- Si quieres que la portada lleve la letra y el color exactos de una skill de estilo, usa `bl_capitulo` y `bl_cierre` (skills `piezas-de-voz` y `piezas-de-union`) con su piel.
- Usa `pc_cierre` **o** `bl_cierre`, no los dos.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y las composiciones se reacomodan (lado a lado en horizontal, apiladas en vertical). `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/portadas_cierres/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/pc_portadas_cierres.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué hay en la skill
- `scripts/kit/fx/pc_portadas_cierres.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/portadas_cierres/`: ejemplo con todas las técnicas, en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
