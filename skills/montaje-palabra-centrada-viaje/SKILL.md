---
name: montaje-palabra-centrada-viaje
description: "Úsala para editar por código un reel de viaje con una palabra al centro: gancho de 3–4 s con bloque de palabras apretadas de tamaños mezclados, luego una sola palabra blanca centrada al ritmo de la voz sobre tomas quietas con etalonaje de película, y final que regresa a la toma del gancho para el bucle; en 16:9, 9:16 o 1:1. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «palabra centrada sobre tomas de viaje»

Estilo medido cuadro por cuadro en dos reels de Instagram
([DdNV-5dRAqI](https://www.instagram.com/reel/DdNV-5dRAqI/) y [Df_HqhsOl46](https://www.instagram.com/reel/Df_HqhsOl46/))
y hecho con el motor `proedit` y el plugin `pv_palabra_viaje`. Solo visual: la voz y la música van aparte.

**La idea**: un texto que se lee en voz baja, y una pantalla que no compite: enseña **una sola palabra, la que se está
diciendo**, sobre tomas tranquilas. Los primeros 3 segundos enganchan con la frase completa armada en un bloque.

El ejemplo es **«La ventana»** (24.2 s), un viaje a la nieve: hay gente que te deja la ventana. Cada frase tiene la toma
que la dice («camina del lado del frío» son dos personas que cruzan la cumbre; «porque las tomó», alguien con la cámara en la mano),
y el final, «déjale la ventana», regresa a la ventanilla del avión donde empezó.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/palabra_viaje`. Son 9 cortes de Mixkit con licencia «Free»; se pueden usar dentro de un video pero no redistribuir sueltos, por eso no vienen en el paquete. Tarda unos minutos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/palabra_viaje`. Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia `PLANOS` (clip, frase, encuadre) y `GANCHO`. No cambies letra, tracking, sombra ni la altura de la palabra: son medidas del reel.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| La palabra se pierde en un plano | El centro de esa toma es muy claro | Baja `gamma` a 0.85–0.9, mueve el encuadre, o `"negro": True` en ese plano |
| En vertical la persona queda fuera | Usaste el encuadre del horizontal | Cambia `v` en `PLANOS`: `(u, v, acercamiento)` del punto que va al centro |

## Las reglas (medidas en los reels)
**Estructura**
1. **Gancho**: un plano quieto de 3.3 a 4.2 s con la frase armada en bloque. Se va con el primer corte.
2. **Cuerpo**: una palabra al centro, planos de 1.3 a 5.5 s (en los reels la mediana es 3.5). Cortes secos, sin transiciones ni zooms.
3. **Cada corte cae en la primera palabra de una frase.**
4. **Cierre**: regresa la toma del gancho. La última frase completa a la primera.

**Palabra al centro** (`pv_palabra`)
- Unas 3 por segundo; cada una se queda hasta que entra la siguiente. En seco; después del gancho nunca hay pantalla vacía.
- Minúsculas, sin puntuación. Inter 800, tracking −0.065, blanco puro sobre el etalonaje (`over_finish`).
- Alto de x **0.058** del lado corto, centrada por tinta en x 0.5 y en **y 0.502**. Siempre ahí, pase lo que pase debajo: la gracia es que el ojo no se mueva.
- Sombra casi invisible: σ 0.011, opacidad 0.28. Nunca contorno.

**Bloque del gancho** (`pv_nota`)
- Palabra por palabra, en seco. Función 0.028 de alto de x, normal 0.042–0.059, fuertes 0.073–0.087. Los renglones casi se tocan; entre dos chicas se nota el espacio.
- En el hueco de la toma. Negro #0b0d0c sin sombra si ese hueco es cielo claro.

**Tomas**
- **Quietas.** Tripié o casi: en los reels, la mitad de los planos no se mueve. La gente es pequeña y camina dentro del cuadro.
- **Un solo viaje**: mismo lugar, misma luz, misma estación. Nueve tomas de nueve países no son un viaje.
- El centro del cuadro, a media luz: ahí va la palabra.

## El ejemplo, plano por plano
| Segundo | Toma | Frase | Qué enseña |
|---|---|---|---|
| 0.00 | Ventanilla del avión, ciudad de noche | hay gente que te deja la ventana | Bloque en la nube oscura, lejos del ala |
| 3.50 | Coche en una curva nevada | no lo dice · nomás se sienta en medio | La primera palabra sola |
| 6.25 | Pinos y nieve | y cuando aparece la nieve no mira la nieve | Paisaje sin gente mientras la frase espera |
| 8.88 | Abrazo entre los pinos | te mira a ti | El corte es la respuesta: 1.3 s |
| 10.21 | Dos personas cruzan la cumbre, sobre las nubes | camina del lado del frío · trae guantes de más | Dos frases en una toma; acercamiento 1.16 para que la palabra caiga en el cielo |
| 13.29 | Alguien solo junto al bosque | te espera en la subida | Persona diminuta |
| 15.04 | Cabañas entre los pinos | y dice que se cansó | La imagen es el descanso; plano de tripié |
| 17.04 | Se aleja con la cámara en la mano | y en las fotos del viaje casi no sale · porque las tomó | La imagen da la razón antes que el texto |
| 20.71 | La luna entre los pinos | la próxima vez | Respiro |
| 21.96 | La ventanilla otra vez | déjale la ventana | Cierra el bucle |

## Claves del EDL
| Pieza | Dónde | Clave |
|---|---|---|
| Bloque del gancho | `gfx` del primer plano | `{"type":"pv_nota","over_finish":true,"words":[{"w","f","x","y","xh","color","cycle"}],"font","tracking","shadow","ancla"}` |
| Bloque sin medir posiciones | `pv_nota` sin `x`/`y` | `"layout":{"x0","y0","maxw","base","lead","gap"}` y por palabra `"s","br","sup","dx"` |
| Palabra al centro | `gfx` global | `{"type":"pv_palabra","over_finish":true,"start","dur","words":[[cuadro,"palabra"],[cuadro,"palabra","#color"]],"xh","y","font","tracking","shadow","max_w"}` |
| Etalonaje de película | `post` del plano | `{"type":"pv_pelicula","shadows","mids","highs","sat","tono","azules","gamma","soft","halation","bloom","vignette","grain","tapa"}` |
| Cámara en mano, destello | `post` del plano | `"shake": 3–14, "mblur": 0.7` · `"leak":{"start","dur","color","x","y","amt"}` |

En `pv_nota`, `x` es el borde izquierdo de la tinta, `y` la línea base y `xh` el alto de x, en lados cortos; `"x": "+0.01"` la pega a la anterior y `ancla` `[ax, ay]` coloca el bloque en el cuadro. Etalonaje del ejemplo: cuatro tríos (`NOCHE`, `NIEVE`, `BOSQUE`, `OCASO`), `tono` 0.25, `azules` 0.6 para que la sombra de la nieve sea verde-cian y no azul; `gamma` sube en la noche (1.25) y baja en la cumbre (0.88).

## Receta para tu video
1. **Escribe algo que alguien le mandaría a otra persona.** Detalles concretos (guantes, subida, fotos), no consejos. De 45 a 70 palabras. La última frase debe poder leerse pegada a la primera.
2. Consigue la voz y su `palabras.json` (skill `voz-a-palabras-json`). Sin voz, `voz()` reparte el tiempo por sílabas; «·» es una pausa de 0.3 s.
3. Busca un rodaje completo, no clips sueltos: 8 a 10 tomas del mismo lugar. Deja fuera las de dron rápido y las de gente que ve a cámara.
4. Pon cada frase sobre la toma que la dice. Si ninguna la dice, un paisaje.
5. Encuadra cada formato aparte (`h`, `v`) y mira el centro: ahí va la palabra.
6. Hoja de cuadros de los dos formatos; luego el render.

## Formatos: 16:9 y 9:16 (y 1:1)

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-palabra-centrada-viaje.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

`python3 build_edl.py --formato 16:9`, `9:16` o `1:1`; sin argumento, todos. La palabra mide lo mismo en px en los tres (fracción del lado corto) y sigue al centro.

| | 16:9 | 9:16 |
|---|---|---|
| Encuadre | La toma completa | La columna de la persona; el paisaje da la altura |
| Bloque del gancho | Arriba a la izquierda, opuesto al ala | Arriba, en la nube |
| Abrazo | Acercamiento 1.45 | Sin acercamiento: la columna ya acerca |
| Luna | Al lado de la palabra | Encuadre corrido para que no la toque |

## Versión AI Lab School
Montserrat ExtraBold, tracking −0.05, todo a 0.9 de tamaño (es más ancha) y **una** palabra en naranja `#ff7a1a`: la del tema, en el gancho y en el cierre. Está en `edl_Df_H_169.json`, `edl_Df_H_916.json` y `edl_Df_H.json`.

## Errores ya vistos
- **Tomas de dron o cámara que corre**: suben la energía al doble y la palabra pierde. Usa `speed` 0.3 o cambia la toma.
- **Clips de viajes distintos**: se nota aunque el color los junte.
- **Menores, placas y marcas a la vista**: cambia la toma o difumínalas con `tapa`. Solo se notan mirando en alta.
- **Mover la palabra para no tapar a alguien**: se rompe el estilo. Mueve la toma, no la palabra: en la de la cámara, acercamiento 1.12 y la imagen 5 % más abajo.
- **Frase bonita sobre imagen que no la dice**: es lo que separa un montaje de un fondo de pantalla con texto.
- **Grano arriba de 0.02 o viñeta arriba de 0.2**: se ve de filtro.
- **Atardecer con `azules` alto**: el cielo se pone verde. Bájalo a 0.15.

## Qué cambió en esta versión
- Ejemplo nuevo filmado, «La ventana»: un viaje completo en 4K, con principio y final. Antes eran planos aéreos de archivo a 720 y textos de relleno.
- 16:9 y 9:16 con su propio encuadre por plano; antes era el cuadrado recortado.
- `pv_pelicula` gana `tono`, `azules`, `verdes` y `tapa`.
- `edl_DdNV.json` y `edl_Df_H*.json` conservan el nombre, pero ahora traen esta pieza (1:1 y versión de marca). Las medidas y la paridad de la reconstrucción anterior siguen en `references/`.

**Lo que aún la separa del reel**: los reels muestran caras cercanas de gente que sí se conoce; aquí la gente va de espaldas o lejos. Su imagen es más saturada y cálida. Y su letra es una Helvetica, aquí Inter.

## Qué hay
- `scripts/kit/proedit.py` (motor EDL → MP4), `scripts/kit/fx/pv_palabra_viaje.py` (plugin) y `scripts/kit/fonts/`.
- `scripts/examples/palabra_viaje/`: `build_edl.py`, `material.json`, los EDL, `esperado.json` y `CREDITS.md`.
- `references/analisis.md` (medidas y paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md` (formato del motor).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el bloque de palabras apretadas del gancho; después, otra toma larga: no le pongas dos piezas de texto seguidas. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** Dónde y cuándo: una línea de tiempo corta del recorrido.
   ```json
   {"pieza": "linea", "dur": 140, "hitos": [{"cuando": "Día 1", "texto": "Llegar *tarde* y sin mapa"}, {"cuando": "Día 4", "texto": "Caminar hasta que se acabó el camino"}, {"cuando": "Día 9", "texto": "No querer *volver*"}], "piel": "montaje-palabra-centrada-viaje"}
   ```
2. **Cita.** La frase que se queda del viaje, al centro.
   ```json
   {"pieza": "cita", "dur": 92, "texto": "No fui a *encontrarme*. Fui a perder el teléfono.", "autor": "Tu nombre", "cargo": "", "piel": "montaje-palabra-centrada-viaje"}
   ```
3. **Tarjeta.** Una foto fija con su pie, entre tanta toma en movimiento.
   ```json
   {"pieza": "tarjeta", "dur": 70, "imagen": "src/tu-foto.jpg", "titulo": "El último *día*", "pie": "Seis de la tarde, sin señal.", "piel": "montaje-palabra-centrada-viaje"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-palabra-centrada-viaje", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-palabra-centrada-viaje
python3 scripts/kit/bloques.py --combina montaje-palabra-centrada-viaje
```

- **Pega directo con**: `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`, `cabeza-parlante-texto-lateral-tv`, `ojo-pez-texto-curvo`, `portal-iris-zoom`.
- **Con puente**: `ai-lab-school`, `cinematographic-text`, `subtitulado-luminoso`.
- **Evita juntarla con**: `glitch-onirico-terminal`, `tinta-particulas-tipografia`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
