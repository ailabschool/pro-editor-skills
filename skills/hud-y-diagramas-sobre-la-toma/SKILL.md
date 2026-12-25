---
name: hud-y-diagramas-sobre-la-toma
description: "Úsala para poner datos encima de un plano en un video editado por código con Pro Editor: HUD de vigilancia con cajas que siguen puntos, rastreo con coordenadas, geometría y fórmulas que se trazan, neón dibujado a mano sobre imagen en umbral, cintillo de noticia con fecha, recuadro con un segundo video y ráfaga de titulares; sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Datos sobre la imagen: HUD, rastreo y diagramas

Skill general: 7 técnicas (más un efecto) que convierten un plano cualquiera en «algo que se está analizando». Se ponen como `gfx` sobre planos de cualquier skill del kit.

```json
{"src": "src/clip.mp4", "dur": 60, "gfx": [{"type": "hd_vigilancia", "start": 0, "dur": 60, "auto": 4, "rotulo": "ENTRADA NORTE", "alerta": "MOVIMIENTO"}]}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/hud_diagramas`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las técnicas
| Nombre | Dónde va | Qué se ve | Claves |
|---|---|---|---|
| `hd_vigilancia` | `gfx` | Marco de cámara, regla que corre, cajas de detección con coordenadas, rótulo que se teclea y alerta | `puntos` o `auto`, `rotulo`, `alerta`, `alerta_en` |
| `hd_rastreo` | `gfx` | Puntos unidos por líneas con coordenadas, trozos del plano corridos y golpes en negativo | `puntos` o `auto`, `losetas`, `negativos` |
| `hd_diagrama` | `gfx` | Círculos, ejes, triángulo, ángulo, espiral y fórmulas que se trazan uno a uno | `x`, `y`, `radio`, `figuras`, `formulas` |
| `hd_neon` | `gfx` | Marco, subrayado, círculo, flecha o palabra a mano, luminosos, que tiemblan y se queman | `forma`, `texto`, `color`, `quema` |
| `hd_cintillo` | `gfx` | Banda de noticia con titular que corre y caja de fecha | `texto`, `fecha`, `acento` |
| `hd_testigo` | `gfx` | Ventana chica con un segundo video y luz que late | `src`, `esquina`, `rotulo` |
| `hd_titulares` | `scene` | 10–15 titulares de 2 cuadros con subtítulo fijo | `titulares`, `cada`, `sub`, `medios` |
| `hd_umbral` | `post` (con `"pre": true`) | Pasa el plano a grabado de dos tintas para que el neón resalte | `papel`, `tinta`, `umbral` |

**A qué se pegan los puntos**: `"puntos": [[x, y], …]` en fracción del cuadro, o `"auto": N` para que busque N esquinas del propio plano y las siga con suavizado.

## Para afinar

| Pieza | Parámetros para afinarla |
|---|---|
| `hd_vigilancia` | `sigue`, `caja` (y 3.er valor por punto), `letra`, `apaga`, `tinte`, `acento`, `certeza`, `reloj`, `barre`, `lineas` |
| `hd_rastreo` | `apaga`, `tinte`, `acento`, `separa`, `letra`, `rotulo` |
| `hd_diagrama` | `fondo` (oscuro/quemado/ninguno), `papel`, `acento`, `letra`, `apaga` |
| `hd_neon` | formas `tache` y `corona`, `fuente`, `subraya`, `apaga` |
| `hd_umbral` | `trama` (lineas/puntos/plana), `paso`, `gamma`, `vineta`, `luz` |
| `hd_cintillo` | `seccion` (null la quita), `pie`, `espera` |
| `hd_testigo` | `fuga2`, `radio`, `filo`, `apaga`, `letra`, `esquina` acepta "abajo"/"centro" |
| `hd_titulares` | `resalta`, `fotos`, `fecha`, `alto_sub`, `acento` |

`auto` y `sigue` rastrean el plano cuadro por cuadro: un cuadro suelto (`--still`) puede salir apenas distinto que en el render completo.

## Reglas
- Los datos deben ser **verdaderos o claramente decorativos**. No pongas nombres, placas ni ubicaciones de personas reales.
- Los titulares y los medios son tuyos o inventados: no uses cabeceras de periódicos reales.
- Una capa de datos a la vez, 1.5–3 s. Dos HUD encimados se vuelven ruido.
- `hd_titulares` y los `negativos` destellan rápido: una sola vez por pieza.
- El neón necesita fondo oscuro o en umbral; sobre un plano claro se pierde.

## Con qué embona
- **Antes**: el mismo plano sin datos, medio segundo, para que se note que algo lo está leyendo. **Después**: `bl_dato` con la conclusión del análisis.
- Le va a `edit-motivacional-hud-palabras`, `montaje-documental-hipercorte`, `glitch-onirico-terminal` y `siluetas-alto-contraste` (neón sobre `hd_umbral`).
- En papel (`montaje-collage-papel`, `cuaderno-mapa-mental-dibujado`) usa solo `hd_diagrama` con `"fondo": "quemado"`.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y las composiciones se reacomodan (lado a lado en horizontal, apiladas en vertical). `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/hud_diagramas/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/hd_hud_diagramas.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué hay en la skill
- `scripts/kit/fx/hd_hud_diagramas.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/hud_diagramas/`: ejemplo con todas las técnicas, en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
