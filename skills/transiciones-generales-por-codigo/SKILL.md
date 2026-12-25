---
name: transiciones-generales-por-codigo
description: "Úsala cuando un video editado por código con Pro Editor necesita una transición entre dos planos que no sea el corte seco: iris de color, fuga de luz, quemado con negativo, papel rasgado, mancha orgánica, garabatos, persiana de líneas, explosión radial, tapa de lente o temblor de pantalla; sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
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
| `tg_iris` | Color plano con grano y un círculo que ya nace abierto y crece dejando ver el siguiente | 3–6 | Cambio de tema en piezas de color plano | `color`, `centro`, `abre`, `tapa` (0 de fábrica) |
| `tg_fuga` | Fuga de luz de color que cruza y quema; el corte queda en el pico | 10–12 | Paso entre secciones de un ensayo | `color`, `color2`, `fuerza`, `polvo` |
| `tg_quemado` | Revientan primero las luces del plano, el nuevo cae del quemado, golpe negativo final | 6–8 | Archivo, película vieja | `color`, `negativo` 2 |
| `tg_rasgado` | Grietas dentadas que se abren como papel y descubren el plano de abajo | 12–24 | Collage, papel, revelar una respuesta | `abre`, `papel`, `semilla`, `grietas` (1 o 2), `paso` |
| `tg_mancha` | Espuma con burbujas (o pintura, con `"espuma": false`) que invade el cuadro | 14–30 | Agua, tinta, cambio suave con textura | `desde`, `espuma`, `color` |
| `tg_garabatos` | Rayones blancos a mano que invaden y se llevan el corte | 8–10 | Diario, pizarrón, enojo o caos | `trazos`, `color` |
| `tg_persiana` | Alterna umbral, rayado vertical y blanco cada 2–3 cuadros | 8–16 | Edits oscuros de alto contraste | `paso`, `umbral` |
| `tg_radial` | Hebras radiales con centro quemado y rebote | 6–10 | Golpe de energía entre secciones | `centro`, `trazos`, `color`, `doble`, `mancha` |
| `tg_tapa` | Una tapa de lente gira hacia la cámara hasta cubrir | 8–14 | Cambiar de lugar o de tiempo | `centro`, `color`, `cubre`, `forma`: `"tapa"` o `"liso"` |
| `tg_temblor` | Giro, reencuadre y barrido cada 2 cuadros que pierden fuerza hasta asentarse | 8–30 | Remate de tensión, falla | `paso`, `escala`, `espejo`, `giro`, `negativo` (0 de fábrica) |

## Reglas
- **Una transición es una excepción**: en las referencias hay 1 por cada 8–20 cortes secos. Si todas las uniones llevan
  transición, el video se siente lento.
- **Respeta los cuadros de la tabla** (están medidos a 30 fps; a 60 fps duplica). Más larga ya no es un corte.
- **Elige por significado**, no por gusto: la columna «Úsala para» dice qué comunica cada una.
- **Máximo 2 tipos distintos por pieza.** `tg_persiana` y `tg_temblor` parpadean rápido: una sola vez por pieza.
- El texto (subtítulos, gráficos) se dibuja encima y no se interrumpe.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16`. Las transiciones se calculan sobre el cuadro ya compuesto, así que no hay nada que ajustar por formato. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque. **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/tg_transiciones.py` a la carpeta `scripts/kit/fx/` de esa skill: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Marca las 2–4 uniones que cambian de sección y agrega ahí el `tin` (el plano anterior necesita material para
   `frames` cuadros más allá de su `dur`; si es una imagen fija, siempre lo tiene).
3. Revisa cada unión con `--range` o con una hoja de cuadros `--every 2`.

Origen de cada transición y lo que todavía no está hecho: `references/mina-referencias.md`.

## Con qué embona
| Si los estilos son de… | Usa |
|---|---|
| Papel, collage, cuaderno | `tg_rasgado`, `tg_mancha`, `tg_garabatos` |
| Película, archivo, viaje | `tg_fuga`, `tg_quemado`, `tg_tapa` |
| Color plano, gráfico | `tg_iris`, `tg_radial` |
| Alto contraste, falla | `tg_persiana`, `tg_temblor` |

Para que el cambio **diga** algo («hoy», «mientras»), usa el puente de `piezas-de-union`. Para que se elija sola midiendo los cuadros que se tocan, `montaje-por-bloques`.
