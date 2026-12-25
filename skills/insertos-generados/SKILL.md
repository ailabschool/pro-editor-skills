---
name: insertos-generados
description: "Úsala cuando la voz de un video dice algo abstracto y no hay imagen que lo ilustre: genera por código insertos de 1–2 s (ramas o miradas que se encienden, dibujo que se llena de color, película rayada, papel rasgado, brochazos, fuego, tinta, campo de grano, doble exposición, aro de luz, pintura que se vuelve icono, iconos que se multiplican, plumón que subraya) y 4 transiciones de recorte; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Insertos generados, sin material

Skill general: 11 escenas, 4 transiciones y un efecto para ilustrar una frase cuando no tienes con qué. Se dibujan por código; solo `ig_rostro` e `ig_doble` necesitan un plano tuyo.

```json
{"scene": "ig_simbolico", "modo": "dibujo", "figura": "casa", "dur": 56, "sub": "primero fue una casa"}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/insertos_generados`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet, o usa las alternativas que dice la tabla |

## Escenas (`"scene"`)
| Escena | Qué se ve | Para decir | Claves |
|---|---|---|---|
| `ig_simbolico` | `"modo"`: `trazos` (ramas que crecen), `ojos` (miradas que se encienden), `dibujo` (línea que se llena de color y se quema) | crecer, ser visto, construir | `color`, `cuantos`, `figura` (`casa`, `montana`, `corazon`, `llave`, `foco`) |
| `ig_pelicula` | Película rayada, cinta y papel roto, 3 cuadros cada una | pasó el tiempo, recuerdo | `cada`, `paleta` |
| `ig_rostro` | Retrato a alto contraste que alterna positivo y negativo, líneas y franjas de los ojos | conflicto, encierro | `src`, `llena`, `palabra`, `rebanadas_en` |
| `ig_materia` | Papel rasgado, brochazos, fuego y tinta, 4 cuadros cada uno | cambio, emoción | `cada`, `paleta`, `orden` (0 papel, 1 brochazos, 2 fuego, 3 un brochazo, 4 tinta) |
| `ig_grano` | Campo de trazos que fluye, con o sin palabra | pausa, respiro | `texto`, `colores`, `vel` |
| `ig_doble` | Silueta de una persona llena de otra textura sobre un paisaje lavado | lo que alguien lleva dentro | `src`, `fondo`, `relleno`, `silueta`, `lava` |
| `ig_aro` | Aro de luz fijo mientras cambian los fondos | constancia | `srcs`, `cada`, `disco` |
| `ig_metamorfosis` | Mancha de luz que toma forma en cada destello | transformarse | `cada`, `lobulos`, `fuerza` |
| `ig_pintura` | Pintura simétrica que invade el plano, se vuelve luz y colapsa a un icono | llegar a la esencia | `src`, `forma` (`estrella`, `corazon`, `rombo`, `cuadro`, `circulo`), `paletas` |
| `ig_fichas` | palabra · icono · palabra, y luego 4 → 16 → 64 iconos | demasiadas tareas | `fichas` [{`a`, `icono`, `b`}], `remate` |
| `ig_punta` | Cámara pegada a un plumón que subraya una frase | conclusión | `texto`, `fondo`, `tinta` |

Iconos: `bandeja`, `avion`, `caja`, `foco`, `reloj`, `sobre`, `moneda`, `rayo`, `corazon`.

**Subtítulo fijo** en cualquier escena: `"sub": "texto"` y `"sub_estilo"`: `"negrita"` o `"maquina"` (máquina de escribir amarilla).

**Transiciones** (`"tin"`): `ig_astillas` (8–10 cuadros), `ig_remolino` (10–14), `ig_motas` (8–12), `ig_adelantado` (10–14: la persona del plano nuevo entra antes que su fondo).

**Efecto** (`"post"`): `{"type": "ig_estrobo", "start": 34, "dur": 16}`: normal, quemado, negro y franja invertida, 2 cuadros cada uno.

## Reglas
- Un inserto dura 1–2 s y **dice lo mismo que la voz en ese momento**. Si hay que explicarlo, es el inserto equivocado.
- Máximo 3 tipos de inserto distintos por pieza, con la misma paleta.
- `ig_pelicula`, `ig_materia`, `ig_rostro` e `ig_estrobo` destellan rápido: no los pongas seguidos y avisa si la pieza va a una pantalla pública.
- En `ig_rostro` e `ig_doble` usa a personas que dieron permiso. La cara se busca sola; si falla, da `"cara": [x, y de los ojos, ancho]` en fracción de la imagen.
- Sin MediaPipe, `ig_doble` usa la zona oscura (`"silueta": "oscura"`) y `ig_adelantado` un óvalo al centro.

## Con qué embona
- Va **encima de la voz**, entre dos planos de quien habla o de archivo. Antes: la cara. Después: la cara otra vez o una toma real.
- `ig_materia`, `ig_punta` e `ig_simbolico` en modo `dibujo` pegan con los estilos de papel; `ig_pelicula`, `ig_doble` e `ig_aro`, con los de película; `ig_fichas` e `ig_metamorfosis`, con los planos y digitales.
- Para una idea que sí tiene número o cita, mejor `piezas-de-datos` o `piezas-de-voz`.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y las composiciones se reacomodan (lado a lado en horizontal, apiladas en vertical). `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/insertos_generados/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/ig_insertos.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué hay en la skill
- `scripts/kit/fx/ig_insertos.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/insertos_generados/`: ejemplo con todas las técnicas, en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
