---
name: transiciones-generales-por-codigo
description: Úsala cuando un video editado por código con Pro Editor necesita una transición entre dos planos que no sea el corte seco: iris de color, fuga de luz, quemado con negativo, papel rasgado, mancha orgánica, garabatos, persiana de líneas, explosión radial, tapa de lente o temblor de pantalla; sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Transiciones generales por código

Skill general (no es un estilo): 10 transiciones que aparecen en el desarrollo completo de 9 reels de referencia y que
no estaban en ninguna skill porque los ejemplos solo cubrían sus primeros segundos. Todas se generan por código, sin
material, y se usan igual en cualquier EDL: se agrega un `tin` al plano que llega.

```json
{"src": "src/b.mp4", "dur": 60, "tin": {"type": "tg_iris", "frames": 5, "color": "#f2c230"}}
```

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/transiciones_generales`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o la transición no hace nada | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el `type` se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las 10 transiciones
| `type` | Qué se ve | Cuadros (medido) | Úsala para | Claves |
|---|---|---|---|---|
| `tg_iris` | Color plano tapa el plano y un círculo crece dejando ver el siguiente | 3–6 | Cambio de tema en piezas de color plano | `color`, `centro`, `tapa` |
| `tg_fuga` | Fuga de luz de color que cruza y quema; el corte queda en el pico | 10–12 | Paso entre secciones de un ensayo | `color`, `color2`, `fuerza` |
| `tg_quemado` | El plano se satura a crema, el nuevo cae del quemado, golpe negativo final | 6–8 | Archivo, película vieja | `color`, `negativo` 2 |
| `tg_rasgado` | Grietas dentadas que se abren como papel y descubren el plano de abajo | 12–24 | Collage, papel, revelar una respuesta | `abre`, `papel`, `semilla` |
| `tg_mancha` | Mancha de borde irregular (espuma, pintura) que invade el cuadro | 14–30 | Agua, tinta, cambio suave con textura | `desde`, `espuma`, `color` |
| `tg_garabatos` | Rayones blancos a mano que invaden y se llevan el corte | 8–10 | Diario, pizarrón, enojo o caos | `trazos`, `color` |
| `tg_persiana` | Alterna umbral, rayado vertical y blanco cada 2–3 cuadros | 8–16 | Edits oscuros de alto contraste | `paso`, `umbral` |
| `tg_radial` | Trazos radiales con centro quemado | 6–10 | Golpe de energía entre secciones | `centro`, `trazos`, `color` |
| `tg_tapa` | Una forma oscura crece hacia cámara hasta cubrir | 8–14 | Cambiar de lugar o de tiempo | `centro`, `color`, `cubre` |
| `tg_temblor` | Reencuadre, espejo y escala cada 2 cuadros | 8–30 | Remate de tensión, falla | `paso`, `escala`, `espejo`, `negativo` |

## Reglas
- **Una transición es una excepción**: en las referencias hay 1 por cada 8–20 cortes secos. Si todas las uniones llevan
  transición, el video se siente lento.
- **Respeta los cuadros de la tabla** (están medidos a 30 fps; a 60 fps duplica). Más larga ya no es un corte.
- **Elige por significado**, no por gusto: la columna «Úsala para» dice qué comunica cada una.
- **Máximo 2 tipos distintos por pieza.** `tg_persiana` y `tg_temblor` parpadean rápido: una sola vez por pieza.
- El texto (subtítulos, gráficos) se dibuja encima y no se interrumpe.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16`. Las transiciones se calculan sobre el cuadro ya compuesto, así que no hay nada que ajustar por formato. `formatos.jpg` muestra los dos.

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque.
2. Marca las 2–4 uniones que cambian de sección y agrega ahí el `tin` (el plano anterior necesita material para
   `frames` cuadros más allá de su `dur`; si es una imagen fija, siempre lo tiene).
3. Revisa cada unión con `--range` o con una hoja de cuadros `--every 2`.

Origen de cada transición y lo que todavía no está hecho: `references/mina-referencias.md`.
